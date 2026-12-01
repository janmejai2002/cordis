#!/usr/bin/env python3
"""Zero-dependency upstream PR tracker for Cordis using the GitHub CLI (`gh`).

Python 3.10+ standard library only. Checks tracked PRs from `docs/pr-tracker.json`,
including inline PR review comments, classifies bot vs human activity, flags
unreplied comments/questions, summarizes CI checks, and optionally syncs
`docs/PR_TRACKER.md` or discovers open upstream PRs via `gh search prs`.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_REGISTRY_PATH = REPO_ROOT / "docs" / "pr-tracker.json"
DEFAULT_MARKDOWN_PATH = REPO_ROOT / "docs" / "PR_TRACKER.md"
DEFAULT_AUTHOR = "janmejai2002"

PR_VIEW_FIELDS = (
    "number,title,url,state,mergeable,reviewDecision,updatedAt,"
    "comments,reviews,statusCheckRollup,commits"
)

PRIORITY_ORDER = ("ACTION NEEDED", "WAITING", "CLOSED / MERGED")

KNOWN_BOTS: frozenset[str] = frozenset(
    {
        "codecov",
        "codecov-commenter",
        "github-actions",
        "dependabot",
        "dependabot-preview",
        "mergify",
        "coderabbitai",
        "netlify",
        "vercel",
        "claassistant",
        "cla-bot",
        "google-cla",
        "allcontributors",
        "pre-commit-ci",
        "renovate",
        "stale",
        "coveralls",
        "sonarcloud",
        "deepsource-autofix",
        "copilot-pull-request-reviewer",
        "gemini-code-assist",
        "greptile-apps",
        "ellipsis-dev",
        "cursor",
        "macroscopeapp",
    }
)

_PR_REF_RE = re.compile(r"^([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)#(\d+)$")
_PR_URL_RE = re.compile(
    r"^https?://github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)/pull/(\d+)(?:[/?#].*)?$"
)

Runner = Callable[..., subprocess.CompletedProcess[str]]


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO-8601 format with trailing Z."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso_datetime(value: str | None) -> datetime | None:
    """Parse an ISO-8601 timestamp string into a UTC-aware datetime."""
    if not value or not isinstance(value, str):
        return None
    text = value.strip()
    if not text:
        return None
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def parse_pr_ref(ref_or_url: str) -> tuple[str, int]:
    """Parse `owner/repo#num` or a GitHub PR URL into `(repo, number)`."""
    raw = ref_or_url.strip()
    match = _PR_REF_RE.match(raw) or _PR_URL_RE.match(raw)
    if not match:
        raise ValueError(
            f"Invalid PR reference {ref_or_url!r}; expected 'owner/repo#num' or GitHub PR URL."
        )
    repo = match.group(1)
    number = int(match.group(2))
    if number <= 0:
        raise ValueError(f"Invalid PR number in {ref_or_url!r}.")
    return repo, number


def format_pr_url(repo: str, number: int) -> str:
    """Build canonical GitHub PR URL from `owner/repo` and number."""
    return f"https://github.com/{repo}/pull/{number}"


def make_snippet(body: str, max_len: int = 220) -> str:
    """Collapse whitespace to a single line and truncate to `max_len` chars."""
    collapsed = re.sub(r"\s+", " ", body or "").strip()
    if len(collapsed) <= max_len:
        return collapsed
    return collapsed[: max_len - 3].rstrip() + "..."


def extract_login(actor: Any) -> str:
    """Extract GitHub login from a `gh` author/user field."""
    if isinstance(actor, dict):
        login = actor.get("login") or actor.get("name") or ""
        return str(login).strip()
    if isinstance(actor, str):
        return actor.strip()
    return ""


def is_bot_author(login: str, actor: dict[str, Any] | None = None) -> bool:
    """Return True if the account is a GitHub bot or known automation account."""
    if isinstance(actor, dict):
        if actor.get("is_bot") is True:
            return True
        if str(actor.get("__typename") or "").lower() == "bot":
            return True
        if str(actor.get("type") or "").lower() == "bot":
            return True

    norm = login.strip().lower()
    if not norm:
        return False
    if norm.endswith("[bot]"):
        return True
    base = norm[:-5] if norm.endswith("[bot]") else norm
    return base in KNOWN_BOTS


def _commit_is_by_author(commit: dict[str, Any], author: str) -> bool:
    """Determine whether a commit entry belongs to `author`."""
    authors = commit.get("authors")
    if not isinstance(authors, list) or not authors:
        return True
    logins = [extract_login(a).lower() for a in authors if extract_login(a)]
    if not logins:
        return True
    return author.lower() in logins


def collect_events(
    pr_data: dict[str, Any],
    inline_comments: list[dict[str, Any]],
    author: str,
) -> tuple[list[dict[str, Any]], datetime | None]:
    """Collect non-author human comments/reviews/inline items and latest author activity."""
    author_lower = author.lower()
    latest_author_ts: datetime | None = None
    human_events: list[dict[str, Any]] = []
    pr_url = str(pr_data.get("url") or "")

    def record_author_ts(ts: datetime | None) -> None:
        nonlocal latest_author_ts
        if ts is not None and (latest_author_ts is None or ts > latest_author_ts):
            latest_author_ts = ts

    def process_item(item: dict[str, Any], kind: str) -> None:
        if kind == "review" and str(item.get("state") or "").upper() == "PENDING":
            return
        actor = item.get("author") if item.get("author") is not None else item.get("user")
        login = extract_login(actor)
        ts_raw = str(
            item.get("createdAt")
            or item.get("submittedAt")
            or item.get("created_at")
            or item.get("updatedAt")
            or item.get("updated_at")
            or ""
        )
        ts = parse_iso_datetime(ts_raw)
        body = str(item.get("body") or "").strip()
        item_url = str(item.get("url") or item.get("html_url") or pr_url)

        if login and login.lower() == author_lower:
            record_author_ts(ts)
            return

        actor_dict = actor if isinstance(actor, dict) else None
        if is_bot_author(login, actor_dict):
            return
        if not body:
            return

        event: dict[str, Any] = {
            "author": login or "unknown",
            "timestamp": ts_raw,
            "_dt": ts,
            "kind": kind,
            "url": item_url,
            "has_question": "?" in body,
            "snippet": make_snippet(body, max_len=220),
        }
        if kind == "inline" and item.get("path"):
            event["path"] = str(item["path"])
            if item.get("line") is not None:
                event["line"] = item["line"]
        human_events.append(event)

    for comment in pr_data.get("comments") or []:
        if isinstance(comment, dict):
            process_item(comment, "comment")

    for review in pr_data.get("reviews") or []:
        if isinstance(review, dict):
            process_item(review, "review")

    for inline in inline_comments or []:
        if isinstance(inline, dict):
            process_item(inline, "inline")

    for commit in pr_data.get("commits") or []:
        if not isinstance(commit, dict):
            continue
        if not _commit_is_by_author(commit, author):
            continue
        ts_raw = (
            commit.get("committedDate")
            or commit.get("authoredDate")
            or commit.get("date")
            or commit.get("timestamp")
        )
        record_author_ts(parse_iso_datetime(ts_raw))

    return human_events, latest_author_ts


def summarize_ci(status_rollup: list[dict[str, Any]] | None) -> dict[str, Any]:
    """Summarize `statusCheckRollup` entries into pass/fail/pending counts."""
    checks = status_rollup or []
    passed = 0
    failed = 0
    pending = 0
    failing_checks: list[str] = []
    pending_checks: list[str] = []

    pass_conclusions = {"SUCCESS", "NEUTRAL", "SKIPPED"}
    fail_conclusions = {
        "FAILURE",
        "TIMED_OUT",
        "ACTION_REQUIRED",
        "CANCELLED",
        "STARTUP_FAILURE",
        "ERROR",
    }
    pending_statuses = {"QUEUED", "IN_PROGRESS", "WAITING", "PENDING", "REQUESTED"}

    for check in checks:
        if not isinstance(check, dict):
            continue
        name = str(check.get("name") or check.get("context") or "unknown")
        if "status" in check or "conclusion" in check:
            status = str(check.get("status") or "").upper()
            conclusion = str(check.get("conclusion") or "").upper()
            if status in pending_statuses or (not conclusion and status != "COMPLETED"):
                pending += 1
                pending_checks.append(name)
            elif conclusion in pass_conclusions:
                passed += 1
            elif conclusion in fail_conclusions:
                failed += 1
                failing_checks.append(name)
            else:
                pending += 1
                pending_checks.append(name)
        else:
            state = str(check.get("state") or "").upper()
            if state == "SUCCESS":
                passed += 1
            elif state in {"FAILURE", "ERROR"}:
                failed += 1
                failing_checks.append(name)
            else:
                pending += 1
                pending_checks.append(name)

    total = passed + failed + pending
    if total == 0:
        ci_status = "none"
        summary = "no checks"
    else:
        parts = [f"{passed}/{total} passed"]
        if failed:
            ci_status = "failing"
            parts.append(f"failing: {', '.join(failing_checks)}")
        elif pending:
            ci_status = "pending"
            parts.append(f"{pending} pending")
        else:
            ci_status = "passing"
        summary = "; ".join(parts)

    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "pending": pending,
        "failing_checks": failing_checks,
        "pending_checks": pending_checks,
        "status": ci_status,
        "summary": summary,
    }


def analyze_pr(
    repo: str,
    number: int,
    pr_data: dict[str, Any],
    inline_comments: list[dict[str, Any]],
    author: str = DEFAULT_AUTHOR,
) -> dict[str, Any]:
    """Analyze fetched PR data and inline comments into a structured report."""
    human_events, latest_author_ts = collect_events(pr_data, inline_comments, author)

    unreplied_raw = [
        ev
        for ev in human_events
        if ev["_dt"] is None or latest_author_ts is None or ev["_dt"] > latest_author_ts
    ]
    unreplied_raw.sort(
        key=lambda ev: ev["_dt"] or datetime.min.replace(tzinfo=timezone.utc)
    )
    unreplied_comments = [
        {k: v for k, v in ev.items() if k != "_dt"} for ev in unreplied_raw
    ]

    state = str(pr_data.get("state") or "UNKNOWN").upper()
    mergeable = str(pr_data.get("mergeable") or "UNKNOWN").upper()
    review_decision = str(pr_data.get("reviewDecision") or "").upper()
    ci = summarize_ci(pr_data.get("statusCheckRollup"))
    has_question = any(c["has_question"] for c in unreplied_comments)
    needs_reply = bool(unreplied_comments) or review_decision == "CHANGES_REQUESTED"

    action_reasons: list[str] = []
    if unreplied_comments:
        action_reasons.append(
            f"{len(unreplied_comments)} unreplied comment(s)"
            + (" (with question)" if has_question else "")
        )
    if review_decision == "CHANGES_REQUESTED":
        action_reasons.append("CHANGES_REQUESTED")
    if ci["failed"] > 0:
        action_reasons.append(f"CI failing ({', '.join(ci['failing_checks'])})")
    if mergeable == "CONFLICTING":
        action_reasons.append("merge conflicts")

    if state in {"CLOSED", "MERGED"}:
        priority = "CLOSED / MERGED"
    elif action_reasons:
        priority = "ACTION NEEDED"
    else:
        priority = "WAITING"

    return {
        "repo": repo,
        "number": number,
        "ref": f"{repo}#{number}",
        "title": str(pr_data.get("title") or ""),
        "url": str(pr_data.get("url") or format_pr_url(repo, number)),
        "state": state,
        "mergeable": mergeable,
        "review_decision": review_decision,
        "updated_at": str(pr_data.get("updatedAt") or ""),
        "latest_author_activity": (
            latest_author_ts.strftime("%Y-%m-%dT%H:%M:%SZ")
            if latest_author_ts is not None
            else None
        ),
        "ci": ci,
        "needs_reply": needs_reply,
        "has_question": has_question,
        "unreplied_comments": unreplied_comments,
        "action_reasons": action_reasons,
        "priority": priority,
        "error": None,
    }


def run_gh(args: list[str], runner: Runner = subprocess.run) -> str:
    """Execute `gh <args>` and return stdout or raise RuntimeError on failure."""
    cmd = ["gh", *args]
    try:
        proc = runner(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
        )
    except FileNotFoundError as exc:
        raise RuntimeError(
            "GitHub CLI (`gh`) was not found on PATH. Install `gh` and run `gh auth login`."
        ) from exc
    except OSError as exc:
        raise RuntimeError(f"Failed to execute {' '.join(cmd)}: {exc}") from exc

    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip()
        raise RuntimeError(f"`{' '.join(cmd)}` failed (exit {proc.returncode}): {detail}")
    return proc.stdout


def fetch_pr_report(
    repo: str,
    number: int,
    author: str = DEFAULT_AUTHOR,
    runner: Runner = subprocess.run,
) -> dict[str, Any]:
    """Fetch PR metadata and inline review comments via `gh` and analyze them."""
    pr_stdout = run_gh(
        [
            "pr",
            "view",
            str(number),
            "--repo",
            repo,
            "--json",
            PR_VIEW_FIELDS,
        ],
        runner=runner,
    )
    pr_data = json.loads(pr_stdout)
    inline_stdout = run_gh(
        ["api", f"repos/{repo}/pulls/{number}/comments"],
        runner=runner,
    )
    inline_comments = json.loads(inline_stdout)
    if not isinstance(inline_comments, list):
        inline_comments = []
    return analyze_pr(repo, number, pr_data, inline_comments, author=author)


def _extract_repo_name(repo_field: Any) -> str:
    """Extract `owner/repo` from `gh search prs` `repository` field."""
    if isinstance(repo_field, dict):
        return str(
            repo_field.get("nameWithOwner")
            or repo_field.get("full_name")
            or repo_field.get("name")
            or ""
        ).strip()
    return str(repo_field or "").strip()


def discover_open_prs(
    author: str = DEFAULT_AUTHOR,
    *,
    include_own: bool = False,
    include_archive: bool = False,
    min_year: int = 2025,
    runner: Runner = subprocess.run,
) -> list[dict[str, Any]]:
    """Discover open upstream PRs authored by `author` using `gh search prs`."""
    stdout = run_gh(
        [
            "search",
            "prs",
            "--author",
            author,
            "--state",
            "open",
            "--limit",
            "50",
            "--json",
            "repository,number,title,url,updatedAt",
        ],
        runner=runner,
    )
    raw_items = json.loads(stdout)
    if not isinstance(raw_items, list):
        return []

    author_lower = author.lower()
    discovered: list[dict[str, Any]] = []
    for item in raw_items:
        if not isinstance(item, dict):
            continue
        repo_obj = item.get("repository")
        repo = _extract_repo_name(repo_obj)
        if not repo or "/" not in repo:
            continue
        repo_owner = repo.split("/", 1)[0]
        if not include_own and repo_owner.lower() == author_lower:
            continue

        updated_at = str(item.get("updatedAt") or "")
        if not include_archive:
            if isinstance(repo_obj, dict) and repo_obj.get("isArchived") is True:
                continue
            dt = parse_iso_datetime(updated_at)
            if dt is not None and dt.year < min_year:
                continue

        number = int(item["number"])
        discovered.append(
            {
                "repo": repo,
                "number": number,
                "ref": f"{repo}#{number}",
                "title": str(item.get("title") or ""),
                "url": str(item.get("url") or format_pr_url(repo, number)),
                "updated_at": updated_at,
            }
        )
    return discovered


def _normalize_registry_entry(raw: Any) -> dict[str, Any]:
    """Normalize a registry PR entry (string or dict) into canonical dict form."""
    if isinstance(raw, str):
        repo, number = parse_pr_ref(raw)
        return {
            "repo": repo,
            "number": number,
            "url": format_pr_url(repo, number),
            "title": "",
            "state": "UNCHECKED",
        }
    if isinstance(raw, dict):
        if "repo" in raw and "number" in raw:
            repo = str(raw["repo"]).strip()
            number = int(raw["number"])
        elif "ref" in raw:
            repo, number = parse_pr_ref(str(raw["ref"]))
        elif "url" in raw:
            repo, number = parse_pr_ref(str(raw["url"]))
        else:
            raise ValueError(f"Invalid PR entry in registry: {raw!r}")
        entry = dict(raw)
        entry["repo"] = repo
        entry["number"] = number
        entry.setdefault("url", format_pr_url(repo, number))
        entry.setdefault("title", "")
        entry.setdefault("state", "UNCHECKED")
        return entry
    raise ValueError(f"Unsupported PR entry type: {type(raw).__name__}")


def load_registry(path: Path) -> dict[str, Any]:
    """Load and deduplicate the PR tracker JSON registry."""
    if not path.exists():
        return {"author": DEFAULT_AUTHOR, "updated_at": None, "prs": []}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Registry at {path} must be a JSON object.")

    author = str(data.get("author") or DEFAULT_AUTHOR).strip() or DEFAULT_AUTHOR
    seen: set[tuple[str, int]] = set()
    normalized_prs: list[dict[str, Any]] = []
    for raw_entry in data.get("prs") or []:
        entry = _normalize_registry_entry(raw_entry)
        key = (entry["repo"].lower(), entry["number"])
        if key not in seen:
            seen.add(key)
            normalized_prs.append(entry)

    return {
        "author": author,
        "updated_at": data.get("updated_at"),
        "prs": normalized_prs,
    }


def save_registry(path: Path, registry: dict[str, Any]) -> None:
    """Write the PR tracker registry JSON cleanly to disk."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(registry, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def add_pr_to_registry(
    registry: dict[str, Any],
    ref_or_url: str,
    *,
    title: str = "",
    url: str = "",
) -> tuple[dict[str, Any], bool]:
    """Add a PR to `registry` if not already present (case-insensitive repo dedup)."""
    repo, number = parse_pr_ref(ref_or_url)
    target_key = (repo.lower(), number)
    prs = registry.setdefault("prs", [])
    for existing in prs:
        if (existing["repo"].lower(), int(existing["number"])) == target_key:
            if title and not existing.get("title"):
                existing["title"] = title
            if url and not existing.get("url"):
                existing["url"] = url
            return existing, False

    entry = {
        "repo": repo,
        "number": number,
        "url": url or format_pr_url(repo, number),
        "title": title,
        "state": "UNCHECKED",
    }
    prs.append(entry)
    return entry, True


