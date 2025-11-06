"""
Game Analysis Engine
Compares predictions from multiple models and identifies high-confidence picks
"""

import pandas as pd
import numpy as np
from datetime import datetime
import os

class GameAnalyzer:
    def __init__(self):
        self.predictions = None
        self.rankings = None
        self.analysis_results = None
        
    def load_data(self, predictions_path='data/filtered_predictions.csv', 
                  rankings_path='data/lazindex_rankings.csv'):
        """Load filtered predictions and rankings"""
        self.predictions = pd.read_csv(predictions_path)
        self.rankings = pd.read_csv(rankings_path)
        
        print(f"Loaded {len(self.predictions)} predictions")
        print(f"Loaded {len(self.rankings)} team rankings")
        
        return self
    
    def create_team_lookup(self):
        """Create a lookup dictionary for team rankings"""
        team_lookup = {}
        for _, row in self.rankings.iterrows():
            team_lookup[row['school'].lower()] = {
                'rank': row['rank'],
                'rate': row['rate'],
                'power': row['power'],
                'wins': row['wins'],
                'losses': row['losses'],
                'conference': row['conference']
            }
        return team_lookup
    
    def fuzzy_match_team(self, team_name, team_lookup):
        """Try to match team names that might be slightly different"""
        team_lower = team_name.lower()
        
        # Direct match
        if team_lower in team_lookup:
            return team_lookup[team_lower]
        
        # Try partial matches
        for key in team_lookup.keys():
            if team_lower in key or key in team_lower:
                # Find best match (longest common substring)
                return team_lookup[key]
        
        return None
    
    def enrich_predictions(self):
        """Add ranking data to predictions"""
        team_lookup = self.create_team_lookup()
        
        enriched = []
        matches = 0
        
        for _, pred in self.predictions.iterrows():
            away_team = pred['away_team']
            home_team = pred['home_team']
            
            # Look up team data
            away_data = self.fuzzy_match_team(away_team, team_lookup)
            home_data = self.fuzzy_match_team(home_team, team_lookup)
            
            if away_data and home_data:
                matches += 1
                
                # Calculate additional metrics
                rank_diff = away_data['rank'] - home_data['rank']  # Negative = away ranked higher
                power_diff = away_data['power'] - home_data['power']
                rate_diff = away_data['rate'] - home_data['rate']
                
                # Determine model agreement
                talisman_pick = 'home' if pred['predicted_winner'] == 'HOME' else 'away'
                
                # LazIndex model: higher power rating = better team
                # Adjust for home field advantage (~3 points in power rating)
                home_advantage = 3.0
                lazindex_pick = 'home' if (home_data['power'] + home_advantage) > away_data['power'] else 'away'
                
                models_agree = talisman_pick == lazindex_pick
                
                enriched.append({
                    'date': pred['date'],
                    'away_team': away_team,
                    'home_team': home_team,
                    'away_rank': away_data['rank'],
                    'home_rank': home_data['rank'],
                    'away_power': away_data['power'],
                    'home_power': home_data['power'],
                    'away_record': f"{away_data['wins']}-{away_data['losses']}",
                    'home_record': f"{home_data['wins']}-{home_data['losses']}",
                    'rank_diff': rank_diff,
                    'power_diff': power_diff,
                    'talisman_pick': talisman_pick,
                    'talisman_spread': pred['spread'],
                    'lazindex_pick': lazindex_pick,
                    'lazindex_power_diff': power_diff + home_advantage if lazindex_pick == 'home' else -(power_diff + home_advantage),
                    'models_agree': models_agree,
                    'total_points': pred['total_points'],
                    'away_conference': away_data['conference'],
                    'home_conference': home_data['conference']
                })
        
        self.analysis_results = pd.DataFrame(enriched)
        
        print(f"\nEnriched {matches} games with ranking data")
        print(f"Model agreement rate: {self.analysis_results['models_agree'].sum() / len(self.analysis_results) * 100:.1f}%")
        
        return self
    
    def identify_best_picks(self, min_spread=7.0, require_agreement=True):
        """
        Identify high-confidence picks
        
        Args:
            min_spread: Minimum spread to consider (higher = more confident)
            require_agreement: Only picks where both models agree
        
        Returns:
            DataFrame of best picks
        """
        if self.analysis_results is None:
            print("Run enrich_predictions() first!")
            return None
        
        df = self.analysis_results.copy()
        
        # Filter criteria
        if require_agreement:
            df = df[df['models_agree'] == True]
        
        df = df[abs(df['talisman_spread']) >= min_spread]
        
        # Calculate confidence score
        # Higher when: spread is large, power diff is large, models agree
        df['confidence'] = (
            abs(df['talisman_spread']) / 10.0 * 0.4 +  # Spread component
            abs(df['power_diff']) / 20.0 * 0.4 +  # Power diff component
            (df['models_agree'].astype(int) * 0.2)  # Agreement bonus
        )
        
        # Sort by confidence
        df = df.sort_values('confidence', ascending=False)
        
        return df
    
    def find_disagreements(self, min_disagreement=5.0):
        """
        Find games where models significantly disagree
        These could be interesting "edge" plays
        """
        if self.analysis_results is None:
            print("Run enrich_predictions() first!")
            return None
        
        df = self.analysis_results.copy()
        
        # Find disagreements
        disagreements = df[df['models_agree'] == False]
        
        # Calculate disagreement strength
        disagreements = disagreements.copy()
        disagreements['disagreement_strength'] = abs(disagreements['power_diff'])
        
        # Filter by minimum disagreement
        disagreements = disagreements[disagreements['disagreement_strength'] >= min_disagreement]
        
        # Sort by strength
        disagreements = disagreements.sort_values('disagreement_strength', ascending=False)
        
        return disagreements
    
    def generate_summary(self):
        """Generate analysis summary"""
        if self.analysis_results is None:
            return "Run enrich_predictions() first!"
        
        df = self.analysis_results
        
        summary = f"""
{'='*60}
GAME ANALYSIS SUMMARY
{'='*60}

Total Games Analyzed: {len(df)}
Model Agreement Rate: {df['models_agree'].sum() / len(df) * 100:.1f}%
Games Where Models Agree: {df['models_agree'].sum()}
Games Where Models Disagree: {(~df['models_agree']).sum()}

Talisman Red Picks:
  - Favoring Home: {(df['talisman_pick'] == 'home').sum()}
  - Favoring Away: {(df['talisman_pick'] == 'away').sum()}
  - Average Spread: {df['talisman_spread'].abs().mean():.2f} points

LazIndex Power Ratings:
  - Average Power Difference: {df['power_diff'].abs().mean():.2f}
  - Largest Power Gap: {df['power_diff'].abs().max():.2f}

High Confidence Picks (Spread >= 7, Models Agree): {len(self.identify_best_picks())}
Interesting Disagreements (Models Differ): {len(self.find_disagreements())}
        """
        
        return summary
    
    def save_results(self, output_dir='output'):
        """Save analysis results"""
        os.makedirs(output_dir, exist_ok=True)
        
        # Save full analysis
        self.analysis_results.to_csv(f'{output_dir}/game_analysis.csv', index=False)
        
        # Save best picks
        best_picks = self.identify_best_picks()
        if best_picks is not None and len(best_picks) > 0:
            best_picks.to_csv(f'{output_dir}/best_picks.csv', index=False)
        
        # Save disagreements
        disagreements = self.find_disagreements()
        if disagreements is not None and len(disagreements) > 0:
            disagreements.to_csv(f'{output_dir}/model_disagreements.csv', index=False)
        
        print(f"\nResults saved to {output_dir}/")


