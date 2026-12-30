# QEMU platform (x86-64)

Support files for the virtual-lab lessons in `docs/01-foundations/`.

| File | Purpose |
| --- | --- |
| `make-initramfs.sh` | Build a minimal BusyBox initramfs from the host's static `busybox` |
| `../../scripts/host/qemu-x86_64.sh` | Direct-kernel-boot launcher (no disks, user-mode networking) |

## Artifacts are not pinned yet

This milestone does not ship or download a kernel image, so there is no checksum
to publish. Use a kernel you may read (your own build or a distribution kernel
copied from `/boot`, or extracted without root from the distribution's
`linux-image-unsigned-*` package via `apt download` and `dpkg-deb -x`) and record its checksum yourself:

```bash
sha256sum ~/lab-artifacts/bzImage ~/lab-artifacts/initramfs.cpio.gz
```

Pinning a specific kernel and initramfs with verified checksums is deferred to
the kernel-build lesson. Never use a checksum from this repository for a file
it does not name.

## Status

Scripts: ShellCheck clean; a QEMU 10.2.1 (TCG) boot of an Ubuntu 7.0.0-48
kernel plus this initramfs was exercised on 2026-12-30 (see the Lesson 05 Lab
Status). The boot was repeated with KVM acceleration. The interactive Ctrl-A X exit was not tested.
