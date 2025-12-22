from pathlib import Path
import tempfile
import shutil
import streamlit as st

from src.profiling.csv_profiler import profile_csv
from src.profiling.stats import detect_primary_key_candidates
from src.schema.designer import design_table_schema
from src.schema.matcher import detect_foreign_keys
from src.schema.fk_calibration import calibrate_foreign_keys
from src.schema.ddl_generator import generate_schema_ddl

st.set_page_config(
    page_title="IRDBA",
    layout="centered"
)

st.title("IRDBA")
st.caption("Intelligent Reconstruction of Database Architecture")

st.markdown(
    """
    Загрузите CSV-файлы без схемы —
    система автоматически восстановит структуру базы данных.
    """
)

uploaded_files = st.file_uploader(
    "CSV файлы",
    type=["csv"],
    accept_multiple_files=True
)

if uploaded_files:
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)

        for file in uploaded_files:
            with open(tmpdir / file.name, "wb") as f:
                f.write(file.getbuffer())

        st.success(f"Загружено файлов: {len(uploaded_files)}")

        profiles = {}
        schemas = {}

        errors = []

        with st.spinner("Профилирование данных..."):
            for csv_file in tmpdir.glob("*.csv"):
                try:
                    profile = profile_csv(csv_file)
                    profiles[csv_file.stem] = profile
                except Exception as e:
                    errors.append((csv_file.name, str(e)))

        if errors:
            st.error("Некоторые файлы не удалось обработать:")
            for fname, msg in errors:
                st.write(f"- {fname}: {msg}")

        if not profiles:
            st.stop()

        with st.spinner("Проектирование схемы..."):
            for name, profile in profiles.items():
                schemas[name] = design_table_schema(
                    name,
                    profile,
                    detect_primary_key_candidates(profile),
                )

        with st.spinner("Поиск связей между таблицами..."):
            fks_raw = detect_foreign_keys(schemas, profiles)
            fks = calibrate_foreign_keys(fks_raw, schemas)

        with st.spinner("Генерация SQL..."):
            ddl = generate_schema_ddl(schemas, fks)

        st.subheader("Результат")

        if ddl:
            st.code("\n".join(ddl), language="sql")
        else:
            st.warning("Связи не были обнаружены. Схема сгенерирована без FOREIGN KEY.")

        st.download_button(
            label="Скачать schema.sql",
            data="\n".join(ddl),
            file_name="schema.sql",
            mime="text/sql"
        )
