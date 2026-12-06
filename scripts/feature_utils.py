# -*- coding: utf-8 -*-
"""
Shared feature engineering and input validation utilities for both offline
evaluation and the Flask prediction API.
"""

from datetime import datetime
import numpy as np
import pandas as pd

VALID_MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
]
MONTH_TO_NUM = {m: i + 1 for i, m in enumerate(VALID_MONTHS)}

VALID_DAYS_OF_WEEK = [
    "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"
]

REQUIRED_RAW_FIELDS = [
    "OCC_YEAR", "OCC_MONTH", "OCC_DAY", "OCC_DOW", "OCC_HOUR",
    "DIVISION", "PREMISES_TYPE", "LOCATION_TYPE", "NEIGHBOURHOOD_158",
    "LAT_WGS84", "LONG_WGS84"
]


def _compute_day_of_year(year: int, month_name: str, day: int) -> int:
    """Compute valid 1..366 day of year with safe fallback for leap/edge dates."""
    month_num = MONTH_TO_NUM.get(month_name, 1)
    try:
        return datetime(int(year), int(month_num), int(day)).timetuple().tm_yday
    except ValueError:
        # Fallback approximation if e.g. Feb 29 in non-leap year
        return int(min(max((month_num - 1) * 30 + int(day), 1), 366))


def validate_and_normalize_payload(payload: dict) -> tuple[dict | None, list[str]]:
    """Validate an incoming prediction payload and return normalized raw fields or errors."""
    if not isinstance(payload, dict):
        return None, ["Request payload must be a JSON object."]

    errors = []
    cleaned = {}

    # Numeric date/time fields
    try:
        occ_year = int(payload.get("OCC_YEAR", 2024))
        if not (2000 <= occ_year <= 2035):
            errors.append("OCC_YEAR must be between 2000 and 2035.")
        cleaned["OCC_YEAR"] = occ_year
    except (TypeError, ValueError):
        errors.append("OCC_YEAR must be a valid integer.")

    occ_month = str(payload.get("OCC_MONTH", "")).strip()
    if occ_month not in MONTH_TO_NUM:
        errors.append(f"OCC_MONTH must be one of: {', '.join(VALID_MONTHS)}.")
    cleaned["OCC_MONTH"] = occ_month

    try:
        occ_day = int(payload.get("OCC_DAY", 1))
        if not (1 <= occ_day <= 31):
            errors.append("OCC_DAY must be between 1 and 31.")
        cleaned["OCC_DAY"] = occ_day
    except (TypeError, ValueError):
        errors.append("OCC_DAY must be a valid integer.")

    occ_dow = str(payload.get("OCC_DOW", "")).strip()
    if occ_dow not in VALID_DAYS_OF_WEEK:
        errors.append(f"OCC_DOW must be one of: {', '.join(VALID_DAYS_OF_WEEK)}.")
    cleaned["OCC_DOW"] = occ_dow

    try:
        occ_hour = int(payload.get("OCC_HOUR", 0))
        if not (0 <= occ_hour <= 23):
            errors.append("OCC_HOUR must be between 0 and 23.")
        cleaned["OCC_HOUR"] = occ_hour
    except (TypeError, ValueError):
        errors.append("OCC_HOUR must be a valid integer (0-23).")

    # Categorical fields
    for field in ["DIVISION", "PREMISES_TYPE", "LOCATION_TYPE", "NEIGHBOURHOOD_158"]:
        val = str(payload.get(field, "")).strip()
        if not val:
            errors.append(f"{field} is required.")
        cleaned[field] = val

    # Coordinates (allow 0,0 sentinel or Toronto-area lat/long)
    try:
        lat = float(payload.get("LAT_WGS84"))
        lon = float(payload.get("LONG_WGS84"))
        if not ((lat == 0 and lon == 0) or (43.0 <= lat <= 44.5 and -80.5 <= lon <= -78.5)):
            errors.append("Coordinates must be in the Greater Toronto Area (Lat ~43.58-43.84, Long ~-79.64 to -79.12) or (0, 0).")
        cleaned["LAT_WGS84"] = lat
        cleaned["LONG_WGS84"] = lon
    except (TypeError, ValueError):
        errors.append("LAT_WGS84 and LONG_WGS84 must be valid numbers.")

    if errors:
        return None, errors

    # Optional OCC_DOY override or compute from date
    if payload.get("OCC_DOY") not in (None, ""):
        try:
            cleaned["OCC_DOY"] = int(payload["OCC_DOY"])
        except (TypeError, ValueError):
            cleaned["OCC_DOY"] = _compute_day_of_year(
                cleaned["OCC_YEAR"], cleaned["OCC_MONTH"], cleaned["OCC_DAY"]
            )
    else:
        cleaned["OCC_DOY"] = _compute_day_of_year(
            cleaned["OCC_YEAR"], cleaned["OCC_MONTH"], cleaned["OCC_DAY"]
        )

    return cleaned, []


def build_feature_dataframe(records: list[dict], input_features: list[str]) -> pd.DataFrame:
    """Transform normalized raw occurrence records into the 23-column feature DataFrame."""
    df = pd.DataFrame(records)

    for col in ["OCC_MONTH", "OCC_DOW", "DIVISION", "LOCATION_TYPE", "PREMISES_TYPE", "NEIGHBOURHOOD_158"]:
        df[col] = df[col].astype(str).str.strip()

    for col in ["OCC_YEAR", "OCC_DAY", "OCC_DOY", "OCC_HOUR", "LONG_WGS84", "LAT_WGS84"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["IS_ZERO_COORDS"] = ((df["LONG_WGS84"] == 0) | (df["LAT_WGS84"] == 0)).astype(int)
    df["IS_NSA_HOOD"] = (df["NEIGHBOURHOOD_158"] == "NSA").astype(int)
    df["IS_MISSING_LOC_TYPE"] = df["LOCATION_TYPE"].isin(["", "Unknown", "nan", "None"]).astype(int)

    df.loc[df["LONG_WGS84"] == 0, "LONG_WGS84"] = np.nan
    df.loc[df["LAT_WGS84"] == 0, "LAT_WGS84"] = np.nan

    month_num = df["OCC_MONTH"].map(MONTH_TO_NUM).fillna(1)
    df["HOUR_SIN"] = np.sin(2 * np.pi * df["OCC_HOUR"] / 24.0)
    df["HOUR_COS"] = np.cos(2 * np.pi * df["OCC_HOUR"] / 24.0)
    df["MONTH_SIN"] = np.sin(2 * np.pi * month_num / 12.0)
    df["MONTH_COS"] = np.cos(2 * np.pi * month_num / 12.0)
    df["DOY_SIN"] = np.sin(2 * np.pi * df["OCC_DOY"] / 366.0)
    df["DOY_COS"] = np.cos(2 * np.pi * df["OCC_DOY"] / 366.0)

    df["IS_WEEKEND"] = df["OCC_DOW"].isin(["Saturday", "Sunday"]).astype(int)
    df["TIME_OF_DAY"] = pd.cut(
        df["OCC_HOUR"],
        bins=[-1, 5, 11, 17, 23],
        labels=["Late_Night", "Morning", "Afternoon", "Evening"]
    ).astype(object)

    return df[input_features].copy()
