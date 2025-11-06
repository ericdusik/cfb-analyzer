"""
Master Script - College Football Prediction System
Runs the complete analysis pipeline from data collection to report generation
"""

import os
import sys
from datetime import datetime

# Add colored output support for Windows
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def print_header(text):
    """Print a formatted header"""
    print(f"\n{'='*60}")
    print(f"  {text}")
    print(f"{'='*60}\n")

def check_web_intel_freshness():
    """Check if web intel is stale or missing for top games"""
    import json
    import pandas as pd
    
    print("\n" + "="*60)
    print("CHECKING WEB INTELLIGENCE STATUS")
    print("="*60)
    
    # Load web intel
    intel_file = 'data/web_intel_manual.json'
    web_intel = {}
    if os.path.exists(intel_file):
        try:
            with open(intel_file, 'r') as f:
                web_intel = json.load(f)
        except:
            pass
    
    # Load top games from analysis
    analysis_file = 'output/multi_model_analysis.csv'
    if not os.path.exists(analysis_file):
        print("[WARNING] Analysis file not found - skipping web intel check")
        return True
    
    analysis_df = pd.read_csv(analysis_file)
    
    # Identify top 15 games (top 10 high-confidence + top 5 edge plays)
    high_conf_games = analysis_df[analysis_df['all_three_agree'] == True].nlargest(10, 'confidence')
    edge_games = analysis_df[analysis_df['all_three_agree'] == False].nlargest(5, 'confidence')
    
    top_games = pd.concat([high_conf_games, edge_games])
    
    # Check each top game
    stale_games = []
    missing_games = []
    now = datetime.now()
    
    for _, row in top_games.iterrows():
        game_key = f"{row['away_team']}@{row['home_team']}"
        
        if game_key in web_intel:
            # Check if stale (>3 days old)
            try:
                intel_time = datetime.fromisoformat(web_intel[game_key]['timestamp'])
                age_days = (now - intel_time).days
                
                if age_days > 3:
                    stale_games.append({
                        'game': game_key,
                        'age': age_days,
                        'confidence': row['confidence']
                    })
            except:
                # Invalid timestamp, treat as missing
                missing_games.append({
                    'game': game_key,
                    'confidence': row['confidence']
                })
        else:
            # No intel at all
            missing_games.append({
                'game': game_key,
                'confidence': row['confidence']
            })
    
    # Report results
    total_issues = len(stale_games) + len(missing_games)
    
    if total_issues == 0:
        print("\n✅ All top games have fresh web intelligence!")
        print(f"   {len(web_intel)} games with web intel")
        print("="*60)
        return True
    
    # Show issues
    print(f"\n⚠️  Found {total_issues} games needing web intelligence:\n")
    
    if stale_games:
        print(f"📅 STALE INTEL ({len(stale_games)} games - older than 3 days):")
        for g in stale_games:
            print(f"   • {g['game']} (conf: {g['confidence']:.2f}, age: {g['age']} days)")
        print()
    
    if missing_games:
        print(f"❌ MISSING INTEL ({len(missing_games)} games - no data):")
        for g in missing_games:
            print(f"   • {g['game']} (conf: {g['confidence']:.2f})")
        print()
    
    # Provide instructions
    print("="*60)
    print("RECOMMENDATION: Update web intelligence for better analysis")
    print("="*60)
    print("\nIn Cursor chat, ask:")
    print(f'\n"Search web for these {total_issues} games:')
    
    all_games = [g['game'] for g in stale_games] + [g['game'] for g in missing_games]
    for game in all_games:
        print(f"  - {game}")
    
    print('\nGet latest injury reports, weather, and storylines"')
    print("\nThen re-run: python run_analysis.py")
    print("="*60)
    
    # Ask user if they want to continue
    print("\nOPTIONS:")
    print("  [1] Continue with existing/missing intel (report may lack web context)")
    print("  [2] Stop here and refresh web intel (RECOMMENDED)")
    print()
    
    try:
        choice = input("Your choice (1 or 2): ").strip()
        if choice == '2':
            print("\n[INFO] Stopping analysis. Please update web intel and re-run.")
            return False
        else:
            print("\n[INFO] Continuing with existing data...")
            return True
    except:
        # If input fails (e.g., in non-interactive mode), continue
        print("\n[INFO] Non-interactive mode - continuing with existing data...")
        return True

def run_step(step_name, script_path, description):
    """Run a step in the pipeline"""
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] {step_name}")
    print(f"  {description}")
    
    # Handle special steps without scripts
    if script_path is None:
        if 'Check Web Intel' in step_name:
            success = check_web_intel_freshness()
            if success:
                print(f"  [SUCCESS] {step_name} completed")
            else:
                print(f"  [INFO] Analysis stopped by user for web intel refresh")
            return success
        else:
            print(f"  [SKIP] No script for this step")
            return True
    
    print(f"  Running: {script_path}")
    
    try:
        exec(open(script_path, encoding='utf-8').read(), {'__name__': '__main__'})
        print(f"  [SUCCESS] {step_name} completed")
        return True
    except Exception as e:
        print(f"  [ERROR] {step_name} failed: {str(e)}")
        return False

