//! The trial's series: 12-bit ramps, one per slice, made the same way by `lab/valdi-app/verdict.mjs`.
use native_client::paint::{Display, Frame, Function, Photometric, View, Voi};

pub const SLICES: u32 = 32;
pub const SIDE: u32 = 256;

/// Little-endian 16-bit samples: `(16 x + y + 128 slice) mod 4096`.
pub fn slice(i: u32) -> Vec<u8> {
    (0..SIDE * SIDE).map(|k| (((k % SIDE) * 16 + k / SIDE + i * 128) % 4096) as u16).flat_map(u16::to_le_bytes).collect()
}

pub fn frame(samples: &[u8]) -> Frame<'_> {
    Frame { pixels: samples, width: SIDE, height: SIDE, bits: 12, components: 1, signed: false }
}

/// As JSON in `verdict.mjs`: MONOCHROME2, window 2048/4096 linear, zoom 1 with no fit.
pub fn display() -> Display {
    Display {
        photometric: Photometric::Monochrome2,
        invert: false,
        slope: 1.0,
        intercept: 0.0,
        voi: Some(Voi { center: 2048.0, width: 4096.0, function: Function::Linear }),
        view: View { fit: false, zoom: 1.0, pan_x: 0.0, pan_y: 0.0, rotate: 0, flip_h: false, flip_v: false },
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// A sample lands where verdict.mjs's `frame(slice)` puts it: row-major, little-endian, `(16 x + y + 128 slice) mod 4096`.
    #[test]
    fn samples_follow_the_formula_verdict_uses() {
        let s = slice(3);
        let at = |x: u32, y: u32| u16::from_le_bytes([s[2 * (y * SIDE + x) as usize], s[2 * (y * SIDE + x) as usize + 1]]);
        assert_eq!(s.len(), (2 * SIDE * SIDE) as usize);
        assert_eq!(at(0, 0), 384);
        assert_eq!(at(5, 7), (80 + 7 + 384) % 4096);
        assert_eq!(at(255, 255), ((255 * 16 + 255 + 384) % 4096) as u16);
    }
}
