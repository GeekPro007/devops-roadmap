#!/bin/bash

# analyze.sh - summarise a log file
# Usage: ./analyze.sh LOGFILE [REPORT]

# 1. Get the log file and report filename
LOG="$1"
REPORT="${2:-report.txt}"

# 2. Check that the user supplied a log file
if [ -z "$LOG" ]; then
    echo "Usage: $0 LOGFILE [REPORT]" >&2
    exit 1
fi

# 3. Check that the log file exists
if [ ! -f "$LOG" ]; then
    echo "Error: file '$LOG' not found" >&2
    exit 1
fi

# 4. Count log entries
TOTAL=$(wc -l < "$LOG")
ERRORS=$(grep -c " ERROR " "$LOG")
WARNINGS=$(grep -c " WARNING " "$LOG")
INFOS=$(grep -c " INFO " "$LOG")

# 5. Generate the report
{
    echo "================================"
    echo "       LINUX LOG ANALYSIS"
    echo "================================"
    echo "Log file: $LOG"
    echo "Created: $(date '+%Y-%m-%d %H:%M:%S')"
    echo "================================"

    echo
    echo "--- Log Summary ---"
    echo "Total entries : $TOTAL"
    echo "INFO          : $INFOS"
    echo "WARNING       : $WARNINGS"
    echo "ERROR         : $ERRORS"

    # Calculate error rate
    if [ "$TOTAL" -gt 0 ]; then
        ERROR_RATE=$(awk -v errors="$ERRORS" -v total="$TOTAL" 'BEGIN {printf "%.1f", (errors/total)*100}')
        echo "Error rate    : ${ERROR_RATE}%"
    fi

    echo
    echo "--- Errors per service ---"
    grep " ERROR " "$LOG" | awk '{print $4}' | sort | uniq -c | sort -rn

    echo
    echo "--- Most common error messages ---"
    grep " ERROR " "$LOG" | cut -d' ' -f5- | sort | uniq -c | sort -rn | head -n 5

    echo
    echo "--- Last 5 errors (full lines) ---"
    grep " ERROR " "$LOG" | tail -n 5

} | tee "$REPORT"

# 6. Confirm that the report was saved
echo "Report saved to $REPORT"
