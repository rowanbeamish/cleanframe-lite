import re
import pandas as pd


NULL_LIKE_VALUES = {"", "n/a", "na", "null", "none"}


def standardise_column_name(name: str) -> str:
    name = str(name).strip().lower()
    name = re.sub(r"[^\w\s]", "", name)
    name = re.sub(r"\s+", "_", name)
    name = re.sub(r"_+", "_", name)
    return name.strip("_")


def clean_string_value(value):
    if not isinstance(value, str):
        return value

    cleaned = value.strip()
    if cleaned.lower() in NULL_LIKE_VALUES:
        return pd.NA

    return cleaned


def try_infer_series_type(series: pd.Series) -> pd.Series:
    if pd.api.types.is_numeric_dtype(series) or pd.api.types.is_datetime64_any_dtype(series):
        return series

    non_null = series.dropna()
    if non_null.empty:
        return series

    # Try numeric first
    numeric_candidate = pd.to_numeric(series, errors="coerce")
    numeric_success_rate = numeric_candidate.notna().sum() / len(non_null)
    if numeric_success_rate >= 0.8:
        return numeric_candidate

    # Try datetime with mixed formats
    datetime_candidate = pd.to_datetime(
        series, errors="coerce", format="mixed")
    datetime_success_rate = datetime_candidate.notna().sum() / len(non_null)
    if datetime_success_rate >= 0.6:
        return datetime_candidate

    return series


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    cleaned = df.copy()

    cleaned.columns = [standardise_column_name(col) for col in cleaned.columns]

    cleaned = cleaned.map(clean_string_value)

    for col in cleaned.columns:
        cleaned[col] = try_infer_series_type(cleaned[col])

    for col in cleaned.columns:
        if pd.api.types.is_datetime64_any_dtype(cleaned[col]):
            cleaned[col] = cleaned[col].dt.strftime("%Y-%m-%d")

    cleaned = cleaned.drop_duplicates()

    return cleaned


def profile_dataframe(df: pd.DataFrame) -> dict:
    return {
        "row_count": int(len(df)),
        "columns": [str(col) for col in df.columns],
        "null_counts": {str(k): int(v) for k, v in df.isna().sum().to_dict().items()},
        "dtypes": {str(k): str(v) for k, v in df.dtypes.to_dict().items()},
    }
