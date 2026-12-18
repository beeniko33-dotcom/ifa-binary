const API = "";

async function fetchJSON(url, options = {}) {
  const res = await fetch(API + url, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    const msg = typeof err.detail === "string" ? err.detail : JSON.stringify(err.detail || err);
    throw new Error(msg || "Request failed");
  }
  return res.json();
}

function showResult(data) {
  const card = document.getElementById("result");
  card.classList.remove("hidden");
  document.getElementById("result-name").textContent = data.full_name;
  const pill = document.getElementById("result-meji");
  if (data.is_meji) pill.classList.remove("hidden");
  else pill.classList.add("hidden");
  document.getElementById("right-marks").textContent = data.right_marks;
  document.getElementById("left-marks").textContent = data.left_marks;
  document.getElementById("right-name").textContent = data.right_name;
  document.getElementById("left-name").textContent = data.left_name;
  document.getElementById("result-binary").textContent = data.binary_8bit;
  document.getElementById("result-int").textContent = String(data.integer);
  const hints = [];
  if (data.meaning_hint_right) hints.push(`Right: ${data.meaning_hint_right}`);
  if (data.meaning_hint_left && data.left !== data.right) hints.push(`Left: ${data.meaning_hint_left}`);
  document.getElementById("hints").innerHTML = hints.map((h) => `<div>${h}</div>`).join("");
  document.getElementById("right").value = data.right;
  document.getElementById("left").value = data.left;
  document.getElementById("binary-input").value = data.binary_8bit;
}

async function loadMeji() {
  const list = document.getElementById("meji-list");
  try {
    const items = await fetchJSON("/api/meji");
    list.innerHTML = "";
    items.forEach((item) => {
      const el = document.createElement("div");
      el.className = "meji-item";
      el.innerHTML = `<span class="meji-bits">${item.binary}</span><span class="meji-name">${item.name}</span><span class="meji-marks">${item.marks}</span>`;
      el.title = item.meaning_hint;
      el.addEventListener("click", () => {
        document.getElementById("right").value = item.bits;
        document.getElementById("left").value = item.bits;
        createSpecific();
      });
      list.appendChild(el);
    });
  } catch (e) {
    list.innerHTML = `<div class="loading">Failed: ${e.message}</div>`;
  }
}

async function randomCast() {
  showResult(await fetchJSON("/api/cast"));
}

async function opeleCast() {
  const data = await fetchJSON("/api/opele", { method: "POST", body: "{}" });
  showResult(data.odu);
}

async function createSpecific() {
  const right = parseInt(document.getElementById("right").value, 10);
  const left = parseInt(document.getElementById("left").value, 10);
  showResult(await fetchJSON("/api/cast", { method: "POST", body: JSON.stringify({ right, left }) }));
}

async function decodeBinary() {
  const binary = document.getElementById("binary-input").value.trim();
  showResult(await fetchJSON("/api/decode", { method: "POST", body: JSON.stringify({ binary }) }));
}

let ikinMarks = [];

function renderIkinTray() {
  const fmt = (slice) =>
    Array.from({ length: 4 }, (_, i) => {
      const m = slice[i];
      if (m === undefined) return "·";
      return m === 1 ? "I" : "II";
    }).join(" ");
  document.getElementById("ikin-right").textContent = fmt(ikinMarks.slice(0, 4));
  document.getElementById("ikin-left").textContent = fmt(ikinMarks.slice(4, 8));
  document.getElementById("ikin-status").textContent = `${ikinMarks.length} of 8 marks`;
}

async function ikinDraw() {
  if (ikinMarks.length >= 8) return;
  const data = await fetchJSON("/api/ikin/draw", { method: "POST", body: "{}" });
  if (!data.kept) {
    document.getElementById("ikin-status").textContent =
      `${data.remaining} left — set aside. ${ikinMarks.length} of 8 marks`;
    return;
  }
  ikinMarks.push(data.mark);
  renderIkinTray();
  if (ikinMarks.length === 8) {
    const right = ikinMarks.slice(0, 4).reduce((a, b) => (a << 1) | b, 0);
    const left = ikinMarks.slice(4, 8).reduce((a, b) => (a << 1) | b, 0);
    showResult(await fetchJSON("/api/cast", { method: "POST", body: JSON.stringify({ right, left }) }));
    document.getElementById("ikin-status").textContent = "Figure complete.";
  }
}

function ikinReset() {
  ikinMarks = [];
  renderIkinTray();
}

document.getElementById("btn-random").addEventListener("click", () => randomCast().catch((e) => alert(e.message)));
document.getElementById("btn-opele").addEventListener("click", () => opeleCast().catch((e) => alert(e.message)));
document.getElementById("btn-specific").addEventListener("click", () => createSpecific().catch((e) => alert(e.message)));
document.getElementById("btn-decode").addEventListener("click", () => decodeBinary().catch((e) => alert(e.message)));
document.getElementById("btn-clear").addEventListener("click", () => document.getElementById("result").classList.add("hidden"));
document.getElementById("btn-ikin").addEventListener("click", () => ikinDraw().catch((e) => alert(e.message)));
document.getElementById("btn-ikin-reset").addEventListener("click", ikinReset);

document.getElementById("sky-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const fd = new FormData(e.currentTarget);
  try {
    const data = await fetchJSON("/api/sky", {
      method: "POST",
      body: JSON.stringify({
        name: fd.get("name"),
        date: fd.get("birth"),
        time: fd.get("time") || "12:00",
      }),
    });
    showResult(data.odu);
    document.getElementById("sky-out").textContent =
      `${data.name} · ${data.moment_label} · Sun ${data.sun_sign} ${data.sun_degree}° (decan ${data.sun_decan}) · ${data.phase_name}`;
  } catch (err) {
    alert(err.message);
  }
});

loadMeji();
renderIkinTray();
createSpecific().catch(() => {});
