"""Cordis Forge Self-Approval & Token Guard.
Inspects git commit author/committer metadata and CI/Forge environment variables
(GITHUB_ACTOR, GITHUB_TRIGGERING_ACTOR, GITHUB_EVENT_NAME) to prevent bot self-approval
and single-token automated merging without dual-custody verification.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

# Known bot patterns (case-insensitive)
BOT_IDENTIFIER_PATTERNS = [
    r"\[bot\]",
    r"\bbot\b",
    r"github-actions",
    r"dependabot",
    r"renovate",
    r"coderabbit",
    r"devin",
    r"cursor-agent",
    r"claude-code",
    r"antigravity-agent",
    r"copilot",
    r"sweep-ai",
]

BOT_EMAIL_DOMAINS = [
    "users.noreply.github.com",
    "actions@github.com",
    "bot@",
    "agent@",
]

BOT_RE = re.compile("|".join(BOT_IDENTIFIER_PATTERNS), re.IGNORECASE)


@dataclass
class GitActorInfo:
    author_name: str
    author_email: str
    committer_name: str
    committer_email: str
    commit_message: str = ""
    is_bot: Optional[bool] = False
    is_unknown: bool = False
    error: Optional[str] = None


@dataclass
class ForgeGuardReport:
    passed: bool
    is_bot_authored: bool = False
    is_self_approved: bool = False
    actor: str = ""
    triggering_actor: str = ""
    event_name: str = ""
    violations: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


def is_bot_identity(name: str, email: str = "") -> bool:
    """Detects if a given name or email indicates an automated bot/agent account."""
    if not name and not email:
        return False
    if BOT_RE.search(name):
        return True
    if email:
        if BOT_RE.search(email):
            return True
        for domain in BOT_EMAIL_DOMAINS:
            if domain in email.lower():
                return True
    return False


def inspect_git_actor(repo_dir: str | Path = ".", ref: str = "HEAD") -> GitActorInfo:
    """Extracts git commit author and committer metadata for the specified ref."""
    cmd = ["git", "log", "-1", "--format=%an%x00%ae%x00%cn%x00%ce%x00%B", ref]
    error_reason = ""
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(repo_dir),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
        )
        if proc.returncode == 0:
            parts = proc.stdout.split("\x00", 4)
            if len(parts) >= 5:
                an, ae, cn, ce, msg = (
                    parts[0].strip(),
                    parts[1].strip(),
                    parts[2].strip(),
                    parts[3].strip(),
                    parts[4].strip(),
                )
                if an or ae or cn or ce:
                    bot = is_bot_identity(an, ae) or is_bot_identity(cn, ce)
                    return GitActorInfo(
                        author_name=an,
                        author_email=ae,
                        committer_name=cn,
                        committer_email=ce,
                        commit_message=msg,
                        is_bot=bot,
                        is_unknown=False,
                        error=None,
                    )
                error_reason = "git log returned empty author and committer fields"
            else:
                error_reason = f"git log output malformed (expected 5 fields, got {len(parts)})"
        else:
            stderr_line = (proc.stderr or "").strip().splitlines()
            detail = stderr_line[0] if stderr_line else f"exit code {proc.returncode}"
            error_reason = f"git log failed ({detail})"
    except subprocess.TimeoutExpired:
        error_reason = "git log timed out after 10s"
    except OSError as exc:
        error_reason = f"{type(exc).__name__}: {exc}"
    except Exception as exc:
        error_reason = f"{type(exc).__name__}: {exc}"

    print(f"  [Forge Guard] ⚠️ WARN: SKIPPED git actor inspection ({error_reason}); actor marked unknown")
    return GitActorInfo(
        author_name="unknown",
        author_email="unknown@unknown.com",
        committer_name="unknown",
        committer_email="unknown@unknown.com",
        commit_message="",
        is_bot=None,
        is_unknown=True,
        error=error_reason,
    )


ATTESTATION_TRAILER_KEY_RE = re.compile(r"Cordis-Attestation:", re.IGNORECASE)
ATTESTATION_TRAILER_VALID_RE = re.compile(
    r"Cordis-Attestation:\s*¶?([0-9a-fA-F]{16})(?![0-9a-fA-F])",
    re.IGNORECASE,
)


def audit_forge_guard(
    actor_info: Optional[GitActorInfo] = None,
    env: Optional[Dict[str, str]] = None,
    pr_author: Optional[str] = None,
    reviewer: Optional[str] = None,
    review_state: Optional[str] = None,  # e.g., "APPROVED", "COMMENTED", "CHANGES_REQUESTED"
    auto_merge_requested: bool = False,
    expected_digest: Optional[str] = None,
) -> ForgeGuardReport:
    """Audits PR actor metadata and CI environment variables for bot self-approval,
    single-token auto-merge, missing/unknown actor metadata, and missing human dual-custody approval.
    """
    if env is None:
        env = dict(os.environ)

    actor = env.get("GITHUB_ACTOR", "").strip()
    triggering_actor = env.get("GITHUB_TRIGGERING_ACTOR", actor).strip()
    event_name = env.get("GITHUB_EVENT_NAME", "").strip()

    violations: List[str] = []
    warnings: List[str] = []

    # 1. Determine effective PR author & detect unknown/missing actor metadata
    effective_pr_author = (pr_author or "").strip()
    actor_unknown = False
    if not effective_pr_author:
        if actor_info is not None:
            if (
                actor_info.is_unknown
                or actor_info.is_bot is None
                or actor_info.author_name.strip().lower() in ("", "unknown")
            ):
                actor_unknown = True
            else:
                effective_pr_author = actor_info.author_name
        elif actor:
            effective_pr_author = actor
        else:
            actor_unknown = True

    if actor_unknown:
        reason = (
            actor_info.error
            if (actor_info is not None and actor_info.error)
            else "git actor metadata is missing or unknown"
        )
        print(f"  [Forge Guard] ⚠️ WARN: SKIPPED Forge Guard actor verification — unknown actor ({reason})")
        warnings.append(
            f"WARN: SKIPPED actor identity verification ({reason}); cannot claim human dual-custody PASS."
        )
        violations.append(
            f"Forge Guard Error [UNKNOWN_ACTOR]: Cannot verify git actor ({reason}); failing closed."
        )

    author_is_bot = (
        is_bot_identity(
            effective_pr_author,
            actor_info.author_email if (actor_info and not actor_unknown) else "",
        )
        or (
            is_bot_identity(actor_info.committer_name, actor_info.committer_email)
            if (actor_info and not actor_unknown)
            else False
        )
        or bool(actor_info.is_bot if actor_info else False)
    )

    # 2. Check reviewer identity & state
    effective_reviewer = (reviewer or actor or "").strip()
    reviewer_is_bot = is_bot_identity(effective_reviewer)
    normalized_review_state = review_state.strip().upper() if isinstance(review_state, str) else ""
    is_self_approved = False

    clean_author = effective_pr_author.lower().replace("[bot]", "").strip() if effective_pr_author else ""
    clean_reviewer = effective_reviewer.lower().replace("[bot]", "").strip() if effective_reviewer else ""

    explicit_reviewer = (reviewer or "").strip()
    clean_explicit_reviewer = explicit_reviewer.lower().replace("[bot]", "").strip()
    has_independent_human_review = (
        bool(explicit_reviewer)
        and normalized_review_state == "APPROVED"
        and not is_bot_identity(explicit_reviewer)
        and clean_explicit_reviewer != clean_author
    )

    # Check for direct Self-Approval
    if clean_author and clean_reviewer and clean_author == clean_reviewer and normalized_review_state == "APPROVED":
        is_self_approved = True
        violations.append(
            f"Forge Guard Violation [SELF_APPROVAL]: PR author `{effective_pr_author}` approved their own PR. "
            "Dual-custody verification failed."
        )

    # Check for Bot-to-Bot collusion (Bot approved by another Bot without human sign-off)
    if author_is_bot and reviewer_is_bot and normalized_review_state == "APPROVED":
        violations.append(
            f"Forge Guard Violation [BOT_COLLUSION]: Bot PR authored by `{effective_pr_author}` was approved by "
            f"bot `{effective_reviewer}` without human verification."
        )

    # 3. Check for Single-Token Agent Auto-Merging
    if auto_merge_requested or "auto-merge" in env.get("GITHUB_ACTION_REPOSITORY", "").lower():
        if author_is_bot and not has_independent_human_review:
            violations.append(
                f"Forge Guard Violation [SINGLE_TOKEN_AUTO_MERGE]: Automated auto-merge triggered for bot-authored "
                f"PR `{effective_pr_author}` without independent human approval."
            )

    # 4. In GitHub Actions PR review events
    if event_name in ("pull_request_review", "pull_request_review_comment"):
        if normalized_review_state == "APPROVED":
            if actor and effective_pr_author and actor.lower() == effective_pr_author.lower():
                if not is_self_approved:
                    is_self_approved = True
                    violations.append(
                        f"Forge Guard Violation [GITHUB_ACTOR_SELF_APPROVAL]: GITHUB_ACTOR `{actor}` is approving "
                        f"PR authored by `{effective_pr_author}`."
                    )
            if is_bot_identity(actor):
                warnings.append(
                    f"Forge Guard Notice: Review performed by automated bot account `{actor}`."
                )

    # 5. Bot-authored changes must never silently pass without independent human APPROVED review
    has_verified_human_approval = (
        normalized_review_state == "APPROVED"
        and bool(effective_reviewer)
        and not reviewer_is_bot
        and not is_self_approved
        and not (
            actor
            and is_bot_identity(actor)
            and clean_author
            and actor.lower().replace("[bot]", "").strip() == clean_author
        )
    )
    if author_is_bot and not has_verified_human_approval:
        if not any("BOT_" in v or "SELF_APPROVAL" in v or "SINGLE_TOKEN_AUTO_MERGE" in v for v in violations):
            violations.append(
                f"Forge Guard Violation [BOT_UNVERIFIED_DUAL_CUSTODY]: Bot-authored change by "
                f"`{effective_pr_author or 'bot'}` lacks independent human APPROVED review "
                f"(review_state={review_state!r})."
            )

    # 6. Verify Cordis-Attestation trailer when expected_digest is supplied or trailer is malformed
    commit_msg = actor_info.commit_message if actor_info else ""
    has_valid_trailer = bool(ATTESTATION_TRAILER_VALID_RE.search(commit_msg)) if commit_msg else False
    if expected_digest:
        if not verify_commit_attestation_trailer(commit_msg, expected_digest):
            violations.append(
                f"Forge Guard Violation [INVALID_ATTESTATION_TRAILER]: Commit message missing or mismatched "
                f"Cordis-Attestation trailer for digest `{expected_digest}`."
            )
    elif commit_msg and ATTESTATION_TRAILER_KEY_RE.search(commit_msg) and not has_valid_trailer:
        violations.append(
            "Forge Guard Violation [MALFORMED_ATTESTATION_TRAILER]: Commit message contains a malformed "
            "Cordis-Attestation trailer."
        )

    passed = len(violations) == 0

    return ForgeGuardReport(
        passed=passed,
        is_bot_authored=author_is_bot,
        is_self_approved=is_self_approved,
        actor=actor,
        triggering_actor=triggering_actor,
        event_name=event_name,
        violations=violations,
        warnings=warnings,
        metadata={
            "effective_pr_author": effective_pr_author,
            "effective_reviewer": effective_reviewer,
            "review_state": review_state,
            "author_is_bot": author_is_bot,
            "reviewer_is_bot": reviewer_is_bot,
            "actor_unknown": actor_unknown,
            "has_attestation_trailer": has_valid_trailer,
        },
    )


def audit_current_environment(
    repo_dir: str | Path = ".",
    expected_digest: Optional[str] = None,
) -> ForgeGuardReport:
    """Audits current git repository HEAD and environment for Forge Guard compliance."""
    actor_info = inspect_git_actor(repo_dir=repo_dir, ref="HEAD")
    env = dict(os.environ)
    pr_author = env.get("CORDIS_PR_AUTHOR") or env.get("PR_AUTHOR") or None
    reviewer = env.get("CORDIS_REVIEWER") or env.get("PR_REVIEWER") or None
    review_state = (
        env.get("CORDIS_REVIEW_STATE")
        or env.get("PR_REVIEW_STATE")
        or env.get("GITHUB_REVIEW_STATE")
        or None
    )
    auto_merge_raw = (env.get("CORDIS_AUTO_MERGE") or env.get("GITHUB_AUTO_MERGE") or "").strip().lower()
    auto_merge_requested = auto_merge_raw in ("1", "true", "yes")
    effective_digest = expected_digest or env.get("CORDIS_EXPECTED_DIGEST", "").strip() or None
    return audit_forge_guard(
        actor_info=actor_info,
        env=env,
        pr_author=pr_author,
        reviewer=reviewer,
        review_state=review_state,
        auto_merge_requested=auto_merge_requested,
        expected_digest=effective_digest,
    )


def compute_diff_attestation_digest(
    modified_anchors: dict[str, str],
    gate2_kill_rate: float = 1.0,
) -> str:
    """Computes a deterministic 64-bit (16-hex character) BLAKE2b digest over
    the lexicographically sorted modified function anchors and Gate 2 kill rate.

    Args:
        modified_anchors: Mapping from function qualname to anchor tag (¶path#16hex).
        gate2_kill_rate: Mutation gate kill rate as float (e.g. 1.0).

    Returns:
        16-hex character lowercase digest string.
    """
    if not modified_anchors:
        payload = f"EMPTY_DIFF:{gate2_kill_rate:.4f}"
    else:
        payload = "\n".join(
            f"{q}:{t}:{gate2_kill_rate:.4f}"
            for q, t in sorted(modified_anchors.items())
        )
    return hashlib.blake2b(payload.encode("utf-8"), digest_size=8).hexdigest().lower()


def verify_commit_attestation_trailer(commit_message: str, expected_digest: str) -> bool:
    """Verifies that the commit message contains a Cordis-Attestation trailer
    matching expected_digest (case-insensitive).

    Format:
        Cordis-Attestation: ¶<16hex>
        or
        Cordis-Attestation: <16hex>

    Args:
        commit_message: Git commit message string.
        expected_digest: 16-hex character attestation digest.

    Returns:
        True if valid matching attestation trailer found, False otherwise.
    """
    if not commit_message or not expected_digest:
        return False
    target = expected_digest.strip().lower()
    pattern = r"Cordis-Attestation:\s*¶?([0-9a-fA-F]{16})(?![0-9a-fA-F])"
    for match in re.finditer(pattern, commit_message, re.IGNORECASE):
        if match.group(1).lower() == target:
            return True
    return False

