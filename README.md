# 🏈 College Football Prediction System

**A 12-layer intelligence system for statistically informed football picks**

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 🎯 What This Does

Combines **6+ data sources**, **statistical models**, **Vegas odds**, **special context factors**, **betting trends**, and **AI-powered web intelligence** to generate comprehensive weekly college football game predictions.

**Output:** Beautiful HTML reports with ranked picks, confidence scores, and detailed analysis.

---

## ⚡ Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Add your API key to config.ini
# Get key from: https://the-odds-api.com

# Generate report
python run_analysis.py

# View
start output/weekly_picks_latest.html
```

**See:** [`QUICK_START.md`](QUICK_START.md) for complete guide

---

## 🏗️ The 12-Layer System

### **Layers 1-3: Core Statistical Models**
- Talisman Red predictions & rankings
- LazIndex forecasts & rankings
- Sagarin predictions & rankings

### **Layer 4: Guardrail Validation**
- Power Rankings Guru aggregated consensus

### **Layer 5: Vegas Odds**
- The Odds API real-time betting lines

### **Layers 6-10: Special Sauce**
- Home Field Advantage
- Momentum/Recent Form
- Conference Strength
- Rest Days/Late Season Depth
- Talent Composite (247 Sports)

### **Layer 11: Betting Trends**
- Against The Spread (ATS) performance
- Over/Under (O/U) tendencies

### **Layer 12: AI Web Intelligence** 🌐
- Real-time injury reports
- Weather conditions & forecasts
- Expert previews & storylines
- Coaching context

---

## 📊 Sample Output

```
🔥 HIGH CONFIDENCE PICK: Ohio State @ Purdue

All systems point to Ohio State in what looks like one of the 
week's strongest plays. All three models favor Ohio State by 28.3.

🌐 Latest Intel (Web-Verified):
• 🏥 Injury: Purdue RB Mockobee OUT for season (major loss)
• 🌤️ Weather: 54F, clear skies - ideal conditions
• 📰 Context: Ohio State #1 in CFP. Purdue on 7-game skid

Base Confidence: 1.18 | Enhanced: 1.29 (+0.11 special sauce)
Special Sauce: Momentum Advantage, Late Season Depth

Vegas: OSU -27.5 | Our Model: OSU -28.3
RECOMMENDATION: Ohio State -27.5 ✅

O/U: UNDER 48.0 (High conviction, -8.4 difference)
```

---

## 🌐 Web Intelligence System

### **How It Works:**

**Important:** Python scripts cannot directly search the web. Only the AI assistant (Cursor) can perform web searches.

**Solution:**
1. Ask AI: "Search web for [games]"
2. AI searches and updates `data/web_intel_manual.json`
3. Python reads JSON for web-verified intel
4. Report shows both web-verified and data-driven intelligence

**See:** [`WEB_INTEL_SYSTEM_EXPLAINED.md`](WEB_INTEL_SYSTEM_EXPLAINED.md)

---

## 📁 Project Structure

```
fbstats/
├── run_analysis.py                    # 🎯 RUN THIS
├── config.ini                         # API keys
├── requirements.txt                   # Dependencies
│
├── scrapers/                          # Data collection
│   ├── talisman_red_scraper.py
│   ├── lazindex_scraper.py
│   ├── sagarin_scraper.py
│   ├── power_rankings_guru_scraper.py
│   ├── the_odds_api_scraper.py
│   ├── talent_247_scraper.py
│   └── teamrankings_trends_scraper.py
│
├── analysis/                          # Intelligence layers
│   ├── multi_model_analyzer.py        # Layers 1-11
│   └── ai_game_analyst.py             # Layer 12
│
├── reports/                           # Report generation
│   └── weekly_report_generator.py
│
├── data/                              # Scraped data
│   └── web_intel_manual.json          # ⚠️ Web search results
│
├── output/                            # Your reports
│   ├── weekly_picks_latest.html       # Current week
│   └── weekly_picks_YYYYMMDD.html     # Historical
│
└── docs/                              # Documentation
    ├── QUICK_START.md
    ├── HOW_TO_RUN_SYSTEM.md
    ├── WEB_INTEL_SYSTEM_EXPLAINED.md
    └── .cursorrules                   # AI assistant guide
