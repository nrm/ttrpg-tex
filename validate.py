#!/usr/bin/env python3
"""Main script to validate TTRPG markdown files."""

import sys
import logging
import argparse
from pathlib import Path

from converter.config_loader import ConfigLoader
from converter.logging_setup import setup_logging
from validator.validate import MDValidator

logger = logging.getLogger(__name__)


def setup_argparse():
    """Setup command-line arguments."""
    parser = argparse.ArgumentParser(
        description='Validate TTRPG markdown files',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        '--config',
        default='.env',
        help='Path to .env configuration file (default: .env)'
    )
    parser.add_argument(
        '--file',
        help='Validate single file instead of all files'
    )
    parser.add_argument(
        '--llm',
        action='store_true',
        help='Enable LLM-assisted validation'
    )
    parser.add_argument(
        '--check-health',
        action='store_true',
        help='Check Ollama API health and exit'
    )
    parser.add_argument(
        '--output',
        default='build/validation_report.json',
        help='Output report path (default: build/validation_report.json)'
    )
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Verbose output'
    )

    return parser.parse_args()


def main():
    """Main validation script."""
    args = setup_argparse()

    # Load configuration
    try:
        config_loader = ConfigLoader(args.config)
        config = config_loader.load()
    except FileNotFoundError as e:
        # Basic logging before config is loaded
        logging.basicConfig(level=logging.INFO)
        logger.error(f"Configuration error: {e}")
        return 1
    except Exception as e:
        logging.basicConfig(level=logging.INFO)
        logger.error(f"Failed to load config: {e}")
        return 1

    # Setup logging from config
    setup_logging(config, verbose=args.verbose)
    logger.info("Loading configuration...")

    # Enable/disable LLM validation
    if args.llm:
        logger.info("LLM validation enabled")
        config['validation']['llm_validate_tables'] = True
        config['validation']['llm_validate_stat_blocks'] = True

    # Initialize validator
    validator = MDValidator(config)

    # Check API health if requested
    if args.check_health:
        if validator.llm_client:
            logger.info("Checking Ollama API health...")
            is_healthy = validator.llm_client.health_check()
            if is_healthy:
                print("✅ Ollama API is healthy")
                return 0
            else:
                print("❌ Ollama API is unreachable")
                return 1
        else:
            print("❌ LLM client not configured")
            return 1

    # Run validation
    try:
        if args.file:
            logger.info(f"Validating single file: {args.file}")
            validator.validate_file(args.file)
        else:
            logger.info(f"Validating {len(validator.files_order)} files...")
            validator.validate_all_files()

        # Print summary
        validator.print_summary()

        # Save report
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        validator.save_report(str(output_path))

        # Return appropriate exit code
        report = validator.get_report()
        if report.errors > 0:
            return 1  # Errors found
        elif report.warnings > 0:
            return 0  # Warnings only, but success
        else:
            return 0  # All good

    except Exception as e:
        logger.error(f"Validation failed: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
