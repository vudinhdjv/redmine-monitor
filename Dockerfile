FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    cron \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY check_time_entries.py .
COPY run_daily_check.sh .

# Make the shell script executable
RUN chmod +x run_daily_check.sh

# Create log directory and ensure permissions
RUN mkdir -p /app/logs && chmod 755 /app/logs

# Create a cron job file
RUN echo "0 8 * * * /app/run_daily_check.sh >> /app/logs/cron.log 2>&1" > /etc/cron.d/time-checker

# Give execution rights on the cron job
RUN chmod 0644 /etc/cron.d/time-checker

# Apply cron job
RUN crontab /etc/cron.d/time-checker

# Create the log file to be able to run tail
RUN touch /app/logs/cron.log

# Expose port (optional, for health checks)
EXPOSE 8000

# Command to run cron in foreground
CMD ["cron", "-f"]
