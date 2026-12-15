import hashlib
import os
import socket
import subprocess
import sys
import time
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import requests

NAME = "vikunja-v0.24.6-windows-4.0-amd64.exe"
SHA256 = "25344df6dd2663a1e42e5668be40d9772f61988c283e25a8e302ca3739bb5940"
URL = "http://127.0.0.1:3456"


def install(folder):
    release = requests.get(
        f"https://dl.vikunja.io/vikunja/0.24.6/{NAME}-full.zip", timeout=90
    )
    release.raise_for_status()
    with ZipFile(BytesIO(release.content)) as archive:
        binary = archive.read(NAME)
    if hashlib.sha256(binary).hexdigest() != SHA256:
        raise ValueError("Unexpected Vikunja checksum")
    exe = folder / NAME
    exe.write_bytes(binary)
    return exe


def wait_ready(server):
    for _ in range(60):
        if server.poll() is not None:
            raise RuntimeError("Vikunja failed to start")
        try:
            info = requests.get(URL + "/api/v1/info", timeout=1).json()
        except requests.RequestException:
            time.sleep(0.5)
            continue
        if server.poll() is not None or info.get("frontend_url") != URL + "/":
            raise RuntimeError("Port 3456 already in use")
        return
    raise TimeoutError("Vikunja unavailable")


def run(folder):
    exe = install(folder)
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 3456))
    env = dict(
        os.environ,
        VIKUNJA_SERVICE_INTERFACE="127.0.0.1:3456",
        VIKUNJA_SERVICE_PUBLICURL=URL + "/",
        VIKUNJA_SERVICE_MOTD="",
        VIKUNJA_DATABASE_TYPE="sqlite",
        VIKUNJA_DATABASE_PATH=str(folder / "qa.db"),
    )
    server = subprocess.Popen(
        [str(exe), "web"],
        cwd=folder,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.STDOUT,
    )
    try:
        wait_ready(server)
        return subprocess.call(
            [
                sys.executable,
                "-m",
                "pytest",
                "-n",
                "2",
                "--clean-alluredir",
                *sys.argv[1:],
            ],
            env={**os.environ, "VIKUNJA_URL": URL},
        )
    finally:
        server.terminate()
        server.wait()


if __name__ == "__main__":
    with TemporaryDirectory() as work:
        sys.exit(run(Path(work)))
