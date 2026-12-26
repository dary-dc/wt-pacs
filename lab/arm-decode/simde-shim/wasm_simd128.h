// OpenJPH's *_wasm.cpp kernels, unchanged, over SIMDe's WebAssembly SIMD128 (NEON on Arm): lab/arm-decode/README.md.
// SIMDe 0.8.4 lacks the *_const and *_shuffle forms the kernels use; they are completed here.
#pragma once
#include <stdint.h>
#define SIMDE_ENABLE_NATIVE_ALIASES
#include <simde/wasm/simd128.h>

#define wasm_i8x16_const simde_wasm_i8x16_make
#define wasm_i16x8_const simde_wasm_i16x8_make
#define wasm_u16x8_const simde_wasm_u16x8_make
#define wasm_i32x4_const simde_wasm_i32x4_make
#define wasm_u32x4_const simde_wasm_u32x4_make
#define wasm_i64x2_const simde_wasm_i64x2_make
#define wasm_u64x2_const simde_wasm_u64x2_make

// Lane indices into a:b, as WebAssembly's shuffle takes them; needs clang or GCC 12 and later.
typedef int8_t arm_decode_i8 __attribute__((vector_size(16)));
typedef int16_t arm_decode_i16 __attribute__((vector_size(16)));
typedef int32_t arm_decode_i32 __attribute__((vector_size(16)));
typedef int64_t arm_decode_i64 __attribute__((vector_size(16)));
#define arm_decode_shuffle(T, a, b, ...) \
  ((simde_v128_t)__builtin_shufflevector((T)(simde_v128_t)(a), (T)(simde_v128_t)(b), __VA_ARGS__))
#define wasm_i8x16_shuffle(a, b, ...) arm_decode_shuffle(arm_decode_i8, a, b, __VA_ARGS__)
#define wasm_i16x8_shuffle(a, b, ...) arm_decode_shuffle(arm_decode_i16, a, b, __VA_ARGS__)
#define wasm_i32x4_shuffle(a, b, ...) arm_decode_shuffle(arm_decode_i32, a, b, __VA_ARGS__)
#define wasm_i64x2_shuffle(a, b, ...) arm_decode_shuffle(arm_decode_i64, a, b, __VA_ARGS__)

#ifdef ARM_DECODE_BREAK_KERNEL
#undef wasm_i32x4_add
#define wasm_i32x4_add(a, b) simde_wasm_i32x4_sub(a, b)
#endif
