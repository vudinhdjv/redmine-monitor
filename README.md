# Daily Time Entry Checker

This project automatically checks Redmine time entries daily at 8 AM and calls a DrJoy API if insufficient hours are logged.

## Features

- Checks yesterday's time entries from Redmine API
- Calls DrJoy API if:
  - No time entries exist for yesterday, OR
  - Total hours logged is less than 7
- Runs automatically via cron job at 8:00 AM daily
- Comprehensive logging
- Docker support for easy deployment

## Setup Options

### Option 1: Docker Compose (Recommended)

1. **Quick Start (Recommended):**

   ```bash
   # Clean startup with minimal output
   ./start.sh
   ```

2. **Manual Docker Compose:**

   ```bash
   # Build and start the services
   docker-compose up -d

   # View logs
   docker-compose logs -f time-checker

   # Stop services
   docker-compose down
   ```

### Option 2: Local Installation

1. **Run the setup script:**

   ```bash
   ./setup_cron.sh
   ```

2. **Manual setup (alternative):**

   ```bash
   # Install dependencies
   pip install -r requirements.txt

   # Make scripts executable
   chmod +x run_daily_check.sh

   # Add cron job (runs daily at 8:00 AM)
   (crontab -l 2>/dev/null; echo "0 8 * * * /Users/djv092/Documents/Workspace/log-time/run_daily_check.sh") | crontab -
   ```

## Files

### Core Application

- `check_time_entries.py` - Main Python script that checks time entries and calls APIs
- `run_daily_check.sh` - Shell script that runs the Python checker (called by cron)
- `requirements.txt` - Python dependencies

### Testing

- `test_script.py` - Comprehensive Python test suite for API connectivity and scenarios
- `test_docker.sh` - Docker setup and functionality test script

### Docker Configuration

- `Dockerfile` - Docker image configuration
- `docker-compose.yml` - Docker Compose services configuration
- `.dockerignore` - Files to exclude from Docker build

### Local Setup

- `setup_cron.sh` - Setup script to install dependencies and configure cron

### Logs

- `logs/time_check.log` - Python application logs (Docker)
- `logs/cron.log` - Cron execution logs (Docker)
- `time_check.log` - Python application logs (Local)
- `cron.log` - Cron execution logs (Local)

## Configuration

The script uses the following API credentials (configured in the Python script):

- **Redmine API**: Uses API key and session cookie for authentication
- **DrJoy API**: Uses Bearer token and session cookies

## Testing

### Comprehensive Test Suite

#### 1. **Python Test Script** (Recommended)

```bash
# Run comprehensive test suite
python3 test_script.py

# This will test:
# - Redmine API connectivity
# - DrJoy API connectivity
# - Different scenarios (no entries, insufficient hours, sufficient hours)
# - Date calculations
# - Full process execution
```

#### 2. **Docker Test Script**

```bash
# Test Docker setup and functionality
./test_docker.sh

# This will test:
# - Docker installation
# - Image building
# - Service startup
# - Container health
# - Log viewer access
# - Cron job configuration
```

### Manual Testing

#### Docker Testing

```bash
# Test the Docker container
docker-compose up time-checker

# Run a one-time check in the container
docker-compose exec time-checker python3 check_time_entries.py

# Run test script in container
docker-compose exec time-checker python3 test_script.py
```

#### Local Testing

```bash
# Run the Python script directly
python3 check_time_entries.py

# Or run via the shell script
./run_daily_check.sh

# Run test script
python3 test_script.py
```

## Management

### Docker Management

```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f time-checker

# Restart services
docker-compose restart

# Rebuild and restart
docker-compose up -d --build

# Access container shell
docker-compose exec time-checker bash
```

### Local Cron Job Management

- **View current cron jobs**: `crontab -l`
- **Edit cron jobs**: `crontab -e`
- **Remove the time check job**: Delete the line containing the time check script

## Logs

### Docker Logs

- **Application logs**: `./logs/time_check.log`
- **Cron execution logs**: `./logs/cron.log`

### Local Logs

- **Application logs**: `/Users/djv092/Documents/Workspace/log-time/time_check.log`
- **Cron execution logs**: `/Users/djv092/Documents/Workspace/log-time/cron.log`

## How It Works

1. **Daily at 8:00 AM**, the cron job runs `run_daily_check.sh`
2. The script fetches yesterday's time entries from Redmine API
3. It calculates total hours logged
4. If hours < 7 OR no entries exist, it calls the DrJoy API
5. All actions are logged for monitoring

## API Endpoints

- **Redmine**: `https://redmine.famishare.jp/time_entries.json`
- **DrJoy**: `https://jackfruit.drjoy.famishare.jp/api/dr/gr/article/create`
