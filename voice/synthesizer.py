import json
import os
from pathlib import Path

from dotenv import load_dotenv
from elevenlabs import VoiceSettings
from elevenlabs.client import ElevenLabs

load_dotenv()
_client = ElevenLabs(api_key=os.getenv("ELEVEN_API_KEY"))


def synthesize(text: str, out_path: Path, voice_config: dict) -> None:
    settings = VoiceSettings(
        stability=voice_config.get("stability", 0.70),
        similarity_boost=voice_config.get("similarity_boost", 0.75),
        style=voice_config.get("style", 0.20),
        use_speaker_boost=voice_config.get("speaker_boost", True),
    )

    audio_iter = _client.text_to_speech.convert(
        voice_id=voice_config["voice_id"],
        text=text,
        model_id=voice_config.get("model", "eleven_multilingual_v2"),
        voice_settings=settings,
    )

    mp3 = Path(str(out_path) + ".mp3")
    with open(mp3, "wb") as f:
        for chunk in audio_iter:
            if chunk:
                f.write(chunk)

    meta = {
        "stem": out_path.stem,
        "voice_id": voice_config["voice_id"],
        "model": voice_config.get("model"),
        "chars": len(text),
        "output": str(mp3),
    }
    with open(str(out_path) + ".json", "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
