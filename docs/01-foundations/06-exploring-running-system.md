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
  qemu-x86_64: not-tested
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
the kernel runs; a missing file makes the kernel panic because it has nothing
to run as PID 1.

## Verification

| Check | Expected (documentation-based; not yet observed in this repository) |
| --- | --- |
| `cat /proc/cmdline` | Shows `console=ttyS0` and any `--append` text |
| `ps` | Very few processes compared with the host |
| `lsmod` | Empty or short; depends on the kernel's built-in drivers |
| Bad `rdinit=` | Panic mentioning it could not run init |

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

**Documented, not tested.** Guest steps depend on an actual QEMU boot, which has
not been run in this repository. Expected results come from documentation.
