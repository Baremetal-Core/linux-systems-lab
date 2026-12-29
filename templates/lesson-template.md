---
id: area-NN                # unique, lowercase, e.g. foundations-03
title: Lesson title
domain: A                  # A-G, defined in curriculum/planned.toml
status: draft              # planned | draft | ready | needs-revision | deprecated
difficulty: beginner       # beginner | intermediate | advanced
prerequisites: []          # lesson or planned-topic ids, e.g. [foundations-01]
platforms: [host]          # host | qemu-x86_64 | qemu-arm64 | bbb
validation:                # one entry per platform
  host: not-tested         # not-applicable | not-tested | passed | failed | blocked
# evidence:                # REQUIRED for every platform marked `passed`
#   host: "2026-01-01, kernel 6.x, x86_64; commands and results in Lab Status"
---

# Lesson NN - Title

## Overview

Describe one experiment and its observable result. Label host/target commands.

## Learning Objectives

- State measurable outcomes, not merely "understand".

## Prerequisites

List hardware, electrical limits, OS/kernel assumptions, packages, previous
lessons, privileges, and recovery access.

## Theory

Explain the concepts needed before execution. Add a small Mermaid diagram or
an authoritative diagram link where useful.

## Hands-on Lab

!!! question "Predict"
    Before running the next step, write down what you expect to see and why.
    Record the observation afterwards in an expected-versus-observed table.

1. Discover the actual device or configuration before modifying it.
2. Execute the smallest experiment. Include source from `labs/` using snippets.
3. Restore changed state where practical.

!!! success "Checkpoint"
    State one observable fact that proves the step worked. If it is absent,
    stop and troubleshoot before continuing.

Mark destructive operations prominently. Do not invent command output.

### Break it

Introduce one safe, reversible fault (for example a wrong kernel parameter in a
disposable VM) and predict the symptom before observing it. Never "break"
hardware, storage, or a shared network. Give the restore step.

## How It Works

Explain the Linux/kernel/hardware mechanism and why each important command exists.

## Verification

Provide commands and specific observable expected results. Separate host tests
from physical verification and identify version-dependent behavior.

## Troubleshooting

Connect symptoms to checks, likely causes, and a safe recovery procedure.

## Exercises

Offer small variations that do not require unrelated advanced knowledge.
Number each exercise and put its answer in a collapsed block:

1. Question?

    ??? success "Answer"
        Short, direct answer.

Keep lessons concise: prefer commands, tables, and short notes over prose.

!!! quote "Reflect"
    One or two questions that connect this lesson to the system model: which
    layer did this exercise touch, and what did it not tell you?

## Key Takeaways

Summarize concepts demonstrated by the experiment.

## Further Reading

Link authoritative sources and note software-version dependencies.

## Lab Status

**Documented but not tested.** Change this only with actual evidence, and keep
the front matter `validation`/`evidence` fields in step with this section:

- Validated on the development host: name the commands, kernel, architecture,
  and results.
- Validated in QEMU: record the QEMU version, accelerator (KVM or TCG), guest
  kernel and image checksums, command line, and results. A VM does not validate
  physical hardware behavior.
- Verified on physical hardware: record date, board revision, image/checksum,
  kernel, bootloader where relevant, commands, results, and limitations.
