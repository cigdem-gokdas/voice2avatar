# voice2avatar

**Çok dilli sesli yapay zekâ: metni okur, izninle kendi sesini klonlar, o sesle sohbet eder.**

[![CI](https://github.com/cigdem-gokdas/voice2avatar/actions/workflows/ci.yml/badge.svg)](https://github.com/cigdem-gokdas/voice2avatar/actions/workflows/ci.yml)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)

[English](README.md)

> Durum: iskelet aşamasında. Şimdilik yalnızca `doctor` ve `voices` çalışıyor; ses üretimi henüz yok.

[photo2avatar](https://github.com/cigdem-gokdas/photo2avatar) fotoğraftan konuşabilen bir 3B avatar yapar.
voice2avatar ona sesini verecek.

```bash
git clone https://github.com/cigdem-gokdas/voice2avatar && cd voice2avatar
uv sync
uv run voice2avatar doctor     # ekran kartı, disk ve araçlar yeterli mi
```

## Yol haritası

- [x] İskelet: komut satırı, `doctor`, izin kaydı tutan ses deposu
- [ ] `read`: hazır kadın ve erkek sesiyle metin okuma ([VoxCPM2](https://huggingface.co/openbmb/VoxCPM2), Apache 2.0)
- [ ] `clone`: izin onayıyla kendi sesini ekleme
- [ ] `chat`: verilen konuda, seçilen sesle sohbet (Ollama ya da API)
- [ ] `web`: tarayıcı arayüzü ve konuşan avatar
- [ ] Colab ve Hugging Face Spaces

## Diller

- **Konuşma**: Türkçe ve İngilizce dahil, VoxCPM2'nin desteklediği [30 dilin](README.md#languages) hepsi
  planlanıyor. Kalite dile göre değişir.
- **Arayüz**: önce İngilizce ve Türkçe. Çevirilere ve ana dili konuşanların geri bildirimine açığız.

## Ses ve izin

- Ses sahibinin izni olmadan ses eklenemez; iznin metni ve tarihi sesle birlikte saklanır.
- Kayıtlar yalnızca kendi bilgisayarında, `~/.local/share/voice2avatar` altında durur. `.gitignore` ses
  dosyalarını repo dışında tutar.
- Başkasının sesini taklit etmek için kullanma. Üretilen sesin yapay zekâ ürünü olduğunu belirt.

## Lisans

Kod [Apache 2.0](LICENSE). Dağıtırken [NOTICE](NOTICE) dosyasını koru; projende bu repoya link verirsen sevinirim. Model ağırlıkları repoda yok; kendi lisanslarıyla ilk kullanımda indirilecek.
