---
id: foundations-03
title: Hardware, kernel, and userspace boundaries
domain: A
status: draft
difficulty: beginner
prerequisites: [foundations-02]
platforms: [host]
validation:
  host: passed
evidence:
  host: "2026-12-29, Linux 7.0.0-48-generic x86_64, strace 6.19, uutils coreutils 0.10.0; results in Lab Status"
---

# Lesson 03 - Hardware, kernel, and userspace boundaries

## Overview

Watch a program cross the userspace/kernel boundary with `strace`, and read
kernel-provided state through `/proc` and `/sys`, without changing anything.

## Learning Objectives

- Explain why userspace requests hardware services through system calls.
- Use `strace` to show which files a command opens.
- Describe what `/proc` and `/sys` are and why they are not ordinary disk files.

## Prerequisites

[Lesson 02](02-anatomy-of-a-linux-system.md); a Linux host with `strace`
installed (for example `sudo apt install strace` on Ubuntu). No root needed.

## Theory

Userspace code cannot touch hardware or other processes' memory directly. It
asks the kernel through **system calls**; the CPU switches privilege level, the
kernel checks permissions, performs the work, and returns.

```mermaid
flowchart LR
  A[Application] -->|libc wrapper| S[System call]
  S --> K[Kernel]
  K --> D[Drivers]
  D --> H[Hardware]
```

`/proc` (processes and kernel state) and `/sys` (the device model) are virtual
filesystems: reading a file runs kernel code that produces text on demand.

## Hands-on Lab

!!! question "Predict"
    `cat /proc/version` prints text. Which system call will `strace` show
    opening that file? Does the file exist on disk?

1. Trace which files `cat` opens (the trace goes to a file; the output is discarded):

    ```bash
    strace -e trace=openat -o /tmp/trace.txt cat /proc/version > /dev/null
    grep proc/version /tmp/trace.txt
    ```

2. Count system calls for one command:

    ```bash
    strace -c -o /tmp/count.txt ls / > /dev/null
    head -6 /tmp/count.txt
    ```

3. Read kernel state and a permission boundary:

    ```bash
    cat /proc/sys/kernel/ostype
    getconf PAGESIZE
    ls -l /sys/class/net
    cat /proc/1/environ
    ```

!!! success "Checkpoint"
    The `grep` printed an `openat(...)` line for `/proc/version`, and the last
    command was refused with `Permission denied` as a normal user.

### Break it

Run `strace -e trace=openat cat /does/not/exist 2>&1 >/dev/null | tail -2` and
predict the return value before you look. The call fails with `ENOENT`; the
failure is visible only because the kernel reports it back to userspace.

## How It Works

`strace` uses the kernel's `ptrace` facility to stop the traced process at each
system call. It is read-only observation, but tracing slows the program, and
your own process may be refused if ptrace is restricted. `/proc/1/environ`
belongs to another user's process, so the kernel denies access by permission
checks, not by a userspace rule.

## Verification

| Command | Expected | Notes |
| --- | --- | --- |
| `grep proc/version /tmp/trace.txt` | `openat(AT_FDCWD, "/proc/version", O_RDONLY\|O_CLOEXEC) = 3` | Descriptor number may differ |
| `cat /proc/sys/kernel/ostype` | `Linux` | |
| `getconf PAGESIZE` | `4096` on typical x86-64 | Other architectures may differ |
| `cat /proc/1/environ` | `Permission denied` | As a non-root user |

The exact calls and counts depend on the program implementation: a different
`cat` or `ls` (GNU, uutils, BusyBox) produces different traces. Compare calls,
not exact totals.

## Troubleshooting

| Symptom | Likely cause | Action |
| --- | --- | --- |
| `strace: command not found` | Not installed | Install your distro's `strace` package |
| `ptrace: Operation not permitted` | Yama or container restrictions | Run on a normal host shell; do not loosen system-wide ptrace policy just for this lab |
| No `/proc/version` line | Output went elsewhere | Check `-o` path and re-run |

## Exercises

1. Why does `getconf PAGESIZE` not need to read a file on disk?

    ??? success "Answer"
        It queries the C library, which obtains the value from the kernel, not from storage.

2. Why is `strace` not a good tool for measuring performance?

    ??? success "Answer"
        Stopping the process at every system call adds large overhead and distorts timing.

!!! quote "Reflect"
    What would you lose if applications were allowed to access hardware
    directly? Which layer enforces the answer?

## Key Takeaways

- System calls are the only supported door from userspace into the kernel.
- `strace` makes that door visible; `/proc` and `/sys` expose kernel state as files.
- Permission checks are enforced inside the kernel.

## Further Reading

- [`syscalls(2)`](https://man7.org/linux/man-pages/man2/syscalls.2.html)
- [`strace` project](https://strace.io/)
- [Kernel sysfs rules](https://docs.kernel.org/admin-guide/sysfs-rules.html)

## Lab Status

**Validated on a development host (not QEMU, not hardware).** Recorded
2026-12-29 on Linux 7.0.0-48-generic x86_64 with strace 6.19 and
uutils coreutils 0.10.0 as `cat`/`ls`:

- `grep proc/version /tmp/trace.txt` printed
  `openat(AT_FDCWD, "/proc/version", O_RDONLY|O_CLOEXEC) = 3`.
- `strace -c ls /` reported 150 calls total, including 12 `openat`
  (one failing) and one `execve`; counts differ per `ls` implementation.
- `cat /proc/sys/kernel/ostype` printed `Linux`; `getconf PAGESIZE` printed `4096`.
- `cat /proc/1/environ` as UID 1000 printed `Permission denied`.
