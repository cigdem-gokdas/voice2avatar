const $ = id => document.getElementById(id);
const PLAYER = "https://cdn.jsdelivr.net/gh/cigdem-gokdas/photo2avatar@edc9468e515ad345f9b37b43fcf20687ce7fbac9/photo2avatar/player/player.js";
const WORDS = {
  en: {
    chat: "Chat", read: "Read", clone: "My voice", voice: "Voice", topic: "What shall we talk about?", hold: "Hold to talk",
    send: "Send", speak: "Read aloud", save: "Save as WAV", stop: "Stop", name: "Name (a-z, 0-9, -)", record: "Record",
    done: "Stop recording", file: "Choose a file", add: "Add my voice", large: "This file is too large: 30 seconds are enough.", female: "female (ready-made)", male: "male (ready-made)",
    how: "Read this, or anything else, for 15 to 30 seconds in a quiet room:",
    sample: "This morning I opened the window and listened to the street for a while. A child was laughing, somebody was "
      + "selling fresh bread, and a cat was watching all of it from a wall. Do you ever stop like that? I should do it more often!",
    foot: "Recordings stay on this computer. Tell people when a voice is made by AI.",
    wait: "Thinking… the first sentence takes longer while the model loads.", listening: "Listening to what you said…",
    adding: "Adding your voice…", added: "Added. It is chosen now.", none: "I heard nothing. Try again.",
    first: "Record something or choose a file first.", mic: "The microphone is not available: ", write: "or write here",
  },
  tr: {
    chat: "Sohbet", read: "Oku", clone: "Kendi sesim", voice: "Ses", topic: "Ne hakkında konuşalım?", hold: "Basılı tut, konuş",
    send: "Gönder", speak: "Sesli oku", save: "WAV olarak kaydet", stop: "Durdur", name: "Ad (a-z, 0-9, -)", record: "Kaydet",
    done: "Kaydı bitir", file: "Dosya seç", add: "Sesimi ekle", large: "Dosya çok büyük: 30 saniye yeter.", female: "kadın (hazır)", male: "erkek (hazır)",
    how: "Sessiz bir odada bunu ya da istediğin bir şeyi 15-30 saniye oku:",
    sample: "Bu sabah pencereyi açıp bir süre sokağı dinledim. Bir çocuk gülüyordu, biri taze simit satıyordu, bir kedi de "
      + "duvarın üstünden hepsini izliyordu. Sen de hiç böyle durup dinler misin? Ben bunu daha sık yapmalıyım!",
    foot: "Kayıtlar bu bilgisayarda kalır. Yapay zekâ sesi olduğunu dinleyenlere söyle.",
    wait: "Düşünüyor… model yüklenirken ilk cümle daha uzun sürer.", listening: "Söylediğin yazıya çevriliyor…",
    adding: "Sesin ekleniyor…", added: "Eklendi ve seçildi.", none: "Bir şey duymadım. Yeniden dene.",
    first: "Önce kayıt yap ya da dosya seç.", mic: "Mikrofon kullanılamıyor: ", write: "ya da buraya yaz",
  },
};
let ui = (localStorage.ui ?? navigator.language).startsWith("tr") ? "tr" : "en";
let history = [], player = null, sound = null, turn = null, source = null, take = null, recorded = null;
const t = key => WORDS[ui][key];

function status(text = "", bad = false) {
  $("status").textContent = text;
  $("status").classList.toggle("bad", bad);
}

function translate() {
  document.documentElement.lang = $("ui").value = ui;
  for (const e of document.querySelectorAll("[data-t]")) e.textContent = t(e.dataset.t);
  $("said").placeholder = t("write");
  $("said").setAttribute("aria-label", t("write"));
  $("text").setAttribute("aria-label", t("read"));
  for (const o of $("voice").options) if (WORDS.en[o.value] && o.dataset.ready) o.textContent = t(o.value);
}

async function voices(choose) {
  const all = await (await fetch("api/voices")).json();
  $("voice").replaceChildren(...[...all.own, ...all.ready].map(name => {
    const o = new Option(name, name);
    if (all.ready.includes(name)) o.dataset.ready = "1";
    return o;
  }));
  if (choose) $("voice").value = choose;
  $("consent-text").textContent = all.consent;
  translate();
  return all;
}

