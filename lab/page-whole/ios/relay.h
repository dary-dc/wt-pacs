// lab/loopback-relay/src/ios.rs; the strings are copied before relay_start returns.
#include <stdint.h>
int32_t relay_start(const char *server, const char *cert_sha256, const char *key, uint64_t network);
void relay_network_changed(uint64_t network);
void relay_stop(void);
