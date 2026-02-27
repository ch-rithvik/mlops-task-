# MLOps Task – Signal Generation Pipeline

This project implements a simple, reproducible MLOps-style pipeline that:
- Loads market data from a CSV file
- Computes a rolling mean over a configurable window
- Generates a binary trading signal
- Outputs metrics in JSON format

The pipeline is designed to be deterministic, robust to malformed CSV input, and runnable both locally and via Docker.

---

## Requirements

- Python 3.9 or higher
- Docker (optional, for containerized execution)

---

## Project Structure

```
mlops-task/
├── run.py
├── data.csv
├── config.yaml
├── requirements.txt
├── Dockerfile
├── README.md
├── metrics.json
└── run.log
```

---

## Local Execution

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the pipeline

```bash
python run.py \
  --input data.csv \
  --config config.yaml \
  --output metrics.json \
  --log-file run.log
```

### 3. Outputs

- `metrics.json` contains the computed metric
- `run.log` contains execution logs

**Example `metrics.json`:**

```json
{
  "version": "v1",
  "rows_processed": 9996,
  "metric": "signal_rate",
  "value": 0.49909963985594236,
  "latency_ms": 32,
  "seed": 42,
  "status": "success"
}
```

---

## Docker Execution

### Build the Docker image

```bash
docker build -t mlops-task .
```

### Run the container

```bash
docker run --rm mlops-task
```

The container prints the metrics JSON to stdout and writes `metrics.json` and `run.log` inside the container.

---

## Notes

- The input CSV contains a quoted header with comma-separated fields; the pipeline explicitly handles this format.
- Randomness is controlled using a fixed seed from the configuration file to ensure reproducibility.
- Metrics are written both on successful execution and on failure.