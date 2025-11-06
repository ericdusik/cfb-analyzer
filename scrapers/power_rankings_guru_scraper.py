"""
Power Rankings Guru Scraper
Aggregates multiple polls as a simpler alternative to Massey Composite
Serves as a guardrail/validation benchmark for our 3 models
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import warnings
from datetime import datetime
import re

warnings.filterwarnings('ignore')

class PowerRankingsGuruScraper:
    def __init__(self):
        self.rankings_url = "https://powerrankingsguru.com/college-football/team-power-rankings.php"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
    def get_rankings(self):
        """
        Scrape aggregated power rankings
        Returns a pandas DataFrame with consensus rankings
        """
        try:
            print("Fetching Power Rankings Guru aggregated rankings...")
            response = requests.get(self.rankings_url, headers=self.headers, 
                                   verify=False, timeout=15)
            
            if response.status_code != 200:
                print(f"Failed to access Power Rankings Guru: {response.status_code}")
                return None
            
            print(f"[SUCCESS] Page accessible ({len(response.content)} bytes)")
            
            # Save for analysis
            with open('power_rankings_guru_page.html', 'w', encoding='utf-8') as f:
                f.write(response.text)
            print("Saved page to: power_rankings_guru_page.html")
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            rankings = []
            
            # This site uses span tags with class 'full-name' for team names
            team_spans = soup.find_all('span', class_='full-name')
            print(f"Found {len(team_spans)} team name spans")
            
            # Each team has a rank associated with its container
            for i, span in enumerate(team_spans):
                try:
                    team_name = span.get_text().strip()
                    
                    if not team_name or len(team_name) < 3:
                        continue
                    
                    # The rank is implicit in the order (1-indexed)
                    rank = i + 1
                    
                    # Try to find record span (sibling)
                    record_span = span.find_next_sibling('span', class_='record')
                    record = record_span.get_text().strip() if record_span else None
                    
                    rankings.append({
                        'rank': rank,
                        'team': team_name,
                        'record': record,
                        'rating': None,  # Not explicitly shown on this page
                        'source': 'Power Rankings Guru',
                        'scraped_at': datetime.now().isoformat()
                    })
                    
                except Exception as e:
                    continue
            
            # Remove duplicates (keep first occurrence)
            if rankings:
                df = pd.DataFrame(rankings)
                df = df.drop_duplicates(subset=['team'], keep='first')
                df = df.sort_values('rank').reset_index(drop=True)
                
                print(f"\n[SUCCESS] Scraped {len(df)} aggregated rankings")
                return df
            else:
                print("\n[WARNING] No rankings found")
                print("Check power_rankings_guru_page.html to see structure")
                return pd.DataFrame()
                
        except Exception as e:
            print(f"\n[ERROR] Scraping failed: {str(e)}")
            import traceback
            traceback.print_exc()
            return None


def main():
    """Test the scraper"""
    print("="*60)
    print("POWER RANKINGS GURU SCRAPER")
    print("="*60)
    print("\nThis aggregates multiple ranking systems as a validation")
    print("benchmark (simpler alternative to Massey Composite)\n")
    
    scraper = PowerRankingsGuruScraper()
    rankings = scraper.get_rankings()
    
    if rankings is not None and len(rankings) > 0:
        print("\nTop 25 teams:")
        print(rankings.head(25)[['rank', 'team', 'rating']])
        
        rankings.to_csv('data/power_rankings_guru.csv', index=False)
        print(f"\nSaved {len(rankings)} rankings to data/power_rankings_guru.csv")
        
        print("\n" + "="*60)
        print("SUCCESS - GUARDRAIL BENCHMARK ACTIVE!")
        print("="*60)
        print("""
Power Rankings Guru aggregates multiple ranking systems.

Use as validation:
- When all 3 models (Talisman + LazIndex + Sagarin) agree
- AND Power Rankings Guru confirms (similar ranking)
- = ULTIMATE GOLD STAR pick (highest confidence)

This serves as a simple consensus check across many systems.
        """)
        
        return True
    else:
        print("\n[INFO] Power Rankings Guru scraping unsuccessful")
        print("System will continue with 3 models (still excellent!)")
        return False


if __name__ == "__main__":
    import os
    os.makedirs('data', exist_ok=True)
    main()

