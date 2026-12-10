# Changelog

## Unreleased

### Added

- PR hand-off rules in `CLAUDE.md`: every PR handed to Ralph is out of draft, up to date with the base branch, passing CI and linked; plus usage pacing early in the week (#4).
- End-of-season page: once Lindale is knocked out, the page still builds and turns into a general playoff score tracker: it leads with the bracket of the teams still alive, then this round's games, all playoff results, the teams-still-alive table and the charts, and Lindale gets one line in the intro (its final score, round and record). The next game, game-night weather, key players, Lindale odds cards, road to the title and Lindale's season table are left out. If Lindale wins state, the page shows the final result box, games, charts and results. gen.py no longer stops on rounds Lindale won't play (#3).
- CLAUDE.md with the agent map: which shared agent handles each kind of work, and a changelog entry inside every PR (#1).
- tools/check_build.py confirms index.html matches a fresh build and checks the page markup; genstatic now also builds on Windows (#2).