def update_registry_with_reports(
    registry: dict[str, Any],
    reports: list[dict[str, Any]],
    *,
    checked_at: str | None = None,
) -> dict[str, Any]:
    """Update registry PR metadata from live PR reports."""
    ts = checked_at or utc_now_iso()
    by_key = {(r["repo"].lower(), int(r["number"])): r for r in reports}
    for entry in registry.get("prs") or []:
        key = (entry["repo"].lower(), int(entry["number"]))
        report = by_key.get(key)
        if not report or report.get("error"):
            continue
        entry["title"] = report["title"] or entry.get("title", "")
        entry["url"] = report["url"] or entry.get("url", "")
        entry["state"] = report["state"]
        entry["priority"] = report["priority"]
        entry["needs_reply"] = report["needs_reply"]
        entry["ci_status"] = report["ci"]["status"]
        entry["ci_summary"] = report["ci"]["summary"]
        entry["review_decision"] = report["review_decision"]
        entry["mergeable"] = report["mergeable"]
        entry["updated_at"] = report["updated_at"]
        entry["last_checked_at"] = ts
    registry["updated_at"] = ts
    return registry


def _group_by_priority(
    reports: list[dict[str, Any]],
    only_actionable: bool = False,
) -> list[tuple[str, list[dict[str, Any]]]]:
    """Group PR reports into ordered priority buckets."""
    buckets = PRIORITY_ORDER[:1] if only_actionable else PRIORITY_ORDER
    grouped: list[tuple[str, list[dict[str, Any]]]] = []
    for bucket in buckets:
        items = [r for r in reports if r.get("priority") == bucket]
        grouped.append((bucket, items))
    return grouped


