#!/usr/bin/env python3
"""Main build script for TTRPG PDF generation."""

import sys
import logging
import argparse
import subprocess
from pathlib import Path
from typing import Optional

from converter.config_loader import ConfigLoader
from converter.ollama_client import OllamaClient
from converter.md_converter import MDtoLaTeXConverter
from converter.logging_setup import setup_logging

logger = logging.getLogger(__name__)


def setup_argparse():
    """Setup command-line arguments."""
    parser = argparse.ArgumentParser(
        description='Build TTRPG PDF from Markdown files',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        '--config',
        default='.env',
        help='Path to .env configuration file (default: .env)'
    )
    parser.add_argument(
        '--file',
        help='Convert single file instead of all files'
    )
    parser.add_argument(
        '--docker',
        action='store_true',
        help='Use Docker for LaTeX compilation'
    )
    parser.add_argument(
        '--skip-validation',
        action='store_true',
        help='Skip validation before conversion'
    )
    parser.add_argument(
        '--output-pdf',
        help='Output PDF file path'
    )
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Verbose output'
    )

    return parser.parse_args()


def main():
    """Main build script."""
    args = setup_argparse()

    # Load configuration
    try:
        config_loader = ConfigLoader(args.config)
        config = config_loader.load()
    except Exception as e:
        # Basic logging before config is loaded
        logging.basicConfig(level=logging.INFO)
        logger.error(f"Failed to load config: {e}")
        return 1

    # Setup logging from config
    setup_logging(config, verbose=args.verbose)
    logger.info("Loading configuration...")

    # Get file list
    if args.file:
        files_to_process = [args.file]
    else:
        files_to_process = config.get('files', [])

    if not files_to_process:
        logger.error("No files to process")
        return 1

    logger.info(f"Processing {len(files_to_process)} file(s)")

    # Validate files first (optional)
    if not args.skip_validation:
        logger.info("Running validation...")
        try:
            from validator.validate import MDValidator
            validator = MDValidator(config)
            validator.validate_all_files()

            if validator.get_report().errors > 0:
                logger.warning("Validation found errors!")
                # Continue anyway, but warn user
        except Exception as e:
            logger.warning(f"Validation failed: {e}")

    # Initialize converter
    api_config = config.get('api', {})
    try:
        ollama_client = OllamaClient(
            url=api_config['url'],
            model=api_config['model'],
            temperature=api_config['temperature'],
            timeout=api_config.get('response_timeout_seconds', 120)
        )

        # Check health
        if not ollama_client.health_check():
            logger.error("Ollama API is not reachable")
            return 1

    except Exception as e:
        logger.error(f"Failed to initialize Ollama client: {e}")
        return 1

    # Initialize converter with configured parameters
    max_input_tokens = config_loader.get('api.max_input_tokens', 4096)
    system_prompt = config_loader.get('api.system_prompt', "")
    converter = MDtoLaTeXConverter(ollama_client, max_input_tokens=max_input_tokens, system_prompt=system_prompt)

    # Prepare output directories
    build_dir = Path(config['paths']['build'])
    output_dir = build_dir / 'output'
    output_dir.mkdir(parents=True, exist_ok=True)

    # Convert files to separate .tex files
    chapter_files = []
    try:
        for idx, filepath in enumerate(files_to_process):
            path = Path(filepath)
            if not path.exists():
                logger.warning(f"File not found: {filepath}")
                continue

            logger.info(f"Converting {path.name}...")
            latex_chunk = converter.convert_file(filepath)

            # Save to individual chapter file
            chapter_name = f"chapter_{idx:02d}.tex"
            chapter_path = output_dir / chapter_name
            with open(chapter_path, 'w', encoding='utf-8') as f:
                f.write(latex_chunk)

            chapter_files.append(chapter_name)
            logger.info(f"  ✓ Saved to {chapter_path.relative_to(build_dir)}")

        logger.info(f"Conversion completed: {len(chapter_files)} files converted")

    except Exception as e:
        logger.error(f"Conversion failed: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1

    # Create output.tex that includes all chapter files
    output_tex = build_dir / 'output.tex'
    logger.info(f"Creating output.tex: {output_tex}")

    try:
        # Read template (preamble)
        template_path = Path(config['latex']['template'])
        with open(template_path, 'r', encoding='utf-8') as f:
            template = f.read()

        # Remove \end{document} from template if present (we'll add it at the end)
        import re
        template = re.sub(r'\\end\s*\{document\}\s*', '', template)
        template = template.rstrip()

        # Build content that includes all chapter files
        includes = []
        for chapter_file in chapter_files:
            # Use \input for including chapter files (no page breaks)
            includes.append(f"\\input{{output/{chapter_file}}}")

        includes_text = '\n'.join(includes)

        # Create full output.tex
        full_tex = f"{template}\n\n{includes_text}\n\n\\end{{document}}\n"

        # Write output.tex
        with open(output_tex, 'w', encoding='utf-8') as f:
            f.write(full_tex)

    except Exception as e:
        logger.error(f"Failed to write LaTeX file: {e}")
        return 1

    # Compile to PDF
    pdf_path = args.output_pdf or config['paths']['output_pdf']
    logger.info(f"Compiling to PDF: {pdf_path}")

    try:
        if args.docker or config['latex'].get('use_docker', False):
            result = _compile_with_docker(build_dir, output_tex, config)
        else:
            result = _compile_with_xelatex(output_tex, build_dir)

        if result != 0:
            logger.error("LaTeX compilation failed")
            return 1

        logger.info(f"✅ PDF generated: {pdf_path}")
        return 0

    except Exception as e:
        logger.error(f"Compilation failed: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


def _compile_with_xelatex(tex_file: Path, output_dir: Path) -> int:
    """Compile using local xelatex.

    Args:
        tex_file: Path to .tex file
        output_dir: Output directory for PDF

    Returns:
        Return code (0 = success)
    """
    logger.info("Compiling with xelatex (local)...")

    cmd = [
        'xelatex',
        '-interaction=nonstopmode',
        f'-output-directory={output_dir}',
        str(tex_file)
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, timeout=120)
        if result.returncode != 0:
            logger.error(f"xelatex failed:\n{result.stderr.decode()}")
        return result.returncode
    except FileNotFoundError:
        logger.error("xelatex not found. Install texlive or use --docker")
        return 1


def _compile_with_docker(build_dir: Path, tex_file: Path, config: dict) -> int:
    """Compile using Docker.

    Args:
        build_dir: Build directory
        tex_file: Path to .tex file
        config: Configuration dictionary

    Returns:
        Return code (0 = success)
    """
    logger.info("Compiling with Docker...")

    # Make sure build directory is absolute
    build_dir = build_dir.resolve()
    tex_file = tex_file.resolve()

    docker_image = config['latex'].get('docker_image', 'blang/latex:ubuntu')

    cmd = [
        'docker', 'run', '--rm',
        '-v', f'{build_dir}:/data/build',
        docker_image,
        'xelatex',
        '-interaction=nonstopmode',
        '-output-directory=/data/build',
        f'/data/build/{tex_file.name}'
    ]

    try:
        logger.info(f"Running: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, timeout=300)
        if result.returncode != 0:
            logger.error(f"Docker xelatex failed:\n{result.stderr.decode()}")
        return result.returncode
    except FileNotFoundError:
        logger.error("Docker not found. Install Docker or use local xelatex")
        return 1


if __name__ == '__main__':
    sys.exit(main())
