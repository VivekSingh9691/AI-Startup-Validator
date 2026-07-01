"""Convert UTF-16 LE files to UTF-8 (Windows Cursor artifact)."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXTENSIONS = {".py", ".tsx", ".ts", ".json", ".md"}


def is_utf16_le(data: bytes) -> bool:
    if data.startswith(b"\xff\xfe"):
        return True
    if len(data) > 2 and data[1:2] == b"\x00":
        return True
    return False


def fix_file(path: Path) -> bool:
    data = path.read_bytes()
    if not is_utf16_le(data):
        return False
    text = data.decode("utf-16-le")
    path.write_text(text, encoding="utf-8")
    print(f"fixed {path}")
    return True


def main() -> None:
    targets = [
        ROOT / "backend" / "app",
        ROOT / "backend" / "tests",
        ROOT / "frontend" / "src",
        ROOT / "frontend" / "package.json",
    ]
    count = 0
    for target in targets:
        if target.is_file():
            if fix_file(target):
                count += 1
            continue
        for path in target.rglob("*"):
            if path.is_file() and path.suffix in EXTENSIONS:
                if fix_file(path):
                    count += 1
    print(f"Done. Fixed {count} file(s).")


if __name__ == "__main__":
    main()
