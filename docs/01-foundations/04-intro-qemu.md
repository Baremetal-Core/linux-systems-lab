---
id: foundations-04
title: Introduction to QEMU and virtual platforms
domain: A
status: draft
difficulty: beginner
prerequisites: [foundations-02]
platforms: [host, qemu-x86_64]
validation:
  host: not-applicable
  qemu-x86_64: not-applicable
---

# Lesson 04 - Introduction to QEMU and virtual platforms

## Overview

Learn what QEMU is, how it runs a guest kernel, and which questions a virtual
machine can and cannot answer. No installation yet; that is Lesson 05.

## Learning Objectives

- Contrast emulation (TCG) with hardware-assisted virtualization (KVM).
- List three things QEMU validates and three it does not.
- Choose between QEMU and physical hardware for a given question.

## Prerequisites

[Lesson 02](02-anatomy-of-a-linux-system.md).

## Theory

QEMU models a complete machine: CPU, memory, interrupt controller, and devices.
It can run in two ways:

| Mode | How | Speed | Guest architecture |
| --- | --- | --- | --- |
| TCG | Translates guest instructions in software | Slow | Any supported (x86-64, ARM64, ...) |
| KVM | Runs guest code on the host CPU via the kernel | Near native | Same as host only |

```mermaid
flowchart LR
  G[Guest kernel + userspace] --> Q[QEMU virtual machine]
  Q -->|KVM or TCG| H[Host kernel and CPU]
```

A virtual platform gives you fast, disposable, scriptable, snapshot-friendly
experiments with no risk to storage or a network.

| QEMU can validate | QEMU cannot validate |
| --- | --- |
| Kernel configuration boots and mounts root | Real device timing and electrical behavior |
| Userspace programs and system calls | Pin multiplexing, voltage levels, power sequencing |
| Boot arguments and initramfs logic | Board-specific bootloader ROM behavior |
| Driver logic against an emulated device | Vendor SoC peripherals not modelled |

QEMU success is evidence about **software**, not about a particular board.

## Hands-on Lab

!!! question "Predict"
    You want to test a driver for the BBB's GPIO controller. Can QEMU answer
    whether the real pin toggles? What could it answer?

1. Decide, for each question below, QEMU or hardware, and write one reason:
   *Does my initramfs mount `/proc`? Does the LED really light? Does my kernel
   config boot? Is the UART wired correctly?*

!!! success "Checkpoint"
    Your answers assign the second and fourth questions to hardware.

## How It Works

The guest believes it owns a computer, but QEMU supplies the devices. With
`-nic user` QEMU runs a NAT network stack in userspace, so the guest can reach
outward without root access and without exposing the host.

## Verification

Compare your table with the "can/cannot" table above. Any question mentioning
real voltage, timing, or a physical board belongs on hardware.

## Troubleshooting

| Symptom | Likely cause | Action |
| --- | --- | --- |
| Confused about KVM versus TCG | Same host architecture is required for KVM | Use TCG when guest and host architectures differ |

## Exercises

1. Why is TCG slower than KVM?

    ??? success "Answer"
        Each guest instruction is translated by software instead of executing directly on the CPU.

2. Name one benefit of testing a boot-argument change in QEMU first.

    ??? success "Answer"
        A bad value costs a reboot of a disposable VM, not a recovery of real media.

!!! quote "Reflect"
    What claim would you refuse to make from a QEMU result alone?

## Key Takeaways

- QEMU is a fast, safe way to learn software behavior.
- It does not replace hardware verification.
- KVM needs matching architectures; TCG does not.

## Further Reading

- [QEMU documentation](https://www.qemu.org/docs/master/)
- [Kernel KVM documentation](https://docs.kernel.org/virt/kvm/index.html)

## Lab Status

**Documented, not tested.** Conceptual lesson.
