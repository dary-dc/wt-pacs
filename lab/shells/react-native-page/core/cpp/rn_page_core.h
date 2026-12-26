// The Rust core's C calls: core/rust/src/lib.rs. Every char* answer is freed with rp_free.
#pragma once
#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif
char *rp_open(const char *url, const char *cert, const char *metadata, const char *mutant);
char *rp_want(const char *order);
char *rp_events(uint32_t wait_ms);
const void *rp_frame(uint32_t index, const uint8_t **data, size_t *len);
void rp_frame_free(const void *handle);
size_t rp_frame_address(uint32_t index);
uint64_t rp_xxh3(const uint8_t *data, size_t len);
char *rp_write(const char *name, const char *text);
void rp_free(char *s);
#ifdef __cplusplus
}
#endif
