"""Build the three tables in data/ from Cricsheet's T20 World Cup match files.

Run:    python data/make_tables.py path/to/unzipped/icc_mens_t20_world_cup_json
Reads:  one JSON file per match, from https://cricsheet.org/downloads/icc_mens_t20_world_cup_json.zip
Writes: data/matches.csv, data/batting.csv and data/bowling.csv for the 2022 tournament.

Standard library only.
"""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIRST_DAY, LAST_DAY = "2022-10-16", "2022-11-13"
BOWLER_WICKETS = {"bowled", "caught", "caught and bowled", "lbw", "stumped", "hit wicket"}


def write(name, columns, rows):
    with open(HERE / name, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python data/make_tables.py path/to/unzipped/folder")
    matches, batting, bowling = [], [], []
    files = []
    for path in Path(sys.argv[1]).glob("*.json"):
        match = json.loads(path.read_text(encoding="utf-8"))
        if FIRST_DAY <= match["info"]["dates"][0] <= LAST_DAY:
            files.append((match["info"]["dates"][0], int(path.stem), match))
    for date, match_id, match in sorted(files, key=lambda item: item[:2]):
        info = match["info"]
        outcome = info["outcome"]
        event = info.get("event", {})
        totals = []
        for innings in match["innings"]:
            if innings.get("super_over"):
                continue
            team = innings["team"]
            fielding = [t for t in info["teams"] if t != team][0]
            order, bat, bowl = [], {}, {}
            total = 0
            for over in innings.get("overs", []):
                for ball in over["deliveries"]:
                    extras = ball.get("extras", {})
                    runs = ball["runs"]
                    total += runs["total"]
                    for name in (ball["batter"], ball["non_striker"]):
                        if name not in order:
                            order.append(name)
                            bat[name] = {"match_id": match_id, "date": date, "team": team, "batter": name,
                                         "position": len(order), "runs": 0, "balls": 0, "fours": 0,
                                         "sixes": 0, "out": 0}
                    b = bat[ball["batter"]]
                    b["runs"] += runs["batter"]
                    if "wides" not in extras:
                        b["balls"] += 1
                    if not runs.get("non_boundary"):
                        b["fours"] += runs["batter"] == 4
                        b["sixes"] += runs["batter"] == 6
                    w = bowl.setdefault(ball["bowler"], {"match_id": match_id, "date": date, "team": fielding,
                                                         "bowler": ball["bowler"], "balls": 0, "runs": 0,
                                                         "wickets": 0, "dot_balls": 0})
                    conceded = runs["total"] - extras.get("byes", 0) - extras.get("legbyes", 0) - extras.get("penalty", 0)
                    w["runs"] += conceded
                    if "wides" not in extras and "noballs" not in extras:
                        w["balls"] += 1
                        w["dot_balls"] += conceded == 0
                    for wicket in ball.get("wickets", []):
                        if wicket["kind"] != "retired hurt":
                            bat[wicket["player_out"]]["out"] = 1
                        if wicket["kind"] in BOWLER_WICKETS:
                            w["wickets"] += 1
            batting.extend(bat[name] for name in order)
            bowling.extend(bowl.values())
            totals.append("%s %d" % (team, total))
        matches.append({
            "match_id": match_id, "date": date,
            "stage": event.get("stage") or "Group " + str(event.get("group", "")),
            "team1": info["teams"][0], "team2": info["teams"][1],
            "result": "win" if "winner" in outcome else outcome.get("result", ""),
            "winner": outcome.get("winner", ""),
            "decided_by": outcome.get("method", ""),
            "scores": "; ".join(totals),
            "city": info.get("city", ""),
        })
    write("matches.csv", list(matches[0]), matches)
    write("batting.csv", list(batting[0]), batting)
    write("bowling.csv", list(bowling[0]), bowling)
    print("%d matches, %d batting rows, %d bowling rows" % (len(matches), len(batting), len(bowling)))


if __name__ == "__main__":
    main()
