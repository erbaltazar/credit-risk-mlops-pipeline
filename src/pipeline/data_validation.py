# %%
import pandas as pd
from pydantic import BaseModel, Field, ValidationError
from typing import Dict, Any, List
import sys
import os

# Safely compute the project root path relative to this file
try:
    script_dir = os.path.dirname(os.path.abspath(__file__))
except NameError:
    script_dir = _dh[0]  # Jupyter Interactive Window fallback

# Go up two directories from src/pipeline/ to credit-risk-mlops-pipeline/
root_dir = os.path.abspath(os.path.join(script_dir, "../.."))

# Inject the path right at the front of Python's search list
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from src.pipeline.config_loader import load_config


class FraudFeatureSchema(BaseModel):
    """Strict structural blueprint for an individual application row in the Feedzai dataset."""

    fraud_bool: int = Field(..., ge=0, le=1)
    income: float = Field(..., ge=0.0, le=1.0)
    customer_age: int = Field(..., ge=0, le=100)
    month: int = Field(..., ge=0, le=11)
    payment_type: str
    employment_status: str


def validate_dataset_schema(df: pd.DataFrame, config: Dict[str, Any]) -> bool:
    """
    Validates both the structural column shape and internal statistical bounding boxes
    of the incoming Pandas DataFrame.
    """
    print("🔍 Beginning data schema validation diagnostics...")

    # 1. Verify Target and Temporal columns exist
    expected_core = [
        config["data_schema"]["target_column"],
        config["data_schema"]["temporal_column"],
    ]
    for col in expected_core:
        if col not in df.columns:
            print(f"❌ Validation Failed: Core structural column '{col}' is missing.")
            return False

    # 2. Verify expected categorical features are explicitly present
    expected_cats = config["data_schema"]["categorical_features"]
    for cat in expected_cats:
        if cat not in df.columns:
            print(
                f"❌ Validation Failed: Expected categorical feature '{cat}' is missing."
            )
            return False

    # 3. High-throughput row parsing simulation against our Pydantic schema
    # We test sample rows to verify value ranges (like income bounds)
    test_records = (
        df[list(FraudFeatureSchema.__annotations__.keys())]
        .head(100)
        .to_dict(orient="records")
    )
    try:
        for record in test_records:
            FraudFeatureSchema(**record)
    except ValidationError as e:
        print(f"❌ Validation Failed: Data boundary breach detected.\nDetails: {e}")
        return False

    print("✅ System Validation Passed: Data schema matches specifications perfectly.")
    return True


if __name__ == "__main__":
    # Initialize config parameters
    config = load_config()

    # Generate a mock DataFrame to evaluate our validation guard locally
    mock_data = pd.DataFrame(
        {
            "fraud_bool": [0, 1, 0],
            "income": [0.125, 0.843, 0.432],  # Note the floating-point representations
            "customer_age": [34, 52, 21],
            "month": [2, 2, 2],
            "payment_type": ["AA", "AB", "AA"],
            "employment_status": ["CA", "CB", "CA"],
            "housing_status": ["BA", "BB", "BA"],
            "source": ["INTERNET", "TELEPHONE", "INTERNET"],
            "device_os": ["windows", "linux", "macintosh"],
        }
    )

    # Execute validation loop
    success = validate_dataset_schema(mock_data, config)

# %%
