# T20 World Cup 2022: the hitter rule that left out the top scorer

In 2023 I built a Tableau dashboard of the 2022 T20 World Cup as MSc coursework. It shortlisted players with fixed filters, and I never looked at who the filters removed. This repository rebuilds the shortlists on open ball by ball data, puts every threshold on a slider, and shows who each rule leaves out.

![The shortlist page](outputs/shortlist.png)

## The question

Which players stood out, and how much does the answer depend on where the lines are drawn?

## What the data says

### Power hitters

The dashboard's rule: at least 3 innings, usually batting in the top three, a strike rate of 140 or more, an average of 17.9 or more, and at least half of the runs in fours and sixes.

9 of 181 batters pass.

| Player | Team | Innings | Runs | Balls | Strike rate | Average |
|---|---|---|---|---|---|---|
| JC Buttler | England | 5 | 207 | 138 | 150.00 | 51.75 |
| BKG Mendis | Sri Lanka | 7 | 198 | 129 | 153.49 | 33.00 |
| AD Hales | England | 5 | 193 | 124 | 155.65 | 48.25 |
| RR Rossouw | South Africa | 4 | 141 | 83 | 169.88 | 35.25 |
| Liton Das | Bangladesh | 5 | 127 | 89 | 142.70 | 25.40 |
| Q de Kock | South Africa | 5 | 124 | 77 | 161.04 | 31.00 |
| MA Jones | Scotland | 3 | 110 | 77 | 142.86 | 36.67 |
| Mohammad Haris | Pakistan | 4 | 97 | 67 | 144.78 | 24.25 |
| FH Allen | New Zealand | 5 | 95 | 51 | 186.27 | 19.00 |

Only 3 of the ten top run scorers are on that list. The rule leaves out the other seven:

| Player | Runs | Why the rule leaves them out |
|---|---|---|
| V Kohli | 296 | Strike rate 136.41 |
| MP O'Dowd | 242 | Strike rate 112.56 |
| SA Yadav | 239 | Usual batting position 4, with a strike rate of 189.68 |
| Sikandar Raza | 219 | Usual batting position 5 |
| L Tucker | 204 | Strike rate 125.15, and 49.0% of runs in fours and sixes |
| P Nissanka | 204 | Strike rate 109.68, and 45.1% of runs in fours and sixes |
| GD Phillips | 201 | Usual batting position 4 |

Move two lines, the strike rate from 140 to 130 and the position from three to four, and the list grows from 9 names to 14. Kohli and Yadav are both on it.

6 of the 9 shortlisted hitters faced fewer than 100 balls. The highest strike rate on the list, 186.27, comes from 51 balls.

### Bowlers

The dashboard's rule: at least 4 innings, an economy of 7 or less, an average of 20 or less, a wicket every 16 balls or fewer, and at least 40% dot balls.

5 of 122 bowlers pass: A Nortje, Shaheen Shah Afridi, J Little, MJ Santner and TG Southee. Only 3 of the ten top wicket takers in the data are among them. Lower the dot ball line from 40% to 35% and the list grows to 7.

### All-rounders

The dashboard had a page called All Rounder and no test for one. The rule here: 75 runs or more at a strike rate of 120 or more, and 5 wickets or more at an economy of 8 or less.

2 of the 107 players who batted and bowled pass.

| Player | Team | Runs | Strike rate | Wickets | Economy |
|---|---|---|---|---|---|
| Sikandar Raza | Zimbabwe | 219 | 147.97 | 10 | 6.50 |
| Shadab Khan | Pakistan | 98 | 168.97 | 11 | 6.35 |

## What it means

- A shortlist is made by its thresholds. The same data gives 9 names or 14, depending on two lines that nobody had argued for.
- "Who does this rule leave out" belongs on the page next to "who passes". The tournament's top scorer missed the hitter list by 3.6 points of strike rate.
- The samples are small. Most of these figures rest on fewer than 100 balls, so they describe one tournament and say little about the player.

## How far to trust the figures

- The data has 39 of the 45 scheduled matches. Three were abandoned without a ball bowled. The other three are the matches Afghanistan played, which the source does not provide: against England, Sri Lanka and Australia.
- Players from England, Sri Lanka and Australia are therefore one match short. SM Curran, for example, is shown with 8 wickets from 5 matches.
- The data has no wicketkeeper or bowling style column.
- Names are written as the source records them, with initials.

## What changed from the 2023 dashboard

- The dashboard used scorecards collected from a cricket website. They are not republished here. This version uses open data with a stated licence, so a few figures differ.
- Fixed filters became sliders, and every figure shows its innings and balls.
- Each rule lists who it leaves out.
- There is a real all-rounder test.
- The dashboard set out to pick a best eleven and never named one. I have not named one here either: without keepers, bowling styles and the three missing matches, a named team would claim more than the data supports.
- The report said three bowlers could bowl a side out for about 110. A bowler may bowl four overs at most, so three bowlers cover 12 of the 20. That claim is dropped.

## Run it

```
python analysis/shortlist.py
```

Python 3, standard library only. It reads the three tables in `data/`, writes the tables and the page, and runs 11 tests. Open `outputs/shortlist.html` in a browser to move the sliders.

To rebuild the tables from the source, download `icc_mens_t20_world_cup_json.zip` from https://cricsheet.org/downloads/, unzip it and run:

```
python data/make_tables.py path/to/unzipped/folder
```

## What is in the repository

| Path | What it is |
|---|---|
| `data/matches.csv` | The 39 matches: date, teams, result, scores |
| `data/batting.csv`, `data/bowling.csv` | One row per player per match |
| `data/make_tables.py` | Builds those tables from Cricsheet's match files |
| `analysis/shortlist.py` | Player totals, the three rules, the page and the tests |
| `outputs/shortlist.html` | The page with the sliders |
| `outputs/batters.csv`, `outputs/bowlers.csv` | Every player's tournament figures |
| `outputs/power-hitters.csv`, `outputs/bowler-shortlist.csv`, `outputs/all-rounders.csv` | Who passes each rule |
| `outputs/top-ten-scorers-and-the-rule.csv`, `outputs/top-ten-wicket-takers-and-the-rule.csv` | The leading players against each rule |
| `outputs/summary.md`, `outputs/shortlist.png` | The summary and a picture of the page |

## Source

Ball by ball data from Cricsheet, https://cricsheet.org, made available under the Open Data Commons Attribution License 1.0. See `data/README.md`.
