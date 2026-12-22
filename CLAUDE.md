# CLAUDE.md

Lindale sports page. Football is `index.html`, built from the generator scripts kept as `gen.py.txt` and `genstatic.py.txt`. Each sport is a tab in the bar at the top of the page. Football stays at `index.html` so old links keep working; each other sport gets its own page beside it, built by `sports.py.txt` (one entry in its `TEAMS` list per page, data above it; `meet=True` for sports with meets instead of games, like track and field), added one sport per PR. Boys and girls teams get separate tabs, boys first (Ralph, Dec 21: "for all sports split girls and boys into separate tabs"). Every sport page except Football has six sections, each with a Sources line (Ralph, Dec 21): Coming up, Results, Rankings, Key players, Coach, History, plus District standings and Playoff bracket where official data exists (Ralph, Dec 22); their content is in `EXTRA` in `sports.py.txt`, and Football stays as it is. Rankings are published ones only. A section with no data is hidden (Ralph, Dec 22). The tab bar never scrolls: it folds into a menu button when the tabs don't fit (Ralph, Dec 21), using `NAV_JS` and the nav CSS kept the same in both scripts. The tab list is `SPORTS`, kept the same in every script (`tests/test_sports_tabs.py` checks it), and a new sport's page and script go in `PAGES` and `SCRIPTS` in `tools/check_build.py`. Sport order Ralph picked (Dec 21): basketball, soccer, baseball, softball, track and field, tennis, golf, powerlifting, volleyball, cross country. Official info only, Lindale only: no predictions, odds or picks, and no injury notes about players.

## Agents

Use an agent whenever one fits. These are shared agents from the private `rbaker1987/claude-agents` repo. On the PC they're linked into `.claude/agents` from a local clone, so pulling that repo updates them. In cloud sessions and routines, where they aren't installed, do the step yourself following the same order. Agents can't call other agents, so the main session (or the routine) runs each chain in order. A repo agent in `.claude/agents` with the same name as a shared one would replace it here; this repo has none.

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

## PR hand-off rules

Ralph's rules for any PR handed to him to merge:

- Mark it ready for review first. Never hand over a draft.
- Resolve review comments first: address every review comment and mark each addressed review conversation resolved before handing the PR back. Comments in the PR's main conversation have no Resolve button, so reply under each one saying how it was handled.
- Bring it up to date with the base branch, including everything merged since it was opened, and make sure CI passes on the updated branch.
- Give him the link to each PR that's ready to merge.
- Ralph merges PRs himself, by squash merge.
- Usage pacing: the usage week resets Thursday 2 AM Central. Early in the week, work lightly so scheduled routines have usage all week. Heavier repo work waits for leftover usage, mainly the Wednesday evening push.
