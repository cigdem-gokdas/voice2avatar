<picture>
    <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="art/tr/hero-mobile-dark.svg">
    <source media="(max-width: 600px)" srcset="art/tr/hero-mobile-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="art/tr/hero-dark.svg">
    <img src="art/tr/hero-light.svg" width="860" alt="voice2avatar. Metni sesli okur, izninle kendi sesini kopyalar ve o sesle sohbet eder. 30 dil, kendi bilgisayarında. Noktalardan oluşan bir mikrofon ses dalgaları yayıyor.">
</picture>

# voice2avatar

[English](README.md)

[photo2avatar](https://github.com/cigdem-gokdas/photo2avatar) bir fotoğrafı konuşabilen bir 3B avatara çevirir. voice2avatar ona bir ses verir, istersen seninkini. Avatar olmadan da çalışır.

<img src="docs/web.jpg" width="860" alt="Web sayfası (İngilizce arayüz): solda sentetik bir avatar, sağda tren yolculuğu üzerine bir sohbet">

<img src="docs/read-tr.jpg" width="424" alt="Oku sekmesi: ses seçimi, bir cümle ve Sesli oku düğmesi"> <img src="docs/clone-tr.jpg" width="424" alt="Kendi sesim sekmesi: okunacak metin, kayıt ve dosya düğmeleri, zorunlu izin kutusu">

*Metin okutma ve kendi sesini izinle ekleme.*

*Avatar sentetiktir. İki hazır ses kimseye ait değil: yazılı bir tariften tasarlandılar.*

## Çalıştır

8 GB NVIDIA kart, yaklaşık 12 GB boş disk, [uv](https://docs.astral.sh/uv/) ve kayıtları okumak için `ffmpeg` gerekir. İlk kullanım 5 GB ağırlık indirir.

```bash
git clone https://github.com/cigdem-gokdas/voice2avatar && cd voice2avatar
uv sync --extra local --extra listen
uv run voice2avatar doctor           # GPU, disk ve araçlar yeterli mi
uv run voice2avatar web              # hepsi tarayıcıda, mikrofonla
```

| Yapmak istediğin | `uv run voice2avatar` ardından |
|---|---|
| Bir metni `out/speech.wav` dosyasına okutmak | `read "Günaydın!" --voice male` |
| 15 ile 30 saniyelik konuşmadan sesini eklemek | `clone sesim ben.m4a` |
| Bir konuda sohbet etmek | `chat "trenle yolculuk" --voice sesim` |
| Konuşan bir avatar göstermek | `web --avatar avatar.glb` |
| Seslerinden birini silmek | `forget sesim` |

Claude Code'da şunlardan sonra "bu metni sesli oku" demen yeter:

```text
/plugin marketplace add cigdem-gokdas/voice2avatar
/plugin install voice2avatar@voice2avatar
```

## Cevapları kim yazıyor?

Sohbetteki cevaplar seçtiğin dil modelinden gelir. Ayar yapmazsan aynı bilgisayardaki [Ollama](https://ollama.com) ve `gemma3:4b` kullanılır. OpenAI'ın sohbet API'sini konuşan her servis de olur:

| Değişken | Nedir? |
|---|---|
| `VOICE2AVATAR_LLM_URL` | adres, örneğin `https://api.example.com/v1` |
| `VOICE2AVATAR_LLM_MODEL` | modelin adı |
| `VOICE2AVATAR_LLM_KEY` | anahtarın |

Konuşman kendi bilgisayarında yazıya çevrilir. API kullanırsan yazılı sohbet o servise gider; sesin hiçbir zaman gitmez.

## Nasıl çalışır?

<picture>
    <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="art/tr/flow-mobile-dark.svg">
    <source media="(max-width: 600px)" srcset="art/tr/flow-mobile-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="art/tr/flow-dark.svg">
    <img src="art/tr/flow-light.svg" width="860" alt="Bir sohbetin akışı: sesin faster-whisper ile yazıya çevrilir, Ollama&#x27;daki ya da bir API&#x27;deki dil modeli cevap verir, VoxCPM2 cevabı hazır bir sesle ya da senin sesinle söyler, avatar dudaklarını oynatır">
</picture>

| RTX 4060'ta (8 GB) ölçüldü | |
|---|---|
| Bir cümlenin ilk sesi | 0,3 sn |
| `chat` ve `web` içinde bir saniyelik konuşma | 0,9 ile 1,0 sn'de üretilir |
| `read` içinde, daha çok adımla, bir saniyelik konuşma | 1,2 sn |
| Sesin GPU belleği | 5,6 GB |

8 GB'lık karttan yaklaşık 2 GB kalır. Küçük bir dil modeli ya da API seç: yerel 9B modelde cevabın başlaması 20 saniye sürdü.

## Teknolojiler

| Bölüm | Teknoloji | Burada ne yapıyor? |
|---|---|---|
| Konuşma | VoxCPM2, PyTorch | metni okur, sesi kopyalar |
| Dinleme | faster-whisper | konuşmanı ve kayıtları yazıya çevirir |
| Cevaplar | Ollama ya da OpenAI uyumlu bir API | sohbetin kendisi |
| Web sayfası | HTML, CSS, JavaScript | okuma, ses ekleme, sohbet; derleme adımı yok |
| Avatar | three.js, photo2avatar'ın oynatıcısı | kelimeleri izleyen dudaklar |
| Claude | skill ve MCP sunucusu | sohbetten okutur, ses ekler |
| Kalite | pytest, Ruff, GitHub Actions | her push'ta test |

## Ses ve izin

- Sahibinin izni olmadan hiçbir ses eklenmez. İznin metni ve tarihi sesle birlikte saklanır.
- Kayıtlar bilgisayarında, `~/.local/share/voice2avatar` altında kalır.
- Kimsenin yerine geçmek için kullanma. Üretilen sesin yapay zekâ ürünü olduğunu belirt.

## Diller ve sınırlar

- Konuşma, [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2)'nin 30 dilini kapsar. Yalnızca Türkçe ve İngilizce denendi.
- Arayüz Türkçe ve İngilizce.
- Dudaklar Türkçe ve İngilizce yazımı izler. Latin harfli diğer diller İngilizce kurallarını kullanır; kalanlarda ağız yalnızca açılıp kapanır.
- [Colab defteri](notebooks/colab.ipynb) yazıldı ama henüz denenmedi.

## Lisans

[Apache 2.0](LICENSE). Yeniden dağıtırsan [NOTICE](NOTICE) dosyasını koru. Model ağırlıkları ilk kullanımda kendi lisanslarıyla iner.
