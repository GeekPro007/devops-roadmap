#!/bin/bash
# analyze.sh - summarise a log file
# Usage: ./analyze.sh LOGFILE

LOG="$1"

if [ -z "$LOG" ]; then
    echo "Usage: $0 LOGFILE" >&2
    exit 1
fi

if [ ! -f "$LOG" ]; then
    echo "Error: file '$LOG' not found" >&2
    exit 1
fi

if [[ "$LOG" == *.gz ]]; then
    READ="zcat"
else
    READ="cat"
fi

TOTAL=$($READ "$LOG" | wc -l)
ERRORS=$($READ "$LOG" | grep -c " ERROR ")
WARNINGS=$($READ "$LOG" | grep -c " WARNING ")
INFOS=$($READ "$LOG" | grep -c " INFO ")

echo "Total entries : $TOTAL"
echo "INFO          : $INFOS"
echo "WARNING       : $WARNINGS"
echo "ERROR         : $ERRORS"

echo
echo "--- Errors per service ---"
grep " ERROR " "$LOG" | awk '{print $5}' | sort | uniq -c | sort -rn
echo
echo "--- Most common error messages ---"
grep " ERROR " "$LOG" | cut -d' ' -f5- | sort | uniq -c | sort -rn | head -n 5
echo
echo "--- Last 5 errors (full lines) ---"
grep " ERROR " "$LOG" | tail -n 5
