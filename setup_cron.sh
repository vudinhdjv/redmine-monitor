#!/bin/bash

# Setup script for daily time entry check
# This script installs dependencies and sets up the cron job

echo "Setting up daily time entry check..."

# Navigate to the project directory
cd /Users/djv092/Documents/Workspace/log-time

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Make the run script executable
chmod +x run_daily_check.sh

# Add cron job (runs daily at 8:00 AM)
echo "Setting up cron job..."
(crontab -l 2>/dev/null; echo "0 8 * * * /Users/djv092/Documents/Workspace/log-time/run_daily_check.sh") | crontab -

echo "Setup completed!"
echo "Cron job added: runs daily at 8:00 AM"
echo "To view current cron jobs: crontab -l"
echo "To remove the cron job: crontab -e (then delete the line)"
echo ""
echo "Logs will be written to:"
echo "- /Users/djv092/Documents/Workspace/log-time/time_check.log (Python logs)"
echo "- /Users/djv092/Documents/Workspace/log-time/cron.log (Cron execution logs)"
