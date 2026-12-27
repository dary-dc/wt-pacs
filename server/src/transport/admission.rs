//! A bound on the sessions open at once, in all and, once half of that is established, per client address,
//! taken before the handshake costs anything. docs/WIRE.md §How many sessions a server admits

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
    /// The same from one client address once half of `max_sessions` is established, an IPv6 one counted by its /64. docs/defaults.md
    #[arg(long, value_name = "N", default_value_t = MAX_SESSIONS_PER_ADDRESS)]
    pub max_sessions_per_address: usize,
}

#[cfg(test)]
impl Default for AdmissionLimits {
    fn default() -> Self {
        Self { max_sessions: MAX_SESSIONS, max_sessions_per_address: MAX_SESSIONS_PER_ADDRESS }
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
    established: usize,
    by_client: HashMap<IpAddr, usize>,
}

/// One admitted session's place, given back when it drops.
pub(super) struct Admitted {
    admission: Admission,
    client: IpAddr,
    established: bool,
}

impl Admission {
    pub(super) fn new(limits: AdmissionLimits) -> Self {
        Self(Arc::new(Inner { limits, open: Mutex::default() }))
    }

    /// Half of either bound is taken: a dial whose address is not proved must prove it before
    /// it takes a place. Every place counts, established or not: docs/WIRE.md §How many sessions a server admits
    pub(super) fn crowded(&self, peer: IpAddr) -> bool {
        let open = self.0.open.lock().expect("admission lock");
        let from_client = open.by_client.get(&client_of(peer)).copied().unwrap_or(0);
        open.in_all >= self.0.limits.max_sessions / 2 || from_client >= self.0.limits.max_sessions_per_address / 2
    }

    /// A place for a session from `peer`, or `None` when the bound in all is reached, or the
    /// client's own once half of the bound in all is established.
    pub(super) fn admit(&self, peer: IpAddr) -> Option<Admitted> {
        let client = client_of(peer);
        let mut open = self.0.open.lock().expect("admission lock");
        let from_client = open.by_client.get(&client).copied().unwrap_or(0);
        let limits = self.0.limits;
        let crowded = open.established >= limits.max_sessions / 2;
        if open.in_all >= limits.max_sessions || crowded && from_client >= limits.max_sessions_per_address {
            return None;
        }
        open.in_all += 1;
        open.by_client.insert(client, from_client + 1);
        Some(Admitted { admission: self.clone(), client, established: false })
    }
}

impl Admitted {
    /// Its peer has answered: a forged source address cannot take a place that counts toward `admit`'s crowding.
    pub(super) fn established(&mut self) {
        if !self.established {
            self.established = true;
            self.admission.0.open.lock().expect("admission lock").established += 1;
        }
    }
}

impl Drop for Admitted {
    fn drop(&mut self) {
        let mut open = self.admission.0.open.lock().expect("admission lock");
        open.in_all -= 1;
        open.established -= usize::from(self.established);
        let from_client = open.by_client.get_mut(&self.client).expect("an admitted client is counted");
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
        Admission::new(AdmissionLimits { max_sessions, max_sessions_per_address })
    }

    fn ip(s: &str) -> IpAddr {
        s.parse().expect("address")
    }

    fn established(gate: &Admission, peer: &str) -> Option<Admitted> {
        let mut place = gate.admit(ip(peer))?;
        place.established();
        Some(place)
    }

    /// **A server left to its defaults admits 128 sessions from one address and 256 in all**: with
    /// half of the bound in all taken that address is refused, other addresses are admitted up to
    /// 256, whether the limits come from unset flags or from `Default`.
    #[test]
    fn the_defaults_admit_128_from_one_address_and_256_in_all() {
        #[derive(clap::Parser)]
        struct Flags {
            #[command(flatten)]
            limits: AdmissionLimits,
        }
        let unset = <Flags as clap::Parser>::try_parse_from(["series-server"]).expect("no flags").limits;
        for limits in [unset, AdmissionLimits::default()] {
            let gate = Admission::new(limits);
            let one: Vec<_> = (0..128).map(|_| established(&gate, "192.0.2.1")).collect();
            assert!(one.iter().all(Option::is_some), "a default refused one of 128 sessions from one address");
            assert!(gate.admit(ip("192.0.2.1")).is_none(), "a default admitted a 129th session from one address");
            let others: Vec<_> = (0..128u16).map(|i| gate.admit(IpAddr::from([10, 0, (i >> 8) as u8, i as u8]))).collect();
            assert!(others.iter().all(Option::is_some), "a default refused one of 256 sessions in all");
            assert!(gate.admit(ip("198.51.100.1")).is_none(), "a default admitted a 257th session in all");
        }
    }

    /// **Under half of the bound in all, one address is not bounded by its own**: with ten places
    /// and two an address, one address takes five; the sixth, with half taken, is refused.
    #[test]
    fn under_half_of_the_bound_in_all_one_address_is_not_bounded() {
        let gate = admission(10, 2);
        let held: Vec<_> = (0..5).map(|_| established(&gate, "192.0.2.1")).collect();
        assert!(held.iter().all(Option::is_some), "an uncrowded server refused one address past its own bound");
        assert!(gate.admit(ip("192.0.2.1")).is_none(), "a crowded server admitted one address past its own bound");
    }

