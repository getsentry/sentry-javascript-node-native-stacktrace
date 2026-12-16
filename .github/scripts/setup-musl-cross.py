#!/usr/bin/env python3
"""Downloads the aarch64 musl cross toolchain from musl.cc and unpacks it into the working directory."""

import hashlib
import subprocess
import tarfile
import time
import urllib.request

URL = "https://musl.cc/aarch64-linux-musl-cross.tgz"
SHA256 = "c909817856d6ceda86aa510894fa3527eac7989f0ef6e87b5721c58737a06c38"
ARCHIVE = "aarch64-linux-musl-cross.tgz"
ATTEMPTS = 5


def download() -> None:
    for attempt in range(1, ATTEMPTS + 1):
        try:
            with urllib.request.urlopen(URL, timeout=60) as resp, open(ARCHIVE, "wb") as f:
                while chunk := resp.read(1 << 20):
                    f.write(chunk)
            return
        except OSError as e:
            if attempt == ATTEMPTS:
                raise
            delay = 2**attempt
            print(f"download of {URL} failed ({e}), retrying in {delay}s", flush=True)
            time.sleep(delay)


def main() -> None:
    download()
    with open(ARCHIVE, "rb") as f:
        got = hashlib.sha256(f.read()).hexdigest()
    if got != SHA256:
        raise SystemExit(f"{ARCHIVE}: sha256 {got}, expected {SHA256}")
    # The toolchain's sysroot has absolute symlinks (ld-musl), which the
    # default "data" filter of newer Pythons rejects. The archive is trusted
    # once its SHA-256 matches.
    with tarfile.open(ARCHIVE) as tar:
        if hasattr(tarfile, "fully_trusted_filter"):
            tar.extraction_filter = tarfile.fully_trusted_filter
        tar.extractall()
    subprocess.run(["aarch64-linux-musl-cross/bin/aarch64-linux-musl-gcc", "--version"], check=True)


if __name__ == "__main__":
    main()
