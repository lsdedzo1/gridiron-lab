import html
from pathlib import Path

import numpy as np
import pandas as pd


def read(name):
    return pd.read_csv(name + ".csv", index_col=0)


r = read("standings")
m = read("matrix")
g = read("ga")
t = pd.read_csv("lineups.csv")
a = pd.read_csv("ratings.csv")
u = pd.read_csv("worlds.csv")
assert np.allclose(
    r[
        [
            "title",
            "strict",
            "prior",
            "blend",
            "data",
            "generic",
            "reference",
            "no_depth",
            "random",
        ]
    ].sum(),
    1,
)
assert np.isclose(r.wins.sum(), 231) and np.isclose(r.playoff.sum(), 8)
assert np.allclose((m + m.T).fillna(1), 1) and np.allclose(
    m.sum(1), r.loc[m.index].wins
)
assert (t.groupby(["school", "side"]).size() == 11).all()
used = np.r_[t.idx, t.backup]
assert len(set(used[used >= 0])) == sum(used >= 0)
assert np.allclose(u.iloc[:, 7:].sum(1), 1)
print(
    "verified",
    len(t),
    "slots",
    sum(t.idx < 0),
    "open",
    sum(t.backup >= 0),
    "reserves",
    sum(a.loc[t.idx[t.idx >= 0], "basis"] == "prior"),
    "defaults",
)
print(r.head(9).round(4).to_string())
print(m.loc["Alabama", "Georgia"])


def pct(x):
    return "—" if pd.isna(x) else f"{x:.1%}"


e = html.escape
out = """<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Alumni Bowl V4.1</title>
<style>
body{margin:auto;padding:18px;max-width:900px;background:#0c1820;color:#ebf3f6;font:16px/1.48 system-ui;font-variant-numeric:tabular-nums}h1{font-size:clamp(40px,7vw,78px);letter-spacing:-.06em;margin:4px 0}h2{letter-spacing:-.03em}small,b,summary{color:#8ce1d2}strong{color:#deff91}section,details{padding:14px;background:#142935;border-radius:12px;margin:14px 0}table{border-collapse:collapse;width:100%;font-size:14px}td,th{text-align:right;padding:6px 3px;border-bottom:1px solid #ffffff1c}td:first-child,th:first-child{text-align:left}select,button{font:inherit;cursor:pointer;border:0}select{background:#deff91;color:#122332;padding:8px;border-radius:6px}button{background:none;color:#8ce1d2;padding:0;text-align:left}summary{cursor:pointer}em{color:#ffbf89}.bar{height:8px;background:#304754;border-radius:5px}.bar div{height:100%;background:#deff91;border-radius:5px}tr:hover{background:#203941}@media(max-width:550px){body{padding:10px}td,th{font-size:12px}section{padding:9px}}
</style><small>NFL ALUMNI &nbsp; / &nbsp; 25 DEC 2026 &nbsp; / &nbsp; V4.1</small><h1>Alumni Bowl</h1>
<p>6,000 seasons across three weighting models. Each school plays 21 neutral games before an eight-team playoff. Another 6,000 seasons test depth, tactics and eligibility.</p>"""
out += f"<section><small>HEAD TO HEAD</small><h2>Alabama {pct(m.loc['Alabama', 'Georgia'])} · Georgia {pct(m.loc['Georgia', 'Alabama'])}</h2><div class=bar><div style='width:{m.loc['Alabama', 'Georgia'] * 100}%'></div></div><p>These are regular-season meetings. Title chances include the rest of the field and three elimination rounds.</p></section>"
out += (
    "<label>Explore a school &nbsp;<select id=team>"
    + "".join(f'<option value="{i}">{e(n)}</option>' for i, n in enumerate(r.index))
    + "</select></label>"
)
rows = ""
for i, (n, z) in enumerate(r.iterrows()):
    h = t[t.school == n]
    p = g.loc[n]
    rows += f'<tr><td><button onclick="choose({i});sel.scrollIntoView()">{i + 1}. {e(n)}</button></td><td>{z.wins:.1f}</td><td>{pct(z.playoff)}</td><td>{pct(z.v3)}</td><td><strong>{pct(z.title)}</strong></td><td>{pct(z.strict)}</td></tr>'
    out += f"<article {'hidden' if i else ''}><section><small>RANK {i + 1} &nbsp; / &nbsp; {pct(z.title)} TITLE CHANCE</small><h2>{e(n)}</h2>"
    of = ["Three wide", "Two tight ends", "Split backs", "Four wide"][h.iloc[0]["set"]]
    de = ["4–2–5", "4–3", "3–4", "Big nickel"][h.iloc[-1]["set"]]
    out += f"<p><b>{of} · {de}</b><br>Base pass {pct(p['pass'])} · Blitz {pct(p.blitz)} · Go on fourth down with {int(p.fourth)} yards or fewer from own 42 onward. Clock and score can override the call.</p><p>{sum(h.idx < 0)} open slots · {sum(h.backup >= 0)} named reserves</p></section>"
    for side, name in [("O", "Offense"), ("D", "Defense")]:
        out += f"<details><summary>{name} and reserves</summary><table><tr><th>Role</th><th>Starter</th><th>Reserve</th></tr>"
        for x in h[h.side == side].itertuples():
            player = e(x.player)
            if x.idx < 0 or a.basis[x.idx] == "prior":
                player = "<em>" + player + "</em>"
            if x.native not in ("-", x.slot):
                player += " (" + x.native + ")"
            out += f"<tr><td>{x.slot}</td><td>{player}</td><td>{e(x.reserve)}</td></tr>"
        out += "</table><p><em>Orange</em> indicates default ratings or vacancies. Parentheses show a position change.</p></details>"
    out += (
        "<details><summary>All 21 matchups</summary><table>"
        + "".join(
            f"<tr><td>{e(k)}</td><td>{pct(v)}</td></tr>"
            for k, v in m.loc[n].dropna().sort_values().items()
        )
        + "</table></details></article>"
    )
out += (
    "<h2>Championship race</h2><table><tr><th>School</th><th>Wins</th><th>Playoffs</th><th>V3</th><th>V4.1</th><th>Strict</th></tr>"
    + rows
    + "</table><p>Strict includes only schools filling all 22 slots. Related position switches are allowed. Select any school above to inspect its roster.</p>"
)
out += "<details open><summary>Can Georgia flip the matchup?</summary><p>Alabama win rate across 24,000 healthy games per cell. Negative shifts favor Georgia. Units are changes in the difference between modeled ratings, split equally across both teams.</p><table><tr><th>Blocking shift</th><th>QB −0.42</th><th>QB even shift</th><th>QB +0.42</th></tr>"
for k, d in pd.read_csv("flip.csv").groupby("OL_shift"):
    out += (
        f"<tr><td>{k:+.1f}</td>"
        + "".join("<td>" + pct(v) + "</td>" for v in d.Alabama)
        + "</tr>"
    )
out += """</table></details><p>These hypothetical rosters use the December 25 Statz snapshot and partial 2024–26 evidence. Blocking and coverage have major gaps. NFL scoring was tested separately. Chemistry, injuries and interactions remain assumptions. Closely spaced rankings can change with sampling.</p>
<script>const sel=document.getElementById('team');function choose(i){sel.value=i;document.querySelectorAll('article').forEach((x,j)=>x.hidden=i!=j)}sel.onchange=()=>choose(sel.value)</script></html>"""
Path("Alumni_V4.html").write_text(out)
