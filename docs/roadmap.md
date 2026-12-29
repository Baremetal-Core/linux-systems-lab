# Curriculum roadmap

The lab progresses from **virtual platforms (QEMU)** to **native Linux**
to **embedded hardware** such as BeagleBone Black. Only lessons marked `draft` or
`ready` below exist; everything marked **planned** is a scoped idea, not an
implemented or tested lab.

## Domains

| Domain | Focus |
| --- | --- |
| A | Foundations and virtual lab |
| B | Boot process |
| C | Kernel |
| D | Device Tree and drivers |
| E | Build systems and images (Buildroot, Yocto) |
| F | Embedded platform tracks (BeagleBone Black today) |
| G | Debugging, performance, and production |

```mermaid
flowchart TD
  A[A Foundations and QEMU] --> B[B Boot process]
  A --> C[C Kernel]
  B --> C
  C --> D[D Device Tree and drivers]
  C --> E[E Build systems and images]
  B --> F[F Embedded platform tracks]
  D --> F
  E --> F
  C --> G[G Debugging and performance]
```

Arrows are learning dependencies. The BeagleBone Black track (domain F) already
has eight lessons that predate the QEMU-first foundations and do not require them.

## Status table

Generated from lesson front matter and `curriculum/planned.toml` by
`python scripts/host/curriculum.py roadmap --write`; do not edit by hand.
Validation is per platform: `not-applicable`, `not-tested`, `passed` (with
recorded evidence), `failed`, or `blocked`.

<!-- BEGIN GENERATED: lesson-status -->
| ID | Topic | Domain | Level | Status | Validation |
| --- | --- | --- | --- | --- | --- |
| `foundations-01` | [Introduction to Linux systems engineering](01-foundations/01-intro-linux-systems.md) | A | beginner | draft | host: not-applicable |
| `foundations-02` | [Anatomy of a Linux computing system](01-foundations/02-anatomy-of-a-linux-system.md) | A | beginner | draft | host: not-tested |
| `foundations-03` | [Hardware, kernel, and userspace boundaries](01-foundations/03-boundaries-syscalls.md) | A | beginner | draft | host: passed |
| `foundations-04` | [Introduction to QEMU and virtual platforms](01-foundations/04-intro-qemu.md) | A | beginner | draft | host: not-applicable; qemu-x86_64: not-applicable |
| `foundations-05` | [Setting up the experimentation environment](01-foundations/05-experimentation-environment.md) | A | beginner | draft | host: passed; qemu-x86_64: not-tested |
| `foundations-06` | [Exploring a running Linux system](01-foundations/06-exploring-running-system.md) | A | beginner | draft | host: not-tested; qemu-x86_64: not-tested |
| `bbb-00-01` | [Understanding BeagleBone Black](00-getting-started/01-board-overview.md) | F | beginner | ready | bbb: not-tested |
| `bbb-00-02` | [First boot from existing eMMC](00-getting-started/02-first-boot.md) | F | beginner | ready | bbb: not-tested |
| `bbb-00-03` | [Booting Linux from microSD](00-getting-started/03-microsd-boot.md) | F | intermediate | ready | bbb: not-tested |
| `bbb-00-04` | [Installing Linux into eMMC](00-getting-started/04-flash-emmc.md) | F | intermediate | ready | bbb: not-tested |
| `bbb-00-05` | [Controlling onboard LEDs](00-getting-started/05-led-control.md) | F | beginner | ready | bbb: not-tested |
| `bbb-00-06` | [Ethernet configuration](00-getting-started/06-ethernet-setup.md) | F | intermediate | ready | bbb: not-tested |
| `bbb-00-07` | [SSH and remote development](00-getting-started/07-ssh-remote-development.md) | F | intermediate | ready | bbb: not-tested |
| `bbb-00-08` | [Manually assembling a microSD card](00-getting-started/08-manual-microsd.md) | F | advanced | ready | bbb: not-tested |
| `boot-01` | Linux boot process on QEMU | B | intermediate | planned | - |
| `kernel-01` | Build and boot a custom kernel in QEMU | C | intermediate | planned | - |
| `kernel-02` | Kernel modules and Kbuild | C | advanced | planned | - |
| `drivers-01` | Device Tree and platform drivers (QEMU ARM64) | D | advanced | planned | - |
| `build-01` | Buildroot: a minimal image for QEMU | E | intermediate | planned | - |
| `build-02` | Yocto Project fundamentals | E | advanced | planned | - |
| `bbb-01` | BeagleBone Black: GPIO and peripherals | F | intermediate | planned | - |
| `bbb-02` | BeagleBone Black: boot chain with U-Boot | F | advanced | planned | - |
| `debug-01` | Debugging the kernel with GDB and QEMU | G | advanced | planned | - |
| `debug-02` | Tracing and profiling with perf and ftrace | G | advanced | planned | - |
<!-- END GENERATED: lesson-status -->

## How the pieces fit

- **Foundations (A)** are platform-independent and QEMU-first. Software behavior
  is learned in a disposable VM.
- **BeagleBone Black (F)** is one hardware platform. Its lessons are
  hardware-specific and carry their own safety rules (storage, power, wiring).
- A QEMU result never promotes a BBB lesson's validation status.

## Reference starting points

[Linux kernel documentation](https://docs.kernel.org/),
[QEMU documentation](https://www.qemu.org/docs/master/),
[TI AM335x](https://www.ti.com/product/AM3358),
[Buildroot manual](https://buildroot.org/downloads/manual/manual.html),
[Yocto documentation](https://docs.yoctoproject.org/).

## Next milestone

Candidates: boot a pinned custom kernel in QEMU (`kernel-01`), or the Linux boot
process on QEMU (`boot-01`). Physically verifying the BeagleBone Black lessons
remains open and independent.
