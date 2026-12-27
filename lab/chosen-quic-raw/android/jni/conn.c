#include "conn.h"

#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <time.h>
#include <unistd.h>

#include <quiche.h>

#define MAX_SOCKETS 4
#define MAX_STREAMS 4096
#define MAX_DATAGRAM 1350
#define CONTROL_STREAM 0

struct buffer {
    uint8_t *data;
    size_t len, cap;
};

struct stream {
    uint64_t id;
    struct buffer bytes;
};

struct sock {
    int fd;
    struct sockaddr_storage local;
    socklen_t local_len;
};

struct conn {
    quiche_config *config;
    quiche_conn *q;
    struct sock socks[MAX_SOCKETS];
    int nsocks;
    struct sockaddr_in peer;
    struct stream open[MAX_STREAMS];
    int nopen;
    struct buffer *ended;
    size_t nended, ended_cap, ended_head;
    struct buffer control;
    struct buffer events;
    int sent_on[MAX_SOCKETS], read_on[MAX_SOCKETS];
};

static void append(struct buffer *b, const void *data, size_t len) {
    if (b->len + len > b->cap) {
        b->cap = (b->len + len) * 2;
        b->data = realloc(b->data, b->cap);
    }
    memcpy(b->data + b->len, data, len);
    b->len += len;
}

// Events are JSON strings: no quote or backslash in `fmt`'s output.
static void note(struct conn *c, const char *fmt, ...) {
    char line[256];
    va_list args;
    va_start(args, fmt);
    int n = vsnprintf(line, sizeof line, fmt, args);
    va_end(args);
    if (n < 0) return;
    if (c->events.len) append(&c->events, ",", 1);
    append(&c->events, "\"", 1);
    append(&c->events, line, strlen(line));
    append(&c->events, "\"", 1);
}

static int64_t now_ms(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return (int64_t)t.tv_sec * 1000 + t.tv_nsec / 1000000;
}

static int port_of(const struct sockaddr_storage *a) { return ntohs(((const struct sockaddr_in *)a)->sin_port); }

static int add_socket(struct conn *c, int fd) {
    if (c->nsocks == MAX_SOCKETS) return -1;
    struct sock *s = &c->socks[c->nsocks];
    s->fd = fd;
    s->local_len = sizeof s->local;
    if (getsockname(fd, (struct sockaddr *)&s->local, &s->local_len) != 0) return -1;
    fcntl(fd, F_SETFL, fcntl(fd, F_GETFL) | O_NONBLOCK);
    note(c, "socket %d: local port %d", c->nsocks, port_of(&s->local));
    return c->nsocks++;
}

static void flush(struct conn *c) {
    uint8_t out[MAX_DATAGRAM];
    quiche_send_info info;
    for (;;) {
        ssize_t n = quiche_conn_send(c->q, out, sizeof out, &info);
        if (n == QUICHE_ERR_DONE) return;
        if (n < 0) return note(c, "send: quiche error %zd", n);
        int i = c->nsocks - 1;
        while (i > 0 && port_of(&c->socks[i].local) != port_of(&info.from)) i--;
        if (sendto(c->socks[i].fd, out, n, 0, (struct sockaddr *)&info.to, info.to_len) == n) c->sent_on[i]++;
    }
}

static struct stream *stream_for(struct conn *c, uint64_t id) {
    for (int i = 0; i < c->nopen; i++)
        if (c->open[i].id == id) return &c->open[i];
    if (c->nopen == MAX_STREAMS) return NULL;
    c->open[c->nopen] = (struct stream){.id = id};
    return &c->open[c->nopen++];
}

static void end_stream(struct conn *c, struct stream *s) {
    if (c->nended == c->ended_cap) {
        c->ended_cap = c->ended_cap ? c->ended_cap * 2 : 64;
        c->ended = realloc(c->ended, c->ended_cap * sizeof *c->ended);
    }
    c->ended[c->nended++] = s->bytes;
    *s = c->open[--c->nopen];
}

