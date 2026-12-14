# voice-pipeline

> Drop a `.txt` file → get a narrated `.mp3` back. Automated text-to-speech pipeline powered by ElevenLabs.

Watches an `inbox/` folder. Any `.txt` file dropped there is converted to audio and saved to `output/` alongside a JSON metadata file. Optionally rewrites the text first via GPT-4o-mini to improve spoken delivery.

---

## How it works

```
inbox/announcement.txt
         │
         ▼
  [optional] processor.py ── GPT-4o-mini ──► natural spoken text
         │
         ▼
  synthesizer.py ── ElevenLabs TTS ──► output/announcement.mp3
                                        output/announcement.json
```

**Output JSON example**

```json
{
  "stem": "announcement",
  "voice_id": "EXAVITQu4vr4xnSDxMaL",
  "model": "eleven_multilingual_v2",
  "chars": 312,
  "output": "output/announcement.mp3"
}
```

---

## Setup

```bash
git clone https://github.com/Vbonilha/voice-pipeline.git
cd voice-pipeline
python -m venv .venv && .venv\Scripts\activate   # Windows
pip install -r requirements.txt
cp .env.example .env   # add ELEVEN_API_KEY
python pipeline.py
```

---

## Configuration

Edit `config.yaml` to change voice, model, and preprocessing:

```yaml
voice:
  voice_id: "EXAVITQu4vr4xnSDxMaL"   # any ElevenLabs voice ID
  model: eleven_multilingual_v2
  stability: 0.70
  similarity_boost: 0.75

preprocessing:
  enabled: true          # rewrites text for better spoken delivery
  model: gpt-4o-mini
```

Find voice IDs at [elevenlabs.io/voice-library](https://elevenlabs.io/voice-library).

---

## Quick test

```bash
cp examples/sample.txt inbox/
# pipeline.py detects the file and generates output/sample.mp3
```

---

## Stack

- **Python 3.11+**
- **ElevenLabs** — multilingual TTS synthesis
- **OpenAI GPT-4o-mini** — optional text preprocessing
- **watchdog** — real-time folder monitoring

---

## License

MIT
