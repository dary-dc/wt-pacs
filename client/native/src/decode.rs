//! A frame's samples as the browser's `decodeFrame` hands them on: a codestream through OpenJPH, the lossy view's
//! AV1 payload through dav1d. `docs/native/README.md` §8.4, `docs/av1/payload-format.md`.

use anyhow::{bail, ensure, Context, Result};
use std::ffi::{c_char, c_int, CStr};
use std::sync::Once;

/// `ingest/coded-frames/decode.cpp`'s: `planes` samples interleaved per pixel, a stream's coded order.
#[repr(C)]
#[derive(Default)]
struct Shape {
    w: i32,
    h: i32,
    planes: i32,
    bits: i32,
    signed: i32,
}

type Decode = unsafe extern "C" fn(*const u8, usize, *mut i32, usize, *mut Shape) -> c_int;

extern "C" {
    fn av1_decode(
        unit: *const u8,
        len: usize,
        out: *mut i32,
        cap: usize,
        shape: *mut Shape,
    ) -> c_int;
    fn htj2k_decode(
        codestream: *const u8,
        len: usize,
        out: *mut i32,
        cap: usize,
        shape: *mut Shape,
    ) -> c_int;
    fn av1_threads(n: c_int);
    fn decoder_versions() -> *const c_char;
}

/// "dav1d X, openjph Y", as linked.
pub fn versions() -> String {
    // SAFETY: a pointer to a NUL-terminated static buffer.
    unsafe { CStr::from_ptr(decoder_versions()) }
        .to_string_lossy()
        .into_owned()
}

pub struct Decoder {
    av1: bool,
    samples: Vec<i32>,
}

impl Decoder {
    /// AV1 when the series' metadata says `"codec": "av1"` with its `lossy`, HTJ2K otherwise, as `decoder.js` chooses.
    pub fn new(metadata: &str) -> Result<Self> {
        static THREADS: Once = Once::new();
        // SAFETY: a plain store, made once and before any decode.
        THREADS.call_once(|| unsafe { av1_threads(0) });
        let metadata: serde_json::Value =
            serde_json::from_str(metadata).context("metadata JSON")?;
        let av1 = metadata["codec"] == "av1";
        ensure!(
            !av1 || metadata.get("lossy").is_some(),
            r#"refused: a lossless AV1 series (codec "av1" without "lossy"), decoded in the lab only"#
        );
        Ok(Self {
            av1,
            samples: Vec::new(),
        })
    }

    /// Copies of the samples one decode makes on the CPU: narrowed into its `Vec`, and for AV1 offset into `out` first.
    pub fn copies(&self) -> u64 {
        1 + u64::from(self.av1)
    }

    pub fn decode(&mut self, bytes: &[u8]) -> Result<Vec<u8>> {
        if self.av1 {
            self.payload(bytes)
        } else {
            self.codestream(bytes)
        }
    }

    /// Unclamped, unlike `htj2k_decoder.cpp`'s `pack`: a reversible codestream decodes in range. `docs/native/README.md` §8.4.
    fn codestream(&mut self, bytes: &[u8]) -> Result<Vec<u8>> {
        let (shape, n) = self
            .alone(htj2k_decode, bytes)
            .context("undecodable: htj2k")?;
        Ok(narrow(self.samples[..n].iter().copied(), shape.bits > 8))
    }

    /// Sample = coded value − offset, one grey plane: the lossy view's payload. `docs/av1/payload-format.md`.
    fn payload(&mut self, bytes: &[u8]) -> Result<Vec<u8>> {
        let p = parse(bytes).context("undecodable: av1 payload")?;
        let (pic, n) = self
            .alone(av1_decode, p.frame)
            .context("undecodable: dav1d")?;
        ensure!(
            pic.planes == 1,
            "undecodable: av1 payload: three planes: lossless AV1 colour, decoded in the lab only"
        );
        ensure!(
            pic.bits == p.depth,
            "undecodable: av1 payload: top stream {}-bit, header says {}",
            pic.bits,
            p.depth
        );
        let out: Vec<i32> = self.samples[..n]
            .iter()
            .map(|v| v.wrapping_sub(p.offset))
            .collect();
        Ok(narrow(out.into_iter(), p.wide()))
    }

    /// One unit or codestream decoded alone into `samples`, which grows to the first frame's size; its shape and length.
    fn alone(&mut self, decode: Decode, bytes: &[u8]) -> Result<(Shape, usize)> {
        loop {
            let mut shape = Shape::default();
            // SAFETY: both buffers outlive the call, which writes at most `samples.len()` values.
            let r = unsafe {
                decode(
                    bytes.as_ptr(),
                    bytes.len(),
                    self.samples.as_mut_ptr(),
                    self.samples.len(),
                    &mut shape,
                )
            };
            let n = shape.w as usize * shape.h as usize * shape.planes as usize;
            match r {
                0 => return Ok((shape, n)),
                -2 if n > self.samples.len() => self.samples.resize(n, 0),
                -3 => bail!("a layout neither grey 4:0:0 nor 4:4:4"),
                r => bail!("decode failed ({r})"),
            }
        }
    }
}

