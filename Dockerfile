# docker run --gpus all -p 127.0.0.1:7861:7861 -v voice2avatar:/data ghcr.io/cigdem-gokdas/voice2avatar
FROM python:3.12-slim
LABEL org.opencontainers.image.source="https://github.com/cigdem-gokdas/voice2avatar" \
      org.opencontainers.image.description="Read text aloud, clone your own voice with consent, and talk to it" \
      org.opencontainers.image.licenses="Apache-2.0"
RUN apt-get update -q && apt-get install -qy --no-install-recommends ffmpeg && rm -rf /var/lib/apt/lists/*
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /usr/local/bin/uv
WORKDIR /app
COPY . .
RUN uv sync --frozen --no-dev --no-cache --extra local --extra listen --python /usr/local/bin/python3 --python-preference only-system
# voices and the downloaded weights stay in the volume
ENV PATH=/app/.venv/bin:$PATH VOICE2AVATAR_HOME=/data/voices HF_HOME=/data/models
VOLUME /data
EXPOSE 7861
ENTRYPOINT ["voice2avatar"]
CMD ["web", "--listen", "0.0.0.0"]
