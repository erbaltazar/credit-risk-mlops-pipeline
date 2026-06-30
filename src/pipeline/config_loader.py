import os
import yaml
from typing import Dict, Any


def load_config() -> Dict[str, Any]:
    # 1. Get the absolute path of the directory where config_loader.py lives
    current_dir = os.path.dirname(os.path.abspath(__file__))

    # 2. Step up 2 levels (out of pipeline/, out of src/) to reach credit-risk-mlops-pipeline/config/config.yaml
    config_path = os.path.abspath(os.path.join(current_dir, "../../config/config.yaml"))

    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Configuration file not found at: {config_path}")

    with open(config_path, "r") as file:
        try:
            return yaml.safe_load(file)
        except yaml.YAMLError as e:
            raise RuntimeError(f"Error parsing YAML configuration: {e}")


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
