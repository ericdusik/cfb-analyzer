"""
Game Filtering Logic
Removes noisy games that could skew predictions:
- FCS vs FBS matchups (talent disparity too large)
- Service academies (unique triple-option offense)
- Low-volume conferences (Ivy League, Pioneer League)
"""

import pandas as pd
import re

class GameFilter:
    def __init__(self):
        # Service academies that run unique offenses
        self.service_academies = [
            'Army', 'Navy', 'Air Force'
        ]
        
        # Low-volume conferences with limited data
        self.low_volume_conferences = [
            'Ivy League', 'Pioneer League', 'Ivy', 'Pioneer'
        ]
        
        # Teams that are typically FCS (we'll also use division data when available)
        self.fcs_indicators = [
            'A&M', 'Alabama A&M', 'Alabama St', 'Alcorn St', 'Prairie View',
            'Jackson St', 'Mississippi Valley', 'Arkansas-Pine Bluff',
            'Grambling', 'Southern', 'Texas Southern', 'Bethune-Cookman',
            'Florida A&M', 'Howard', 'Morgan St', 'Norfolk St', 'Delaware St',
            'North Carolina A&T', 'North Carolina Central', 'South Carolina St'
        ]
    
    def is_service_academy(self, team_name):
        """Check if team is a service academy"""
        return any(academy in team_name for academy in self.service_academies)
    
    def is_low_volume_conference(self, conference):
        """Check if conference is low-volume"""
        if pd.isna(conference):
            return False
        return any(conf in str(conference) for conf in self.low_volume_conferences)
    
    def is_likely_fcs(self, team_name):
        """Check if team name suggests FCS (heuristic)"""
        # Look for common FCS school patterns
        patterns = [
            r'\b(St|State)\b.*\b(A&M|Tech|University)\b',
            r'\b(Central|Eastern|Western|Northern|Southern)\b.*\b(State|A&M)\b',
            r'(Grambling|Prairie View|Jackson St|Alcorn)',
        ]
        for pattern in patterns:
            if re.search(pattern, team_name, re.IGNORECASE):
                return True
        return False
    
    def filter_predictions(self, predictions_df, rankings_df=None):
        """
        Filter out noisy games from predictions
        
        Args:
            predictions_df: DataFrame with game predictions
            rankings_df: Optional DataFrame with team rankings (includes division info)
        
        Returns:
            Filtered DataFrame and stats about what was removed
        """
        original_count = len(predictions_df)
        filtered = predictions_df.copy()
        
        removal_reasons = {
            'service_academy': 0,
            'low_volume_conf': 0,
            'fcs_vs_fbs': 0,
            'fcs_game': 0
        }
        
        # Create ranking lookup if available
        team_info = {}
        if rankings_df is not None:
            for _, row in rankings_df.iterrows():
                team_info[row['school'].lower()] = {
                    'division': row.get('division', ''),
                    'conference': row.get('conference', '')
                }
        
        # Filter games
        filtered['keep'] = True
        
        for idx, row in filtered.iterrows():
            away = row['away_team']
            home = row['home_team']
            
            # Check service academies
            if self.is_service_academy(away) or self.is_service_academy(home):
                filtered.at[idx, 'keep'] = False
                removal_reasons['service_academy'] += 1
                continue
            
            # Check with ranking data if available
            if team_info:
                away_info = team_info.get(away.lower(), {})
                home_info = team_info.get(home.lower(), {})
                
                away_div = away_info.get('division', '')
                home_div = home_info.get('division', '')
                
                # Check for FCS vs FBS mismatch
                if ('FCS' in away_div and 'FBS' in home_div) or \
                   ('FBS' in away_div and 'FCS' in home_div):
                    filtered.at[idx, 'keep'] = False
                    removal_reasons['fcs_vs_fbs'] += 1
                    continue
                
                # Remove pure FCS games (both teams FCS)
                if 'FCS' in away_div and 'FCS' in home_div:
                    filtered.at[idx, 'keep'] = False
                    removal_reasons['fcs_game'] += 1
                    continue
                
                # Check conferences
                if self.is_low_volume_conference(away_info.get('conference')) or \
                   self.is_low_volume_conference(home_info.get('conference')):
                    filtered.at[idx, 'keep'] = False
                    removal_reasons['low_volume_conf'] += 1
                    continue
        
        # Apply filter
        filtered_df = filtered[filtered['keep']].drop('keep', axis=1)
        
        stats = {
            'original_count': original_count,
            'filtered_count': len(filtered_df),
            'removed_count': original_count - len(filtered_df),
            'removal_reasons': removal_reasons
        }
        
        return filtered_df, stats


def main():
    """Test the filter"""
    import os
    
    print("="*60)
    print("GAME FILTER TEST")
    print("="*60)
    
    # Load data
    predictions = pd.read_csv('data/talisman_predictions.csv')
    rankings = pd.read_csv('data/lazindex_rankings.csv')
    
    print(f"\nOriginal predictions: {len(predictions)} games")
    print(f"Rankings available: {len(rankings)} teams")
    
    # Apply filter
    filter = GameFilter()
    filtered, stats = filter.filter_predictions(predictions, rankings)
    
    print(f"\n{'='*60}")
    print("FILTERING RESULTS")
    print(f"{'='*60}")
    print(f"Original games: {stats['original_count']}")
    print(f"Filtered games: {stats['filtered_count']}")
    print(f"Removed: {stats['removed_count']} games")
    print(f"\nRemoval breakdown:")
    for reason, count in stats['removal_reasons'].items():
        if count > 0:
            print(f"  - {reason.replace('_', ' ').title()}: {count}")
    
    # Save filtered data
    os.makedirs('data', exist_ok=True)
    filtered.to_csv('data/filtered_predictions.csv', index=False)
    print(f"\nSaved {len(filtered)} filtered predictions to data/filtered_predictions.csv")
    
    # Show sample of filtered games
    print(f"\nSample filtered games:")
    for _, row in filtered.head(5).iterrows():
        print(f"  {row['date']}: {row['away_team']} @ {row['home_team']} - "
              f"{row['predicted_winner']} by {row['spread']:.1f}")


if __name__ == "__main__":
    main()

