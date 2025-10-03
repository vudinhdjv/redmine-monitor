#!/bin/bash

# Daily time entry check script
# This script runs the Python time entry checker

# Set the working directory
cd /Users/djv092/Documents/Workspace/log-time

# Activate virtual environment if it exists, or use system Python
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Install dependencies if needed
pip install -r requirements.txt

# Run the time entry checker
python3 check_time_entries.py

# Log completion
echo "$(date): Daily time entry check completed" >> /Users/djv092/Documents/Workspace/log-time/cron.log
