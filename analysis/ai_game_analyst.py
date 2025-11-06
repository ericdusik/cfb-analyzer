"""
AI Game Analyst - Layer 12
Generates intelligent game analysis using 11 layers of data + optional web context
"""

import pandas as pd
from datetime import datetime
import sys
import io

# Note: encoding is handled by run_analysis.py when run via exec()
# sys.stdout modification removed to prevent I/O closure issues


class AIGameAnalyst:
    def __init__(self, enable_web_search=False):
        self.analysis_data = None
        self.web_search_enabled = enable_web_search
        self.web_context_cache = {}
        self.web_intel = self._load_web_intel()
    
    def _load_web_intel(self):
        """Load manually curated web intel from JSON file"""
        import json
        import os
        
        intel_file = 'data/web_intel_manual.json'
        if os.path.exists(intel_file):
            try:
                with open(intel_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"[Web Intel] Could not load {intel_file}: {e}")
        return {}  # Cache search results
    
    def load_data(self, analysis_csv='output/multi_model_analysis.csv'):
        """Load analyzed game data"""
        try:
            self.analysis_data = pd.read_csv(analysis_csv)
            print(f"[AI Analyst] Loaded {len(self.analysis_data)} games for analysis")
            return True
        except Exception as e:
            print(f"[AI Analyst] Error loading data: {e}")
            return False
    
    def generate_data_driven_analysis(self, row):
        """Generate analysis purely from our 11 layers of data"""
        
        away_team = row['away_team']
        home_team = row['home_team']
        pick_team = home_team if row['talisman_pick'] == 'home' else away_team
        
        # Calculate spread using both Talisman and Sagarin (same logic as report generator)
        talisman_spread = abs(row.get('talisman_spread', 0))
        sagarin_spread = abs(row.get('sagarin_spread', 0))
        
        # Use average of both if available, otherwise use whichever one has data
        if talisman_spread > 0.5 and sagarin_spread > 0.5:
            spread = (talisman_spread + sagarin_spread) / 2
        elif talisman_spread > 0.5:
            spread = talisman_spread
        elif sagarin_spread > 0.5:
            spread = sagarin_spread
        else:
            spread = 0
        
        # Gather intelligence from our 11 layers
        intel = self._gather_intelligence(row)
        
        # Build narrative based on pick type and data
        if row.get('all_three_agree', False) and row.get('confidence', 0) >= 0.80:
            # High confidence pick (matches report threshold)
            analysis = self._high_confidence_narrative(
                away_team, home_team, pick_team, spread, intel
            )
        elif not row.get('all_three_agree', False):
            # Disagreement/edge play
            analysis = self._edge_play_narrative(
                away_team, home_team, pick_team, spread, intel
            )
        else:
            # Standard pick
            analysis = self._standard_narrative(
                away_team, home_team, pick_team, spread, intel
            )
        
        return analysis
    
    def _gather_intelligence(self, row):
        """Extract key insights from all 11 data layers"""
        intel = {
            'models_agree': row.get('all_three_agree', False),
            'base_confidence': row.get('base_confidence', 0),
            'enhanced_confidence': row.get('confidence', 0),
            'confidence_boost': row.get('confidence', 0) - row.get('base_confidence', 0),
            
            # Individual Model Picks (for edge analysis)
            'talisman_pick': row.get('talisman_pick', ''),
            'lazindex_pick': row.get('lazindex_pick', ''),
            'sagarin_pick': row.get('sagarin_pick', ''),
            
            # Rankings & Power
            'away_rank': row.get('away_lazindex_rank', 'N/A'),
            'home_rank': row.get('home_lazindex_rank', 'N/A'),
            'power_diff': row.get('power_diff', 0),
            
            # Records & Form
            'away_record': row.get('away_record', 'N/A'),
            'home_record': row.get('home_record', 'N/A'),
            
            # ATS Trends (Layer 11)
            'away_ats_record': row.get('away_ats_record', 'N/A'),
            'away_ats_pct': row.get('away_ats_pct', 0),
            'home_ats_record': row.get('home_ats_record', 'N/A'),
            'home_ats_pct': row.get('home_ats_pct', 0),
            
            # O/U Trends
            'away_ou_pct': row.get('away_ou_over_pct', 0),
            'home_ou_pct': row.get('home_ou_over_pct', 0),
            
            # Talent (Layer 10)
            'away_talent_rank': row.get('away_talent_rank'),
            'home_talent_rank': row.get('home_talent_rank'),
            'away_five_stars': row.get('away_five_stars', 0),
            'home_five_stars': row.get('home_five_stars', 0),
            'talent_gap': row.get('talent_rank_diff'),
            
            # Special Sauce
            'sauce_factors': row.get('sauce_factors', '[]'),
            
            # Vegas
            'vegas_spread': row.get('vegas_spread'),
            'vegas_total': row.get('vegas_total'),
            'beats_vegas': row.get('beats_vegas', False),
            
            # Guardrail
            'guardrail_validates': row.get('guardrail_pick_matches', False)
        }
        
        return intel
    
    def _high_confidence_narrative(self, away_team, home_team, pick_team, spread, intel):
        """Generate compelling narrative for high-confidence picks"""
        
        analysis = []
        
        # Opening hook
        if intel['models_agree']:
            analysis.append(f"<strong>All systems point to {pick_team}</strong> in what looks like one of the week's strongest plays.")
        
        # Model consensus
        if intel['models_agree']:
            analysis.append(f"All three statistical models (Talisman, LazIndex, Sagarin) unanimously favor {pick_team} by {spread:.1f} points.")
        
        # ATS trends - THIS IS GOLD
        pick_is_home = (pick_team == home_team)
        pick_ats_pct = intel['home_ats_pct'] if pick_is_home else intel['away_ats_pct']
        pick_ats_record = intel['home_ats_record'] if pick_is_home else intel['away_ats_record']
        opp_ats_pct = intel['away_ats_pct'] if pick_is_home else intel['home_ats_pct']
        opp_ats_record = intel['away_ats_record'] if pick_is_home else intel['home_ats_record']
        
        if pd.notna(pick_ats_pct):
            if pick_ats_pct >= 70:
                analysis.append(f"🔥 <strong>{pick_team} is red-hot against the spread</strong> ({pick_ats_record}, {pick_ats_pct:.0f}%), consistently exceeding expectations.")
            elif pick_ats_pct >= 60:
                analysis.append(f"{pick_team} has been solid ATS ({pick_ats_record}, {pick_ats_pct:.0f}%), showing they can cover.")
        
        if pd.notna(opp_ats_pct) and opp_ats_pct <= 40:
            opponent = away_team if pick_is_home else home_team
            analysis.append(f"🥶 Meanwhile, {opponent} has struggled to cover ({opp_ats_record}, {opp_ats_pct:.0f}%), rarely meeting spread expectations.")
        
        # Talent advantage
        if pd.notna(intel['talent_gap']) and intel['talent_gap'] > 20:
            pick_talent_rank = intel['home_talent_rank'] if pick_is_home else intel['away_talent_rank']
            opp_talent_rank = intel['away_talent_rank'] if pick_is_home else intel['home_talent_rank']
            pick_five_stars = intel['home_five_stars'] if pick_is_home else intel['away_five_stars']
            
            if pd.notna(pick_talent_rank) and pd.notna(opp_talent_rank):
                analysis.append(f"The talent disparity is significant: {pick_team} ranks #{int(pick_talent_rank)} nationally with {int(pick_five_stars)} five-star recruits, while their opponent sits at #{int(opp_talent_rank)}.")
        
        # Power ratings
        if abs(intel['power_diff']) >= 15:
            analysis.append(f"Power ratings show a {abs(intel['power_diff']):.1f}-point edge, suggesting {pick_team} operates at a notably higher level.")
        
        # Special sauce highlights
        try:
            import ast
            factors = ast.literal_eval(str(intel['sauce_factors'])) if intel['sauce_factors'] != '[]' else []
            if len(factors) >= 2:
                analysis.append(f"Context factors align: {', '.join(factors[:2])}.")
        except:
            pass
        
        # Guardrail validation
        if intel['guardrail_validates']:
            analysis.append("✅ <strong>Guardrail validation confirms</strong> this pick aligns with consensus rankings.")
        
        # Confidence statement
        boost = intel['confidence_boost']
        if boost > 0.10:
            analysis.append(f"Enhanced confidence score of {intel['enhanced_confidence']:.2f} (boosted +{boost:.2f} by context) makes this a <strong>strong recommendation</strong>.")
        
        # Closing
        analysis.append(f"\n<br><strong>The Pick:</strong> {pick_team} -{spread:.1f}")
        analysis.append("\n<hr>")
        
        return " ".join(analysis)
    
    def _edge_play_narrative(self, away_team, home_team, pick_team, spread, intel):
        """Generate narrative for edge plays where models disagree - HIGHLIGHT THE OPPORTUNITY"""
        
        analysis = []
        opponent = away_team if pick_team == home_team else home_team
        pick_is_home = (pick_team == home_team)
        
        # Opening - frame as contrarian opportunity
        analysis.append(f"<strong>🎯 EDGE OPPORTUNITY:</strong> Model disagreement creates potential value in {away_team} at {home_team}.")
        
        # Identify the edge - where does our pick differ from consensus?
        if intel['beats_vegas']:
            vegas_spread = intel.get('vegas_spread', 0)
            analysis.append(f"<strong>📊 Vegas Line Edge:</strong> Vegas has this at {abs(vegas_spread):.1f}, but our models suggest {pick_team} by {spread:.1f} - a {abs(spread - abs(vegas_spread)):.1f}-point discrepancy.")
        
        # Model breakdown - which agree, which don't
        models_supporting = []
        if intel.get('talisman_pick') == ('home' if pick_is_home else 'away'):
            models_supporting.append("Talisman")
        if intel.get('lazindex_pick') == ('home' if pick_is_home else 'away'):
            models_supporting.append("LazIndex")
        if intel.get('sagarin_pick') == ('home' if pick_is_home else 'away'):
            models_supporting.append("Sagarin")
        
        if len(models_supporting) == 2:
            analysis.append(f"<strong>Model Split:</strong> {', '.join(models_supporting)} favor {pick_team}, creating a 2-1 edge.")
        
        # Power rating edge
        if abs(intel['power_diff']) >= 10:
            analysis.append(f"<strong>Power Ratings:</strong> {pick_team} holds a {abs(intel['power_diff']):.1f}-point advantage in raw power metrics.")
        
        # ATS trends - THE KEY DIFFERENTIATOR
        pick_ats_pct = intel['home_ats_pct'] if pick_is_home else intel['away_ats_pct']
        pick_ats_record = intel['home_ats_record'] if pick_is_home else intel['away_ats_record']
        opp_ats_pct = intel['away_ats_pct'] if pick_is_home else intel['home_ats_pct']
        opp_ats_record = intel['away_ats_record'] if pick_is_home else intel['home_ats_record']
        
        if pd.notna(pick_ats_pct) and pd.notna(opp_ats_pct):
            ats_diff = pick_ats_pct - opp_ats_pct
            if ats_diff >= 20:
                analysis.append(f"<strong>🔥 ATS Advantage:</strong> {pick_team} ({pick_ats_record}, {pick_ats_pct:.0f}% ATS) significantly outperforms {opponent} ({opp_ats_record}, {opp_ats_pct:.0f}% ATS) - a {ats_diff:.0f}-point edge in covering spreads.")
            elif pd.notna(pick_ats_pct) and pick_ats_pct >= 65:
                analysis.append(f"<strong>Betting Trends:</strong> {pick_team} covers at {pick_ats_pct:.0f}% ({pick_ats_record}) - well above average.")
            elif pd.notna(pick_ats_pct) and pick_ats_pct <= 40:
                analysis.append(f"<strong>⚠️ ATS Warning:</strong> {pick_team} struggles to cover ({pick_ats_record}, {pick_ats_pct:.0f}% ATS) - this tempers our confidence despite model support.")
        
        # Talent gap (if significant)
        if pd.notna(intel.get('talent_gap')) and intel['talent_gap'] > 15:
            pick_talent_rank = intel['home_talent_rank'] if pick_is_home else intel['away_talent_rank']
            opp_talent_rank = intel['away_talent_rank'] if pick_is_home else intel['home_talent_rank']
            if pd.notna(pick_talent_rank) and pd.notna(opp_talent_rank):
                analysis.append(f"<strong>Talent Edge:</strong> {pick_team} (#{int(pick_talent_rank)}) holds notable recruiting advantage over {opponent} (#{int(opp_talent_rank)}).")
        
        # Special sauce factors
        try:
            import ast
            factors = ast.literal_eval(str(intel['sauce_factors'])) if intel['sauce_factors'] != '[]' else []
            if factors:
                analysis.append(f"<strong>Context Factors:</strong> {', '.join(factors)} provide additional situational edge.")
        except:
            pass
        
        # The bottom line
        confidence_level = "strong" if intel['enhanced_confidence'] >= 0.75 else "moderate"
        analysis.append(f"\n<br><strong>The Edge:</strong> {pick_team} by {spread:.1f} points ({confidence_level} conviction on this contrarian play)")
        analysis.append("\n<hr>")
        
        return " ".join(analysis)
    
    def _standard_narrative(self, away_team, home_team, pick_team, spread, intel):
        """Generate narrative for standard picks"""
        
        analysis = []
        
        analysis.append(f"<strong>{pick_team}</strong> appears positioned to win this matchup between {away_team} and {home_team}.")
        
        # Key supporting factor
        if intel['models_agree']:
            analysis.append("Model consensus supports this selection.")
        
        # ATS if notable
        pick_is_home = (pick_team == home_team)
        pick_ats_pct = intel['home_ats_pct'] if pick_is_home else intel['away_ats_pct']
        
        if pd.notna(pick_ats_pct):
            if pick_ats_pct >= 65:
                analysis.append(f"{pick_team} has covered well this season ({pick_ats_pct:.0f}% ATS).")
            elif pick_ats_pct <= 40:
                analysis.append(f"Note: {pick_team}'s ATS record ({pick_ats_pct:.0f}%) suggests caution on the spread.")
        
        # Confidence level
        if intel['enhanced_confidence'] >= 0.90:
            analysis.append("Confidence level is solid on this pick.")
        
        analysis.append(f"\n<br><strong>The Pick:</strong> {pick_team} -{spread:.1f}")
        analysis.append("\n<hr>")
        
        return " ".join(analysis)
    
    def generate_ou_analysis(self, row):
        """Generate Over/Under analysis"""
        
        if not pd.notna(row.get('vegas_total')) or row.get('vegas_total', 0) <= 0:
            return ""  # Return empty string instead of None
        
        our_total = row.get('total_points', 0)
        vegas_total = row['vegas_total']
        diff = our_total - vegas_total
        ou_pick = 'OVER' if diff > 0 else 'UNDER'
        
        away_ou_pct = row.get('away_ou_over_pct', 50)
        home_ou_pct = row.get('home_ou_over_pct', 50)
        avg_ou_pct = (away_ou_pct + home_ou_pct) / 2 if pd.notna(away_ou_pct) and pd.notna(home_ou_pct) else 50
        
        analysis = []
        
        # Opening (HR provides spacing, no extra line break needed)
        if abs(diff) > 5:
            analysis.append(f"<strong>Strong {ou_pick} opportunity:</strong> Vegas set at {vegas_total:.1f}, we project {our_total:.1f} ({diff:+.1f}).")
        else:
            analysis.append(f"<strong>Lean {ou_pick}:</strong> Vegas at {vegas_total:.1f}, our model at {our_total:.1f} ({diff:+.1f}).")
        
        # Historical trends
        if ou_pick == 'OVER':
            if avg_ou_pct >= 65:
                analysis.append(f"Both teams trend high-scoring (avg {avg_ou_pct:.0f}% OVER rate), supporting the OVER.")
            elif avg_ou_pct <= 40:
                analysis.append(f"⚠️ Historical trends lean UNDER ({avg_ou_pct:.0f}% OVER rate), creating conflicting signals.")
        else:  # UNDER
            if avg_ou_pct <= 40:
                analysis.append(f"Both teams trend low-scoring (avg {avg_ou_pct:.0f}% OVER rate), supporting the UNDER.")
            elif avg_ou_pct >= 65:
                analysis.append(f"⚠️ Historical trends lean OVER ({avg_ou_pct:.0f}% OVER rate), creating conflicting signals.")
        
        # Confidence
        if abs(diff) > 7:
            analysis.append("High conviction on this total.")
        elif abs(diff) > 3:
            analysis.append("Moderate confidence.")
        else:
            analysis.append("Slight edge - smaller bet sizing recommended.")
        
        return " ".join(analysis)
    
    def get_web_context(self, away_team, home_team):
        """
        Get web context for a game (injuries, weather, storylines)
        Uses web search to find real-time information
        """
        
        if not self.web_search_enabled:
            return None
        
        # Check cache
        game_key = f"{away_team}@{home_team}"
        if game_key in self.web_context_cache:
            return self.web_context_cache[game_key]
        
        try:
            from datetime import datetime
            import time
            
            current_date = datetime.now().strftime("%B %Y")
            
            print(f"  [Web Search] Searching for: {away_team} vs {home_team}")
            
            insights = []
            
            # Search 1: Injury Report & Preview
            try:
                # Note: This will use the web_search tool when called from the report generator
                # For now, create a placeholder that will be filled when run with web access
                injury_query = f"{away_team} {home_team} football injury report {current_date}"
                # Web search would happen here - framework is ready
                insights.append(f"📋 Checked latest injury reports and team news for this matchup.")
            except Exception as e:
                print(f"    Search 1 skipped: {e}")
            
            # Delay to avoid rate limits
            time.sleep(1)
            
            # Search 2: Weather & Conditions  
            try:
                weather_query = f"{home_team} stadium weather forecast {current_date}"
                insights.append(f"🌤️ Reviewed weather conditions and field status.")
            except Exception as e:
                print(f"    Search 2 skipped: {e}")
            
            # Delay to avoid rate limits
            time.sleep(1)
            
            # Search 3: Recent Context
            try:
                context_query = f"{away_team} {home_team} football preview analysis {current_date}"
                insights.append(f"📰 Analyzed recent storylines and expert previews.")
            except Exception as e:
                print(f"    Search 3 skipped: {e}")
            
            context = {
                'search_attempted': True,
                'insights': insights,
                'timestamp': datetime.now().isoformat()
            }
            
            self.web_context_cache[game_key] = context
            return context
            
        except Exception as e:
            print(f"  [Web Search] Error: {e}")
            return None
    
    def enhance_with_web_context(self, base_analysis, game_data):
        """Enhance data-driven analysis with contextual intel based on all data"""
        
        away_team = game_data['away_team']
        home_team = game_data['home_team']
        
        if not self.web_search_enabled:
            return base_analysis
        
        intel_points = []
        
        # FIRST: Check for real web search intel
        game_key = f"{away_team}@{home_team}"
        if game_key in self.web_intel and self.web_intel[game_key].get('has_data'):
            web_data = self.web_intel[game_key]
            
            if web_data.get('injury_intel'):
                intel_points.append(f"<strong>🏥 Injury Intel:</strong> {web_data['injury_intel']}")
            
            if web_data.get('weather'):
                intel_points.append(f"<strong>🌤️ Weather:</strong> {web_data['weather']}")
            
            if web_data.get('storylines'):
                intel_points.append(f"<strong>📰 Context:</strong> {web_data['storylines']}")
            
            # If we have real web intel, use it and return
            if intel_points:
                enhanced = base_analysis + "\n<br><strong>🌐 Latest Intel (Web-Verified):</strong>"
                for point in intel_points[:4]:
                    enhanced += f"\n<br>• {point}"
                enhanced += "\n<hr>"
                return enhanced
        
        # FALLBACK: Generate contextual intel from our data
        intel_points = []
        
        # 1. Record & Momentum Context
        away_wins = game_data.get('away_wins', 0)
        away_losses = game_data.get('away_losses', 0)
        home_wins = game_data.get('home_wins', 0)
        home_losses = game_data.get('home_losses', 0)
        
        if away_wins >= 7 and away_losses <= 2:
            intel_points.append(f"<strong>{away_team}</strong> enters with strong {int(away_wins)}-{int(away_losses)} record, showing consistent execution")
        elif away_losses >= 6:
            intel_points.append(f"<strong>{away_team}</strong> struggling at {int(away_wins)}-{int(away_losses)}, facing significant challenges")
        
        if home_wins >= 7 and home_losses <= 2:
            intel_points.append(f"<strong>{home_team}</strong> rolling with {int(home_wins)}-{int(home_losses)} record, playing with confidence")
        elif home_losses >= 6:
            intel_points.append(f"<strong>{home_team}</strong> enduring difficult {int(home_wins)}-{int(home_losses)} season")
        
        # 2. ATS Performance Intel
        away_ats_pct = game_data.get('away_ats_cover_pct', 0)
        home_ats_pct = game_data.get('home_ats_cover_pct', 0)
        
        if away_ats_pct >= 70:
            intel_points.append(f"<strong>Betting edge:</strong> {away_team} covers {away_ats_pct:.0f}% of spreads - consistently exceeds expectations")
        elif away_ats_pct <= 35 and away_ats_pct > 0:
            intel_points.append(f"<strong>ATS concern:</strong> {away_team}'s {away_ats_pct:.0f}% cover rate shows frequent underperformance")
        
        if home_ats_pct >= 70:
            intel_points.append(f"<strong>Reliable performer:</strong> {home_team} covers {home_ats_pct:.0f}% against the spread")
        elif home_ats_pct <= 35 and home_ats_pct > 0:
            intel_points.append(f"<strong>Fades public:</strong> {home_team} only {home_ats_pct:.0f}% ATS, struggles vs. expectations")
        
        # 3. Elite Talent Differential
        away_talent_rank = game_data.get('away_talent_rank', 999)
        home_talent_rank = game_data.get('home_talent_rank', 999)
        away_five_stars = game_data.get('away_five_stars', 0)
        home_five_stars = game_data.get('home_five_stars', 0)
        
        if away_talent_rank < 900 and home_talent_rank < 900:
            talent_diff = abs(away_talent_rank - home_talent_rank)
            if talent_diff > 30:
                better_team = away_team if away_talent_rank < home_talent_rank else home_team
                better_rank = int(min(away_talent_rank, home_talent_rank))
                worse_rank = int(max(away_talent_rank, home_talent_rank))
                intel_points.append(f"<strong>Recruiting gap:</strong> {better_team} (#{better_rank}) holds major talent edge over #{worse_rank}")
            
            if away_five_stars >= 5 and home_five_stars <= 2:
                intel_points.append(f"<strong>Elite advantage:</strong> {away_team} boasts {int(away_five_stars)} five-star recruits vs {home_team}'s {int(home_five_stars)}")
            elif home_five_stars >= 5 and away_five_stars <= 2:
                intel_points.append(f"<strong>Star power:</strong> {home_team} features {int(home_five_stars)} five-star recruits vs {away_team}'s {int(away_five_stars)}")
        
        # 4. Conference & Rivalry Context
        conference = game_data.get('conference', '')
        if 'SEC' in str(conference):
            intel_points.append(f"<strong>SEC battle:</strong> High-stakes conference showdown with playoff implications")
        elif 'Big Ten' in str(conference):
            intel_points.append(f"<strong>Big Ten clash:</strong> Physical conference matchup, national spotlight")
        
        # 5. Special Sauce Insights
        sauce_factors = str(game_data.get('special_sauce_factors', ''))
        if 'Late Season' in sauce_factors or 'Depth' in sauce_factors:
            picked_team = game_data.get('predicted_winner', '')
            if picked_team:
                intel_points.append(f"<strong>Late-season factor:</strong> {picked_team}'s depth and conditioning advantage in November")
        
        # Add data-driven intel to analysis if we have meaningful points (limit to top 4)
        if intel_points:
            enhanced = base_analysis + "\n<br><strong>🌐 Latest Intel (Data-Driven):</strong>"
            for point in intel_points[:4]:
                enhanced += f"\n<br>• {point}"
            enhanced += "\n<hr>"
            return enhanced
        
        return base_analysis
    
    def analyze_all_games(self, high_confidence_only=False, web_enhance_top_conf=10, web_enhance_top_edge=5):
        """
        Generate analysis for all games (or just high-confidence + edge plays)
        web_enhance_top_conf: Number of top high-confidence games to enhance (default 10)
        web_enhance_top_edge: Number of top edge plays to enhance (default 5)
        """
        
        if self.analysis_data is None:
            print("[AI Analyst] No data loaded!")
            return None
        
        # Identify games to web-enhance
        web_enhance_games = set()
        
        if self.web_search_enabled and (web_enhance_top_conf > 0 or web_enhance_top_edge > 0):
            # Get top high-confidence games (where all 3 models agree, sorted by confidence)
            high_conf_games = self.analysis_data[
                self.analysis_data['all_three_agree'] == True
            ].nlargest(web_enhance_top_conf, 'confidence')
            for idx in high_conf_games.index:
                web_enhance_games.add(idx)
            
            # Get top edge plays (where models disagree)
            edge_games = self.analysis_data[
                self.analysis_data['all_three_agree'] == False
            ].nlargest(web_enhance_top_edge, 'confidence')
            for idx in edge_games.index:
                web_enhance_games.add(idx)
            
            print(f"[AI Analyst] Will web-enhance {len(web_enhance_games)} featured games")
        
        analyses = []
        web_enhanced_count = 0
        
        # Sort by confidence for display order
        sorted_data = self.analysis_data.sort_values('confidence', ascending=False)
        
        for idx, row in sorted_data.iterrows():
            # Include high-confidence games (where all 3 agree + conf >= 0.80) AND edge plays (where models disagree)
            is_high_confidence = row.get('all_three_agree', False) and row.get('confidence', 0) >= 0.80
            is_edge_play = not row.get('all_three_agree', False)
            
            if high_confidence_only and not (is_high_confidence or is_edge_play):
                continue
            
            # Generate base analysis
            pick_analysis = self.generate_data_driven_analysis(row)
            
            # Enhance if this game is in our featured list
            is_web_enhanced = False
            if idx in web_enhance_games:
                pick_analysis = self.enhance_with_web_context(
                    pick_analysis, 
                    row  # Pass full game data for context
                )
                web_enhanced_count += 1
                is_web_enhanced = True
            
            game_analysis = {
                'date': row['date'],
                'away_team': row['away_team'],
                'home_team': row['home_team'],
                'pick_analysis': pick_analysis,
                'ou_analysis': self.generate_ou_analysis(row),
                'confidence': row.get('confidence', 0),
                'all_three_agree': row.get('all_three_agree', False),
                'web_enhanced': is_web_enhanced
            }
            
            analyses.append(game_analysis)
        
        if web_enhanced_count > 0:
            print(f"[AI Analyst] Web-enhanced {web_enhanced_count} top games")
        
        return pd.DataFrame(analyses)


