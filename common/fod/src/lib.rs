//! FoD control messages on the WebTransport **bidirectional control stream**.
//! Wire: LE u32 length + JSON body.
//! Media-complete: frame completion is one envelope payload on a server uni stream.

use anyhow::{bail, Context, Result};
use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(tag = "op", rename_all = "snake_case")]
pub enum FodMsg {
    /// Interactive / real-time path — one frame per message (depth = outstanding asks).
    RequestFrame {
        frame: u32,
    },
    /// `from..=to`, both required.
    StreamFrames {
        from: u32,
        to: u32,
    },
    EndStream,
    /// The page's list: the frames it wants, as inclusive ranges in its order. `docs/WIRE.md` §The list
    Want {
        order: Vec<[u32; 2]>,
        #[serde(default, skip_serializing_if = "Vec::is_empty")]
        again: Vec<u32>,
    },
    FrameError {
        frame_index: u32,
        #[serde(default)]
        reason: String,
    },
}

/// Largest FoD message either side will read; a client's longest is a `want`, at most 24 B a range. `docs/WIRE.md` §FoD messages
pub const MAX_FOD_LEN: usize = 64 * 1024;

/// The wire-supplied length is checked before a single byte is allocated for it.
pub fn check_fod_len(len: usize) -> Result<()> {
    if len == 0 {
        bail!("FoD message length 0");
    }
    if len > MAX_FOD_LEN {
        bail!("FoD message length {len} exceeds {MAX_FOD_LEN}");
    }
    Ok(())
}

pub fn encode_fod_msg(msg: &FodMsg) -> Result<Vec<u8>> {
    let body = serde_json::to_vec(msg).context("serialize FodMsg")?;
    let mut out = Vec::with_capacity(4 + body.len());
    out.extend_from_slice(&(body.len() as u32).to_le_bytes());
    out.extend_from_slice(&body);
    Ok(out)
}

/// Decode a framed message: `[4B LE len][JSON body]`.
pub fn decode_fod_msg(bytes: &[u8]) -> Result<FodMsg> {
    if bytes.len() < 4 {
        bail!("FodMsg too short");
    }
    let len = u32::from_le_bytes(bytes[0..4].try_into()?) as usize;
    let body = bytes.get(4..4 + len).context("FodMsg truncated")?;
    decode_fod_body(body)
}

/// Decode the JSON body alone — for a reader that has already consumed the length prefix.
pub fn decode_fod_body(body: &[u8]) -> Result<FodMsg> {
    serde_json::from_slice(body).context("deserialize FodMsg")
}

/// `ask=fill:A-B` in the address's query, never unescaped, as the fill it asks: `docs/WIRE.md` §The opening ask
pub fn ask_in_address(address: &str) -> Option<FodMsg> {
    let query = address.split_once('?')?.1;
    let ask = query.split('&').find_map(|f| f.strip_prefix("ask="))?;
    let (from, to) = ask.strip_prefix("fill:")?.split_once('-')?;
    Some(FodMsg::StreamFrames { from: from.parse().ok()?, to: to.parse().ok()? })
}

