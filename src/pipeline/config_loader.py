import os
import yaml
from typing import Dict, Any


def load_config(config_path: str = "config/config.yaml") -> Dict[str, Any]:
    """Safely reads and parses the project YAML configuration file."""
    if not os.path.exists(config_path):
        raise FileNotFoundError(
            f"Configuration file not found at: {os.path.abspath(config_path)}"
        )

    with open(config_path, "r") as file:
        try:
            return yaml.safe_load(file)
        except yaml.YAMLError as exc:
            raise RuntimeError(f"Error parsing configuration YAML: {exc}")


if __name__ == "__main__":
    try:
        cfg = load_config()
        print("✅ Configuration loaded successfully!")
        print(f"Project Name: {cfg['project']['name']}")
        print(
            f"Target Features Found: {len(cfg['data_schema']['numerical_features'])} numerical columns."
        )
    except Exception as e:
        print(f"❌ Configuration check failed: {e}")
