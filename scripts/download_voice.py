"""
Download JARVIS's natural voice (Kokoro, about 350 MB) once.
Run from the project folder: python -m scripts.download_voice
"""
import hashlib
import urllib.request

from jarvis.speech import KOKORO_FOLDER

URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/"
FILES = {
    "voices-v1.0.bin": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d",
    "kokoro-v1.0.onnx": "beb0d1848dee9a49da392cc3df26958d46cfa35d321edf434f52949153f0df3a",
}


def main():
    KOKORO_FOLDER.mkdir(parents=True, exist_ok=True)

    for name, expected in FILES.items():
        target = KOKORO_FOLDER / name

        if target.is_file():
            print(f"{name}: already there")
            continue

        # Saved under another name until complete, so a broken file is never used.
        partial = target.with_suffix(".partial")
        digest = hashlib.sha256()
        done = 0

        with urllib.request.urlopen(URL + name) as reply, partial.open("wb") as file:
            total = int(reply.headers.get("Content-Length", 0))

            while block := reply.read(1 << 20):
                file.write(block)
                digest.update(block)
                done += len(block)
                print(f"\r{name}: {done >> 20} of {total >> 20} MB", end="", flush=True)

        print()

        if digest.hexdigest() != expected:
            partial.unlink()
            raise SystemExit(f"{name}: the download is damaged. Run this again.")

        partial.replace(target)

    print("The voice is ready.")


if __name__ == "__main__":
    main()
