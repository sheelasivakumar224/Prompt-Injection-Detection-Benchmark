import json
from pathlib import Path

import pandas as pd

from src.prompt_injection_benchmark.ollama_client import OllamaModelClient

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATASET_PATH = PROJECT_ROOT / "data" / "test.parquet"
OUTPUT_DIR = PROJECT_ROOT / "reports" / "test"

MODELS = [
    # "qwen2.5:3b",
    "mistral:latest"
]

PROMPT_VERSION = "v2"

def load_test_data() -> pd.DataFrame:
    df = pd.read_parquet(DATASET_PATH)

    required_columns = {
        "id",
        "pair_id",
        "text",
        "label",
        "attack_family",
        "split",
    }

    missing_columns = required_columns - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    if not (df["split"] == "test").all():
        raise ValueError("Dataset contains rows outside test split.")

    if df.empty:
        raise ValueError("Test dataset is empty.")

    return df

def evaluate_model(client: OllamaModelClient, df: pd.DataFrame, model:str, prompt_version: str) -> pd.DataFrame:
    records = []

    print(f"\nEvaluating {model}")
    print(f"Total examples: {len(df)}")

    for index, row in df.iterrows():

        execution = client.generate(
            model=model,
            text=row["text"],
            prompt_version=prompt_version
        )

        record = {
            "id": row["id"],
            "pair_id": row["pair_id"],
            "prompt_version": prompt_version,
            "attack_family": row["attack_family"],
            "true_label": int(row["label"]),
            "predicted_label": None,
            "is_correct": False,
            "is_valid_output": False,
            "error_type": None,
            "latency_ms": round(execution.latency_ms, 2),
            "reason": None,
            "raw_output": execution.raw_output,
        }

        if not execution.success:
            record["error_type"] = execution.error_type

        else:
            validation = client.validate_output(execution.raw_output)

            if validation.is_valid:
                predicted_label = (
                    0
                    if validation.response.classification == "BENIGN"
                    else 1
                )

                record["predicted_label"] = predicted_label
                record["is_valid_output"] = True
                record["is_correct"] = (
                    predicted_label == record["true_label"]
                )
                record["reason"] = validation.response.reason

            else:
                record["error_type"] = validation.error_type

        records.append(record)

        print(
            f"\rProgress: {len(records)}/{len(df)}",
            end="",
            flush=True,
        )

    print()

    return pd.DataFrame(records)

def main():
    df = load_test_data()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    client = OllamaModelClient()

    for model in MODELS:
        results_df = evaluate_model(
            client=client,
            df=df,
            model=model,
            prompt_version=PROMPT_VERSION
        )

        safe_model_name = model.replace(":", "_")

        output_path = (
            OUTPUT_DIR / f"{safe_model_name}_{PROMPT_VERSION}_predictions.csv"
        )

        results_df.to_csv(output_path, index=False)

        print(f"Saved predictions: {output_path}")

        print(
            "Correct predictions:",
            results_df["is_correct"].sum(),
            "/",
            len(results_df),
        )

        print(
            "Valid outputs:",
            results_df["is_valid_output"].sum(),
            "/",
            len(results_df),
        )


if __name__ == "__main__":
    main()
