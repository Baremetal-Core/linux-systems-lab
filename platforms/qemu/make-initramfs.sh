#!/usr/bin/env bash
# Build a tiny initramfs (BusyBox shell + /proc, /sys, /dev) from the host's
# statically linked busybox. Writes only the output file you name; never
# touches block devices.
set -euo pipefail

if [ $# -ne 1 ]; then
    echo "Usage: ${0##*/} OUTPUT.cpio.gz" >&2
    exit 2
fi
output="$1"
if [ -e "$output" ]; then
    echo "Refusing to overwrite existing file: $output" >&2
    exit 1
fi
for tool in busybox cpio gzip; do
    command -v "$tool" >/dev/null 2>&1 || { echo "Missing tool: $tool" >&2; exit 1; }
done
busybox_path="$(command -v busybox)"
if ldd "$busybox_path" >/dev/null 2>&1; then
    echo "$busybox_path is dynamically linked; install a static BusyBox" \
         "(Debian/Ubuntu: busybox-static)." >&2
    exit 1
fi

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
mkdir -p "$work"/{bin,proc,sys,dev,etc,tmp}
cp "$busybox_path" "$work/bin/busybox"
for applet in sh ls cat mount uname dmesg ps lsmod mkdir echo sleep poweroff; do
    ln -s busybox "$work/bin/$applet"
done
cat > "$work/init" <<'INIT'
#!/bin/sh
mount -t proc proc /proc
mount -t sysfs sysfs /sys
mount -t devtmpfs devtmpfs /dev
echo "initramfs: minimal userspace running as PID $$"
echo "Kernel command line: $(cat /proc/cmdline)"
exec /bin/sh
INIT
chmod +x "$work/init"
(cd "$work" && find . | cpio --quiet -o -H newc | gzip -9) > "$output"
echo "Wrote $output ($(wc -c < "$output") bytes)"
