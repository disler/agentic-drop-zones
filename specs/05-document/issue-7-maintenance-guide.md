# Agentic Drop Zone Maintenance Guide

## Overview
This guide covers ongoing maintenance procedures for the Agentic Drop Zone system, including monitoring, troubleshooting, performance optimization, and system administration tasks.

## System Monitoring

### Real-time Monitoring

#### Process Monitoring
```bash
# Check if the main process is running
ps aux | grep sfs_agentic_drop_zone.py

# Monitor resource usage
htop -p $(pgrep -f sfs_agentic_drop_zone.py)

# Check memory usage
ps -o pid,ppid,cmd,%mem,%cpu -p $(pgrep -f sfs_agentic_drop_zone.py)
```

#### File System Monitoring
```bash
# Monitor drop zone activity
watch -n 5 'find agentic_drop_zone/ -type f | wc -l'

# Check disk space usage
df -h .

# Monitor disk I/O
iostat -x 1

# Check for large files
find agentic_drop_zone/ -type f -size +100M -exec ls -lh {} \;
```

#### Network Monitoring
```bash
# Monitor network connections
netstat -an | grep -E "(anthropic|openai|replicate)"

# Check DNS resolution for API endpoints
nslookup api.anthropic.com
nslookup api.openai.com
nslookup api.replicate.com

# Test API connectivity
curl -s -o /dev/null -w "%{http_code}" https://api.anthropic.com/v1/health
```

### Automated Health Checks

#### Create Health Check Script
```bash
#!/bin/bash
# File: scripts/health-check.sh

set -e

HEALTH_LOG="logs/health-check.log"
TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')

echo "[$TIMESTAMP] Starting health check..." >> "$HEALTH_LOG"

# Check process status
if pgrep -f "sfs_agentic_drop_zone.py" > /dev/null; then
    echo "[$TIMESTAMP] ✅ Main process is running" >> "$HEALTH_LOG"
else
    echo "[$TIMESTAMP] ❌ Main process is not running" >> "$HEALTH_LOG"
    echo "[$TIMESTAMP] Attempting to restart..." >> "$HEALTH_LOG"
    systemctl --user restart agentic-drop-zone || echo "[$TIMESTAMP] Failed to restart service" >> "$HEALTH_LOG"
fi

# Check disk space
DISK_USAGE=$(df . | tail -1 | awk '{print $5}' | sed 's/%//')
if [ "$DISK_USAGE" -gt 85 ]; then
    echo "[$TIMESTAMP] ⚠️  Disk usage high: ${DISK_USAGE}%" >> "$HEALTH_LOG"
    # Trigger cleanup
    ./scripts/cleanup-old-files.sh
else
    echo "[$TIMESTAMP] ✅ Disk usage normal: ${DISK_USAGE}%" >> "$HEALTH_LOG"
fi

# Check API connectivity
if curl -s --max-time 10 https://api.anthropic.com/v1/health > /dev/null; then
    echo "[$TIMESTAMP] ✅ Claude API accessible" >> "$HEALTH_LOG"
else
    echo "[$TIMESTAMP] ⚠️  Claude API may be inaccessible" >> "$HEALTH_LOG"
fi

# Check queue depth (if implemented)
QUEUE_COUNT=$(find agentic_drop_zone/ -type f | wc -l)
if [ "$QUEUE_COUNT" -gt 50 ]; then
    echo "[$TIMESTAMP] ⚠️  High queue depth: $QUEUE_COUNT files" >> "$HEALTH_LOG"
else
    echo "[$TIMESTAMP] ✅ Queue depth normal: $QUEUE_COUNT files" >> "$HEALTH_LOG"
fi

echo "[$TIMESTAMP] Health check completed" >> "$HEALTH_LOG"
```

#### Schedule Health Checks
```bash
# Add to crontab for regular health checks
crontab -e

# Add these lines:
# Run health check every 5 minutes
*/5 * * * * /path/to/agentic-drop-zones/scripts/health-check.sh

# Daily system report
0 8 * * * /path/to/agentic-drop-zones/scripts/daily-report.sh
```

