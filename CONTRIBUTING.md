# Contributing to voice2avatar

Trying it and writing down what went wrong is as useful as code.

## Where help is wanted

- [Try the Colab notebook](https://github.com/cigdem-gokdas/voice2avatar/issues/1) · a good first one
- [Listen to a language you speak](https://github.com/cigdem-gokdas/voice2avatar/issues/2) · a good first one
- [Move the lips for another language](https://github.com/cigdem-gokdas/voice2avatar/issues/3)

The current list: [help wanted](https://github.com/cigdem-gokdas/voice2avatar/issues?q=is%3Aopen+label%3A%22help+wanted%22). Something else is welcome too; for a big change open an issue first.

## Set up and test

```bash
uv sync                     # no model weights
uv run ruff check .
uv run pytest -q            # needs ffmpeg
```

The same checks run on every pull request.

## Please keep to this

- **A voice belongs to its owner.** Never add a recording without the speaker's consent, and do not weaken the consent step.
- No model weights in the repository.
- Small pull requests, one thing each. Say what you tried and what you saw.
- Written with AI? Fine, if you ran it and can explain it.