def main():
    """Run analysis"""
    analyzer = GameAnalyzer()
    
    print("="*60)
    print("COLLEGE FOOTBALL GAME ANALYZER")
    print("="*60)
    
    # Load and analyze
    analyzer.load_data()
    analyzer.enrich_predictions()
    
    # Print summary
    print(analyzer.generate_summary())
    
    # Show best picks
    print("\n" + "="*60)
    print("TOP 10 HIGH-CONFIDENCE PICKS (Models Agree)")
    print("="*60)
    best_picks = analyzer.identify_best_picks()
    if best_picks is not None and len(best_picks) > 0:
        for idx, row in best_picks.head(10).iterrows():
            pick = row['home_team'] if row['talisman_pick'] == 'home' else row['away_team']
            print(f"\n{row['date']}: {row['away_team']} @ {row['home_team']}")
            print(f"  PICK: {pick} by {abs(row['talisman_spread']):.1f}")
            print(f"  Rankings: Away #{row['away_rank']} vs Home #{row['home_rank']}")
            print(f"  Power Diff: {abs(row['power_diff']):.1f}")
            print(f"  Confidence: {row['confidence']:.2f}")
    
    # Show disagreements
    print("\n" + "="*60)
    print("TOP 5 MODEL DISAGREEMENTS (Potential Edge Plays)")
    print("="*60)
    disagreements = analyzer.find_disagreements()
    if disagreements is not None and len(disagreements) > 0:
        for idx, row in disagreements.head(5).iterrows():
            print(f"\n{row['date']}: {row['away_team']} @ {row['home_team']}")
            print(f"  Talisman: {row['talisman_pick'].upper()} by {abs(row['talisman_spread']):.1f}")
            print(f"  LazIndex: {row['lazindex_pick'].upper()} (Power diff: {abs(row['power_diff']):.1f})")
            print(f"  Rankings: Away #{row['away_rank']} vs Home #{row['home_rank']}")
    
    # Save results
    analyzer.save_results()


if __name__ == "__main__":
    main()

