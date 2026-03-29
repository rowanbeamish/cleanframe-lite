import re
import pandas as pd


NULL_LIKE_VALUES = {"", "n/a", "na", "null", "none"}

ID_LIKE_KEYWORDS = {
    "id", "code", "ref", "reference", "postcode", "zip", "phone", "mobile"
}

DATE_LIKE_KEYWORDS = {
    "date", "time", "timestamp", "created", "updated", "start", "end"
}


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


def is_id_like_column(column_name: str) -> bool:
    name = column_name.lower()
    return any(keyword in name for keyword in ID_LIKE_KEYWORDS)


def is_date_like_column(column_name: str) -> bool:
    name = column_name.lower()
    return any(keyword in name for keyword in DATE_LIKE_KEYWORDS)


def try_infer_series_type(series: pd.Series) -> pd.Series:
    if pd.api.types.is_numeric_dtype(series) or pd.api.types.is_datetime64_any_dtype(series):
        return series

    non_null = series.dropna()
    if non_null.empty:
        return series.astype("string")

    col_name = str(series.name).lower() if series.name else ""

    # Preserve identifier-like columns as strings
    if is_id_like_column(col_name):
        return series.astype("string")

    # Numeric inference
    numeric_candidate = pd.to_numeric(series, errors="coerce")
    numeric_success_rate = numeric_candidate.notna().sum() / len(non_null)

    if numeric_success_rate >= 0.9:
        non_null_numeric = numeric_candidate.dropna()

        if not non_null_numeric.empty and (non_null_numeric % 1 == 0).all():
            return numeric_candidate.astype("Int64")

        return numeric_candidate.astype("Float64")

    # Datetime inference
    datetime_candidate = pd.to_datetime(
        series, errors="coerce", format="mixed")
    datetime_success_rate = datetime_candidate.notna().sum() / len(non_null)

    if is_date_like_column(col_name):
        if datetime_success_rate >= 0.6:
            return datetime_candidate

    elif datetime_success_rate >= 0.9:
        return datetime_candidate

    return series.astype("string")


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    cleaned = df.copy()

    cleaned.columns = [standardise_column_name(col) for col in cleaned.columns]
    cleaned = cleaned.map(clean_string_value)

    for col in cleaned.columns:
        cleaned[col] = try_infer_series_type(cleaned[col])

    cleaned = cleaned.drop_duplicates()

    return cleaned


def semantic_type_for_series(series: pd.Series) -> str:
    col_name = str(series.name).lower() if series.name else ""

    if is_id_like_column(col_name):
        return "identifier"

    if pd.api.types.is_datetime64_any_dtype(series):
        return "date"

    if pd.api.types.is_integer_dtype(series) or pd.api.types.is_float_dtype(series):
        return "number"

    return "text"


def profile_dataframe(df: pd.DataFrame) -> dict:
    return {
        "row_count": int(len(df)),
        "columns": [str(col) for col in df.columns],
        "null_counts": {str(k): int(v) for k, v in df.isna().sum().to_dict().items()},
        "dtypes": {str(k): str(v) for k, v in df.dtypes.to_dict().items()},
        "semantic_types": {str(col): semantic_type_for_series(df[col]) for col in df.columns},
    }


def prepare_download_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    export_df = df.copy()

    for col in export_df.columns:
        if pd.api.types.is_datetime64_any_dtype(export_df[col]):
            export_df[col] = export_df[col].dt.strftime("%Y-%m-%d")

    return export_df
