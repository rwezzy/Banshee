"""Explicit, one-time download of the CPU models. Run from the repository root."""
import hashlib
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from zipfile import ZipFile

ASSETS = {
    "yamnet.tflite": (
        "https://storage.googleapis.com/mediapipe-models/audio_classifier/yamnet/float32/1/yamnet.tflite",
        "4d8b4a53282dc83ef04e3e7dbc4fbc98082e34e44ed798e16c3a0cdd4c584faf"),
    "vosk-model-small-en-us-0.15": (
        "https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip",
        "30f26242c4eb449f948e42cb302dd7a686cb29a3423a8367f99ff41780942498"),
}


def main():
    root = Path(".models")
    root.mkdir(exist_ok=True)
    for name, (url, checksum) in ASSETS.items():
        target = root / name
        if target.exists():
            print(f"Using installed asset {target}")
            continue
        with TemporaryDirectory(dir=root) as directory:
            tmp = Path(directory)
            archive = tmp / "download"
            with urlopen(url, timeout=60) as incoming, archive.open("wb") as out:
                shutil.copyfileobj(incoming, out)
            with archive.open("rb") as src:
                if hashlib.file_digest(src, "sha256").hexdigest() != checksum:
                    raise ValueError(f"Unexpected download checksum for {name}")
            if name.endswith(".tflite"):
                archive.replace(target)
            else:
                with ZipFile(archive) as package:
                    package.extractall(tmp)
                (tmp / name).replace(target)
        print(f"Installed {target}")


if __name__ == "__main__":
    main()
