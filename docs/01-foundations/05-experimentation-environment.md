---
id: foundations-05
title: Setting up the experimentation environment
domain: A
status: draft
difficulty: beginner
prerequisites: [foundations-04]
platforms: [host, qemu-x86_64]
validation:
  host: passed
  qemu-x86_64: passed
evidence:
  host: "2026-12-29, Linux 7.0.0-48-generic x86_64; ShellCheck 0.11.0 clean, initramfs build and --dry-run executed; QEMU not installed"
  qemu-x86_64: "2026-12-30, QEMU 10.2.1 (first TCG, then KVM after joining the kvm group), host Linux 7.0.0-48-generic x86_64; guest kernel = Ubuntu linux-image-unsigned-7.0.0-48-generic 7.0.0-48.48 (bzImage sha256 af669224fdf6b40354f2d54ffa6f50bb56d2464aa73ae012b550e0b80c1fd4d3), BusyBox initramfs from make-initramfs.sh; details in Lab Status"
---

# Lesson 05 - Setting up the experimentation environment

## Overview

Install QEMU, build a tiny initramfs, and boot a kernel with a launch script
that cannot touch host storage.

## Learning Objectives

- Install QEMU and confirm the version.
- Build a minimal initramfs and inspect its contents.
- Boot a guest and exit it cleanly.

## Prerequisites

[Lesson 04](04-intro-qemu.md). Host packages: `qemu-system-x86`, `busybox-static`,
`cpio`, `gzip` (Debian/Ubuntu names; adapt for your distribution). A readable
x86-64 kernel image: distribution kernels in `/boot` are often root-only, so
copy one you are permitted to read, or use your own build. Do not change the
permissions of `/boot` for this lab.

## Theory

Direct kernel boot (`-kernel`, `-initrd`) skips firmware and bootloader and lets
QEMU load the kernel for you. It is the simplest repeatable launch and is
documented in `platforms/qemu/README.md`.
The launch script deliberately provides no disk, no shared folder, and only
user-mode networking.

## Hands-on Lab

!!! question "Predict"
    Which process will be PID 1 in the guest, and which filesystems will be mounted?

1. Install and check QEMU **(host)**:

    ```bash
    sudo apt install qemu-system-x86 busybox-static cpio
    qemu-system-x86_64 --version
    ```

2. Build the initramfs:

    ```bash
    mkdir -p ~/lab-artifacts
    platforms/qemu/make-initramfs.sh ~/lab-artifacts/initramfs.cpio.gz
    zcat ~/lab-artifacts/initramfs.cpio.gz | cpio -t 2>/dev/null | head
    ```

3. Preview, then run, the launch command (set `KERNEL` to a kernel image you may read):

    ```bash
    KERNEL=~/lab-artifacts/bzImage
    scripts/host/qemu-x86_64.sh --kernel "$KERNEL" --initrd ~/lab-artifacts/initramfs.cpio.gz --dry-run
    scripts/host/qemu-x86_64.sh --kernel "$KERNEL" --initrd ~/lab-artifacts/initramfs.cpio.gz
    ```

4. At the guest prompt, run `uname -r`. Exit with **Ctrl-A**, then **X**.

!!! success "Checkpoint"
    Guest output includes `initramfs: minimal userspace running as PID 1` followed by a
    shell prompt, and `uname -r` matches the kernel you supplied.

## How It Works

`make-initramfs.sh` copies a static BusyBox, links a few applets, and writes an
`/init` that mounts `proc`, `sysfs`, and `devtmpfs`. The kernel unpacks the
archive into RAM and runs `/init` as PID 1. `qemu-x86_64.sh` selects KVM when
`/dev/kvm` is writable and TCG otherwise, adds `console=ttyS0` so output reaches
your terminal, and `-no-reboot` so a panic exits instead of looping.

## Verification

| Check | Expected |
| --- | --- |
| `qemu-system-x86_64 --version` | Prints a version; record it |
| `--dry-run` | Prints one `qemu-system-x86_64 ...` command; starts nothing |
| Guest `cat /proc/cmdline` | Contains `console=ttyS0` |
| Guest `ls /proc` | Numbered process directories, showing PID 1 |

