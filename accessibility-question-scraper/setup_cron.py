#!/usr/bin/env python3
"""
Setup script to create cron jobs for the accessibility scraper
"""

import os
import subprocess
import sys
from pathlib import Path

def get_script_path():
    """Get the absolute path to the scheduled_scraper.py script"""
    return os.path.abspath(__file__).replace('setup_cron.py', 'scheduled_scraper.py')

def get_python_path():
    """Get the Python executable path"""
    return sys.executable

def create_cron_jobs():
    """Create cron jobs for 10 AM and 5 PM"""
    
    script_path = get_script_path()
    python_path = get_python_path()
    
    # Create cron entries
    cron_entries = [
        f"0 10 * * * cd {os.path.dirname(script_path)} && {python_path} {script_path} >> /tmp/accessibility_scraper_10am.log 2>&1",
        f"0 17 * * * cd {os.path.dirname(script_path)} && {python_path} {script_path} >> /tmp/accessibility_scraper_5pm.log 2>&1"
    ]
    
    print("Setting up cron jobs for accessibility scraper...")
    print(f"Script path: {script_path}")
    print(f"Python path: {python_path}")
    print("\nCron entries to be added:")
    for entry in cron_entries:
        print(f"  {entry}")
    
    # Get current crontab
    try:
        result = subprocess.run(['crontab', '-l'], capture_output=True, text=True)
        current_crontab = result.stdout if result.returncode == 0 else ""
    except:
        current_crontab = ""
    
    # Check if entries already exist
    existing_entries = []
    for entry in cron_entries:
        if entry in current_crontab:
            existing_entries.append(entry)
    
    if existing_entries:
        print(f"\n⚠️  Found {len(existing_entries)} existing cron entries:")
        for entry in existing_entries:
            print(f"  {entry}")
        print("\nSkipping duplicate entries...")
    
    # Add new entries
    new_entries = [entry for entry in cron_entries if entry not in current_crontab]
    
    if new_entries:
        # Combine current crontab with new entries
        new_crontab = current_crontab
        if new_crontab and not new_crontab.endswith('\n'):
            new_crontab += '\n'
        
        # Add comment header
        new_crontab += "\n# Accessibility Questions Scraper - Auto-generated\n"
        
        for entry in new_entries:
            new_crontab += entry + '\n'
        
        # Write new crontab
        try:
            process = subprocess.Popen(['crontab', '-'], stdin=subprocess.PIPE, text=True)
            process.communicate(input=new_crontab)
            
            if process.returncode == 0:
                print(f"\n✅ Successfully added {len(new_entries)} new cron entries")
            else:
                print(f"\n❌ Failed to update crontab")
                return False
        except Exception as e:
            print(f"\n❌ Error updating crontab: {e}")
            return False
    else:
        print("\n✅ All cron entries already exist")
    
    return True

def verify_cron_setup():
    """Verify that cron jobs are set up correctly"""
    print("\n🔍 Verifying cron setup...")
    
    try:
        result = subprocess.run(['crontab', '-l'], capture_output=True, text=True)
        if result.returncode == 0:
            crontab_content = result.stdout
            if "accessibility_scraper" in crontab_content:
                print("✅ Cron jobs found in crontab")
                return True
            else:
                print("❌ No accessibility scraper cron jobs found")
                return False
        else:
            print("❌ Failed to read crontab")
            return False
    except Exception as e:
        print(f"❌ Error reading crontab: {e}")
        return False

def show_manual_setup():
    """Show manual setup instructions"""
    script_path = get_script_path()
    python_path = get_python_path()
    
    print("\n📋 Manual Setup Instructions:")
    print("If automatic setup failed, you can manually add these cron entries:")
    print("\nRun: crontab -e")
    print("Add these lines:")
    print(f"0 10 * * * cd {os.path.dirname(script_path)} && {python_path} {script_path} >> /tmp/accessibility_scraper_10am.log 2>&1")
    print(f"0 17 * * * cd {os.path.dirname(script_path)} && {python_path} {script_path} >> /tmp/accessibility_scraper_5pm.log 2>&1")
    print("\nThis will run the scraper at:")
    print("  - 10:00 AM daily (morning report: 5 PM previous day to 10 AM current day)")
    print("  - 5:00 PM daily (evening report: 10 AM to 5 PM current day)")

def main():
    """Main setup function"""
    print("🚀 Setting up Accessibility Questions Scraper Cron Jobs")
    print("=" * 60)
    
    # Check if script exists
    script_path = get_script_path()
    if not os.path.exists(script_path):
        print(f"❌ Script not found: {script_path}")
        return False
    
    # Create cron jobs
    if create_cron_jobs():
        # Verify setup
        if verify_cron_setup():
            print("\n🎉 Setup completed successfully!")
            print("\nCron jobs will run:")
            print("  - 10:00 AM: Morning report (5 PM previous day to 10 AM current day)")
            print("  - 5:00 PM: Evening report (10 AM to 5 PM current day)")
            print("\nLogs will be saved to:")
            print("  - /tmp/accessibility_scraper_10am.log")
            print("  - /tmp/accessibility_scraper_5pm.log")
        else:
            show_manual_setup()
    else:
        show_manual_setup()
    
    return True

if __name__ == "__main__":
    main()
