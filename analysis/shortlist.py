"""T20 World Cup 2022: player shortlists from stated rules, and who each rule leaves out.

Run:    python analysis/shortlist.py
Reads:  data/matches.csv, data/batting.csv, data/bowling.csv (from Cricsheet)
Writes: outputs/*.csv, outputs/summary.md and outputs/shortlist.html, then runs the tests.

Standard library only.
"""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"

# The thresholds of my 2023 dashboard. Each one can be moved on the page.
HITTER = {"innings": 3, "position": 3, "strike_rate": 140, "average": 17.9, "boundary_share": 50}
BOWLER = {"innings": 4, "economy": 7, "average": 20, "strike_rate": 16, "dot_share": 40}
# New in this version. The dashboard had no all-rounder rule.
ALL_ROUNDER = {"runs": 75, "bat_strike_rate": 120, "wickets": 5, "economy": 8}

# For each rule: is the threshold a floor ("min") or a ceiling ("max")?
SIDE = {
    "hitter": {"innings": "min", "position": "max", "strike_rate": "min", "average": "min", "boundary_share": "min"},
    "bowler": {"innings": "min", "economy": "max", "average": "max", "strike_rate": "max", "dot_share": "min"},
    "all_rounder": {"runs": "min", "bat_strike_rate": "min", "wickets": "min", "economy": "max"},
}
LABEL = {
    "innings": "innings", "position": "batting position", "strike_rate": "strike rate", "average": "average",
    "boundary_share": "share of runs in fours and sixes", "economy": "economy", "dot_share": "dot ball share",
    "runs": "runs", "bat_strike_rate": "strike rate", "wickets": "wickets",
}