## Troubleshooting

| Symptom | Likely cause | Action |
| --- | --- | --- |
| `Not a readable file` | Kernel is root-only | Copy a kernel you may read; never run QEMU as root to work around it |
| No output after QEMU starts | Missing `console=ttyS0` or wrong kernel | Use the script, not a hand-typed command |
| `Kernel panic ... no init` | Initramfs not found or bad | Rebuild it; check `zcat ... \| cpio -t` shows `init` |
| Very slow boot | TCG fallback (`Accelerator: tcg`) | Normal without KVM; to enable it see below |
| Terminal seems stuck | Guest owns the console | Ctrl-A then X |

### Enabling KVM

`/dev/kvm` is normally `root:kvm` with mode `660`. Check
`ls -l /dev/kvm` and `id -nG`; if `kvm` is missing from your groups, run
`sudo usermod -aG kvm "$USER"`, then start a new login session (or `newgrp kvm`)
and verify with `test -r /dev/kvm -a -w /dev/kvm && echo usable`. The
`--dry-run` output should then say `Accelerator: kvm`. Do not `chmod 666 /dev/kvm`
or run QEMU as root. If `/dev/kvm` does not exist, the CPU or firmware lacks
(or has disabled) virtualization, or nested virtualization is off.

## Exercises

1. What stops this guest from writing to your disk?

    ??? success "Answer"
        The script passes no drive and no shared directory, so the guest has no device that reaches host storage.

2. Why does the script print the command before running it?

    ??? success "Answer"
        So you can see and record exactly what was run, which is part of reproducible evidence.

!!! quote "Reflect"
    Which parts of your environment would another person need in order to
    reproduce your result?

## Key Takeaways

- Direct kernel boot is the simplest reproducible start.
- Safety comes from what the VM is *not* given.
- Record QEMU version, accelerator, and image identities.

## Further Reading

- [QEMU system emulation invocation](https://www.qemu.org/docs/master/system/invocation.html)
- [BusyBox](https://busybox.net/)

## Lab Status

**Validated on the development host and in QEMU (not on hardware).**
Recorded on Linux 7.0.0-48-generic x86_64:

- *Validated on the development host:* ShellCheck 0.11.0 reported no issues for
  both scripts; `make-initramfs.sh` produced an initramfs listing `init` and the
  BusyBox applets; `qemu-x86_64.sh --dry-run` printed the expected command with
  the TCG accelerator (`/dev/kvm` was not accessible).
- *Validated in QEMU (2026-12-30):* QEMU 10.2.1, TCG accelerator (the user was
  not permitted to use `/dev/kvm`). Guest kernel: the Ubuntu
  `linux-image-unsigned-7.0.0-48-generic` 7.0.0-48.48 package, fetched with
  `apt download` and unpacked with `dpkg-deb -x` (no root); extracted `bzImage`
  sha256 `af669224fdf6b40354f2d54ffa6f50bb56d2464aa73ae012b550e0b80c1fd4d3`.
  The guest printed `initramfs: minimal userspace running as PID 1`, showed a
  shell, and `uname -r` returned `7.0.0-48-generic`; `cat /proc/cmdline` returned
  `console=ttyS0 panic=-1`. The guest was driven by scripted input and powered
  off with `poweroff -f` (exit code 0).
- *Validated in QEMU under KVM (2026-12-30):* after the user was added to the
  `kvm` group, the same `bzImage` and initramfs booted with
  `Accelerator: kvm`. The guest log reported `Hypervisor detected: KVM` and
  `kvm-clock`, `uname -r` returned `7.0.0-48-generic`, `/proc/cmdline` returned
  `console=ttyS0 panic=-1`, `lsmod` was empty, and the run exited with code 0.
  In guest-clock timestamps the kernel freed initmem (just before starting
  `/init`) at about 0.67 s under KVM versus about 2.4 s under TCG; one run each,
  so treat it as an illustration, not a benchmark. Scripted input and
  `poweroff -f` again.
- ***Not tested:*** the interactive **Ctrl-A, X** exit.