static void read_streams(struct conn *c) {
    static uint8_t chunk[65536];
    quiche_stream_iter *it = quiche_conn_readable(c->q);
    uint64_t id;
    while (quiche_stream_iter_next(it, &id)) {
        struct stream *s = id == CONTROL_STREAM ? NULL : stream_for(c, id);
        for (;;) {
            bool fin = false;
            uint64_t code = 0;
            ssize_t n = quiche_conn_stream_recv(c->q, id, chunk, sizeof chunk, &fin, &code);
            if (n < 0) {
                if (n != QUICHE_ERR_DONE) note(c, "stream %llu: quiche error %zd code %llu", (unsigned long long)id, n,
                                               (unsigned long long)code);
                break;
            }
            if (id == CONTROL_STREAM) append(&c->control, chunk, n);
            else if (s) append(&s->bytes, chunk, n);
            if (fin) {
                if (s) end_stream(c, s);
                break;
            }
        }
    }
    quiche_stream_iter_free(it);
}

static void path_events(struct conn *c) {
    quiche_path_event *ev;
    while ((ev = quiche_conn_path_event_next(c->q))) {
        struct sockaddr_storage local, peer;
        socklen_t local_len = sizeof local, peer_len = sizeof peer;
        enum quiche_path_event_type type = quiche_path_event_type(ev);
        const char *names[] = {"new", "validated", "failed validation", "closed", "reused source id", "peer migrated",
                               "pmtu updated"};
        if (type == QUICHE_PATH_EVENT_NEW) quiche_path_event_new(ev, &local, &local_len, &peer, &peer_len);
        else if (type == QUICHE_PATH_EVENT_VALIDATED) quiche_path_event_validated(ev, &local, &local_len, &peer, &peer_len);
        else if (type == QUICHE_PATH_EVENT_FAILED_VALIDATION)
            quiche_path_event_failed_validation(ev, &local, &local_len, &peer, &peer_len);
        else if (type == QUICHE_PATH_EVENT_CLOSED) quiche_path_event_closed(ev, &local, &local_len, &peer, &peer_len);
        else if (type == QUICHE_PATH_EVENT_PEER_MIGRATED)
            quiche_path_event_peer_migrated(ev, &local, &local_len, &peer, &peer_len);
        else local.ss_family = peer.ss_family = AF_UNSPEC;
        if (local.ss_family == AF_UNSPEC) note(c, "path event: %s", type < 7 ? names[type] : "?");
        else note(c, "path event: %s, local port %d", type < 7 ? names[type] : "?", port_of(&local));
        quiche_path_event_free(ev);
    }
}

// Sends what is due, then waits up to `wait_ms` (and quiche's timer) for packets and takes them in.
static void pump(struct conn *c, int wait_ms) {
    if (wait_ms < 0) wait_ms = 0;
    flush(c);
    uint64_t timer = quiche_conn_timeout_as_millis(c->q);
    int wait = timer < (uint64_t)wait_ms ? (int)timer : wait_ms;
    struct pollfd fds[MAX_SOCKETS];
    for (int i = 0; i < c->nsocks; i++) fds[i] = (struct pollfd){.fd = c->socks[i].fd, .events = POLLIN};
    int ready = poll(fds, c->nsocks, wait);
    if (ready == 0 && timer <= (uint64_t)wait_ms) quiche_conn_on_timeout(c->q);
    for (int i = 0; ready > 0 && i < c->nsocks; i++) {
        if (!(fds[i].revents & POLLIN)) continue;
        uint8_t in[65536];
        struct sockaddr_storage from;
        socklen_t from_len = sizeof from;
        ssize_t n;
        while ((n = recvfrom(c->socks[i].fd, in, sizeof in, 0, (struct sockaddr *)&from, &from_len)) > 0) {
            quiche_recv_info info = {(struct sockaddr *)&from, from_len, (struct sockaddr *)&c->socks[i].local,
                                     c->socks[i].local_len};
            if (quiche_conn_recv(c->q, in, n, &info) >= 0) c->read_on[i]++;
            from_len = sizeof from;
        }
    }
    read_streams(c);
    path_events(c);
    flush(c);
}