def read(name):
    with open(ROOT / "data" / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def ratio(top, bottom, scale=1.0, digits=2):
    return round(scale * top / bottom, digits) if bottom else None


def batters(rows):
    grouped = defaultdict(list)
    for row in rows:
        grouped[(row["batter"], row["team"])].append(row)
    table = []
    for (name, team), innings in grouped.items():
        runs = sum(int(r["runs"]) for r in innings)
        balls = sum(int(r["balls"]) for r in innings)
        outs = sum(int(r["out"]) for r in innings)
        boundary_runs = sum(4 * int(r["fours"]) + 6 * int(r["sixes"]) for r in innings)
        table.append({
            "name": name, "team": team, "innings": len(innings), "runs": runs, "balls": balls, "outs": outs,
            "strike_rate": ratio(runs, balls, 100),
            "average": ratio(runs, outs),
            "position": int(sum(int(r["position"]) for r in innings) / len(innings) + 0.5),
            "boundary_share": ratio(boundary_runs, runs, 100, 1),
        })
    return sorted(table, key=lambda p: (-p["runs"], p["name"]))


def bowlers(rows):
    grouped = defaultdict(list)
    for row in rows:
        grouped[(row["bowler"], row["team"])].append(row)
    table = []
    for (name, team), innings in grouped.items():
        balls = sum(int(r["balls"]) for r in innings)
        runs = sum(int(r["runs"]) for r in innings)
        wickets = sum(int(r["wickets"]) for r in innings)
        dots = sum(int(r["dot_balls"]) for r in innings)
        table.append({
            "name": name, "team": team, "innings": len(innings), "balls": balls,
            "overs": "%d.%d" % divmod(balls, 6), "runs": runs, "wickets": wickets,
            "economy": ratio(6 * runs, balls),
            "average": ratio(runs, wickets),
            "strike_rate": ratio(balls, wickets),
            "dot_share": ratio(dots, balls, 100, 1),
        })
    return sorted(table, key=lambda p: (-p["wickets"], p["economy"] or 99, p["name"]))


def all_rounders(bat, bowl):
    with_ball = {(p["name"], p["team"]): p for p in bowl}
    table = []
    for b in bat:
        w = with_ball.get((b["name"], b["team"]))
        if w:
            table.append({
                "name": b["name"], "team": b["team"], "runs": b["runs"], "balls_faced": b["balls"],
                "bat_strike_rate": b["strike_rate"], "wickets": w["wickets"], "overs": w["overs"],
                "economy": w["economy"],
            })
    return sorted(table, key=lambda p: (-(p["runs"] + 20 * p["wickets"]), p["name"]))


def failures(player, rule, kind):
    """The conditions of a rule that this player does not meet."""
    missed = []
    for key, limit in rule.items():
        value = player[key]
        ok = value is not None and (value >= limit if SIDE[kind][key] == "min" else value <= limit)
        if not ok:
            missed.append(key)
    return missed


def passing(players, rule, kind):
    return [p for p in players if not failures(p, rule, kind)]


def write_csv(name, rows, columns=None):
    OUT.mkdir(exist_ok=True)
    columns = columns or list(rows[0])
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


PAGE = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>T20 World Cup 2022: shortlists from stated rules</title>
<style>
body{margin:0;padding:26px;background:#fbf8f1;color:#102f27;font:15px/1.45 system-ui,sans-serif}
h1{margin:0 0 4px;font-size:26px} .lead{margin:0 0 20px;max-width:900px}
section{background:#fff;border:1px solid #e2dccb;border-radius:12px;padding:18px 20px;margin-bottom:20px}
h2{margin:0 0 4px;font-size:19px} h3{margin:0 0 8px;font-size:15px} .sub{margin:0 0 14px;color:#4c5e56}
.ctl{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:10px 18px;margin-bottom:14px}
label{display:block;font-size:13px} label b{float:right}
input[type=range]{width:100%;accent-color:#185844;margin:2px 0 0}
.cols{display:grid;grid-template-columns:minmax(0,1.9fr) minmax(0,1fr);gap:22px;align-items:start}
.cols>div{min-width:0} .tb{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:13.5px}
th,td{text-align:right;padding:5px 7px;border-bottom:1px solid #ece7d9;white-space:nowrap}
th:first-child,td:first-child,th:nth-child(2),td:nth-child(2){text-align:left}
th{font-weight:600;color:#4c5e56}
.count{margin:0 0 8px;font-weight:700}
ul{list-style:none;margin:0;padding:0;font-size:13.5px}
li{display:grid;grid-template-columns:1fr auto;gap:8px;padding:5px 0;border-bottom:1px solid #ece7d9}
li small{grid-column:1/-1;color:#8a4b12}
.in{color:#185844;font-weight:700} .out{color:#8a4b12;font-weight:700}
footer{color:#4c5e56;font-size:13px;max-width:900px}
@media(max-width:1080px){.cols{grid-template-columns:minmax(0,1fr)}}
@media(max-width:560px){body{padding:14px}section{padding:14px 12px}}
</style>
<h1>T20 World Cup 2022: who each rule keeps, and who it leaves out</h1>
<p class="lead">Move a slider and the shortlist changes. Figures cover 39 of the 42 matches that were played:
the open data does not include the three matches Afghanistan played, so players from England, Sri Lanka and
Australia are one match short.</p>
<div id="app"></div>
<footer>Ball by ball data: Cricsheet (cricsheet.org), Open Data Commons Attribution License 1.0.
Strike rate is runs per 100 balls for a batter and balls per wicket for a bowler. A dot ball is a legal ball
with no run against the bowler. Names are written as Cricsheet records them.</footer>
<script>
const DATA = __DATA__;
const PANELS = [
 {id:"hitter", title:"Power hitters", sub:"Top order batters who score fast and in boundaries.", rows:DATA.batters,
  ctl:[["innings","Innings, at least",1,7,1],["position","Usual batting position, up to",1,8,1],
       ["strike_rate","Strike rate, at least",80,200,1],["average","Average, at least",0,60,0.1],
       ["boundary_share","Runs from fours and sixes, at least %",0,90,1]],
  cols:[["name","Player"],["team","Team"],["innings","Inns"],["runs","Runs"],["balls","Balls"],["strike_rate","SR"],
        ["average","Avg"],["position","Pos"],["boundary_share","4s, 6s %"]],
  side:"Top ten run scorers against this rule", top:"runs"},
 {id:"bowler", title:"Bowlers", sub:"Bowlers who take wickets cheaply and keep the scoring down.", rows:DATA.bowlers,
  ctl:[["innings","Innings, at least",1,7,1],["economy","Economy, up to",4,12,0.25],["average","Average, up to",5,40,1],
       ["strike_rate","Balls per wicket, up to",6,30,1],["dot_share","Dot balls, at least %",20,60,1]],
  cols:[["name","Player"],["team","Team"],["innings","Inns"],["overs","Overs"],["wickets","Wkts"],["economy","Econ"],
        ["average","Avg"],["strike_rate","SR"],["dot_share","Dots %"]],
  side:"Top ten wicket takers against this rule", top:"wickets"},
 {id:"all_rounder", title:"All-rounders", sub:"Players who pass a batting test and a bowling test at once.", rows:DATA.all_rounders,
  ctl:[["runs","Runs, at least",0,250,5],["bat_strike_rate","Strike rate, at least",80,200,1],
       ["wickets","Wickets, at least",0,13,1],["economy","Economy, up to",4,12,0.25]],
  cols:[["name","Player"],["team","Team"],["runs","Runs"],["balls_faced","Balls"],["bat_strike_rate","SR"],
        ["wickets","Wkts"],["overs","Overs"],["economy","Econ"]],
  side:"", top:""}
];
const state = JSON.parse(JSON.stringify(DATA.rules));
function missed(p, id){
  return Object.keys(state[id]).filter(k => {
    const v = p[k], lim = state[id][k];
    return !(v !== null && (DATA.side[id][k] === "min" ? v >= lim : v <= lim));
  });
}
const DEC = {strike_rate:2, average:2, economy:2, bat_strike_rate:2, boundary_share:1, dot_share:1};
function cell(v, k){ return v === null ? "" : (k in DEC ? v.toFixed(DEC[k]) : v); }
function draw(panel){
  const box = document.getElementById(panel.id);
  const keep = panel.rows.filter(p => missed(p, panel.id).length === 0);
  box.querySelector(".count").textContent = keep.length + " of " + panel.rows.length + " players pass";
  box.querySelector("tbody").innerHTML = keep.map(p =>
    "<tr>" + panel.cols.map(c => "<td>" + cell(p[c[0]], c[0]) + "</td>").join("") + "</tr>").join("");
  if (!panel.top) return;
  const top = panel.rows.slice().sort((a, b) => b[panel.top] - a[panel.top]).slice(0, 10);
  box.querySelector("ul").innerHTML = top.map(p => {
    const m = missed(p, panel.id);
    return "<li><span>" + p.name + ", " + p[panel.top] + " " + panel.top + "</span>" +
      (m.length ? '<span class="out">left out</span><small>' + m.map(k => DATA.label[k] + " " + cell(p[k], k)).join(", ") + "</small>"
                : '<span class="in">in</span>') + "</li>";
  }).join("");
}
document.getElementById("app").innerHTML = PANELS.map(panel =>
  '<section id="' + panel.id + '"><h2>' + panel.title + '</h2><p class="sub">' + panel.sub + '</p><div class="ctl">' +
  panel.ctl.map(c => '<label>' + c[1] + ' <b></b><input type="range" data-k="' + c[0] + '" min="' + c[2] +
    '" max="' + c[3] + '" step="' + c[4] + '" value="' + state[panel.id][c[0]] + '"></label>').join("") +
  '</div><div class="' + (panel.top ? "cols" : "") + '"><div><p class="count"></p><div class="tb"><table><thead><tr>' +
  panel.cols.map(c => "<th>" + c[1] + "</th>").join("") + '</tr></thead><tbody></tbody></table></div></div>' +
  (panel.top ? "<div><h3>" + panel.side + "</h3><ul></ul></div>" : "") + "</div></section>").join("");
PANELS.forEach(panel => {
  document.querySelectorAll("#" + panel.id + " input").forEach(input => {
    const show = () => { input.previousElementSibling.textContent = input.value; };
    input.addEventListener("input", () => { state[panel.id][input.dataset.k] = Number(input.value); show(); draw(panel); });
    show();
  });
  draw(panel);
});
</script></html>
"""


def top_ten(players, key, rule, kind):
    rows = []
    for p in sorted(players, key=lambda q: -q[key])[:10]:
        missed = failures(p, rule, kind)
        rows.append({"name": p["name"], "team": p["team"], key: p[key],
                     "passes_the_rule": "no" if missed else "yes",
                     "why_not": "; ".join("%s %s" % (LABEL[k], p[k]) for k in missed)})
    return rows


def main():
    matches, bat_rows, bowl_rows = read("matches.csv"), read("batting.csv"), read("bowling.csv")
    bat, bowl = batters(bat_rows), bowlers(bowl_rows)
    both = all_rounders(bat, bowl)
    hitters = passing(bat, HITTER, "hitter")
    bowl_list = passing(bowl, BOWLER, "bowler")
    all_list = passing(both, ALL_ROUNDER, "all_rounder")
    scorers = top_ten(bat, "runs", HITTER, "hitter")
    takers = top_ten(bowl, "wickets", BOWLER, "bowler")

    write_csv("batters.csv", bat)
    write_csv("bowlers.csv", bowl)
    write_csv("power-hitters.csv", hitters)
    write_csv("bowler-shortlist.csv", bowl_list)
    write_csv("all-rounders.csv", all_list)
    write_csv("top-ten-scorers-and-the-rule.csv", scorers)
    write_csv("top-ten-wicket-takers-and-the-rule.csv", takers)

    data = {"batters": bat, "bowlers": bowl, "all_rounders": both, "side": SIDE, "label": LABEL,
            "rules": {"hitter": HITTER, "bowler": BOWLER, "all_rounder": ALL_ROUNDER}}
    page = PAGE.replace("__DATA__", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    (OUT / "shortlist.html").write_text(page, encoding="utf-8")

    decided = [m for m in matches if m["result"] == "win"]
    scorers_in = sum(1 for s in scorers if s["passes_the_rule"] == "yes")
    takers_in = sum(1 for s in takers if s["passes_the_rule"] == "yes")
    small = [p for p in hitters if p["balls"] < 100]
    lines = [
        "# Summary",
        "",
        "## Data",
        "",
        "- Matches: %d (%d decided, %d with no result), %s to %s."
        % (len(matches), len(decided), len(matches) - len(decided), matches[0]["date"], matches[-1]["date"]),
        "- Batters: %d. Bowlers: %d. Players who did both: %d." % (len(bat), len(bowl), len(both)),
        "",
        "## Power hitters",
        "",
        "- Rule: at least %(innings)d innings, usually batting in the top %(position)d, strike rate %(strike_rate)d or more, "
        "average %(average).1f or more, %(boundary_share)d%% or more of runs in fours and sixes." % HITTER,
        "- %d of %d batters pass: %s." % (len(hitters), len(bat), ", ".join(p["name"] for p in hitters)),
        "- Of the ten top run scorers, %d pass." % scorers_in,
    ] + ["- Left out: %s (%s runs), %s." % (s["name"], s["runs"], s["why_not"]) for s in scorers if s["why_not"]] + [
        "- %d of the %d shortlisted hitters faced fewer than 100 balls." % (len(small), len(hitters)),
        "",
        "## Bowlers",
        "",
        "- Rule: at least %(innings)d innings, economy %(economy)d or less, average %(average)d or less, "
        "%(strike_rate)d balls per wicket or fewer, %(dot_share)d%% dot balls or more." % BOWLER,
        "- %d of %d bowlers pass: %s." % (len(bowl_list), len(bowl), ", ".join(p["name"] for p in bowl_list)),
        "- Of the ten top wicket takers, %d pass." % takers_in,
        "",
        "## All-rounders",
        "",
        "- Rule: %(runs)d runs or more at a strike rate of %(bat_strike_rate)d or more, and %(wickets)d wickets or more "
        "at an economy of %(economy)d or less." % ALL_ROUNDER,
        "- %d of %d pass: %s." % (len(all_list), len(both), ", ".join(
            "%s (%d runs, %d wickets)" % (p["name"], p["runs"], p["wickets"]) for p in all_list)),
        "",
    ]
    (OUT / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))

    by_name = {p["name"]: p for p in bat}
    ball_name = {p["name"]: p for p in bowl}
    final = matches[-1]
    innings_runs = defaultdict(int)
    for r in bat_rows:
        innings_runs[(r["match_id"], r["team"])] += int(r["runs"])
    score = {}
    for m in matches:
        for part in m["scores"].split("; "):
            team, total = part.rsplit(" ", 1)
            score[(m["match_id"], team)] = int(total)
    seen = [(r["match_id"], r["team"], r["batter"]) for r in bat_rows]
    kohli, yadav, afridi = by_name["V Kohli"], by_name["SA Yadav"], ball_name["Shaheen Shah Afridi"]
    embedded = json.loads(page.split("const DATA = ", 1)[1].split(";\nconst PANELS", 1)[0])
    checks = [
        ("T1 39 matches: 38 decided and 1 with no result", len(matches) == 39 and len(decided) == 38),
        ("T2 the final: Pakistan 137, England 138, England won",
         final["scores"] == "Pakistan 137; England 138" and final["winner"] == "England"),
        ("T3 one batting row per player per match", len(seen) == len(set(seen))),
        ("T4 batters' runs never exceed their team's total",
         all(runs <= score[key] for key, runs in innings_runs.items())),
        ("T5 top scorer is V Kohli: 296 runs from 217 balls, strike rate 136.41",
         bat[0]["name"] == "V Kohli" and (kohli["runs"], kohli["balls"], kohli["strike_rate"]) == (296, 217, 136.41)),
        ("T6 SA Yadav: 239 runs at a strike rate of 189.68, usual position 4",
         (yadav["runs"], yadav["strike_rate"], yadav["position"]) == (239, 189.68, 4)),
        ("T7 Shaheen Shah Afridi: 11 wickets, economy 6.16, average 14.09",
         (afridi["wickets"], afridi["economy"], afridi["average"]) == (11, 6.16, 14.09)),
        ("T8 the hitter rule leaves out V Kohli (strike rate) and SA Yadav (position)",
         failures(kohli, HITTER, "hitter") == ["strike_rate"] and failures(yadav, HITTER, "hitter") == ["position"]),
        ("T9 every shortlisted hitter meets all five conditions",
         all(p["innings"] >= 3 and p["position"] <= 3 and p["strike_rate"] >= 140 and p["average"] >= 17.9
             and p["boundary_share"] >= 50 for p in hitters)),
        ("T10 every shortlisted bowler meets all five conditions",
         all(p["innings"] >= 4 and p["economy"] <= 7 and p["average"] <= 20 and p["strike_rate"] <= 16
             and p["dot_share"] >= 40 for p in bowl_list)),
        ("T11 the page holds the same players as the tables",
         len(embedded["batters"]) == len(bat) and len(embedded["bowlers"]) == len(bowl)),
    ]
    for name, ok in checks:
        print(("PASS  " if ok else "FAIL  ") + name)
    sys.exit(0 if all(ok for _, ok in checks) else 1)


if __name__ == "__main__":
    main()
