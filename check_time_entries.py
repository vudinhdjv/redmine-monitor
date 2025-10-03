#!/usr/bin/env python3
"""
Daily job to check Redmine time entries and call DrJoy API if needed.
Runs at 8 AM daily to check yesterday's time entries.
"""

import requests
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional

# Configure logging
import os

# Determine log directory based on environment
if os.path.exists('/app/logs'):
    # Docker environment
    log_dir = '/app/logs'
else:
    # Local environment
    log_dir = os.path.dirname(os.path.abspath(__file__))

# Ensure log directory exists
os.makedirs(log_dir, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(log_dir, 'time_check.log')),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class TimeEntryChecker:
    def __init__(self):
        # Redmine API configuration
        self.redmine_api_key = os.getenv("REDMINE_API_KEY")
        self.redmine_user_id = os.getenv("REDMINE_USER_ID")
        self.redmine_base_url = os.getenv("REDMINE_BASE_URL", "https://redmine.famishare.jp")
        
        # DrJoy API configuration
        self.drjoy_base_url = os.getenv("DRJOY_BASE_URL", "https://jackfruit.drjoy.famishare.jp")
        self.drjoy_auth_token = os.getenv("DRJOY_AUTH_TOKEN")
        
        # Validate required environment variables
        if not self.redmine_api_key:
            raise ValueError("REDMINE_API_KEY environment variable is required")
        if not self.redmine_user_id:
            raise ValueError("REDMINE_USER_ID environment variable is required")
        if not self.drjoy_auth_token:
            raise ValueError("DRJOY_AUTH_TOKEN environment variable is required")
        

    def get_yesterday_date(self) -> str:
        """Get yesterday's date in YYYY-MM-DD format."""
        yesterday = datetime.now() - timedelta(days=1)
        return yesterday.strftime("%Y-%m-%d")

    def get_redmine_time_entries(self, date: str) -> Optional[Dict]:
        """Fetch time entries from Redmine for a specific date."""
        url = f"{self.redmine_base_url}/time_entries.json"
        params = {
            "user_id": self.redmine_user_id,
            "from": date,
            "to": date
        }
        headers = {
            "X-Redmine-API-Key": self.redmine_api_key,
        }
        
        try:
            logger.info(f"Fetching time entries for {date}")
            response = requests.get(url, params=params, headers=headers, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            logger.info(f"Retrieved {data.get('total_count', 0)} time entries")
            return data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching time entries: {e}")
            return None

    def calculate_total_hours(self, time_entries: List[Dict]) -> float:
        """Calculate total hours from time entries."""
        total_hours = 0.0
        for entry in time_entries:
            total_hours += entry.get("hours", 0.0)
        return total_hours

    def should_call_drjoy_api(self, time_entries_data: Optional[Dict]) -> bool:
        """Determine if DrJoy API should be called based on time entries."""
        if not time_entries_data:
            logger.warning("No time entries data available")
            return True
        
        time_entries = time_entries_data.get("time_entries", [])
        total_count = time_entries_data.get("total_count", 0)
        
        # If no entries exist
        if total_count == 0 or len(time_entries) == 0:
            logger.info("No time entries found for yesterday")
            return True
        
        # Calculate total hours
        total_hours = self.calculate_total_hours(time_entries)
        logger.info(f"Total hours logged: {total_hours}")
        
        # If hours < 7
        if total_hours < 7.0:
            logger.info(f"Hours logged ({total_hours}) is less than 7")
            return True
        
        logger.info(f"Hours logged ({total_hours}) is sufficient (>= 7)")
        return False

    def call_drjoy_api(self) -> bool:
        """Call DrJoy API to create article."""
        url = f"{self.drjoy_base_url}/api/dr/gr/article/create"
        
        headers = {
            "accept": "application/json",
            "accept-language": "en-US,en;q=0.9,vi;q=0.8,ja;q=0.7",
            "authorization": f"Bearer {self.drjoy_auth_token}",
            "content-type": "application/json; charset=UTF-8",
            "origin": "https://jackfruit.drjoy.famishare.jp",
            "priority": "u=1, i",
            "sec-ch-ua": '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"',
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": '"macOS"',
            "sec-fetch-dest": "empty",
            "sec-fetch-mode": "cors",
            "sec-fetch-site": "same-origin",
            "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36"
        }
        
        payload = {
            "contents": "Daily time entry check - insufficient hours logged",
            "contentsFormatted": "<p>Daily time entry check - insufficient hours logged</p>",
            "attachments": [],
            "toUser": [{"officeUserId": "6306f064f70a050007c647c6"}],
            "groupId": "-OaZAWID7r92xIvbpRms"
        }
        
        try:
            logger.info("Calling DrJoy API...")
            response = requests.post(
                url, 
                headers=headers, 
                json=payload, 
                timeout=30
            )
            response.raise_for_status()
            
            logger.info(f"DrJoy API call successful: {response.status_code}")
            logger.info(f"Response: {response.text}")
            return True
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error calling DrJoy API: {e}")
            return False

    def run_daily_check(self):
        """Main method to run the daily check."""
        logger.info("Starting daily time entry check...")
        
        # Get yesterday's date
        yesterday = self.get_yesterday_date()
        logger.info(f"Checking time entries for: {yesterday}")
        
        # Fetch time entries from Redmine
        time_entries_data = self.get_redmine_time_entries(yesterday)
        
        # Check if DrJoy API should be called
        if self.should_call_drjoy_api(time_entries_data):
            logger.info("Conditions met - calling DrJoy API")
            success = self.call_drjoy_api()
            if success:
                logger.info("DrJoy API call completed successfully")
            else:
                logger.error("DrJoy API call failed")
        else:
            logger.info("Conditions not met - no need to call DrJoy API")
        
        logger.info("Daily time entry check completed")

def main():
    """Main entry point."""
    checker = TimeEntryChecker()
    checker.run_daily_check()

if __name__ == "__main__":
    main()