int conn_socket(void) {
    int fd = socket(AF_INET, SOCK_DGRAM, 0);
    struct sockaddr_in any = {.sin_family = AF_INET};
    if (fd >= 0 && bind(fd, (struct sockaddr *)&any, sizeof any) != 0) {
        close(fd);
        return -1;
    }
    return fd;
}

// A move needs a spare id of ours at the server as well as one of the server's here.
static void offer_ids(struct conn *c) {
    while (quiche_conn_scids_left(c->q) > 0) {
        uint8_t id[16], token[16];
        uint64_t seq;
        arc4random_buf(id, sizeof id);
        arc4random_buf(token, sizeof token);
        if (quiche_conn_new_scid(c->q, id, sizeof id, token, false, &seq) != 0) break;
    }
}

struct conn *conn_dial(const char *server_name, const char *ip, int port, const char *ca_path, int fd, int timeout_ms) {
    struct conn *c = calloc(1, sizeof *c);
    c->config = quiche_config_new(QUICHE_PROTOCOL_VERSION);
    static const uint8_t alpn[] = "\x09wt-pacs/1";
    quiche_config_set_application_protos(c->config, alpn, sizeof alpn - 1);
    quiche_config_verify_peer(c->config, true);
    if (quiche_config_load_verify_locations_from_file(c->config, ca_path) != 0) note(c, "the roots did not load");
    quiche_config_set_max_idle_timeout(c->config, 30000);
    quiche_config_set_max_recv_udp_payload_size(c->config, 65527);
    quiche_config_set_initial_max_data(c->config, 256u << 20);
    quiche_config_set_initial_max_stream_data_bidi_local(c->config, 1u << 20);
    quiche_config_set_initial_max_stream_data_uni(c->config, 64u << 20);
    quiche_config_set_initial_max_streams_uni(c->config, 1000);
    quiche_config_set_active_connection_id_limit(c->config, 4);
    c->peer = (struct sockaddr_in){.sin_family = AF_INET, .sin_port = htons(port)};
    inet_pton(AF_INET, ip, &c->peer.sin_addr);
    if (add_socket(c, fd) < 0) {
        note(c, "socket: errno %d", errno);
        return c;
    }
    uint8_t scid[16];
    arc4random_buf(scid, sizeof scid);
    c->q = quiche_connect(server_name, scid, sizeof scid, (struct sockaddr *)&c->socks[0].local, c->socks[0].local_len,
                          (struct sockaddr *)&c->peer, sizeof c->peer, c->config);
    int64_t deadline = now_ms() + timeout_ms;
    while (!quiche_conn_is_established(c->q) && !quiche_conn_is_closed(c->q) && now_ms() < deadline) pump(c, 100);
    if (quiche_conn_is_established(c->q)) offer_ids(c);
    return c;
}

int conn_established(const struct conn *c) { return c->q && quiche_conn_is_established(c->q); }

int conn_send(struct conn *c, const uint8_t *buf, size_t len) {
    uint64_t code = 0;
    size_t sent = 0;
    while (sent < len && !quiche_conn_is_closed(c->q)) {
        ssize_t n = quiche_conn_stream_send(c->q, CONTROL_STREAM, buf + sent, len - sent, false, &code);
        if (n > 0) sent += n;
        else if (n != QUICHE_ERR_DONE) return (int)n;
        pump(c, n > 0 ? 0 : 10);
    }
    flush(c);
    return sent == len ? 0 : -1;
}

uint8_t *conn_next(struct conn *c, int timeout_ms, size_t *len) {
    int64_t deadline = now_ms() + timeout_ms;
    while (c->ended_head == c->nended && c->q && !quiche_conn_is_closed(c->q) && now_ms() < deadline)
        pump(c, (int)(deadline - now_ms()));
    if (c->ended_head == c->nended) return NULL;
    struct buffer b = c->ended[c->ended_head++];
    *len = b.len;
    return b.data ? b.data : malloc(1);
}

uint8_t *conn_control(struct conn *c, size_t *len) {
    uint8_t *out = malloc(c->control.len + 1);
    memcpy(out, c->control.data ? c->control.data : (uint8_t *)"", c->control.len);
    *len = c->control.len;
    c->control.len = 0;
    return out;
}

