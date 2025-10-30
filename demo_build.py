#!/usr/bin/env python3
"""Demo build script showing the workflow without requiring Ollama."""

import logging
from pathlib import Path
from converter.config_loader import ConfigLoader

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    """Demo the build process."""
    logger.info("=== TTRPG LaTeX Build System Demo ===\n")

    # Load configuration
    logger.info("1. Loading configuration...")
    config_loader = ConfigLoader('config.yaml')
    config = config_loader.load()
    logger.info(f"   ✓ Config loaded")
    logger.info(f"   - Files to process: {len(config['files'])}")
    logger.info(f"   - LaTeX compiler: {config['latex']['compiler']}")
    logger.info(f"   - Use Docker: {config['latex']['use_docker']}\n")

    # Show validation results
    logger.info("2. Markdown validation results...")
    validation_report = Path('build/validation_report.json')
    if validation_report.exists():
        import json
        with open(validation_report) as f:
            report = json.load(f)
        logger.info(f"   ✓ Validation completed")
        logger.info(f"   - Files checked: {report['files_checked']}")
        logger.info(f"   - Issues found:")
        logger.info(f"     * Errors: {report['errors']}")
        logger.info(f"     * Warnings: {report['warnings']}")
        logger.info(f"     * Info: {report['infos']}")

        # Show sample issues
        if report['issues']:
            logger.info(f"\n   Top issues to fix:")
            for issue in report['issues'][:5]:
                logger.info(f"     • [{issue['severity']}] {issue['rule']}")
                logger.info(f"       {issue['message']}")
    else:
        logger.info("   ! Validation report not found, run 'python3 validate.py' first\n")

    # Show conversion workflow
    logger.info("\n3. Conversion workflow (when Ollama API is available)...")
    logger.info("""
    For each Markdown file:
    1. Read MD content
    2. Auto-fix common table issues
    3. Split into chunks (max 4000 chars each)
    4. Send each chunk to Ollama (gemma3:27b)
       Prompt: "Convert Markdown to LaTeX"
       System: TTRPG-specific conversion rules
    5. Combine LaTeX chunks
    6. Post-process for proper escaping and typography
    7. Insert into LaTeX template

    Current files to process:
    """)
    for i, file in enumerate(config['files'], 1):
        path = Path(file)
        if path.exists():
            size = path.stat().st_size
            logger.info(f"    {i}. {file} ({size:,} bytes)")
        else:
            logger.info(f"    {i}. {file} (not found)")

    # Show LaTeX compilation
    logger.info("""
    4. LaTeX compilation:
    """)
    logger.info("""
    Generate complete document:
    ├── Read template: templates/base.tex
    ├── Merge all converted LaTeX content
    ├── Write to: build/output.tex
    └── Compile with XeLaTeX (local or Docker)
       └── Output: build/output.pdf
    """)

    # Show next steps
    logger.info("\n5. Next steps:")
    logger.info("""
    ✓ Step 1: Validate MD files
       $ python3 validate.py

    ✓ Step 2: Fix critical issues
       - Table column mismatches (1 error found)
       - Missing table separators (13 warnings)
       - See: build/validation_report.json

    • Step 3: When Ollama is available, build PDF
       $ python3 build.py

       Or build single file:
       $ python3 build.py --file src/PointsOfLight-00.md

       With Docker:
       $ python3 build.py --docker
    """)

    logger.info("\n=== System Architecture ===\n")
    logger.info("""
    converter/
    ├── config_loader.py    - Load config.yaml
    ├── ollama_client.py    - API client for gemma3:27b
    └── md_converter.py     - MD → LaTeX conversion

    validator/
    ├── rules.py           - Validation rules
    └── validate.py        - Main validator

    templates/
    └── base.tex           - LaTeX document template

    Dockerfile             - Docker image for LaTeX compilation
    build.py              - Main build script
    validate.py           - Validation script
    """)


if __name__ == '__main__':
    main()
