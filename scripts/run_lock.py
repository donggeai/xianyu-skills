from __future__ import annotations

import os
import tempfile
import time
from pathlib import Path


class RunLock:
    def __init__(self, name: str = "xianyu-skills.lock", timeout: float = 180.0) -> None:
        self.path = Path(tempfile.gettempdir()) / name
        self.timeout = timeout
        self.fd: int | None = None

    def __enter__(self) -> "RunLock":
        start = time.time()
        while True:
            try:
                self.fd = os.open(str(self.path), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.write(self.fd, str(os.getpid()).encode("ascii"))
                return self
            except FileExistsError:
                if time.time() - start > self.timeout:
                    raise TimeoutError(f"等待运行锁超时: {self.path}")
                # Clean stale locks older than 10 minutes.
                try:
                    if time.time() - self.path.stat().st_mtime > 600:
                        self.path.unlink(missing_ok=True)
                        continue
                except FileNotFoundError:
                    continue
                time.sleep(0.25)

    def __exit__(self, exc_type, exc, tb) -> None:
        if self.fd is not None:
            os.close(self.fd)
            self.fd = None
        self.path.unlink(missing_ok=True)
