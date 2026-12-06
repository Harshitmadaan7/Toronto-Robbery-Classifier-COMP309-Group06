# -*- coding: utf-8 -*-
"""
SECTION 9: API CLIENT TEST SUITE (USING UNSEEN HELD-OUT TEST DATA)

Purpose:
1. Test the Flask API endpoints (/health, /api/metadata, /api/sample-test,
   /predict, /predict-batch, and 400 validation errors).
2. Score 200 unseen test occurrences from models/test_samples.pkl through
   /predict-batch and compare predicted vs actual offences.
3. Supports both in-process Flask test_client (default) and live HTTP server
   testing via `--url http://127.0.0.1:5000`.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import sys
import json
import pickle
import argparse
import urllib.request
import urllib.error

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from app import app, _format_test_row  # noqa: E402


class ApiRunner:
    """Uniform client wrapper supporting Flask test_client or live HTTP URL."""

    def __init__(self, base_url: str | None = None):
        self.base_url = base_url.rstrip("/") if base_url else None
        self.client = None if self.base_url else app.test_client()

    def get(self, path: str) -> tuple[int, dict]:
        if self.client is not None:
            resp = self.client.get(path)
            return resp.status_code, resp.get_json()
        with urllib.request.urlopen(f"{self.base_url}{path}", timeout=15) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))

    def post(self, path: str, payload: dict) -> tuple[int, dict]:
        if self.client is not None:
            resp = self.client.post(path, json=payload)
            return resp.status_code, resp.get_json()
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            f"{self.base_url}{path}",
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            return err.code, json.loads(err.read().decode("utf-8"))


def run_tests(base_url: str | None = None) -> None:
    runner = ApiRunner(base_url=base_url)
    mode = f"LIVE SERVER ({base_url})" if base_url else "FLASK TEST CLIENT"
    print(f"\n========== SECTION 9: API CLIENT TESTS [{mode}] ==========")

    # 1. Health check
    status, health = runner.get("/health")
    assert status == 200 and health["status"] == "ok", f"Health failed: {status} {health}"
    print(f"[PASS] GET /health -> model={health['model_name']}, classes={health['num_classes']}")

    # 2. Metadata endpoint
    status, meta = runner.get("/api/metadata")
    assert status == 200 and len(meta["divisions"]) == 18, "Metadata check failed"
    print(f"[PASS] GET /api/metadata -> {len(meta['neighbourhoods'])} neighbourhoods, "
          f"{len(meta['location_types'])} location types")

    # 3. Single unseen test sample + /predict across multiple classes
    print("\n--- Single Unseen Test Sample Predictions ---")
    for cls in health["classes"][:5]:
        s_status, sample = runner.get(f"/api/sample-test?offence={urllib.parse.quote(cls)}")
        assert s_status == 200, f"Sample fetch failed: {s_status}"
        p_status, pred = runner.post("/predict", sample["record"])
        assert p_status == 200, f"Predict failed: {p_status} {pred}"
        top3 = ", ".join(f"{x['offence']} ({x['confidence_pct']}%)" for x in pred["top_3_predictions"])
        print(f"  Test #{sample['test_index']:4d} | Actual: {sample['actual_offence']:28s} | "
              f"Predicted: {pred['predicted_offence']:28s} ({pred['confidence_pct']}%)")
        print(f"             Top-3: {top3}")

    # 4. Batch inference on 200 unseen test records
    test_bundle = pickle.load(open(os.path.join(BASE_DIR, "models", "test_samples.pkl"), "rb"))
    n_batch = min(200, len(test_bundle["X_test_raw"]))
    batch_items = [_format_test_row(i) for i in range(n_batch)]
    batch_records = [item["record"] for item in batch_items]
    actuals = [item["actual_offence"] for item in batch_items]

    b_status, batch_res = runner.post("/predict-batch", {"records": batch_records})
    assert b_status == 200 and batch_res["count"] == n_batch, f"Batch predict failed: {b_status}"

    top1_hits = sum(
        p["predicted_offence"] == act for p, act in zip(batch_res["predictions"], actuals)
    )
    top3_hits = sum(
        act in [t["offence"] for t in p["top_3_predictions"]]
        for p, act in zip(batch_res["predictions"], actuals)
    )
    print(f"\n[PASS] POST /predict-batch ({n_batch} unseen test rows):")
    print(f"       Top-1 Accuracy = {top1_hits / n_batch * 100:.2f}% ({top1_hits}/{n_batch})")
    print(f"       Top-3 Accuracy = {top3_hits / n_batch * 100:.2f}% ({top3_hits}/{n_batch})")

    # 5. Validation error handling (HTTP 400)
    bad_payload = {"OCC_YEAR": 1800, "OCC_MONTH": "NotAMonth", "OCC_HOUR": 99}
    e_status, err_res = runner.post("/predict", bad_payload)
    assert e_status == 400 and "details" in err_res, f"Expected 400 error, got {e_status}"
    print(f"[PASS] POST /predict validation error check -> HTTP {e_status} ({len(err_res['details'])} error details)")
    print("\nAll API client tests passed successfully.")


if __name__ == "__main__":
    import urllib.parse
    parser = argparse.ArgumentParser(description="Test the Toronto Robbery Flask Prediction API.")
    parser.add_argument("--url", default=None, help="Optional live server URL (e.g., http://127.0.0.1:5000)")
    args = parser.parse_args()
    run_tests(base_url=args.url)
