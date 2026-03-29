import io
import pandas as pd
import streamlit as st

from cleaning import clean_dataframe, profile_dataframe


st.set_page_config(
    page_title="CleanFrame Lite",
    page_icon="🧹",
    layout="wide",
)


def to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")


st.title("🧹 CleanFrame Lite")
st.caption(
    "Upload a messy CSV and get back a cleaner, analysis-ready version in seconds.")

with st.expander("What this does", expanded=False):
    st.markdown(
        """
        **CleanFrame Lite** applies a small set of deterministic cleaning rules:

        - standardises column names
        - trims whitespace
        - normalises common null values
        - attempts lightweight type inference
        - removes exact duplicate rows

        This is intentionally opinionated and minimal.
        """
    )

uploaded_file = st.file_uploader("Upload a CSV file", type=["csv"])

if uploaded_file is None:
    st.info("Upload a CSV to get started.")
    st.markdown(
        """
        **Privacy note:** files are processed in-memory during your session.
        No database, account system, or permanent storage is used in this app.
        """
    )
    st.stop()

try:
    df_raw = pd.read_csv(uploaded_file)
except Exception as exc:
    st.error(f"Could not read that CSV file: {exc}")
    st.stop()

st.subheader("Raw data preview")
st.dataframe(df_raw.head(20), use_container_width=True)

if st.button("Clean data", type="primary"):
    try:
        df_clean = clean_dataframe(df_raw)
        raw_profile = profile_dataframe(df_raw)
        clean_profile = profile_dataframe(df_clean)
    except Exception as exc:
        st.error(f"Something went wrong while cleaning the data: {exc}")
        st.stop()

    st.success("Cleaning complete.")

    metric_1, metric_2, metric_3 = st.columns(3)
    metric_1.metric("Rows before", raw_profile["row_count"])
    metric_2.metric("Rows after", clean_profile["row_count"])
    metric_3.metric(
        "Duplicates removed",
        raw_profile["row_count"] - clean_profile["row_count"],
    )

    st.subheader("Cleaned data preview")
    st.dataframe(df_clean.head(20), use_container_width=True)

    before_col, after_col = st.columns(2)

    with before_col:
        st.markdown("### Before")
        st.write(f"**Columns:** {len(raw_profile['columns'])}")
        st.write("**Column names**")
        st.code("\n".join(raw_profile["columns"]) or "(none)")
        st.write("**Detected types**")
        st.json(raw_profile["dtypes"])
        st.write("**Null counts**")
        st.json(raw_profile["null_counts"])

    with after_col:
        st.markdown("### After")
        st.write(f"**Columns:** {len(clean_profile['columns'])}")
        st.write("**Column names**")
        st.code("\n".join(clean_profile["columns"]) or "(none)")
        st.write("**Detected types**")
        st.json(clean_profile["dtypes"])
        st.write("**Null counts**")
        st.json(clean_profile["null_counts"])

    st.download_button(
        label="Download cleaned CSV",
        data=to_csv_bytes(df_clean),
        file_name="cleaned_data.csv",
        mime="text/csv",
    )

    st.markdown("---")
    st.caption(
        "CleanFrame Lite is a tiny, deterministic data-cleaning tool built for fast analyst workflows."
    )
