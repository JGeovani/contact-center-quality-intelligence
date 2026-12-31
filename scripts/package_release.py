"""Build the CCQI distribution from an explicit set of project files."""
from hashlib import sha256
from pathlib import Path
from shutil import copyfile
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from ccqi import __version__

NAME = f"CCQI-v{__version__}"
FILES = (
    "README.md", "CHANGELOG.md", "app.py", "demo.py", "requirements.txt", "requirements-dev.txt",
    ".gitignore", ".streamlit/config.toml", ".github/workflows/ci.yml", "scripts/package_release.py",
    "ccqi/*.py", "tests/test_*.py", "docs/*.md", "docs/imagens/*.jpg", "docs/CCQI-2026-11.pdf",
    "data/demo_actions.csv", "data/demo_interactions.csv", "data/demo_audits.csv",
    "data/demo_ratings.csv", "data/demo_kpis.csv", "powerbi/README.md", "powerbi/build.py",
    "powerbi/CCQI-PowerBI.zip", "powerbi/CCQI.pbip", "powerbi/*.dax",
    "powerbi/CCQI.Report/definition.pbir", "powerbi/CCQI.Report/definition/**/*.json",
    "powerbi/CCQI.SemanticModel/model.bim", "powerbi/CCQI.SemanticModel/definition.pbism",
)


def sources():
    files = set()
    for pattern in FILES:
        paths = list(ROOT.glob(pattern))
        if not paths:
            raise FileNotFoundError(pattern)
        for path in paths:
            if not path.is_file() or path.resolve() != path or ".pbi" in path.parts:
                raise ValueError(path)
            files.add(path.relative_to(ROOT).as_posix())
    return sorted(files)


def build(output):
    output.mkdir(parents=True, exist_ok=True)
    archive = output / f"{NAME}.zip"
    with ZipFile(archive, "w") as z:
        for name in sources():
            info = ZipInfo(f"{NAME}/{name}", (2026, 12, 31, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            z.writestr(info, (ROOT / name).read_bytes(), compress_type=ZIP_DEFLATED)
    assets = [archive]
    for name in ("powerbi/CCQI-PowerBI.zip", "docs/CCQI-2026-11.pdf"):
        assets.append(output / Path(name).name)
        copyfile(ROOT / name, assets[-1])
    (output / "SHA256SUMS").write_text(
        "".join(f"{sha256(f.read_bytes()).hexdigest()}  {f.name}\n" for f in assets),
        encoding="ascii", newline="\n")
    return archive


if __name__ == "__main__":
    print(build(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dist"))
