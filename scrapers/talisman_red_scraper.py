"""
Talisman Red Scraper
Extracts college football predictions from talismanred.com
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import warnings
from datetime import datetime
import re

warnings.filterwarnings('ignore')

class TalismanRedScraper:
    def __init__(self):
        self.base_url = "https://talismanred.com/ratings/cf/"
        self.predictions_url = f"{self.base_url}predictions.shtml"
        self.rankings_url = f"{self.base_url}"
        
    def get_predictions(self):
        """
        Scrape game predictions from Talisman Red
        Returns a pandas DataFrame with game predictions
        """
        try:
            response = requests.get(self.predictions_url, verify=False, timeout=15)
            if response.status_code != 200:
                print(f"Failed to access predictions: {response.status_code}")
                return None
            
            soup = BeautifulSoup(response.content, 'html.parser')
            pre_tag = soup.find('pre')
            
            if not pre_tag:
                print("Could not find predictions data")
                return None
            
            # Parse the text data
            lines = pre_tag.get_text().split('\n')
            
            predictions = []
            for line in lines:
                # Skip header lines and empty lines
                if not line.strip() or 'Date' in line or '---' in line or 'Away Team' in line:
                    continue
                
                try:
                    # Use regex to split on 2+ spaces (column separator in fixed-width format)
                    columns = re.split(r'\s{2,}', line.strip())
                    
                    # Expected format: Date, Away Team, Home Team, Total, Prediction
                    if len(columns) < 5:
                        continue
                    
                    date = columns[0]
                    away_team = columns[1].strip()
                    home_team = columns[2].strip()
                    
                    # Parse total
                    try:
                        total = float(columns[3])
                    except:
                        continue
                    
                    # Parse prediction (e.g., "HOME by 17.17" or "AWAY by 6.84")
                    prediction_parts = columns[4].split()
                    predicted_winner = prediction_parts[0] if len(prediction_parts) > 0 else 'HOME'
                    spread = float(prediction_parts[2]) if len(prediction_parts) > 2 else 0
                    
                    predictions.append({
                        'date': date,
                        'away_team': away_team,
                        'home_team': home_team,
                        'total_points': total,
                        'predicted_winner': predicted_winner,
                        'spread': spread,
                        'source': 'Talisman Red',
                        'scraped_at': datetime.now().isoformat()
                    })
                except Exception as e:
                    # Skip lines that don't parse correctly
                    continue
            
            df = pd.DataFrame(predictions)
            
            if len(df) > 0:
                print(f"Successfully scraped {len(df)} predictions from Talisman Red")
            else:
                print("No predictions found")
                
            return df
            
        except Exception as e:
            print(f"Error scraping Talisman Red: {str(e)}")
            return None
    
    def get_rankings(self):
        """
        Scrape team rankings from Talisman Red
        Returns a pandas DataFrame with team rankings
        """
        try:
            response = requests.get(self.rankings_url, verify=False, timeout=15)
            if response.status_code != 200:
                print(f"Failed to access rankings: {response.status_code}")
                return None
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find the rankings table in the PRE tag
            pre_tags = soup.find_all('pre')
            
            rankings = []
            for pre_tag in pre_tags:
                text = pre_tag.get_text()
                lines = text.split('\n')
                
                for line in lines:
                    # Look for ranking lines (start with number followed by team name)
                    match = re.match(r'^\s*(\d+)\s+(.+?)\s+(\d+)\s+(\d+)\s+(\d+\.\d+)\s+(\d+\.\d+)', line)
                    if match:
                        rankings.append({
                            'rank': int(match.group(1)),
                            'team': match.group(2).strip(),
                            'wins': int(match.group(3)),
                            'losses': int(match.group(4)),
                            'rating': float(match.group(5)),
                            'points': float(match.group(6)),
                            'source': 'Talisman Red',
                            'scraped_at': datetime.now().isoformat()
                        })
            
            df = pd.DataFrame(rankings)
            
            if len(df) > 0:
                print(f"Successfully scraped {len(df)} rankings from Talisman Red")
            else:
                print("No rankings found")
                
            return df
            
        except Exception as e:
            print(f"Error scraping Talisman Red rankings: {str(e)}")
            return None


def main():
    """Test the scraper"""
    scraper = TalismanRedScraper()
    
    print("="*60)
    print("TALISMAN RED SCRAPER TEST")
    print("="*60)
    
    # Get predictions
    print("\nFetching predictions...")
    predictions = scraper.get_predictions()
    if predictions is not None and len(predictions) > 0:
        print("\nSample predictions:")
        print(predictions.head(10))
        predictions.to_csv('data/talisman_predictions.csv', index=False)
        print(f"\nSaved {len(predictions)} predictions to data/talisman_predictions.csv")
    
    # Get rankings
    print("\nFetching rankings...")
    rankings = scraper.get_rankings()
    if rankings is not None and len(rankings) > 0:
        print("\nTop 10 teams:")
        print(rankings.head(10))
        rankings.to_csv('data/talisman_rankings.csv', index=False)
        print(f"\nSaved {len(rankings)} rankings to data/talisman_rankings.csv")


if __name__ == "__main__":
    import os
    os.makedirs('data', exist_ok=True)
    main()

