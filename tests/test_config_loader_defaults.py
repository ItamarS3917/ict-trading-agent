"""Tests for configuration loader default behavior."""

import yaml
import pytest
from src.utils.config_loader import ConfigLoader

def test_config_loader_default_filename(tmp_path):
    """Test that ConfigLoader.load() defaults to config.yaml."""
    # Create temp config file named config.yaml
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    config_file = config_dir / "config.yaml"
    config_data = {"test": {"value": "default_works"}}

    with open(config_file, "w") as f:
        yaml.dump(config_data, f)

    loader = ConfigLoader(config_dir=str(config_dir))
    # Call without arguments
    loaded_config = loader.load()

    assert loaded_config["test"]["value"] == "default_works"

def test_config_loader_specific_filename(tmp_path):
    """Test that ConfigLoader.load() still works with specific filename."""
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    config_file = config_dir / "other.yaml"
    config_data = {"test": {"value": "specific_works"}}

    with open(config_file, "w") as f:
        yaml.dump(config_data, f)

    loader = ConfigLoader(config_dir=str(config_dir))
    # Call with argument
    loaded_config = loader.load("other.yaml")

    assert loaded_config["test"]["value"] == "specific_works"
