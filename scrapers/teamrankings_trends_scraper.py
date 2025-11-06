"""
TeamRankings.com Betting Trends Scraper
Scrapes ATS (Against The Spread) and O/U (Over/Under) trends for college football teams
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
import sys
import io
import warnings

# Fix Windows encoding
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Suppress SSL warnings
warnings.filterwarnings('ignore', message='Unverified HTTPS request')

def scrape_ats_trends():
    """Scrape Against The Spread trends"""
    print("\nScraping ATS (Against The Spread) trends...")
    
    url = 'https://www.teamrankings.com/ncf/trends/ats_trends/'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    try:
        response = requests.get(url, headers=headers, verify=False, timeout=15)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        table = soup.find('table')
        
        if not table:
            print("  [ERROR] No table found on page")
            return None
        
        teams = []
        rows = table.find_all('tr')[1:]  # Skip header
        
        for row in rows:
            cells = row.find_all('td')
            if len(cells) >= 5:
                team_name = cells[0].get_text(strip=True)
                ats_record = cells[1].get_text(strip=True)
                cover_pct = cells[2].get_text(strip=True).replace('%', '')
                mov = cells[3].get_text(strip=True)
                ats_margin = cells[4].get_text(strip=True)
                
                # Parse ATS record (e.g., "7-0-1" = 7 wins, 0 losses, 1 push)
                parts = ats_record.split('-')
                wins = int(parts[0]) if len(parts) > 0 else 0
                losses = int(parts[1]) if len(parts) > 1 else 0
                pushes = int(parts[2]) if len(parts) > 2 else 0
                
                teams.append({
                    'team': team_name,
                    'ats_record': ats_record,
                    'ats_wins': wins,
                    'ats_losses': losses,
                    'ats_pushes': pushes,
                    'ats_cover_pct': float(cover_pct) if cover_pct else 0.0,
                    'mov': float(mov) if mov else 0.0,
                    'ats_margin': float(ats_margin) if ats_margin and ats_margin != '-' else 0.0,
                    'source': 'TeamRankings',
                    'scraped_at': datetime.now().isoformat()
                })
        
        print(f"  [SUCCESS] Scraped {len(teams)} teams with ATS data")
        return pd.DataFrame(teams)
        
    except Exception as e:
        print(f"  [ERROR] Failed to scrape ATS trends: {e}")
        return None

def scrape_ou_trends():
    """Scrape Over/Under trends"""
    print("\nScraping O/U (Over/Under) trends...")
    
    url = 'https://www.teamrankings.com/ncf/trends/ou_trends/'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    try:
        response = requests.get(url, headers=headers, verify=False, timeout=15)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        table = soup.find('table')
        
        if not table:
            print("  [ERROR] No table found on page")
            return None
        
        teams = []
        rows = table.find_all('tr')[1:]  # Skip header
        
        for row in rows:
            cells = row.find_all('td')
            if len(cells) >= 5:
                team_name = cells[0].get_text(strip=True)
                ou_record = cells[1].get_text(strip=True)
                over_pct = cells[2].get_text(strip=True).replace('%', '')
                under_pct = cells[3].get_text(strip=True).replace('%', '')
                ou_margin = cells[4].get_text(strip=True)
                
                # Parse O/U record (e.g., "6-4" = 6 overs, 4 unders)
                parts = ou_record.split('-')
                overs = int(parts[0]) if len(parts) > 0 else 0
                unders = int(parts[1]) if len(parts) > 1 else 0
                
                teams.append({
                    'team': team_name,
                    'ou_record': ou_record,
                    'ou_overs': overs,
                    'ou_unders': unders,
                    'ou_over_pct': float(over_pct) if over_pct else 0.0,
                    'ou_under_pct': float(under_pct) if under_pct else 0.0,
                    'ou_margin': float(ou_margin) if ou_margin and ou_margin != '-' else 0.0,
                    'source': 'TeamRankings',
                    'scraped_at': datetime.now().isoformat()
                })
        
        print(f"  [SUCCESS] Scraped {len(teams)} teams with O/U data")
        return pd.DataFrame(teams)
        
    except Exception as e:
        print(f"  [ERROR] Failed to scrape O/U trends: {e}")
        return None

def main():
    """Main scraper function"""
    print("="*60)
    print("TEAMRANKINGS.COM BETTING TRENDS SCRAPER")
    print("="*60)
    
    # Scrape ATS trends
    ats_df = scrape_ats_trends()
    if ats_df is not None and len(ats_df) > 0:
        ats_df.to_csv('data/ats_trends.csv', index=False)
        print(f"\n[SUCCESS] Saved {len(ats_df)} teams to data/ats_trends.csv")
        
        print("\nTop 10 ATS Performers:")
        print(ats_df.nlargest(10, 'ats_cover_pct')[['team', 'ats_record', 'ats_cover_pct']].to_string(index=False))
    
    # Scrape O/U trends
    ou_df = scrape_ou_trends()
    if ou_df is not None and len(ou_df) > 0:
        ou_df.to_csv('data/ou_trends.csv', index=False)
        print(f"\n[SUCCESS] Saved {len(ou_df)} teams to data/ou_trends.csv")
        
        print("\nTop 10 OVER Trends:")
        print(ou_df.nlargest(10, 'ou_over_pct')[['team', 'ou_record', 'ou_over_pct']].to_string(index=False))
    
    print("\n" + "="*60)
    print("BETTING TRENDS DATA READY!")
    print("="*60)

if __name__ == "__main__":
    main()

