// lab/rn-app/core/src/ffi.rs: each call answers a JSON string freed with rn_free, {"error": ...} on failure.
#include <stddef.h>
#include <stdint.h>

char *rn_open(const char *url, const char *cert_sha256, const char *metadata);
char *rn_want(const char *order);
char *rn_network_changed(void);
char *rn_events(uint32_t wait_ms);
char *rn_paint(uint32_t index, const char *display, uint32_t width, uint32_t height, double dpr, uint8_t *rgba, size_t len,
               const char *samples_path);
void rn_free(char *s);
