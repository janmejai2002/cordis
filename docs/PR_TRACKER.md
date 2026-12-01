# Upstream PR Tracker (Cordis)

Zero-dependency upstream PR status, CI, review, and unreplied-comment tracker.

## Quick Usage (1 Command)

In any future chat, just say **`check prs`** or run:

```bash
# Check all tracked PRs (grouped by ACTION NEEDED / WAITING / CLOSED / MERGED)
python scripts/pr_tracker.py

# Show only PRs needing a reply or fix
python scripts/pr_tracker.py --only-actionable

# Discover new open upstream PRs and sync docs/pr-tracker.json + docs/PR_TRACKER.md
python scripts/pr_tracker.py --discover --sync

# Add a PR manually and sync
python scripts/pr_tracker.py --add owner/repo#123 --sync
```

_Author filter: `janmejai2002` | Registry: [`docs/pr-tracker.json`](pr-tracker.json)_

## Tracked PRs

| Priority | PR | Title | State | Review | CI | Needs Reply |
| --- | --- | --- | --- | --- | --- | --- |
| UNCHECKED | [simonw/sqlite-utils#983](https://github.com/simonw/sqlite-utils/pull/983) | — | UNCHECKED | — | Run `python scripts/pr_tracker.py --sync` | — |
| UNCHECKED | [theskumar/python-dotenv#763](https://github.com/theskumar/python-dotenv/pull/763) | — | UNCHECKED | — | Run `python scripts/pr_tracker.py --sync` | — |
| UNCHECKED | [marshmallow-code/marshmallow#3105](https://github.com/marshmallow-code/marshmallow/pull/3105) | — | UNCHECKED | — | Run `python scripts/pr_tracker.py --sync` | — |
| UNCHECKED | [urllib3/urllib3#5356](https://github.com/urllib3/urllib3/pull/5356) | — | UNCHECKED | — | Run `python scripts/pr_tracker.py --sync` | — |
| UNCHECKED | [stanfordnlp/dspy#10791](https://github.com/stanfordnlp/dspy/pull/10791) | — | UNCHECKED | — | Run `python scripts/pr_tracker.py --sync` | — |
| UNCHECKED | [pydantic/pydantic-ai#12331](https://github.com/pydantic/pydantic-ai/pull/12331) | — | UNCHECKED | — | Run `python scripts/pr_tracker.py --sync` | — |
| UNCHECKED | [anthropics/anthropic-sdk-python#2053](https://github.com/anthropics/anthropic-sdk-python/pull/2053) | — | UNCHECKED | — | Run `python scripts/pr_tracker.py --sync` | — |

## Action Needed & Unreplied Comments

Run `python scripts/pr_tracker.py --sync` (with `gh` authenticated) to populate live status, CI rollups, and unreplied maintainer comments.
