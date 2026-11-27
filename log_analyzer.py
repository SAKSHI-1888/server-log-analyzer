"""Parse and summarize timestamped server log files."""
import csv
import re
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
LOG_PATTERN = re.compile(r"^(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) (?P<level>[A-Z]+) (?P<message>.+)$")

@dataclass(frozen=True)
class LogEntry:
    timestamp: datetime
    level: str
    message: str

def parse_line(line: str) -> LogEntry | None:
    """Return a parsed entry, or None for a malformed/unsupported line."""
    match = LOG_PATTERN.match(line.strip())
    if not match or match.group("level") not in LEVELS:
        return None
    try:
        timestamp = datetime.strptime(match.group("timestamp"), "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None
    return LogEntry(timestamp, match.group("level"), match.group("message"))

def analyze_file(file_path: str | Path) -> dict:
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Log file not found: {path}")
    counts: Counter[str] = Counter()
    errors: Counter[str] = Counter()
    malformed = 0
    total = 0
    with path.open("r", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            if not line.strip():
                continue
            entry = parse_line(line)
            if entry is None:
                malformed += 1
                continue
            total += 1
            counts[entry.level] += 1
            if entry.level in {"ERROR", "CRITICAL"}:
                errors[entry.message] += 1
    return {"total_entries": total, "counts": counts, "top_errors": errors.most_common(10), "malformed_lines": malformed}

def export_csv(report: dict, output_path: str | Path) -> None:
    with Path(output_path).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["level", "count"])
        for level in sorted(LEVELS):
            writer.writerow([level, report["counts"].get(level, 0)])
        writer.writerow(["MALFORMED", report["malformed_lines"]])