## Log Management

### Log File Organization
```
logs/
├── agentic-drop-zone.log          # Main application log
├── health-check.log               # Automated health checks
├── error.log                      # Error-only log
├── performance.log                # Performance metrics
├── audit.log                      # File processing audit trail
└── archived/                      # Rotated log archives
    ├── agentic-drop-zone.log.1
    ├── agentic-drop-zone.log.2
    └── ...
```

### Log Rotation Setup
```bash
# Create logrotate configuration
sudo tee /etc/logrotate.d/agentic-drop-zone << EOF
/path/to/agentic-drop-zones/logs/*.log {
    daily
    rotate 30
    compress
    delaycompress
    missingok
    create 644 $(whoami) $(whoami)
    postrotate
        # Signal the application to reopen log files if needed
        pkill -USR1 -f sfs_agentic_drop_zone.py || true
    endscript
}
EOF
```

### Log Analysis Tools
```bash
# Monitor errors in real-time
tail -f logs/agentic-drop-zone.log | grep -i error

# Count error types
grep -i error logs/agentic-drop-zone.log | awk '{print $4}' | sort | uniq -c

# Analyze processing times
grep "Processing completed" logs/agentic-drop-zone.log | awk '{print $NF}' | sed 's/s//' | sort -n

# Generate daily summary
./scripts/log-analysis.sh $(date -d yesterday +%Y-%m-%d)
```

## Performance Optimization

### System Tuning

#### Resource Limits
```bash
# Check current limits
ulimit -a

# Set appropriate limits for the service user
sudo tee /etc/security/limits.d/agentic-drop-zone.conf << EOF
agentic-user soft nofile 4096
agentic-user hard nofile 8192
agentic-user soft nproc 256
agentic-user hard nproc 512
EOF
```

#### File System Optimization
```bash
# Create separate partition for drop zones (if needed)
sudo mkdir /opt/agentic-drop-zones
sudo mount -o defaults,noatime /dev/sdb1 /opt/agentic-drop-zones

# Update /etc/fstab for persistence
echo "/dev/sdb1 /opt/agentic-drop-zones ext4 defaults,noatime 0 2" | sudo tee -a /etc/fstab
```

### Performance Monitoring

#### Create Performance Monitor Script
```bash
#!/bin/bash
# File: scripts/performance-monitor.sh

PERF_LOG="logs/performance.log"
TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')

# Get process metrics
PID=$(pgrep -f sfs_agentic_drop_zone.py)
if [ -n "$PID" ]; then
    CPU_USAGE=$(ps -o %cpu -p $PID | tail -1)
    MEM_USAGE=$(ps -o %mem -p $PID | tail -1)
    MEM_RSS=$(ps -o rss -p $PID | tail -1)
    
    echo "[$TIMESTAMP] CPU: ${CPU_USAGE}% MEM: ${MEM_USAGE}% RSS: ${MEM_RSS}KB" >> "$PERF_LOG"
fi

# Queue metrics
QUEUE_DEPTH=$(find agentic_drop_zone/ -type f | wc -l)
PROCESSING_COUNT=$(ps aux | grep -c "claude.*processing" || echo 0)

echo "[$TIMESTAMP] Queue: $QUEUE_DEPTH files, Processing: $PROCESSING_COUNT" >> "$PERF_LOG"

# Disk I/O
DISK_READ=$(iostat -d 1 1 | tail -1 | awk '{print $3}')
DISK_WRITE=$(iostat -d 1 1 | tail -1 | awk '{print $4}')

echo "[$TIMESTAMP] Disk R: ${DISK_READ} kB/s W: ${DISK_WRITE} kB/s" >> "$PERF_LOG"
```

## Backup and Recovery

### Data Backup Strategy

