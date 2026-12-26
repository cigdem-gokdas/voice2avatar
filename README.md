# voice2avatar

**Multilingual voice AI: reads text aloud, clones your own voice with your consent, and chats in that voice.**

[![CI](https://github.com/cigdem-gokdas/voice2avatar/actions/workflows/ci.yml/badge.svg)](https://github.com/cigdem-gokdas/voice2avatar/actions/workflows/ci.yml)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)

[Türkçe](README.tr.md)

[photo2avatar](https://github.com/cigdem-gokdas/photo2avatar) turns a photo into a 3D avatar that can talk.
voice2avatar gives it a voice, and yours if you like.

![The web page: an avatar talking about train journeys](docs/web.jpg)

*The web page with a synthetic avatar.*

```bash
git clone https://github.com/cigdem-gokdas/voice2avatar && cd voice2avatar
uv sync --extra local --extra listen
uv run voice2avatar doctor                                    # are the GPU, disk and tools good enough
uv run voice2avatar read "Good morning!" --voice male         # out/speech.wav
uv run voice2avatar clone my-voice me.m4a                     # 15-30 s of your speech; asks for consent
uv run voice2avatar chat "travelling by train" --voice my-voice
uv run voice2avatar web --avatar avatar.glb                   # all of it in the browser, with a microphone
```

The speech model needs an NVIDIA GPU with 8 GB and downloads 5 GB of weights on first use. `ffmpeg` reads recordings.

## Chat

The answers come from a language model of your choice. Without settings that is [Ollama](https://ollama.com) on the same
computer with `gemma3:4b`. Any service with OpenAI's chat API works as well:

```bash
export VOICE2AVATAR_LLM_URL=https://api.example.com/v1 VOICE2AVATAR_LLM_MODEL=some-model VOICE2AVATAR_LLM_KEY=...
```

| Measured on an RTX 4060 (8 GB) | |
|---|---|
| First sound of a sentence | 0.3 s |
| One second of speech in `chat` and `web` | 0.9 to 1.0 s to make |
| One second of speech in `read`, with more steps | 1.2 s |
| GPU memory of the voice | 5.6 GB |

The voice leaves about 2 GB of an 8 GB card, so a local language model runs partly on the processor, and a big one
makes you wait: with a 9B model an answer took 20 seconds to begin. Choose a small model there, or an API.

What you say is recognised on your computer. With an API, the written conversation goes to that service; your voice
never does.

## Avatar

`--avatar` takes a GLB from photo2avatar and shows it beside the conversation, its lips moving with the words. The
page then loads three.js and photo2avatar's player from jsDelivr. Lip shapes follow English and Turkish spelling.
Other languages in Latin script use the English rules; for the rest the mouth only opens and closes.

## Roadmap

- [x] `read`, `clone`, `chat` and `web`
- [x] Speech in about real time on an 8 GB card
- [ ] [Colab notebook](notebooks/colab.ipynb): written, not tried yet
- [ ] Hugging Face Spaces

## Languages

- **Speech**: the 30 languages of [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2): Arabic, Burmese, Chinese, Danish,
  Dutch, English, Finnish, French, German, Greek, Hebrew, Hindi, Indonesian, Italian, Japanese, Khmer, Korean, Lao, Malay, Norwegian, Polish,
  Portuguese, Russian, Spanish, Swahili, Swedish, Tagalog, Thai, Turkish and Vietnamese. Quality varies by
  language; only Turkish and English have been tried.
- **Interface**: English and Turkish first. Translations, and reports from native speakers, are welcome.

## Voice and consent

- The two ready-made voices belong to nobody: they were designed with VoxCPM2 from a written description.
- No voice is added without its owner's consent; the text and date of the consent are stored with it.
- Recordings stay on your computer, under `~/.local/share/voice2avatar`. `.gitignore` keeps audio files out
  of the repo.
- Do not use it to impersonate anyone. Label generated speech as AI-made.

## License

Code: [Apache 2.0](LICENSE). If you redistribute it, keep the [NOTICE](NOTICE) file; a link back is
appreciated. Model weights are not in this repo; they are downloaded on first use under their own licenses.
