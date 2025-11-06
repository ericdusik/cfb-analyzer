"""
Weekly Report Generator
Creates HTML reports with picks and analysis
"""

import pandas as pd
from datetime import datetime
import os

class WeeklyReportGenerator:
    def __init__(self):
        self.template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>College Football Picks - Week {week_date}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            margin: 0;
            padding: 20px;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            padding: 30px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
        }}
        h1 {{
            color: #2d3748;
            text-align: center;
            border-bottom: 3px solid #667eea;
            padding-bottom: 15px;
            margin-bottom: 30px;
        }}
        h2 {{
            color: #4a5568;
            border-left: 5px solid #667eea;
            padding-left: 15px;
            margin-top: 40px;
        }}
        .summary {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 30px 0;
        }}
        .stat-card {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
        }}
        .stat-card .number {{
            font-size: 36px;
            font-weight: bold;
            margin: 10px 0;
        }}
        .stat-card .label {{
            font-size: 14px;
            opacity: 0.9;
        }}
        .game-card {{
            border: 2px solid #e2e8f0;
            border-radius: 12px;
            padding: 25px;
            margin: 20px 0;
            background: white;
            transition: all 0.3s ease;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        }}
        .game-card:hover {{
            transform: translateY(-4px);
            box-shadow: 0 8px 30px rgba(0,0,0,0.15);
        }}
        .game-card.high-confidence {{
            border-color: #48bb78;
            background: linear-gradient(135deg, #f0fff415 0%, #c6f6d515 100%);
            border-width: 3px;
        }}
        .game-card.disagreement {{
            border-color: #ed8936;
            background: linear-gradient(135deg, #fffaf015 0%, #fed7d715 100%);
            border-width: 3px;
        }}
        .game-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
        }}
        .matchup {{
            font-size: 18px;
            font-weight: bold;
            color: #2d3748;
        }}
        .date {{
            color: #718096;
            font-size: 14px;
        }}
        .pick {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 12px 24px;
            border-radius: 8px;
            font-weight: bold;
            display: inline-block;
            margin: 10px 0;
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
            transition: all 0.3s ease;
        }}
        .pick:hover {{
            transform: scale(1.05);
            box-shadow: 0 6px 20px rgba(102, 126, 234, 0.5);
        }}
        .pick.disagreement {{
            background: linear-gradient(135deg, #ed8936 0%, #dd6b20 100%);
            box-shadow: 0 4px 15px rgba(237, 137, 54, 0.3);
        }}
        .pick.disagreement:hover {{
            box-shadow: 0 6px 20px rgba(237, 137, 54, 0.5);
        }}
        .details {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 15px;
            margin-top: 15px;
            padding-top: 15px;
            border-top: 1px solid #e2e8f0;
        }}
        .detail {{
            font-size: 13px;
            color: #4a5568;
        }}
        .detail strong {{
            display: block;
            color: #2d3748;
            margin-bottom: 3px;
        }}
        .confidence-badge {{
            display: inline-block;
            padding: 5px 12px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: bold;
        }}
        .confidence-high {{
            background: #48bb78;
            color: white;
        }}
        .confidence-medium {{
            background: #ecc94b;
            color: #2d3748;
        }}
        .dual-confidence {{
            display: flex;
            gap: 15px;
            align-items: center;
            margin: 15px 0;
            padding: 15px;
            background: linear-gradient(135deg, #f7fafc 0%, #edf2f7 100%);
            border-radius: 10px;
            border: 1px solid #e2e8f0;
        }}
        .conf-score {{
            flex: 1;
            text-align: center;
        }}
        .conf-label {{
            font-size: 11px;
            text-transform: uppercase;
            color: #718096;
            margin-bottom: 5px;
        }}
        .conf-value {{
            font-size: 28px;
            font-weight: bold;
        }}
        .base-score {{
            color: #4299e1;
        }}
        .enhanced-score {{
            color: #48bb78;
        }}
        .sauce-factors {{
            margin-top: 10px;
            padding: 10px;
            background: #fef5e7;
            border-left: 3px solid #f39c12;
            border-radius: 5px;
        }}
        .sauce-title {{
            font-weight: bold;
            color: #d68910;
            font-size: 13px;
            margin-bottom: 5px;
        }}
        .sauce-badge {{
            display: inline-block;
            padding: 3px 8px;
            margin: 3px;
            background: #fff;
            border: 1px solid #f39c12;
            border-radius: 12px;
            font-size: 11px;
            color: #856404;
        }}
        .talent-composite {{
            margin-top: 15px;
            padding: 15px;
            background: linear-gradient(135deg, #667eea15 0%, #764ba215 100%);
            border-radius: 10px;
            border: 1px solid #e2e8f0;
        }}
        .talent-header {{
            font-size: 14px;
            margin-bottom: 12px;
            color: #2d3748;
            text-align: center;
        }}
        .talent-teams {{
            display: flex;
            gap: 15px;
            align-items: center;
            margin-bottom: 10px;
        }}
        .talent-team {{
            flex: 1;
            padding: 10px;
            background: white;
            border-radius: 8px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }}
        .talent-team .team-name {{
            font-weight: bold;
            font-size: 13px;
            color: #2d3748;
            margin-bottom: 6px;
        }}
        .talent-details {{
            display: flex;
            gap: 8px;
            align-items: center;
            font-size: 12px;
            flex-wrap: wrap;
        }}
        .talent-rank {{
            background: #667eea;
            color: white;
            padding: 3px 8px;
            border-radius: 4px;
            font-weight: bold;
            font-size: 11px;
        }}
        .talent-score {{
            background: #edf2f7;
            color: #2d3748;
            padding: 3px 8px;
            border-radius: 4px;
            font-weight: bold;
            font-size: 11px;
        }}
        .talent-stars {{
            color: #718096;
            font-size: 11px;
        }}
        .talent-vs {{
            font-weight: bold;
            color: #a0aec0;
            font-size: 12px;
            min-width: 30px;
            text-align: center;
        }}
        .talent-advantage {{
            padding: 8px 12px;
            border-radius: 6px;
            font-size: 12px;
            text-align: center;
        }}
        .betting-trends {{
            margin-top: 15px;
            padding: 15px;
            background: linear-gradient(135deg, #fef5e715 0%, #f6ad5515 100%);
            border-radius: 10px;
            border: 1px solid #e2e8f0;
        }}
        .trends-header {{
            font-size: 14px;
            margin-bottom: 12px;
            color: #2d3748;
            text-align: center;
        }}
        .trends-grid {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
        }}
        .trend-team {{
            padding: 10px;
            background: white;
            border-radius: 8px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }}
        .trend-label {{
            font-weight: bold;
            font-size: 12px;
            color: #2d3748;
            margin-bottom: 6px;
        }}
        .trend-data {{
            display: flex;
            flex-direction: column;
            gap: 5px;
        }}
        .trend-badge {{
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: 500;
        }}
        .trend-badge.ats {{
            background: #e0e7ff;
            color: #3730a3;
        }}
        .trend-badge.ou {{
            background: #fef3c7;
            color: #92400e;
        }}
        .ai-analysis {{
            margin-top: 15px;
            padding: 15px;
            background: linear-gradient(135deg, #e0f2fe15 0%, #7dd3fc15 100%);
            border-radius: 10px;
            border: 2px solid #0ea5e9;
        }}
        .ai-header {{
            cursor: pointer;
            user-select: none;
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 14px;
            color: #0369a1;
            transition: all 0.3s ease;
        }}
        .ai-header:hover {{
            opacity: 0.7;
        }}
        .ai-toggle {{
            font-size: 16px;
            transition: transform 0.3s ease;
        }}
        .ai-content {{
            margin-top: 12px;
            padding-top: 12px;
            border-top: 1px solid #bae6fd;
        }}
        .ai-text {{
            line-height: 1.7;
            color: #0c4a6e;
            font-size: 13px;
            margin: 8px 0;
        }}
        .ai-text.ou-analysis {{
            margin-top: 12px;
            padding-top: 12px;
            border-top: 1px dashed #bae6fd;
        }}
        .footer {{
            margin-top: 50px;
            padding-top: 20px;
            border-top: 2px solid #e2e8f0;
            text-align: center;
            color: #718096;
            font-size: 14px;
        }}
        .methodology {{
            background: linear-gradient(135deg, #edf2f7 0%, #e2e8f0 100%);
            padding: 20px;
            border-radius: 12px;
            margin: 20px 0;
            border: 2px solid #cbd5e0;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }}
        .methodology-header {{
            cursor: pointer;
            transition: all 0.3s ease;
        }}
        .methodology-header:hover {{
            opacity: 0.8;
        }}
        .methodology h3 {{
            color: #2d3748;
            margin-top: 0;
        }}
        .methodology ul {{
            color: #4a5568;
            line-height: 1.8;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🏈 College Football Picks - Week of {week_date}</h1>
        
        <div class="summary">
            <div class="stat-card">
                <div class="label">Games Analyzed</div>
                <div class="number">{total_games}</div>
                <div class="label" style="font-size: 11px; margin-top: 5px;">Total FBS matchups</div>
            </div>
            <div class="stat-card">
                <div class="label">High Confidence Picks</div>
                <div class="number">{high_confidence}</div>
                <div class="label" style="font-size: 11px; margin-top: 5px;">All 3 agree (showing top 10)</div>
            </div>
            <div class="stat-card">
                <div class="label">3-Model Consensus</div>
                <div class="number">{agreement_rate}%</div>
                <div class="label" style="font-size: 11px; margin-top: 5px;">Talisman + LazIndex + Sagarin</div>
            </div>
            <div class="stat-card">
                <div class="label">Model Disagreements</div>
                <div class="number">{disagreements}</div>
                <div class="label" style="font-size: 11px; margin-top: 5px;">Less consensus (showing top 5)</div>
            </div>
        </div>

        <div class="methodology">
            <div class="methodology-header" onclick="toggleMethodology()">
                <h3 style="margin: 0; cursor: pointer; user-select: none;">
                    📊 Methodology - Complete 12-Layer Intelligence System 
                    <span id="methodology-toggle" style="float: right; font-size: 20px;">▼</span>
                </h3>
                <p style="margin: 5px 0 0 0; font-size: 13px; color: #718096; cursor: pointer;">
                    Click to expand full methodology and system details
                </p>
            </div>
            <div id="methodology-content" style="display: none; margin-top: 15px;">
            
            <h4 style="color: #2d3748; margin-top: 15px; font-weight: bold;">🎯 Layer 1-3: Statistical Models (Consensus Engine)</h4>
            <ul>
                <li><strong>Talisman Red</strong> - Game predictions, point spreads, team power rankings</li>
                <li><strong>LazIndex</strong> - Power ratings, win/loss records, conference strength analysis</li>
                <li><strong>Sagarin</strong> - Win probabilities, point spreads, advanced team ratings</li>
                <li><strong>Spread Calculation:</strong> We average Talisman + Sagarin spreads (or use whichever model provides data) for more reliable projections</li>
            </ul>
            
            <h4 style="color: #2d3748; margin-top: 15px; font-weight: bold;">🛡️ Layer 4-5: Validation & Benchmarking</h4>
            <ul>
                <li><strong>Power Rankings Guru Guardrail</strong> - Aggregate of 136 teams validates consensus picks</li>
                <li><strong>Vegas Lines (The Odds API)</strong> - 9 sportsbooks averaged for spreads, totals, moneylines</li>
            </ul>
            
            <h4 style="color: #2d3748; margin-top: 15px; font-weight: bold;">🌶️ Layer 6-10: Special Sauce (Context Intelligence)</h4>
            <ul style="line-height: 1.9;">
                <li><strong>1️⃣ Home Field Advantage</strong> - +0.08 boost when picking home team (college home teams win ~57%)</li>
                <li><strong>2️⃣ Momentum/Recent Form</strong> - Up to +0.08 based on win percentage differential and recent performance</li>
                <li><strong>3️⃣ Conference Strength</strong> - +0.03 to +0.06 for tier mismatches (e.g., SEC vs MAC = +0.06, SEC vs ACC = +0.03)</li>
                <li><strong>4️⃣ Rest & Depth Analysis</strong> - -0.02 for short rest (Tue/Wed games), +0.04 for late-season depth advantage</li>
                <li><strong>5️⃣ Talent Composite (247 Sports)</strong> - Recruiting-based talent analysis:
                    <ul style="margin-top: 5px; margin-left: 20px;">
                        <li>+0.02 for elite talent gap (>25 ranking difference)</li>
                        <li>+0.01 for moderate talent advantage (>10 ranking difference)</li>
                        <li>+0.01 bonus if team has 5+ five-star recruits (elite upside)</li>
                        <li>-0.01 penalty if team has zero five-star recruits (limited elite talent)</li>
                        <li>Accounts for both overall depth AND elite player distribution</li>
                    </ul>
                </li>
            </ul>
            
            <h4 style="color: #2d3748; margin-top: 15px; font-weight: bold;">📊 Layer 11: Betting Trends Intelligence</h4>
            <ul style="line-height: 1.9;">
                <li><strong>Against The Spread (ATS)</strong> - Historical cover rate analysis from TeamRankings.com:
                    <ul style="margin-top: 5px; margin-left: 20px;">
                        <li>🔥 <strong>HOT (>70%)</strong> - Team consistently covers spreads (bet with confidence!)</li>
                        <li>🥶 <strong>COLD (<40%)</strong> - Team rarely covers spreads (fade them!)</li>
                        <li>Shows exact record (e.g., 7-0-1 = 7 wins, 0 losses, 1 push)</li>
                        <li>+0.02 confidence boost when picking hot ATS team against cold ATS opponent</li>
                    </ul>
                </li>
                <li><strong>Over/Under (O/U) Trends</strong> - Game total tendencies:
                    <ul style="margin-top: 5px; margin-left: 20px;">
                        <li><strong>OVER</strong> (>60%) - Games tend to be high-scoring</li>
                        <li><strong>UNDER</strong> (<40%) - Games tend to be low-scoring</li>
                        <li>Shows team's game history (e.g., 7-2 = 7 overs, 2 unders)</li>
                        <li>Helps inform O/U betting decisions alongside our projections</li>
                    </ul>
                </li>
            </ul>
            
            <h4 style="color: #2d3748; margin-top: 15px; font-weight: bold;">🤖 Layer 12: AI-Powered Game Analysis ⭐ NEW!</h4>
            <ul style="line-height: 1.9;">
                <li><strong>Data-Driven Narratives</strong> - AI analyzes all 11 layers to generate compelling game stories</li>
                <li><strong>Web-Enhanced Intelligence</strong> - For featured games, integrates:
                    <ul style="margin-top: 5px; margin-left: 20px;">
                        <li>🏥 <strong>Injury Reports</strong> - Key player availability and impact</li>
                        <li>🌤️ <strong>Weather Conditions</strong> - Game-day forecast and field conditions</li>
                        <li>📰 <strong>Storylines & Context</strong> - Recent momentum, rivalry history, playoff implications</li>
                    </ul>
                </li>
                <li><strong>High-Confidence Analysis</strong> - Detailed breakdown of why all systems align (top 10 games)</li>
                <li><strong>Edge Play Analysis</strong> - Special focus on contrarian opportunities:
                    <ul style="margin-top: 5px; margin-left: 20px;">
                        <li>🎯 Identifies Vegas line discrepancies (where our models disagree with bookmakers)</li>
                        <li>📊 Shows which 2-of-3 models support the pick (e.g., "Talisman + Sagarin favor Team A")</li>
                        <li>🔥 Highlights ATS performance gaps (hot vs cold teams)</li>
                        <li>💎 Flags talent mismatches that create upside</li>
                    </ul>
                </li>
            </ul>
            
            <h4 style="color: #2d3748; margin-top: 15px; font-weight: bold;">📊 Confidence Scoring (Dual-Layer System)</h4>
            <ul>
                <li><strong>Base Confidence (0.00-1.50):</strong> Pure statistical foundation built from:
                    <ul style="margin-top: 5px; margin-left: 20px;">
                        <li>Spread magnitude (averaged from Talisman + Sagarin, up to 0.25)</li>
                        <li>Power rating differential from LazIndex (up to 0.20)</li>
                        <li>Sagarin win probability (up to 0.20)</li>
                        <li>Model agreement bonus (0.30 if all 3 agree, 0.20 if 2 agree)</li>
                        <li>Guardrail validation (0.15 if Power Rankings Guru confirms)</li>
                        <li>Vegas line agreement (0.05-0.10 based on alignment)</li>
                    </ul>
                </li>
                <li><strong>Enhanced Confidence:</strong> Base + Special Sauce adjustments (typically +0.10 to +0.15, max ~+0.25)</li>
                <li><strong>Transparency:</strong> Both scores displayed with exact special sauce factors and their impact values</li>
            </ul>
            
            <h4 style="color: #2d3748; margin-top: 15px; font-weight: bold;">🎲 Over/Under Analysis</h4>
            <ul>
                <li>Compare our projected total vs Vegas O/U line</li>
                <li>🟢 <strong>Green (High Confidence):</strong> Difference > 3 points</li>
                <li>🟡 <strong>Yellow (Moderate):</strong> Difference ≤ 3 points</li>
                <li>Recommendation based on whether we project higher (OVER) or lower (UNDER) than Vegas</li>
            </ul>
            
            <h4 style="color: #2d3748; margin-top: 15px; font-weight: bold;">🔍 Data Quality</h4>
            <ul>
                <li><strong>Filtering:</strong> Removed FCS vs FBS games, service academies (triple option), low-volume conferences</li>
                <li><strong>Validation:</strong> Cross-reference team names across 6 data sources with fuzzy matching</li>
                <li><strong>Freshness:</strong> All data scraped live at analysis runtime</li>
            </ul>
            
            <h4 style="color: #2d3748; margin-top: 15px; font-weight: bold;">⭐ What Makes a "High Confidence" Pick?</h4>
            <ul>
                <li>✅ All 3 statistical models (Talisman + LazIndex + Sagarin) agree on the winner</li>
                <li>✅ Enhanced confidence score ≥ 0.80 (after special sauce applied)</li>
                <li>✅ Ideally: Guardrail (Power Rankings Guru) validates the consensus</li>
                <li>✅ Typically includes 2+ special sauce factors aligned with the pick</li>
                <li>✅ Spread display shows range from both Talisman and Sagarin (e.g., "by 28.3-33.1 points")</li>
            </ul>
            
            <h4 style="color: #2d3748; margin-top: 15px; font-weight: bold;">🎲 What Makes an "Edge Play"?</h4>
            <ul>
                <li>🎯 Models disagree (2-of-3 consensus instead of 3-of-3)</li>
                <li>💎 Creates contrarian value opportunities where market may be inefficient</li>
                <li>📊 Often features Vegas line discrepancies (our models see something bookmakers don't)</li>
                <li>🔥 Look for ATS trends that support the 2-model consensus</li>
                <li>⚠️ Higher risk than high-confidence picks, but potentially higher reward</li>
                <li>💡 Best edge plays combine: Model split + Hot ATS team + Talent advantage</li>
            </ul>
            
            <h4 style="color: #2d3748; margin-top: 15px; font-weight: bold;">💡 How to Use Betting Trends</h4>
            <ul style="line-height: 1.9;">
                <li><strong>When ALL Systems Align:</strong> Models agree + Vegas agrees + ATS hot 🔥 = LOCK! 🔒</li>
                <li><strong>When Trends Conflict:</strong> Models like a team but ATS cold 🥶 = Might not cover spread</li>
                <li><strong>O/U Insights:</strong> Both teams trending OVER + we project high = Strong OVER bet</li>
                <li><strong>Pattern Recognition:</strong> Hot teams stay hot, cold teams stay cold (use trends wisely!)</li>
            </ul>
            </div>
        </div>
        
        <script>
        function toggleMethodology() {{
            const content = document.getElementById('methodology-content');
            const toggle = document.getElementById('methodology-toggle');
            if (content.style.display === 'none') {{
                content.style.display = 'block';
                toggle.textContent = '▲';
            }} else {{
                content.style.display = 'none';
                toggle.textContent = '▼';
            }}
        }}
        
        function toggleAI(header) {{
            const content = header.nextElementSibling;
            const toggle = header.querySelector('.ai-toggle');
            if (content.style.display === 'none') {{
                content.style.display = 'block';
                toggle.textContent = '▲';
                toggle.style.transform = 'rotate(180deg)';
            }} else {{
                content.style.display = 'none';
                toggle.textContent = '▼';
                toggle.style.transform = 'rotate(0deg)';
            }}
        }}
        </script>

        {picks_html}

        <div class="footer">
            <p>Generated on {generated_time}</p>
            <p>Data from Talisman Red & LazIndex | Analysis by AI-Powered Sports Analytics</p>
            <p><em>For educational purposes only. Past performance does not guarantee future results.</em></p>
        </div>
    </div>
</body>
</html>
"""
    
    def generate_pick_html(self, row, pick_type='high_confidence', ai_analysis=None):
        """Generate HTML for a single game pick with special sauce"""
        card_class = 'high-confidence' if pick_type == 'high_confidence' else 'disagreement'
        pick_class = 'disagreement' if pick_type == 'disagreement' else ''
        
        pick_team = row['home_team'] if row['talisman_pick'] == 'home' else row['away_team']
        
        # Get spreads from both Talisman and Sagarin (both provide actual spreads)
        talisman_spread = abs(row.get('talisman_spread', 0))
        sagarin_spread = abs(row.get('sagarin_spread', 0))
        
        # Format pick display showing range from both models
        if talisman_spread > 0.5 and sagarin_spread > 0.5:
            # Both models provide spreads - show range
            min_spread = min(talisman_spread, sagarin_spread)
            max_spread = max(talisman_spread, sagarin_spread)
            pick_display = f"⭐ PICK: {pick_team} by {min_spread:.1f}-{max_spread:.1f} points"
        elif talisman_spread > 0.5:
            # Only Talisman has a spread
            pick_display = f"⭐ PICK: {pick_team} by {talisman_spread:.1f} points"
        elif sagarin_spread > 0.5:
            # Only Sagarin has a spread
            pick_display = f"⭐ PICK: {pick_team} by {sagarin_spread:.1f} points"
        else:
            # No spread provided
            pick_display = f"⭐ PICK: {pick_team}"
        
        # Get base confidence and boost
        base_conf = row.get('base_confidence', row.get('confidence', 0))
        enhanced_conf = row.get('confidence', 0)
        boost = enhanced_conf - base_conf
        
        # Dual confidence display
        dual_conf_html = f'''
        <div class="dual-confidence">
            <div class="conf-score">
                <div class="conf-label">Base Confidence</div>
                <div class="conf-value base-score">{base_conf:.2f}</div>
                <small style="color: #718096;">Models Only</small>
            </div>
            <div style="font-size: 24px; color: #cbd5e0;">→</div>
            <div class="conf-score">
                <div class="conf-label">Enhanced</div>
                <div class="conf-value enhanced-score">{enhanced_conf:.2f}</div>
                <small style="color: #718096;">With Context</small>
            </div>
        </div>
        '''
        
        # Format special sauce factors
        sauce_html = ''
        if boost > 0.01:
            import ast
            try:
                factors_text = str(row.get('sauce_factors', '[]'))
                if factors_text and factors_text != 'nan' and factors_text != '[]':
                    factors = ast.literal_eval(factors_text)
                    if factors and len(factors) > 0:
                        factors_badges = ''.join([f'<span class="sauce-badge">{factor}</span>' for factor in factors])
                        sauce_html = f'''
                        <div class="sauce-factors">
                            <div class="sauce-title">🌶️ Special Sauce: +{boost:.2f}</div>
                            {factors_badges}
                        </div>
                        '''
            except:
                pass
        
        # Vegas O/U recommendation
        vegas_ou_pick_html = ''
        vegas_ou_content = ''
        if pd.notna(row.get('vegas_total')) and row.get('vegas_total', 0) > 0:
                our_total = row.get('total_points', 0)
                vegas_total = row['vegas_total']
                ou_diff = our_total - vegas_total
                ou_pick = 'OVER' if ou_diff > 0 else 'UNDER'
                ou_color = '#48bb78' if abs(ou_diff) > 3 else '#ecc94b'
                
                # O/U pick label (prominent)
                vegas_ou_pick_html = f'''
                <div class="pick" style="background: {ou_color}; margin-left: 10px;">
                    🎲 O/U: {ou_pick} {vegas_total:.1f}
                </div>
                '''
                
                # O/U content for table cell
                vegas_ou_content = f'''
                    <div style="font-size: 0.9em;">
                        <strong>Vegas:</strong> {vegas_total:.1f}<br>
                        <strong>Our Proj:</strong> {our_total:.1f}<br>
                        <span style="color: {ou_color}; font-weight: bold;">Diff: {ou_diff:+.1f}</span>
                    </div>
                '''
        
        # Talent Composite (247 Sports)
        talent_html = ''
        if pd.notna(row.get('away_talent_rank')) and pd.notna(row.get('home_talent_rank')):
                away_rank = int(row['away_talent_rank'])
                home_rank = int(row['home_talent_rank'])
                away_score = row.get('away_talent_score', 0)
                home_score = row.get('home_talent_score', 0)
                away_five = int(row.get('away_five_stars', 0))
                home_five = int(row.get('home_five_stars', 0))
                away_four = int(row.get('away_four_stars', 0))
                home_four = int(row.get('home_four_stars', 0))
                
                # Determine talent advantage
                rank_diff = abs(away_rank - home_rank)
                if rank_diff > 25:
                    advantage_text = "Elite talent gap"
                    advantage_color = "#f6ad55"
                elif rank_diff > 10:
                    advantage_text = "Moderate advantage"
                    advantage_color = "#68d391"
                else:
                    advantage_text = "Similar talent"
                    advantage_color = "#cbd5e0"
                
                better_team_name = row['away_team'] if away_rank < home_rank else row['home_team']
                better_location = "Away" if away_rank < home_rank else "Home"
                
                # Determine star icons based on five-star count
                away_star_display = "⭐" * min(away_five, 5) if away_five > 0 else "—"
                home_star_display = "⭐" * min(home_five, 5) if home_five > 0 else "—"
                
                talent_html = f'''
                <div class="talent-composite">
                    <div class="talent-header">
                        🎓 <strong>Talent Composite</strong> <span style="font-size: 11px; color: #718096;">(247 Sports)</span>
                    </div>
                    <div class="talent-teams">
                        <div class="talent-team">
                            <div class="team-name">{row['away_team']} <span style="color: #718096; font-weight: normal;">(Away)</span></div>
                            <div class="talent-details">
                                <span class="talent-rank">#{away_rank}</span>
                                <span class="talent-score">{away_score:.1f}</span>
                                <span class="talent-stars">{away_star_display} {away_five}x5★ | {away_four}x4★</span>
                            </div>
                        </div>
                        <div class="talent-vs">VS</div>
                        <div class="talent-team">
                            <div class="team-name">{row['home_team']} <span style="color: #718096; font-weight: normal;">(Home)</span></div>
                            <div class="talent-details">
                                <span class="talent-rank">#{home_rank}</span>
                                <span class="talent-score">{home_score:.1f}</span>
                                <span class="talent-stars">{home_star_display} {home_five}x5★ | {home_four}x4★</span>
                            </div>
                        </div>
                    </div>
                    <div class="talent-advantage" style="background: {advantage_color}20; border-left: 3px solid {advantage_color};">
                        <strong style="color: {advantage_color};">► {advantage_text}</strong> — {better_team_name} ({better_location})
                    </div>
                </div>
                '''
        
        # Betting Trends (ATS and O/U)
        betting_trends_html = ''
        if pd.notna(row.get('away_ats_record')) or pd.notna(row.get('home_ats_record')):
            away_ats_record = row.get('away_ats_record', 'N/A')
            away_ats_pct = row.get('away_ats_pct', 0)
            home_ats_record = row.get('home_ats_record', 'N/A')
            home_ats_pct = row.get('home_ats_pct', 0)
            
            away_ou_record = row.get('away_ou_record', 'N/A')
            away_ou_pct = row.get('away_ou_over_pct', 0)
            home_ou_record = row.get('home_ou_record', 'N/A')
            home_ou_pct = row.get('home_ou_over_pct', 0)
            
            # Determine if ATS is hot (>70%) or cold (<40%)
            away_ats_indicator = ''
            home_ats_indicator = ''
            if away_ats_pct >= 70:
                away_ats_indicator = ' 🔥'
            elif away_ats_pct <= 40:
                away_ats_indicator = ' 🥶'
            if home_ats_pct >= 70:
                home_ats_indicator = ' 🔥'
            elif home_ats_pct <= 40:
                home_ats_indicator = ' 🥶'
            
            # O/U tendency
            away_ou_tendency = 'OVER' if away_ou_pct >= 60 else ('UNDER' if away_ou_pct <= 40 else 'EVEN')
            home_ou_tendency = 'OVER' if home_ou_pct >= 60 else ('UNDER' if home_ou_pct <= 40 else 'EVEN')
            
            betting_trends_html = f'''
            <div class="betting-trends">
                <div class="trends-header">
                    📊 <strong>Betting Trends</strong> <span style="font-size: 11px; color: #718096;">(TeamRankings)</span>
                </div>
                <div class="trends-grid">
                    <div class="trend-team">
                        <div class="trend-label">{row['away_team']} (Away)</div>
                        <div class="trend-data">
                            <span class="trend-badge ats">ATS: {away_ats_record} ({away_ats_pct:.0f}%){away_ats_indicator}</span>
                            <span class="trend-badge ou">O/U: {away_ou_record} ({away_ou_pct:.0f}% {away_ou_tendency})</span>
                        </div>
                    </div>
                    <div class="trend-team">
                        <div class="trend-label">{row['home_team']} (Home)</div>
                        <div class="trend-data">
                            <span class="trend-badge ats">ATS: {home_ats_record} ({home_ats_pct:.0f}%){home_ats_indicator}</span>
                            <span class="trend-badge ou">O/U: {home_ou_record} ({home_ou_pct:.0f}% {home_ou_tendency})</span>
                        </div>
                    </div>
                </div>
            </div>
            '''
        
        disagreement_note = ''
        if pick_type == 'disagreement':
            lazindex_team = row['home_team'] if row['lazindex_pick'] == 'home' else row['away_team']
            disagreement_note = f'''
                <div style="background: #fed7d7; padding: 10px; border-radius: 5px; margin-top: 10px;">
                    <strong>⚠️ Model Disagreement:</strong><br>
                    LazIndex prefers: {lazindex_team} (Power diff: {abs(row['power_diff']):.1f})
                </div>
            '''
        
        html = f'''
        <div class="game-card {card_class}">
            <div class="game-header">
                <div>
                    <div class="matchup">{row['away_team']} @ {row['home_team']}</div>
                    <div class="date">{row['date']}</div>
                </div>
            </div>
            
            {dual_conf_html}
            {sauce_html}
            
            <div style="display: flex; flex-wrap: wrap; align-items: center; gap: 10px; margin: 15px 0;">
                <div class="pick {pick_class}">
                    {pick_display}
                </div>
                {vegas_ou_pick_html}
            </div>
            
                <div class="details">
                    <table style="width: 100%; border-collapse: collapse; margin: 10px 0; box-shadow: 0 1px 3px rgba(0,0,0,0.1);">
                        <thead>
                            <tr style="background: #f7fafc; border-bottom: 2px solid #e2e8f0;">
                                <th style="text-align: left; padding: 10px; font-weight: 600;">Team</th>
                                <th style="text-align: center; padding: 10px; font-weight: 600;">Ranking</th>
                                <th style="text-align: center; padding: 10px; font-weight: 600;">Record</th>
                                <th style="text-align: center; padding: 10px; font-weight: 600;">Power Rating</th>
                                <th style="text-align: center; padding: 10px; font-weight: 600;">Projected Total</th>
                                {f'<th style="text-align: center; padding: 10px; font-weight: 600;">O/U Analysis</th>' if vegas_ou_content else ''}
                            </tr>
                        </thead>
                        <tbody>
                            <tr style="border-bottom: 1px solid #e2e8f0;">
                                <td style="padding: 10px; font-weight: 500;">{row['away_team']}</td>
                                <td style="text-align: center; padding: 10px;">#{row.get('away_lazindex_rank', row.get('away_rank', 'N/A'))}</td>
                                <td style="text-align: center; padding: 10px;">{row['away_record']}</td>
                                <td style="text-align: center; padding: 10px;">{row['away_power']:.1f}</td>
                                <td rowspan="2" style="text-align: center; padding: 10px; vertical-align: middle; font-size: 1.1em; font-weight: 600; background: #f7fafc;">
                                    {row['total_points']:.1f}<br>
                                    <span style="font-size: 0.8em; color: #718096; font-weight: normal;">points</span>
                                </td>
                                {f'<td rowspan="2" style="text-align: center; padding: 10px; vertical-align: middle; background: #f7fafc;">{vegas_ou_content}</td>' if vegas_ou_content else ''}
                            </tr>
                            <tr>
                                <td style="padding: 10px; font-weight: 500;">{row['home_team']}</td>
                                <td style="text-align: center; padding: 10px;">#{row.get('home_lazindex_rank', row.get('home_rank', 'N/A'))}</td>
                                <td style="text-align: center; padding: 10px;">{row['home_record']}</td>
                                <td style="text-align: center; padding: 10px;">{row['home_power']:.1f}</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
                
                {talent_html}
                {betting_trends_html}
                {self._generate_ai_analysis_html(ai_analysis)}
            
            {disagreement_note}
        </div>
        '''
        return html
    
    def _generate_ai_analysis_html(self, ai_analysis):
        """Generate HTML for AI analysis section"""
        if ai_analysis is None:
            return ''
        
        pick_analysis = ai_analysis.get('pick_analysis', '')
        ou_analysis = ai_analysis.get('ou_analysis', '')
        
        # Handle NaN values properly
        if pd.isna(pick_analysis) or str(pick_analysis) == 'nan':
            pick_analysis = ''
        if pd.isna(ou_analysis) or str(ou_analysis) == 'nan':
            ou_analysis = ''
        
        if not pick_analysis and not ou_analysis:
            return ''
        
        return f'''
        <div class="ai-analysis">
            <div class="ai-header" onclick="toggleAI(this)">
                <strong>🤖 AI Game Analysis</strong>
                <span class="ai-toggle">▼</span>
            </div>
            <div class="ai-content" style="display: none;">
                {f'<p class="ai-text">{pick_analysis}</p>' if pick_analysis else ''}
                {f'<p class="ai-text ou-analysis">{ou_analysis}</p>' if ou_analysis else ''}
            </div>
        </div>
        '''
    
    def load_ai_analyses(self):
        """Load AI-generated game analyses"""
        try:
            import os
            if os.path.exists('output/ai_game_analyses.csv'):
                ai_df = pd.read_csv('output/ai_game_analyses.csv')
                print(f"  Loaded {len(ai_df)} AI analyses")
                return ai_df
        except Exception as e:
            print(f"  [INFO] AI analyses not available: {e}")
        return None
    
    def generate_report(self, analysis_df, best_picks_df, disagreements_df):
        """Generate full HTML report"""
        
        # Load AI analyses
        ai_analyses = self.load_ai_analyses()
        
        # Calculate stats
        total_games = len(analysis_df)
        agreement_rate = round(analysis_df['all_three_agree'].sum() / total_games * 100, 1)
        high_confidence = len(best_picks_df) if best_picks_df is not None else 0
        # Disagreements = games where not all 3 agree
        disagreements_count = len(analysis_df[analysis_df['all_three_agree'] == False]) if analysis_df is not None else 0
        
        # Generate picks HTML
        picks_html = f'<h2>🎯 Top 10 High-Confidence Picks</h2>'
        picks_html += f'<p style="color: #4a5568; font-style: italic;">Showing top 10 of {high_confidence} games where all 3 models agree and enhanced confidence ≥ 0.80</p>'
        
        if best_picks_df is not None and len(best_picks_df) > 0:
            for _, row in best_picks_df.head(10).iterrows():
                # Find matching AI analysis
                ai_analysis = None
                if ai_analyses is not None:
                    mask = (ai_analyses['away_team'] == row['away_team']) & (ai_analyses['home_team'] == row['home_team'])
                    if mask.any():
                        ai_analysis = ai_analyses[mask].iloc[0]
                
                picks_html += self.generate_pick_html(row, 'high_confidence', ai_analysis)
            
            # Add expandable section for remaining picks if there are more than 10
            if len(best_picks_df) > 10:
                remaining = len(best_picks_df) - 10
                picks_html += f'''
                <div style="margin: 30px 0; text-align: center;">
                    <button onclick="toggleRemaining()" style="
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        color: white;
                        border: none;
                        padding: 12px 24px;
                        border-radius: 25px;
                        font-size: 14px;
                        font-weight: bold;
                        cursor: pointer;
                        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
                        transition: transform 0.2s;
                    " onmouseover="this.style.transform='scale(1.05)'" onmouseout="this.style.transform='scale(1)'">
                        📊 Show All {remaining} Remaining High Confidence Picks
                    </button>
                </div>
                <div id="remaining-picks" style="display: none;">
                    <h3 style="color: #4a5568; margin-top: 20px;">Additional High Confidence Picks (11-{high_confidence})</h3>
                '''
                for _, row in best_picks_df.iloc[10:].iterrows():
                    # Find matching AI analysis for remaining picks
                    ai_analysis = None
                    if ai_analyses is not None:
                        mask = (ai_analyses['away_team'] == row['away_team']) & (ai_analyses['home_team'] == row['home_team'])
                        if mask.any():
                            ai_analysis = ai_analyses[mask].iloc[0]
                    
                    picks_html += self.generate_pick_html(row, 'high_confidence', ai_analysis)
                picks_html += '</div>'
                
                # Add JavaScript for toggle
                picks_html += '''
                <script>
                function toggleRemaining() {
                    var element = document.getElementById("remaining-picks");
                    var button = event.target;
                    if (element.style.display === "none") {
                        element.style.display = "block";
                        button.innerHTML = "📊 Hide Additional Picks";
                        element.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
                    } else {
                        element.style.display = "none";
                        button.innerHTML = "📊 Show All {remaining} Remaining High Confidence Picks";
                        button.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
                    }
                }
                </script>
                '''.replace('{remaining}', str(remaining))
        else:
            picks_html += '<p>No high-confidence picks this week.</p>'
        
        # Add disagreements section
        picks_html += f'<h2>🎲 Top 5 Edge Plays (Model Disagreements)</h2>'
        picks_html += f'<p style="color: #4a5568; font-style: italic;">Showing top 5 of {disagreements_count} games where models disagree. These may offer value but carry higher risk.</p>'
        
        if disagreements_df is not None and len(disagreements_df) > 0:
            disagreement_subset = analysis_df[analysis_df['all_three_agree'] == False].sort_values('confidence', ascending=False)
            for _, row in disagreement_subset.head(5).iterrows():
                # Find matching AI analysis for edge plays
                ai_analysis = None
                if ai_analyses is not None:
                    mask = (ai_analyses['away_team'] == row['away_team']) & (ai_analyses['home_team'] == row['home_team'])
                    if mask.any():
                        ai_analysis = ai_analyses[mask].iloc[0]
                
                picks_html += self.generate_pick_html(row, 'disagreement', ai_analysis)
        else:
            picks_html += '<p>No significant disagreements this week.</p>'
        
        # Fill template
        html = self.template.format(
            week_date=datetime.now().strftime('%B %d, %Y'),
            total_games=total_games,
            high_confidence=high_confidence,
            agreement_rate=agreement_rate,
            disagreements=disagreements_count,
            picks_html=picks_html,
            generated_time=datetime.now().strftime('%Y-%m-%d %I:%M %p')
        )
        
        return html
    
    def save_report(self, html, filename=None):
        """Save HTML report to file with timestamp"""
        os.makedirs('output', exist_ok=True)
        
        # Generate filename with timestamp if not provided
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'weekly_picks_{timestamp}.html'
        
        filepath = os.path.join('output', filename)
        
        # Also save as latest for convenience
        latest_path = os.path.join('output', 'weekly_picks_latest.html')
        
        # Save timestamped version
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html)
        
        # Save latest version (always overwrite)
        with open(latest_path, 'w', encoding='utf-8') as f:
            f.write(html)
        
        print(f"\n{'='*60}")
        print(f"Report saved to:")
        print(f"  Timestamped: {filepath}")
        print(f"  Latest: {latest_path}")
        print(f"{'='*60}")
        print(f"Open either file in your browser to view the picks!")
        
        return filepath


def main():
    """Generate weekly report"""
    print("="*60)
    print("WEEKLY REPORT GENERATOR")
    print("="*60)
    
    # Load analysis results
    # Load multi-model analysis data (3 models + special sauce)
    analysis = pd.read_csv('output/multi_model_analysis.csv')
    best_picks = pd.read_csv('output/gold_picks.csv')
    disagreements = pd.read_csv('output/multi_model_analysis.csv')
    
    print(f"\nLoaded {len(analysis)} analyzed games")
    print(f"Found {len(best_picks)} high-confidence picks")
    print(f"Found {len(disagreements)} model disagreements")
    
    # Generate report
    generator = WeeklyReportGenerator()
    html = generator.generate_report(analysis, best_picks, disagreements)
    filepath = generator.save_report(html)
    
    print(f"\n[SUCCESS] Weekly picks report generated successfully!")
    print(f"\nNext steps:")
    print(f"1. Open {filepath} in your browser")
    print(f"2. Review the high-confidence picks")
    print(f"3. Consider the edge plays where models disagree")
    print(f"4. Track results over time to refine the system")


if __name__ == "__main__":
    main()

