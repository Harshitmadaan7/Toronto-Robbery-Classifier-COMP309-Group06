# -*- coding: utf-8 -*-
"""
SECTION 8: FLASK DEPLOYMENT API & WEB APPLICATION

Serves the serialized Toronto Robbery Offence Classification model
(models/best_robbery_model.pkl) via REST endpoints and an interactive Jinja2 UI.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import sys
import json
import pickle
import random
import numpy as np
from flask import Flask, jsonify, render_template, request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE_DIR, "scripts"))

from feature_utils import (
    VALID_DAYS_OF_WEEK,
    VALID_MONTHS,
    build_feature_dataframe,
    validate_and_normalize_payload,
)

MODEL_PKL_PATH = os.path.join(BASE_DIR, "models", "best_robbery_model.pkl")
TEST_SAMPLES_PATH = os.path.join(BASE_DIR, "models", "test_samples.pkl")
METADATA_PATH = os.path.join(BASE_DIR, "models", "api_metadata.json")

# ------------------------------------------------------------
# 1. Deserialize model bundle & load metadata at startup
# ------------------------------------------------------------
with open(MODEL_PKL_PATH, "rb") as f:
    MODEL_BUNDLE = pickle.load(f)

with open(TEST_SAMPLES_PATH, "rb") as f:
    TEST_BUNDLE = pickle.load(f)

with open(METADATA_PATH, "r", encoding="utf-8") as f:
    API_METADATA = json.load(f)

MODEL = MODEL_BUNDLE["model"]
PREPROCESSOR = MODEL_BUNDLE["preprocessor"]
LABEL_ENCODER = MODEL_BUNDLE["label_encoder"]
CLASS_NAMES = MODEL_BUNDLE["class_names"]
INPUT_FEATURES = MODEL_BUNDLE["input_features"]
MODEL_NAME = MODEL_BUNDLE["model_name"]
TEST_METRICS = MODEL_BUNDLE.get("test_metrics", {})

X_TEST_RAW = TEST_BUNDLE["X_test_raw"]
Y_TEST = TEST_BUNDLE["y_test"]

app = Flask(__name__)


def score_normalized_records(records: list[dict]) -> list[dict]:
    """Run preprocessing and probability inference on validated input records."""
    feat_df = build_feature_dataframe(records, INPUT_FEATURES)
    X_proc = PREPROCESSOR.transform(feat_df)
    if MODEL_BUNDLE.get("use_selected_features") and MODEL_BUNDLE.get("selected_mask") is not None:
        X_proc = X_proc[:, MODEL_BUNDLE["selected_mask"]]

    probas = MODEL.predict_proba(X_proc)
    pred_indices = np.argmax(probas, axis=1)

    outputs = []
    for i, row_proba in enumerate(probas):
        pred_idx = int(pred_indices[i])
        predicted_offence = str(LABEL_ENCODER.inverse_transform([pred_idx])[0])
        ranked = sorted(
            [
                {
                    "offence": cls,
                    "probability": round(float(prob), 6),
                    "confidence_pct": round(float(prob) * 100, 2),
                }
                for cls, prob in zip(CLASS_NAMES, row_proba)
            ],
            key=lambda item: item["probability"],
            reverse=True,
        )
        outputs.append({
            "predicted_offence": predicted_offence,
            "confidence_pct": ranked[0]["confidence_pct"],
            "top_3_predictions": ranked[:3],
            "all_probabilities": ranked,
            "model_name": MODEL_NAME,
            "normalized_input": records[i],
        })
    return outputs


def _format_test_row(idx: int) -> dict:
    """Serialize a held-out test row (unseen during training) for API/UI consumption."""
    row = X_TEST_RAW.iloc[idx]
    actual_idx = int(Y_TEST[idx])
    actual_offence = str(LABEL_ENCODER.inverse_transform([actual_idx])[0])

    lat = float(row["LAT_WGS84"]) if np.isfinite(row["LAT_WGS84"]) else 0.0
    lon = float(row["LONG_WGS84"]) if np.isfinite(row["LONG_WGS84"]) else 0.0

    return {
        "test_index": int(idx),
        "actual_offence": actual_offence,
        "record": {
            "OCC_YEAR": int(row["OCC_YEAR"]),
            "OCC_MONTH": str(row["OCC_MONTH"]),
            "OCC_DAY": int(row["OCC_DAY"]),
            "OCC_DOW": str(row["OCC_DOW"]),
            "OCC_HOUR": int(row["OCC_HOUR"]),
            "DIVISION": str(row["DIVISION"]),
            "PREMISES_TYPE": str(row["PREMISES_TYPE"]),
            "LOCATION_TYPE": str(row["LOCATION_TYPE"]),
            "NEIGHBOURHOOD_158": str(row["NEIGHBOURHOOD_158"]),
            "LAT_WGS84": round(lat, 6),
            "LONG_WGS84": round(lon, 6),
        },
    }


# ------------------------------------------------------------
# 2. Web UI Routes
# ------------------------------------------------------------
@app.route("/", methods=["GET", "POST"])
def index():
    """Render the interactive web UI (with server-side POST fallback)."""
    prediction_result = None
    form_errors = []
    form_values = {
        "OCC_YEAR": 2025,
        "OCC_MONTH": "October",
        "OCC_DAY": 15,
        "OCC_DOW": "Friday",
        "OCC_HOUR": 21,
        "DIVISION": "D51",
        "PREMISES_TYPE": "Outside",
        "LOCATION_TYPE": "Streets, Roads, Highways (Bicycle Path, Private Road)",
        "NEIGHBOURHOOD_158": "Moss Park (73)",
        "LAT_WGS84": 43.6565,
        "LONG_WGS84": -79.3672,
    }

    if request.method == "POST":
        raw_payload = request.form.to_dict()
        form_values.update(raw_payload)
        normalized, errors = validate_and_normalize_payload(raw_payload)
        if errors:
            form_errors = errors
        else:
            prediction_result = score_normalized_records([normalized])[0]

    return render_template(
        "index.html",
        model_name=MODEL_NAME,
        test_metrics=TEST_METRICS,
        class_names=CLASS_NAMES,
        months=VALID_MONTHS,
        days_of_week=VALID_DAYS_OF_WEEK,
        divisions=API_METADATA["divisions"],
        premises_types=API_METADATA["premises_types"],
        location_types=API_METADATA["location_types"],
        neighbourhoods=API_METADATA["neighbourhoods"],
        test_sample_count=len(X_TEST_RAW),
        form_values=form_values,
        form_errors=form_errors,
        prediction_result=prediction_result,
    )


# ------------------------------------------------------------
# 3. JSON REST API Endpoints (for Frontend & Postman)
# ------------------------------------------------------------
@app.get("/health")
def health():
    """Health check and deserialized model summary."""
    return jsonify({
        "status": "ok",
        "model_name": MODEL_NAME,
        "num_classes": len(CLASS_NAMES),
        "classes": CLASS_NAMES,
        "test_sample_count": len(X_TEST_RAW),
        "test_metrics": {
            "accuracy": TEST_METRICS.get("Accuracy"),
            "balanced_accuracy": TEST_METRICS.get("Balanced_Accuracy"),
            "macro_f1": TEST_METRICS.get("Macro_F1"),
            "weighted_f1": TEST_METRICS.get("Weighted_F1"),
            "roc_auc_ovr_macro": TEST_METRICS.get("ROC_AUC_OvR_Macro"),
        },
    })


@app.get("/api/metadata")
def get_metadata():
    """Return valid dropdown categories, neighbourhood centroids, and mappings."""
    return jsonify({
        "model_name": MODEL_NAME,
        "months": VALID_MONTHS,
        "days_of_week": VALID_DAYS_OF_WEEK,
        **API_METADATA,
    })


@app.get("/api/sample-test")
def sample_test():
    """Return an unseen held-out test row (optionally filtered by index or offence)."""
    req_index = request.args.get("index")
    req_offence = request.args.get("offence")

    if req_index is not None:
        try:
            idx = int(req_index)
            if not (0 <= idx < len(X_TEST_RAW)):
                return jsonify({"error": f"index must be between 0 and {len(X_TEST_RAW) - 1}"}), 400
        except ValueError:
            return jsonify({"error": "index must be an integer"}), 400
    elif req_offence:
        if req_offence not in CLASS_NAMES:
            return jsonify({"error": f"Unknown offence. Valid classes: {CLASS_NAMES}"}), 400
        target_code = int(LABEL_ENCODER.transform([req_offence])[0])
        matching_indices = np.where(Y_TEST == target_code)[0]
        idx = int(random.choice(matching_indices))
    else:
        idx = random.randrange(len(X_TEST_RAW))

    return jsonify(_format_test_row(idx))


@app.post("/predict")
def predict():
    """Predict robbery offence probabilities for a single JSON or form payload."""
    payload = request.get_json(silent=True)
    if payload is None:
        payload = request.form.to_dict()

    normalized, errors = validate_and_normalize_payload(payload)
    if errors:
        return jsonify({"error": "Validation failed", "details": errors}), 400

    result = score_normalized_records([normalized])[0]
    return jsonify(result)


@app.post("/predict-batch")
def predict_batch():
    """Predict robbery offence probabilities for a batch of JSON records."""
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict) or not isinstance(payload.get("records"), list):
        return jsonify({"error": "Body must be JSON object with a 'records' array."}), 400

    records = payload["records"]
    if len(records) == 0:
        return jsonify({"error": "'records' array cannot be empty."}), 400
    if len(records) > 500:
        return jsonify({"error": "Maximum 500 records per batch request."}), 400

    normalized_records = []
    validation_errors = []
    for idx, rec in enumerate(records):
        norm, errs = validate_and_normalize_payload(rec)
        if errs:
            validation_errors.append({"index": idx, "errors": errs})
        else:
            normalized_records.append(norm)

    if validation_errors:
        return jsonify({"error": "Batch validation failed", "details": validation_errors}), 400

    predictions = score_normalized_records(normalized_records)
    return jsonify({
        "count": len(predictions),
        "model_name": MODEL_NAME,
        "predictions": predictions,
    })


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
