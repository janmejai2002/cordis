"""Offline unit tests for scripts/pr_tracker.py."""
from __future__ import annotations

import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts import pr_tracker  # noqa: E402


def _make_pr_payload(
    *,
    number: int = 101,
    title: str = "Add boundary test",
    url: str = "https://github.com/org/repo/pull/101",
    state: str = "OPEN",
    mergeable: str = "MERGEABLE",
    review_decision: str = "",
    updated_at: str = "2026-11-30T12:00:00Z",
    comments: list[dict] | None = None,
    reviews: list[dict] | None = None,
    commits: list[dict] | None = None,
    status_rollup: list[dict] | None = None,
) -> dict:
    return {
        "number": number,
        "title": title,
        "url": url,
        "state": state,
        "mergeable": mergeable,
        "reviewDecision": review_decision,
        "updatedAt": updated_at,
        "comments": comments if comments is not None else [],
        "reviews": reviews if reviews is not None else [],
        "commits": commits if commits is not None else [],
        "statusCheckRollup": status_rollup if status_rollup is not None else [],
    }


class TestBotClassification(unittest.TestCase):
    def test_bot_and_human_classification(self) -> None:
        bot_logins = [
            "codecov[bot]",
            "github-actions[bot]",
            "codecov",
            "github-actions",
            "dependabot",
            "mergify",
            "coderabbitai",
            "netlify",
            "vercel",
            "claassistant",
            "google-cla",
            "allcontributors",
            "pre-commit-ci",
            "some-custom-app[bot]",
        ]
        for login in bot_logins:
            with self.subTest(login=login):
                self.assertTrue(pr_tracker.is_bot_author(login))

        self.assertTrue(pr_tracker.is_bot_author("ci-helper", {"__typename": "Bot"}))
        self.assertTrue(pr_tracker.is_bot_author("ci-helper", {"type": "Bot"}))
        self.assertTrue(pr_tracker.is_bot_author("ci-helper", {"is_bot": True}))

        for human in ("simonw", "theskumar", "janmejai2002", "botanist"):
            with self.subTest(human=human):
                self.assertFalse(pr_tracker.is_bot_author(human))


