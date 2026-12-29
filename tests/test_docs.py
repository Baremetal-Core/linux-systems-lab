"""Regression checks for the validator used to gate Pages deployment."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "scripts/host/check-docs.py"


class DocumentationTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        (self.root / "docs").mkdir()
        (self.root / "site").mkdir()
        (self.root / "README.md").write_text("# Readme\n")
        (self.root / "AGENTS.md").write_text("# Rules\n")
        (self.root / "docs/index.md").write_text("# Home\n")
        (self.root / "zensical.toml").write_text(
            '[project]\nsite_url = "https://example.github.io/lab/"\n'
            'docs_dir = "docs"\nsite_dir = "site"\nnav = ["index.md"]\n'
        )
        self.page = self.root / "site/index.html"
        self.page.write_text('<h1 id="home">Home</h1><a href="/lab/#home">Home</a>')

    def run_check(self):
        return subprocess.run(
            [sys.executable, str(CHECK)],
            cwd=self.root, capture_output=True, text=True, timeout=5
        )

    def test_valid_subpath_and_anchor(self):
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_root_absolute_link_cannot_escape_repository_subpath(self):
        self.page.write_text('<a href="/index.html">Wrong root</a>')
        result = self.run_check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("escapes site subpath", result.stderr)

    def test_broken_page_and_anchor_are_rejected(self):
        self.page.write_text(
            '<a href="missing/">Missing page</a><a href="#missing">Missing anchor</a>'
        )
        result = self.run_check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("broken built link", result.stderr)
        self.assertIn("missing anchor", result.stderr)

    def test_unlisted_page_and_broken_snippet_are_rejected(self):
        (self.root / "docs/extra.md").write_text('# Extra\n--8<-- "missing.c"\n')
        result = self.run_check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Page missing from navigation", result.stderr)
        self.assertIn("missing snippet", result.stderr)


GOOD_LESSON = """---
id: demo-01
title: Demo
domain: A
status: draft
difficulty: beginner
prerequisites: [{prereq}]
platforms: [host]
validation:
  host: {validation}
{evidence}---

# Lesson 01 - Demo
"""
PLANNED = """platforms = ["host"]

[domains]
A = "Test domain"

[[topic]]
id = "later-01"
title = "Later"
domain = "A"
difficulty = "advanced"
platforms = ["host"]
prerequisites = ["demo-01"]
"""
CURRICULUM = ROOT / "scripts/host/curriculum.py"


class CurriculumTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        (self.root / "docs/01-test").mkdir(parents=True)
        (self.root / "curriculum").mkdir()
        (self.root / "curriculum/planned.toml").write_text(PLANNED)
        (self.root / "docs/roadmap.md").write_text(
            "# Roadmap\n<!-- BEGIN GENERATED: lesson-status -->\n"
            "<!-- END GENERATED: lesson-status -->\n"
        )
        self.lesson = self.root / "docs/01-test/01-demo.md"

    def write_lesson(self, prereq="", validation="not-tested", evidence=""):
        self.lesson.write_text(
            GOOD_LESSON.format(prereq=prereq, validation=validation, evidence=evidence)
        )

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(CURRICULUM), *args, "--root", str(self.root)],
            capture_output=True, text=True, timeout=10,
        )

    def sync_roadmap(self):
        self.assertEqual(self.run_cli("roadmap", "--write").returncode, 0)

    def test_valid_metadata_and_generated_roadmap(self):
        self.write_lesson()
        self.sync_roadmap()
        result = self.run_cli("check")
        self.assertEqual(result.returncode, 0, result.stderr)
        text = (self.root / "docs/roadmap.md").read_text()
        self.assertIn("`demo-01`", text)
        self.assertIn("| `later-01` | Later | A | advanced | planned | - |", text)

    def test_stale_roadmap_is_rejected(self):
        self.write_lesson()
        self.sync_roadmap()
        self.write_lesson(validation="blocked")
        result = self.run_cli("check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("stale", result.stderr)

    def test_bad_enum_is_rejected(self):
        self.write_lesson()
        self.lesson.write_text(self.lesson.read_text().replace("draft", "finished"))
        result = self.run_cli("check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("invalid status", result.stderr)

    def test_unknown_prerequisite_is_rejected(self):
        self.write_lesson(prereq="nonexistent-99")
        result = self.run_cli("check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unknown prerequisite", result.stderr)

    def test_passed_requires_evidence(self):
        self.write_lesson(validation="passed")
        result = self.run_cli("check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("requires evidence", result.stderr)

    def test_passed_with_evidence_is_accepted(self):
        self.write_lesson(validation="passed", evidence='evidence:\n  host: "2026-01-01, kernel 6.x"\n')
        self.sync_roadmap()
        result = self.run_cli("check")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_missing_front_matter_is_rejected(self):
        self.lesson.write_text("# Lesson 01 - No metadata\n")
        result = self.run_cli("check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("missing front matter", result.stderr)

    def test_next_lists_only_unlocked_lessons(self):
        self.write_lesson()
        progress = self.root / "progress.toml"
        progress.write_text("completed = []\n")
        result = self.run_cli("next", "--progress", str(progress))
        self.assertIn("demo-01", result.stdout)
        progress.write_text('completed = ["demo-01"]\n')
        result = self.run_cli("next", "--progress", str(progress))
        self.assertNotIn("demo-01 ", result.stdout)

    def test_inline_comments_and_lists_parse(self):
        sys.path.insert(0, str(ROOT / "scripts/host"))
        import curriculum
        meta, body = curriculum.parse_front_matter(
            "---\nid: a-1  # note\nplatforms: [host, bbb]\nvalidation: # x\n  bbb: passed\n---\nBody\n"
        )
        self.assertEqual(meta["id"], "a-1")
        self.assertEqual(meta["platforms"], ["host", "bbb"])
        self.assertEqual(meta["validation"], {"bbb": "passed"})
        self.assertEqual(body, "Body\n")


class RepositoryTests(unittest.TestCase):
    def test_repository_metadata_and_roadmap_are_consistent(self):
        result = subprocess.run(
            [sys.executable, str(CURRICULUM), "check", "--root", str(ROOT)],
            capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