const uint8_t *conn_peer_cert(const struct conn *c, size_t *len) {
    const uint8_t *der = NULL;
    *len = 0;
    if (c->q) quiche_conn_peer_cert(c->q, &der, len);
    return der;
}

int conn_migrate(struct conn *c, int fd) {
    int i = add_socket(c, fd);
    if (i < 0) return -1;
    note(c, "migrate: %zu spare server ids, %zu of ours active", quiche_conn_available_dcids(c->q), quiche_conn_active_scids(c->q));
    uint64_t seq = 0;
    int rc = quiche_conn_migrate_source(c->q, (struct sockaddr *)&c->socks[i].local, c->socks[i].local_len, &seq);
    note(c, "migrate_source to local port %d: %d, path %llu", port_of(&c->socks[i].local), rc, (unsigned long long)seq);
    pump(c, 0);
    return rc;
}

static void error_json(struct buffer *b, const char *who, bool is_app, uint64_t code, const uint8_t *reason, size_t len) {
    char head[96];
    snprintf(head, sizeof head, ",\"%s\":{\"app\":%s,\"code\":%llu,\"reason\":\"", who, is_app ? "true" : "false",
             (unsigned long long)code);
    append(b, head, strlen(head));
    for (size_t i = 0; i < len; i++)
        if (reason[i] >= 0x20 && reason[i] < 0x7f && reason[i] != '"' && reason[i] != '\\') append(b, &reason[i], 1);
    append(b, "\"}", 2);
}

char *conn_info(struct conn *c) {
    struct buffer b = {0};
    char head[256];
    const uint8_t *alpn = NULL;
    size_t alpn_len = 0;
    if (c->q) quiche_conn_application_proto(c->q, &alpn, &alpn_len);
    snprintf(head, sizeof head, "{\"established\":%s,\"closed\":%s,\"timed_out\":%s,\"alpn\":\"%.*s\"",
             conn_established(c) ? "true" : "false", c->q && quiche_conn_is_closed(c->q) ? "true" : "false",
             c->q && quiche_conn_is_timed_out(c->q) ? "true" : "false", (int)alpn_len, alpn ? (const char *)alpn : "");
    append(&b, head, strlen(head));
    bool is_app;
    uint64_t code;
    const uint8_t *reason;
    size_t len;
    if (c->q && quiche_conn_local_error(c->q, &is_app, &code, &reason, &len)) error_json(&b, "local_error", is_app, code, reason, len);
    if (c->q && quiche_conn_peer_error(c->q, &is_app, &code, &reason, &len)) error_json(&b, "peer_error", is_app, code, reason, len);
    append(&b, ",\"sockets\":[", 12);
    for (int i = 0; i < c->nsocks; i++) {
        snprintf(head, sizeof head, "%s{\"local_port\":%d,\"datagrams_sent\":%d,\"datagrams_read\":%d}", i ? "," : "",
                 port_of(&c->socks[i].local), c->sent_on[i], c->read_on[i]);
        append(&b, head, strlen(head));
    }
    append(&b, "],\"events\":[", 12);
    if (c->events.len) append(&b, c->events.data, c->events.len);
    append(&b, "]}", 3);
    return (char *)b.data;
}

void conn_close(struct conn *c) {
    if (c->q && !quiche_conn_is_closed(c->q)) {
        quiche_conn_close(c->q, true, 0, (const uint8_t *)"done", 4);
        int64_t deadline = now_ms() + 200;
        while (!quiche_conn_is_closed(c->q) && now_ms() < deadline) pump(c, 50);
    }
    for (int i = 0; i < c->nsocks; i++) close(c->socks[i].fd);
    for (size_t i = c->ended_head; i < c->nended; i++) free(c->ended[i].data);
    for (int i = 0; i < c->nopen; i++) free(c->open[i].bytes.data);
    free(c->ended);
    free(c->control.data);
    free(c->events.data);
    if (c->q) quiche_conn_free(c->q);
    quiche_config_free(c->config);
    free(c);
}