class TestNeedsReplyAndMerging(unittest.TestCase):
    def test_human_comment_newer_than_author_reply_needs_reply(self) -> None:
        pr_data = _make_pr_payload(
            comments=[
                {
                    "author": {"login": "janmejai2002"},
                    "body": "Opened PR with test.",
                    "createdAt": "2026-11-29T10:00:00Z",
                    "url": "https://github.com/org/repo/pull/101#issuecomment-1",
                },
                {
                    "author": {"login": "maintainer"},
                    "body": "Could you add a parameterized case?",
                    "createdAt": "2026-11-30T11:00:00Z",
                    "url": "https://github.com/org/repo/pull/101#issuecomment-2",
                },
            ],
            commits=[{"committedDate": "2026-11-29T09:00:00Z"}],
        )
        report = pr_tracker.analyze_pr("org/repo", 101, pr_data, [], author="janmejai2002")
        self.assertTrue(report["needs_reply"])
        self.assertTrue(report["has_question"])
        self.assertEqual(report["priority"], "ACTION NEEDED")
        self.assertEqual(len(report["unreplied_comments"]), 1)
        self.assertEqual(report["unreplied_comments"][0]["kind"], "comment")
        self.assertEqual(report["unreplied_comments"][0]["author"], "maintainer")

    def test_author_replied_after_human_comment(self) -> None:
        pr_data = _make_pr_payload(
            comments=[
                {
                    "author": {"login": "maintainer"},
                    "body": "Why this fixture?",
                    "createdAt": "2026-11-30T10:00:00Z",
                    "url": "https://github.com/org/repo/pull/101#issuecomment-1",
                },
                {
                    "author": {"login": "janmejai2002"},
                    "body": "Updated to match existing style.",
                    "createdAt": "2026-11-30T12:00:00Z",
                    "url": "https://github.com/org/repo/pull/101#issuecomment-2",
                },
            ],
        )
        report = pr_tracker.analyze_pr("org/repo", 101, pr_data, [], author="janmejai2002")
        self.assertFalse(report["needs_reply"])
        self.assertEqual(report["unreplied_comments"], [])
        self.assertEqual(report["priority"], "WAITING")

    def test_author_pushed_new_commit_after_human_comment(self) -> None:
        pr_data = _make_pr_payload(
            comments=[
                {
                    "author": {"login": "maintainer"},
                    "body": "Please rename the test helper.",
                    "createdAt": "2026-11-30T10:00:00Z",
                }
            ],
            commits=[
                {
                    "committedDate": "2026-11-30T13:00:00Z",
                    "authors": [{"login": "janmejai2002"}],
                }
            ],
        )
        report = pr_tracker.analyze_pr("org/repo", 101, pr_data, [], author="janmejai2002")
        self.assertFalse(report["needs_reply"])
        self.assertEqual(report["unreplied_comments"], [])
        self.assertEqual(report["priority"], "WAITING")

    def test_changes_requested_triggers_needs_reply(self) -> None:
        pr_data = _make_pr_payload(
            review_decision="CHANGES_REQUESTED",
            commits=[{"committedDate": "2026-11-30T15:00:00Z"}],
        )
        report = pr_tracker.analyze_pr("org/repo", 101, pr_data, [], author="janmejai2002")
        self.assertTrue(report["needs_reply"])
        self.assertEqual(report["priority"], "ACTION NEEDED")
        self.assertIn("CHANGES_REQUESTED", report["action_reasons"])

    def test_bot_only_comment_does_not_need_reply(self) -> None:
        pr_data = _make_pr_payload(
            comments=[
                {
                    "author": {"login": "codecov[bot]"},
                    "body": "Coverage increased by 0.2%?",
                    "createdAt": "2026-11-30T14:00:00Z",
                },
                {
                    "author": {"login": "coderabbitai"},
                    "body": "Walkthrough summary",
                    "createdAt": "2026-11-30T14:05:00Z",
                },
            ],
            commits=[{"committedDate": "2026-11-30T09:00:00Z"}],
        )
        inline = [
            {
                "user": {"login": "pre-commit-ci[bot]", "type": "Bot"},
                "body": "Formatting check?",
                "created_at": "2026-11-30T14:10:00Z",
            }
        ]
        report = pr_tracker.analyze_pr("org/repo", 101, pr_data, inline, author="janmejai2002")
        self.assertFalse(report["needs_reply"])
        self.assertEqual(report["unreplied_comments"], [])
        self.assertEqual(report["priority"], "WAITING")

    def test_inline_comments_merged_with_comments_and_reviews(self) -> None:
        pr_data = _make_pr_payload(
            comments=[
                {
                    "author": {"login": "alice"},
                    "body": "Thanks for submitting.",
                    "createdAt": "2026-11-30T10:00:00Z",
                    "url": "https://github.com/org/repo/pull/101#issuecomment-10",
                }
            ],
            reviews=[
                {
                    "author": {"login": "bob"},
                    "body": "",
                    "state": "COMMENTED",
                    "submittedAt": "2026-11-30T10:05:00Z",
                },
                {
                    "author": {"login": "bob"},
                    "body": "Overall approach looks clean.",
                    "state": "COMMENTED",
                    "submittedAt": "2026-11-30T10:20:00Z",
                    "url": "https://github.com/org/repo/pull/101#pullrequestreview-20",
                },
            ],
            commits=[{"committedDate": "2026-11-30T09:00:00Z"}],
        )
        inline = [
            {
                "user": {"login": "bob"},
                "body": "Can we avoid duplicating this helper?",
                "created_at": "2026-11-30T10:10:00Z",
                "html_url": "https://github.com/org/repo/pull/101#discussion_r30",
                "path": "src/mod.py",
                "line": 42,
            }
        ]
        report = pr_tracker.analyze_pr("org/repo", 101, pr_data, inline, author="janmejai2002")
        self.assertTrue(report["needs_reply"])
        self.assertTrue(report["has_question"])
        kinds = [c["kind"] for c in report["unreplied_comments"]]
        self.assertEqual(kinds, ["comment", "inline", "review"])
        self.assertEqual(report["unreplied_comments"][1]["path"], "src/mod.py")
        self.assertEqual(report["unreplied_comments"][1]["line"], 42)
        self.assertTrue(report["unreplied_comments"][1]["has_question"])
        self.assertFalse(report["unreplied_comments"][0]["has_question"])

    def test_question_detection_and_snippet_truncation(self) -> None:
        long_body = "Line one.\n\nLine two with question? " + ("word " * 60)
        snippet = pr_tracker.make_snippet(long_body, max_len=220)
        self.assertNotIn("\n", snippet)
        self.assertLessEqual(len(snippet), 220)
        self.assertTrue(snippet.endswith("..."))

        pr_data = _make_pr_payload(
            comments=[
                {
                    "author": {"login": "reviewer"},
                    "body": long_body,
                    "createdAt": "2026-11-30T12:00:00Z",
                    "url": "https://github.com/org/repo/pull/101#issuecomment-99",
                }
            ]
        )
        report = pr_tracker.analyze_pr("org/repo", 101, pr_data, [], author="janmejai2002")
        comment = report["unreplied_comments"][0]
        self.assertTrue(comment["has_question"])
        self.assertLessEqual(len(comment["snippet"]), 220)
        self.assertTrue(comment["snippet"].endswith("..."))


