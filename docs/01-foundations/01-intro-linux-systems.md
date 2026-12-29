---
id: foundations-01
title: Introduction to Linux systems engineering
domain: A
status: draft
difficulty: beginner
prerequisites: []
platforms: [host]
validation:
  host: not-applicable
---

# Lesson 01 - Introduction to Linux systems engineering

## Overview

Build the mental model and working habits used by the rest of the lab: a
layered system, a predict-observe-explain learning cycle, and a ladder of
validation levels that keeps you honest about what you have proven.

## Learning Objectives

- Name the layers between hardware and an application.
- Apply the predict, observe, explain cycle to one command.
- Classify a claim as documented, host-validated, VM-validated, or hardware-verified.

## Prerequisites

A Linux host (or WSL2) with a terminal. No hardware. No earlier lesson.

## Theory

A Linux system is a stack in which each layer trusts and constrains the next:

```mermaid
flowchart TD
  HW[Hardware: CPU, RAM, devices] --> FW[Firmware]
  FW --> BL[Bootloader]
  BL --> K[Kernel]
  K --> U[Userspace: init, libraries, applications]
```

**Learning cycle.** Predict what a command will do, run it, compare, and explain
any difference using the layer model. A surprise is the useful part.

**Validation ladder.** Each rung proves less than the one above it:

| Level | Meaning | Does not prove |
| --- | --- | --- |
| Documented | Written from references, never run | That it works |
| Host-validated | Run on a development host | Behavior on other hardware |
| VM-validated | Run in QEMU with recorded versions | Real device timing, pinmux, power |
| Hardware-verified | Run on a named board/image with evidence | Other revisions or images |

## Hands-on Lab

!!! question "Predict"
    Without running it: will `uname -m` print the same value on your laptop
    and inside a QEMU ARM64 guest? Write your answer first.

1. Record the host's identity (read-only):

    ```bash
    uname -srm
    cat /etc/os-release
    ```

2. Write a three-row table of **expected** versus **observed** values for the
   architecture, kernel release, and distribution.

| Item | Expected | Observed |
| --- | --- | --- |
| Architecture | | |
| Kernel release | | |
| Distribution | | |

!!! success "Checkpoint"
    You can state your host's architecture and kernel release from your own notes.

## How It Works

`uname` asks the kernel (through a system call) for fixed identity strings;
`/etc/os-release` is a plain file written by the distribution. One is kernel
state, the other userspace configuration, and they can legitimately disagree
(for example inside a container).

## Verification

`uname -m` prints an architecture such as `x86_64` or `aarch64`. The release
from `uname -r` should match the output of `cat /proc/sys/kernel/osrelease`.

## Troubleshooting

| Symptom | Likely cause | Action |
| --- | --- | --- |
| No `/etc/os-release` | Minimal or unusual image | Read `/usr/lib/os-release` |
| Kernel release differs from your distro's package | Container or WSL2 | Note it; the kernel is the host's |

## Exercises

1. Which layer reports `uname -r`: firmware, kernel, or userspace?

    ??? success "Answer"
        The kernel. `uname` is a userspace program, but the value comes from the kernel.

2. Why is a passing QEMU run not "hardware verified"?

    ??? success "Answer"
        QEMU emulates a different machine. Timing, electrical behavior, and
        board-specific firmware are not modelled.

!!! quote "Reflect"
    Which of your current beliefs about your computer are documented only, and
    which have you actually observed?

## Key Takeaways

- Think in layers; explain surprises by locating the layer.
- Predict before you observe.
- State the validation level of every claim.

## Further Reading

- [Linux kernel documentation](https://docs.kernel.org/)
- [`uname(2)` manual page](https://man7.org/linux/man-pages/man2/uname.2.html)

## Lab Status

**Documented, not tested.** Conceptual lesson; commands are read-only host
commands whose output depends on your machine.
