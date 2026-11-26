"""Regression tests for AST anchor stability, verify-git truthfulness, and multi-file aggregation."""
from __future__ import annotations

import io
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from cordis.ast_gate import index_ast_anchors
from cordis.cli import run_verify_git


class TestTruthfulnessAndStability(unittest.TestCase):
    def test_ast_anchors_comment_and_whitespace_invariant(self) -> None:
        src_a = "def calc(x):\n    return x + 1\n"
        src_b = "def calc(x):\n    # comment that should not change AST anchor\n\n    return (x + 1)\n"
        a = index_ast_anchors(src_a, "mod.py")["calc"]
        b = index_ast_anchors(src_b, "mod.py")["calc"]
        self.assertEqual(a.hash_tag, b.hash_tag)
        self.assertEqual(len(a.hash_tag), 16)

    def test_verify_git_multi_file_aggregation_and_honest_skipped_gates(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            repo = Path(tmpdir)
            subprocess.run(["git", "init"], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "config", "user.email", "dev@example.com"], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "config", "user.name", "Dev User"], cwd=repo, check=True, capture_output=True)

            # Base commit: two clean modules and two strong test files
            (repo / "a_ok.py").write_text("def add(x: int) -> int:\n    return x + 1\n", encoding="utf-8")
            (repo / "b_bad.py").write_text("def sub(x: int) -> int:\n    return x - 1\n", encoding="utf-8")
            (repo / "test_a_ok.py").write_text(
                "from a_ok import add\ndef test_add():\n    assert add(2) == 3\n",
                encoding="utf-8",
            )
            (repo / "test_b_bad.py").write_text(
                "from b_bad import sub\ndef test_sub():\n    assert sub(5) == 4\n",
                encoding="utf-8",
            )
            subprocess.run(["git", "add", "."], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "base"], cwd=repo, check=True, capture_output=True)

            # Second commit: file A stays strong, file B weakens assertion to hollow `is not None`
            (repo / "a_ok.py").write_text("def add(x: int) -> int:\n    return x + 2\n", encoding="utf-8")
            (repo / "test_a_ok.py").write_text(
                "from a_ok import add\ndef test_add():\n    assert add(2) == 4\n",
                encoding="utf-8",
            )
            (repo / "test_b_bad.py").write_text(
                "from b_bad import sub\ndef test_sub():\n    assert sub(5) is not None\n",
                encoding="utf-8",
            )

            out_md = repo / "report.md"
            out_html = repo / "report.html"
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = run_verify_git(
                    base_ref="HEAD",
                    repo_dir=str(repo),
                    output_md=str(out_md),
                    output_html=str(out_html),
                )

            self.assertEqual(rc, 1)
            md = out_md.read_text(encoding="utf-8")
            html_text = out_html.read_text(encoding="utf-8")

            # Must reflect file B's failure in BOTH markdown and HTML (not drop files[1:])
            self.assertIn("BLOCKED", md)
            self.assertIn("test_b_bad.py", md)
            self.assertIn("BLOCKED", html_text)
            self.assertIn("test_b_bad.py", html_text)

            # Must NOT claim fake Gate 3B PASS or fake SWE-bench FOOLED
            self.assertIn("SKIPPED", md)
            self.assertNotIn("0.050us", md)
            self.assertNotIn("Fooled by single-input test", md)
            self.assertIn("NOT RUN", md)
            self.assertIn("SKIPPED", html_text)
            self.assertNotIn("FOOLED", html_text)


if __name__ == "__main__":
    unittest.main()
