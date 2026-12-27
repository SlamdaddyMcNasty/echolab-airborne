"""Create a portable archive from the clean PyInstaller build."""
from hashlib import file_digest
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import shutil

ROOT = Path(__file__).resolve().parent
NAME = "EchoLab-Airborne-6.0.0-Windows-x64"


def package():
    app = ROOT / "dist" / "EchoLabAirborne"
    output = ROOT / "release"
    output.mkdir(exist_ok=True)
    if not (app / "EchoLabAirborne.exe").is_file() or not (app / "_internal").is_dir():
        raise SystemExit("Run Build.ps1 first")
    for name in ("GUIDE.md", "BRIEFINGS.md", "SCENARIOS.md", "ROADMAP.md", "RELEASE.md"):
        shutil.copyfile(ROOT / name, app / name)
    shutil.copyfile(ROOT / "GUIDE.md", app / "README.md")
    shutil.copytree(ROOT / "notices", app / "Licenses" / "Runtime", dirs_exist_ok=True)
    archive = output / (NAME + ".zip")
    with ZipFile(archive, "w", ZIP_DEFLATED, compresslevel=6) as bundle:
        for path in sorted(app.rglob("*")):
            if path.is_symlink() or path.is_junction():
                raise ValueError(f"Unexpected link: {path}")
            if not path.is_file():
                continue
            if path.suffix.lower() in {".sqlite", ".db", ".log", ".key", ".pem", ".env"}:
                raise ValueError(f"Unexpected data: {path}")
            bundle.write(path, NAME + "/" + path.relative_to(app).as_posix())
    with ZipFile(archive) as bundle:
        bad = bundle.testzip()
        if bad:
            raise ValueError(f"Archive check failed for {bad}")
    with archive.open("rb") as stream:
        checksum = file_digest(stream, "sha256").hexdigest()
    archive.with_suffix(".zip.sha256").write_text(
        f"{checksum}  {archive.name}\n", encoding="ascii", newline="\n")
    print(archive.name, archive.stat().st_size, checksum)


if __name__ == "__main__":
    package()

