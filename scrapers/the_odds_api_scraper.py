"""
The Odds API Scraper
Clean, reliable Vegas odds from The Odds API
Free tier: 500 requests/month

Sign up at: https://the-odds-api.com
Get your API key and add it below or as environment variable
"""

import requests
import pandas as pd
from datetime import datetime
import os
import warnings

warnings.filterwarnings('ignore', message='Unverified HTTPS request')

class TheOddsAPIScraper:
    def __init__(self, api_key=None):
        # Get API key from parameter, environment, or .env file
        self.api_key = api_key or os.environ.get('ODDS_API_KEY') or self._load_from_env_file()
        
        if not self.api_key:
            print("="*60)
            print("THE ODDS API - SETUP REQUIRED")
            print("="*60)
            print("\n1. Sign up for free at: https://the-odds-api.com")
            print("2. Get your API key from the dashboard")
            print("3. Either:")
            print("   - Set environment variable: set ODDS_API_KEY=your_key_here")
            print("   - Or pass it when creating scraper: TheOddsAPIScraper('your_key')")
            print("\nFree tier includes:")
            print("  - 500 requests/month")
            print("  - Multiple sportsbooks")
            print("  - Real-time odds")
            print("  - Clean JSON format")
            return
        
        self.base_url = "https://api.the-odds-api.com/v4"
        self.sport = "americanfootball_ncaaf"  # College football
    
    def _load_from_env_file(self):
        """Load API key from config.ini or .env file"""
        # Try config.ini first
        config_file = 'config.ini'
        if os.path.exists(config_file):
            try:
                import configparser
                config = configparser.ConfigParser()
                config.read(config_file)
                if 'odds_api' in config and 'api_key' in config['odds_api']:
                    return config['odds_api']['api_key'].strip()
            except:
                pass
        
        # Try .env as fallback
        env_file = '.env'
        if os.path.exists(env_file):
            try:
                with open(env_file, 'r') as f:
                    for line in f:
                        if line.startswith('ODDS_API_KEY='):
                            return line.split('=', 1)[1].strip()
            except:
                pass
        return None
        
    def check_quota(self):
        """Check remaining API requests"""
        if not self.api_key:
            return None
        
        try:
            # The API returns quota info in response headers
            response = requests.get(
                f"{self.base_url}/sports",
                params={'apiKey': self.api_key},
                verify=False
            )
            
            if response.status_code == 200:
                remaining = response.headers.get('x-requests-remaining', 'Unknown')
                used = response.headers.get('x-requests-used', 'Unknown')
                print(f"API Quota: {remaining} requests remaining (Used: {used})")
                return {'remaining': remaining, 'used': used}
            else:
                print(f"Error checking quota: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"Error: {str(e)}")
            return None
    
    def get_odds(self, markets='h2h,spreads,totals'):
        """
        Get betting odds for college football
        
        Args:
            markets: Comma-separated list of markets to get
                    - h2h: Moneyline (head to head)
                    - spreads: Point spreads
                    - totals: Over/under
        
        Returns:
            DataFrame with odds from multiple sportsbooks
        """
        if not self.api_key:
            print("\n[ERROR] No API key provided")
            return None
        
        try:
            print(f"Fetching odds from The Odds API...")
            
            response = requests.get(
                f"{self.base_url}/sports/{self.sport}/odds",
                params={
                    'apiKey': self.api_key,
                    'regions': 'us',  # US sportsbooks
                    'markets': markets,
                    'oddsFormat': 'american',  # American odds format (+150, -110)
                },
                verify=False  # Bypass SSL certificate verification
            )
            
            if response.status_code != 200:
                print(f"[ERROR] API returned {response.status_code}")
                if response.status_code == 401:
                    print("Invalid API key - check your key at https://the-odds-api.com")
                elif response.status_code == 429:
                    print("Rate limit exceeded - you've used your monthly quota")
                else:
                    print(f"Response: {response.text[:200]}")
                return None
            
            # Show quota info
            remaining = response.headers.get('x-requests-remaining', 'Unknown')
            print(f"Requests remaining: {remaining}")
            
            data = response.json()
            print(f"[SUCCESS] Retrieved {len(data)} games with odds")
            
            # Parse into DataFrame
            games_data = []
            
            for game in data:
                home_team = game['home_team']
                away_team = game['away_team']
                commence_time = game['commence_time']
                
                # Get average spread across all sportsbooks
                spreads = []
                moneylines_home = []
                moneylines_away = []
                totals = []
                
                for bookmaker in game.get('bookmakers', []):
                    book_name = bookmaker['title']
                    
                    for market in bookmaker.get('markets', []):
                        if market['key'] == 'spreads':
                            for outcome in market['outcomes']:
                                if outcome['name'] == home_team:
                                    spreads.append(outcome['point'])
                        
                        elif market['key'] == 'h2h':
                            for outcome in market['outcomes']:
                                if outcome['name'] == home_team:
                                    moneylines_home.append(outcome['price'])
                                elif outcome['name'] == away_team:
                                    moneylines_away.append(outcome['price'])
                        
                        elif market['key'] == 'totals':
                            if market['outcomes']:
                                totals.append(market['outcomes'][0]['point'])
                
                # Calculate averages
                avg_spread = sum(spreads) / len(spreads) if spreads else None
                avg_moneyline_home = sum(moneylines_home) / len(moneylines_home) if moneylines_home else None
                avg_moneyline_away = sum(moneylines_away) / len(moneylines_away) if moneylines_away else None
                avg_total = sum(totals) / len(totals) if totals else None
                
                games_data.append({
                    'away_team': away_team,
                    'home_team': home_team,
                    'game_time': commence_time,
                    'spread': avg_spread,  # Positive = home favored
                    'moneyline_home': avg_moneyline_home,
                    'moneyline_away': avg_moneyline_away,
                    'total': avg_total,
                    'num_sportsbooks': len(game.get('bookmakers', [])),
                    'source': 'The Odds API',
                    'scraped_at': datetime.now().isoformat()
                })
            
            df = pd.DataFrame(games_data)
            
            if len(df) > 0:
                print(f"\nProcessed odds for {len(df)} games")
                print(f"Average of {df['num_sportsbooks'].mean():.1f} sportsbooks per game")
            
            return df
            
        except Exception as e:
            print(f"\n[ERROR] {str(e)}")
            import traceback
            traceback.print_exc()
            return None


def main():
    """Test The Odds API scraper"""
    print("="*60)
    print("THE ODDS API SCRAPER")
    print("="*60)
    
    scraper = TheOddsAPIScraper()
    
    if not scraper.api_key:
        print("\n[INFO] Set up your API key to continue")
        print("\nOnce you have your key:")
        print('  set ODDS_API_KEY=your_key_here')
        print('  python scrapers/the_odds_api_scraper.py')
        return
    
    # Check quota
    print("\nChecking API quota...")
    scraper.check_quota()
    
    # Get odds
    print("\nFetching college football odds...")
    odds = scraper.get_odds()
    
    if odds is not None and len(odds) > 0:
        print("\nSample odds:")
        print(odds[['away_team', 'home_team', 'spread', 'total', 'num_sportsbooks']].head(10))
        
        # Save to CSV
        odds.to_csv('data/vegas_odds.csv', index=False)
        print(f"\nSaved {len(odds)} games with odds to data/vegas_odds.csv")
        
        print("\n" + "="*60)
        print("SUCCESS - VEGAS ODDS INTEGRATED!")
        print("="*60)
        print(f"""
Retrieved odds for {len(odds)} college football games!

Now you can:
1. Compare our 3 models vs Vegas lines
2. Find games where we disagree with Vegas (value bets)
3. Track "beat the spread" performance
4. Calculate theoretical ROI

The Odds API provides:
- Real-time odds from multiple sportsbooks
- Spreads, moneylines, and totals
- Clean, reliable JSON format
- No scraping complexity!
        """)
        
        return True
    else:
        print("\n[INFO] Could not retrieve odds")
        return False


if __name__ == "__main__":
    import os
    os.makedirs('data', exist_ok=True)
    main()

