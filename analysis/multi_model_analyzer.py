"""
Multi-Model Game Analyzer
Compares predictions from 3+ models and identifies high-confidence picks
Enhanced version with 3-way model comparison
"""

import pandas as pd
import numpy as np
from datetime import datetime
import os

class MultiModelAnalyzer:
    def __init__(self):
        self.talisman_predictions = None
        self.lazindex_rankings = None
        self.sagarin_predictions = None
        self.sagarin_rankings = None
        self.guardrail_rankings = None  # Power Rankings Guru or Massey
        self.vegas_odds = None  # Vegas betting lines
        self.talent_composite = None  # 247 Sports talent rankings
        self.ats_trends = None  # Against The Spread trends
        self.ou_trends = None  # Over/Under trends
        self.analysis_results = None
        
    def load_data(self):
        """Load all prediction sources"""
        print("Loading data from all sources...")
        
        # Load filtered predictions
        self.talisman_predictions = pd.read_csv('data/filtered_predictions.csv')
        print(f"  Talisman Red: {len(self.talisman_predictions)} predictions")
        
        # Load rankings
        self.lazindex_rankings = pd.read_csv('data/lazindex_rankings.csv')
        print(f"  LazIndex: {len(self.lazindex_rankings)} team rankings")
        
        # Load Sagarin
        self.sagarin_predictions = pd.read_csv('data/sagarin_predictions.csv')
        self.sagarin_rankings = pd.read_csv('data/sagarin_rankings.csv')
        print(f"  Sagarin: {len(self.sagarin_predictions)} predictions, {len(self.sagarin_rankings)} rankings")
        
        # Load guardrail (Power Rankings Guru or Massey Composite)
        try:
            # Try Power Rankings Guru first
            if os.path.exists('data/power_rankings_guru.csv'):
                self.guardrail_rankings = pd.read_csv('data/power_rankings_guru.csv')
                print(f"  Guardrail: Power Rankings Guru ({len(self.guardrail_rankings)} teams)")
            elif os.path.exists('data/massey_composite_rankings.csv'):
                self.guardrail_rankings = pd.read_csv('data/massey_composite_rankings.csv')
                print(f"  Guardrail: Massey Composite ({len(self.guardrail_rankings)} teams)")
            else:
                print(f"  Guardrail: Not available (optional)")
        except Exception as e:
            print(f"  Guardrail: Failed to load ({str(e)})")
        
        # Load talent composite (247 Sports)
        try:
            if os.path.exists('data/talent_247_composite.csv'):
                self.talent_composite = pd.read_csv('data/talent_247_composite.csv')
                print(f"  Talent Composite: 247 Sports ({len(self.talent_composite)} teams)")
        except Exception as e:
            print(f"  [INFO] Talent data not available: {str(e)}")
        
        # Load betting trends
        try:
            if os.path.exists('data/ats_trends.csv'):
                self.ats_trends = pd.read_csv('data/ats_trends.csv')
                print(f"  ATS Trends: TeamRankings ({len(self.ats_trends)} teams)")
            if os.path.exists('data/ou_trends.csv'):
                self.ou_trends = pd.read_csv('data/ou_trends.csv')
                print(f"  O/U Trends: TeamRankings ({len(self.ou_trends)} teams)")
        except Exception as e:
            print(f"  [INFO] Betting trends not available: {str(e)}")
        
        # Load Vegas odds
        try:
            if os.path.exists('data/vegas_odds.csv'):
                self.vegas_odds = pd.read_csv('data/vegas_odds.csv')
                print(f"  Vegas Odds: {len(self.vegas_odds)} games from The Odds API")
            elif os.path.exists('data/vegas_odds_manual.csv'):
                self.vegas_odds = pd.read_csv('data/vegas_odds_manual.csv')
                print(f"  Vegas Odds: {len(self.vegas_odds)} games (manual entry)")
            else:
                print(f"  Vegas Odds: Not available (optional)")
        except Exception as e:
            print(f"  Vegas Odds: Failed to load ({str(e)})")
        
        return self
    
    def create_team_lookup(self):
        """Create lookup dictionaries for all team data"""
        # LazIndex lookup
        lazindex_lookup = {}
        for _, row in self.lazindex_rankings.iterrows():
            lazindex_lookup[row['school'].lower()] = {
                'rank': row['rank'],
                'rate': row['rate'],
                'power': row['power'],
                'wins': row['wins'],
                'losses': row['losses'],
                'conference': row['conference']
            }
        
        # Sagarin lookup
        sagarin_lookup = {}
        for _, row in self.sagarin_rankings.iterrows():
            sagarin_lookup[row['team'].lower()] = {
                'rank': row['rank'],
                'rating': row['rating'],
                'wins': row['wins'],
                'losses': row['losses']
            }
        
        # Guardrail lookup
        guardrail_lookup = {}
        if self.guardrail_rankings is not None:
            for _, row in self.guardrail_rankings.iterrows():
                guardrail_lookup[row['team'].lower()] = {
                    'rank': row['rank']
                }
        
        # Vegas odds lookup
        vegas_lookup = {}
        if self.vegas_odds is not None:
            for _, row in self.vegas_odds.iterrows():
                # Create key from both teams
                away = str(row['away_team']).lower()
                home = str(row['home_team']).lower()
                game_key = f"{away}@{home}"
                vegas_lookup[game_key] = {
                    'spread': row.get('spread', None),
                    'total': row.get('total', None),
                    'moneyline_home': row.get('moneyline_home', None),
                    'moneyline_away': row.get('moneyline_away', None)
                }
        
        # Talent composite lookup
        talent_lookup = {}
        if self.talent_composite is not None:
            for _, row in self.talent_composite.iterrows():
                talent_lookup[row['team'].lower()] = {
                    'rank': row['rank'],
                    'talent_score': row['talent_score'],
                    'five_stars': row['five_stars'],
                    'four_stars': row['four_stars'],
                    'three_stars': row['three_stars']
                }
        
        # ATS trends lookup
        ats_lookup = {}
        if self.ats_trends is not None:
            for _, row in self.ats_trends.iterrows():
                ats_lookup[row['team'].lower()] = {
                    'ats_record': row['ats_record'],
                    'ats_wins': row['ats_wins'],
                    'ats_losses': row['ats_losses'],
                    'ats_cover_pct': row['ats_cover_pct'],
                    'ats_margin': row['ats_margin']
                }
        
        # O/U trends lookup
        ou_lookup = {}
        if self.ou_trends is not None:
            for _, row in self.ou_trends.iterrows():
                ou_lookup[row['team'].lower()] = {
                    'ou_record': row['ou_record'],
                    'ou_overs': row['ou_overs'],
                    'ou_unders': row['ou_unders'],
                    'ou_over_pct': row['ou_over_pct'],
                    'ou_margin': row['ou_margin']
                }
        
        return lazindex_lookup, sagarin_lookup, guardrail_lookup, vegas_lookup, talent_lookup, ats_lookup, ou_lookup
    
    def fuzzy_match_team(self, team_name, lookup_dict):
        """Try to match team names with fuzzy matching"""
        team_lower = team_name.lower()
        
        # Direct match
        if team_lower in lookup_dict:
            return lookup_dict[team_lower]
        
        # Partial match
        for key in lookup_dict.keys():
            if team_lower in key or key in team_lower:
                return lookup_dict[key]
        
        return None
    
    def match_sagarin_prediction(self, away_team, home_team):
        """Find matching Sagarin prediction for a game"""
        for _, sag in self.sagarin_predictions.iterrows():
            # Check if teams match (either order)
            sag_away = sag['away_team'].lower()
            sag_home = sag['home_team'].lower()
            
            if (away_team.lower() in sag_away or sag_away in away_team.lower()) and \
               (home_team.lower() in sag_home or sag_home in home_team.lower()):
                return sag
        
        return None
    
    def match_vegas_odds(self, away_team, home_team, vegas_lookup):
        """Match Vegas odds for this game"""
        if not vegas_lookup:
            return None
        
        # Try exact match first
        away_lower = away_team.lower()
        home_lower = home_team.lower()
        game_key = f"{away_lower}@{home_lower}"
        
        if game_key in vegas_lookup:
            return vegas_lookup[game_key]
        
        # Try fuzzy matching
        for vkey, vdata in vegas_lookup.items():
            vaway, vhome = vkey.split('@')
            
            # Check if teams match (substring matching)
            away_match = (away_lower in vaway or vaway in away_lower or 
                         away_team.split()[-1].lower() in vaway)
            home_match = (home_lower in vhome or vhome in home_lower or
                         home_team.split()[-1].lower() in vhome)
            
            if away_match and home_match:
                return vdata
        
        return None
    
    def analyze_games(self):
        """Perform 11-layer analysis on all games"""
        lazindex_lookup, sagarin_lookup, guardrail_lookup, vegas_lookup, talent_lookup, ats_lookup, ou_lookup = self.create_team_lookup()
        
        enriched = []
        matches = 0
        
        for _, tal in self.talisman_predictions.iterrows():
            away_team = tal['away_team']
            home_team = tal['home_team']
            
            # Look up team data
            away_laz = self.fuzzy_match_team(away_team, lazindex_lookup)
            home_laz = self.fuzzy_match_team(home_team, lazindex_lookup)
            away_sag = self.fuzzy_match_team(away_team, sagarin_lookup)
            home_sag = self.fuzzy_match_team(home_team, sagarin_lookup)
            away_guard = self.fuzzy_match_team(away_team, guardrail_lookup)
            home_guard = self.fuzzy_match_team(home_team, guardrail_lookup)
            
            # Match Vegas odds
            vegas_data = self.match_vegas_odds(away_team, home_team, vegas_lookup)
            
            # Find Sagarin prediction for this game
            sag_pred = self.match_sagarin_prediction(away_team, home_team)
            
            if not (away_laz and home_laz):
                continue  # Skip if we don't have ranking data
            
            matches += 1
            
            # Talisman prediction
            tal_pick = 'home' if tal['predicted_winner'] == 'HOME' else 'away'
            tal_spread = tal['spread']
            
            # LazIndex prediction (power ratings + home advantage)
            home_advantage = 3.0
            laz_pick = 'home' if (home_laz['power'] + home_advantage) > away_laz['power'] else 'away'
            laz_power_diff = abs(away_laz['power'] - home_laz['power'])
            
            # Sagarin prediction
            sag_pick = None
            sag_spread = None
            sag_win_prob = None
            if sag_pred is not None:
                sag_pick = sag_pred['predicted_winner']
                sag_spread = sag_pred['spread']
                sag_win_prob = sag_pred['win_probability']
            
            # Count model agreement
            models_agreeing = []
            if tal_pick == laz_pick:
                models_agreeing.append('Talisman-LazIndex')
            if sag_pick and tal_pick == sag_pick:
                models_agreeing.append('Talisman-Sagarin')
            if sag_pick and laz_pick == sag_pick:
                models_agreeing.append('LazIndex-Sagarin')
            
            all_three_agree = sag_pick and (tal_pick == laz_pick == sag_pick)
            agreement_count = sum([
                tal_pick == laz_pick,
                sag_pick == tal_pick if sag_pick else False,
                sag_pick == laz_pick if sag_pick else False
            ])
            
            # Guardrail validation - check if guardrail agrees with consensus
            guardrail_validates = False
            if all_three_agree and away_guard and home_guard:
                # Check if guardrail ranking supports the pick
                if tal_pick == 'home' and home_guard['rank'] < away_guard['rank']:
                    guardrail_validates = True
                elif tal_pick == 'away' and away_guard['rank'] < home_guard['rank']:
                    guardrail_validates = True
            
            # Vegas comparison
            vegas_spread = None
            vegas_total = None
            our_vs_vegas_diff = None
            beats_vegas = False
            
            if vegas_data:
                vegas_spread = vegas_data.get('spread')
                vegas_total = vegas_data.get('total')
                
                # Compare our consensus spread vs Vegas
                # Vegas spread is from home team perspective (negative = home favored)
                if vegas_spread and tal_pick:
                    our_spread = abs(tal['spread'])
                    vegas_abs = abs(vegas_spread)
                    
                    # If we picked home, compare magnitudes
                    if tal_pick == 'home':
                        our_vs_vegas_diff = our_spread - vegas_abs
                        beats_vegas = our_spread > vegas_abs  # We're more confident than Vegas
                    else:  # picked away
                        our_vs_vegas_diff = our_spread - vegas_abs
                        beats_vegas = our_spread > vegas_abs
            
            enriched.append({
                'date': tal['date'],
                'away_team': away_team,
                'home_team': home_team,
                
                # Rankings
                'away_laz_rank': away_laz['rank'],
                'home_laz_rank': home_laz['rank'],
                'away_sag_rank': away_sag['rank'] if away_sag else None,
                'home_sag_rank': home_sag['rank'] if home_sag else None,
                
                # Records
                'away_record': f"{away_laz['wins']}-{away_laz['losses']}",
                'home_record': f"{home_laz['wins']}-{home_laz['losses']}",
                
                # Power ratings
                'away_power': away_laz['power'],
                'home_power': home_laz['power'],
                'power_diff': laz_power_diff,
                
                # Talisman
                'talisman_pick': tal_pick,
                'talisman_spread': tal_spread,
                
                # LazIndex
                'lazindex_pick': laz_pick,
                'lazindex_power_diff': laz_power_diff,
                
                # Sagarin
                'sagarin_pick': sag_pick,
                'sagarin_spread': sag_spread,
                'sagarin_win_prob': sag_win_prob,
                
                # Agreement analysis
                'models_agreeing': ','.join(models_agreeing) if models_agreeing else 'None',
                'agreement_count': agreement_count,
                'all_three_agree': all_three_agree,
                'two_agree': agreement_count >= 2,
                'guardrail_validates': guardrail_validates,
                'guardrail_away_rank': away_guard['rank'] if away_guard else None,
                'guardrail_home_rank': home_guard['rank'] if home_guard else None,
                
                # Vegas comparison
                'vegas_spread': vegas_spread,
                'vegas_total': vegas_total,
                'our_vs_vegas_diff': our_vs_vegas_diff,
                'beats_vegas': beats_vegas,
                
                # Win/loss records for momentum calculation
                'away_wins': away_sag['wins'] if away_sag else None,
                'away_losses': away_sag['losses'] if away_sag else None,
                'home_wins': home_sag['wins'] if home_sag else None,
                'home_losses': home_sag['losses'] if home_sag else None,
                
                # Rankings and power for display
                'away_lazindex_rank': away_laz['rank'] if away_laz else None,
                'home_lazindex_rank': home_laz['rank'] if home_laz else None,
                'away_power': away_laz['power'] if away_laz else None,
                'home_power': home_laz['power'] if home_laz else None,
                
                # Talent composite data
                'away_talent_rank': None,
                'home_talent_rank': None,
                'away_talent_score': None,
                'home_talent_score': None,
                'away_five_stars': None,
                'home_five_stars': None,
                'away_four_stars': None,
                'home_four_stars': None,
                'talent_rank_diff': None,
                
                # Additional data
                'total_points': tal['total_points'],
                'away_conference': away_laz['conference'],
                'home_conference': home_laz['conference']
            })
            
            # Add talent data if available
            if talent_lookup:
                away_talent = self.fuzzy_match_team(away_team, talent_lookup)
                home_talent = self.fuzzy_match_team(home_team, talent_lookup)
                
                if away_talent and home_talent:
                    enriched[-1]['away_talent_rank'] = away_talent['rank']
                    enriched[-1]['home_talent_rank'] = home_talent['rank']
                    enriched[-1]['away_talent_score'] = away_talent['talent_score']
                    enriched[-1]['home_talent_score'] = home_talent['talent_score']
                    enriched[-1]['away_five_stars'] = away_talent['five_stars']
                    enriched[-1]['home_five_stars'] = home_talent['five_stars']
                    enriched[-1]['away_four_stars'] = away_talent['four_stars']
                    enriched[-1]['home_four_stars'] = home_talent['four_stars']
                    enriched[-1]['talent_rank_diff'] = abs(away_talent['rank'] - home_talent['rank'])
            
            # Add betting trends if available
            if ats_lookup:
                away_ats = self.fuzzy_match_team(away_team, ats_lookup)
                home_ats = self.fuzzy_match_team(home_team, ats_lookup)
                
                if away_ats:
                    enriched[-1]['away_ats_record'] = away_ats['ats_record']
                    enriched[-1]['away_ats_pct'] = away_ats['ats_cover_pct']
                if home_ats:
                    enriched[-1]['home_ats_record'] = home_ats['ats_record']
                    enriched[-1]['home_ats_pct'] = home_ats['ats_cover_pct']
            
            if ou_lookup:
                away_ou = self.fuzzy_match_team(away_team, ou_lookup)
                home_ou = self.fuzzy_match_team(home_team, ou_lookup)
                
                if away_ou:
                    enriched[-1]['away_ou_record'] = away_ou['ou_record']
                    enriched[-1]['away_ou_over_pct'] = away_ou['ou_over_pct']
                if home_ou:
                    enriched[-1]['home_ou_record'] = home_ou['ou_record']
                    enriched[-1]['home_ou_over_pct'] = home_ou['ou_over_pct']
        
        self.analysis_results = pd.DataFrame(enriched)
        
        if len(self.analysis_results) > 0:
            three_way = self.analysis_results['all_three_agree'].sum()
            two_way = self.analysis_results['two_agree'].sum()
            
            print(f"\nEnriched {matches} games with multi-model data")
            print(f"  All 3 models agree: {three_way} games ({three_way/matches*100:.1f}%)")
            print(f"  2+ models agree: {two_way} games ({two_way/matches*100:.1f}%)")
        
        return self
    
    def calculate_base_confidence(self, row):
        """BASE confidence scoring from models only (no special sauce)"""
        confidence = 0
        
        # Spread component - use average of Talisman and Sagarin (or whichever has data)
        talisman_spread = abs(row.get('talisman_spread', 0)) if pd.notna(row.get('talisman_spread')) else 0
        sagarin_spread = abs(row.get('sagarin_spread', 0)) if pd.notna(row.get('sagarin_spread')) else 0
        
        # Calculate effective spread using both models
        if talisman_spread > 0.5 and sagarin_spread > 0.5:
            spread = (talisman_spread + sagarin_spread) / 2
        elif sagarin_spread > 0.5:
            spread = sagarin_spread
        elif talisman_spread > 0.5:
            spread = talisman_spread
        else:
            spread = 0
        
        if spread > 0:
            confidence += min(spread / 10.0, 1.0) * 0.25
        
        # Power differential (LazIndex)
        if pd.notna(row['power_diff']):
            confidence += min(row['power_diff'] / 20.0, 1.0) * 0.20
        
        # Sagarin win probability
        if pd.notna(row['sagarin_win_prob']):
            confidence += (row['sagarin_win_prob'] - 50) / 50.0 * 0.20
        
        # Model agreement (most important!)
        if row['all_three_agree']:
            confidence += 0.30  # Big bonus for all 3 agreeing
        elif row['agreement_count'] >= 2:
            confidence += 0.20  # Good bonus for 2 agreeing
        
        # Guardrail validation bonus
        if row.get('guardrail_validates', False):
            confidence += 0.15  # Extra bonus when guardrail confirms
        
        # Vegas agreement bonus/penalty
        if pd.notna(row.get('our_vs_vegas_diff')):
            diff = row['our_vs_vegas_diff']
            if abs(diff) < 3:  # Within 3 points of Vegas = agreement
                confidence += 0.10  # Vegas agrees with us
            elif diff > 10:  # We're way more confident than Vegas
                confidence += 0.05  # Potential value bet
        
        return round(confidence, 2)
    
    def apply_special_sauce(self, row, base_confidence):
        """Apply special sauce adjustments to confidence score"""
        enhanced = base_confidence
        sauce_factors = []
        
        # SPECIAL SAUCE #1: Home Field Advantage
        home_boost = 0.0
        if row.get('talisman_pick') == 'home':
            home_boost = 0.08  # Home teams win ~57% in college football
            enhanced += home_boost
            sauce_factors.append(f"Home Field Advantage (+{home_boost:.2f})")
        
        # SPECIAL SAUCE #2: Recent Form / Momentum
        momentum_boost = 0.0
        if row.get('away_wins') is not None and row.get('home_wins') is not None:
            away_total = row.get('away_wins', 0) + row.get('away_losses', 0)
            home_total = row.get('home_wins', 0) + row.get('home_losses', 0)
            
            if away_total > 0 and home_total > 0:
                away_pct = row.get('away_wins', 0) / away_total
                home_pct = row.get('home_wins', 0) / home_total
                
                # If pick aligns with better record, boost confidence
                if row.get('talisman_pick') == 'home' and home_pct > away_pct:
                    momentum_boost = min((home_pct - away_pct) * 0.15, 0.08)
                    enhanced += momentum_boost
                    sauce_factors.append(f"Momentum Advantage (+{momentum_boost:.2f})")
                elif row.get('talisman_pick') == 'away' and away_pct > home_pct:
                    momentum_boost = min((away_pct - home_pct) * 0.15, 0.08)
                    enhanced += momentum_boost
                    sauce_factors.append(f"Momentum Advantage (+{momentum_boost:.2f})")
        
        # SPECIAL SAUCE #3: Conference Strength Adjustment
        conference_boost = 0.0
        away_conf = row.get('away_conference', '')
        home_conf = row.get('home_conference', '')
        
        # Conference strength tiers (based on historical performance)
        elite_conferences = ['SEC', 'Big Ten', 'Big 12']
        strong_conferences = ['ACC', 'Pac-12', 'Big East']
        mid_conferences = ['American', 'Mountain West']
        weak_conferences = ['Conference USA', 'MAC', 'Sun Belt', 'FBS Independents']
        
        def get_conference_tier(conf):
            if conf in elite_conferences:
                return 3
            elif conf in strong_conferences:
                return 2
            elif conf in mid_conferences:
                return 1
            elif conf in weak_conferences:
                return 0
            return 1  # Default to mid-tier
        
        away_tier = get_conference_tier(away_conf)
        home_tier = get_conference_tier(home_conf)
        tier_diff = abs(away_tier - home_tier)
        
        # Boost confidence when pick aligns with conference strength
        if tier_diff >= 2:  # At least 2-tier difference (e.g., SEC vs MAC)
            if row.get('talisman_pick') == 'home' and home_tier > away_tier:
                conference_boost = 0.06  # Strong conference at home vs weak conference
                enhanced += conference_boost
                sauce_factors.append(f"Conference Advantage (+{conference_boost:.2f})")
            elif row.get('talisman_pick') == 'away' and away_tier > home_tier:
                conference_boost = 0.06  # Strong conference away vs weak conference
                enhanced += conference_boost
                sauce_factors.append(f"Conference Advantage (+{conference_boost:.2f})")
        elif tier_diff == 1:  # 1-tier difference
            if row.get('talisman_pick') == 'home' and home_tier > away_tier:
                conference_boost = 0.03
                enhanced += conference_boost
                sauce_factors.append(f"Conference Edge (+{conference_boost:.2f})")
            elif row.get('talisman_pick') == 'away' and away_tier > home_tier:
                conference_boost = 0.03
                enhanced += conference_boost
                sauce_factors.append(f"Conference Edge (+{conference_boost:.2f})")
        
        # SPECIAL SAUCE #4: Rest Days / Bye Week
        rest_boost = 0.0
        game_date = row.get('date', '')
        
        # Parse game date to determine day of week
        if game_date:
            try:
                from datetime import datetime
                # Parse date (format: DD-MMM-YYYY like "05-Nov-2025")
                parsed_date = datetime.strptime(game_date, '%d-%b-%Y')
                day_of_week = parsed_date.strftime('%A')
                
                # Saturday games = standard (most teams play)
                # Tuesday/Wednesday = short rest (tough)
                # Thursday/Friday = medium rest
                
                # Boost confidence for teams playing on standard rest vs short rest
                # This is a proxy for bye weeks and rest advantages
                if day_of_week in ['Tuesday', 'Wednesday']:
                    # Short rest game - slightly reduce confidence
                    rest_boost = -0.02
                    enhanced += rest_boost
                    sauce_factors.append(f"Short Rest ({rest_boost:.2f})")
                elif day_of_week in ['Thursday', 'Friday']:
                    # These can indicate one team coming off bye vs one that isn't
                    # For now, neutral adjustment
                    pass
                
                # Additional boost: If it's late in season (Nov/Dec), 
                # teams with better records likely managed rest better
                month = parsed_date.month
                if month >= 11:  # November or later
                    # Teams still undefeated/high win % in late season = managed rest well
                    if row.get('away_wins') and row.get('home_wins'):
                        away_total = row.get('away_wins', 0) + row.get('away_losses', 0)
                        home_total = row.get('home_wins', 0) + row.get('home_losses', 0)
                        
                        if away_total >= 8 and home_total >= 8:  # Both teams have played enough
                            away_pct = row.get('away_wins', 0) / away_total
                            home_pct = row.get('home_wins', 0) / home_total
                            
                            # Late season, team with much better record = better depth/rest management
                            if row.get('talisman_pick') == 'home' and home_pct >= 0.75 and away_pct <= 0.50:
                                rest_boost += 0.04
                                sauce_factors.append(f"Late Season Depth (+{0.04:.2f})")
                            elif row.get('talisman_pick') == 'away' and away_pct >= 0.75 and home_pct <= 0.50:
                                rest_boost += 0.04
                                sauce_factors.append(f"Late Season Depth (+{0.04:.2f})")
                
                if rest_boost != 0:
                    enhanced = round(enhanced, 2)
                    
            except:
                pass  # Skip rest adjustment if date parsing fails
        
        # SPECIAL SAUCE #5: Talent Composite (247 Sports)
        talent_boost = 0.0
        
        if pd.notna(row.get('talent_rank_diff')) and row.get('talent_rank_diff') is not None:
            away_talent_rank = row.get('away_talent_rank')
            home_talent_rank = row.get('home_talent_rank')
            talent_rank_diff = row.get('talent_rank_diff', 0)
            
            picked_team = row.get('talisman_pick')  # 'home' or 'away'
            
            # Determine which team has better talent (lower rank = better)
            if away_talent_rank and home_talent_rank:
                picked_team_rank = home_talent_rank if picked_team == 'home' else away_talent_rank
                other_team_rank = away_talent_rank if picked_team == 'home' else home_talent_rank
                picked_team_five_stars = row.get('home_five_stars', 0) if picked_team == 'home' else row.get('away_five_stars', 0)
                
                # Only boost if we're picking the more talented team
                if picked_team_rank < other_team_rank:
                    # Rule 1 & 2: Talent rank differential boost
                    if talent_rank_diff > 25:
                        talent_boost += 0.02  # Large talent gap
                        sauce_factors.append(f"Elite Talent Gap (+0.02)")
                    elif talent_rank_diff > 10:
                        talent_boost += 0.01  # Moderate talent gap
                        sauce_factors.append(f"Talent Advantage (+0.01)")
                
                # Rule 3: Bonus for 5+ five-stars on picked team
                if picked_team_five_stars >= 5:
                    talent_boost += 0.01
                    sauce_factors.append(f"Elite 5-Star Talent (+0.01)")
                
                # Rule 4: Penalty if picked team has NO five-stars
                elif picked_team_five_stars == 0:
                    talent_boost -= 0.01
                    sauce_factors.append(f"No Elite Recruits (-0.01)")
                
                enhanced += talent_boost
        
        return round(enhanced, 2), sauce_factors
    
    def calculate_confidence(self, row):
        """Enhanced confidence scoring with special sauce applied (backward compatibility)"""
        base = self.calculate_base_confidence(row)
        enhanced, factors = self.apply_special_sauce(row, base)
        return enhanced
    
    def identify_best_picks(self, min_agreement=3, min_confidence=None):
        """Identify highest confidence picks"""
        if self.analysis_results is None:
            print("Run analyze_games() first!")
            return None
        
        df = self.analysis_results.copy()
        
        # Calculate confidence for all games
        df['confidence'] = df.apply(self.calculate_confidence, axis=1)
        
        # Filter
        if min_agreement == 3:
            df = df[df['all_three_agree'] == True]
        elif min_agreement == 2:
            df = df[df['two_agree'] == True]
        
        if min_confidence:
            df = df[df['confidence'] >= min_confidence]
        
        # Sort by confidence
        df = df.sort_values('confidence', ascending=False)
        
        return df
    
    def generate_summary(self):
        """Generate analysis summary"""
        if self.analysis_results is None:
            return "Run analyze_games() first!"
        
        df = self.analysis_results
        
        # Calculate both base and enhanced confidences
        df['base_confidence'] = df.apply(self.calculate_base_confidence, axis=1)
        df['confidence'] = df.apply(self.calculate_confidence, axis=1)
        
        # Calculate special sauce factors for display
        df['sauce_factors'] = df.apply(
            lambda row: self.apply_special_sauce(row, row['base_confidence'])[1], 
            axis=1
        )
        
        three_way = df['all_three_agree'].sum()
        two_way = df['two_agree'].sum()
        guardrail_validated = df.get('guardrail_validates', pd.Series([False])).sum()
        
        summary = f"""
{'='*60}
MULTI-MODEL GAME ANALYSIS SUMMARY
{'='*60}

Total Games Analyzed: {len(df)}
Models: Talisman Red + LazIndex + Sagarin

Model Agreement:
  All 3 Models Agree: {three_way} games ({three_way/len(df)*100:.1f}%)
  2+ Models Agree: {two_way} games ({two_way/len(df)*100:.1f}%)
  No Agreement: {len(df) - two_way} games

Average Metrics:
  Talisman Spread: {df['talisman_spread'].abs().mean():.2f} points
  LazIndex Power Diff: {df['power_diff'].mean():.2f}
  Sagarin Win Prob: {df['sagarin_win_prob'].mean():.1f}%
  
High Confidence Picks:
  [ULTIMATE] (3/3 + guardrail validates): {guardrail_validated}
  [GOLD] (3/3 agree, high conf): {len(self.identify_best_picks(min_agreement=3, min_confidence=0.8))}
  [VERY GOOD] (3/3 agree): {three_way}
  [GOOD] (2/3 agree): {two_way - three_way}
        """
        
        return summary
    
    def save_results(self, output_dir='output'):
        """Save analysis results"""
        os.makedirs(output_dir, exist_ok=True)
        
        # Calculate confidences
        self.analysis_results['confidence'] = self.analysis_results.apply(self.calculate_confidence, axis=1)
        
        # Save full analysis
        self.analysis_results.to_csv(f'{output_dir}/multi_model_analysis.csv', index=False)
        
        # Save tier lists
        gold_picks = self.identify_best_picks(min_agreement=3, min_confidence=0.8)
        if gold_picks is not None and len(gold_picks) > 0:
            gold_picks.to_csv(f'{output_dir}/gold_picks.csv', index=False)
        
        very_good_picks = self.identify_best_picks(min_agreement=3)
        if very_good_picks is not None and len(very_good_picks) > 0:
            very_good_picks.to_csv(f'{output_dir}/very_good_picks.csv', index=False)
        
        good_picks = self.identify_best_picks(min_agreement=2)
        if good_picks is not None and len(good_picks) > 0:
            good_picks.to_csv(f'{output_dir}/good_picks.csv', index=False)
        
        print(f"\nResults saved to {output_dir}/")