def render_console_summary(
    reports: list[dict[str, Any]],
    *,
    only_actionable: bool = False,
) -> str:
    """Render concise, high-signal terminal summary grouped by priority."""
    lines: list[str] = []
    action_count = sum(1 for r in reports if r.get("priority") == "ACTION NEEDED")
    waiting_count = sum(1 for r in reports if r.get("priority") == "WAITING")
    closed_count = sum(1 for r in reports if r.get("priority") == "CLOSED / MERGED")
    lines.append(
        f"Tracked PRs: {len(reports)} | ACTION NEEDED: {action_count} | "
        f"WAITING: {waiting_count} | CLOSED / MERGED: {closed_count}"
    )

    for bucket, items in _group_by_priority(reports, only_actionable=only_actionable):
        if not items and only_actionable:
            continue
        lines.append("")
        lines.append(f"=== {bucket} ({len(items)}) ===")
        if not items:
            lines.append("  (none)")
            continue
        for report in items:
            title_part = f" - {report['title']}" if report.get("title") else ""
            lines.append(f"  * {report['ref']}{title_part}")
            if report.get("error"):
                lines.append(f"    Error: {report['error']}")
                lines.append(f"    URL: {report['url']}")
                continue

            review_txt = report.get("review_decision") or "NONE"
            lines.append(
                f"    State: {report['state']} | Review: {review_txt} | "
                f"Mergeable: {report['mergeable']} | CI: {report['ci']['summary']}"
            )
            if report.get("action_reasons"):
                lines.append(f"    Reasons: {', '.join(report['action_reasons'])}")
            lines.append(f"    URL: {report['url']}")
            for comment in report.get("unreplied_comments") or []:
                q_tag = " [QUESTION]" if comment.get("has_question") else ""
                loc = ""
                if comment.get("path"):
                    loc = f" ({comment['path']}"
                    if comment.get("line") is not None:
                        loc += f":{comment['line']}"
                    loc += ")"
                lines.append(
                    f"    -> [{comment['kind']}{q_tag}] @{comment['author']} "
                    f"at {comment['timestamp']}{loc}: {comment['snippet']}"
                )
                lines.append(f"       {comment['url']}")

    if only_actionable and action_count == 0:
        lines.append("")
        lines.append("No PRs currently require reply or action.")
    return "\n".join(lines)