async function post(path, body, signal) {
  const r = await fetch(path, { method: "POST", body, signal, headers: { "X-Voice2avatar": "1" } });
  if (!r.ok) throw new Error((await r.json()).error);
  return r;
}

/** The sentences of an answer, each as soon as it has been spoken. */
async function* parts(response) {
  let rest = "";
  const reader = response.body.getReader(), text = new TextDecoder();
  for (let r = await reader.read(); !r.done; r = await reader.read()) {
    const lines = (rest + text.decode(r.value, { stream: true })).split("\n");
    rest = lines.pop();
    for (const line of lines) {
      const part = JSON.parse(line);
      if (part.error) throw new Error(part.error);
      yield part;
    }
  }
}

function buffer({ pcm, rate }) {
  const bytes = Uint8Array.from(atob(pcm), c => c.charCodeAt(0));
  const samples = new Int16Array(bytes.buffer);
  const b = sound.createBuffer(1, samples.length, rate);
  b.getChannelData(0).set(Float32Array.from(samples, x => x / 32768));
  return b;
}

function play(part) {
  const audio = buffer(part);
  if (player) {                                                // its clock stands still in a hidden tab
    const lang = /[çğışöüÇĞİŞÖÜ]/.test(part.text) || ui === "tr" ? "tr" : "en";
    return Promise.race([player.say(part.text, { lang, audio }), new Promise(over => setTimeout(over, audio.duration * 1000 + 400))]);
  }
  return new Promise(over => {
    source = sound.createBufferSource();
    source.buffer = audio;
    source.connect(sound.destination);
    source.onended = over;
    source.start();
  });
}

function hush() {
  turn?.abort();
  turn = null;
  player?.hush();
  try { source?.stop(); } catch { /* it was over already */ }
  $("stop").hidden = true;
}

/** A new turn ends the one before. The first call has to come from a click, or browsers keep the sound off. */
function begin() {
  hush();
  sound ??= new AudioContext();
  sound.resume();
  turn = new AbortController();
  $("stop").hidden = false;
  return turn;
}

/** Ask, and speak the sentences one after the other while the next ones are being made. True if all were heard. */
async function answer(path, ask, onPart, mine = begin()) {
  status(t("wait"));
  let said = Promise.resolve(), failed = false;
  try {
    const r = await post(path, JSON.stringify({ ...ask, voice: $("voice").value }), mine.signal);
    for await (const part of parts(r)) {
      status();
      said = said.then(() => { if (turn === mine) { onPart(part); return play(part); } });
    }
    await said;
  } catch (e) {
    failed = true;
    if (turn === mine) status(e.message, true);
  }
  if (turn !== mine) return false;
  turn = null;
  $("stop").hidden = true;
  return !failed;
}

function line(text, who) {
  const li = document.createElement("li");
  li.className = who;
  li.textContent = text;
  $("log").append(li);
  $("log").scrollTop = $("log").scrollHeight;
  return li;
}

async function talk(said, turn) {
  line(said, "me");
  const before = history.at(-1)?.role === "user" ? history.slice(0, -1) : history;     // it was cut off before an answer
  let li = null, whole = "";
  const mine = history = [...before, { role: "user", content: said }];
  await answer("api/chat", { said, topic: $("topic").value, history: before }, part => {
    whole = `${whole} ${part.text}`.trim();
    li ??= line("", "it");
    li.textContent = whole;
    $("log").scrollTop = $("log").scrollHeight;
    history = [...mine, { role: "assistant", content: whole }];
  }, turn);
  if (history === mine) history = before;                      // no answer: ask again
}

/** Start recording; the returned function ends it and gives the sound. */
async function record() {
  const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
  const recorder = new MediaRecorder(stream), data = [];
  recorder.ondataavailable = e => data.push(e.data);
  recorder.start();
  return () => new Promise(done => {
    recorder.onstop = () => { stream.getTracks().forEach(x => x.stop()); done(new Blob(data, { type: recorder.mimeType })); };
    recorder.stop();
  });
}