def main():
    """Run multi-model analysis"""
    analyzer = MultiModelAnalyzer()
    
    print("="*60)
    print("MULTI-MODEL GAME ANALYZER")
    print("="*60)
    
    # Load and analyze
    analyzer.load_data()
    analyzer.analyze_games()
    
    # Print summary
    print(analyzer.generate_summary())
    
    # Show top picks by tier
    print("\n" + "="*60)
    print("[GOLD STAR] PICKS (All 3 Models Agree + High Confidence)")
    print("="*60)
    gold = analyzer.identify_best_picks(min_agreement=3, min_confidence=0.8)
    if gold is not None and len(gold) > 0:
        for idx, row in gold.head(10).iterrows():
            pick_team = row['home_team'] if row['talisman_pick'] == 'home' else row['away_team']
            print(f"\n{row['date']}: {row['away_team']} @ {row['home_team']}")
            guardrail_status = " [GUARDRAIL VALIDATES]" if row.get('guardrail_validates', False) else ""
            print(f"  [GOLD] PICK: {pick_team}{guardrail_status}")
            print(f"  Talisman: {row['talisman_pick'].upper()} by {abs(row['talisman_spread']):.1f}")
            print(f"  LazIndex: {row['lazindex_pick'].upper()} (power diff: {row['power_diff']:.1f})")
            print(f"  Sagarin: {row['sagarin_pick'].upper()} by {row['sagarin_spread']:.1f} ({row['sagarin_win_prob']:.0f}% win prob)")
            if row.get('guardrail_validates', False):
                print(f"  Guardrail: Ranks #{row['guardrail_away_rank']:.0f} vs #{row['guardrail_home_rank']:.0f} - CONFIRMS!")
            print(f"  Base Confidence: {row['base_confidence']:.2f} | Enhanced: {row['confidence']:.2f}")
            if row.get('sauce_factors'):
                print(f"  Special Sauce: {', '.join(row['sauce_factors'])}")
    else:
        print("  No gold picks this week (very selective!)")
    
    # Save results
    analyzer.save_results()


if __name__ == "__main__":
    main()

