"""Configuration file loader."""

import yaml
import os
from pathlib import Path
from typing import Dict, Any


class ConfigLoader:
    """Load and manage YAML configuration."""

    def __init__(self, config_path: str = ".env"):
        """Initialize config loader.

        Args:
            config_path: Path to .env file (YAML format)
        """
        self.config_path = Path(config_path)
        self.config: Dict[str, Any] = {}

    def load(self) -> Dict[str, Any]:
        """Load configuration from YAML file.

        Returns:
            Configuration dictionary

        Raises:
            FileNotFoundError: If config file not found
            yaml.YAMLError: If YAML parsing fails
        """
        if not self.config_path.exists():
            raise FileNotFoundError(f"Config file not found: {self.config_path}")

        with open(self.config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)

        # Ensure build directory exists
        build_dir = Path(self.config['paths']['build'])
        build_dir.mkdir(parents=True, exist_ok=True)
        (build_dir / 'logs').mkdir(exist_ok=True)

        return self.config

    def get(self, key: str, default: Any = None) -> Any:
        """Get config value by dot-separated key.

        Examples:
            get('api.url')
            get('validation.enabled')
        """
        keys = key.split('.')
        value = self.config

        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default

        return value if value is not None else default

    def get_api_config(self) -> Dict[str, Any]:
        """Get Ollama API configuration."""
        return self.config.get('api', {})

    def get_validation_config(self) -> Dict[str, Any]:
        """Get validation configuration."""
        return self.config.get('validation', {})

    def get_file_list(self) -> list:
        """Get list of files to process in order."""
        return self.config.get('files', [])
