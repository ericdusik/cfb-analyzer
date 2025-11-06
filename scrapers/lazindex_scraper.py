"""
LazIndex Scraper
Extracts college football rankings and predictions from lazindex.com
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import warnings
from datetime import datetime

warnings.filterwarnings('ignore')

class LazIndexScraper:
    def __init__(self):
        self.base_url = "https://www.lazindex.com"
        self.ncaa_url = f"{self.base_url}/ncaa.php"
        self.forecast_url = f"{self.base_url}/forecast.php"
        
    def get_rankings(self):
        """
        Scrape team rankings from LazIndex
        Returns a pandas DataFrame with team rankings
        """
        try:
            response = requests.get(self.ncaa_url, verify=False, timeout=15)
            if response.status_code != 200:
                print(f"Failed to access rankings: {response.status_code}")
                return None
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find the rankings table
            table = soup.find('table', {'id': 'ranks'})
            if not table:
                print("Could not find rankings table")
                return None
            
            # Parse table headers
            headers = []
            thead = table.find('thead')
            if thead:
                for th in thead.find_all('th'):
                    headers.append(th.get_text().strip())
            
            # Parse table rows
            rankings = []
            tbody = table.find('tbody')
            if tbody:
                for row in tbody.find_all('tr'):
                    cols = row.find_all('td')
                    if len(cols) >= 11:  # Ensure we have all columns
                        try:
                            rankings.append({
                                'rank': int(cols[0].get_text().strip()),
                                'school': cols[1].get_text().strip(),
                                'nickname': cols[2].get_text().strip(),
                                'division': cols[3].get_text().strip(),
                                'rate': float(cols[4].get_text().strip()),
                                'wins': int(cols[5].get_text().strip()),
                                'losses': int(cols[6].get_text().strip()),
                                'schedule_strength': float(cols[7].get_text().strip()),
                                'schedule_rank': int(cols[8].get_text().strip()),
                                'power': float(cols[9].get_text().strip()),
                                'conference': cols[10].get_text().strip(),
                                'source': 'LazIndex',
                                'scraped_at': datetime.now().isoformat()
                            })
                        except (ValueError, IndexError) as e:
                            continue
            
            df = pd.DataFrame(rankings)
            
            if len(df) > 0:
                print(f"Successfully scraped {len(df)} rankings from LazIndex")
            else:
                print("No rankings found")
                
            return df
            
        except Exception as e:
            print(f"Error scraping LazIndex rankings: {str(e)}")
            return None
    
    def get_forecasts(self):
        """
        Scrape game forecasts/predictions from LazIndex
        Returns a pandas DataFrame with game predictions
        """
        try:
            response = requests.get(self.forecast_url, verify=False, timeout=15)
            if response.status_code != 200:
                print(f"Failed to access forecasts: {response.status_code}")
                return None
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for forecast tables
            tables = soup.find_all('table')
            
            forecasts = []
            for table in tables:
                rows = table.find_all('tr')
                for row in rows:
                    cols = row.find_all('td')
                    # Try to parse game data
                    if len(cols) >= 3:
                        try:
                            # This structure might vary, adapt as needed
                            text = ' '.join([col.get_text().strip() for col in cols])
                            # You may need to customize this based on actual structure
                            forecasts.append({
                                'raw_text': text,
                                'source': 'LazIndex',
                                'scraped_at': datetime.now().isoformat()
                            })
                        except:
                            continue
            
            df = pd.DataFrame(forecasts)
            
            if len(df) > 0:
                print(f"Successfully scraped {len(df)} forecasts from LazIndex")
            else:
                print("No forecasts found (page structure may need adjustment)")
                
            return df
            
        except Exception as e:
            print(f"Error scraping LazIndex forecasts: {str(e)}")
            return None


def main():
    """Test the scraper"""
    scraper = LazIndexScraper()
    
    print("="*60)
    print("LAZINDEX SCRAPER TEST")
    print("="*60)
    
    # Get rankings
    print("\nFetching rankings...")
    rankings = scraper.get_rankings()
    if rankings is not None and len(rankings) > 0:
        print("\nTop 10 teams:")
        print(rankings.head(10)[['rank', 'school', 'division', 'rate', 'wins', 'losses', 'power']])
        rankings.to_csv('data/lazindex_rankings.csv', index=False)
        print(f"\nSaved {len(rankings)} rankings to data/lazindex_rankings.csv")
    
    # Get forecasts
    print("\nFetching forecasts...")
    forecasts = scraper.get_forecasts()
    if forecasts is not None and len(forecasts) > 0:
        print("\nSample forecasts:")
        print(forecasts.head(5))
        forecasts.to_csv('data/lazindex_forecasts.csv', index=False)
        print(f"\nSaved {len(forecasts)} forecasts to data/lazindex_forecasts.csv")


if __name__ == "__main__":
    import os
    os.makedirs('data', exist_ok=True)
    main()

