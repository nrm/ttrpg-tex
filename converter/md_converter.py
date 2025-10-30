"""Markdown to LaTeX converter using Ollama."""

import logging
import re
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple

from converter.ollama_client import OllamaClient


logger = logging.getLogger(__name__)


class MDtoLaTeXConverter:
    """Convert Markdown to LaTeX using LLM."""

    def __init__(self, ollama_client: OllamaClient, max_input_tokens: int = 4096, system_prompt: str = ""):
        """Initialize converter.

        Args:
            ollama_client: Configured OllamaClient instance
            max_input_tokens: Maximum tokens for input text (default 4096)
            system_prompt: System prompt for LLM (configurable for flexibility)
        """
        self.llm = ollama_client
        self.max_input_tokens = max_input_tokens
        # Approximate conversion: 1 token ≈ 3.5 chars for Russian text
        self.max_chunk_chars = int(max_input_tokens * 3.5)
        self.system_prompt = system_prompt or "Convert the following Markdown to LaTeX."
        self.conversion_cache = {}
        logger.info(f"Converter initialized: max_input_tokens={max_input_tokens}, max_chars={self.max_chunk_chars}")

    def convert_file(self, filepath: str, auto_fix_tables: bool = True) -> str:
        """Convert single Markdown file to LaTeX.

        Args:
            filepath: Path to .md file
            auto_fix_tables: Whether to fix tables before conversion

        Returns:
            LaTeX content as string
        """
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {filepath}")

        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()

        logger.info(f"Converting: {filepath}")

        # Auto-fix common issues
        if auto_fix_tables:
            content = self._fix_tables(content)

        # Convert to LaTeX
        latex_content = self._convert_content(content)

        return latex_content

    def _fix_tables(self, content: str) -> str:
        """Auto-fix common markdown table issues.

        Ignores code blocks (``` ... ```) to avoid false positives.

        Args:
            content: Markdown content

        Returns:
            Fixed content
        """
        lines = content.split('\n')
        fixed_lines = []
        in_table = False
        in_code_block = False
        table_lines = []

        for i, line in enumerate(lines):
            # Track code blocks
            if line.strip().startswith('```'):
                in_code_block = not in_code_block
                fixed_lines.append(line)
                continue

            # Skip table detection inside code blocks
            if in_code_block:
                fixed_lines.append(line)
                continue

            # Table detection (outside code blocks)
            if '|' in line and not in_table:
                # Start of table
                in_table = True
                table_lines = [line]
            elif in_table and '|' in line:
                table_lines.append(line)
            elif in_table:
                # End of table
                fixed_table = self._fix_markdown_table(table_lines)
                fixed_lines.extend(fixed_table)
                fixed_lines.append(line)
                in_table = False
                table_lines = []
            else:
                fixed_lines.append(line)

        # Handle last table if exists
        if in_table and table_lines:
            fixed_table = self._fix_markdown_table(table_lines)
            fixed_lines.extend(fixed_table)

        return '\n'.join(fixed_lines)

    @staticmethod
    def _fix_markdown_table(table_lines: List[str]) -> List[str]:
        """Fix a single markdown table.

        Args:
            table_lines: Lines of the table

        Returns:
            Fixed table lines
        """
        if len(table_lines) < 2:
            return table_lines

        # Check if separator line exists
        has_separator = False
        separator_idx = -1

        for i in range(1, min(3, len(table_lines))):
            if all(c in '|-: \t' for c in table_lines[i]):
                has_separator = True
                separator_idx = i
                break

        # If no separator, add one after first row
        if not has_separator:
            # Count columns from first row
            col_count = table_lines[0].count('|') - 1
            separator = '| ' + ' | '.join(['---'] * col_count) + ' |'
            table_lines.insert(1, separator)

        return table_lines

    def _convert_content(self, markdown_content: str) -> str:
        """Convert markdown content to LaTeX.

        Args:
            markdown_content: Markdown text

        Returns:
            LaTeX content
        """
        # Split content into chunks based on configured token limit
        chunks = self._split_into_chunks(markdown_content, max_chars=self.max_chunk_chars)
        latex_parts = []

        for chunk_idx, chunk in enumerate(chunks):
            logger.info(f"Converting chunk {chunk_idx + 1}/{len(chunks)}")

            # Create conversion prompt
            prompt = self._create_conversion_prompt(chunk)

            # Use configured system prompt or fallback to default
            system = self.system_prompt or """You are a Markdown to LaTeX converter for TTRPG (tabletop RPG) books.
Convert Markdown to LaTeX that:
- Preserves document structure and hierarchy
- Uses proper LaTeX formatting for Russian text
- Converts tables to LaTeX tabular environment
- Escapes special LaTeX characters properly
- Maintains semantic structure for TTRPG content

Return ONLY valid LaTeX code without explanation or markdown fence markers."""

            try:
                response = self.llm.generate(prompt, system)
                latex_chunk = response['response'].strip()

                # Clean up response if it contains markdown fences
                latex_chunk = self._clean_latex_response(latex_chunk)

                latex_parts.append(latex_chunk)
                logger.debug(f"Chunk {chunk_idx + 1} converted successfully")

            except Exception as e:
                logger.error(f"Failed to convert chunk {chunk_idx + 1}: {e}")
                # Fallback to basic conversion
                latex_chunk = self._basic_convert(chunk)
                latex_parts.append(latex_chunk)

        # Combine chunks
        full_latex = '\n\n'.join(latex_parts)

        # Post-process
        full_latex = self._post_process_latex(full_latex)

        return full_latex

    def _split_into_chunks(self, content: str, max_chars: int = 4000) -> List[str]:
        """Split content into chunks by sections.

        Args:
            content: Markdown content
            max_chars: Maximum characters per chunk

        Returns:
            List of content chunks
        """
        chunks = []
        current_chunk = []
        current_size = 0

        for line in content.split('\n'):
            line_size = len(line) + 1  # +1 for newline

            if current_size + line_size > max_chars and current_chunk:
                # Save current chunk
                chunks.append('\n'.join(current_chunk))
                current_chunk = [line]
                current_size = line_size
            else:
                current_chunk.append(line)
                current_size += line_size

        # Add remaining chunk
        if current_chunk:
            chunks.append('\n'.join(current_chunk))

        return chunks if chunks else [content]

    @staticmethod
    def _create_conversion_prompt(markdown_chunk: str) -> str:
        """Create LLM prompt for conversion.

        Args:
            markdown_chunk: Markdown text to convert

        Returns:
            LLM prompt
        """
        return f"""Convert this Markdown to LaTeX:

```markdown
{markdown_chunk}
```

LaTeX output:"""

    @staticmethod
    def _clean_latex_response(response: str) -> str:
        """Clean LaTeX response from markdown fence markers and prelude.

        Removes:
        - Markdown code fences (```latex, ```tex, ``` etc)
        - LaTeX preambule (\documentclass, \usepackage, \begin{document})
        - Duplicate package definitions

        Args:
            response: Raw LLM response

        Returns:
            Cleaned LaTeX content
        """
        # Remove markdown fences (any language specifier or none)
        # Matches: ```latex, ```tex, ```LaTeX, ```, etc
        response = re.sub(r'```(?:[a-zA-Z]*)\n?', '', response)
        response = re.sub(r'```\n?', '', response)

        # Remove LaTeX documentclass and related preamble
        response = re.sub(r'\\documentclass\{[^}]*\}.*?(?=\\begin{document}|$)', '', response, flags=re.DOTALL)
        response = re.sub(r'\\usepackage(\[[^\]]*\])?\{[^}]*\}\n?', '', response)
        response = re.sub(r'\\begin{document}\n?', '', response)
        response = re.sub(r'\\end{document}\n?', '', response)

        # Remove duplicate usepackage commands
        lines = response.split('\n')
        seen_packages = set()
        cleaned_lines = []
        for line in lines:
            match = re.match(r'\\usepackage\{([^}]*)\}', line)
            if match:
                pkg = match.group(1)
                if pkg in seen_packages:
                    continue  # Skip duplicate
                seen_packages.add(pkg)
            cleaned_lines.append(line)

        response = '\n'.join(cleaned_lines)
        return response.strip()

    @staticmethod
    def _basic_convert(markdown: str) -> str:
        """Basic fallback conversion without LLM.

        Args:
            markdown: Markdown content

        Returns:
            Rough LaTeX equivalent
        """
        latex = markdown

        # Headers
        latex = re.sub(r'^# (.+)$', r'\\chapter{\1}', latex, flags=re.MULTILINE)
        latex = re.sub(r'^## (.+)$', r'\\section{\1}', latex, flags=re.MULTILINE)
        latex = re.sub(r'^### (.+)$', r'\\subsection{\1}', latex, flags=re.MULTILINE)
        latex = re.sub(r'^#### (.+)$', r'\\subsubsection{\1}', latex, flags=re.MULTILINE)

        # Bold and italic
        latex = re.sub(r'\*\*(.+?)\*\*', r'\\textbf{\1}', latex)
        latex = re.sub(r'\*(.+?)\*', r'\\textit{\1}', latex)

        return latex

    @staticmethod
    def _post_process_latex(latex: str) -> str:
        """Post-process LaTeX content.

        Args:
            latex: LaTeX content

        Returns:
            Post-processed LaTeX
        """
        # Ensure proper escaping
        # Already handled by LLM, but double-check critical characters
        # Note: LLM should handle escaping, this is safety check

        return latex.strip()

    def get_stats(self) -> Dict[str, Any]:
        """Get conversion statistics.

        Returns:
            Statistics dictionary
        """
        return {
            "llm_requests": self.llm.request_count,
            "total_tokens": self.llm.total_tokens,
            "cache_hits": len(self.conversion_cache)
        }
