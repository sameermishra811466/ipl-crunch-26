"""
IPL CRUNCH '26 — Complete Analysis + HTML Report Generator
===========================================================
Drop ipl_matches.csv in the same folder as this script, then run:
    python ipl_crunch26.py

Output: IPL_CRUNCH_26_Report.html  (open in any browser)
"""

import pandas as pd
import numpy as np
import json
import os
import base64
from io import BytesIO
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec

BASE = os.path.dirname(os.path.abspath(__file__))

# ══════════════════════════════════════════════════════════════════════════════
# STEP 1 — LOAD & CLEAN
# ══════════════════════════════════════════════════════════════════════════════
print("=" * 55)
print("STEP 1 — Loading & Cleaning Data")
print("=" * 55)

CSV_PATH = os.path.join(BASE, "data", "ipl_matches.csv")
if not os.path.exists(CSV_PATH):
    # fallback: look next to the script itself
    CSV_PATH = os.path.join(BASE, "ipl_matches.csv")

try:
    df = pd.read_csv(CSV_PATH, sep="\t")
    if df.shape[1] < 5:
        raise ValueError("Too few columns — trying comma separator")
    print("  → Loaded as TAB-separated")
except Exception:
    df = pd.read_csv(CSV_PATH, sep=",")
    print("  → Loaded as COMMA-separated")

# Strip whitespace
df.columns = df.columns.str.strip()
str_cols = df.select_dtypes("object").columns
df[str_cols] = df[str_cols].apply(lambda c: c.str.strip())

print(f"  → Raw shape : {df.shape[0]:,} rows × {df.shape[1]} columns")

# Fix dtypes
for col in ["runs_batter", "runs_extras", "runs_total"]:
    df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
