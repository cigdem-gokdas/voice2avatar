# voice2avatar

**Çok dilli sesli yapay zekâ: metni okur, izninle kendi sesini klonlar, o sesle sohbet eder.**

[![CI](https://github.com/cigdem-gokdas/voice2avatar/actions/workflows/ci.yml/badge.svg)](https://github.com/cigdem-gokdas/voice2avatar/actions/workflows/ci.yml)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)

[English](README.md)

[photo2avatar](https://github.com/cigdem-gokdas/photo2avatar) fotoğraftan konuşabilen bir 3B avatar yapar.
voice2avatar ona bir ses verir; istersen kendi sesini.

```bash
git clone https://github.com/cigdem-gokdas/voice2avatar && cd voice2avatar
uv sync --extra local --extra listen
uv run voice2avatar doctor                                 # ekran kartı, disk ve araçlar yeterli mi
uv run voice2avatar read "Günaydın!" --voice male          # out/speech.wav
uv run voice2avatar clone sesim kayit.m4a                  # 15-30 sn konuşman; izin sorar
uv run voice2avatar chat "tren yolculukları" --voice sesim
uv run voice2avatar web --avatar avatar.glb                # hepsi tarayıcıda, mikrofonla
```

Ses modeli 8 GB'lık bir NVIDIA ekran kartı ister ve ilk kullanımda 5 GB indirir. Kayıtları `ffmpeg` okur.

## Sohbet

Yanıtları seçtiğin dil modeli yazar. Ayar yapmazsan aynı bilgisayardaki [Ollama](https://ollama.com) ve `gemma3:4b`
kullanılır; bu model 8 GB'lık kartı sesle paylaşacak kadar küçüktür. OpenAI'ın sohbet API'sini konuşan her servis de olur:

```bash
export VOICE2AVATAR_LLM_URL=https://api.example.com/v1 VOICE2AVATAR_LLM_MODEL=bir-model VOICE2AVATAR_LLM_KEY=...
```

Söylediklerin kendi bilgisayarında yazıya çevrilir. API kullanırsan yazışma o servise gider, sesin gitmez.

## Avatar

`--avatar`, photo2avatar'ın GLB dosyasını sohbetin yanında gösterir; dudaklar sözcüklerle oynar. Sayfa o zaman
three.js'i ve photo2avatar'ın oynatıcısını jsDelivr'den yükler. Dudak şekilleri Türkçe ve İngilizce yazıma göredir.
Latin harfli öteki diller İngilizce kurallarını kullanır; kalanlarda ağız yalnızca açılıp kapanır.

## Yol haritası

- [x] `read`, `clone`, `chat` ve `web`
- [ ] 8 GB'lık kartta gerçek zamandan hızlı konuşma
- [ ] Colab ve Hugging Face Spaces

## Diller

- **Konuşma**: Türkçe ve İngilizce dahil, VoxCPM2'nin desteklediği [30 dil](README.md#languages).
  Kalite dile göre değişir; yalnızca Türkçe ve İngilizce denendi.
- **Arayüz**: önce İngilizce ve Türkçe. Çevirilere ve ana dili konuşanların geri bildirimine açığız.

## Ses ve izin

- Hazır iki ses kimseye ait değil: VoxCPM2 ile yazılı bir tariften tasarlandı.
- Ses sahibinin izni olmadan ses eklenemez; iznin metni ve tarihi sesle birlikte saklanır.
- Kayıtlar yalnızca kendi bilgisayarında, `~/.local/share/voice2avatar` altında durur. `.gitignore` ses
  dosyalarını repo dışında tutar.
- Başkasının sesini taklit etmek için kullanma. Üretilen sesin yapay zekâ ürünü olduğunu belirt.

## Lisans

Kod [Apache 2.0](LICENSE). Dağıtırken [NOTICE](NOTICE) dosyasını koru; projende bu repoya link verirsen sevinirim. Model ağırlıkları repoda yok; kendi lisanslarıyla ilk kullanımda indirilir.
