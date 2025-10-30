#!/usr/bin/env python3
"""Integration tests for TTRPG LaTeX converter."""

import sys
import logging
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from converter.config_loader import ConfigLoader
from converter.ollama_client import OllamaClient
from converter.md_converter import MDtoLaTeXConverter
from validator.validate import MDValidator

logging.basicConfig(level=logging.INFO, format='[%(levelname)s] %(name)s - %(message)s')
logger = logging.getLogger(__name__)

TEST_DIR = Path(__file__).parent
TEST_FILES = [
    TEST_DIR / "test_simple.md",
    TEST_DIR / "test_ttrpg.md",
]


def test_config_loading():
    """Test 1: Configuration loads correctly."""
    logger.info("Test 1: Loading configuration...")
    try:
        config = ConfigLoader()
        config.load()
        assert config.get('api.url'), "API URL not configured"
        assert config.get('api.model'), "Model not configured"
        assert config.get('api.max_input_tokens'), "Max input tokens not configured"
        assert config.get('api.system_prompt'), "System prompt not configured"
        logger.info("✓ Config loaded successfully")
        return True
    except Exception as e:
        logger.error(f"✗ Config loading failed: {e}")
        return False


def test_api_health():
    """Test 2: API is reachable."""
    logger.info("Test 2: Checking API health...")
    try:
        config = ConfigLoader()
        config.load()
        client = OllamaClient(
            url=config.get('api.url'),
            model=config.get('api.model'),
            temperature=config.get('api.temperature', 0.2),
            timeout=config.get('api.response_timeout_seconds', 120)
        )

        if client.health_check():
            logger.info("✓ API is healthy")
            return True
        else:
            logger.error("✗ API health check failed")
            return False
    except Exception as e:
        logger.error(f"✗ API check failed: {e}")
        return False


def test_validation():
    """Test 3: File validation works."""
    logger.info("Test 3: Running validation...")
    try:
        config = ConfigLoader()
        config.load()
        validator = MDValidator(config)

        for test_file in TEST_FILES:
            if test_file.exists():
                logger.info(f"  Validating {test_file.name}...")
                result = validator.validate_file(str(test_file))
                logger.info(f"    Found {len(result)} issues")

        logger.info("✓ Validation works")
        return True
    except Exception as e:
        logger.error(f"✗ Validation failed: {e}")
        return False


def test_conversion():
    """Test 4: Conversion to LaTeX works (separate chapter files)."""
    logger.info("Test 4: Testing conversion to chapter files...")
    try:
        config = ConfigLoader()
        config.load()

        client = OllamaClient(
            url=config.get('api.url'),
            model=config.get('api.model'),
            temperature=config.get('api.temperature', 0.2),
            timeout=config.get('api.response_timeout_seconds', 120)
        )

        max_input_tokens = config.get('api.max_input_tokens', 4096)
        system_prompt = config.get('api.system_prompt', "")

        converter = MDtoLaTeXConverter(client, max_input_tokens=max_input_tokens, system_prompt=system_prompt)

        chapter_count = 0
        for idx, test_file in enumerate(TEST_FILES):
            if test_file.exists():
                logger.info(f"  Converting {test_file.name} → chapter_{idx:02d}.tex...")
                latex = converter.convert_file(str(test_file))

                # Check that we got LaTeX back
                assert latex, f"No LaTeX output for {test_file.name}"
                assert "\\documentclass" in latex or "\\section" in latex, "Invalid LaTeX output"

                logger.info(f"    Generated {len(latex)} chars of LaTeX")
                chapter_count += 1

        assert chapter_count > 0, "No chapters were converted"
        logger.info(f"✓ Conversion works ({chapter_count} chapters)")
        return True
    except Exception as e:
        logger.error(f"✗ Conversion failed: {e}")
        return False


def test_files_exist():
    """Test 0: Test files exist."""
    logger.info("Test 0: Checking test files...")
    for test_file in TEST_FILES:
        if not test_file.exists():
            logger.error(f"✗ Test file not found: {test_file}")
            return False
        logger.info(f"  ✓ {test_file.name} exists")
    return True


def run_tests():
    """Run all tests."""
    logger.info("\n" + "="*60)
    logger.info("TTRPG LaTeX Converter - Integration Tests")
    logger.info("="*60 + "\n")

    tests = [
        ("Files exist", test_files_exist),
        ("Config loading", test_config_loading),
        ("API health", test_api_health),
        ("Validation", test_validation),
        ("Conversion", test_conversion),
    ]

    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            logger.error(f"✗ Test '{name}' crashed: {e}")
            results.append((name, False))
        logger.info("")

    # Summary
    logger.info("="*60)
    logger.info("TEST SUMMARY")
    logger.info("="*60)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        logger.info(f"{status:8} - {name}")

    logger.info("="*60)
    logger.info(f"Results: {passed}/{total} tests passed")
    logger.info("="*60 + "\n")

    return passed == total


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
