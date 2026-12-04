import sys
import gzip
from collections import Counter
from datetime import datetime

# Check that a log file was provided
if len(sys.argv) < 2:
    print("Usage: python3 analyze.py LOGFILE [REPORTFILE]")
    sys.exit(1)

log_path = sys.argv[1]

# Choose the report filename
report_path = sys.argv[2] if len(sys.argv) > 2 else "report-py.txt"

# Counters
total = 0
skipped = 0
levels = Counter()
error_services = Counter()
error_messages = Counter()
error_lines = []

# Read and analyse the log file
try:
    with open(log_path) as f:
        for line in f:
            line = line.strip()

            if line == "":
                continue

            parts = line.split(" ", 4)

            if len(parts) < 5:
                skipped += 1
                continue

            date, time, level, service, message = parts

            total += 1
            levels[level] += 1

            if level == "ERROR":
                error_services[service] += 1
                error_messages[message] += 1
                error_lines.append(line)

except FileNotFoundError:
    print(f"Error: file '{log_path}' not found")
    sys.exit(1)


# ==================================
# STAGE 6: BUILD THE REPORT
# ==================================

report = []

# Header
report.append("=" * 60)
report.append(f"PYTHON LOG ANALYSIS REPORT: {log_path}")
report.append(f"Date created: {datetime.now():%Y-%m-%d %H:%M:%S}")
report.append("=" * 60)

# Summary
report.append("")
report.append(f"{'Total entries':<20}: {total}")
report.append(f"{'INFO':<20}: {levels['INFO']}")
report.append(f"{'WARNING':<20}: {levels['WARNING']}")
report.append(f"{'ERROR':<20}: {levels['ERROR']}")

# Error rate
if total > 0:
    rate = levels["ERROR"] * 100 / total
    report.append(f"{'Error rate':<20}: {rate:.1f}%")

# Skipped lines
report.append(f"{'Skipped lines':<20}: {skipped}")

# Errors per service
report.append("")
report.append("Errors per service")
report.append("-" * 30)

for service, count in error_services.most_common():
    report.append(f"{count:7d} {service}")

if not error_services:
    report.append("No errors found.")

# Most common error messages
report.append("")
report.append("Most common error messages")
report.append("-" * 30)

for message, count in error_messages.most_common(5):
    report.append(f"{count:7d} {message}")

if not error_messages:
    report.append("No errors found.")

# Last 5 errors
report.append("")
report.append("Last 5 errors")
report.append("-" * 30)

for line in error_lines[-5:]:
    report.append(line)

if not error_lines:
    report.append("No errors found.")


# ==================================
# PRINT AND SAVE THE REPORT
# ==================================

text = "\n".join(report)

print(text)

try:
    with open(report_path, "w") as out:
        out.write(text + "\n")

    print(f"\nReport saved to: {report_path}")

except OSError as e:
    print(f"\nError saving report: {e}")
