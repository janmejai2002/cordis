"""Tests for Forge Guard single-token auto-merge behavior under CI environment variables."""
from __future__ import annotations

import unittest

from cordis.forge_guard import audit_forge_guard


class TestForgeGuardCIEnv(unittest.TestCase):
    """Ensure ambient CI GITHUB_ACTOR does not masquerade as an explicit human reviewer."""

    def test_ci_human_actor_is_not_a_reviewer(self) -> None:
        report = audit_forge_guard(
            env={"GITHUB_ACTOR": "janmejai2002", "GITHUB_EVENT_NAME": "push"},
            pr_author="claude-code[bot]",
            auto_merge_requested=True,
        )
        self.assertFalse(report.passed)
        self.assertTrue(any("SINGLE_TOKEN_AUTO_MERGE" in v for v in report.violations))

    def test_explicit_human_approval_allows_auto_merge(self) -> None:
        report = audit_forge_guard(
            env={"GITHUB_ACTOR": "janmejai2002", "GITHUB_EVENT_NAME": "push"},
            pr_author="claude-code[bot]",
            reviewer="staff-engineer",
            review_state="APPROVED",
            auto_merge_requested=True,
        )
        self.assertTrue(report.passed)
        self.assertFalse(any("SINGLE_TOKEN" in v for v in report.violations))

    def test_explicit_bot_reviewer_does_not_satisfy_dual_custody(self) -> None:
        report = audit_forge_guard(
            env={"GITHUB_ACTOR": "janmejai2002", "GITHUB_EVENT_NAME": "push"},
            pr_author="claude-code[bot]",
            reviewer="coderabbit[bot]",
            review_state="APPROVED",
            auto_merge_requested=True,
        )
        self.assertFalse(report.passed)
        self.assertTrue(
            any("SINGLE_TOKEN_AUTO_MERGE" in v or "BOT_COLLUSION" in v for v in report.violations)
        )

    def test_no_auto_merge_is_unaffected(self) -> None:
        report = audit_forge_guard(
            env={"GITHUB_ACTOR": "janmejai2002", "GITHUB_EVENT_NAME": "push"},
            pr_author="claude-code[bot]",
            auto_merge_requested=False,
        )
        self.assertFalse(report.passed)
        self.assertFalse(any("SINGLE_TOKEN" in v for v in report.violations))
        self.assertTrue(any("BOT_UNVERIFIED_DUAL_CUSTODY" in v for v in report.violations))


if __name__ == "__main__":
    unittest.main()
