"""Confere o conteúdo da distribuição de portfólio."""
from hashlib import sha256
from zipfile import ZipFile

from ccqi import __version__
from scripts.package_release import ROOT, build


def test_distribution(tmp_path):
    archive = build(tmp_path)
    prefix = f"CCQI-v{__version__}/"
    assert archive.name == prefix[:-1] + ".zip"
    with ZipFile(archive) as package:
        assert package.testzip() is None
        files = {name.removeprefix(prefix) for name in package.namelist()}
        assert {"README.md", "CHANGELOG.md", "demo.py", "app.py", ".streamlit/config.toml",
                "docs/estudos.md", "powerbi/CCQI-PowerBI.zip", "data/demo_kpis.csv"} <= files
        for name in files:
            assert not any(token in name.lower() for token in
                           (".sqlite", ".db", ".env", ".pbi/", "secrets.toml", "__pycache__", ".pyc"))
            assert package.read(prefix + name) == (ROOT / name).read_bytes()
    hashes = (tmp_path / "SHA256SUMS").read_text().splitlines()
    assert len(hashes) == 3
    for line in hashes:
        digest, filename = line.split()
        assert digest == sha256((tmp_path / filename).read_bytes()).hexdigest()