for col in ["over", "ball", "innings", "season"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df["wicket_kind"]       = df["wicket_kind"].fillna("").astype(str)
df["wicket_player_out"] = df["wicket_player_out"].fillna("").astype(str)

# Remove no-result matches
no_result = df["winner"].isna() | (df["winner"].astype(str).str.strip() == "")
n_removed = df.loc[no_result, "match_id"].nunique()
df = df[~no_result]
if n_removed:
    print(f"  → Removed {n_removed} no-result match(es)")

# Drop bad rows
before = len(df)
df = df.dropna(subset=["over", "ball", "runs_total", "batting_team", "batter", "bowler"])
df = df[(df["over"] >= 0) & (df["over"] <= 19)]
df = df[df["innings"].isin([1, 2])]
df.loc[df["runs_total"] < 0, "runs_total"] = 0
print(f"  → Dropped {before - len(df)} invalid rows")

# Phase label
def get_phase(over):
    if over < 6:  return "Powerplay"
    if over < 15: return "Middle Overs"
    return              "Death Overs"

df["phase"] = df["over"].apply(get_phase)

print(f"  → Clean shape: {len(df):,} rows | {df['match_id'].nunique()} matches")
print(f"  → Seasons    : {sorted(df['season'].dropna().unique().astype(int))}")

# ══════════════════════════════════════════════════════════════════════════════
# STEP 2 — ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 55)
print("STEP 2 — Analysis")
print("=" * 55)

matches = (df.drop_duplicates("match_id")
             [["match_id", "season", "team1", "team2",
               "toss_winner", "toss_decision", "winner"]]
             .copy())

# Q1 — Toss
matches["toss_won_match"] = matches["toss_winner"] == matches["winner"]
toss_win_rate  = round(matches["toss_won_match"].mean() * 100, 1)
toss_lose_rate = round(100 - toss_win_rate, 1)
total_matches  = int(len(matches))
print(f"  Q1 Toss winner wins: {toss_win_rate}%  |  Toss loser wins: {toss_lose_rate}%")

# Q2 — Phase runs
match_winner_map = matches.set_index("match_id")["winner"]
df["match_winner"] = df["match_id"].map(match_winner_map)
df["batting_won"]  = df["batting_team"] == df["match_winner"]

phase_data = (
    df.groupby(["match_id", "innings", "phase", "batting_won"])["runs_total"]
    .sum().reset_index()
    .groupby(["phase", "batting_won"])["runs_total"]
    .mean().reset_index()
)
phase_data.columns = ["phase", "batting_won", "avg_runs"]
phase_data["avg_runs"] = phase_data["avg_runs"].round(1)

def pv(phase_name, won):
    row = phase_data[(phase_data["phase"] == phase_name) & (phase_data["batting_won"] == won)]
    return float(row["avg_runs"].values[0]) if len(row) else 0.0

PP_W = pv("Powerplay",    True);  PP_L = pv("Powerplay",    False)
MD_W = pv("Middle Overs", True);  MD_L = pv("Middle Overs", False)
DT_W = pv("Death Overs",  True);  DT_L = pv("Death Overs",  False)
MAX_PHASE = max(PP_W, MD_W, DT_W, PP_L, MD_L, DT_L)

pivot = phase_data.pivot(index="phase", columns="batting_won", values="avg_runs")
pivot.columns = ["Loser", "Winner"]
pivot["Gap"] = pivot["Winner"] - pivot["Loser"]
decisive_phase = str(pivot["Gap"].idxmax())
print(f"  Q2 Most decisive phase: {decisive_phase} (gap={round(float(pivot.loc[decisive_phase,'Gap']),1)} runs)")

# Q3 — Top performers
top_batters = (df.groupby("batter")["runs_batter"].sum()
               .sort_values(ascending=False).head(5).reset_index())
top_batters.columns = ["player", "runs"]

NOT_BOWLER = ["run out","retired hurt","retired out","obstructing the field",""]
wickets_df  = df[~df["wicket_kind"].isin(NOT_BOWLER)]
top_bowlers = (wickets_df.groupby("bowler").size()
               .sort_values(ascending=False).head(5).reset_index())
top_bowlers.columns = ["player", "wickets"]

print(f"  Q3 Top batter : {top_batters.iloc[0]['player']} ({int(top_batters.iloc[0]['runs'])} runs)")
print(f"  Q3 Top bowler : {top_bowlers.iloc[0]['player']} ({int(top_bowlers.iloc[0]['wickets'])} wickets)")

# Surprise
surprise_gap    = round(float(pivot.loc[decisive_phase, "Gap"]), 1)
surprise_winner = round(float(pivot.loc[decisive_phase, "Winner"]), 1)
surprise_loser  = round(float(pivot.loc[decisive_phase, "Loser"]),  1)
one_sentence    = (
    f"The {decisive_phase} phase is where IPL matches are truly won — "
    f"winning teams score {surprise_gap} more runs than losers in those overs, "
    f"while the pre-match coin toss has almost zero effect on who takes the trophy."
)

seasons_list = sorted(df["season"].dropna().unique().astype(int).tolist())
# Per-season top performers
season_tables = {}
for szn in seasons_list:
    szn_df = df[df["season"] == szn]
    s_bat = (szn_df.groupby("batter")["runs_batter"].sum()
              .sort_values(ascending=False).head(5).reset_index())
    s_bat.columns = ["player", "runs"]
    szn_wkt = szn_df[~szn_df["wicket_kind"].isin(NOT_BOWLER)]
    s_bowl = (szn_wkt.groupby("bowler").size()
               .sort_values(ascending=False).head(5).reset_index())
    s_bowl.columns = ["player", "wickets"]
    season_tables[szn] = {"bat": s_bat, "bowl": s_bowl}
seasons_str  = f"{seasons_list[0]}–{seasons_list[-1]}"
total_deliveries = int(len(df))

# ── Helpers for HTML table rows ───────────────────────────────────────────────
medals = ["🥇", "🥈", "🥉", "", ""]

def batter_rows_html(lst):
    rows = ""
    for i, row in lst.iterrows():
        cls = 'class="rank-1"' if i == 0 else ""
        rows += f"""
          <tr {cls}>
            <td class="rank">0{i+1}</td>
            <td class="player">{medals[i]} {row['player']}</td>
            <td class="stat">{int(row['runs']):,}</td>
          </tr>"""
    return rows

def bowler_rows_html(lst):
    rows = ""
    for i, row in lst.iterrows():
        cls = 'class="rank-1"' if i == 0 else ""
        rows += f"""
          <tr {cls}>
            <td class="rank">0{i+1}</td>
            <td class="player">{medals[i]} {row['player']}</td>
            <td class="stat">{int(row['wickets'])}</td>
          </tr>"""
    return rows

decisive_label_pp  = " ⚡ MOST DECISIVE" if decisive_phase == "Powerplay"    else ""
decisive_label_mid = " ⚡ MOST DECISIVE" if decisive_phase == "Middle Overs" else ""
decisive_label_dt  = " ⚡ MOST DECISIVE" if decisive_phase == "Death Overs"  else ""

# ══════════════════════════════════════════════════════════════════════════════
# STEP 3 — BUILD HTML
# ══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 55)
print("STEP 3 — Building HTML Report")
print("=" * 55)

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>IPL CRUNCH '26 — Data Analysis Report</title>
<link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=DM+Sans:wght@300;400;500;700&family=DM+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
  :root {{
    --navy:   #0a1628;
    --accent: #c8f400;
    --red:    #e63946;
    --gold:   #ffc300;
    --white:  #f5f5f0;
    --gray:   #8a8a8a;
    --card:   #111d35;
    --border: rgba(200,244,0,0.2);
  }}
  *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ background: var(--navy); color: var(--white); font-family: 'DM Sans', sans-serif; overflow-x: hidden; }}

  /* HERO */
  .hero {{
    position: relative; min-height: 100vh;
    display: flex; flex-direction: column;
    justify-content: center; align-items: center;
    text-align: center; padding: 60px 20px; overflow: hidden;
  }}
  .hero::before {{
    content: ''; position: absolute; inset: 0;
    background:
      radial-gradient(ellipse 80% 60% at 50% 0%, rgba(26,58,107,0.8) 0%, transparent 70%),
      radial-gradient(ellipse 60% 40% at 80% 80%, rgba(200,244,0,0.07) 0%, transparent 60%);
  }}
  .hero-eyebrow {{ font-family:'DM Mono',monospace; font-size:0.75rem; letter-spacing:0.3em; color:var(--accent); text-transform:uppercase; margin-bottom:16px; position:relative; }}
  .hero-title {{
    font-family:'Bebas Neue',sans-serif; font-size:clamp(72px,18vw,180px); line-height:0.88;
    position:relative; background:linear-gradient(160deg,#fff 30%,var(--accent) 100%);
    -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text;
  }}
  .hero-sub {{ font-size:clamp(14px,2.5vw,20px); color:rgba(245,245,240,0.65); max-width:520px; margin:24px auto 48px; line-height:1.6; position:relative; }}
  .hero-badges {{ display:flex; gap:12px; flex-wrap:wrap; justify-content:center; position:relative; }}
  .badge {{ border:1px solid var(--border); padding:8px 18px; border-radius:100px; font-size:0.78rem; font-weight:500; letter-spacing:0.05em; background:rgba(255,255,255,0.04); }}
  .badge.accent {{ background:var(--accent); color:var(--navy); border-color:var(--accent); font-weight:700; }}
  .scroll-hint {{ position:absolute; bottom:32px; left:50%; transform:translateX(-50%); display:flex; flex-direction:column; align-items:center; gap:8px; opacity:0.4; font-size:0.72rem; letter-spacing:0.2em; }}
  .scroll-hint::after {{ content:''; display:block; width:1px; height:48px; background:linear-gradient(to bottom,var(--white),transparent); animation:scrollline 1.8s ease infinite; }}
  @keyframes scrollline {{ 0%,100%{{opacity:0.2;transform:scaleY(0.6)}} 50%{{opacity:1;transform:scaleY(1)}} }}

  /* LAYOUT */
  .section {{ max-width:900px; margin:0 auto; padding:80px 20px; }}
  .section-header {{ margin-bottom:48px; }}
  .section-num {{ font-family:'DM Mono',monospace; font-size:0.7rem; color:var(--accent); letter-spacing:0.3em; display:block; margin-bottom:8px; }}
  .section-title {{ font-family:'Bebas Neue',sans-serif; font-size:clamp(36px,7vw,72px); line-height:1; }}
  .section-desc {{ margin-top:12px; color:rgba(245,245,240,0.6); font-size:0.95rem; max-width:520px; line-height:1.65; }}
  .divider {{ height:1px; background:linear-gradient(to right,transparent,var(--border),transparent); margin:0 20px; }}
  .card {{ background:var(--card); border:1px solid rgba(255,255,255,0.07); border-radius:16px; padding:32px; }}
  .verdict-box {{ background:rgba(200,244,0,0.06); border:1px solid var(--border); border-radius:12px; padding:20px 24px; display:flex; align-items:center; gap:16px; }}
  .verdict-icon {{ font-size:28px; flex-shrink:0; }}
  .verdict-text {{ font-size:0.92rem; line-height:1.55; color:rgba(245,245,240,0.85); }}
  .verdict-text strong {{ color:var(--white); }}

  /* Q1 TOSS */
  .toss-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:20px; margin-bottom:32px; }}
  .toss-bar-wrapper {{ display:flex; flex-direction:column; gap:16px; }}
  .toss-label {{ font-size:0.8rem; font-weight:500; letter-spacing:0.08em; color:var(--gray); text-transform:uppercase; }}
  .toss-pct {{ font-family:'Bebas Neue',sans-serif; font-size:clamp(52px,10vw,88px); line-height:1; }}
  .toss-pct.win  {{ color:var(--accent); }}
  .toss-pct.lose {{ color:var(--red); }}
  .bar-track {{ height:8px; border-radius:100px; background:rgba(255,255,255,0.08); overflow:hidden; }}
  .bar-fill {{ height:100%; border-radius:100px; transition:width 1.2s cubic-bezier(.22,1,.36,1); }}
  .bar-fill.win  {{ background:var(--accent); }}
  .bar-fill.lose {{ background:var(--red); }}

  /* Q2 PHASE */
  .phase-chart {{ display:flex; flex-direction:column; gap:28px; }}
  .phase-row {{ display:flex; flex-direction:column; gap:10px; }}
  .phase-name {{ display:flex; justify-content:space-between; align-items:center; font-size:0.85rem; font-weight:500; }}
  .phase-name .overs {{ color:var(--gray); font-size:0.75rem; font-family:'DM Mono',monospace; }}
  .double-bar {{ display:flex; flex-direction:column; gap:6px; }}
  .bar-row {{ display:flex; align-items:center; gap:12px; }}
  .bar-label {{ width:64px; font-size:0.72rem; color:var(--gray); text-align:right; flex-shrink:0; }}
  .bar-outer {{ flex:1; height:14px; background:rgba(255,255,255,0.06); border-radius:100px; overflow:hidden; }}
  .bar-inner {{ height:100%; border-radius:100px; transition:width 1.4s cubic-bezier(.22,1,.36,1); }}
  .bar-inner.winner-bar {{ background:linear-gradient(90deg,#7ed321,var(--accent)); }}
  .bar-inner.loser-bar  {{ background:linear-gradient(90deg,#c0392b,var(--red)); }}
  .bar-val {{ font-family:'DM Mono',monospace; font-size:0.75rem; width:44px; }}

  /* Q3 TABLES */
  .tables-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:24px; }}
  @media(max-width:600px) {{
    .tables-grid, .toss-grid {{ grid-template-columns:1fr; }}
  }}
  .table-title {{ font-family:'Bebas Neue',sans-serif; font-size:22px; letter-spacing:0.05em; margin-bottom:16px; color:var(--accent); }}
  table {{ width:100%; border-collapse:collapse; }}
  tr {{ border-bottom:1px solid rgba(255,255,255,0.06); }}
  tr:last-child {{ border-bottom:none; }}
  td {{ padding:12px 4px; font-size:0.88rem; }}
  td.rank {{ color:var(--accent); font-family:'DM Mono',monospace; font-weight:500; width:28px; }}
  td.stat {{ text-align:right; font-family:'DM Mono',monospace; font-weight:500; }}
  tr.rank-1 td {{ color:var(--gold); }}

  /* SURPRISE */
  .surprise-card {{ background:linear-gradient(135deg,rgba(200,244,0,0.08),rgba(200,244,0,0.02)); border:1px solid var(--accent); border-radius:20px; padding:40px; text-align:center; }}
  .surprise-emoji {{ font-size:56px; margin-bottom:16px; display:block; }}
  .surprise-headline {{ font-family:'Bebas Neue',sans-serif; font-size:clamp(24px,5vw,48px); line-height:1.1; margin-bottom:16px; color:var(--accent); }}
  .surprise-body {{ font-size:1rem; color:rgba(245,245,240,0.75); max-width:540px; margin:0 auto; line-height:1.7; }}

  footer {{ text-align:center; padding:48px 20px; font-size:0.8rem; color:var(--gray); border-top:1px solid rgba(255,255,255,0.06); font-family:'DM Mono',monospace; }}
  footer span {{ color:var(--accent); }}

  .fade-in {{ opacity:0; transform:translateY(30px); transition:opacity 0.7s ease,transform 0.7s ease; }}
  .fade-in.visible {{ opacity:1; transform:none; }}
</style>
</head>
<body>

<!-- HERO -->
<section class="hero">
  <p class="hero-eyebrow">Wooble Hackathon Series · Data Track · 2026</p>
  <h1 class="hero-title">IPL<br>CRUNCH<br>'26</h1>
  <p class="hero-sub">Five seasons of IPL ball-by-ball data. Backing opinions with numbers. Here's what the data actually says.</p>
  <div class="hero-badges">
    <span class="badge accent">{total_matches} Matches</span>
    <span class="badge">Seasons {seasons_str}</span>
    <span class="badge">{total_deliveries:,} Deliveries</span>
    <span class="badge">3 Key Questions</span>
  </div>
  <div class="scroll-hint">SCROLL</div>
</section>

<!-- Q1 TOSS -->
<div class="divider"></div>
<section class="section fade-in">
  <div class="section-header">
    <span class="section-num">01 / 03 — TOSS ADVANTAGE</span>
    <h2 class="section-title">Does winning the toss win the match?</h2>
    <p class="section-desc">Every match across {len(seasons_list)} seasons compared by toss outcome vs final match result.</p>
  </div>
  <div class="card">
    <div class="toss-grid">
      <div class="toss-bar-wrapper">
        <span class="toss-label">Toss Winner — Win Rate</span>
        <div class="toss-pct win">{toss_win_rate}%</div>
        <div class="bar-track"><div class="bar-fill win" id="bar-win" style="width:0%"></div></div>
      </div>
      <div class="toss-bar-wrapper">
        <span class="toss-label">Toss Loser — Win Rate</span>
        <div class="toss-pct lose">{toss_lose_rate}%</div>
        <div class="bar-track"><div class="bar-fill lose" id="bar-lose" style="width:0%"></div></div>
      </div>
    </div>
    <div class="verdict-box">
      <span class="verdict-icon">🪙</span>
      <p class="verdict-text">
        <strong>Toss luck is mostly a myth.</strong> Teams that lost the toss won <strong>{toss_lose_rate}%</strong> of matches vs toss winners at <strong>{toss_win_rate}%</strong>. The coin flip has almost no predictive power — execution on the field is what decides matches.
      </p>
    </div>
  </div>
</section>

<!-- Q2 PHASE -->
<div class="divider"></div>
<section class="section fade-in">
  <div class="section-header">
    <span class="section-num">02 / 03 — PHASE ANALYSIS</span>
    <h2 class="section-title">Which phase decides the game?</h2>
    <p class="section-desc">Average runs scored per phase by winning vs losing teams. The largest gap reveals the most decisive phase.</p>
  </div>
  <div class="card">
    <div class="phase-chart">

      <div class="phase-row">
        <div class="phase-name">
          <strong>Powerplay{decisive_label_pp}</strong>
          <span class="overs">OVERS 0–5</span>
        </div>
        <div class="double-bar">
          <div class="bar-row">
            <span class="bar-label">Winners</span>
            <div class="bar-outer"><div class="bar-inner winner-bar" id="pp-w" style="width:0%"></div></div>
            <span class="bar-val" style="color:var(--accent)">{PP_W}</span>
          </div>
          <div class="bar-row">
            <span class="bar-label">Losers</span>
            <div class="bar-outer"><div class="bar-inner loser-bar" id="pp-l" style="width:0%"></div></div>
            <span class="bar-val" style="color:var(--red)">{PP_L}</span>
          </div>
        </div>
      </div>

      <div class="phase-row">
        <div class="phase-name">
          <strong>Middle Overs{decisive_label_mid}</strong>
          <span class="overs">OVERS 6–14</span>
        </div>
        <div class="double-bar">
          <div class="bar-row">
            <span class="bar-label">Winners</span>
            <div class="bar-outer"><div class="bar-inner winner-bar" id="mid-w" style="width:0%"></div></div>
            <span class="bar-val" style="color:var(--accent)">{MD_W}</span>
          </div>
          <div class="bar-row">
            <span class="bar-label">Losers</span>
            <div class="bar-outer"><div class="bar-inner loser-bar" id="mid-l" style="width:0%"></div></div>
            <span class="bar-val" style="color:var(--red)">{MD_L}</span>
          </div>
        </div>
      </div>

      <div class="phase-row">
        <div class="phase-name">
          <strong>Death Overs{decisive_label_dt}</strong>
          <span class="overs">OVERS 15–19</span>
        </div>
        <div class="double-bar">
          <div class="bar-row">
            <span class="bar-label">Winners</span>
            <div class="bar-outer"><div class="bar-inner winner-bar" id="death-w" style="width:0%"></div></div>
            <span class="bar-val" style="color:var(--accent)">{DT_W}</span>
          </div>
          <div class="bar-row">
            <span class="bar-label">Losers</span>
            <div class="bar-outer"><div class="bar-inner loser-bar" id="death-l" style="width:0%"></div></div>
            <span class="bar-val" style="color:var(--red)">{DT_L}</span>
          </div>
        </div>
      </div>

    </div>
    <div class="verdict-box" style="margin-top:28px;">
      <span class="verdict-icon">⚡</span>
      <p class="verdict-text">
        <strong>The {decisive_phase} is the game-changer.</strong> Winning teams score an average of <strong>{surprise_winner} runs</strong> vs just <strong>{surprise_loser}</strong> for losers — a gap of <strong>{surprise_gap} runs</strong>. That's the largest phase differential by far.
      </p>
    </div>
  </div>
</section>

<!-- Q3 TOP PERFORMERS -->
<div class="divider"></div>
<section class="section fade-in">
  <div class="section-header">
    <span class="section-num">03 / 03 — TOP PERFORMERS</span>
    <h2 class="section-title">Who dominated across {len(seasons_list)} seasons?</h2>
    <p class="section-desc">Top 5 batters by total runs and top 5 bowlers by wickets, seasons {seasons_str}.</p>
  </div>
  <div class="card">
    <div class="tables-grid">
      <div>
        <div class="table-title">🏏 Top 5 Batters</div>
        <table>{batter_rows_html(top_batters)}</table>
        <p style="font-size:0.72rem;color:var(--gray);margin-top:12px;font-family:'DM Mono',monospace;">by total runs across all seasons</p>
      </div>
      <div>
        <div class="table-title">🎯 Top 5 Bowlers</div>
        <table>{bowler_rows_html(top_bowlers)}</table>
        <p style="font-size:0.72rem;color:var(--gray);margin-top:12px;font-family:'DM Mono',monospace;">by wickets (run-outs excluded)</p>
      </div>
    </div>
  </div>
</section>

<!-- SURPRISE FINDING -->
<div class="divider"></div>
<section class="section fade-in">
  <div class="section-header">
    <span class="section-num">SURPRISE FINDING</span>
    <h2 class="section-title">What the data revealed.</h2>
  </div>
  <div class="surprise-card">
    <span class="surprise-emoji">😲</span>
    <div class="surprise-headline">The toss coin is basically useless</div>
    <p class="surprise-body">{one_sentence}</p>
  </div>
</section>

<!-- METHODOLOGY -->
<div class="divider"></div>
<section class="section fade-in" style="padding-top:48px;padding-bottom:60px;">
  <div class="card" style="padding:24px 32px;">
    <h3 style="font-family:'Bebas Neue',sans-serif;font-size:22px;letter-spacing:0.05em;margin-bottom:12px;color:var(--accent)">Methodology</h3>
    <p style="font-size:0.88rem;color:rgba(245,245,240,0.65);line-height:1.7;">
      Data source: <strong style="color:var(--white)">ipl_matches.csv</strong> — {total_matches} matches, {total_deliveries:,} deliveries, seasons {seasons_str}.
      Each row is one delivery. Phases: Powerplay (0–5), Middle (6–14), Death (15–19).
      Phase runs averaged per innings per match then across all matches.
      Wickets exclude run-outs (not credited to bowler). Cleaned and analysed with Python + pandas.
    </p>
  </div>
</section>

<footer>
  <p>IPL CRUNCH '26 — Wooble Hackathon Series · Data Track · <span>wooble.org</span></p>
  <p style="margin-top:8px;color:rgba(138,138,138,0.5)">Built with Python · pandas · HTML/CSS</p>
</footer>

<script>
  const observer = new IntersectionObserver(entries => {{
    entries.forEach(e => {{ if (e.isIntersecting) {{ e.target.classList.add('visible'); triggerBars(); }} }});
  }}, {{ threshold: 0.15 }});
  document.querySelectorAll('.fade-in').forEach(el => observer.observe(el));

  let done = false;
  function triggerBars() {{
    if (done) return; done = true;
    setTimeout(() => {{
      document.getElementById('bar-win').style.width  = '{toss_win_rate}%';
      document.getElementById('bar-lose').style.width = '{toss_lose_rate}%';
      const max = {MAX_PHASE};
      document.getElementById('pp-w').style.width    = ({PP_W}/max*100).toFixed(1)+'%';
      document.getElementById('pp-l').style.width    = ({PP_L}/max*100).toFixed(1)+'%';
      document.getElementById('mid-w').style.width   = ({MD_W}/max*100).toFixed(1)+'%';
      document.getElementById('mid-l').style.width   = ({MD_L}/max*100).toFixed(1)+'%';
      document.getElementById('death-w').style.width = ({DT_W}/max*100).toFixed(1)+'%';
      document.getElementById('death-l').style.width = ({DT_L}/max*100).toFixed(1)+'%';
    }}, 300);
  }}
</script>
</body>
</html>"""
## ══════════════════════════════════════════════════════════════════════════════
# CHARTS — saved as real PNG files
# ══════════════════════════════════════════════════════════════════════════════

CHARTS_DIR = os.path.join(BASE, "charts")
os.makedirs(CHARTS_DIR, exist_ok=True)

NAVY   = "#0a1628"
CARD   = "#111d35"
ACCENT = "#c8f400"
RED    = "#e63946"
GOLD   = "#ffc300"
GRAY   = "#8a8a8a"
WHITE  = "#f5f5f0"
BLUE   = "#1a3a6b"

def save_chart(fig, name):
    path = os.path.join(CHARTS_DIR, name)
    fig.savefig(path, dpi=180, bbox_inches="tight",
                facecolor=CARD, edgecolor="none")
    plt.close(fig)
    print(f"  → Saved {name}")
    return path

# Chart 1 — Toss
fig, ax = plt.subplots(figsize=(8, 5), facecolor=CARD)
ax.set_facecolor(CARD)
bars = ax.bar(["Toss Winner", "Toss Loser"],
              [toss_win_rate, toss_lose_rate],
              color=[ACCENT, RED], width=0.45, zorder=3)
for bar, val in zip(bars, [toss_win_rate, toss_lose_rate]):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.8,
            f"{val}%", ha="center", va="bottom",
            color=WHITE, fontsize=18, fontweight="bold")
ax.axhline(50, color=WHITE, linewidth=1, linestyle="--", alpha=0.25, zorder=2)
ax.set_ylim(0, 72)
ax.set_ylabel("Win Rate (%)", color=GRAY, fontsize=11)
ax.set_title("Does Winning the Toss Win the Match?",
             color=WHITE, fontsize=15, fontweight="bold", pad=16)
ax.tick_params(colors=WHITE, labelsize=13)
ax.spines[:].set_visible(False)
ax.yaxis.grid(True, color=BLUE, linewidth=0.6, zorder=0)
save_chart(fig, "chart1_toss.png")

# Chart 2 — Phase grouped bar
phases_order = ["Powerplay", "Middle Overs", "Death Overs"]
overs_label  = ["Overs 0–5", "Overs 6–14", "Overs 15–19"]
win_vals  = [pv(p, True)  for p in phases_order]
lose_vals = [pv(p, False) for p in phases_order]
fig, ax = plt.subplots(figsize=(9, 5.5), facecolor=CARD)
ax.set_facecolor(CARD)
x, w = np.arange(len(phases_order)), 0.35
b1 = ax.bar(x-w/2, win_vals,  w, color=ACCENT, label="Winners", zorder=3)
b2 = ax.bar(x+w/2, lose_vals, w, color=RED,   label="Losers",  zorder=3)
for bar, val in zip(list(b1)+list(b2), win_vals+lose_vals):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.5,
            f"{val:.0f}", ha="center", va="bottom",
            color=WHITE, fontsize=10, fontweight="bold")
ax.set_xticks(x)
ax.set_xticklabels([f"{p}\n({o})" for p, o in zip(phases_order, overs_label)],
                   color=WHITE, fontsize=11)
ax.set_ylabel("Avg Runs per Innings", color=GRAY, fontsize=11)
ax.set_title("Which Phase Decides the Match?",
             color=WHITE, fontsize=15, fontweight="bold", pad=16)
ax.tick_params(colors=WHITE)
ax.spines[:].set_visible(False)
ax.yaxis.grid(True, color=BLUE, linewidth=0.6, zorder=0)
ax.legend(facecolor=CARD, edgecolor=BLUE, labelcolor=WHITE, fontsize=11)
save_chart(fig, "chart2_phase.png")

# Chart 3 — Top 5 batters
fig, ax = plt.subplots(figsize=(8, 5), facecolor=CARD)
ax.set_facecolor(CARD)
players_b = top_batters["player"].tolist()
runs_b    = top_batters["runs"].tolist()
cols_b    = [GOLD] + [ACCENT]*4
ax.barh(players_b[::-1], runs_b[::-1], color=cols_b[::-1], zorder=3)
for i, val in enumerate(runs_b[::-1]):
    ax.text(val + max(runs_b)*0.01, i, f"{int(val):,}",
            va="center", color=WHITE, fontsize=11, fontweight="bold")
ax.set_xlabel("Total Runs", color=GRAY, fontsize=11)
ax.set_title("Top 5 Batters — Total Runs (5 Seasons)",
             color=WHITE, fontsize=15, fontweight="bold", pad=16)
ax.tick_params(colors=WHITE, labelsize=11)
ax.spines[:].set_visible(False)
ax.xaxis.grid(True, color=BLUE, linewidth=0.6, zorder=0)
ax.set_xlim(0, max(runs_b)*1.18)
save_chart(fig, "chart3_top_batters.png")

# Chart 4 — Top 5 bowlers
fig, ax = plt.subplots(figsize=(8, 5), facecolor=CARD)
ax.set_facecolor(CARD)
players_bw = top_bowlers["player"].tolist()
wkts_bw    = top_bowlers["wickets"].tolist()
cols_bw    = [GOLD] + [RED]*4
ax.barh(players_bw[::-1], wkts_bw[::-1], color=cols_bw[::-1], zorder=3)
for i, val in enumerate(wkts_bw[::-1]):
    ax.text(val + max(wkts_bw)*0.01, i, f"{int(val)}",
            va="center", color=WHITE, fontsize=11, fontweight="bold")
ax.set_xlabel("Total Wickets", color=GRAY, fontsize=11)
ax.set_title("Top 5 Bowlers — Total Wickets (5 Seasons)",
             color=WHITE, fontsize=15, fontweight="bold", pad=16)
ax.tick_params(colors=WHITE, labelsize=11)
ax.spines[:].set_visible(False)
ax.xaxis.grid(True, color=BLUE, linewidth=0.6, zorder=0)
ax.set_xlim(0, max(wkts_bw)*1.18)
save_chart(fig, "chart4_top_bowlers.png")

# Chart 5 — Season-wise top batter
szn_top_runs  = [season_tables[s]["bat"].iloc[0]["runs"]    for s in seasons_list]
szn_top_wkts  = [season_tables[s]["bowl"].iloc[0]["wickets"] for s in seasons_list]
szn_top_bname = [season_tables[s]["bat"].iloc[0]["player"]  for s in seasons_list]
szn_top_bwname= [season_tables[s]["bowl"].iloc[0]["player"] for s in seasons_list]
fig, ax = plt.subplots(figsize=(9, 5), facecolor=CARD)
ax.set_facecolor(CARD)
ax.plot(seasons_list, szn_top_runs, color=ACCENT, linewidth=2.5,
        marker="o", markersize=9, zorder=3)
for x_val, y_val, name in zip(seasons_list, szn_top_runs, szn_top_bname):
    ax.annotate(f"{name}\n{int(y_val)} runs", (x_val, y_val),
                textcoords="offset points", xytext=(0, 14),
                ha="center", color=ACCENT, fontsize=8.5,
                fontweight="bold")
ax.set_xticks(seasons_list)
ax.set_xticklabels([str(s) for s in seasons_list], color=WHITE, fontsize=12)
ax.set_ylabel("Runs", color=GRAY, fontsize=11)
ax.set_title("Season-wise Top Batter",
             color=WHITE, fontsize=15, fontweight="bold", pad=16)
ax.tick_params(colors=WHITE)
ax.spines[:].set_visible(False)
ax.yaxis.grid(True, color=BLUE, linewidth=0.6, zorder=0)
ax.set_ylim(0, max(szn_top_runs)*1.4)
save_chart(fig, "chart5_season_batters.png")

# Chart 6 — Season-wise top bowler
fig, ax = plt.subplots(figsize=(9, 5), facecolor=CARD)
ax.set_facecolor(CARD)
ax.plot(seasons_list, szn_top_wkts, color=RED, linewidth=2.5,
        marker="o", markersize=9, zorder=3)
for x_val, y_val, name in zip(seasons_list, szn_top_wkts, szn_top_bwname):
    ax.annotate(f"{name}\n{int(y_val)}w", (x_val, y_val),
                textcoords="offset points", xytext=(0, 14),
                ha="center", color=RED, fontsize=8.5,
                fontweight="bold")
ax.set_xticks(seasons_list)
ax.set_xticklabels([str(s) for s in seasons_list], color=WHITE, fontsize=12)
ax.set_ylabel("Wickets", color=GRAY, fontsize=11)
ax.set_title("Season-wise Top Bowler",
             color=WHITE, fontsize=15, fontweight="bold", pad=16)
ax.tick_params(colors=WHITE)
ax.spines[:].set_visible(False)
ax.yaxis.grid(True, color=BLUE, linewidth=0.6, zorder=0)
ax.set_ylim(0, max(szn_top_wkts)*1.4)
save_chart(fig, "chart6_season_bowlers.png")

print(f"\n  ✅ All charts saved to: {CHARTS_DIR}")
# ══════════════════════════════════════════════════════════════════════════════
# WRITE OUTPUT
# ══════════════════════════════════════════════════════════════════════════════
OUT_PATH = os.path.join(BASE, "IPL_CRUNCH_26_Report.html")
with open(OUT_PATH, "w", encoding="utf-8") as f:
    f.write(html)

print(f"\n✅ Done! Open this file in your browser:")
print(f"   {OUT_PATH}")
