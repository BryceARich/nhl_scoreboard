# 0158. A team code belongs to a sport, and every game says which sport it is

- **Status:** Proposed
- **Date:** 2026-12-23
- **Issue:** #158

## Context

The app named a game by its two team codes, and looked up logos, colors, names and animations by
code. The NHL and the NFL share ten codes (BUF, CAR, CHI, DAL, DET, MIN, PHI, PIT, SEA, WSH), and some
team names, such as the Jets and the Panthers. DAL at CHI can be two games on one night.

## Decision

- **A `Sport` object holds its teams**: their logos, colors and names. Hockey's is `NHL::SPORT`,
  built from the tables that were already here.
- **Every game and every goal answers `sport`.** Shared code looks a team up through it, with no
  default: a game that doesn't say its sport is an error, not a hockey game.
- **`GameKey` is a game's identity**: sport, home code, away code. The loop, ticker, stats rotation,
  events and animations all use it, in place of four copies of the two-code pair.
- **Favorites are kept by sport** (`Favorites`), so following the NHL's DAL doesn't follow the NFL's.
- **Another sport's art goes in a folder named for the sport**, and the folder is part of the art's name
  (`nfl/jets`). Hockey's files stay where they are.

## Alternatives considered

- **Prefix the codes** (`NFL:DAL`). Small, but the prefix would have to come off wherever a code is
  drawn or compared with a feed.
- **Treat a game with no sport as hockey.** Fewer changes to the specs, but a football game that lost
  its sport would quietly get hockey logos and animations.
- **Move hockey's art to `nhl/` too.** Tidier, but it renames 162 files and changes the art tool for no
  change on the boards. It can be done later by changing only the logo names.

## Consequences

`SportsIngest::NHL::GameScore` doesn't answer `sport`, so it can't be passed straight to the display;
the app already turns each one into a `GameState` (`LiveGames`). A second sport brings a `Sport` and
its art. `--favorite` and `NHL_FAVORITE_TEAM` still mean the NHL's.