let held = false;
async function press() {
  if (held) return;
  held = true;
  begin();
  hush();
  $("mic").classList.add("live");
  try {
    take = record();
    await take;
  } catch (e) { take = null; status(t("mic") + e.message, true); }
}
async function release() {
  if (!held) return;
  held = false;
  $("mic").classList.remove("live");
  const running = take;
  take = null;
  if (!running) return;
  const mine = begin();
  const over = (text, bad) => { if (turn === mine) { hush(); status(text, bad); } };
  try {
    const clip = await (await running)();
    if (turn !== mine) return;
    status(t("listening"));
    const { text } = await (await post("api/listen", clip, mine.signal)).json();
    if (turn !== mine) return;
    if (text) await talk(text, mine); else over(t("none"));
  } catch (e) { over(e.message, true); }
}
$("mic").addEventListener("pointerdown", e => { $("mic").setPointerCapture(e.pointerId); press(); });
for (const e of ["pointerup", "pointercancel", "blur"]) $("mic").addEventListener(e, release);
$("mic").addEventListener("keydown", e => { if (e.key === " " && !e.repeat) { e.preventDefault(); press(); } });
$("mic").addEventListener("keyup", e => { if (e.key === " ") { e.preventDefault(); release(); } });

$("say").addEventListener("submit", e => {
  e.preventDefault();
  const said = $("said").value.trim();
  $("said").value = "";
  if (said) talk(said);
});

function wav(chunks, rate) {
  const size = chunks.reduce((n, c) => n + c.length, 0), head = new DataView(new ArrayBuffer(44));
  const put = (at, s) => [...s].forEach((c, i) => head.setUint8(at + i, c.charCodeAt(0)));
  put(0, "RIFF"); head.setUint32(4, 36 + size, true); put(8, "WAVEfmt "); head.setUint32(16, 16, true);
  head.setUint16(20, 1, true); head.setUint16(22, 1, true); head.setUint32(24, rate, true);
  head.setUint32(28, rate * 2, true); head.setUint16(32, 2, true); head.setUint16(34, 16, true);
  put(36, "data"); head.setUint32(40, size, true);
  return new Blob([head, ...chunks], { type: "audio/wav" });
}

$("read").addEventListener("submit", async e => {
  e.preventDefault();
  const chunks = [];
  let rate = 0;
  $("save").hidden = true;
  const whole = await answer("api/speak", { text: $("text").value }, part => {
    rate = part.rate;
    chunks.push(Uint8Array.from(atob(part.pcm), c => c.charCodeAt(0)));
  });
  if (!whole) return;
  URL.revokeObjectURL($("save").href);
  $("save").href = URL.createObjectURL(wav(chunks, rate));
  $("save").hidden = false;
});

function keep(clip) {
  recorded = clip;
  $("heard").src = URL.createObjectURL(clip);
  $("heard").hidden = false;
}
let end = null;
async function toggle() {
  $("record").disabled = true;                                 // while the browser asks for the microphone
  try {
    if (end) { const stop = end; end = null; keep(await stop()); } else { hush(); end = await record(); }
  } catch (e) { status(t("mic") + e.message, true); }
  $("record").disabled = false;
  $("record").dataset.t = end ? "done" : "record";
  $("record").textContent = t($("record").dataset.t);
  $("record").classList.toggle("live", !!end);
}
$("record").addEventListener("click", toggle);
$("file").addEventListener("change", e => { if (e.target.files[0]) keep(e.target.files[0]); });
$("clone").addEventListener("submit", async e => {
  e.preventDefault();
  if (end) await toggle();
  if (!recorded) return status(t("first"), true);
  if (recorded.size > 40e6) return status(t("large"), true);
  status(t("adding"));
  try {
    const q = new URLSearchParams({ name: $("name").value, consent: $("consent").checked ? "yes" : "no" });
    const { name, advice } = await (await post(`api/clone?${q}`, recorded)).json();
    await voices(name);
    status([t("added"), ...advice].join(" "));
  } catch (e2) { status(e2.message, true); }
});

$("stop").addEventListener("click", () => { hush(); status(); });
$("ui").addEventListener("change", e => { localStorage.ui = ui = e.target.value; translate(); });
for (const b of document.querySelectorAll("nav button")) b.addEventListener("click", () => {
  if (end) toggle();
  for (const o of document.querySelectorAll("nav button")) {
    o.classList.toggle("on", o === b);
    $(o.dataset.tab).hidden = o !== b;
  }
  status();
});

const { avatar } = await voices();
if (avatar) {
  $("stage").hidden = false;
  try {
    const { Player } = await import(PLAYER);
    const shown = new Player($("stage"));
    await shown.load("avatar.glb");
    player = shown;
  } catch (e) { $("stage").hidden = true; status(`avatar: ${e.message}`, true); }
}
