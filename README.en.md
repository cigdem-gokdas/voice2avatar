# voice2avatar

**Turkish-first voice AI: reads text aloud, clones your own voice with your consent, and chats in that voice.**

[Türkçe](README.md)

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

## Voice and consent

- No voice is added without its owner's consent; the text and date of the consent are stored with it.
- Recordings stay on your computer, under `~/.local/share/voice2avatar`. `.gitignore` keeps audio files out
  of the repo.
- Do not use it to impersonate anyone. Label generated speech as AI-made.

## License

Code: [Apache 2.0](LICENSE). If you redistribute it, keep the [NOTICE](NOTICE) file; a link back is appreciated. Model weights are not in this repo; they will be downloaded on first use under
their own licenses.
