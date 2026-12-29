# Contributing a lesson

Keep each contribution small: one observable experiment and the theory needed
to understand it. The repository's `AGENTS.md` applies to people and agents.

## Workflow

1. Choose the next dependency-ready topic from the [roadmap](roadmap.md).
2. Copy `templates/lesson-template.md` into the appropriate `docs/` module
   (`NN-name/NN-title.md`) and fill in the front matter.
3. Put reusable code in `labs/`, host utilities in `scripts/host/`, and target
   utilities in `scripts/target/`. Use the existing snippets extension to show
   source without maintaining a second copy.
4. Add the page to `zensical.toml` navigation. If the topic was in
   `curriculum/planned.toml`, remove it there. Regenerate the roadmap table with
   `python scripts/host/curriculum.py roadmap --write`.
5. Build documentation, check links, and run relevant code checks described in
   the root README. A successful build alone does not prove all links work.
6. Submit a PR with checks run, exact assumptions, and unverified behavior.

## Lesson evidence

The template includes overview, measurable objectives, prerequisites, theory,
numbered lab, mechanisms, verification, troubleshooting, exercises, takeaways,
references, and lab status.

When reporting hardware verification, include date, printed board revision,
image source/checksum, kernel and bootloader where relevant, exact commands,
observations, and any deviations. Redact secrets and private network information.
Host fixtures test program behavior, not pin wiring, kernel trigger availability,
timings, or hardware recovery.

## Safety and originality

Use read-only discovery before configuration changes. Mark storage writes and
network changes prominently and provide a recovery path. Never ship a script
that guesses an eMMC target or automatically flashes the board.

Never present a QEMU result as hardware verification, and never fabricate
output. A lesson whose commands were not run says so.

Prefer upstream references and original explanations. Link official diagrams;
do not copy proprietary course figures or transcripts. Keep advanced roadmap
entries lightweight until a real lab is implemented.

## Lesson metadata

Every lesson `docs/NN-module/NN-*.md` starts with a front matter block. The
validator (`scripts/host/check-docs.py`, using `scripts/host/curriculum.py`)
rejects bad values and a stale roadmap table. Update the metadata whenever you
change a lesson's content or evidence.

| Field | Values |
| --- | --- |
| `id` | Unique, e.g. `foundations-03` |
| `domain` | `A`-`G` (see the [roadmap](roadmap.md#domains)) |
| `status` | `planned`, `draft`, `ready`, `needs-revision`, `deprecated` |
| `difficulty` | `beginner`, `intermediate`, `advanced` |
| `prerequisites` | Lesson or planned-topic ids that must exist |
| `platforms` | `host`, `qemu-x86_64`, `qemu-arm64`, `bbb` |
| `validation` | Per platform: `not-applicable`, `not-tested`, `passed`, `failed`, `blocked` |
| `evidence` | Per platform; **required** when validation is `passed`: date, kernel, architecture, tool/QEMU versions |

`ready` means the content is complete and reviewed; it is **not** a claim that the
lesson was tested. Validation is independent of status. Planned topics live only
in `curriculum/planned.toml` and never claim validation.

## Interactive conventions

Use only the existing Markdown extensions:

- `!!! question "Predict"`: ask for a written prediction before a step.
- `!!! success "Checkpoint"`: one observable fact proving the step worked.
- A `### Break it` subsection: a safe, reversible fault in a disposable system.
- `!!! quote "Reflect"`: a question tying the lesson to the system model.
- `??? success "Answer"` and `??? hint "Hint"`: collapsed answers and hints.
- Expected-versus-observed tables, and Mermaid diagrams for flows.

## Learner progress

Copy `progress/progress.example.toml` to the Git-ignored `progress/progress.toml`
and list finished lesson ids. `python scripts/host/curriculum.py next` lists the
lessons whose prerequisites you have completed. Progress is personal and separate
from lesson validation.
