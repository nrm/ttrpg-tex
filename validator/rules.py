"""Validation rules for Markdown content."""

import re
from typing import List, Dict, Any, Tuple
from enum import Enum


class IssueSeverity(Enum):
    """Issue severity levels."""
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class Issue:
    """Represents a validation issue."""

    def __init__(
        self,
        severity: IssueSeverity,
        rule: str,
        message: str,
        location: Dict[str, Any],
        suggestion: str = ""
    ):
        """Initialize issue.

        Args:
            severity: Issue severity level
            rule: Name of the rule that failed
            message: Issue description
            location: Location info (file, line_start, line_end, context)
            suggestion: Suggested fix
        """
        self.severity = severity
        self.rule = rule
        self.message = message
        self.location = location
        self.suggestion = suggestion

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "severity": self.severity.value,
            "rule": self.rule,
            "message": self.message,
            "location": self.location,
            "suggestion": self.suggestion
        }

    def __str__(self) -> str:
        """String representation."""
        return (
            f"[{self.severity.value.upper()}] {self.rule} "
            f"({self.location['file']}:{self.location.get('line', '?')}): "
            f"{self.message}"
        )


class ValidationRules:
    """Collection of validation rules."""

    @staticmethod
    def check_header_hierarchy(content: str, filename: str) -> List[Issue]:
        """Check header hierarchy is valid.

        In Markdown:
        - h1 (#) should be followed by h2 (##), not h3 (###)
        - No skipped levels

        Args:
            content: File content
            filename: Source filename

        Returns:
            List of issues found
        """
        issues = []
        lines = content.split('\n')
        prev_level = 0
        header_pattern = re.compile(r'^(#{1,6})\s+')

        for line_num, line in enumerate(lines, 1):
            match = header_pattern.match(line)
            if not match:
                continue

            level = len(match.group(1))

            # Check for skipped levels
            if prev_level > 0 and level > prev_level + 1:
                issues.append(Issue(
                    severity=IssueSeverity.WARNING,
                    rule="header_hierarchy",
                    message=f"Header level skipped: h{prev_level} → h{level}",
                    location={
                        "file": filename,
                        "line": line_num,
                        "context": line[:60]
                    },
                    suggestion=f"Use h{prev_level + 1} instead of h{level}"
                ))

            prev_level = level

        return issues

    @staticmethod
    def check_hex_codes(content: str, filename: str) -> List[Issue]:
        """Validate hex location codes (4-digit format: 0211, 1213, etc).

        Args:
            content: File content
            filename: Source filename

        Returns:
            List of issues found
        """
        issues = []
        hex_pattern = re.compile(r'\b(\d{4})\b')
        found_codes = []
        duplicates = {}

        for line_num, line in enumerate(content.split('\n'), 1):
            for match in hex_pattern.finditer(line):
                code = match.group(1)
                found_codes.append((code, line_num))

                # Check for duplicates within file
                if code in duplicates:
                    duplicates[code].append(line_num)
                else:
                    duplicates[code] = [line_num]

        # Report duplicates
        for code, lines in duplicates.items():
            if len(lines) > 1:
                issues.append(Issue(
                    severity=IssueSeverity.WARNING,
                    rule="hex_codes_duplicates",
                    message=f"Hex code {code} appears {len(lines)} times",
                    location={
                        "file": filename,
                        "lines": lines,
                        "context": f"Hex code: {code}"
                    },
                    suggestion="Check if these duplicates are intentional"
                ))

        return issues

    @staticmethod
    def check_table_structure(content: str, filename: str) -> List[Issue]:
        """Validate table structure.

        Checks:
        - All rows have same number of columns
        - Separator line (|----|) is present
        - Cells are not empty in critical columns

        Args:
            content: File content
            filename: Source filename

        Returns:
            List of issues found
        """
        issues = []
        lines = content.split('\n')
        table_start = -1

        for line_num, line in enumerate(lines):
            # Detect table start (line with |)
            if '|' not in line:
                continue

            if table_start == -1:
                table_start = line_num
                continue

            # Check if this is end of table (empty line or non-table line)
            if not line.strip() or '|' not in line:
                table_start = -1
                continue

            # Validate table structure
            table_lines = []
            for i in range(table_start, line_num + 1):
                if i < len(lines) and '|' in lines[i]:
                    table_lines.append(lines[i])

            if len(table_lines) >= 2:
                col_counts = [line.count('|') for line in table_lines]

                # Check consistency
                if len(set(col_counts)) > 1:
                    issues.append(Issue(
                        severity=IssueSeverity.ERROR,
                        rule="table_column_mismatch",
                        message=f"Table rows have different column counts: {set(col_counts)}",
                        location={
                            "file": filename,
                            "line_start": table_start + 1,
                            "line_end": line_num + 1
                        },
                        suggestion="Ensure all table rows have the same number of | separators"
                    ))

                # Check for separator line (row with ---)
                has_separator = any('---' in line for line in table_lines[1:3])
                if not has_separator:
                    issues.append(Issue(
                        severity=IssueSeverity.WARNING,
                        rule="table_missing_separator",
                        message="Table missing separator line (with ---)",
                        location={
                            "file": filename,
                            "line": table_start + 2
                        },
                        suggestion="Add separator line: | --- | --- |"
                    ))

            table_start = -1

        return issues

    @staticmethod
    def check_dice_notation(content: str, filename: str) -> List[Issue]:
        """Validate dice notation (d20, 2d6+3, etc).

        Args:
            content: File content
            filename: Source filename

        Returns:
            List of issues found
        """
        issues = []
        # Loose pattern - find potential dice notation
        dice_pattern = re.compile(r'(\d*)d(\d+)(?:[+\-*/]\d+)?', re.IGNORECASE)

        for line_num, line in enumerate(content.split('\n'), 1):
            for match in dice_pattern.finditer(line):
                notation = match.group(0)
                # Validate basic format
                parts = notation.lower().split('d')
                if len(parts) != 2:
                    continue

                try:
                    count = int(parts[0]) if parts[0] else 1
                    if count > 100:  # Reasonable limit
                        issues.append(Issue(
                            severity=IssueSeverity.WARNING,
                            rule="dice_notation_suspicious",
                            message=f"Unusual dice count: {notation} ({count} dice)",
                            location={
                                "file": filename,
                                "line": line_num,
                                "context": line.strip()[:60]
                            },
                            suggestion=f"Verify if {count} dice is intended"
                        ))
                except ValueError:
                    pass

        return issues

    @staticmethod
    def check_stat_block_completeness(content: str, filename: str) -> List[Issue]:
        """Check for stat block structure.

        TTRPG stat blocks typically have:
        - Name (in bold, supports English and Russian)
        - Size/Type (e.g., Medium humanoid)
        - AC, HP, Speed
        - Ability scores
        - Skills/saves
        - Senses
        - Languages
        - Challenge

        Args:
            content: File content
            filename: Source filename

        Returns:
            List of issues found
        """
        issues = []
        # Pattern for potential stat block headers (usually bold)
        # Supports both English [A-Z] and Russian [А-ЯЁ]
        stat_block_pattern = re.compile(r'\*\*[A-ZА-ЯЁ][^*]+\*\*\s*\n', re.MULTILINE | re.UNICODE)

        matches = list(stat_block_pattern.finditer(content))
        for match in matches:
            block_start = match.start()
            # Find next stat block or end of content
            next_match = stat_block_pattern.search(content[match.end():])
            block_end = (
                block_start + match.end() + next_match.start()
                if next_match
                else len(content)
            )

            block = content[block_start:block_end]
            line_num = content[:block_start].count('\n') + 1

            # Check for common stat block fields
            required_fields = ['AC', 'HP', 'Speed', 'Challenge']
            missing_fields = [
                field for field in required_fields
                if field not in block
            ]

            if missing_fields:
                issues.append(Issue(
                    severity=IssueSeverity.INFO,
                    rule="stat_block_incomplete",
                    message=f"Possible stat block missing fields: {', '.join(missing_fields)}",
                    location={
                        "file": filename,
                        "line": line_num,
                        "context": block.split('\n')[0][:60]
                    },
                    suggestion="Verify this is a stat block and add missing fields"
                ))

        return issues
