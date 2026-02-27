import argparse
import sys
import time
import json
import logging

import yaml
import numpy as np
import pandas as pd


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--log-file", required=True)
    return parser.parse_args()


def setup_logging(log_file):
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s"
    )


def load_config(path):
    try:
        with open(path, "r") as f:
            config = yaml.safe_load(f)

        for key in ["seed", "window", "version"]:
            if key not in config:
                raise ValueError(f"Missing config field: {key}")

        return config
    except Exception as e:
        raise RuntimeError(f"Config error: {e}")


def load_data(path):
    try:
        raw = pd.read_csv(path, header=None)

        if raw.empty:
            raise ValueError("CSV file is empty")

        split_df = raw[0].str.split(",", expand=True)

        header = split_df.iloc[0].str.strip().str.lower().tolist()
        data = split_df.iloc[1:].reset_index(drop=True)
        data.columns = header

        if "close" not in data.columns:
            raise ValueError(f"Missing 'close' column: {data.columns.tolist()}")

        data["close"] = pd.to_numeric(data["close"], errors="coerce")
        data = data.dropna(subset=["close"])

        return data

    except Exception as e:
        raise RuntimeError(f"Data error: {e}")


def compute_signal(df, window):
    df = df.copy()
    df["rolling_mean"] = df["close"].rolling(window=window).mean()
    df = df.dropna()
    df.loc[:, "signal"] = (df["close"] > df["rolling_mean"]).astype(int)
    return df


def write_metrics(path, payload):
    with open(path, "w") as f:
        json.dump(payload, f, indent=2)


def main():
    start_time = time.time()
    args = parse_args()

    try:
        setup_logging(args.log_file)
        logging.info("Job started")

        config = load_config(args.config)
        np.random.seed(config["seed"])
        logging.info(f"Config loaded: {config}")

        df = load_data(args.input)
        logging.info(f"Rows loaded: {len(df)}")

        df = compute_signal(df, config["window"])
        logging.info("Signal computation completed")

        latency_ms = int((time.time() - start_time) * 1000)
        signal_rate = float(df["signal"].mean())

        metrics = {
            "version": config["version"],
            "rows_processed": len(df),
            "metric": "signal_rate",
            "value": signal_rate,
            "latency_ms": latency_ms,
            "seed": config["seed"],
            "status": "success"
        }

        write_metrics(args.output, metrics)
        logging.info(f"Metrics written: {metrics}")

        print(json.dumps(metrics))
        sys.exit(0)

    except Exception as e:
        error_metrics = {
            "version": config["version"] if "config" in locals() else "unknown",
            "status": "error",
            "error_message": str(e)
        }

        write_metrics(args.output, error_metrics)
        logging.exception("Job failed")
        print(json.dumps(error_metrics))
        sys.exit(1)


if __name__ == "__main__":
    main()