pub fn address_with_ask(address: &str, from: u32, to: u32) -> String {
    let sep = if address.contains('?') { '&' } else { '?' };
    format!("{address}{sep}ask=fill:{from}-{to}")
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn fod_len_zero_and_huge_are_refused_before_allocation() {
        assert!(check_fod_len(0).is_err());
        assert!(check_fod_len(1).is_ok());
        assert!(check_fod_len(MAX_FOD_LEN).is_ok());
        assert!(check_fod_len(MAX_FOD_LEN + 1).is_err());
        assert!(
            check_fod_len(u32::MAX as usize).is_err(),
            "a 4 GB length prefix is refused"
        );
    }

    /// A list on the wire is its ranges as pairs, with `again` only when it names a frame.
    #[test]
    fn want_is_its_ranges_as_pairs_and_again_only_when_named() {
        let msg = FodMsg::Want { order: vec![[24, 34], [23, 20]], again: vec![] };
        assert_eq!(&encode_fod_msg(&msg).unwrap()[4..], br#"{"op":"want","order":[[24,34],[23,20]]}"#);
        let again = FodMsg::Want { order: vec![[3, 3]], again: vec![3] };
        assert_eq!(&encode_fod_msg(&again).unwrap()[4..], br#"{"op":"want","order":[[3,3]],"again":[3]}"#);
        assert_eq!(decode_fod_body(br#"{"op":"want","order":[[3,3]],"again":[3]}"#).unwrap(), again);
    }

    #[test]
    fn roundtrip_request_frame() {
        let msg = FodMsg::RequestFrame { frame: 7 };
        let enc = encode_fod_msg(&msg).unwrap();
        assert_eq!(decode_fod_msg(&enc).unwrap(), msg);
    }

    #[test]
    fn roundtrip_frame_error() {
        let msg = FodMsg::FrameError {
            frame_index: 9,
            reason: "out of range".into(),
        };
        let enc = encode_fod_msg(&msg).unwrap();
        assert_eq!(decode_fod_msg(&enc).unwrap(), msg);
    }

    #[test]
    fn stream_frames_range_and_end_stream_roundtrip() {
        let msg = FodMsg::StreamFrames { from: 2, to: 9 };
        let enc = encode_fod_msg(&msg).unwrap();
        assert_eq!(decode_fod_msg(&enc).unwrap(), msg);
        let stop = encode_fod_msg(&FodMsg::EndStream).unwrap();
        assert_eq!(decode_fod_msg(&stop).unwrap(), FodMsg::EndStream);
    }

    /// A retired ask is refused, and the refusal names it: `end_session` (a client closes instead) and a
    /// `stream_frames` without both ends.
    #[test]
    fn retired_asks_are_refused_by_name() {
        for (body, named) in [
            (r#"{"op":"end_session"}"#, "end_session"),
            (r#"{"op":"stream_frames"}"#, "from"),
            (r#"{"op":"stream_frames","from":2}"#, "to"),
            (r#"{"op":"stream_frames","to":9}"#, "from"),
        ] {
            let err = format!("{:#}", decode_fod_body(body.as_bytes()).expect_err(body));
            assert!(err.contains(named), "{body}: {err}");
        }
    }

    /// The length-prefixed decoder and the body decoder agree on every variant.
    #[test]
    fn decode_fod_body_agrees_with_decode_fod_msg_on_every_variant() {
        let msgs = [
            FodMsg::RequestFrame { frame: 7 },
            FodMsg::StreamFrames { from: 2, to: 9 },
            FodMsg::EndStream,
            FodMsg::FrameError {
                frame_index: 9,
                reason: "out of range".into(),
            },
        ];
        for msg in msgs {
            let enc = encode_fod_msg(&msg).unwrap();
            let n = u32::from_le_bytes(enc[0..4].try_into().unwrap()) as usize;
            let via_full = decode_fod_msg(&enc).unwrap();
            let via_body = decode_fod_body(&enc[4..4 + n]).unwrap();
            assert_eq!(via_full, via_body, "{msg:?}");
            assert_eq!(via_body, msg);
        }
    }

    /// An opening ask written onto an address reads back as the same fill, with or without a query
    /// before it; of two asks the first is read; a retired `frame:N`, a malformed range or no ask reads as none.
    #[test]
    fn an_opening_ask_reads_back_as_written() {
        for address in ["https://h:4433/s", "https://h:4433/s?exact=E", "/TOMG/TOMG"] {
            let written = address_with_ask(address, 2, 9);
            assert_eq!(ask_in_address(&written), Some(FodMsg::StreamFrames { from: 2, to: 9 }), "{written}");
        }
        assert_eq!(ask_in_address("/?x=1&ask=fill:0-55"), Some(FodMsg::StreamFrames { from: 0, to: 55 }));
        assert_eq!(ask_in_address("/?ask=fill:1-2&ask=fill:5-6"), Some(FodMsg::StreamFrames { from: 1, to: 2 }));
        for address in ["/?ask=frame:7", "/?ask=frame:2-3", "/?ask=fill:a-3", "/?ask=fill:3-", "/?ask=fill:-", "/?ask=whole", "/?other=1", "/s", "ask=fill:0-1"] {
            assert_eq!(ask_in_address(address), None, "{address}");
        }
    }
}
