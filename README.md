<picture>
    <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="art/hero-mobile-dark.svg">
    <source media="(max-width: 600px)" srcset="art/hero-mobile-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="art/hero-dark.svg">
    <img src="art/hero-light.svg" width="860" alt="voice2avatar. Reads text aloud, clones your own voice with your consent, and chats in it. 30 languages, on your own computer. A microphone made of dots sends out sound waves.">
</picture>

# voice2avatar

[Türkçe](README.tr.md)

[photo2avatar](https://github.com/cigdem-gokdas/photo2avatar) turns a photo into a 3D avatar that can talk. voice2avatar gives it a voice, and yours if you like. It works without an avatar too.

<img src="docs/web.jpg" width="860" alt="The web page: a synthetic avatar on the left, a chat about train journeys on the right">

<img src="docs/read-en.jpg" width="424" alt="The Read tab with a voice menu, a sentence and the Read aloud button"> <img src="docs/clone-en.jpg" width="424" alt="The My voice tab: a text to read, record and file buttons, and a required consent box">

*Reading a text aloud, and adding your own voice with consent.*

*The avatar is synthetic. The two ready-made voices belong to nobody: they were designed from a written description.*

## Run it

You need an NVIDIA GPU with 8 GB, about 12 GB of free disk, [uv](https://docs.astral.sh/uv/), and `ffmpeg` to read recordings. The first use downloads 5 GB of weights.

```bash
git clone https://github.com/cigdem-gokdas/voice2avatar && cd voice2avatar
uv sync --extra local --extra listen
uv run voice2avatar doctor           # are the GPU, disk and tools good enough
uv run voice2avatar web              # everything in the browser, with a microphone
```

| What you want | Command, after `uv run voice2avatar` |
|---|---|
| Read a text into `out/speech.wav` | `read "Good morning!" --voice male` |
| Add your voice from 15 to 30 s of speech | `clone my-voice me.m4a` |
| Talk about a topic | `chat "travelling by train" --voice my-voice` |
| Show an avatar that speaks | `web --avatar avatar.glb` |
| Delete one of your voices | `forget my-voice` |

In Claude Code, ask "read this text aloud" after:

```text
/plugin marketplace add cigdem-gokdas/voice2avatar
/plugin install voice2avatar@voice2avatar
```

## Whose words are they?

The answers in a chat come from a language model of your choice. Without settings that is [Ollama](https://ollama.com) on the same computer with `gemma3:4b`. Any service with OpenAI's chat API works too:

| Variable | What it is |
|---|---|
| `VOICE2AVATAR_LLM_URL` | the address, such as `https://api.example.com/v1` |
| `VOICE2AVATAR_LLM_MODEL` | the name of the model |
| `VOICE2AVATAR_LLM_KEY` | your key |

Speech is recognised on your computer. With an API, the written conversation goes to that service; your voice never does.

## How it works

<picture>
    <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="art/flow-mobile-dark.svg">
    <source media="(max-width: 600px)" srcset="art/flow-mobile-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="art/flow-dark.svg">
    <img src="art/flow-light.svg" width="860" alt="How a conversation runs: your voice is recognised with faster-whisper, a language model in Ollama or behind an API answers, VoxCPM2 speaks the answer in a ready voice or yours, and an avatar moves its lips">
</picture>

| Measured on an RTX 4060 (8 GB) | |
|---|---|
| First sound of a sentence | 0.3 s |
| One second of speech in `chat` and `web` | 0.9 to 1.0 s to make |
| One second of speech in `read`, with more steps | 1.2 s |
| GPU memory of the voice | 5.6 GB |

That leaves about 2 GB of an 8 GB card. Choose a small language model or an API: with a local 9B model an answer took 20 seconds to begin.

## Tech stack

| Part | Technology | What it does here |
|---|---|---|
| Speech | VoxCPM2, PyTorch | reads and clones voices |
| Listening | faster-whisper | turns your speech and recordings into text |
| Answers | Ollama or an OpenAI-compatible API | the conversation |
| Web page | HTML, CSS, JavaScript | read, clone and chat; no build step |
| Avatar | three.js, photo2avatar's player | lips that follow the words |
| Claude | skill and MCP server | reads and clones from a conversation |
| Quality | pytest, Ruff, GitHub Actions | tests on every push |

## Voice and consent

- No voice is added without its owner's consent. The text and date of the consent are stored with it.
- Recordings stay on your computer, under `~/.local/share/voice2avatar`.
- Do not use it to impersonate anyone. Label generated speech as AI-made.

## Languages and limits

- Speech covers the 30 languages of [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2). Only Turkish and English have been tried.
- The interface is in English and Turkish.
- Lips follow English and Turkish spelling. Other Latin scripts use the English rules; for the rest the mouth only opens and closes.
- The [Colab notebook](notebooks/colab.ipynb) is written but not tried yet.

**Want to help?** [CONTRIBUTING.md](CONTRIBUTING.md) lists what nobody has tried yet, and what is missing.

## License

[Apache 2.0](LICENSE). If you redistribute it, keep the [NOTICE](NOTICE) file. Model weights are downloaded on first use under their own licenses.
