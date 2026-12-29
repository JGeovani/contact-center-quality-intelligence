"""Entrada do Streamlit Community Cloud. Cada sessão recebe uma base própria."""
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory

import streamlit as st

if "_demo_directory" not in st.session_state:
    st.session_state["_demo_directory"] = TemporaryDirectory(prefix="ccqi-")

directory = st.session_state["_demo_directory"]
run_path(
    str(Path(__file__).with_name("app.py")),
    init_globals={"DEMO_DATABASE": Path(directory.name) / "demo.sqlite"},
)
