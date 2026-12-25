# voice2avatar

**Multilingual voice AI: reads text aloud, clones your own voice with your consent, and chats in that voice.**

[![CI](https://github.com/cigdem-gokdas/voice2avatar/actions/workflows/ci.yml/badge.svg)](https://github.com/cigdem-gokdas/voice2avatar/actions/workflows/ci.yml)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)

[Türkçe](README.tr.md)

> Status: skeleton. Only `doctor` and `voices` work for now; there is no speech yet.

[photo2avatar](https://github.com/cigdem-gokdas/photo2avatar) turns a photo into a 3D avatar that can talk.
voice2avatar will give it your voice.

```bash
git clone https://github.com/cigdem-gokdas/voice2avatar && cd voice2avatar
uv sync
uv run voice2avatar doctor     # are the GPU, disk and tools good enough
```

## Roadmap

- [x] Skeleton: command line, `doctor`, a voice store that records consent
- [ ] `read`: read text with a ready-made female or male voice ([VoxCPM2](https://huggingface.co/openbmb/VoxCPM2), Apache 2.0)
- [ ] `clone`: add your own voice, with consent
- [ ] `chat`: talk about a topic in the chosen voice (Ollama or an API)
- [ ] `web`: browser interface with a talking avatar
- [ ] Colab and Hugging Face Spaces

## Languages

- **Speech**: planned for all 30 languages of VoxCPM2: Arabic, Burmese, Chinese, Danish, Dutch, English, Finnish,
  French, German, Greek, Hebrew, Hindi, Indonesian, Italian, Japanese, Khmer, Korean, Lao, Malay, Norwegian, Polish,
  Portuguese, Russian, Spanish, Swahili, Swedish, Tagalog, Thai, Turkish and Vietnamese. Quality varies by language.
- **Interface**: English and Turkish first. Translations, and reports from native speakers, are welcome.

## Voice and consent

- No voice is added without its owner's consent; the text and date of the consent are stored with it.
- Recordings stay on your computer, under `~/.local/share/voice2avatar`. `.gitignore` keeps audio files out
  of the repo.
- Do not use it to impersonate anyone. Label generated speech as AI-made.

## License

Code: [Apache 2.0](LICENSE). If you redistribute it, keep the [NOTICE](NOTICE) file; a link back is
appreciated. Model weights are not in this repo; they will be downloaded on first use under their own licenses.