def _md_escape(text: str) -> str:
    """Escape pipe characters and newlines for Markdown table cells."""
    return re.sub(r"\s+", " ", text or "").strip().replace("|", "\\|")


def render_markdown_report(
    reports: list[dict[str, Any]],
    *,
    author: str = DEFAULT_AUTHOR,
    generated_at: str | None = None,
) -> str:
    """Render `docs/PR_TRACKER.md` with 1-command guide, live table, and unreplied section."""
    ts = generated_at or utc_now_iso()
    lines: list[str] = [
        "# Upstream PR Tracker (Cordis)",
        "",
        "Zero-dependency upstream PR status, CI, review, and unreplied-comment tracker.",
        "",
        "## Quick Usage (1 Command)",
        "",
        "In any future chat, just say **`check prs`** or run:",
        "",
        "```bash",
        "# Check all tracked PRs (grouped by ACTION NEEDED / WAITING / CLOSED / MERGED)",
        "python scripts/pr_tracker.py",
        "",
        "# Show only PRs needing a reply or fix",
        "python scripts/pr_tracker.py --only-actionable",
        "",
        "# Discover new open upstream PRs and sync docs/pr-tracker.json + docs/PR_TRACKER.md",
        "python scripts/pr_tracker.py --discover --sync",
        "",
        "# Add a PR manually and sync",
        "python scripts/pr_tracker.py --add owner/repo#123 --sync",
        "```",
        "",
        f"_Author filter: `{author}` | Last synced: `{ts}`_",
        "",
        "## Tracked PRs",
        "",
        "| Priority | PR | Title | State | Review | CI | Needs Reply |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]

    ordered = [
        r
        for bucket in PRIORITY_ORDER
        for r in reports
        if r.get("priority") == bucket
    ]
    for r in ordered:
        pr_link = f"[{r['ref']}]({r['url']})"
        title = _md_escape(r.get("title") or "—")
        if r.get("error"):
            lines.append(
                f"| {r['priority']} | {pr_link} | {title} | ERROR | — | "
                f"{_md_escape(str(r['error']))} | — |"
            )
            continue
        review = r.get("review_decision") or "NONE"
        ci_sum = _md_escape(r["ci"]["summary"])
        reply_flag = "YES" if r.get("needs_reply") else "No"
        if r.get("unreplied_comments"):
            reply_flag = f"YES ({len(r['unreplied_comments'])})"
        lines.append(
            f"| {r['priority']} | {pr_link} | {title} | {r['state']} | "
            f"{review} | {ci_sum} | {reply_flag} |"
        )

    lines.extend(["", "## Action Needed & Unreplied Comments", ""])
    action_items = [r for r in ordered if r.get("priority") == "ACTION NEEDED"]
    if not action_items:
        lines.append("No open PRs currently need action or reply.")
    else:
        for r in action_items:
            lines.append(f"### [{r['ref']}]({r['url']})" + (f" — {r['title']}" if r.get("title") else ""))
            if r.get("error"):
                lines.append(f"- **Error:** {r['error']}")
                lines.append("")
                continue
            if r.get("action_reasons"):
                lines.append(f"- **Action Reasons:** {', '.join(r['action_reasons'])}")
            lines.append(
                f"- **State:** {r['state']} | **Review:** {r.get('review_decision') or 'NONE'} | "
                f"**Mergeable:** {r['mergeable']} | **CI:** {r['ci']['summary']}"
            )
            unreplied = r.get("unreplied_comments") or []
            if unreplied:
                lines.append("- **Unreplied Human Comments:**")
                for c in unreplied:
                    q_badge = " **[QUESTION]**" if c.get("has_question") else ""
                    lines.append(
                        f"  - `{c['kind']}`{q_badge} by **@{c['author']}** "
                        f"({c['timestamp']}) — [link]({c['url']}): {c['snippet']}"
                    )
            lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def build_arg_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser for `scripts/pr_tracker.py`."""
    parser = argparse.ArgumentParser(
        description="Track upstream Cordis PRs, CI checks, reviews, and unreplied comments."
    )
    parser.add_argument(
        "--registry",
        type=Path,
        default=DEFAULT_REGISTRY_PATH,
        help=f"Path to PR registry JSON (default: {DEFAULT_REGISTRY_PATH})",
    )
    parser.add_argument(
        "--markdown",
        type=Path,
        default=DEFAULT_MARKDOWN_PATH,
        help=f"Path to Markdown report updated by --sync (default: {DEFAULT_MARKDOWN_PATH})",
    )
    parser.add_argument(
        "--author",
        type=str,
        default=None,
        help=f"GitHub username of PR author (default: registry author or {DEFAULT_AUTHOR})",
    )
    parser.add_argument(
        "--add",
        action="append",
        default=[],
        metavar="PR",
        help="Add a PR (`owner/repo#num` or GitHub PR URL) to the registry.",
    )
    parser.add_argument(
        "--discover",
        action="store_true",
        help="Discover open upstream PRs via `gh search prs`.",
    )
    parser.add_argument(
        "--include-own",
        action="store_true",
        help="With --discover, include repositories owned by --author.",
    )
    parser.add_argument(
        "--include-archive",
        action="store_true",
        help="With --discover, include pre-2025 or archived repositories.",
    )
    parser.add_argument(
        "--sync",
        action="store_true",
        help="Write updated status to docs/PR_TRACKER.md and docs/pr-tracker.json.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="json_output",
        help="Print structured JSON report.",
    )
    parser.add_argument(
        "--only-actionable",
        action="store_true",
        help="Print only PRs in the ACTION NEEDED bucket.",
    )
    return parser


def main(argv: list[str] | None = None, runner: Runner = subprocess.run) -> int:
    """CLI entry point."""
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    registry = load_registry(args.registry)
    author = args.author or registry.get("author") or DEFAULT_AUTHOR
    registry["author"] = author

    added_refs: list[str] = []
    for ref in args.add:
        entry, added = add_pr_to_registry(registry, ref)
        if added:
            added_refs.append(f"{entry['repo']}#{entry['number']}")

    if args.add:
        save_registry(args.registry, registry)
        if not args.discover and not args.sync and not args.json_output:
            for ref in added_refs:
                print(f"Added {ref} to {args.registry}")
            if not added_refs:
                print(f"All specified PRs are already tracked in {args.registry}")
            return 0

    discovered: list[dict[str, Any]] = []
    if args.discover:
        try:
            discovered = discover_open_prs(
                author=author,
                include_own=args.include_own,
                include_archive=args.include_archive,
                runner=runner,
            )
        except RuntimeError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1

        if args.sync:
            for item in discovered:
                entry, added = add_pr_to_registry(
                    registry,
                    item["ref"],
                    title=item["title"],
                    url=item["url"],
                )
                if added:
                    added_refs.append(f"{entry['repo']}#{entry['number']}")
            save_registry(args.registry, registry)
        elif not args.json_output:
            tracked_keys = {
                (e["repo"].lower(), int(e["number"])) for e in registry.get("prs") or []
            }
            print(f"Discovered {len(discovered)} open upstream PR(s) for @{author}:")
            for item in discovered:
                status_tag = (
                    "[tracked]"
                    if (item["repo"].lower(), item["number"]) in tracked_keys
                    else "[new]"
                )
                print(f"  {status_tag} {item['ref']} - {item['title']} ({item['url']})")
            return 0
        elif args.json_output and not args.sync:
            print(json.dumps({"author": author, "discovered": discovered}, indent=2))
            return 0

    reports: list[dict[str, Any]] = []
    for entry in registry.get("prs") or []:
        repo = entry["repo"]
        number = int(entry["number"])
        try:
            report = fetch_pr_report(repo, number, author=author, runner=runner)
        except (RuntimeError, json.JSONDecodeError) as exc:
            report = {
                "repo": repo,
                "number": number,
                "ref": f"{repo}#{number}",
                "title": entry.get("title", ""),
                "url": entry.get("url") or format_pr_url(repo, number),
                "state": entry.get("state", "UNKNOWN"),
                "mergeable": "UNKNOWN",
                "review_decision": "",
                "updated_at": entry.get("updated_at", ""),
                "latest_author_activity": None,
                "ci": summarize_ci([]),
                "needs_reply": False,
                "has_question": False,
                "unreplied_comments": [],
                "action_reasons": [f"fetch error: {exc}"],
                "priority": "ACTION NEEDED",
                "error": str(exc),
            }
        reports.append(report)

    if args.sync:
        now_iso = utc_now_iso()
        update_registry_with_reports(registry, reports, checked_at=now_iso)
        save_registry(args.registry, registry)
        args.markdown.parent.mkdir(parents=True, exist_ok=True)
        args.markdown.write_text(
            render_markdown_report(reports, author=author, generated_at=now_iso),
            encoding="utf-8",
        )

    if args.json_output:
        filtered = (
            [r for r in reports if r.get("priority") == "ACTION NEEDED"]
            if args.only_actionable
            else reports
        )
        payload = {
            "author": author,
            "generated_at": utc_now_iso(),
            "added": added_refs,
            "discovered": discovered,
            "prs": filtered,
        }
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print(render_console_summary(reports, only_actionable=args.only_actionable))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
