import logging
import time
from pathlib import Path

import yaml
from watchdog.events import FileCreatedEvent, FileSystemEventHandler
from watchdog.observers import Observer

from voice.processor import preprocess
from voice.synthesizer import synthesize

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s")
log = logging.getLogger(__name__)


def load_config(path: str = "config.yaml") -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


class TextFileHandler(FileSystemEventHandler):
    def __init__(self, config: dict):
        self.config = config
        self.output = Path(config["paths"]["output"])
        self.output.mkdir(parents=True, exist_ok=True)
        self._seen: set[str] = set()

    def on_created(self, event):
        if isinstance(event, FileCreatedEvent) and event.src_path.endswith(".txt"):
            self._handle(Path(event.src_path))

    def _handle(self, path: Path):
        if str(path) in self._seen:
            return
        self._seen.add(str(path))
        log.info("New: %s", path.name)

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
    inbox = Path(config["paths"]["inbox"])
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
