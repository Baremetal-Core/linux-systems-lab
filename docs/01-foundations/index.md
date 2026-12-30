# Foundations and virtual lab environment

Build a mental model of a Linux system and a safe, disposable QEMU environment
before touching any board. No hardware is required.

| Lesson | Outcome | Risk |
| --- | --- | --- |
| [01 - Linux systems engineering](01-intro-linux-systems.md) | Layer model, learning cycle, validation ladder | None |
| [02 - Anatomy of a Linux system](02-anatomy-of-a-linux-system.md) | Boot chain from firmware to PID 1 | Read-only host commands |
| [03 - Hardware, kernel, userspace](03-boundaries-syscalls.md) | Trace system calls; read `/proc` and `/sys` | Read-only; `strace` overhead |
| [04 - Introduction to QEMU](04-intro-qemu.md) | What a VM does and does not validate | None |
| [05 - Experimentation environment](05-experimentation-environment.md) | Install QEMU; build an initramfs; boot a guest | Installs host packages |
| [06 - Exploring a running system](06-exploring-running-system.md) | Inspect a guest; compare with host; change the kernel command line | Disposable VM only |

Lessons are sequential. Status and validation level of each lesson appear in the
[curriculum roadmap](../roadmap.md); the individual **Lab Status** section holds
the evidence.

## Lab status

Lesson 03 host commands, the Lesson 05 scripts, and a QEMU x86-64 boot
(Lessons 05-06, TCG, scripted input) were exercised on a development host on
2026-12-30. This is VM evidence only: **nothing here is hardware verification.**
The boot was repeated under KVM. The interactive Ctrl-A X exit was not tested.
