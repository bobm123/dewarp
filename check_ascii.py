#!/usr/bin/env python3
"""
Check documentation files for non-ASCII characters.

This script helps maintain ASCII-only documentation to prevent
encoding issues when viewing files in different editors/terminals.
"""

import sys
import io
from pathlib import Path

# Force UTF-8 output on Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


def check_file_for_non_ascii(file_path):
    """
    Check a file for non-ASCII characters.

    Returns a list of tuples: (line_number, column, character, line_text)
    """
    issues = []

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, start=1):
                for col, char in enumerate(line, start=1):
                    if ord(char) > 127:
                        issues.append((line_num, col, char, line.rstrip()))
    except Exception as e:
        print(f"Error reading {file_path}: {e}", file=sys.stderr)
        return None

    return issues


def main():
    """Check all documentation files for non-ASCII characters."""

    # Files to check
    doc_patterns = ['*.md', '*.txt']

    project_root = Path(__file__).parent.parent
    all_issues = {}

    for pattern in doc_patterns:
        for file_path in project_root.glob(pattern):
            issues = check_file_for_non_ascii(file_path)
            if issues is None:
                continue
            if issues:
                all_issues[file_path] = issues

    # Report results
    if not all_issues:
        print("✓ All documentation files use ASCII characters only.")
        return 0

    print("Non-ASCII characters found in documentation files:")
    print()

    for file_path, issues in all_issues.items():
        print(f"{file_path}:")
        for line_num, col, char, line_text in issues:
            char_code = f"U+{ord(char):04X}"
            print(f"  Line {line_num}, col {col}: '{char}' ({char_code})")
            print(f"    {line_text}")
        print()

    print(f"Total: {sum(len(issues) for issues in all_issues.values())} non-ASCII characters in {len(all_issues)} files")
    return 1


if __name__ == '__main__':
    sys.exit(main())
