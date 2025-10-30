#!/usr/bin/env python3
"""Main build script for TTRPG PDF generation."""

import sys
import logging
import argparse
import subprocess
from pathlib import Path
from typing import Optional

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(asctime)s - %(name)s - %(message)s'
)
logger = logging.getLogger(__name__)

from converter.config_loader import ConfigLoader
from converter.ollama_client import OllamaClient
from converter.md_converter import MDtoLaTeXConverter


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

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    # Load configuration
    logger.info("Loading configuration...")
    try:
        config_loader = ConfigLoader(args.config)
        config = config_loader.load()
    except Exception as e:
        logger.error(f"Failed to load config: {e}")
        return 1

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

    # Convert files
    latex_content = ""
    try:
        for filepath in files_to_process:
            path = Path(filepath)
            if not path.exists():
                logger.warning(f"File not found: {filepath}")
                continue

            latex_chunk = converter.convert_file(filepath)
            latex_content += "\n" + latex_chunk + "\n"

        logger.info("Conversion completed")

    except Exception as e:
        logger.error(f"Conversion failed: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1

    # Prepare LaTeX document
    build_dir = Path(config['paths']['build'])
    build_dir.mkdir(parents=True, exist_ok=True)

    output_tex = build_dir / 'output.tex'
    logger.info(f"Writing LaTeX: {output_tex}")

    try:
        # Read template
        template_path = Path(config['latex']['template'])
        with open(template_path, 'r', encoding='utf-8') as f:
            template = f.read()

        # Clean up LaTeX content from duplicate preamble commands
        import re
        clean_content = latex_content
        # Remove any \documentclass declarations
        clean_content = re.sub(r'\\documentclass\s*\{[^}]*\}', '', clean_content, flags=re.MULTILINE)
        # Remove any \usepackage commands (should be in template) - handle nested braces
        clean_content = re.sub(r'\\usepackage\s*(?:\[[^\]]*\])?\s*\{[^}]*\}', '', clean_content, flags=re.MULTILINE)
        # Remove any \geometry or other preamble commands
        clean_content = re.sub(r'\\geometry\s*\{[^}]*\}', '', clean_content, flags=re.MULTILINE)
        # Remove any duplicate \begin{document}
        clean_content = re.sub(r'\\begin\s*\{document\}', '', clean_content, flags=re.MULTILINE)
        # Remove any \end{document} to avoid duplication
        clean_content = re.sub(r'\\end\s*\{document\}', '', clean_content, flags=re.MULTILINE)
        # Remove maketitle command
        clean_content = re.sub(r'\\maketitle', '', clean_content, flags=re.MULTILINE)
        # Clean up lines with only LaTeX preamble (title, author, date at beginning of content)
        lines = clean_content.split('\n')
        filtered_lines = []
        for line in lines:
            # Skip lines that are just preamble commands
            if re.match(r'\s*(\\title|\\author|\\date|\\usepackage|\\documentclass)\s*', line):
                continue
            filtered_lines.append(line)
        clean_content = '\n'.join(filtered_lines)
        # Clean up multiple blank lines
        clean_content = re.sub(r'\n\n\n+', '\n\n', clean_content)
        # Clean up extra whitespace
        clean_content = clean_content.strip()

        # Insert content
        full_tex = template + '\n' + clean_content + '\n\\end{document}\n'

        # Write to build directory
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
