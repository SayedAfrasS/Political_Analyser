"""
Data Ingestion Module
Handles CSV/Excel loading, cleaning, and metadata extraction.
"""

import io
import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple, List


def ingest_file(content: bytes, filename: str) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Load and clean a dataset file. Returns (DataFrame, metadata)."""
    if filename.endswith(".csv"):
        df = pd.read_csv(io.BytesIO(content))
    elif filename.endswith((".xlsx", ".xls")):
        df = pd.read_excel(io.BytesIO(content))
    else:
        raise ValueError(f"Unsupported file format: {filename}")

    df = df.dropna(axis=1, how="all")
    df = df.dropna(axis=0, how="all")

    metadata = build_metadata(df, filename)
    return df, metadata


def build_metadata(df: pd.DataFrame, filename: str) -> Dict[str, Any]:
    """Build comprehensive metadata for the dataset."""
    columns_info: List[Dict] = []
    for col in df.columns:
        series = df[col]
        samples = series.dropna().head(3).tolist()
        safe_samples = [_safe(v) for v in samples]
        columns_info.append({
            "name": col,
            "dtype": str(series.dtype),
            "non_null": int(series.count()),
            "null_count": int(series.isnull().sum()),
            "unique_count": int(series.nunique()),
            "sample_values": safe_samples,
        })

    return {
        "filename": filename,
        "row_count": len(df),
        "column_count": len(df.columns),
        "columns": columns_info,
    }


def _safe(v):
    """Convert numpy types to JSON-safe Python types."""
    if isinstance(v, (np.integer,)):
        return int(v)
    elif isinstance(v, (np.floating,)):
        return round(float(v), 4)
    return str(v)
