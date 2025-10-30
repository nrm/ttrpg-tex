"""Main markdown validator for TTRPG content."""

import json
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime

from validator.rules import ValidationRules, Issue, IssueSeverity
from converter.config_loader import ConfigLoader
from converter.ollama_client import OllamaClient


logger = logging.getLogger(__name__)


@dataclass
class ValidationReport:
    """Validation report summary."""
    timestamp: str
    files_checked: int
    total_issues: int
    errors: int
    warnings: int
    infos: int
    issues: List[Dict[str, Any]]
    llm_validations: int
    llm_errors: int


class MDValidator:
    """Markdown validator for TTRPG content."""

    def __init__(self, config: Dict[str, Any]):
        """Initialize validator.

        Args:
            config: Configuration dictionary from config.yaml
        """
        self.config = config
        self.validation_config = config.get('validation', {})
        self.files_order = config.get('files', [])
        self.issues: List[Issue] = []
        self.files_validated = 0  # Counter for actually validated files
        self.llm_client: Optional[OllamaClient] = None
        self.llm_validations_count = 0
        self.llm_errors_count = 0

        # Initialize LLM client if needed
        if self.validation_config.get('llm_validate_tables') or \
           self.validation_config.get('llm_validate_stat_blocks'):
            api_config = config.get('api', {})
            self.llm_client = OllamaClient(
                url=api_config['url'],
                model=api_config['model'],
                temperature=api_config['temperature'],
                timeout=api_config.get('response_timeout_seconds', 120)
            )

    def validate_file(self, filepath: str, auto_fix: bool = False) -> List[Issue]:
        """Validate single markdown file.

        Args:
            filepath: Path to markdown file
            auto_fix: Whether to suggest auto-fixes

        Returns:
            List of issues found
        """
        path = Path(filepath)
        if not path.exists():
            logger.error(f"File not found: {filepath}")
            return []

        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()

        logger.info(f"Validating: {filepath}")
        file_issues = []
        self.files_validated += 1  # Increment counter for validated file

        # Run all non-LLM rules
        if self.validation_config.get('check_headers_hierarchy'):
            file_issues.extend(ValidationRules.check_header_hierarchy(content, filepath))

        if self.validation_config.get('check_hex_codes'):
            file_issues.extend(ValidationRules.check_hex_codes(content, filepath))

        if self.validation_config.get('check_tables_structure'):
            file_issues.extend(ValidationRules.check_table_structure(content, filepath))

        if self.validation_config.get('check_dice_notation', True):
            file_issues.extend(ValidationRules.check_dice_notation(content, filepath))

        if self.validation_config.get('check_stat_blocks', True):
            file_issues.extend(ValidationRules.check_stat_block_completeness(content, filepath))

        # Run LLM validations if enabled
        if self.llm_client:
            if self.validation_config.get('llm_validate_tables'):
                llm_issues = self._validate_tables_with_llm(content, filepath)
                file_issues.extend(llm_issues)

        self.issues.extend(file_issues)
        logger.info(f"Found {len(file_issues)} issues in {filepath}")

        return file_issues

    def validate_all_files(self) -> List[Issue]:
        """Validate all files in configured order.

        Returns:
            List of all issues found
        """
        for filepath in self.files_order:
            self.validate_file(filepath)

        return self.issues

    def _validate_tables_with_llm(self, content: str, filename: str) -> List[Issue]:
        """Use LLM to validate complex table structures.

        Args:
            content: File content
            filename: Source filename

        Returns:
            List of issues found by LLM
        """
        if not self.llm_client:
            return []

        issues = []

        # Extract tables from content
        tables = self._extract_tables(content)
        if not tables:
            return issues

        logger.info(f"Validating {len(tables)} tables with LLM")

        for idx, (table_text, line_start) in enumerate(tables):
            # Skip very small tables
            if table_text.count('\n') < 2:
                continue

            try:
                # Prepare LLM prompt
                prompt = self._create_table_validation_prompt(table_text)
                system = "You are a markdown and table structure validator for TTRPG content."

                # Call LLM
                response = self.llm_client.generate(prompt, system)
                self.llm_validations_count += 1

                # Parse LLM response
                validation_result = self._parse_llm_response(response['response'])

                if validation_result.get('has_issues'):
                    for error in validation_result.get('errors', []):
                        issues.append(Issue(
                            severity=IssueSeverity.WARNING,
                            rule="llm_table_validation",
                            message=error,
                            location={
                                "file": filename,
                                "line": line_start,
                                "context": table_text[:100]
                            },
                            suggestion=validation_result.get('suggestion', '')
                        ))

            except Exception as e:
                logger.warning(f"LLM validation failed for table {idx}: {e}")
                self.llm_errors_count += 1

        return issues

    @staticmethod
    def _extract_tables(content: str) -> List[tuple]:
        """Extract markdown tables from content.

        Ignores code blocks (``` ... ```) to avoid false positives.

        Returns:
            List of (table_text, line_number) tuples
        """
        tables = []
        lines = content.split('\n')
        in_table = False
        in_code_block = False
        table_start = 0
        table_lines = []

        for line_num, line in enumerate(lines):
            # Track code blocks
            if line.strip().startswith('```'):
                in_code_block = not in_code_block
                continue

            # Skip table detection inside code blocks
            if in_code_block:
                continue

            # Table detection (outside code blocks)
            if '|' in line:
                if not in_table:
                    in_table = True
                    table_start = line_num
                    table_lines = [line]
                else:
                    table_lines.append(line)
            else:
                if in_table and table_lines:
                    # End of table
                    table_text = '\n'.join(table_lines)
                    tables.append((table_text, table_start + 1))
                    in_table = False
                    table_lines = []

        # Handle last table
        if in_table and table_lines:
            table_text = '\n'.join(table_lines)
            tables.append((table_text, table_start + 1))

        return tables

    @staticmethod
    def _create_table_validation_prompt(table_text: str) -> str:
        """Create LLM prompt for table validation.

        Args:
            table_text: Table markdown text

        Returns:
            LLM prompt
        """
        return f"""Analyze this Markdown table for structural errors and TTRPG content quality:

{table_text}

Check for:
1. Inconsistent column counts across rows
2. Missing table separator line (with dashes)
3. Proper alignment markers (:--- | ---: | :---:)
4. Empty or malformed cells
5. TTRPG-specific issues (inconsistent dice notation, missing stat fields)

Respond with JSON:
{{
  "has_issues": true/false,
  "errors": ["list of errors found"],
  "suggestion": "main fix suggestion",
  "severity": "error|warning|info"
}}"""

    @staticmethod
    def _parse_llm_response(response_text: str) -> Dict[str, Any]:
        """Parse LLM response.

        Args:
            response_text: Raw response from LLM

        Returns:
            Parsed result dictionary with keys: has_issues, errors, suggestion, severity
        """
        try:
            # Try to extract JSON from response
            import re
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                parsed = json.loads(json_match.group(0))
                # Ensure 'suggestion' is a string (not array)
                if 'suggestions' in parsed and isinstance(parsed['suggestions'], list):
                    parsed['suggestion'] = parsed['suggestions'][0] if parsed['suggestions'] else ""
                    del parsed['suggestions']
                if 'suggestion' not in parsed:
                    parsed['suggestion'] = ""
                return parsed
        except (json.JSONDecodeError, AttributeError):
            pass

        # Fallback parsing
        return {
            "has_issues": "error" in response_text.lower() or "issue" in response_text.lower(),
            "errors": [line.strip() for line in response_text.split('\n') if line.strip()],
            "suggestion": "",
            "severity": "warning"
        }

    def get_report(self) -> ValidationReport:
        """Generate validation report.

        Returns:
            ValidationReport object
        """
        error_count = sum(1 for issue in self.issues if issue.severity == IssueSeverity.ERROR)
        warning_count = sum(1 for issue in self.issues if issue.severity == IssueSeverity.WARNING)
        info_count = sum(1 for issue in self.issues if issue.severity == IssueSeverity.INFO)

        return ValidationReport(
            timestamp=datetime.now().isoformat(),
            files_checked=self.files_validated,  # Use actual count, not config list
            total_issues=len(self.issues),
            errors=error_count,
            warnings=warning_count,
            infos=info_count,
            issues=[issue.to_dict() for issue in self.issues],
            llm_validations=self.llm_validations_count,
            llm_errors=self.llm_errors_count
        )

    def save_report(self, filepath: str):
        """Save validation report to JSON file.

        Args:
            filepath: Output file path
        """
        report = self.get_report()
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(asdict(report), f, ensure_ascii=False, indent=2)
        logger.info(f"Report saved to: {filepath}")

    def print_summary(self):
        """Print validation summary to console."""
        report = self.get_report()
        print("\n" + "=" * 70)
        print(f"VALIDATION REPORT - {report.timestamp}")
        print("=" * 70)
        print(f"Files checked: {report.files_checked}")
        print(f"Total issues: {report.total_issues}")
        print(f"  🔴 Errors:   {report.errors}")
        print(f"  🟡 Warnings: {report.warnings}")
        print(f"  🔵 Info:     {report.infos}")

        if self.llm_client:
            print(f"\nLLM Validations: {report.llm_validations} (errors: {report.llm_errors})")

        if self.issues:
            print("\nDetailed Issues:")
            print("-" * 70)
            for issue in self.issues[:20]:  # Show first 20
                print(f"\n{issue}")

            if len(self.issues) > 20:
                print(f"\n... and {len(self.issues) - 20} more issues")

        print("\n" + "=" * 70)
