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

_Author filter: `janmejai2002` | Last synced: `2026-12-01T08:18:33Z`_

## Tracked PRs

| Priority | PR | Title | State | Review | CI | Needs Reply |
| --- | --- | --- | --- | --- | --- | --- |
| ACTION NEEDED | [marshmallow-code/marshmallow#3105](https://github.com/marshmallow-code/marshmallow/pull/3105) | test: assert Field.make_error kwargs interpolation and Tuple partial valid_data | OPEN | NONE | 2/2 passed | YES (1) |
| ACTION NEEDED | [urllib3/urllib3#5356](https://github.com/urllib3/urllib3/pull/5356) | test: add type and value invariant tests for Retry.is_retry and Retry.get_retry_after | OPEN | REVIEW_REQUIRED | 37/38 passed; failing: changelog entry | No |
| ACTION NEEDED | [pydantic/pydantic-ai#12331](https://github.com/pydantic/pydantic-ai/pull/12331) | Test `uuid7` timestamp preservation within a millisecond and at the maximum counter | OPEN | APPROVED | 264/266 passed; failing: Package Label, Package Label | No |
| ACTION NEEDED | [anthropics/anthropic-sdk-python#2053](https://github.com/anthropics/anthropic-sdk-python/pull/2053) | test(environments): cover non-dict valid JSON secrets in _sessions_token_from_secret | OPEN | REVIEW_REQUIRED | no checks | YES (2) |
| WAITING | [simonw/sqlite-utils#983](https://github.com/simonw/sqlite-utils/pull/983) | test: verify hash_record key-order independence | OPEN | NONE | 2/2 passed | No |
| WAITING | [theskumar/python-dotenv#763](https://github.com/theskumar/python-dotenv/pull/763) | test(variables): cover Literal equality and NotImplemented semantics | OPEN | NONE | 10/10 passed | No |
| WAITING | [stanfordnlp/dspy#10791](https://github.com/stanfordnlp/dspy/pull/10791) | test: add semantic invariant tests for LabeledFewShot empty trainset and deterministic non-sampled compilation | OPEN | NONE | 24/24 passed | No |

## Action Needed & Unreplied Comments

### [marshmallow-code/marshmallow#3105](https://github.com/marshmallow-code/marshmallow/pull/3105) — test: assert Field.make_error kwargs interpolation and Tuple partial valid_data
- **Action Reasons:** 1 unreplied comment(s)
- **State:** OPEN | **Review:** NONE | **Mergeable:** MERGEABLE | **CI:** 2/2 passed
- **Unreplied Human Comments:**
  - `comment` by **@lafrech** (2026-11-11T21:08:15Z) — [link](https://github.com/marshmallow-code/marshmallow/pull/3105#issuecomment-6807069084): Not sure the latter is intended (#201340).

### [urllib3/urllib3#5356](https://github.com/urllib3/urllib3/pull/5356) — test: add type and value invariant tests for Retry.is_retry and Retry.get_retry_after
- **Action Reasons:** CI failing (changelog entry)
- **State:** OPEN | **Review:** REVIEW_REQUIRED | **Mergeable:** MERGEABLE | **CI:** 37/38 passed; failing: changelog entry

### [pydantic/pydantic-ai#12331](https://github.com/pydantic/pydantic-ai/pull/12331) — Test `uuid7` timestamp preservation within a millisecond and at the maximum counter
- **Action Reasons:** CI failing (Package Label, Package Label)
- **State:** OPEN | **Review:** APPROVED | **Mergeable:** MERGEABLE | **CI:** 264/266 passed; failing: Package Label, Package Label

### [anthropics/anthropic-sdk-python#2053](https://github.com/anthropics/anthropic-sdk-python/pull/2053) — test(environments): cover non-dict valid JSON secrets in _sessions_token_from_secret
- **Action Reasons:** 2 unreplied comment(s)
- **State:** OPEN | **Review:** REVIEW_REQUIRED | **Mergeable:** MERGEABLE | **CI:** no checks
- **Unreplied Human Comments:**
  - `review` by **@mangeshraut712** (2026-11-03T05:32:38Z) — [link](https://github.com/anthropics/anthropic-sdk-python/pull/2053): Good catch on closing that test gap. Testing valid base64-encoded JSON primitives (array, string, int, bool) directly exercises `if not isinstance(parsed, dict): return None` where previously only the `json.JSONDecode...
  - `review` by **@chrikrah** (2026-11-10T00:12:37Z) — [link](https://github.com/anthropics/anthropic-sdk-python/pull/2053): @janmejai2002 I re-ran your mutation check on an export of the head and got the same result, so the 5/6 to 6/6 claim holds outside your environment. ``` # git archive d675cc2 (base 5752c13), Python 3.10 venv, anthropi...
