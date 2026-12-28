from pathlib import Path
from zipfile import ZipFile
import shutil

ROOT = Path(__file__).resolve().parents[1]
DESTINATION = ROOT / "workspace"


def main():
    """Make a runnable working copy while preserving the tracked originals."""
    DESTINATION.mkdir(exist_ok=True)
    destination = DESTINATION.resolve()
    for original in ROOT.iterdir():
        if not original.is_file() or original.suffix == ".zip":
            continue
        if original.suffix in {".csv", ".xlsx", ".txt", ".nc", ".aod", ".asy", ".rin", ".siz", ".ssa", ".vol", ".ipynb"}:
            target = destination / original.name
            if not target.exists():
                shutil.copyfile(original, target)

    count = 0
    for archive in sorted(ROOT.glob("*.zip")):
        with ZipFile(archive) as source:
            for member in source.infolist():
                if member.is_dir():
                    continue
                target = (destination / member.filename).resolve()
                if not target.is_relative_to(destination):
                    raise ValueError(f"Archive member is outside the workspace: {member.filename}")
                target.parent.mkdir(parents=True, exist_ok=True)
                if not target.exists():
                    target.write_bytes(source.read(member))
                count += 1
    print(f"Prepared {count} archived files in {destination}")


if __name__ == "__main__":
    main()