class TestCISummarizationAndPriority(unittest.TestCase):
    def test_ci_rollup_pass_fail_pending(self) -> None:
        rollup = [
            {"name": "unit-3.10", "status": "COMPLETED", "conclusion": "SUCCESS"},
            {"name": "unit-3.12", "status": "COMPLETED", "conclusion": "SKIPPED"},
            {"name": "lint", "status": "COMPLETED", "conclusion": "FAILURE"},
            {"name": "mypy", "status": "IN_PROGRESS", "conclusion": ""},
            {"context": "ci/external", "state": "ERROR"},
        ]
        summary = pr_tracker.summarize_ci(rollup)
        self.assertEqual(summary["total"], 5)
        self.assertEqual(summary["passed"], 2)
        self.assertEqual(summary["failed"], 2)
        self.assertEqual(summary["pending"], 1)
        self.assertEqual(summary["failing_checks"], ["lint", "ci/external"])
        self.assertEqual(summary["status"], "failing")
        self.assertIn("2/5 passed", summary["summary"])
        self.assertIn("lint", summary["summary"])

    def test_priority_for_conflicts_and_closed_pr(self) -> None:
        conflict_pr = _make_pr_payload(mergeable="CONFLICTING")
        conflict_report = pr_tracker.analyze_pr("org/repo", 1, conflict_pr, [])
        self.assertEqual(conflict_report["priority"], "ACTION NEEDED")
        self.assertIn("merge conflicts", conflict_report["action_reasons"])

        merged_pr = _make_pr_payload(
            state="MERGED",
            status_rollup=[{"name": "ci", "status": "COMPLETED", "conclusion": "FAILURE"}],
        )
        merged_report = pr_tracker.analyze_pr("org/repo", 2, merged_pr, [])
        self.assertEqual(merged_report["priority"], "CLOSED / MERGED")


