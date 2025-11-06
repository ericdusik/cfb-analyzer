# 🏈 College Football Prediction System - Complete User Guide

## 📋 **Table of Contents**

1. [Quick Start](#quick-start)
2. [System Architecture](#system-architecture)
3. [Running Analysis](#running-analysis)
4. [Web Intelligence System](#web-intelligence-system)
5. [Generating Reports](#generating-reports)
6. [Files & Directories](#files--directories)
7. [Troubleshooting](#troubleshooting)

---

## 🚀 **Quick Start**

### **Prerequisites:**
```bash
# Install dependencies
pip install -r requirements.txt

# Set up API key in config.ini
[odds_api]
api_key = YOUR_KEY_HERE
```

### **Generate Weekly Picks (Fast):**
```bash
python run_analysis.py
```

### **View Report:**
```bash
# Opens in browser
start output/weekly_picks_latest.html
```

---

## 🏗️ **System Architecture**

### **The Complete 12-Layer Intelligence System:**

```
📊 LAYER 1-3: Core Statistical Models
├─ Talisman Red (predictions & rankings)
├─ LazIndex (forecasts & rankings)
└─ Sagarin (predictions & rankings)

🛡️ LAYER 4: Guardrail Validation
└─ Power Rankings Guru (aggregated consensus)

💰 LAYER 5: Vegas Odds Integration
└─ The Odds API (real-time betting lines)

🌶️ LAYER 6-10: Special Sauce Context
├─ Home Field Advantage
├─ Momentum/Recent Form
├─ Conference Strength
├─ Rest Days/Late Season Depth
└─ Talent Composite (247 Sports)

📈 LAYER 11: Betting Trends Validation
├─ Against The Spread (ATS) performance
└─ Over/Under (O/U) tendencies

🤖 LAYER 12: AI Web Intelligence
├─ Real-time injury reports
├─ Weather conditions & forecasts
├─ Expert previews & storylines
└─ Coaching pressure & context
```

---

## 🎯 **Running Analysis**

### **Option 1: Complete Pipeline (Recommended)**

```bash
python run_analysis.py
```

**What it does:**
1. Scrapes all 6 data sources
2. Filters noisy games
3. Runs 11-layer analysis
4. Generates AI narratives
5. Creates HTML report

**Output:**
- `output/weekly_picks_latest.html` - Full report
- `output/weekly_picks_YYYYMMDD_HHMMSS.html` - Timestamped backup
- `output/multi_model_analysis.csv` - Raw analysis data
- `output/gold_picks.csv` - Top confidence picks
- `output/ai_game_analyses.csv` - AI narratives

---

### **Option 2: Step-by-Step**

#### **Step 1: Scrape Data Sources**
```bash
python scrapers/talisman_red_scraper.py
python scrapers/lazindex_scraper.py
python scrapers/sagarin_scraper.py
python scrapers/power_rankings_guru_scraper.py
python scrapers/the_odds_api_scraper.py
python scrapers/talent_247_scraper.py
python scrapers/teamrankings_trends_scraper.py
```

#### **Step 2: Run Analysis**
```bash
python analysis/multi_model_analyzer.py
```

#### **Step 3: Generate AI Analysis**
```bash
# Without web search (fast)
python analysis/ai_game_analyst.py

# With web search (enhanced - see Web Intelligence section)
python analysis/ai_game_analyst.py --web
```

#### **Step 4: Create Report**
```bash
python reports/weekly_report_generator.py
```

---

## 🌐 **Web Intelligence System**

### **⚠️ IMPORTANT: How Web Search Works**

**The Challenge:**
- Python scripts **CANNOT** directly perform web searches
- Only the AI assistant (via Cursor) can search the web

**The Solution:**
- AI assistant performs web searches on demand
- Results are saved to `data/web_intel_manual.json`
- Python scripts read from this JSON file
- System falls back to data-driven intel when web data unavailable

---

### **How to Add Web Intelligence:**

#### **Method 1: Request AI Search (Recommended)**

In Cursor, tell the AI:
```
"Search web for Ohio State @ Purdue, LSU @ Alabama, and Syracuse @ Miami"
```

AI will:
1. Search for injury reports, weather, storylines
2. Update `data/web_intel_manual.json`
3. Confirm when ready

Then run:
```bash
python analysis/ai_game_analyst.py --web
python reports/weekly_report_generator.py
```

---

#### **Method 2: Manual JSON Entry**

Edit `data/web_intel_manual.json`:

```json
{
  "TeamA@TeamB": {
    "timestamp": "2025-11-XX",
    "injury_intel": "QB out with injury, RB questionable",
    "weather": "55F, clear skies, 8mph wind",
    "storylines": "Rivalry game, playoff implications",
    "has_data": true
  }
}
```

---

### **Web Intel Workflow (Recommended):**

**Tuesday (Initial Analysis):**
```bash
python run_analysis.py
```
- Fast data-only analysis
- Identify top 10-15 games
- No web searches yet

**Friday (Web-Enhanced Final):**
1. In Cursor: "Search web for top 10 high-confidence games"
2. AI updates JSON file
3. Run:
```bash
python analysis/ai_game_analyst.py --web
python reports/weekly_report_generator.py
```

**Saturday Morning (Last-Minute Updates):**
1. In Cursor: "Update injury intel for [specific games]"
2. Regenerate report

---

## 📊 **Generating Reports**

### **Standard Report:**
```bash
python reports/weekly_report_generator.py
```

### **Report Features:**
- ✅ Summary statistics (high-confidence picks, model agreement, edge plays)
- ✅ Dual confidence scores (base + enhanced)
- ✅ Vegas odds comparison
- ✅ Over/Under recommendations
- ✅ Team rankings, records, power ratings
- ✅ Talent composite analysis (247 Sports)
- ✅ Betting trends (ATS & O/U)
- ✅ **AI game analysis with web-verified intel**
- ✅ Special sauce factors breakdown
- ✅ Collapsible sections for methodology

### **Report Outputs:**
- `output/weekly_picks_latest.html` - Always current
- `output/weekly_picks_YYYYMMDD_HHMMSS.html` - Historical backup

---

## 📁 **Files & Directories**

### **Core Scripts:**
```
run_analysis.py          - Master orchestration script
```

### **Scrapers:**
```
scrapers/
├─ talisman_red_scraper.py       - Talisman Red predictions
├─ lazindex_scraper.py           - LazIndex forecasts
├─ sagarin_scraper.py            - Sagarin predictions
├─ power_rankings_guru_scraper.py - Guardrail rankings
├─ the_odds_api_scraper.py       - Vegas odds (API)
├─ talent_247_scraper.py         - 247Sports talent data
└─ teamrankings_trends_scraper.py - ATS & O/U trends
```

### **Analysis:**
```
analysis/
├─ multi_model_analyzer.py    - 11-layer analysis engine
├─ ai_game_analyst.py         - Layer 12: AI narratives
└─ web_context_fetcher.py     - Web intel helper
```

### **Reports:**
```
reports/
└─ weekly_report_generator.py - HTML report builder
```

### **Data:**
```
data/
├─ talisman_predictions.csv
├─ talisman_rankings.csv
├─ lazindex_forecasts.csv
├─ lazindex_rankings.csv
├─ sagarin_predictions.csv
├─ sagarin_rankings.csv
├─ power_rankings_guru.csv
├─ vegas_odds.csv
├─ talent_247_composite.csv
├─ ats_trends.csv
├─ ou_trends.csv
└─ web_intel_manual.json      ⚠️ CRITICAL: Web search results
```

### **Output:**
```
output/
├─ multi_model_analysis.csv
├─ gold_picks.csv
├─ ai_game_analyses.csv
├─ weekly_picks_latest.html
└─ weekly_picks_YYYYMMDD_HHMMSS.html
```

### **Configuration:**
```
config.ini                - API keys (DO NOT COMMIT)
requirements.txt          - Python dependencies
```

---

## 🔧 **Troubleshooting**

### **Issue: SSL Certificate Errors**
**Solution:** The system already handles this with `verify=False` in requests.

### **Issue: Odds API 503 Error**
**Cause:** Corporate VPN/firewall blocking API
**Solution:** Disconnect from VPN, or use manual odds fallback

### **Issue: No Web Intel Showing**
**Cause:** `data/web_intel_manual.json` is empty or missing
**Solution:** Request AI to perform web searches (see Web Intelligence section)

### **Issue: Selenium Errors**
**Cause:** ChromeDriver not installed
**Solution:**
```bash
pip install webdriver-manager
```
System auto-downloads ChromeDriver on first run

### **Issue: Unicode Errors in Console**
**Cause:** Windows console encoding
**Solution:** Already handled in scripts with:
```python
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
```

### **Issue: Report Shows Old Data**
**Solution:** Delete cached files and re-run:
```bash
del data\*.csv
python run_analysis.py
```

---

## 🎯 **Best Practices**

### **Weekly Routine:**
1. **Tuesday:** Run initial analysis, identify top games
2. **Friday:** Add web intel for top 10-15 games, generate final report
3. **Saturday AM:** Last-minute injury/weather updates
4. **Post-Week:** Track results, adjust confidence weights

### **Data Freshness:**
- Scrape data **same day** as games for best results
- Web intel is most valuable Thursday-Saturday
- Vegas odds update frequently - scrape closer to game time

### **Performance:**
- Pure data analysis: ~30 seconds
- With web intel (15 games): ~60 seconds
- Full pipeline: ~90 seconds

---

## 🆘 **Getting Help**

### **For Fresh Context Sessions:**

Use the Cursor command:
```
@run-weekly-analysis
```

This tells the AI assistant how to:
1. Run the complete analysis pipeline
2. Add web intelligence for top games
3. Troubleshoot common issues
4. Regenerate reports

---

## 📝 **Key Reminders**

⚠️ **WEB SEARCH IS NOT AUTOMATIC**
- Web searches require AI assistant involvement
- Update `data/web_intel_manual.json` manually or via AI
- System works great without web intel (11 layers still active)

✅ **SYSTEM IS PORTABLE**
- All dependencies in `requirements.txt`
- API key in `config.ini` (user must provide)
- No external database required
- Runs on Windows/Mac/Linux

📊 **REPORTS ARE TIMESTAMPED**
- Historical reports saved automatically
- Compare performance over time
- `weekly_picks_latest.html` always shows current week

---

## 🎊 **You're Ready!**

Run your first analysis:
```bash
python run_analysis.py
start output/weekly_picks_latest.html
```

Good luck with your picks! 🏈🔥

