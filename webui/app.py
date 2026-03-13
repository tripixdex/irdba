from __future__ import annotations

import io
import sqlite3
import tempfile
from pathlib import Path
from typing import Dict, List, Tuple

import pandas as pd
import streamlit as st

from src.profiling.csv_profiler import profile_csv
from src.runtime import app_service
from src.runtime.demo_runner import (
    build_database,
    collect_schema_overview,
    render_schema_overview,
    run_sample_queries,
)
from src.utils.paths import DEFAULT_DB_PATH, DEFAULT_SCHEMA_PATH, RAW_DATA_DIR, ROOT_DIR

st.set_page_config(page_title="IRDBA Web UI", layout="wide")

DEMO_DB_PATH = DEFAULT_DB_PATH
DEMO_SCHEMA_PATH = DEFAULT_SCHEMA_PATH


def _init_session_state():
    st.session_state.setdefault("upload_dir", Path(tempfile.mkdtemp(prefix="irdba_upload_")))
    st.session_state.setdefault("profiles", {})  # type: Dict[str, dict]
    st.session_state.setdefault("log", [])  # type: List[str]


def log(message: str):
    st.session_state["log"].append(message)


def save_uploaded_files(files) -> Path:
    upload_dir = st.session_state["upload_dir"]
    upload_dir.mkdir(parents=True, exist_ok=True)
    for f in files:
        target = upload_dir / f.name
        with target.open("wb") as out:
            out.write(f.getbuffer())
    return upload_dir


def preview_csv(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, sep=";", nrows=5, encoding="utf-8-sig")
    return df


def render_profiles(profiles: Dict[str, dict]):
    for table, profile in profiles.items():
        st.subheader(f"{table}")
        df_preview = preview_csv(Path(profile["file_path"]))
        st.caption(f"Preview ({len(df_preview)} rows shown)")
        st.dataframe(df_preview.reset_index(drop=True), use_container_width=True)

        cols = profile["columns"]
        details = pd.DataFrame(
            [
                {
                    "column": name,
                    "type": meta["type"],
                    "nullable": meta["nullable"],
                    "unique": meta["unique"],
                }
                for name, meta in cols.items()
            ]
        )
        st.caption("Detected columns")
        st.dataframe(details.reset_index(drop=True), use_container_width=True)


def profile_uploads(upload_dir: Path) -> Dict[str, dict]:
    profiles = {}
    for csv_file in sorted(upload_dir.glob("*.csv")):
        prof = profile_csv(csv_file)
        prof["file_path"] = str(csv_file)
        profiles[csv_file.stem] = prof
    return profiles


def run_build(upload_dir: Path):
    st.session_state["log"] = []
    log("Starting build pipeline...")
    data_dir = upload_dir if any(upload_dir.glob("*.csv")) else RAW_DATA_DIR
    log(f"Using data directory: {data_dir}")
    log("Analyzing CSV files...")
    schemas, fks = app_service.analyze(data_dir=data_dir)
    log(f"Detected tables: {', '.join(sorted(schemas))}")

    log("Generating DDL and creating SQLite database...")
    build_database(data_dir=data_dir, db_path=DEMO_DB_PATH, schema_path=DEMO_SCHEMA_PATH)
    log(f"Database created at {DEMO_DB_PATH}")
    log(f"Schema written to {DEMO_SCHEMA_PATH}")
    log("Build finished.")


def schema_explorer():
    if not DEMO_DB_PATH.exists():
        st.info("Build the database first.")
        return

    overview = collect_schema_overview(DEMO_DB_PATH)

    for table in overview:
        with st.expander(f"{table.name} (rows: {table.row_count})", expanded=False):
            col_df = pd.DataFrame(
                [
                    {
                        "column": col.name,
                        "type": col.col_type,
                        "primary_key": col.is_pk,
                    }
                    for col in table.columns
                ]
            )
            st.dataframe(col_df.reset_index(drop=True), use_container_width=True)

            fk_df = pd.DataFrame(
                [
                    {
                        "from": fk.from_column,
                        "to_table": fk.to_table,
                        "to_column": fk.to_column,
                    }
                    for fk in table.foreign_keys
                ]
            )
            if fk_df.empty:
                st.caption("Foreign keys: not enforced (inference pending)")
            else:
                st.caption("Foreign keys")
                st.dataframe(fk_df.reset_index(drop=True), use_container_width=True)


def sql_console():
    st.subheader("SQL Console")
    if not DEMO_DB_PATH.exists():
        st.info("Build the database first.")
        return

    query = st.text_area("SQL", value="SELECT * FROM customer LIMIT 5;", height=160)
    if st.button("Run query"):
        try:
            with sqlite3.connect(DEMO_DB_PATH) as conn:
                cur = conn.execute(query)
                if cur.description:
                    df = pd.DataFrame(cur.fetchall(), columns=[c[0] for c in cur.description])
                    st.dataframe(df.reset_index(drop=True), use_container_width=True)
                else:
                    st.success(f"Query executed. Rows affected: {cur.rowcount}")
        except Exception as exc:  # noqa: BLE001
            st.error(str(exc))


def download_buttons():
    cols = st.columns(2)
    if DEMO_DB_PATH.exists():
        with cols[0]:
            st.download_button(
                "Download irdba.sqlite",
                data=DEMO_DB_PATH.read_bytes(),
                file_name="irdba.sqlite",
                mime="application/octet-stream",
            )
    if DEMO_SCHEMA_PATH.exists():
        with cols[1]:
            st.download_button(
                "Download schema.sql",
                data=DEMO_SCHEMA_PATH.read_bytes(),
                file_name="schema.sql",
                mime="text/sql",
            )


def main():
    _init_session_state()

    st.title("IRDBA Web UI")
    st.caption(f"Repo root: {ROOT_DIR}")

    tabs = st.tabs(["Upload CSVs", "Build DB", "Schema Explorer", "SQL Console"])

    with tabs[0]:
        st.header("Upload CSVs")
        uploaded = st.file_uploader("Upload CSV files", type=["csv"], accept_multiple_files=True)
        if uploaded:
            upload_dir = save_uploaded_files(uploaded)
            profiles = profile_uploads(upload_dir)
            st.session_state["profiles"] = profiles
            st.success(f"Uploaded {len(uploaded)} file(s) to {upload_dir}")
            render_profiles(profiles)
        elif st.session_state["profiles"]:
            st.info("Using previously uploaded files.")
            render_profiles(st.session_state["profiles"])
        else:
            st.info(f"No uploads yet. Using sample data in {RAW_DATA_DIR}")

    with tabs[1]:
        st.header("Build SQLite DB")
        if st.button("Build SQLite DB"):
            run_build(st.session_state["upload_dir"])
        st.text_area("Build log", value="\n".join(st.session_state["log"]), height=200)
        download_buttons()

    with tabs[2]:
        st.header("Schema Explorer")
        schema_explorer()

    with tabs[3]:
        sql_console()
        st.markdown("### Sample insights")
        for block in run_sample_queries(DEMO_DB_PATH) if DEMO_DB_PATH.exists() else []:
            st.code(block)


if __name__ == "__main__":
    main()
