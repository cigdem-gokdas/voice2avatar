# ruff: noqa
"""Draws the README pictures, English in art/ and Turkish in art/tr: READMATH=... python3 tools/readme_art.py"""
import os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent.parent)
from readme_style import *
from readmath.maths import Scene, bezier, box, circle, ellipse, polygon, segment


def microphone(t=1):
    """A microphone whose sound waves open one by one."""
    s = Scene((-1, -1.02, 1, .98), gap=.03)
    s.put(ellipse(.36, .08, 0, -.92), 2, .08); s.put(segment(0, -.9, 0, -.5, .045), 2, .06)
    s.put(circle(.42, 0, .02).shell(.05) - box(1, .6, 0, .32, 0), 1, .05); s.put(box(.09, .84, .41, .3, .04) & box(.1, .3, .41, .06, .04), 1, .05); s.put(box(.09, .84, -.41, .3, .04) & box(.1, .3, -.41, .06, .04), 1, .05)
    s.put(box(.56, 1.1, 0, .3, .28), 0, .26)
    for y in (.68, .54, .4): s.put(box(.4, .045, 0, y, .02), 5, shade=.95, gap=0)
    s.put(box(.56, .07, 0, .22, 0), 1, .03, gap=.015)
    for r in (.56, .72, .88)[:round(3 * t)]:
        for k in (-1, 1): s.put(bezier((k * r * .95, .62), (k * r * 1.14, .34), (k * r * .95, .06), .026), 6, shade=1, gap=.012)
    return s


T = {"en": dict(line="Reads text aloud, clones your own voice with your consent, and chats in it.", note="30 languages, on your own computer",
                alt="voice2avatar. Reads text aloud, clones your own voice with your consent, and chats in it. 30 languages, on your own computer. A microphone made of dots sends out sound waves.",
                web="Talk to it by voice or text; an avatar answers with moving lips.", web_alt="The web page: a synthetic avatar on the left, a chat about train journeys on the right",
                read="Read any text aloud.", read_alt="The Read tab with a voice menu, a sentence and the Read aloud button",
                clone="Add your own voice, with consent.", clone_alt="The My voice tab: a text to read, record and file buttons, and a required consent box",
                flow=(("You", "voice or text"), ("Listening", "faster-whisper"), ("Answer", "Ollama or an API"), ("Speech", "VoxCPM2"), ("Avatar", "moving lips"), ("Your voice", "with consent")), text="text",
                flow_alt="How a conversation runs: your voice is recognised with faster-whisper, a language model in Ollama or behind an API answers, VoxCPM2 speaks the answer in a ready voice or yours, and an avatar moves its lips"),
     "tr": dict(line="Metni sesli okur, izninle kendi sesini kopyalar ve o sesle sohbet eder.", note="30 dil, kendi bilgisayarında",
                alt="voice2avatar. Metni sesli okur, izninle kendi sesini kopyalar ve o sesle sohbet eder. 30 dil, kendi bilgisayarında. Noktalardan oluşan bir mikrofon ses dalgaları yayıyor.",
                web="Sesle ya da yazıyla konuş; avatar dudaklarını oynatarak cevap verir.", web_alt="Web sayfası (İngilizce arayüz): solda sentetik bir avatar, sağda tren yolculuğu üzerine bir sohbet",
                read="İstediğin metni sesli okut.", read_alt="Oku sekmesi: ses seçimi, bir cümle ve Sesli oku düğmesi",
                clone="Kendi sesini izninle ekle.", clone_alt="Kendi sesim sekmesi: okunacak metin, kayıt ve dosya düğmeleri, zorunlu izin kutusu",
                flow=(("Sen", "ses ya da yazı"), ("Dinleme", "faster-whisper"), ("Cevap", "Ollama ya da API"), ("Konuşma", "VoxCPM2"), ("Avatar", "oynayan dudaklar"), ("Kendi sesin", "izninle")), text="yazı",
                flow_alt="Bir sohbetin akışı: sesin faster-whisper ile yazıya çevrilir, Ollama'daki ya da bir API'deki dil modeli cevap verir, VoxCPM2 cevabı hazır bir sesle ya da senin sesinle söyler, avatar dudaklarını oynatır")}
for lang, w in T.items():
    out = "art" if lang == "en" else "art/tr"; Path(out).mkdir(parents=True, exist_ok=True)
    save(hero("voice2avatar", w["line"], microphone, w["note"], frames=5), "hero", (860, 300), (440, 530), w["alt"], out)
    pic("docs/web.jpg", "web", w["web"], w["web_alt"], 640 / 1100, out=out)
    for n in ("read", "clone"): pic(f"docs/{n}-{lang}.jpg", n, w[n], w[n + "_alt"], .625, False, out)
    kinds = ("person", "step", "outside", "main", "step", "store"); n = {k: (*x, kind) for k, x, kind in zip("abcdef", w["flow"], kinds)}
    save(diagram(n, [("a", "b"), ("b", "c", w["text"]), ("c", "d", w["text"]), ("d", "e"), ("f", "d")]), "flow", (860, 270), (440, 640), w["flow_alt"], out)
