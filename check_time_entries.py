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
        self.redmine_api_key = "cb7bddb789ee08bb8dbad555137a5eed27cb4ad5"
        self.redmine_user_id = "441"
        self.redmine_base_url = "https://redmine.famishare.jp"
        
        # DrJoy API configuration
        self.drjoy_base_url = "https://jackfruit.drjoy.famishare.jp"
        self.drjoy_auth_token = "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9.eyJwcm9kdWN0IjoiRFJKT1kiLCJwZXJzb25hbEZsYWciOmZhbHNlLCJvZmZpY2VfdHlwZSI6Ik1FRElDQUwiLCJ0d29fZmFjdG9yX2F1dGhlbnRpY2F0aW9uX2VuYWJsZWQiOmZhbHNlLCJyb2xlcyI6W10sIm9mZmljZV9zZXNzaW9uX2V4cGlyYXRpb24iOjAsIm9mZmljZV91c2VyX2lkIjoiNjU4M2E1YzliMGE1ODQwMDA3MjQzYmE5Iiwic2F2ZV9sb2dpbiI6ZmFsc2UsImVuYWJsZWQiOnRydWUsImF1dGhvcml0aWVzIjp7InJvbGUiOiJNUF8yIiwiZnVuYyI6eyJGUFNfNyI6WzEsMiwzLDQsNSw2LDcsMTIsMTUsMTYsMTgsMTldfX0sImNsaWVudF9pZCI6ImRyam95Iiwic2Nfam9iX3R5cGUiOm51bGwsInNhbWxfYmxvY2tlZF9kaXJlY3RfbG9naW4iOmZhbHNlLCJvZmZpY2VfaWQiOiI2NDU0YjYzNmY4ODIwNjAwMDc4NWI5MTUiLCJhdWQiOlsiZGVtbyJdLCJzY2hvb2wiOmZhbHNlLCJ1c2VyX2lkIjoiNjU4M2E1YzliMGE1ODQwMDA3MjQzYmFhIiwic2NvcGUiOlsib3BlbmlkIiwiZWxlYXJuaW5nIl0sIm5vbmxvY2tlZCI6dHJ1ZSwiZXhwIjoxNzU4OTM3NjE1LCJqdGkiOiIyZjNlZTU5OS1iOTc1LTQyZTctYjdlOC1lOGRjNjkyOGNhMTMifQ.kTWrggamoPpGp2TTHHRC0OvWfm4tQN8CEQOPC3PnkKMmiK_QVDvO6C2aow5gN0CP1LklbDWvgRHHWLVFCx_6T3Xuxxu6RkhIgCm3B7xH_em0lwpffLbPf7n216fWqLVwzCMR-n-lLEqqiwZn8sfqg7dWuvlkYJXSlTvuOok5fZ1NnYwYaeJKQ0C701i9pCKPjpf_qqk6Muk9d5ncJXBWPbhn8T7mr7zE6mq7ffzYfy45QEcnqT61A_6O36zLPmxq9K9707tSUfT4IOqd8JtetWmcDl6d1_YM9cSjrOScV_VEIQxVwUrLOuNXpNVBrITaKSqdoCVrSPSmXKy9go6ybw"
        
        # Redmine session cookie
        self.redmine_session_cookie = "_redmine_session=bDZCWDNvYW5mOUJScDJyemdBNVJ0eS90ekpNWmJDUkE2N0g1ci9KYXl6SFgvazg0WHJtc1VrU0lEcndhWFg0UmM4QWpUUmhodFJhaWZZTElQbGJhWTJFY2orcGZpY3daa3BIOXVEVzBjMFhvTDNoKzJmU092T0E4TUcyTU8vODhwNis5bFNjcFl2SmVTUllHdS9HZEFnWWpDb3hIcmJyUXBWcVRucTVmSUpQZEN6ZlZOaHZsN0d3VVdIbjc2c04xL01ieVk1TXVlR3YyYklKL2J6MGJscGZUN2QyNkhrekpTTEhwR3pwV3E0c1pkWXM1WkdzYmFVYUZyUnA0b2E2Tk5nUWtyYjhqUVUrdTlQWG8xS0pGb0JHVjduNlI1NkVOYXBtR0h6WDhUVXpqdnc2NUIrVEEwTGo4ZVN4eVRVS2NuY3BHeDNVcndLbHZXNWtmYW50SGk3aGQzYVFGdGkza21mdUkwTGltaGo5THZNTTVNT1JIS0FEcWVxSHF5eFhQODhCVmRkQlBnYWhmUmcxMnRPeGgzZTZGcDkyZmRJeS8wdzNtRWdpei96QmJ5bmZWaDNVQmEzNGN1Nm84T1J5Mkx0Sk9NTGI5aVJ3Z3RJU3d2bThuYWNzMTNjakZrZCtrcVA5VjFjM1JMUnNPUmtIakExc2lRZlFWcXh6RWFOMkM2Q2liVUZDS1ZybWdQUFlselJoZFVncmtkQ2QzKythOG5ySlVxT3dIR3RFPS0tWTB3M0g1M0c5N3RxWVZtZVdoVmN1UT09--511fdc886827928103f93e64f507cf85555ff689"
        
        # DrJoy session cookies
        self.drjoy_cookies = "JSESSIONID=4A8B207CF7F90C3A9BD86D1627139DE9; jp_chatplus_vtoken=feritkv6m69logg7bs2k55c7cbd0; _ga=GA1.1.514609162.1747190698; _ga_KD58JPTMRK=GS2.1.s1747281683$o1$g1$t1747282168$j0$l0$h0; _ga_7KPL20CBEJ=GS2.1.s1758851213$o49$g1$t1758851251$j22$l0$h0"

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
            "Cookie": self.redmine_session_cookie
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
        
        cookies = self.drjoy_cookies
        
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
                cookies=cookies, 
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