#### Critical Data Components
1. **Configuration Files**: `drops.yaml`, `.env`, `.mcp.json`
2. **Prompt Templates**: `.claude/commands/` directory
3. **Processed Output**: `output/` directory
4. **Logs**: `logs/` directory
5. **Archives**: `archive/` directory

#### Backup Script
```bash
#!/bin/bash
# File: scripts/backup.sh

BACKUP_DIR="/backup/agentic-drop-zones"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_NAME="agentic-backup-$DATE"
BACKUP_PATH="$BACKUP_DIR/$BACKUP_NAME"

echo "Creating backup: $BACKUP_PATH"

# Create backup directory
mkdir -p "$BACKUP_PATH"

# Backup configuration files
cp drops.yaml .env .mcp.json "$BACKUP_PATH/" 2>/dev/null || true
cp -r .claude/ "$BACKUP_PATH/" 2>/dev/null || true
cp -r .gemini/ "$BACKUP_PATH/" 2>/dev/null || true

# Backup output and archives
cp -r output/ archive/ "$BACKUP_PATH/" 2>/dev/null || true

# Backup logs (last 7 days)
find logs/ -name "*.log" -mtime -7 -exec cp {} "$BACKUP_PATH/logs/" \; 2>/dev/null || true

# Create archive
tar -czf "$BACKUP_DIR/$BACKUP_NAME.tar.gz" -C "$BACKUP_DIR" "$BACKUP_NAME"
rm -rf "$BACKUP_PATH"

echo "Backup completed: $BACKUP_DIR/$BACKUP_NAME.tar.gz"

# Clean old backups (keep last 30 days)
find "$BACKUP_DIR" -name "agentic-backup-*.tar.gz" -mtime +30 -delete
```

#### Automated Backup Scheduling
```bash
# Add to crontab
crontab -e

# Daily backup at 2 AM
0 2 * * * /path/to/agentic-drop-zones/scripts/backup.sh

# Weekly full system backup
0 3 * * 0 /path/to/agentic-drop-zones/scripts/full-backup.sh
```

### Recovery Procedures

#### Configuration Recovery
```bash
#!/bin/bash
# File: scripts/restore-config.sh

BACKUP_FILE="$1"
RESTORE_DIR="/tmp/agentic-restore"

if [ -z "$BACKUP_FILE" ]; then
    echo "Usage: $0 <backup-file.tar.gz>"
    exit 1
fi

# Extract backup
mkdir -p "$RESTORE_DIR"
tar -xzf "$BACKUP_FILE" -C "$RESTORE_DIR"

# Restore configuration files
cp "$RESTORE_DIR"/*/drops.yaml .
cp "$RESTORE_DIR"/*/.env .
cp "$RESTORE_DIR"/*/.mcp.json .
cp -r "$RESTORE_DIR"/*/.claude/ .

echo "Configuration restored from $BACKUP_FILE"
```

## Cleanup and Maintenance

### Automated Cleanup Scripts

#### Old File Cleanup
```bash
#!/bin/bash
# File: scripts/cleanup-old-files.sh

echo "Starting cleanup of old files..."

# Clean processed files older than 30 days
find archive/ -type f -mtime +30 -delete

# Clean temporary files
find /tmp -name "*agentic*" -mtime +1 -delete

# Clean large log files
find logs/ -name "*.log" -size +100M -exec truncate -s 50M {} \;

# Clean empty directories
find agentic_drop_zone/ -type d -empty -delete

echo "Cleanup completed"
```

#### Database Maintenance (if applicable)
```bash
#!/bin/bash
# File: scripts/db-maintenance.sh

# If using SQLite for tracking
DB_FILE="agentic-drop-zone.db"

if [ -f "$DB_FILE" ]; then
    echo "Performing database maintenance..."
    
    # Vacuum database
    sqlite3 "$DB_FILE" "VACUUM;"
    
    # Clean old entries
    sqlite3 "$DB_FILE" "DELETE FROM processing_log WHERE created_at < date('now', '-90 days');"
    
    echo "Database maintenance completed"
fi
```

