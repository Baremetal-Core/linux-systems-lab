---
description: A platform-independent, QEMU-first Linux systems lab with a BeagleBone Black platform track.
---

# Learn Linux systems by observing them

**A platform-independent, QEMU-first Linux systems lab.** Learn how a Linux
system fits together in a safe virtual machine, then take the same ideas to
native Linux and to embedded hardware such as BeagleBone Black.

[Start with Foundations](01-foundations/index.md){ .md-button .md-button--primary }
[Explore the curriculum](roadmap.md){ .md-button }

!!! note "An honest lab notebook"
    Every lesson states what has actually been run: documented only, tested on a
    host, tested in QEMU, or verified on hardware. A VM result never counts as
    hardware verification. Planned topics are a roadmap, not completed lessons.

## What you will learn

Understand the boundary between hardware, kernel, and userspace; use subsystem
interfaces instead of guessing; build and boot software reproducibly; diagnose
failures with logs; and finally apply it all to a real board.

## Progression

```mermaid
flowchart LR
  Q[QEMU virtual lab] --> N[Native Linux host]
  N --> E[Embedded hardware: BeagleBone Black]
```

## Platform: BeagleBone Black lab bench

| System | Role |
| --- | --- |
| BeagleBone Black | AM335x / Cortex-A8 target, 512 MB RAM, microSD and eMMC |
| Dell OptiPlex / Ubuntu Server | Always-on SSH, UART, artifact storage, future TFTP/NFS |
| Ryzen 9 7950X / Ubuntu Server | On-demand toolchain, kernel, Buildroot, and Yocto builds |
| MacBook | Authoring, terminal, Git, and remote editing |

Ethernet through a home router and unmanaged switches keeps the initial setup
simple. USB networking is optional and image-dependent.

```mermaid
flowchart LR
  Mac[MacBook] -->|SSH and Git| Dell[OptiPlex]
  Dell -->|Ethernet and UART| BBB[BeagleBone Black]
  Ryzen[Ryzen build server] -->|Build artifacts| Dell
```

## Learning pathways

<div class="grid cards" markdown>

- **A / Foundations and virtual lab**

    ---

    Mental model, system calls, QEMU, and a disposable guest.

    [Foundations](01-foundations/index.md)

- **B-D / Boot, kernel, drivers**

    ---

    Planned: boot flow, custom kernels, Device Tree, and drivers.

    [Roadmap](roadmap.md#domains)

- **E / Build systems and images**

    ---

    Planned: Buildroot and Yocto.

    [Roadmap](roadmap.md#status-table)

- **F / BeagleBone Black track**

    ---

    Hardware, boot media, LEDs, Ethernet, SSH, and a recovery path.

    [BBB getting started](00-getting-started/index.md)

</div>

## Quick start: BeagleBone Black track

1. Gather the [prerequisites](prerequisites.md), including a safe power supply and
   a recovery console.
2. Read the [board overview](00-getting-started/01-board-overview.md) before
   attaching anything to P8/P9.
3. [Boot existing eMMC](00-getting-started/02-first-boot.md) and record your board
   inventory. If eMMC is not bootable, use the [microSD workflow](00-getting-started/03-microsd-boot.md).
4. Try [LED control](00-getting-started/05-led-control.md), then set up
   [Ethernet](00-getting-started/06-ethernet-setup.md) and
   [SSH](00-getting-started/07-ssh-remote-development.md).

eMMC installation is an **optional destructive lesson**, not a prerequisite for
the rest of Module 00.
