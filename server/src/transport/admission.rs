//! A bound on the sessions open at once, in all and per client address, taken before the
//! handshake costs anything. docs/WIRE.md §How many sessions a server admits

use std::collections::HashMap;
use std::net::{IpAddr, Ipv6Addr};
use std::sync::{Arc, Mutex};

const MAX_SESSIONS: usize = 256;
const MAX_SESSIONS_PER_ADDRESS: usize = 16;

#[derive(clap::Args, Clone, Copy)]
pub struct AdmissionLimits {
    /// Sessions open at once over every carrier; one past it is refused before its handshake. docs/defaults.md
    #[arg(long, value_name = "N", default_value_t = MAX_SESSIONS)]
    pub max_sessions: usize,
    /// The same from one client address, an IPv6 one counted by its /64. docs/defaults.md
    #[arg(long, value_name = "N", default_value_t = MAX_SESSIONS_PER_ADDRESS)]
    pub max_sessions_per_address: usize,
}

impl Default for AdmissionLimits {
    fn default() -> Self {
        Self {
            max_sessions: MAX_SESSIONS,
            max_sessions_per_address: MAX_SESSIONS_PER_ADDRESS,
        }
    }
}

#[derive(Clone)]
pub(super) struct Admission(Arc<Inner>);

struct Inner {
    limits: AdmissionLimits,
    open: Mutex<Open>,
}

#[derive(Default)]
struct Open {
    in_all: usize,
    by_client: HashMap<IpAddr, usize>,
}

/// One admitted session's place, given back when it drops.
pub(super) struct Admitted {
    admission: Admission,
    client: IpAddr,
}

impl Admission {
    pub(super) fn new(limits: AdmissionLimits) -> Self {
        Self(Arc::new(Inner {
            limits,
            open: Mutex::default(),
        }))
    }

    /// Half of either bound is taken: a dial whose address is not proved must prove it before
    /// it takes a place. docs/WIRE.md §How many sessions a server admits
    pub(super) fn crowded(&self, peer: IpAddr) -> bool {
        let open = self.0.open.lock().expect("admission lock");
        let from_client = open.by_client.get(&client_of(peer)).copied().unwrap_or(0);
        open.in_all >= self.0.limits.max_sessions / 2
            || from_client >= self.0.limits.max_sessions_per_address / 2
    }

    /// A place for a session from `peer`, or `None` when either bound is reached.
    pub(super) fn admit(&self, peer: IpAddr) -> Option<Admitted> {
        let client = client_of(peer);
        let mut open = self.0.open.lock().expect("admission lock");
        let from_client = open.by_client.get(&client).copied().unwrap_or(0);
        if open.in_all >= self.0.limits.max_sessions
            || from_client >= self.0.limits.max_sessions_per_address
        {
            return None;
        }
        open.in_all += 1;
        open.by_client.insert(client, from_client + 1);
        Some(Admitted {
            admission: self.clone(),
            client,
        })
    }
}

impl Drop for Admitted {
    fn drop(&mut self) {
        let mut open = self.admission.0.open.lock().expect("admission lock");
        open.in_all -= 1;
        let from_client = open
            .by_client
            .get_mut(&self.client)
            .expect("an admitted client is counted");
        *from_client -= 1;
        if *from_client == 0 {
            open.by_client.remove(&self.client);
        }
    }
}

