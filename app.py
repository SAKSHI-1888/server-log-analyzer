"""Command-line entry point for the Server Log Analyzer."""
import argparse
from log_analyzer import analyze_file, export_csv

def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze timestamped server logs and export a CSV summary.")
    parser.add_argument("logfile", help="Path to the input .log or .txt file")
    parser.add_argument("--output", default="report.csv", help="CSV output path (default: report.csv)")
    args = parser.parse_args()
    try:
        report = analyze_file(args.logfile)
        export_csv(report, args.output)
    except OSError as exc:
        parser.error(str(exc))
    print(f"Valid entries: {report['total_entries']}")
    print(f"Malformed lines: {report['malformed_lines']}")
    print("\nCounts by level:")
    for level, count in sorted(report["counts"].items()):
        print(f"  {level:<8} {count}")
    print("\nMost frequent errors:")
    if report["top_errors"]:
        for message, count in report["top_errors"]:
            print(f"  {count:>3}  {message}")
    else:
        print("  No errors found.")
    print(f"\nCSV report written to: {args.output}")

if __name__ == "__main__":
    main()