/// As the browser's typed array holds them: a byte a sample, or two little-endian over 8 bits.
fn narrow(samples: impl Iterator<Item = i32>, wide: bool) -> Vec<u8> {
    if wide {
        samples.flat_map(|v| (v as u16).to_le_bytes()).collect()
    } else {
        samples.map(|v| v as u8).collect()
    }
}

struct Payload<'a> {
    bits: i32,
    depth: i32,
    signed: bool,
    offset: i32,
    frame: &'a [u8],
}

impl Payload<'_> {
    /// Two bytes a sample when the samples leave a byte's type: `av1-frame.js`'s rule.
    fn wide(&self) -> bool {
        let fits_i8 = self.offset <= 128 && (1 << self.bits) - 1 - self.offset <= 127;
        self.bits > 8 || self.signed && !fits_i8
    }
}

/// One frame's payload, every refusal `av1-payload.js` makes, by its words; a lossless AV1 payload's by name.
fn parse(bytes: &[u8]) -> Result<Payload<'_>> {
    ensure!(
        bytes.len() >= 16,
        "{} bytes, under the 16-byte header",
        bytes.len()
    );
    let u32_at = |at: usize| u32::from_le_bytes(bytes[at..at + 4].try_into().unwrap());
    let [version, bits, depth, split, flags] = [0, 1, 2, 3, 4].map(|i| bytes[i] as i32);
    let (signed, offset, count) = (flags & 1 != 0, u32_at(8), u32_at(12));
    ensure!(version == 1, "version {version}, not 1");
    ensure!(flags & !3 == 0, "unknown flag bits {flags:#x}");
    ensure!(bytes[5..8] == [0; 3], "pad bytes not zero");
    ensure!(flags & 2 == 0, "rct: lossless AV1, decoded in the lab only");
    ensure!(
        split == 0,
        "split {split}: lossless AV1, decoded in the lab only"
    );
    ensure!(
        depth != 12,
        "depth 12: lossless AV1, decoded in the lab only"
    );
    ensure!([8, 10].contains(&depth), "depth {depth}, not 8 or 10");
    ensure!(offset == 0 || signed, "offset {offset} without signed");
    ensure!(bits <= depth, "bits {bits} over depth {depth}");
    ensure!(depth == 8 || bits > 8, "depth 10 for {bits} bits, not 8");
    ensure!(count == 1, "{count} frames, 1 expected");
    ensure!(bytes.len() >= 20, "frame lengths overrun the payload");
    let len = u32_at(16) as usize;
    ensure!(len <= bytes.len() - 20, "frame 0 overruns the payload");
    ensure!(
        len == bytes.len() - 20,
        "{} bytes past the last frame",
        bytes.len() - 20 - len
    );
    Ok(Payload {
        bits,
        depth,
        signed,
        offset: offset as i32,
        frame: &bytes[20..],
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::verify::{exact, Exact};
    use std::path::{Path, PathBuf};

    fn contract() -> PathBuf {
        Path::new(env!("CARGO_MANIFEST_DIR")).join("../../client/contract")
    }

    fn golden(name: &str) -> Vec<u8> {
        std::fs::read(contract().join("av1/payloads").join(format!("{name}.av1"))).expect(name)
    }

    fn av1() -> Decoder {
        Decoder::new(r#"{"codec": "av1", "lossy": {"q": 8, "g": 1, "depth": 10}}"#).unwrap()
    }

    /// **A signed payload is two bytes a sample exactly when its values leave −128…127**, as `av1-frame.js` and
    /// `ingest.py`'s `wide` type it (`docs/av1/payload-format.md` §Built, *Corrected 2026-10-30*).
    #[test]
    fn a_signed_payload_is_wide_when_its_values_leave_a_byte() {
        for (lo, hi) in [
            (-10, 200),
            (0, 200),
            (-200, 0),
            (-200, -100),
            (-129, -100),
            (-128, 127),
            (-5, 100),
        ] {
            let offset = if lo < 0 { -lo } else { 0 };
            let bits = 32 - ((hi + offset) as u32).leading_zeros().min(31) as i32;
            let p = Payload {
                bits,
                depth: 8,
                signed: true,
                offset,
                frame: &[],
            };
            assert_eq!(p.wide(), lo < -128 || hi > 127, "{lo}…{hi}");
        }
    }

    /// **Every committed frame digest the product decodes holds natively.** Both HTJ2K contract codestreams and every
    /// AV1 golden payload of the lossy view's form (grey, 8 or 10 bits, no split) with a `NAME.xxh3` decode here to
    /// samples whose XXH3-64 is that digest, as the browser's frame check computes it: 8 frames, the signed
    /// `lossy/s10` (offset 300) among them; the other 11 goldens are lossless AV1's and refused by name.
    /// `docs/FIXTURES.md` §Frame digests.
    #[test]
    fn every_committed_frame_decodes_to_its_digest() {
        let (mut htj2k, mut av1) = (Decoder::new("{}").unwrap(), av1());
        let (mut checked, mut lossless) = (0, 0);
        for dir in [
            "frames",
            "av1/payloads/plain",
            "av1/payloads/optimized",
            "av1/payloads/lossy",
        ] {
            let mut digests: Vec<_> = std::fs::read_dir(contract().join(dir))
                .unwrap()
                .map(|e| e.unwrap().path())
                .collect();
            digests.retain(|p| p.extension().is_some_and(|e| e == "xxh3"));
            for digest in digests {
                let want =
                    u64::from_str_radix(std::fs::read_to_string(&digest).unwrap().trim(), 16)
                        .unwrap();
                let (decoder, coded) = match digest.with_extension("j2c") {
                    j2c if j2c.exists() => (&mut htj2k, j2c),
                    _ => (&mut av1, digest.with_extension("av1")),
                };
                match decoder.decode(&std::fs::read(&coded).unwrap()) {
                    Ok(samples) => {
                        assert_eq!(
                            exact(&samples, Some(want)),
                            Exact::True,
                            "{}",
                            coded.display()
                        );
                        checked += 1;
                    }
                    Err(e) if format!("{e:#}").contains("lossless AV1") => lossless += 1,
                    Err(e) => panic!("{}: {e:#}", coded.display()),
                }
            }
        }
        assert_eq!((checked, lossless), (8, 11));
    }

    /// Every header and stream case `av1.test.mjs` refuses is refused here by the same words, before or after
    /// dav1d, a lossless AV1 payload's by name, a 4:2:0 unit with mid-grey chroma among them; and the decoder that
    /// refused them still decodes the next payload exactly.
    #[test]
    fn a_malformed_or_lossless_payload_is_refused_by_name() {
        let edit = |name: &str, edits: &[(usize, u8)]| {
            let mut b = golden(name);
            edits.iter().for_each(|&(at, v)| b[at] = v);
            b
        };
        let g10 = "plain/g10";
        let u32_at = |at: usize, v: u32| {
            let mut b = golden(g10);
            b[at..at + 4].copy_from_slice(&v.to_le_bytes());
            b
        };
        let grey420 = std::fs::read(contract().join("av1/grey420.av1")).unwrap();
        let header = [
            &[1u8, 8, 8, 0, 0, 0, 0, 0][..],
            &0u32.to_le_bytes(),
            &1u32.to_le_bytes(),
            &(grey420.len() as u32).to_le_bytes(),
        ]
        .concat();
        let cases = [
            (golden(g10)[..15].to_vec(), "under the 16-byte header"),
            (edit(g10, &[(0, 2)]), "version 2, not 1"),
            (edit(g10, &[(4, 4)]), "unknown flag bits 0x4"),
            (edit(g10, &[(6, 1)]), "pad bytes not zero"),
            (
                golden("optimized/c8"),
                "rct: lossless AV1, decoded in the lab only",
            ),
            (
                golden("optimized/g12"),
                "split 2: lossless AV1, decoded in the lab only",
            ),
            (
                golden("plain/g12"),
                "depth 12: lossless AV1, decoded in the lab only",
            ),
            (edit(g10, &[(2, 9)]), "depth 9, not 8 or 10"),
            (u32_at(8, 5), "offset 5 without signed"),
            (edit(g10, &[(1, 13)]), "bits 13 over depth 10"),
            (edit(g10, &[(1, 8)]), "depth 10 for 8 bits, not 8"),
            (u32_at(12, 2), "2 frames, 1 expected"),
            (u32_at(16, 1_000_000), "frame 0 overruns the payload"),
            (
                [golden(g10), vec![0]].concat(),
                "1 bytes past the last frame",
            ),
            (
                edit("plain/g8", &[(1, 10), (2, 10)]),
                "top stream 8-bit, header says 10",
            ),
            (
                golden("plain/c8"),
                "three planes: lossless AV1 colour, decoded in the lab only",
            ),
            (
                [header, grey420].concat(),
                "a layout neither grey 4:0:0 nor 4:4:4",
            ),
        ];
        let mut decoder = av1();
        for (bytes, want) in cases {
            let got = decoder
                .decode(&bytes)
                .map(|_| "decoded".to_string())
                .unwrap_or_else(|e| format!("{e:#}"));
            assert!(got.contains(want), "want {want:?}, got {got:?}");
        }
        let want = std::fs::read_to_string(contract().join("av1/payloads/plain/g10.xxh3")).unwrap();
        let samples = decoder.decode(&golden(g10)).unwrap();
        assert_eq!(
            exact(&samples, u64::from_str_radix(want.trim(), 16).ok()),
            Exact::True
        );
    }

    /// **A lossless AV1 series is refused by name before any frame**: codec `av1` without `lossy`; with it, and
    /// HTJ2K, a decoder is made.
    #[test]
    fn a_lossless_av1_series_is_refused_by_name() {
        let err = Decoder::new(r#"{"codec": "av1", "representation": "plain"}"#)
            .err()
            .expect("a lossless series decoded");
        assert!(
            format!("{err:#}").contains(
                r#"a lossless AV1 series (codec "av1" without "lossy"), decoded in the lab only"#
            ),
            "{err:#}"
        );
        assert!(Decoder::new(r#"{"codec": "htj2k"}"#).is_ok());
        av1();
    }
}
