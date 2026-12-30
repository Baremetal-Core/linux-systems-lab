---
id: foundations-06
title: Exploring a running Linux system
domain: A
status: draft
difficulty: beginner
prerequisites: [foundations-05, foundations-03]
platforms: [host, qemu-x86_64]
validation:
  host: not-tested
  qemu-x86_64: passed
evidence:
  qemu-x86_64: "2026-12-30, QEMU 10.2.1 (TCG; /dev/kvm not accessible), host Linux 7.0.0-48-generic x86_64; guest kernel = Ubuntu linux-image-unsigned-7.0.0-48-generic 7.0.0-48.48 (bzImage sha256 af669224fdf6b40354f2d54ffa6f50bb56d2464aa73ae012b550e0b80c1fd4d3), BusyBox initramfs from make-initramfs.sh; details in Lab Status"
---

# Lesson 06 - Exploring a running Linux system

## Overview

Inspect the guest from the inside, compare it with your host, and see a kernel
command-line change alter behavior in a disposable VM.

## Learning Objectives

- Gather system identity, kernel messages, processes, and modules inside the guest.
- Explain at least two differences between guest and host.
- Predict and observe the effect of a kernel command-line argument.

## Prerequisites

[Lesson 05](05-experimentation-environment.md) completed (a booting guest) and
[Lesson 03](03-boundaries-syscalls.md).

## Theory

The same kernel interfaces exist in the guest and on the host, but their
contents differ. The guest has a tiny userspace (BusyBox), emulated devices, and
the command line you chose. Comparing the two shows which facts belong to the
kernel, which to userspace, and which to the (virtual) hardware.

## Hands-on Lab

!!! question "Predict"
    Will the guest list any loaded modules? How many processes will `ps` show,
    compared with your host?

1. In the guest:

    ```sh
    uname -a
    cat /proc/cmdline
    ps
    lsmod
    dmesg | head -20
    ls /sys/class
    ```

2. On the host (read-only), run the same commands and fill in a comparison table:

| Item | Guest | Host |
| --- | --- | --- |
| `uname -r` | | |
| Process count | | |
| Loaded modules | | |
| First `dmesg` line | | |

!!! success "Checkpoint"
    You can point to one difference caused by userspace (process list) and one
    caused by the kernel/hardware (devices or modules).

### Break it

Exit the guest (Ctrl-A, then X) and relaunch with a harmless argument:

```bash
scripts/host/qemu-x86_64.sh --kernel "$KERNEL" --initrd ~/lab-artifacts/initramfs.cpio.gz \
  --append "loglevel=7"
```

Predict how `dmesg` output changes, then compare. Then, to see a failure, use
`--append "rdinit=/does-not-exist"` and predict the panic message first. Restore by relaunching
without `--append`; nothing persists.

## How It Works

`dmesg` reads the kernel ring buffer. `ps` and `lsmod` are applets that read
`/proc` (`/proc/modules` for modules). `loglevel=` changes how verbose kernel
messages are on the console, while `rdinit=` selects the first userspace program
the kernel runs. When `rdinit=` points to a missing file, the kernel does not
simply complain about init: it falls back to mounting a normal root filesystem,
finds none, and panics with *Unable to mount root fs*. Read the panic as "no
usable userspace", not as a message about the specific file.

## Verification

| Check | Observed in the QEMU run (2026-12-30) |
| --- | --- |
| `cat /proc/cmdline` | `console=ttyS0 panic=-1` (plus any `--append` text) |
| `ps` | PID 1 is `/bin/sh`; the rest are kernel threads in brackets |
| `lsmod` | Header only: no modules loaded |
| `dmesg \| head -1` | `Linux version 7.0.0-48-generic ...`; `DMI: QEMU Standard PC (Q35 + ICH9, 2009)` appears early |
| Bad `rdinit=/does-not-exist` | `Kernel panic - not syncing: VFS: Unable to mount root fs on unknown-block(0,0)` |
| `loglevel=7` | No visible change in this run; this kernel already prints boot messages |

## Troubleshooting

| Symptom | Likely cause | Action |
| --- | --- | --- |
| `dmesg: Operation not permitted` on host | `kernel.dmesg_restrict` | Skip; do not change the sysctl for the lab |
| Guest hangs after panic | Missing `-no-reboot` | Use the provided script |

## Exercises

1. Why can the guest have no modules yet still have working serial output?

    ??? success "Answer"
        Needed drivers can be compiled into the kernel image; modules are optional.

2. Which layer did `rdinit=` change?

    ??? success "Answer"
        The boundary between kernel and userspace: which program becomes PID 1.

!!! quote "Reflect"
    What did the guest tell you that the host could not, and what would a real
    board tell you that neither can?

## Key Takeaways

- The same interfaces expose different facts in different systems.
- Command-line arguments are a cheap, reversible way to change behavior.
- Disposable VMs make failure a learning tool.

## Further Reading

- [Kernel parameters](https://docs.kernel.org/admin-guide/kernel-parameters.html)
- [`proc(5)`](https://man7.org/linux/man-pages/man5/proc.5.html)

## Lab Status

**Validated in QEMU (not on hardware); host comparison not tested.** Recorded
2026-12-30 with QEMU 10.2.1 (TCG), guest kernel Ubuntu `7.0.0-48-generic`
(bzImage sha256 `af669224fdf6b40354f2d54ffa6f50bb56d2464aa73ae012b550e0b80c1fd4d3`)
and the Lesson 05 initramfs. The guest commands in the verification table were
run through scripted input. The `rdinit=` and `loglevel=` relaunches were run
non-interactively with no input. The host-side comparison table was not
filled in or run as part of this validation.