```

---

## 🔧 Requirements

- **Python 3.8+**
- **Chrome/Chromium** (for Selenium scrapers)
- **The Odds API Key** (free tier available)
- **Internet connection**

---

## 📚 Documentation

- **[Quick Start](QUICK_START.md)** - Get running in 2 minutes
- **[Complete Guide](HOW_TO_RUN_SYSTEM.md)** - Full system documentation
- **[Web Intel System](WEB_INTEL_SYSTEM_EXPLAINED.md)** - How web search works
- **[.cursorrules](.cursorrules)** - AI assistant instructions

---

## 🗓️ Recommended Workflow

### **Tuesday: Initial Analysis**
```bash
python run_analysis.py
```
- Fast data-only report
- Identify top games
- ~30 seconds

### **Friday: Web-Enhanced Final**
1. Tell AI: "Search web for top 10 games"
2. Run:
```bash
python analysis/ai_game_analyst.py --web
python reports/weekly_report_generator.py
```
- Real-time injury/weather data
- ~60 seconds

### **Saturday: Last-Minute Updates**
- Ask AI to update specific game intel
- Regenerate report as needed

---

## 🎯 Features

### **Data-Driven Intelligence:**
✅ Multiple expert model consensus  
✅ Power rankings validation  
✅ Vegas odds integration  
✅ Situational context factors  
✅ Betting trends analysis  
✅ Talent composite rankings  

### **AI-Powered Analysis:**
✅ Natural language game narratives  
✅ Web-verified injury reports  
✅ Real-time weather forecasts  
✅ Expert preview synthesis  
✅ Confidence scoring with explanations  

### **Beautiful Reports:**
✅ Clean, professional HTML design  
✅ Sortable, filterable picks  
✅ Expandable analysis sections  
✅ Mobile-responsive layout  
✅ Historical report archiving  

---

## 🔒 Privacy & Security

- ✅ All data processing happens locally
- ✅ No external database required
- ✅ API key stored in local config only
- ✅ No user data collected or transmitted

---

## 🆘 Support

### **Common Issues:**

**"No web intel showing"**
- JSON file empty - ask AI to search for games

**"SSL Certificate Error"**
- Already handled in code with `verify=False`

**"Odds API 503 Error"**
- Disconnect from VPN/corporate network

**"Selenium Error"**
- System auto-installs ChromeDriver
- Ensure Chrome/Chromium installed

---

## 🤝 Contributing

This is a personal project, but suggestions welcome!

### **Ideas for Enhancement:**
- Additional data sources
- Improved confidence scoring
- Historical performance tracking
- Bankroll management features
- More special sauce factors

---

## 📝 License

MIT License - Use freely, build upon, share!

---

## 🎓 Learning Goals

Built to demonstrate:
- Web scraping techniques
- Multi-source data aggregation
- Statistical modeling
- AI-powered analysis
- Clean code architecture
- Comprehensive documentation

**Perfect for applying to real-world data analysis at work!**

---

## 🙏 Acknowledgments

**Data Sources:**
- Talisman Red
- LazIndex
- Sagarin Ratings
- Power Rankings Guru
- The Odds API
- 247Sports
- TeamRankings.com

**Built with:**
- Python, BeautifulSoup, Pandas, Selenium
- The Odds API
- Cursor AI (for development assistance)

---

## 📧 Contact

Questions? Open an issue or check the documentation files.

---

## 🎊 Ready to Get Started?

```bash
python run_analysis.py
```

**Good luck with your picks!** 🏈🔥

---

*Last Updated: November 5, 2025*
*Version: 1.0 - Complete 12-Layer System*
