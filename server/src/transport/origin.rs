//! Which web pages may open a session: the `Origin` a browser sends with the WebTransport CONNECT and the
//! WebSocket upgrade. `docs/WIRE.md` §Which pages may dial.

use std::sync::Arc;

#[derive(Clone, Debug)]
pub(crate) enum Origins {
    /// A page whose host is the host the session dialled, on any port or scheme.
    SameHost,
    /// Exactly these, each serialized as a browser sends it: `scheme://host[:port]`.
    Listed(Arc<[String]>),
}

impl Origins {
    pub(crate) fn new(listed: &[String]) -> Self {
        if listed.is_empty() {
            Origins::SameHost
        } else {
            Origins::Listed(listed.iter().cloned().collect())
        }
    }

    /// `origin` is the request's `Origin`, `authority` its `:authority` or `Host`. No `Origin`: not a browser.
    pub(crate) fn admit(&self, origin: Option<&str>, authority: &str) -> bool {
        let Some(origin) = origin else { return true };
        match self {
            Origins::SameHost => origin.split_once("://").is_some_and(|(_, host_port)| {
                host(host_port).eq_ignore_ascii_case(host(authority))
            }),
            Origins::Listed(listed) => listed.iter().any(|o| o.eq_ignore_ascii_case(origin)),
        }
    }
}

/// `host[:port]` or `[v6][:port]` to its host.
fn host(host_port: &str) -> &str {
    match host_port.strip_prefix('[') {
        Some(v6) => v6.split(']').next().unwrap_or_default(),
        None => host_port.split(':').next().unwrap_or_default(),
    }
}

/// An `--allow-origin` value: `scheme://host[:port]` and nothing after it, as a browser serializes one.
pub(crate) fn parse_origin(value: &str) -> Result<String, String> {
    let (scheme, host_port) = value.split_once("://").ok_or("want scheme://host[:port]")?;
    if scheme.is_empty() || host(host_port).is_empty() || host_port.contains(['/', '?', '#']) {
        return Err("want scheme://host[:port], with no path".into());
    }
    let port = match host_port.strip_prefix('[') {
        Some(v6) => v6
            .split_once(']')
            .and_then(|(_, after)| after.strip_prefix(':')),
        None => host_port.split_once(':').map(|(_, port)| port),
    };
    let default_port = match scheme.to_ascii_lowercase().as_str() {
        "https" => Some("443"),
        "http" => Some("80"),
        _ => None,
    };
    if port.is_some() && port == default_port {
        return Err("leave out the scheme's default port: a browser never sends it".into());
    }
    Ok(value.to_owned())
}

#[cfg(test)]
mod tests {
    use super::*;

    /// With no list, a page is admitted when its host is the host it dialled, whatever the ports; a page on
    /// another host, an opaque origin and a host that only shares a prefix are refused; no `Origin` is admitted.
    #[test]
    fn by_default_a_page_on_the_dialled_host_is_admitted() {
        let same = Origins::new(&[]);
        for (origin, authority, want) in [
            (
                Some("https://viewer.example.org"),
                "viewer.example.org:4433",
                true,
            ),
            (Some("http://127.0.0.1:8765"), "127.0.0.1:4433", true),
            (Some("http://[::1]:8765"), "[::1]:4433", true),
            (
                Some("https://Viewer.Example.org"),
                "viewer.example.org:4433",
                true,
            ),
            (None, "127.0.0.1:4433", true),
            (
                Some("https://evil.example"),
                "viewer.example.org:4433",
                false,
            ),
            (
                Some("https://viewer.example.org.evil.example"),
                "viewer.example.org:4433",
                false,
            ),
            (Some("http://localhost:8765"), "127.0.0.1:4433", false),
            (Some("null"), "127.0.0.1:4433", false),
            (Some("http://[::1]:8765"), "[::2]:4433", false),
        ] {
            assert_eq!(
                same.admit(origin, authority),
                want,
                "{origin:?} dialling {authority}"
            );
        }
    }

    /// A list admits exactly its origins, port included, and nothing on the dialled host besides.
    #[test]
    fn a_list_admits_exactly_its_origins() {
        let listed = Origins::new(&[
            "https://viewer.example.org".into(),
            "http://127.0.0.1:8765".into(),
        ]);
        for (origin, want) in [
            ("https://viewer.example.org", true),
            ("HTTPS://VIEWER.EXAMPLE.ORG", true),
            ("http://127.0.0.1:8765", true),
            ("http://127.0.0.1:8766", false),
            ("http://viewer.example.org", false),
            ("https://viewer.example.org:4433", false),
        ] {
            assert_eq!(
                listed.admit(Some(origin), "viewer.example.org:4433"),
                want,
                "{origin}"
            );
        }
    }

    /// `--allow-origin` takes an origin as a browser serializes it and refuses a URL with a path or a default port.
    #[test]
    fn an_allowed_origin_is_an_origin_not_a_url() {
        assert!(parse_origin("https://viewer.example.org").is_ok());
        assert!(parse_origin("http://[::1]:8765").is_ok());
        assert!(parse_origin("https://viewer.example.org:4443").is_ok());
        for bad in [
            "viewer.example.org",
            "https://viewer.example.org/",
            "https://",
            "https://h/?x",
            "https://h?x",
            "https://h#x",
            "://h",
            "https://h:443",
            "http://[::1]:80",
        ] {
            assert!(parse_origin(bad).is_err(), "{bad} was taken");
        }
    }
}
