# 04 - Linux Log Analyzer

## Problem
A server writes thousands of log lines every day. Reading them by hand
to find errors is slow, tiring and easy to get wrong.

## What I built
Two log analyzers that read an application log and produce a short report:
- `analyze.sh` (Bash: grep, awk, sort, uniq, cut) writes `report.txt`
- `analyze.py` (Python: open, split, Counter) writes `report-py.txt`

Both tools:
- count total entries and INFO, WARNING and ERROR lines
- show the services with the most errors
- show the most common error messages and the last errors
- save the report to a file
- read plain logs and gzip-compressed (rotated) logs
- stop with a clear message on bad input (missing file, empty file, wrong arguments)

I also wrote a logrotate configuration, rotated a practice log by hand,
and confirmed both analyzers can read the compressed result.

## Tools
Linux (Xubuntu), Bash, grep, awk, sort, uniq, cut, Python 3, gzip,
logrotate, Git, GitHub

## Architecture
![Architecture](architecture.png)

How the pieces fit together:
1. The **application** writes one line per event to `logs/app.log` (5,000 lines in the practice log).
2. `analyze.sh` reads `logs/app.log` and writes a summary to `report.txt`.
3. `analyze.py` reads the same log and writes a summary to `report-py.txt`.
4. logrotate **rotates and compresses** the log into `logs/app.log.1.gz`.
5. Both scripts can read the rotated `.gz` file as well, so old logs stay analyzable.

## How to run
1. Create the practice log (5,000 lines):
   ```
   python3 make_big_log.py
   ```
2. Run the Bash analyzer (report saved to `report.txt`):
   ```
   chmod +x analyze.sh
   ./analyze.sh logs/app.log
   ```
3. Run the Python analyzer (report saved to `report-py.txt`):
   ```
   python3 analyze.py logs/app.log
   ```
4. Read a compressed log with either script:
   ```
   ./analyze.sh logs/app.log.1.gz
   python3 analyze.py logs/app.log.1.gz
   ```
5. Run a small test with a known answer (20 lines: 10 INFO, 5 WARNING, 5 ERROR):
   ```
   ./analyze.sh sample.log
   ```
6. (Optional) Rotate a log with logrotate. Rehearse first, then run for real:
   ```
   logrotate -d rotate-demo.conf
   logrotate -s logs/rotate.state rotate-demo.conf
   ```

## Troubleshooting
Each entry follows the same pattern: what I changed, what I saw, how I
read it, and how I fixed it.

**1. logrotate refused to run: "insecure permissions"**
- What I changed: ran `logrotate` with `sudo` on a log inside my home folder.
- What I saw: a message saying it skipped the file because the parent directory has insecure permissions.
- How I read it: logrotate is strict about folder ownership. Root working on a file in a user's folder looks unsafe to it.
- How I fixed it: ran the same command again without `sudo`.

**2. The dry run said the log did not need rotating**
- What I changed: used `size 1k` on a `demo.log` copied from the 20-line `sample.log`.
- What I saw: `logrotate -d` considered the file but did not say it needed rotating.
- How I read it: the file was under 1 KB, so the `size` rule was not triggered.
- How I fixed it: appended `sample.log` to `demo.log` until `ls -l` showed more than 1024 bytes, then re-ran the dry run.

**3. The logrotate config would not load**
- What I changed: typed the path to `demo.log` by hand in `rotate-demo.conf`.
- What I saw: an error naming the file and a line number.
- How I read it: logrotate points at the exact line it could not understand, usually a wrong path, a missing `{` or `}`, or `YOURNAME` left in place.
- How I fixed it: opened the config at that line, corrected the path using my `whoami` output, and checked both braces.

**4. A compressed log gave garbage instead of lines**
- What I changed: pointed an analyzer at `app.log.1.gz` before it handled gzip.
- What I saw: unreadable output or wrong counts.
- How I read it: a `.gz` file is binary, so plain text tools cannot read it directly.
- How I fixed it: used `zcat` in the Bash script and Python's `gzip.open` in the Python script, chosen by checking the file extension.

## What I learned
- Logs grow forever unless something rotates them. Rotation keeps the disk
  from filling up, and compressing old copies saves space.
- logrotate is driven by a small config: which file, when to rotate (`size`,
  `daily`, `weekly`), how many copies to keep (`rotate`), and whether to `compress`.
- Always rehearse with `logrotate -d` first. It explains what would happen
  and changes nothing.
- grep, awk, sort, uniq and cut can be chained with pipes to turn thousands of
  lines into a short report. Python's `Counter` does the same counting more readably.
- Test with a small file that has a known answer (my 20-line `sample.log`)
  before trusting the tool on 5,000 lines.
- Good tools check their input and fail with a clear message instead of a
  confusing crash.
- Reading real error messages carefully is faster than guessing.
