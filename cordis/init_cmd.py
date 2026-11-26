"""Cordis 1-command local developer guard initializer (`cordis init`).

Creates `cordis.toml` and idempotently installs/verifies git pre-commit and
Claude Code (`.claude/settings.json`) hooks without clobbering existing user
configurations. 100% Python Standard Library.
"""
from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from cordis.hooks import (
    HookInstallAction,
    ensure_claude_settings_hooks,
    ensure_git_pre_commit_hook,
)

DEFAULT_CORDIS_TOML = """\
# Cordis Adversarial Verification Configuration
# Docs: https://github.com/janmejai2002/cordis

# Path prefixes excluded from `cordis verify-git`
exclude_paths = [
  "migrations/",
  "generated/",
  "docs/",
]

# Maximum Mock-to-Assertion Ratio (MAR) before Gate 1 flags mock abuse
mar_threshold = 0.25

# Enabled verification gates ("gate0", "gate1", "gate2", "gate3a")
enabled_gates = ["gate0", "gate1", "gate2", "gate3a"]

# Optional custom test command for repo-scoped Gate 2 mutation testing.
# Uncomment to override automatic pytest discovery:
# test_command = ["pytest", "-q"]
"""


def _ensure_cordis_toml(
    repo_path: Path,
    dry_run: bool = False,
    force: bool = False,
) -> HookInstallAction:
    """Creates `cordis.toml` if missing, or overwrites only when `force=True`."""
    toml_path = repo_path / "cordis.toml"
    existed = toml_path.is_file()

    if existed and not force:
        return HookInstallAction(
            target="cordis.toml",
            path=str(toml_path),
            status="unchanged",
            detail="Already exists (use --force to overwrite)",
        )

    if not dry_run:
        toml_path.write_text(DEFAULT_CORDIS_TOML, encoding="utf-8", newline="\n")

    status = "updated" if existed else "created"
    detail = "Overwrote cordis.toml (--force)" if existed else "Created default cordis.toml"
    return HookInstallAction(
        target="cordis.toml",
        path=str(toml_path),
        status=status,
        detail=detail,
    )


def _format_status_label(status: str, dry_run: bool) -> str:
    if dry_run and status in ("created", "updated"):
        return f"WOULD {status.upper()}"
    return status.upper()


def run_init(
    repo_dir: str = ".",
    dry_run: bool = False,
    force: bool = False,
    install_hooks: bool = True,
) -> int:
    """Initializes Cordis local developer guards in `repo_dir`.

    - Creates a well-commented `cordis.toml` if missing (never overwrites unless `force=True`).
    - When `install_hooks=True`, idempotently installs/verifies git pre-commit and
      `.claude/settings.json` PreToolUse/Stop hooks while preserving existing user hooks.
    - When `dry_run=True`, prints all planned actions without modifying any files.
    """
    repo_path = Path(repo_dir).resolve()
    if not repo_path.is_dir():
        print(f"🛑 [Cordis Init]: Repository directory does not exist: {repo_path}")
        return 1

    actions: list[HookInstallAction] = []
    actions.append(_ensure_cordis_toml(repo_path, dry_run=dry_run, force=force))

    if install_hooks:
        actions.append(ensure_git_pre_commit_hook(repo_dir=str(repo_path), dry_run=dry_run))
        actions.append(
            ensure_claude_settings_hooks(
                repo_dir=str(repo_path),
                dry_run=dry_run,
                filename="settings.json",
            )
        )

    mode_banner = " (DRY RUN — no files written)" if dry_run else ""
    print(f"🛡️ Cordis Init{mode_banner}")
    print(f"  Repository: {repo_path}")
    print("")

    has_error = False
    for action in actions:
        label = _format_status_label(action.status, dry_run=dry_run)
        if action.status == "error":
            has_error = True
            icon = "❌"
        elif action.status in ("created", "updated"):
            icon = "📝" if dry_run else "✅"
        elif action.status == "skipped":
            icon = "⚠️"
        else:
            icon = "✔️"
        print(f"  {icon} [{label}] {action.target}: {action.path}")
        if action.detail:
            print(f"      {action.detail}")

    if has_error:
        print("\n🛑 [Cordis Init]: Completed with errors. Fix the issues above and re-run `cordis init`.")
        return 1

    print("\nNext steps:")
    if dry_run:
        print("  1. Re-run `cordis init` without `--dry-run` to apply these changes.")
    else:
        print("  1. Review `cordis.toml` and customize `exclude_paths`, `mar_threshold`, or `test_command`.")
    print("  2. Run `cordis verify-git --base-ref HEAD~1` to prosecute your latest diff.")
    print("  3. Run `cordis demo` to see Gates 1–3B catch a counterfeit-red agent patch.")
    return 0


def _handle_init_args(args: argparse.Namespace) -> int:
    return run_init(
        repo_dir=args.repo_dir,
        dry_run=args.dry_run,
        force=args.force,
        install_hooks=not args.no_hooks,
    )


def register_init_subcommand(subparsers: Any) -> argparse.ArgumentParser:
    """Registers the `init` subcommand on an argparse subparsers object."""
    init_p = subparsers.add_parser(
        "init",
        help="Initialize cordis.toml and idempotently install git & Claude Code hooks",
    )
    init_p.add_argument(
        "--repo-dir",
        default=".",
        help="Repository root directory (default: .)",
    )
    init_p.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview planned changes without creating or modifying files",
    )
    init_p.add_argument(
        "--force",
        action="store_true",
        help="Overwrite an existing cordis.toml file",
    )
    init_p.add_argument(
        "--no-hooks",
        action="store_true",
        help="Only create cordis.toml; skip git pre-commit and Claude Code hook setup",
    )
    init_p.set_defaults(func=_handle_init_args)
    return init_p