    /// **Once half of the bound in all is taken, one address past its bound is refused while
    /// another is still admitted**, and a place given back is taken again.
    #[test]
    fn one_address_past_its_bound_is_refused_and_another_is_not() {
        let gate = admission(4, 2);
        let held = [established(&gate, "192.0.2.1"), established(&gate, "192.0.2.1")];
        assert!(held.iter().all(Option::is_some), "the bound refused a session under it");
        assert!(gate.admit(ip("192.0.2.1")).is_none(), "a third session from one address was admitted");
        assert!(gate.admit(ip("192.0.2.2")).is_some(), "another address was refused for the first one's sessions");
        drop(held);
        assert!(gate.admit(ip("192.0.2.1")).is_some(), "a place given back was not taken again");
    }

    /// **The bound in all holds across addresses**, and frees as sessions end.
    #[test]
    fn the_bound_in_all_holds_across_addresses() {
        let gate = admission(2, 10);
        let first = gate.admit(ip("192.0.2.1"));
        let _second = gate.admit(ip("198.51.100.1")).expect("under the bound");
        assert!(gate.admit(ip("203.0.113.1")).is_none(), "a session past the bound in all was admitted");
        drop(first);
        assert!(gate.admit(ip("203.0.113.1")).is_some(), "an ended session's place was not given back");
    }

    /// **A server is crowded once half of either bound is taken**, in all or from one client (an
    /// IPv6 one by its /64), and no longer once a place is given back.
    #[test]
    fn half_of_either_bound_taken_is_crowded() {
        let gate = admission(4, 2);
        let first = gate.admit(ip("192.0.2.1"));
        assert!(gate.crowded(ip("192.0.2.1")), "half of one client's bound taken was not crowded");
        assert!(!gate.crowded(ip("192.0.2.2")), "another client was crowded by the first one's session");
        let _second = gate.admit(ip("198.51.100.1"));
        assert!(gate.crowded(ip("192.0.2.2")), "half of the bound in all taken was not crowded");
        drop(first);
        assert!(!gate.crowded(ip("192.0.2.1")), "a place given back left the server crowded");
        let gate = admission(10, 2);
        let _v6 = gate.admit(ip("2001:db8:1:2::1"));
        assert!(gate.crowded(ip("2001:db8:1:2::9")), "a client's /64 was not one client when crowded");
    }

    /// **An IPv6 host is one client across its /64**, and an IPv4 address mapped by a dual-stack
    /// socket is the same client as itself.
    #[test]
    fn a_host_is_one_client_however_its_address_reaches_the_socket() {
        let gate = admission(2, 1);
        let _v6 = established(&gate, "2001:db8:1:2::1").expect("first");
        assert!(gate.admit(ip("2001:db8:1:2:ffff::9")).is_none(), "a second address in one /64 was a new client");
        assert!(gate.admit(ip("2001:db8:1:3::1")).is_some(), "the next /64 was counted as the first");
        let gate = admission(2, 1);
        let _v4 = established(&gate, "192.0.2.1").expect("first");
        assert!(gate.admit(ip("::ffff:192.0.2.1")).is_none(), "the mapped address was a new client");
    }

    /// **A client whose sessions have all ended leaves nothing behind**: a server's count of clients
    /// does not grow with every address it has ever seen.
    #[test]
    fn a_client_with_no_session_open_is_forgotten() {
        let gate = admission(10, 2);
        for client in ["192.0.2.1", "198.51.100.1", "2001:db8:1:2::1"] {
            let pair = [gate.admit(ip(client)), gate.admit(ip(client))];
            assert!(pair.iter().all(Option::is_some), "the bound refused a session under it");
        }
        assert!(gate.0.open.lock().expect("admission lock").by_client.is_empty(), "an ended client is still counted");
    }

    /// **Places not established do not bound one address, yet count toward the Retry and the bound in all**:
    /// with ten places and two an address, five never established leave the server crowded and one address
    /// unbounded, and fill the bound with five more; once half are established, that address is refused.
    #[test]
    fn places_not_established_count_toward_crowded_and_the_bound_but_not_toward_one_address() {
        let gate = admission(10, 2);
        let silent: Vec<_> = (0..5u8).map(|i| gate.admit(IpAddr::from([198, 51, 100, i]))).collect();
        assert!(silent.iter().all(Option::is_some), "the bound refused a place under it");
        assert!(gate.crowded(ip("192.0.2.1")), "five places of ten not established left the server uncrowded");
        let mut held: Vec<_> = (0..3).map(|_| gate.admit(ip("192.0.2.1"))).collect();
        held.extend((0..2).map(|_| gate.admit(ip("203.0.113.1"))));
        assert!(held.iter().all(Option::is_some), "places not established bounded one address");
        assert!(gate.admit(ip("203.0.113.2")).is_none(), "a place past the bound in all was admitted");
        drop(silent);
        held.iter_mut().flatten().for_each(Admitted::established);
        assert!(gate.admit(ip("192.0.2.1")).is_none(), "half of the places established, one address past its bound was admitted");
        assert!(gate.admit(ip("203.0.113.2")).is_some(), "half of the places established, another address was refused");
    }

    /// **A place marked established twice is counted once**: dropped, it leaves nothing established.
    #[test]
    fn a_place_marked_established_twice_is_counted_once() {
        let gate = admission(4, 4);
        let mut place = established(&gate, "192.0.2.1").expect("a place");
        place.established();
        drop(place);
        assert_eq!(gate.0.open.lock().expect("admission lock").established, 0, "a place marked twice left a count behind");
    }
}
