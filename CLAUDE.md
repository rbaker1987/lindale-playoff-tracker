# CLAUDE.md

Lindale playoff tracker page (`index.html`), with the generator scripts kept as `gen.py.txt` and `genstatic.py.txt`.

## Agents

Use an agent whenever one fits. These are shared agents from the private `rbaker1987/claude-agents` repo; they aren't installed on the PC yet, so until they are, do the step yourself following the same order. Agents can't call other agents, so the main session (or the routine) runs each chain in order. A repo agent in `.claude/agents` with the same name as a shared one would replace it here; this repo has none.

| Work                               | Agent(s), in order                                        |
| ---------------------------------- | --------------------------------------------------------- |
| Scores, sites, kickoff times       | score-checker (two sources must agree)                    |
| Previews, matchups, odds           | sports-analyst                                            |
| Generator script changes           | test-engineer, then pre-pr-checker                        |
| Page updates                       | site-builder, then page-checker                           |
| Before every push                  | secrets-guard, pre-pr-checker                             |
| Branches, commits, PRs, conflicts  | git-shipper, given the check results                      |
| Every PR, before it's marked ready | changelog-writer                                          |
| Before a merge                     | code-reviewer, then git-shipper merges only on Ralph's go |
| After a push or merge              | deploy-watcher                                            |

## Git

- Work on a branch and open a draft PR with git-shipper; merge only on Ralph's go.
- Every PR adds its own entry under `## Unreleased` in `CHANGELOG.md` before it's marked ready (changelog-writer), not after the merge.
- Exception: a scheduled routine's data-only update (new scores, sites or kickoff times) goes straight to `main`, with no PR, after secrets-guard and page-checker pass. Layout, styles, scripts and anything else go through a PR.