def main():
    """Run the complete analysis pipeline"""
    print_header("COLLEGE FOOTBALL PREDICTION SYSTEM")
    print(f"Analysis Run Started: {datetime.now().strftime('%Y-%m-%d %I:%M %p')}")
    
    # Ensure directories exist
    os.makedirs('data', exist_ok=True)
    os.makedirs('output', exist_ok=True)
    
    steps = [
        {
            'name': 'Step 1: Scrape Talisman Red',
            'script': 'scrapers/talisman_red_scraper.py',
            'description': 'Fetch game predictions and team rankings'
        },
        {
            'name': 'Step 2: Scrape LazIndex',
            'script': 'scrapers/lazindex_scraper.py',
            'description': 'Fetch team power ratings and rankings'
        },
        {
            'name': 'Step 3: Scrape Sagarin',
            'script': 'scrapers/sagarin_scraper.py',
            'description': 'Fetch Sagarin predictions and ratings'
        },
        {
            'name': 'Step 4: Scrape Guardrail',
            'script': 'scrapers/power_rankings_guru_scraper.py',
            'description': 'Fetch aggregated rankings for validation (optional)'
        },
        {
            'name': 'Step 4.5: Fetch Vegas Odds',
            'script': 'scrapers/the_odds_api_scraper.py',
            'description': 'Fetch betting lines from The Odds API (optional)'
        },
        {
            'name': 'Step 5: Filter Games',
            'script': 'filters/game_filters.py',
            'description': 'Remove FCS games, service academies, low-volume conferences'
        },
        {
            'name': 'Step 6: Analyze Games',
            'script': 'analysis/multi_model_analyzer.py',
            'description': '11-layer analysis with betting trends'
        },
        {
            'name': 'Step 6.5: Check Web Intel',
            'script': None,  # Custom function
            'description': 'Verify web intelligence freshness'
        },
        {
            'name': 'Step 7: Generate AI Analysis',
            'script': 'analysis/ai_game_analyst.py',
            'description': 'Layer 12: AI-powered game insights'
        },
        {
            'name': 'Step 8: Generate Report',
            'script': 'reports/weekly_report_generator.py',
            'description': 'Create HTML report with picks and AI analysis'
        }
    ]
    
    results = []
    for step in steps:
        success = run_step(step['name'], step['script'], step['description'])
        results.append({'step': step['name'], 'success': success})
        
        if not success:
            print(f"\n[WARNING] {step['name']} failed, but continuing...")
    
    # Summary
    print_header("ANALYSIS COMPLETE")
    
    successful = sum(1 for r in results if r['success'])
    total = len(results)
    
    print(f"Pipeline Results: {successful}/{total} steps completed successfully\n")
    
    for result in results:
        status = "[OK]" if result['success'] else "[FAIL]"
        print(f"  {status} {result['step']}")
    
    if successful == total:
        print(f"\n[SUCCESS] All steps completed!")
        print(f"\nYour weekly picks report is ready:")
        print(f"  -> output/weekly_picks.html")
        print(f"\nOpen it in your browser to view the analysis!")
    else:
        print(f"\n[WARNING] Some steps failed. Check the output above for details.")
    
    print(f"\n{'='*60}")
    print(f"Data Files Generated:")
    print(f"{'='*60}")
    
    data_files = [
        ('data/talisman_predictions.csv', 'Talisman Red game predictions'),
        ('data/lazindex_rankings.csv', 'LazIndex team rankings'),
        ('data/sagarin_predictions.csv', 'Sagarin predictions'),
        ('data/sagarin_rankings.csv', 'Sagarin rankings'),
        ('data/power_rankings_guru.csv', 'Guardrail rankings'),
        ('data/vegas_odds.csv', 'Vegas betting lines'),
        ('data/filtered_predictions.csv', 'Filtered FBS games'),
        ('output/multi_model_analysis.csv', '3-model game analysis'),
        ('output/gold_picks.csv', 'GOLD picks'),
        ('output/very_good_picks.csv', 'Very Good picks'),
        ('output/weekly_picks_latest.html', 'Latest picks report')
    ]
    
    for filepath, description in data_files:
        if os.path.exists(filepath):
            size = os.path.getsize(filepath)
            print(f"  [OK] {filepath}")
            print(f"       {description} ({size:,} bytes)")
        else:
            print(f"  [MISSING] {filepath}")
    
    print(f"\n{'='*60}")
    print(f"Next Steps:")
    print(f"{'='*60}")
    print("""
1. Open output/weekly_picks.html in your browser
2. Review the high-confidence picks (both models agree)
3. Consider the edge plays (models disagree - higher risk/reward)
4. Track results over time to validate the system
5. (Optional) Add Vegas odds comparison using ESPN or The Odds API

To re-run analysis:
  python run_analysis.py

To run individual components:
  python scrapers/talisman_red_scraper.py
  python scrapers/lazindex_scraper.py
  python analysis/game_analyzer.py
    """)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[INTERRUPTED] Analysis stopped by user")
    except Exception as e:
        print(f"\n\n[FATAL ERROR] {str(e)}")
        import traceback
        traceback.print_exc()

