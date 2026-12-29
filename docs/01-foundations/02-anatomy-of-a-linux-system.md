---
id: foundations-02
title: Anatomy of a Linux computing system
domain: A
status: draft
difficulty: beginner
prerequisites: [foundations-01]
platforms: [host]
validation:
  host: not-tested
---

# Lesson 02 - Anatomy of a Linux computing system

## Overview

Follow the chain from power-on to a login prompt and learn which layer owns
which responsibility, so later lessons can place every tool in context.

## Learning Objectives

- Order the boot stages and state what each hands to the next.
- Distinguish kernel image, initramfs, root filesystem, and PID 1.
- Find evidence of the boot path from a running host.

## Prerequisites

[Lesson 01](01-intro-linux-systems.md).

## Theory

```mermaid
flowchart LR
  P[Power on] --> F[Firmware: UEFI/BIOS or ROM code]
  F --> B[Bootloader: GRUB, U-Boot]
  B --> K[Kernel + initramfs]
  K --> R[Root filesystem mounted]
  R --> I[PID 1: init/systemd]
  I --> S[Services and login]
```

| Stage | Responsibility | Typical artifact |
| --- | --- | --- |
| Firmware | Initialize basic hardware, find a bootloader | UEFI, BIOS, SoC boot ROM |
| Bootloader | Load kernel (and initramfs, Device Tree) into RAM, pass arguments | GRUB, U-Boot |
| Kernel | Manage memory, scheduling, devices; mount root | `vmlinuz`, `bzImage`, `Image` |
| initramfs | Early userspace to find the real root | Compressed cpio archive |
| Userspace | Services, libraries, applications | Root filesystem |

PC firmware discovers hardware itself; many embedded boards need a **Device
Tree** passed to the kernel to describe hardware. The same kernel source serves both.

## Hands-on Lab

!!! question "Predict"
    Does your machine booted via UEFI or legacy BIOS? What process is PID 1?

1. Read-only inspection of the running host:

    ```bash
    ls -d /sys/firmware/efi 2>/dev/null && echo "UEFI boot" || echo "not UEFI (or hidden)"
    cat /proc/cmdline
    ps -p 1 -o pid,comm
    findmnt -no SOURCE,FSTYPE /
    ```

2. Fill in expected versus observed for each command.

!!! success "Checkpoint"
    You can name PID 1 and the device or filesystem that supplies `/` on your host.

## How It Works

The kernel exposes the firmware mode at `/sys/firmware/efi`, the arguments the
bootloader supplied in `/proc/cmdline`, and the process table in `/proc`.
`findmnt` reads the kernel's mount table. None of these commands change state.

## Verification

`ps -p 1` prints one row, usually `systemd` or `init`. `/proc/cmdline` is a single
line that normally includes `root=` or an initramfs-resolved equivalent.
In containers or WSL2 several of these differ; record what you see.

## Troubleshooting

| Symptom | Likely cause | Action |
| --- | --- | --- |
| `/sys/firmware/efi` absent on a modern PC | Legacy boot mode or VM | Note the result; not an error |
| `findmnt` missing | Minimal image | Use `cat /proc/self/mountinfo` |

## Exercises

1. Which stage first understands filesystems on your root device?

    ??? success "Answer"
        The bootloader may read one to load the kernel, but the kernel (or its
        initramfs) mounts the root filesystem the system actually runs from.

2. Why can the same kernel run on a PC and an ARM board?

    ??? success "Answer"
        Architecture-specific code is selected at build time, and board hardware
        is described to the kernel by firmware tables or a Device Tree.

!!! quote "Reflect"
    If the machine would not boot, which stage would you suspect first for each
    possible symptom (no output, kernel panic, no login)?

## Key Takeaways

- Boot is a relay: each stage prepares the next.
- Evidence of the path survives in `/proc` and `/sys`.
- Embedded boards differ mainly in firmware and hardware description.

## Further Reading

- [Kernel boot-time parameters](https://docs.kernel.org/admin-guide/kernel-parameters.html)
- [Initramfs buffer format](https://docs.kernel.org/driver-api/early-userspace/buffer-format.html)

## Lab Status

**Documented, not tested.** Commands are read-only; output differs per host.
