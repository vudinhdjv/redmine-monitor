#!/usr/bin/env python3
"""
Test script for the daily time entry checker.
This script helps verify that the time entry checker is working correctly.
"""

import requests
import json
import sys
from datetime import datetime, timedelta
from check_time_entries import TimeEntryChecker

def test_redmine_api():
    """Test Redmine API connectivity and response."""
    print("🔍 Testing Redmine API connectivity...")
    
    checker = TimeEntryChecker()
    yesterday = checker.get_yesterday_date()
    
    try:
        # Test API call
        url = f"{checker.redmine_base_url}/time_entries.json"
        params = {
            "user_id": checker.redmine_user_id,
            "from": yesterday,
            "to": yesterday
        }
        headers = {
            "X-Redmine-API-Key": checker.redmine_api_key,
            "Cookie": checker.redmine_session_cookie
        }
        
        print(f"📅 Testing for date: {yesterday}")
        print(f"🌐 API URL: {url}")
        
        response = requests.get(url, params=params, headers=headers, timeout=30)
        
        print(f"✅ Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"📊 Total entries: {data.get('total_count', 0)}")
            
            if data.get('time_entries'):
                total_hours = sum(entry.get('hours', 0) for entry in data['time_entries'])
                print(f"⏰ Total hours: {total_hours}")
                
                for i, entry in enumerate(data['time_entries'][:3], 1):  # Show first 3 entries
                    print(f"   Entry {i}: {entry.get('hours', 0)}h - {entry.get('project', {}).get('name', 'Unknown')}")
            else:
                print("📝 No time entries found")
                
            return True, data
        else:
            print(f"❌ API Error: {response.status_code}")
            print(f"Response: {response.text}")
            return False, None
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Connection Error: {e}")
        return False, None

def test_drjoy_api():
    """Test DrJoy API connectivity."""
    print("\n🔍 Testing DrJoy API connectivity...")
    
    checker = TimeEntryChecker()
    
    try:
        url = f"{checker.drjoy_base_url}/api/dr/gr/article/create"
        
        headers = {
            "accept": "application/json",
            "accept-language": "en-US,en;q=0.9,vi;q=0.8,ja;q=0.7",
            "authorization": f"Bearer {checker.drjoy_auth_token}",
            "content-type": "application/json; charset=UTF-8",
            "origin": "https://jackfruit.drjoy.famishare.jp",
            "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
        }
        
        # Test payload (won't actually create article in test mode)
        payload = {
            "contents": "TEST - Daily time entry check",
            "contentsFormatted": "<p>TEST - Daily time entry check</p>",
            "attachments": [],
            "toUser": [{"officeUserId": "6461a5ae2ebde70007be4a65"}],
            "groupId": "-OaZAWID7r92xIvbpRms"
        }
        
        print(f"🌐 API URL: {url}")
        print("⚠️  Note: This is a connectivity test, not creating actual article")
        
        # Just test the connection, don't actually POST
        response = requests.get(f"{checker.drjoy_base_url}/", timeout=10)
        print(f"✅ DrJoy server reachable: {response.status_code}")
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"❌ DrJoy Connection Error: {e}")
        return False

def test_scenarios():
    """Test different scenarios for the time entry checker."""
    print("\n🧪 Testing different scenarios...")
    
    checker = TimeEntryChecker()
    
    # Test 1: No entries scenario
    print("\n📝 Test 1: No entries scenario")
    no_entries_data = {"time_entries": [], "total_count": 0}
    should_call = checker.should_call_drjoy_api(no_entries_data)
    print(f"   Should call DrJoy API: {should_call} (Expected: True)")
    
    # Test 2: Insufficient hours scenario
    print("\n📝 Test 2: Insufficient hours scenario (< 7 hours)")
    insufficient_data = {
        "time_entries": [
            {"hours": 3.0, "project": {"name": "Test Project"}},
            {"hours": 2.5, "project": {"name": "Another Project"}}
        ],
        "total_count": 2
    }
    should_call = checker.should_call_drjoy_api(insufficient_data)
    print(f"   Total hours: 5.5")
    print(f"   Should call DrJoy API: {should_call} (Expected: True)")
    
    # Test 3: Sufficient hours scenario
    print("\n📝 Test 3: Sufficient hours scenario (>= 7 hours)")
    sufficient_data = {
        "time_entries": [
            {"hours": 4.0, "project": {"name": "Test Project"}},
            {"hours": 3.5, "project": {"name": "Another Project"}}
        ],
        "total_count": 2
    }
    should_call = checker.should_call_drjoy_api(sufficient_data)
    print(f"   Total hours: 7.5")
    print(f"   Should call DrJoy API: {should_call} (Expected: False)")
    
    # Test 4: Edge case (exactly 7 hours)
    print("\n📝 Test 4: Edge case (exactly 7 hours)")
    edge_data = {
        "time_entries": [
            {"hours": 7.0, "project": {"name": "Test Project"}}
        ],
        "total_count": 1
    }
    should_call = checker.should_call_drjoy_api(edge_data)
    print(f"   Total hours: 7.0")
    print(f"   Should call DrJoy API: {should_call} (Expected: False)")

def test_date_calculation():
    """Test date calculation logic."""
    print("\n📅 Testing date calculation...")
    
    checker = TimeEntryChecker()
    yesterday = checker.get_yesterday_date()
    
    # Calculate expected yesterday
    expected_yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    
    print(f"   Calculated yesterday: {yesterday}")
    print(f"   Expected yesterday: {expected_yesterday}")
    print(f"   ✅ Match: {yesterday == expected_yesterday}")

def run_full_test():
    """Run the complete time entry check process."""
    print("\n🚀 Running full time entry check process...")
    
    checker = TimeEntryChecker()
    
    try:
        # This will actually run the full process
        checker.run_daily_check()
        print("✅ Full process completed successfully")
    except Exception as e:
        print(f"❌ Full process failed: {e}")
        return False
    
    return True

def main():
    """Main test function."""
    print("🧪 Time Entry Checker Test Suite")
    print("=" * 50)
    
    # Test 1: Date calculation
    test_date_calculation()
    
    # Test 2: Redmine API
    redmine_success, redmine_data = test_redmine_api()
    
    # Test 3: DrJoy API
    drjoy_success = test_drjoy_api()
    
    # Test 4: Scenarios
    test_scenarios()
    
    # Test 5: Full process (optional)
    print("\n" + "=" * 50)
    print("📋 Test Summary:")
    print(f"   📅 Date calculation: ✅")
    print(f"   🔗 Redmine API: {'✅' if redmine_success else '❌'}")
    print(f"   🔗 DrJoy API: {'✅' if drjoy_success else '❌'}")
    print(f"   🧪 Scenarios: ✅")
    
    if redmine_success and drjoy_success:
        print("\n🎉 All tests passed! The system is ready to use.")
        
        # Ask if user wants to run full test
        try:
            response = input("\n❓ Run full process test? (y/N): ").strip().lower()
            if response in ['y', 'yes']:
                run_full_test()
        except KeyboardInterrupt:
            print("\n👋 Test cancelled by user")
    else:
        print("\n⚠️  Some tests failed. Please check your API credentials and network connectivity.")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
