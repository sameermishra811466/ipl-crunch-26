# 🏏 IPL CRUNCH '26 — Data Analysis

> Wooble Hackathon Series · Data Track · 2026

Five seasons of IPL ball-by-ball data analysed to answer what actually wins matches.

## Live Report
Open `IPL_CRUNCH_26_Report.html` in your browser after running the scripts.

## Three Questions Answered
1. Do toss winners actually win more matches?
2. Which phase — powerplay, middle, or death — is most linked to winning?
3. Who are the top 5 batters and top 5 bowlers across 5 seasons?

## Key Findings
- Toss losers win **53.3%** of matches — toss is basically useless
- **Middle overs (6–14)** show the biggest run gap (37.8 runs) between winners and losers
- **JJ Bumrah** leads all bowlers with 223 wickets across 5 seasons

## Project Structure
ipl_crunch26/
├── ipl_crunch26.py              ← Main script (clean + analyse + HTML)
├── generate_cover.py            ← Generates cover.png thumbnail
├── generate_pdf.py              ← Generates PDF case study
├── requirements.txt
├── data/                        ← Put ipl_matches.csv here (not tracked)
└── charts/                      ← Auto-generated chart PNGs

## How To Run
```bash
pip install -r requirements.txt
# Drop ipl_matches.csv into data/
python ipl_crunch26.py        # → HTML report + 6 charts
python generate_cover.py      # → cover.png
python generate_pdf.py        # → PDF case study
```

## Tech Stack
- Python · pandas · numpy · matplotlib · reportlab

## Data Source
[Cricsheet.org](https://cricsheet.org) — ball-by-ball IPL match data