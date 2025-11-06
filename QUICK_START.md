# 🚀 Quick Start Guide - College Football Prediction System

## ⚡ Generate Report (2 Minutes)

### **Option 1: Fast Data-Only Report**
```bash
python run_analysis.py
start output/weekly_picks_latest.html
```
**Result:** Complete 11-layer analysis in 30 seconds

---

### **Option 2: With Web Intelligence** ⭐ **RECOMMENDED**

**Step 1: Tell Cursor AI:**
```
"Search web for top 10 high-confidence games"
```

**Step 2: AI Updates Web Intel**
- AI searches for injuries, weather, storylines
- Saves to `data/web_intel_manual.json`
- Confirms when ready

**Step 3: Generate Enhanced Report:**
```bash
python analysis/ai_game_analyst.py --web
python reports/weekly_report_generator.py
start output/weekly_picks_latest.html
```
**Result:** Complete 12-layer analysis with real-time context in 60 seconds

---

## 📊 What You Get

### **Your HTML Report Includes:**
- ✅ High-confidence picks ranked by strength
- ✅ Model agreement analysis
- ✅ Edge plays where models disagree
- ✅ Vegas odds comparison
- ✅ Over/Under recommendations
- ✅ Team rankings, records, power ratings
- ✅ Talent composite (247 Sports)
- ✅ Betting trends (ATS & O/U)
- ✅ **AI analysis with web-verified intel** 🌐
- ✅ Special sauce factors explained
- ✅ Complete methodology documentation

---

## 🌐 Web Intelligence System

### **⚠️ CRITICAL TO UNDERSTAND:**

**Python scripts CANNOT do web searches automatically.**

Only the AI assistant (Cursor) can search the web.

### **How It Works:**
1. **You request:** "Search web for [games]"
2. **AI searches** for injuries, weather, news
3. **AI saves** results to `data/web_intel_manual.json`
4. **Python reads** JSON file when generating report
5. **Report shows** "Web-Verified" or "Data-Driven" intel

### **Without Web Intel:**
- System still works great!
- Uses 11 layers of data analysis
- Shows "Data-Driven" intel (records, trends, talent)

### **With Web Intel:**
- Adds real-time injury reports
- Current weather forecasts
- Recent storylines & context
- Shows "Web-Verified" label

---

## 🗓️ Weekly Workflow

### **Tuesday (Initial Scout)**
```bash
python run_analysis.py
```
- Fast overview
- Identify top games
- No web intel needed yet

### **Friday (Final Picks)**
1. In Cursor: "Search web for top 10 games"
2. Run:
```bash
python analysis/ai_game_analyst.py --web
python reports/weekly_report_generator.py
```
- Web-enhanced report
- Real injury/weather data
- Lock in picks

### **Saturday AM (Last Check)**
1. In Cursor: "Update Ohio State injury news"
2. Regenerate if needed

---

## 📁 Key Files

### **Run This:**
```bash
python run_analysis.py          # Complete pipeline
```

### **Web Intel Storage:**
```
data/web_intel_manual.json      # AI updates this
```

### **Your Reports:**
```
output/weekly_picks_latest.html          # Always current
output/weekly_picks_YYYYMMDD_HHMMSS.html # Historical
```

### **Configuration:**
```
config.ini                      # Your API key
```

---

## 🔧 Setup (One-Time)

### **1. Install Dependencies:**
```bash
pip install -r requirements.txt
```

### **2. Add API Key:**
Edit `config.ini`:
```ini
[odds_api]
api_key = YOUR_KEY_HERE
```

Get key from: https://the-odds-api.com

### **3. Done!**
```bash
python run_analysis.py
```

---

## 💡 Pro Tips

### **Best Report Quality:**
- Run Friday/Saturday (close to game time)
- Add web intel for top 10-15 games
- Check injury updates Saturday morning

### **Speed vs Quality:**
- **Fast (30s):** Data-only, 11 layers
- **Enhanced (60s):** Data + web intel, 12 layers

### **Portability:**
- System works anywhere
- All dependencies in requirements.txt
- No database needed
- Just add your API key

---

## 🆘 Common Issues

### **"No web intel showing"**
**Cause:** JSON file empty
**Fix:** Ask AI: "Search web for [games]"

### **"SSL Certificate Error"**
**Fixed:** Already handled in code

### **"Odds API 503 Error"**
**Cause:** VPN/firewall
**Fix:** Disconnect from VPN

### **"Selenium Error"**
**Fix:** System auto-installs ChromeDriver
```bash
pip install webdriver-manager
```

---

## 📚 More Help

- **Complete Guide:** `HOW_TO_RUN_SYSTEM.md`
- **Web Intel Details:** `WEB_INTEL_SYSTEM_EXPLAINED.md`
- **Cursor AI Rules:** `.cursorrules`

---

## 🎯 Your First Run

```bash
# Install
pip install -r requirements.txt

# Add API key to config.ini

# Generate report
python run_analysis.py

# View
start output/weekly_picks_latest.html
```

**That's it!** 🎊

---

## 💬 In Fresh Cursor Session

If you open this project in a new Cursor window:

**Say:** "Help me generate the weekly picks report"

AI will:
1. Check for web intel
2. Offer to search top games
3. Run the pipeline
4. Open your report

The `.cursorrules` file tells AI how the system works!

---

## 🏈 Good Luck!

You now have a professional 12-layer intelligence system!

**Quick commands:**
```bash
# Fast
python run_analysis.py

# Best
# 1. Ask AI: "Search web for top 10 games"
# 2. Run:
python analysis/ai_game_analyst.py --web
python reports/weekly_report_generator.py
```

**View:**
```bash
start output/weekly_picks_latest.html
```

🔥 **Make smart picks!** 🔥