## Security Maintenance

### API Key Rotation
```bash
#!/bin/bash
# File: scripts/rotate-api-keys.sh

echo "API Key Rotation Checklist:"
echo "1. Generate new API keys from provider dashboards"
echo "2. Update .env file with new keys"
echo "3. Test connectivity with new keys"
echo "4. Restart service"
echo "5. Verify functionality"
echo "6. Revoke old keys from provider dashboards"

# Test API connectivity
test_api_keys() {
    echo "Testing API connectivity..."
    
    # Test Claude API
    if curl -s -H "x-api-key: $ANTHROPIC_API_KEY" https://api.anthropic.com/v1/health > /dev/null; then
        echo "✅ Claude API key working"
    else
        echo "❌ Claude API key failed"
    fi
    
    # Test Replicate API
    if [ -n "$REPLICATE_API_TOKEN" ]; then
        if curl -s -H "Authorization: Token $REPLICATE_API_TOKEN" https://api.replicate.com/v1/models > /dev/null; then
            echo "✅ Replicate API key working"
        else
            echo "❌ Replicate API key failed"
        fi
    fi
}

# Source environment and test
source .env
test_api_keys
```

### Security Audit
```bash
#!/bin/bash
# File: scripts/security-audit.sh

echo "Security Audit Report - $(date)"
echo "================================="

# Check file permissions
echo "Checking file permissions..."
find . -name ".env" -exec ls -la {} \;
find . -name "*.json" -path "*/.mcp.json" -exec ls -la {} \;

# Check for sensitive data in logs
echo "Checking for sensitive data in logs..."
grep -r "sk-ant\|sk-\|api.*key" logs/ || echo "No sensitive data found in logs"

# Check running processes
echo "Checking running processes..."
ps aux | grep -E "(claude|gemini)" | grep -v grep

# Check network connections
echo "Checking network connections..."
netstat -an | grep -E ":443|:80" | head -10

echo "Security audit completed"
```

## Troubleshooting Procedures

### Common Issues and Solutions

#### High Memory Usage
```bash
# Diagnose memory usage
ps -o pid,ppid,cmd,%mem --sort=-%mem | head

# Check for memory leaks
valgrind --tool=memcheck --leak-check=full uv run sfs_agentic_drop_zone.py

# Temporary solution: restart service
systemctl --user restart agentic-drop-zone
```

#### Slow Processing
```bash
# Check system load
uptime
htop

# Check I/O wait
iostat -x 1 5

# Profile the application
python -m cProfile -o profile.stats sfs_agentic_drop_zone.py
```

#### Agent Connectivity Issues
```bash
# Test agent connectivity
claude --version
claude auth status

# Check DNS resolution
nslookup api.anthropic.com

# Test network connectivity
curl -v https://api.anthropic.com/v1/health
```

### Emergency Procedures

#### Service Recovery
```bash
#!/bin/bash
# File: scripts/emergency-recovery.sh

echo "Emergency recovery initiated..."

# Stop service
systemctl --user stop agentic-drop-zone

# Backup current state
./scripts/backup.sh

# Clean temporary files
rm -rf /tmp/*agentic*

# Check configuration
uv run -c "import yaml; yaml.safe_load(open('drops.yaml'))"

# Restart service
systemctl --user start agentic-drop-zone

# Monitor startup
journalctl --user -u agentic-drop-zone -f
```

## Maintenance Schedule

### Daily Tasks (Automated)
- Health check monitoring
- Performance metric collection
- Log rotation
- Basic cleanup

### Weekly Tasks
- Backup verification
- Performance analysis
- Security log review
- Disk space analysis

### Monthly Tasks
- Full system backup
- API key rotation (if needed)
- Security audit
- Performance tuning review
- Documentation updates

### Quarterly Tasks
- Dependency updates
- System upgrade planning
- Disaster recovery testing
- Performance benchmarking

This maintenance guide ensures the Agentic Drop Zone system remains healthy, secure, and performant over time.