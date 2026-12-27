// One wt-pacs/1 connection over quiche's C API, driven by its caller's thread; docs/app/evidence/chosen-quic-raw.md.
#pragma once
#include <stddef.h>
#include <stdint.h>

struct conn;

// An IPv4 UDP socket bound to any address and an ephemeral port, or -1.
int conn_socket(void);

// Handshakes from the bound UDP socket `fd` (taken over) with the peer checked against the roots in `ca_path`.
// Never NULL; conn_info says whether it opened and why not.
struct conn *conn_dial(const char *server_name, const char *ip, int port, const char *ca_path, int fd, int timeout_ms);
int conn_established(const struct conn *c);
int conn_send(struct conn *c, const uint8_t *buf, size_t len);
// The next server stream to end, malloc'd, or NULL when none ends within timeout_ms or the connection closed.
uint8_t *conn_next(struct conn *c, int timeout_ms, size_t *len);
// What the server wrote on the control stream since the last call, malloc'd.
uint8_t *conn_control(struct conn *c, size_t *len);
const uint8_t *conn_peer_cert(const struct conn *c, size_t *len);
// Moves the connection to the bound UDP socket `fd` (taken over), keeping the old one open to read.
int conn_migrate(struct conn *c, int fd);
// JSON, malloc'd.
char *conn_info(struct conn *c);
void conn_close(struct conn *c);
