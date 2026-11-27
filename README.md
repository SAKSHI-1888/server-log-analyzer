# Server Log Analyzer

A command-line Python tool that parses timestamped server logs, classifies severity levels, reports frequent errors, and exports a CSV summary.

## Features
- Parse timestamps and DEBUG, INFO, WARNING, ERROR and CRITICAL levels
- Count events by severity with hash-map based aggregation
- Identify frequent error messages
- Track malformed lines instead of silently accepting them
- Export a summary CSV report
- Unit tests using Python's standard library

## Log format
A valid line looks like this:

    2026-01-15 10:22:31 ERROR Database connection timed out

## Usage
Requires Python 3.10+ and no third-party packages.

    python app.py sample.log --output report.csv
    python -m unittest discover -s tests -v

The CLI prints totals by severity, malformed-line count and frequent errors. The CSV contains one row per severity and a row for malformed lines.

## Design
The parser validates timestamps and levels, uses collections.Counter for aggregation, and keeps parsing logic separate from the CLI for testability.
