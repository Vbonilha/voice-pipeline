import logging
import time
from pathlib import Path

import yaml
from dotenv import load_dotenv
from watchdog.events import FileCreatedEvent, FileSystemEventHandler
from watchdog.observers import Observer

load_dotenv()

from voice.processor import preprocess  # noqa: E402  (must be after load_dotenv)
from voice.synthesizer import synthesize  # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s")
log = logging.getLogger(__name__)

_HERE = Path(__file__).parent


def load_config(path: str = "config.yaml") -> dict:
    with open(_HERE / path, encoding="utf-8") as f:
        return yaml.safe_load(f)


class TextFileHandler(FileSystemEventHandler):
    def __init__(self, config: dict):
        self.config = config
        self.output = (_HERE / config["paths"]["output"]).resolve()
        self.output.mkdir(parents=True, exist_ok=True)
        self._seen: set[str] = set()

    def on_created(self, event):
        if isinstance(event, FileCreatedEvent) and event.src_path.endswith(".txt"):
            self._handle(Path(event.src_path))

    def _wait_stable(self, path: Path, timeout: float = 3.0, interval: float = 0.2) -> bool:
        prev_size = -1
        elapsed = 0.0
        while elapsed < timeout:
            time.sleep(interval)
            elapsed += interval
            try:
                size = path.stat().st_size
            except FileNotFoundError:
                return False
            if size == prev_size:
                return True
            prev_size = size
        return True  # proceed even if still growing after timeout

    def _handle(self, path: Path):
        if str(path) in self._seen:
            return
        self._seen.add(str(path))
        log.info("New: %s", path.name)

        self._wait_stable(path)

        try:
            text = path.read_text(encoding="utf-8").strip()
            if not text:
                log.warning("Empty file, skipping: %s", path.name)
                return

            if self.config.get("preprocessing", {}).get("enabled"):
                log.info("Preprocessing…")
                text = preprocess(text, self.config["preprocessing"])

            out = self.output / path.stem
            synthesize(text, out, self.config["voice"])
            log.info("Done → %s.mp3", out)

        except Exception as exc:
            log.error("Error processing %s: %s", path.name, exc)


def main():
    config = load_config()
    inbox = (_HERE / config["paths"]["inbox"]).resolve()
    inbox.mkdir(parents=True, exist_ok=True)

    handler = TextFileHandler(config)
    observer = Observer()
    observer.schedule(handler, str(inbox), recursive=False)
    observer.start()

    log.info("Watching %s — drop .txt files to generate audio. Ctrl+C to stop.", inbox)
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()


if __name__ == "__main__":
    main()
