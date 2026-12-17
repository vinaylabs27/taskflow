# Review triage: refactor/legacy-utils

Findings from `/code-review high --include-nits --include-pre-existing` on the `refactor/legacy-utils` branch, with the verdict for each.

| # | Finding | File and line | Verdict | Reason |
|---|---|---|---|---|
| 1 | Renaming `fmt`'s third parameter from `l` to `max_length` breaks calls like `fmt(task, 0, l=40)`: there is no `l` alias | `app/legacy_utils.py:10` | Fix | A real gap before merging. |
| 2 | The file header still says the file is "deliberately messy" and that "nobody dares touch them" | `app/legacy_utils.py:1-2` | Fix | The comment must match the cleaned-up code. |
| 3 | No tests for `fmt` mode 1 medium/low, mode 2 with no tags, or the overdue cutoff at `days=-1` | `tests/test_legacy_utils.py:43` | Fix | Add the missing test cases. |
| 4 | `fmt` returns text longer than the limit when `max_length` is below 3 | `app/legacy_utils.py:13` | Reject | Not exercised by this app and not worth a special case. |
| 5 | `clean_tags` silently drops accented and non-Latin letters (`café` → `caf`, `日本` → removed) | `app/legacy_utils.py:37` | Defer | Pre-existing behaviour, for a later change. |
| 6 | One tag containing `,` or `;` is split into several tags (`'r&d;ops'` → `['rd', 'ops']`) | `app/main.py:46` | Defer | Pre-existing behaviour outside this refactor. |