/// One host's key: an IPv4 address seen through a dual-stack socket as itself, an IPv6 one by its
/// /64, the block RFC 4291 gives a single link.
pub(super) fn client_of(peer: IpAddr) -> IpAddr {
    match peer.to_canonical() {
        IpAddr::V6(v6) => IpAddr::V6(Ipv6Addr::from(v6.to_bits() & !((1u128 << 64) - 1))),
        v4 => v4,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn admission(max_sessions: usize, max_sessions_per_address: usize) -> Admission {
        Admission::new(AdmissionLimits {
            max_sessions,
            max_sessions_per_address,
        })
    }

    fn ip(s: &str) -> IpAddr {
        s.parse().expect("address")
    }

    /// **A server left to its defaults admits 16 sessions from one address and 256 in all**, and
    /// refuses the next of each, whether the limits come from unset flags or from `Default`.
    #[test]
    fn the_defaults_admit_16_from_one_address_and_256_in_all() {
        #[derive(clap::Parser)]
        struct Flags {
            #[command(flatten)]
            limits: AdmissionLimits,
        }
        let unset = <Flags as clap::Parser>::try_parse_from(["series-server"])
            .expect("no flags")
            .limits;
        for limits in [unset, AdmissionLimits::default()] {
            let gate = Admission::new(limits);
            let one: Vec<_> = (0..16).map(|_| gate.admit(ip("192.0.2.1"))).collect();
            assert!(
                one.iter().all(Option::is_some),
                "a default refused one of 16 sessions from one address"
            );
            assert!(
                gate.admit(ip("192.0.2.1")).is_none(),
                "a default admitted a 17th session from one address"
            );
            let others: Vec<_> = (0..240u16)
                .map(|i| gate.admit(IpAddr::from([10, 0, (i >> 8) as u8, i as u8])))
                .collect();
            assert!(
                others.iter().all(Option::is_some),
                "a default refused one of 256 sessions in all"
            );
            assert!(
                gate.admit(ip("198.51.100.1")).is_none(),
                "a default admitted a 257th session in all"
            );
        }
    }

    /// **One address is refused past its bound while another is still admitted**, and a place
    /// given back is taken again.
    #[test]
    fn one_address_past_its_bound_is_refused_and_another_is_not() {
        let gate = admission(10, 2);
        let held = [gate.admit(ip("192.0.2.1")), gate.admit(ip("192.0.2.1"))];
        assert!(
            held.iter().all(Option::is_some),
            "the bound refused a session under it"
        );
        assert!(
            gate.admit(ip("192.0.2.1")).is_none(),
            "a third session from one address was admitted"
        );
        assert!(
            gate.admit(ip("192.0.2.2")).is_some(),
            "another address was refused for the first one's sessions"
        );
        drop(held);
        assert!(
            gate.admit(ip("192.0.2.1")).is_some(),
            "a place given back was not taken again"
        );
    }

    /// **The bound in all holds across addresses**, and frees as sessions end.
    #[test]
    fn the_bound_in_all_holds_across_addresses() {
        let gate = admission(2, 10);
        let first = gate.admit(ip("192.0.2.1"));
        let _second = gate.admit(ip("198.51.100.1")).expect("under the bound");
        assert!(
            gate.admit(ip("203.0.113.1")).is_none(),
            "a session past the bound in all was admitted"
        );
        drop(first);
        assert!(
            gate.admit(ip("203.0.113.1")).is_some(),
            "an ended session's place was not given back"
        );
    }

    /// **A server is crowded once half of either bound is taken**, in all or from one client (an
    /// IPv6 one by its /64), and no longer once a place is given back.
    #[test]
    fn half_of_either_bound_taken_is_crowded() {
        let gate = admission(4, 2);
        let first = gate.admit(ip("192.0.2.1"));
        assert!(
            gate.crowded(ip("192.0.2.1")),
            "half of one client's bound taken was not crowded"
        );
        assert!(
            !gate.crowded(ip("192.0.2.2")),
            "another client was crowded by the first one's session"
        );
        let _second = gate.admit(ip("198.51.100.1"));
        assert!(
            gate.crowded(ip("192.0.2.2")),
            "half of the bound in all taken was not crowded"
        );
        drop(first);
        assert!(
            !gate.crowded(ip("192.0.2.1")),
            "a place given back left the server crowded"
        );
        let gate = admission(10, 2);
        let _v6 = gate.admit(ip("2001:db8:1:2::1"));
        assert!(
            gate.crowded(ip("2001:db8:1:2::9")),
            "a client's /64 was not one client when crowded"
        );
    }

    /// **An IPv6 host is one client across its /64**, and an IPv4 address mapped by a dual-stack
    /// socket is the same client as itself.
    #[test]
    fn a_host_is_one_client_however_its_address_reaches_the_socket() {
        let gate = admission(10, 1);
        let _v6 = gate.admit(ip("2001:db8:1:2::1")).expect("first");
        assert!(
            gate.admit(ip("2001:db8:1:2:ffff::9")).is_none(),
            "a second address in one /64 was a new client"
        );
        assert!(
            gate.admit(ip("2001:db8:1:3::1")).is_some(),
            "the next /64 was counted as the first"
        );
        let _v4 = gate.admit(ip("192.0.2.1")).expect("first");
        assert!(
            gate.admit(ip("::ffff:192.0.2.1")).is_none(),
            "the mapped address was a new client"
        );
    }

    /// **A client whose sessions have all ended leaves nothing behind**: a server's count of clients
    /// does not grow with every address it has ever seen.
    #[test]
    fn a_client_with_no_session_open_is_forgotten() {
        let gate = admission(10, 2);
        for client in ["192.0.2.1", "198.51.100.1", "2001:db8:1:2::1"] {
            let pair = [gate.admit(ip(client)), gate.admit(ip(client))];
            assert!(
                pair.iter().all(Option::is_some),
                "the bound refused a session under it"
            );
        }
        assert!(
            gate.0
                .open
                .lock()
                .expect("admission lock")
                .by_client
                .is_empty(),
            "an ended client is still counted"
        );
    }
}
