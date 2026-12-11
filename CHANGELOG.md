# Changelog

## Unreleased

### Added

- TOTR Media's semifinal preview (Dec 11) on the Springtown card: DL Luis Lazcano (6 sacks, 21 TFL) and Springtown's team totals (22 sacks, 69 TFL), Kaine Hill's season total of 4,316 yds and 49 TD, and TOTR's media pick of Lindale by 3 with its key matchup. The key-players source note now names the Dec 10 Tyler Morning Telegraph totals and says stats are as of Dec 11 (#8).
- Game-day refresh for the Springtown semifinal: game-night weather from the NWS Prosper forecast of 5:06 a.m. Dec 11 (59 at kickoff, south wind with gusts near 30, dry); Lindale and Springtown key-player season totals from the Tyler Morning Telegraph's Dec 10 preview; Rome Ewell shown as a Louisville signee; WR Drew Brinkley added to the Springtown cards; coach records, first meeting and program scoring record in the notes (#6).
- Semifinal watch and listen links: the next-game card gets a Watch/listen line with the NFHS Network stream UIL lists for Lindale vs. Springtown (subscription) and OnTheCall.net radio play-by-play, the road-to-the-title note links both, and the Springtown card gets one Smoaky forum fan-talk note (poll 43-5 Lindale on Dec 10) (#5).
- PR hand-off rules in `CLAUDE.md`: every PR handed to Ralph is out of draft, up to date with the base branch, passing CI and linked; plus usage pacing early in the week (#4).
- End-of-season page: once Lindale is knocked out, the page still builds and turns into a general playoff score tracker: it leads with the bracket of the teams still alive, then this round's games, all playoff results, the teams-still-alive table and the charts, and Lindale gets one line in the intro (its final score, round and record). The next game, game-night weather, key players, Lindale odds cards, road to the title and Lindale's season table are left out. If Lindale wins state, the page shows the final result box, games, charts and results. gen.py no longer stops on rounds Lindale won't play (#3).
- CLAUDE.md with the agent map: which shared agent handles each kind of work, and a changelog entry inside every PR (#1).
- tools/check_build.py confirms index.html matches a fresh build and checks the page markup; genstatic now also builds on Windows (#2).
- Rule in `CLAUDE.md` to resolve review comments before a PR is merged or handed back: address each comment, mark each addressed review conversation resolved, and reply under comments in the PR's main conversation (#7).
