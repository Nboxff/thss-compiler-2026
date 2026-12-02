"""Package compiler sources for submission to the course autograder."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]


def main():
    with ZipFile("project.zip", "w", ZIP_DEFLATED) as archive:
        archive.write(ROOT / "CMakeLists.txt", "CMakeLists.txt")
        for directory in ("src", "grammar"):
            for path in sorted((ROOT / directory).rglob("*")):
                if path.is_file():
                    archive.write(path, path.relative_to(ROOT))
    print(
        "Compressed archive generated: project.zip. Please submit this archive to GradeScope."
    )


if __name__ == "__main__":
    main()
