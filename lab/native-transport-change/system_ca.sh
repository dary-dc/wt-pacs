#!/usr/bin/env bash
# CA_PEM into the booted emulator's system trust store for every app started after it, Android 14's APEX store
# included: a tmpfs copy bound over both stores in the zygotes' mount namespaces. The device is left unrooted.
# docs/transport/evidence/native-transport-arms.md §12.5's limits. usage: system_ca.sh CA_PEM
set -euo pipefail
name="$(openssl x509 -subject_hash_old -noout -in "$1").0"
adb root > /dev/null && adb wait-for-device
adb push "$1" "/data/local/tmp/$name" > /dev/null
adb shell sh -s << EOF2
set -e
rm -rf /data/local/tmp/cacerts && mkdir /data/local/tmp/cacerts
cp /apex/com.android.conscrypt/cacerts/* /data/local/tmp/cacerts/
cp /data/local/tmp/$name /data/local/tmp/cacerts/
mount -t tmpfs tmpfs /system/etc/security/cacerts
cp /data/local/tmp/cacerts/* /system/etc/security/cacerts/
chown root:root /system/etc/security/cacerts/*
chmod 644 /system/etc/security/cacerts/*
chcon u:object_r:system_file:s0 /system/etc/security/cacerts /system/etc/security/cacerts/*
mount --bind /system/etc/security/cacerts /apex/com.android.conscrypt/cacerts
for z in \$(pidof zygote zygote64); do
  nsenter --mount=/proc/\$z/ns/mnt -- mount --bind /system/etc/security/cacerts /apex/com.android.conscrypt/cacerts
done
ls /apex/com.android.conscrypt/cacerts/$name
EOF2
adb unroot > /dev/null; sleep 3; adb wait-for-device
echo "system CA $name"
