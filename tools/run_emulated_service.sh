#!/bin/sh
# Run an extracted panel daemon under qemu-arm in a private mount namespace and
# record the sockets it creates. Nothing outside SYSDIR is touched, and no device
# or network peer is contacted.
#
# Usage:
#   SYSDIR=/path/to/extracted/squashfs ROOT=<same-or-copy> sh run_emulated_service.sh
#
# Prerequisites: root (or a mount namespace you can create), qemu-user-static,
# and an extracted firmware squashfs. The service writes only under SYSDIR.
set -e
: "${SYSDIR:?set SYSDIR to the extracted squashfs root}"
BIN="$SYSDIR/bin"
PROG="${PROG:-property_service}"
shift 2>/dev/null || true

mount -t tmpfs tmpfs "$SYSDIR/dev"
mkdir -p "$SYSDIR/dev/socket" "$SYSDIR/proc" "$SYSDIR/tmp" "$SYSDIR/var/run" "$SYSDIR/data/storage"
mknod "$SYSDIR/dev/urandom" c 1 9 2>/dev/null || true
mount -t proc proc "$SYSDIR/proc"

if [ "$PROG" = "property_service" ]; then
    QEMU_STRACE=/tmp/ps.strace qemu-arm-static -L "$SYSDIR" "$BIN/property_service" \
        -i "$SYSDIR/etc/build.prop" -p "$SYSDIR/data/storage/prop.dat" &
else
    QEMU_STRACE=/tmp/ps.strace qemu-arm-static -L "$SYSDIR" "$BIN/$PROG" &
fi
SVC=$!
sleep 2

echo "=== unix listeners ==="
ss -xlp | grep -iE "prop|lanbox|sys" || echo "(none)"
echo "=== tcp listeners ==="
ss -ltnp | grep -iE "qemu|$PROG" || echo "(none)"
echo "=== socket syscalls ==="
grep -E "socket\(|bind\(|listen\(|sendto\(" /tmp/ps.strace || echo "(none)"

kill "$SVC" 2>/dev/null || true
umount "$SYSDIR/proc" 2>/dev/null || true
umount "$SYSDIR/dev" 2>/dev/null || true
