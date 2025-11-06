"""
247 Sports Team Talent Composite Scraper
Scrapes team talent rankings based on recruiting/roster composition
"""

import pandas as pd
from datetime import datetime
import time

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False
    print("[WARNING] Selenium not installed")

class Talent247Scraper:
    def __init__(self):
        self.url = "https://www.247sports.com/season/2025-football/collegeteamtalentcomposite/"
        
    def scrape_talent_composite(self, max_clicks=3):
        """
        Scrape 247 Sports Team Talent Composite
        
        Args:
            max_clicks: How many times to click "Load More" (each loads ~25 teams)
        
        Returns:
            DataFrame with talent rankings
        """
        if not SELENIUM_AVAILABLE:
            print("[ERROR] Selenium required for 247 Sports scraping")
            return None
        
        driver = None
        try:
            print("Launching Chrome for 247 Sports...")
            
            chrome_options = Options()
            chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--window-size=1920,1080')
            
            driver = webdriver.Chrome(options=chrome_options)
            
            print(f"Loading: {self.url}")
            driver.get(self.url)
            
            # Wait for initial content
            print("Waiting for initial content to load...")
            time.sleep(5)
            
            # Click "Load More" button multiple times
            for i in range(max_clicks):
                try:
                    print(f"Looking for 'Load More' button (attempt {i+1}/{max_clicks})...")
                    
                    # Try different selectors for the Load More button
                    selectors = [
                        "//a[contains(text(), 'Load More')]",
                        "//button[contains(text(), 'Load More')]",
                        "//a[contains(@class, 'load-more')]",
                        "//button[contains(@class, 'load-more')]",
                        "//div[contains(@class, 'load-more')]//a",
                    ]
                    
                    button_clicked = False
                    for selector in selectors:
                        try:
                            button = WebDriverWait(driver, 5).until(
                                EC.element_to_be_clickable((By.XPATH, selector))
                            )
                            button.click()
                            print(f"  [SUCCESS] Clicked 'Load More' button")
                            button_clicked = True
                            time.sleep(3)  # Wait for new content to load
                            break
                        except:
                            continue
                    
                    if not button_clicked:
                        print(f"  [INFO] No more 'Load More' button found")
                        break
                        
                except Exception as e:
                    print(f"  [INFO] Finished loading (no more content): {str(e)}")
                    break
            
            # Get page source after all clicks
            html = driver.page_source
            
            # Parse with BeautifulSoup
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(html, 'html.parser')
            
            # Save for debugging
            with open('talent_247_page.html', 'w', encoding='utf-8') as f:
                f.write(html)
            print("Saved page to: talent_247_page.html")
            
            # Find team data - 247 uses div.wrapper elements
            teams = []
            import re
            
            # Find all wrapper divs that contain team data
            wrapper_divs = soup.find_all('div', class_='wrapper')
            
            print(f"Found {len(wrapper_divs)} team wrapper elements")
            
            for wrapper in wrapper_divs:
                try:
                    # Get full text of the wrapper
                    text = wrapper.get_text()
                    
                    # Extract team name from nested div.team
                    team_div = wrapper.find('div', class_='team')
                    if not team_div:
                        continue
                    
                    team_name = team_div.get_text().strip()
                    
                    # Extract rank (first number in the text)
                    rank_match = re.match(r'^\s*(\d+)', text)
                    rank = int(rank_match.group(1)) if rank_match else None
                    
                    # Extract talent score (number with 2 decimal places like 92.47)
                    score_match = re.search(r'(\d+\.\d{2})', text)
                    talent_score = float(score_match.group(1)) if score_match else None
                    
                    # Extract number of 5-stars, 4-stars, 3-stars for context
                    five_star_match = re.search(r'5-Star\s+(\d+)', text)
                    four_star_match = re.search(r'4-Star\s+(\d+)', text)
                    three_star_match = re.search(r'3-Star\s+(\d+)', text)
                    
                    five_stars = int(five_star_match.group(1)) if five_star_match else 0
                    four_stars = int(four_star_match.group(1)) if four_star_match else 0
                    three_stars = int(three_star_match.group(1)) if three_star_match else 0
                    
                    if team_name and rank and talent_score:
                        teams.append({
                            'rank': rank,
                            'team': team_name,
                            'talent_score': talent_score,
                            'five_stars': five_stars,
                            'four_stars': four_stars,
                            'three_stars': three_stars,
                            'source': '247 Sports',
                            'scraped_at': datetime.now().isoformat()
                        })
                        
                except Exception as e:
                    continue
            
            if teams:
                df = pd.DataFrame(teams)
                df = df.drop_duplicates(subset=['team'], keep='first')
                df = df.sort_values('rank').reset_index(drop=True)
                df['rank'] = range(1, len(df) + 1)  # Renumber after sorting
                
                print(f"\n[SUCCESS] Scraped {len(df)} teams from 247 Sports")
                return df
            else:
                print("\n[WARNING] No teams found - check talent_247_page.html")
                return None
                
        except Exception as e:
            print(f"\n[ERROR] 247 Sports scraping failed: {str(e)}")
            import traceback
            traceback.print_exc()
            return None
            
        finally:
            if driver:
                driver.quit()
                print("Chrome closed")


def main():
    """Test the 247 scraper"""
    print("="*60)
    print("247 SPORTS TEAM TALENT COMPOSITE SCRAPER")
    print("="*60)
    
    if not SELENIUM_AVAILABLE:
        print("\n[ERROR] Selenium required!")
        print("Install: pip install selenium")
        return
    
    scraper = Talent247Scraper()
    
    print("\nScraping 247 Sports Team Talent Composite...")
    print("This ranks teams by recruiting/roster talent\n")
    
    # Click Load More 3 times = ~75 teams (should cover all FBS)
    talent_data = scraper.scrape_talent_composite(max_clicks=3)
    
    if talent_data is not None and len(talent_data) > 0:
        print("\nTop 25 Teams by Talent:")
        print(talent_data.head(25)[['rank', 'team', 'talent_score']].to_string())
        
        import os
        os.makedirs('data', exist_ok=True)
        talent_data.to_csv('data/talent_247_composite.csv', index=False)
        print(f"\n[SUCCESS] Saved {len(talent_data)} teams to data/talent_247_composite.csv")
        
        print("\n" + "="*60)
        print("TALENT DATA READY FOR ANALYSIS!")
        print("="*60)
        print("""
This data shows roster talent rankings:
- Higher rank = more talented roster
- Based on recruiting rankings over 4 years
- Captures both elite players AND depth
- Will be used to show talent gaps between teams
        """)
    else:
        print("\n[WARNING] No talent data scraped")
        print("Check talent_247_page.html to debug")


if __name__ == "__main__":
    main()