class TestRegistryMarkdownAndCLI(unittest.TestCase):
    def test_default_registry_contains_seven_upstream_prs(self) -> None:
        registry = pr_tracker.load_registry(pr_tracker.DEFAULT_REGISTRY_PATH)
        self.assertEqual(registry["author"], "janmejai2002")
        refs = {f"{item['repo']}#{item['number']}" for item in registry["prs"]}
        expected = {
            "simonw/sqlite-utils#983",
            "theskumar/python-dotenv#763",
            "marshmallow-code/marshmallow#3105",
            "urllib3/urllib3#5356",
            "stanfordnlp/dspy#10791",
            "pydantic/pydantic-ai#12331",
            "anthropics/anthropic-sdk-python#2053",
        }
        self.assertEqual(refs, expected)

    def test_registry_load_add_dedup_and_markdown_render(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            reg_path = Path(tmpdir) / "pr-tracker.json"
            reg = pr_tracker.load_registry(reg_path)
            self.assertEqual(reg["prs"], [])

            _, added1 = pr_tracker.add_pr_to_registry(reg, "simonw/sqlite-utils#983")
            _, added2 = pr_tracker.add_pr_to_registry(
                reg, "https://github.com/SIMONW/sqlite-utils/pull/983/files"
            )
            _, added3 = pr_tracker.add_pr_to_registry(
                reg, "https://github.com/urllib3/urllib3/pull/5356"
            )
            self.assertTrue(added1)
            self.assertFalse(added2)
            self.assertTrue(added3)

            pr_tracker.save_registry(reg_path, reg)
            reloaded = pr_tracker.load_registry(reg_path)
            self.assertEqual(len(reloaded["prs"]), 2)

        reports = [
            pr_tracker.analyze_pr(
                "simonw/sqlite-utils",
                983,
                _make_pr_payload(
                    number=983,
                    title="Test hash_record key order",
                    url="https://github.com/simonw/sqlite-utils/pull/983",
                    comments=[
                        {
                            "author": {"login": "simonw"},
                            "body": "Can you squash these?",
                            "createdAt": "2026-11-30T11:00:00Z",
                            "url": "https://github.com/simonw/sqlite-utils/pull/983#issuecomment-1",
                        }
                    ],
                ),
                [],
                author="janmejai2002",
            ),
            pr_tracker.analyze_pr(
                "urllib3/urllib3",
                5356,
                _make_pr_payload(
                    number=5356,
                    title="Add lifecycle test",
                    url="https://github.com/urllib3/urllib3/pull/5356",
                    status_rollup=[
                        {"name": "tests", "status": "COMPLETED", "conclusion": "SUCCESS"}
                    ],
                ),
                [],
                author="janmejai2002",
            ),
        ]
        md = pr_tracker.render_markdown_report(
            reports, author="janmejai2002", generated_at="2026-12-01T00:00:00Z"
        )
        self.assertIn("python scripts/pr_tracker.py", md)
        self.assertIn("| Priority | PR | Title | State | Review | CI | Needs Reply |", md)
        self.assertIn("simonw/sqlite-utils#983", md)
        self.assertIn("**[QUESTION]**", md)
        self.assertIn("Can you squash these?", md)

    def test_discover_filtering_and_sync_cli_offline(self) -> None:
        search_results = [
            {
                "repository": {"nameWithOwner": "janmejai2002/my-fork"},
                "number": 12,
                "title": "Own repo PR",
                "url": "https://github.com/janmejai2002/my-fork/pull/12",
                "updatedAt": "2026-10-01T00:00:00Z",
            },
            {
                "repository": {"nameWithOwner": "oldorg/oldrepo"},
                "number": 5,
                "title": "Old 2024 PR",
                "url": "https://github.com/oldorg/oldrepo/pull/5",
                "updatedAt": "2024-06-15T00:00:00Z",
            },
            {
                "repository": {"nameWithOwner": "upstream/newrepo"},
                "number": 77,
                "title": "Fresh upstream PR",
                "url": "https://github.com/upstream/newrepo/pull/77",
                "updatedAt": "2026-11-28T00:00:00Z",
            },
        ]

        def fake_runner(cmd: list[str], **kwargs) -> subprocess.CompletedProcess[str]:
            if cmd[:3] == ["gh", "search", "prs"]:
                return subprocess.CompletedProcess(
                    cmd, 0, stdout=json.dumps(search_results), stderr=""
                )
            if cmd[:3] == ["gh", "pr", "view"]:
                return subprocess.CompletedProcess(
                    cmd,
                    0,
                    stdout=json.dumps(
                        _make_pr_payload(
                            number=77,
                            title="Fresh upstream PR",
                            url="https://github.com/upstream/newrepo/pull/77",
                            status_rollup=[
                                {"name": "ci", "status": "COMPLETED", "conclusion": "SUCCESS"}
                            ],
                        )
                    ),
                    stderr="",
                )
            if cmd[:2] == ["gh", "api"]:
                return subprocess.CompletedProcess(cmd, 0, stdout="[]", stderr="")
            raise AssertionError(f"Unexpected command: {cmd}")

        filtered = pr_tracker.discover_open_prs(author="janmejai2002", runner=fake_runner)
        self.assertEqual([d["ref"] for d in filtered], ["upstream/newrepo#77"])

        with_own_and_archive = pr_tracker.discover_open_prs(
            author="janmejai2002",
            include_own=True,
            include_archive=True,
            runner=fake_runner,
        )
        self.assertEqual(len(with_own_and_archive), 3)

        with tempfile.TemporaryDirectory() as tmpdir:
            reg_path = Path(tmpdir) / "pr-tracker.json"
            md_path = Path(tmpdir) / "PR_TRACKER.md"
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = pr_tracker.main(
                    [
                        "--registry",
                        str(reg_path),
                        "--markdown",
                        str(md_path),
                        "--discover",
                        "--sync",
                        "--json",
                    ],
                    runner=fake_runner,
                )
            self.assertEqual(rc, 0)
            payload = json.loads(buf.getvalue())
            self.assertEqual(payload["added"], ["upstream/newrepo#77"])
            self.assertEqual(len(payload["prs"]), 1)
            self.assertTrue(md_path.exists())
            self.assertIn("upstream/newrepo#77", md_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
