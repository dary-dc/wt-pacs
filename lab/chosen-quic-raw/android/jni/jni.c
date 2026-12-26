// net.wtpacs.chosenquicraw.Quic's native half: each call passes through to conn.h.
#include <jni.h>
#include <stdlib.h>

#include "conn.h"

#define QUIC(name) Java_net_wtpacs_chosenquicraw_Quic_##name

static jbyteArray bytes(JNIEnv *env, const uint8_t *data, size_t len) {
    jbyteArray out = (*env)->NewByteArray(env, (jsize)len);
    (*env)->SetByteArrayRegion(env, out, 0, (jsize)len, (const jbyte *)data);
    return out;
}

JNIEXPORT jint JNICALL QUIC(socket)(JNIEnv *env, jobject self) { return conn_socket(); }

JNIEXPORT jlong JNICALL QUIC(dial)(JNIEnv *env, jobject self, jstring name, jstring ip, jint port, jstring ca, jint fd,
                                   jint timeout_ms) {
    const char *n = (*env)->GetStringUTFChars(env, name, NULL), *i = (*env)->GetStringUTFChars(env, ip, NULL),
               *r = (*env)->GetStringUTFChars(env, ca, NULL);
    struct conn *c = conn_dial(n, i, port, r, fd, timeout_ms);
    (*env)->ReleaseStringUTFChars(env, name, n);
    (*env)->ReleaseStringUTFChars(env, ip, i);
    (*env)->ReleaseStringUTFChars(env, ca, r);
    return (jlong)(intptr_t)c;
}

JNIEXPORT jboolean JNICALL QUIC(established)(JNIEnv *env, jobject self, jlong c) {
    return conn_established((struct conn *)(intptr_t)c) ? JNI_TRUE : JNI_FALSE;
}

JNIEXPORT jint JNICALL QUIC(send)(JNIEnv *env, jobject self, jlong c, jbyteArray data) {
    jsize len = (*env)->GetArrayLength(env, data);
    jbyte *buf = (*env)->GetByteArrayElements(env, data, NULL);
    int rc = conn_send((struct conn *)(intptr_t)c, (const uint8_t *)buf, (size_t)len);
    (*env)->ReleaseByteArrayElements(env, data, buf, JNI_ABORT);
    return rc;
}

JNIEXPORT jbyteArray JNICALL QUIC(next)(JNIEnv *env, jobject self, jlong c, jint timeout_ms) {
    size_t len = 0;
    uint8_t *data = conn_next((struct conn *)(intptr_t)c, timeout_ms, &len);
    if (!data) return NULL;
    jbyteArray out = bytes(env, data, len);
    free(data);
    return out;
}

JNIEXPORT jbyteArray JNICALL QUIC(control)(JNIEnv *env, jobject self, jlong c) {
    size_t len = 0;
    uint8_t *data = conn_control((struct conn *)(intptr_t)c, &len);
    jbyteArray out = bytes(env, data, len);
    free(data);
    return out;
}

JNIEXPORT jbyteArray JNICALL QUIC(peerCert)(JNIEnv *env, jobject self, jlong c) {
    size_t len = 0;
    const uint8_t *der = conn_peer_cert((struct conn *)(intptr_t)c, &len);
    return bytes(env, der, len);
}

JNIEXPORT jint JNICALL QUIC(migrate)(JNIEnv *env, jobject self, jlong c, jint fd) {
    return conn_migrate((struct conn *)(intptr_t)c, fd);
}

JNIEXPORT jstring JNICALL QUIC(info)(JNIEnv *env, jobject self, jlong c) {
    char *json = conn_info((struct conn *)(intptr_t)c);
    jstring out = (*env)->NewStringUTF(env, json);
    free(json);
    return out;
}

JNIEXPORT void JNICALL QUIC(close)(JNIEnv *env, jobject self, jlong c) { conn_close((struct conn *)(intptr_t)c); }
