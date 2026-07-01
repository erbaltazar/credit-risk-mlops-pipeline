# %%
import os
import sys
import pandas as pd
import pandera.pandas as pa

# ----------------------------------------------------
# Workspace Path Configuration (Interactive Fallback)
# ----------------------------------------------------
try:
    script_dir = os.path.dirname(os.path.abspath(__file__))
except NameError:
    script_dir = os.path.abspath("")  # Fallback for VS Code Interactive Window

root_dir = os.path.abspath(os.path.join(script_dir, "../.."))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from src.pipeline.config_loader import load_config


# ----------------------------------------------------
# Dynamic Schema Factory (Plain-English Translator)
# ----------------------------------------------------
def build_pandera_schema(config: dict) -> pa.DataFrameSchema:
    """
    Parses plain-English configuration metadata from config.yaml
    into a native, vectorized Pandera DataFrameSchema.
    """
    schema_config = config.get("validation_schema", {})
    columns = {}

    # Map configuration type strings to Pandera Data Types
    type_mapping = {"int": pa.Int, "float": pa.Float, "str": pa.String, "bool": pa.Bool}

    for col_name, col_meta in schema_config.items():
        raw_type = col_meta.get("type", "str")
        data_type = type_mapping.get(raw_type, pa.String)
        checks = []

        # Translate plain-English rule keys into Pandera validation operators
        if "rules" in col_meta:
            rules = col_meta["rules"]

            if "allowed_values" in rules:
                checks.append(pa.Check.isin(rules["allowed_values"]))
            if "minimum" in rules:
                checks.append(pa.Check.greater_than_or_equal_to(rules["minimum"]))
            if "maximum" in rules:
                checks.append(pa.Check.less_than_or_equal_to(rules["maximum"]))

        # Build the immutable column validator rule block
        columns[col_name] = pa.Column(dtype=data_type, checks=checks, nullable=False)

    # strict=True guarantees no untracked columns leak into feature engineering
    return pa.DataFrameSchema(columns=columns, strict=True, coerce=True)


# ----------------------------------------------------
# Core Validation Strategy Execution Vector
# ----------------------------------------------------
def validate_dataset_schema(df: pd.DataFrame, config: dict) -> bool:
    """
    Validates 100% of the incoming DataFrame records concurrently.
    Returns True if valid, False with detailed failure reports if compromised.
    """
    print(
        "🔍 Constructing MAS-Aligned dynamic validation matrix from metadata configurations..."
    )
    try:
        dynamic_schema = build_pandera_schema(config)
        dynamic_schema.validate(df, lazy=True)
        print(
            "✅ System Validation Passed: 100% of dataset rows match structural bounds."
        )
        return True
    except pa.errors.SchemaErrors as err:
        print("\n❌ DATA MATRIX CORRUPTION DETECTED!")
        print("Detailed failure breakdown across your evaluation matrix arrays:")
        # Prints a structured log table pinpointing exact column, broken rule, and row index
        print(err.failure_cases[["column", "check", "failure_case", "index"]])
        return False


# ----------------------------------------------------
# Verification Loop
# ----------------------------------------------------
if __name__ == "__main__":
    # Load parameters from config/config.yaml
    config = load_config()

    # Generate a sample DataFrame containing both valid and intentionally corrupted rows
    print("\n--- Testing Validation Failure Interception ---")
    mock_test_data = pd.DataFrame(
        {
            "fraud_bool": [0, 1, 0],
            "income": [
                0.5,
                0.1,
                0.8,
            ],
            "customer_age": [
                30,
                40,
                90,
            ],
            "month": [2, 2, 2],
            "payment_type": ["AA", "AB", "AA"],
            "employment_status": ["CA", "CB", "CA"],
            "housing_status": ["BA", "BB", "BA"],
            "source": [
                "INTERNET",
                "TELEPHONE",
                "TELEPHONE",
            ],
            "device_os": ["windows", "linux", "macintosh"],
        }
    )

    success = validate_dataset_schema(mock_test_data, config)
