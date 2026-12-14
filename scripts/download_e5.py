"""Explicit one-time install. No environment files or HF account required."""
import hashlib
import shutil
from pathlib import Path
from urllib.request import urlopen

REVISION = "614241f622f53c4eeff9890bdc4f31cfecc418b3"
BASE = f"https://huggingface.co/intfloat/multilingual-e5-small/resolve/{REVISION}"
DEST = Path(__file__).resolve().parents[1] / ".cache" / "multilingual-e5-small"
FILES = {
    "tokenizer.json": "0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39",
    "onnx/model.onnx": "ca456c06b3a9505ddfd9131408916dd79290368331e7d76bb621f1cba6bc8665",
}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    for name, expected in FILES.items():
        target = DEST / Path(name).name
        if not target.exists() or digest(target) != expected:
            part = target.with_suffix(".part")
            with urlopen(f"{BASE}/{name}?download=true", timeout=120) as response, part.open("wb") as out:
                shutil.copyfileobj(response, out, 1024 * 1024)
            if digest(part) != expected:
                raise ValueError(f"SHA-256 mismatch for {name}")
            part.replace(target)
        print(name, target.stat().st_size, "SHA-256 OK", flush=True)


if __name__ == "__main__":
    main()
