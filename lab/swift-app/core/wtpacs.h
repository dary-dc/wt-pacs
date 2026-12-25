// The Compose app's Rust core as plain C calls (lab/swift-app/core/src/lib.rs). Each returns true on success; *text,
// when set, is the answer or the failure's reason, freed with wtpacs_free.
#include <stdbool.h>
#include <stdint.h>

bool wtpacs_open(const char *url, const char *cert_sha256, const char *metadata, const char *files, char **text);
bool wtpacs_show(uint32_t index, uint32_t reach, char **text);
bool wtpacs_state(char **text);
bool wtpacs_events(uint32_t wait_ms, char **text);
bool wtpacs_paint(uint32_t index, const char *keep, char **text);
bool wtpacs_attach_layer(void *layer, uint32_t width, uint32_t height, char **text);
double wtpacs_since_open(void);
void wtpacs_free(char *text);