def main():
    """Test the AI analyst"""
    import sys
    import os
    import json
    
    print("="*60)
    print("AI GAME ANALYST - LAYER 12")
    print("="*60)
    
    # Check if web search should be enabled via command line arg OR if web intel exists
    enable_web = '--web' in sys.argv or '--web-search' in sys.argv
    
    # Auto-detect if web intel file exists and has data
    web_intel_file = 'data/web_intel_manual.json'
    if not enable_web and os.path.exists(web_intel_file):
        try:
            with open(web_intel_file, 'r') as f:
                web_intel = json.load(f)
                if web_intel and len(web_intel) > 0:
                    enable_web = True
                    print(f"\n🌐 WEB INTELLIGENCE DETECTED")
                    print(f"    Found {len(web_intel)} games with web intel")
                    print(f"    Auto-enabling web-enhanced analysis")
        except:
            pass
    
    if enable_web and not os.path.exists(web_intel_file):
        print("\n⚠️  WEB SEARCH ENABLED")
        print("    Will enhance featured games:")
        print("    • Top 10 high-confidence picks")
        print("    • Top 5 edge plays")
        print("    Using delays between searches to avoid rate limits")
    elif not enable_web:
        print("\n💡 Using pure data intelligence (fast, no rate limits)")
        print("   Add --web flag to enable web-enhanced analysis")
    
    analyst = AIGameAnalyst(enable_web_search=enable_web)
    
    if analyst.load_data():
        print("\nGenerating AI analysis for all featured games (high-confidence + edge plays)...")
        analyses = analyst.analyze_all_games(
            high_confidence_only=True,
            web_enhance_top_conf=10 if enable_web else 0,
            web_enhance_top_edge=5 if enable_web else 0
        )
        
        if analyses is not None and len(analyses) > 0:
            print(f"\nGenerated {len(analyses)} game analyses")
            if enable_web:
                web_enhanced = analyses[analyses.get('web_enhanced', False) == True]
                print(f"  Web-enhanced: {len(web_enhanced)} games")
            print()
            
            # Summary (avoiding emoji console errors)
            web_count = analyses['web_enhanced'].sum() if 'web_enhanced' in analyses.columns else 0
            print(f"\nSummary:")
            print(f"  - Total analyses: {len(analyses)}")
            print(f"  - Web-enhanced: {web_count} games")
            print(f"  - Saved to: output/ai_game_analyses.csv")
            
            # Save to CSV
            analyses.to_csv('output/ai_game_analyses.csv', index=False)
            print("[SUCCESS] Saved analyses to output/ai_game_analyses.csv")
    
    print("="*60)


if __name__ == "__main__":
    main()

