"""
Sagarin Scraper
Extracts college football ratings and predictions from Jeff Sagarin's ratings
One of the most prestigious and established rating systems (30+ years)
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import warnings
from datetime import datetime
import re

warnings.filterwarnings('ignore')

class SagarinScraper:
    def __init__(self):
        self.ratings_url = "http://sagarin.com/sports/cfsend.htm"
        
    def get_predictions(self):
        """
        Scrape game predictions from Sagarin
        Returns a pandas DataFrame with game predictions
        """
        try:
            print("Fetching Sagarin ratings page...")
            response = requests.get(self.ratings_url, timeout=15, verify=False)
            
            if response.status_code != 200:
                print(f"Failed to access Sagarin: {response.status_code}")
                return None
            
            soup = BeautifulSoup(response.content, 'html.parser')
            text = soup.get_text()
            
            predictions = []
            
            # Find the predictions section (after "SCHEDULE" header)
            lines = text.split('\n')
            in_schedule_section = False
            
            for line in lines:
                # Look for schedule section
                if 'SCHEDULE' in line.upper() and 'WEEK' not in line:
                    in_schedule_section = True
                    continue
                
                if not in_schedule_section:
                    continue
                
                # Parse prediction lines - format:
                # 40    Ohio State            33.06  1927   95%  @ Purdue
                match = re.match(r'\s*\d+\s+(.+?)\s+([\d.]+)\s+\d+\s+(\d+)%\s+(@?)\s*(.+?)(?:\s+|$)', line)
                
                if match:
                    favorite = match.group(1).strip()
                    spread = float(match.group(2))
                    win_prob = int(match.group(3))
                    at_symbol = match.group(4)
                    opponent = match.group(5).strip()
                    
                    # Determine home/away
                    if at_symbol == '@':
                        # Favorite is away
                        away_team = favorite
                        home_team = opponent
                        predicted_winner = 'away'
                    else:
                        # Favorite is home
                        home_team = favorite
                        away_team = opponent
                        predicted_winner = 'home'
                    
                    predictions.append({
                        'away_team': away_team,
                        'home_team': home_team,
                        'predicted_winner': predicted_winner,
                        'spread': spread,
                        'win_probability': win_prob,
                        'favorite': favorite,
                        'source': 'Sagarin',
                        'scraped_at': datetime.now().isoformat()
                    })
            
            df = pd.DataFrame(predictions)
            
            if len(df) > 0:
                print(f"Successfully scraped {len(df)} predictions from Sagarin")
            else:
                print("No predictions found - may need to adjust parser")
                
            return df
            
        except Exception as e:
            print(f"Error scraping Sagarin predictions: {str(e)}")
            import traceback
            traceback.print_exc()
            return None
    
    def get_rankings(self):
        """
        Scrape team rankings from Sagarin
        Returns a pandas DataFrame with team rankings
        """
        try:
            response = requests.get(self.ratings_url, timeout=15, verify=False)
            
            if response.status_code != 200:
                print(f"Failed to access Sagarin rankings: {response.status_code}")
                return None
            
            soup = BeautifulSoup(response.content, 'html.parser')
            text = soup.get_text()
            
            rankings = []
            lines = text.split('\n')
            
            # Look for ranking lines - format:
            # 1  Ohio State           A  =  97.21    8   0   74.41(  22)    1   0
            for line in lines:
                match = re.match(r'\s*(\d+)\s+(.+?)\s+([A-Z])\s+=\s+([\d.]+)\s+(\d+)\s+(\d+)', line)
                
                if match:
                    rank = int(match.group(1))
                    team = match.group(2).strip()
                    rating_class = match.group(3)
                    rating = float(match.group(4))
                    wins = int(match.group(5))
                    losses = int(match.group(6))
                    
                    rankings.append({
                        'rank': rank,
                        'team': team,
                        'rating': rating,
                        'rating_class': rating_class,
                        'wins': wins,
                        'losses': losses,
                        'source': 'Sagarin',
                        'scraped_at': datetime.now().isoformat()
                    })
            
            df = pd.DataFrame(rankings)
            
            if len(df) > 0:
                print(f"Successfully scraped {len(df)} rankings from Sagarin")
            else:
                print("No rankings found")
                
            return df
            
        except Exception as e:
            print(f"Error scraping Sagarin rankings: {str(e)}")
            return None


def main():
    """Test the scraper"""
    scraper = SagarinScraper()
    
    print("="*60)
    print("SAGARIN SCRAPER TEST")
    print("="*60)
    
    # Get predictions
    print("\nFetching predictions...")
    predictions = scraper.get_predictions()
    if predictions is not None and len(predictions) > 0:
        print("\nSample predictions:")
        print(predictions.head(10)[['away_team', 'home_team', 'predicted_winner', 'spread', 'win_probability']])
        predictions.to_csv('data/sagarin_predictions.csv', index=False)
        print(f"\nSaved {len(predictions)} predictions to data/sagarin_predictions.csv")
    
    # Get rankings
    print("\nFetching rankings...")
    rankings = scraper.get_rankings()
    if rankings is not None and len(rankings) > 0:
        print("\nTop 10 teams:")
        print(rankings.head(10)[['rank', 'team', 'rating', 'wins', 'losses']])
        rankings.to_csv('data/sagarin_rankings.csv', index=False)
        print(f"\nSaved {len(rankings)} rankings to data/sagarin_rankings.csv")


if __name__ == "__main__":
    import os
    os.makedirs('data', exist_ok=True)
    main()

