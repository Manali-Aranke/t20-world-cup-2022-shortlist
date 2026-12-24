# Data

Three tables for the ICC Men's T20 World Cup 2022, 16 October to 13 November 2022.

## matches.csv

39 rows, one per match.

| Column | Meaning |
|---|---|
| `match_id` | Cricsheet's match number |
| `date` | Date of the match |
| `stage` | Group A or B (first round), Group 1 or 2 (Super 12), Semi Final or Final |
| `team1`, `team2` | The two teams |
| `result` | `win` or `no result` |
| `winner` | The winning team |
| `decided_by` | Blank, or `D/L` for a rain-adjusted target |
| `scores` | Each side's total, batting first then second |
| `city` | City of the ground |

## batting.csv

647 rows, one per batter per match.

| Column | Meaning |
|---|---|
| `match_id`, `date`, `team`, `batter` | The match and the player |
| `position` | Place in the batting order in that innings |
| `runs`, `balls` | Runs scored and balls faced. A wide is not a ball faced |
| `fours`, `sixes` | Boundaries hit |
| `out` | 1 if dismissed, 0 if not out |

## bowling.csv

464 rows, one per bowler per match.

| Column | Meaning |
|---|---|
| `match_id`, `date`, `team`, `bowler` | The match and the player |
| `balls` | Legal balls bowled. Wides and no-balls are not counted |
| `runs` | Runs against the bowler. Byes and leg byes are not counted |
| `wickets` | Wickets credited to the bowler. Run outs are not counted |
| `dot_balls` | Legal balls with no run against the bowler |

## What is missing

The tournament scheduled 45 matches. Three were abandoned without a ball bowled. The source does not provide the three matches Afghanistan played, against England, Sri Lanka and Australia. Players from those three teams are one match short.

## Source and licence

Contains information from Cricsheet, https://cricsheet.org, which is made available under the Open Data Commons Attribution License (ODC-By) 1.0: https://opendatacommons.org/licenses/by/1-0/

File used: `icc_mens_t20_world_cup_json.zip` from https://cricsheet.org/downloads/, downloaded on 25 December 2026.

The three tables are made from those files and are shared under the same licence. Credit Cricsheet if you reuse them.

## What was changed from the source

- Only the 2022 tournament is kept.
- The ball by ball records are added up to one row per player per match.
- The names of match officials and the full squad lists are left out.

## Rebuild it

```
python data/make_tables.py path/to/unzipped/icc_mens_t20_world_cup_json
```
