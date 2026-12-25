import os, json

PROJ = r"C:\Users\고보민\.gemini\antigravity\scratch\christmas-carol-reader"
with open(os.path.join(PROJ, "data", "characters.json"), encoding="utf-8") as f:
    chars_data = json.load(f)
with open(os.path.join(PROJ, "data", "locations.json"), encoding="utf-8") as f:
    locs_data = json.load(f)

CHAR_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Character Consistency Bible — A Christmas Carol (1843)</title>
<style>
  :root {
    --bg: #0f1014; --surface: #171921; --card: #1d202a; --border: #2c3140;
    --ink: #eef0f4; --muted: #9ba3b4; --accent: #d4a359; --crimson: #b53a3a;
    --ok: #3ea374; --radius: 14px;
  }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans KR", sans-serif;
    background: var(--bg); color: var(--ink); line-height: 1.55; }
  header { position: sticky; top: 0; z-index: 20; background: rgba(15,16,20,0.92);
    backdrop-filter: blur(12px); border-bottom: 1px solid var(--border); padding: 14px 24px;
    display: flex; flex-wrap: wrap; gap: 14px; align-items: center; justify-content: space-between; }
  .brand { display: flex; align-items: center; gap: 12px; }
  .badge { background: linear-gradient(135deg, var(--crimson), #7a1f1f); color: #fff;
    padding: 4px 10px; border-radius: 999px; font-size: 11px; font-weight: 700; letter-spacing: .06em; }
  nav a { color: var(--muted); text-decoration: none; font-size: 13px; margin-left: 16px;
    padding: 6px 10px; border-radius: 8px; transition: .15s; }
  nav a:hover, nav a.active { color: var(--ink); background: var(--card); }
  main { max-width: 1320px; margin: 0 auto; padding: 28px 20px 80px; }
  h1 { margin: 0 0 8px; font-size: clamp(24px, 3vw, 34px); letter-spacing: -.02em; }
  .sub { color: var(--muted); margin: 0 0 22px; max-width: 880px; }
  .policy-box { background: linear-gradient(135deg, rgba(181,58,58,.14), rgba(212,163,89,.08));
    border: 1px solid rgba(212,163,89,.35); border-radius: var(--radius); padding: 18px 20px; margin-bottom: 24px; }
  .policy-box h2 { margin: 0 0 6px; font-size: 15px; color: var(--accent); }
  .policy-box p { margin: 0; font-size: 14px; color: #e4e6ec; }
  .lineup-card { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
    padding: 20px; margin-bottom: 28px; overflow-x: auto; }
  .lineup-card h2 { margin: 0 0 12px; font-size: 17px; }
  .controls { display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 22px; align-items: center; }
  .controls input { flex: 1; min-width: 220px; background: var(--surface); border: 1px solid var(--border);
    color: var(--ink); padding: 10px 14px; border-radius: 10px; font-size: 14px; }
  .chip { background: var(--surface); border: 1px solid var(--border); color: var(--muted);
    padding: 8px 14px; border-radius: 999px; font-size: 13px; cursor: pointer; transition: .15s; }
  .chip.active, .chip:hover { background: var(--accent); color: #121214; border-color: var(--accent); font-weight: 600; }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(380px, 1fr)); gap: 18px; }
  @media (max-width: 480px) { .grid { grid-template-columns: 1fr; } }
  .card { background: var(--card); border: 1px solid var(--border); border-radius: var(--radius);
    padding: 20px; display: flex; flex-direction: column; gap: 12px; }
  .card-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; }
  .char-id { font-family: ui-monospace, monospace; font-size: 11px; color: var(--accent); letter-spacing: .05em; }
  .card h3 { margin: 2px 0; font-size: 20px; }
  .role { font-size: 13px; color: var(--muted); }
  .meta-pills { display: flex; flex-wrap: wrap; gap: 6px; }
  .pill { font-size: 11px; padding: 3px 9px; border-radius: 999px; background: #262a36; color: #d8dce6; }
  .pill.stave { background: rgba(212,163,89,.16); color: var(--accent); }
  .sec-label { font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: .08em;
    color: var(--accent); margin-bottom: 3px; }
  .sec-text { font-size: 13.5px; color: #dfe3ec; margin: 0; }
  .drift { background: rgba(181,58,58,.11); border-left: 3px solid var(--crimson);
    padding: 8px 11px; border-radius: 6px; font-size: 12.5px; color: #f0cfd0; }
  .swatches { display: flex; gap: 6px; align-items: center; }
  .swatch { width: 22px; height: 22px; border-radius: 6px; border: 1px solid rgba(255,255,255,.2); }
  .swatch-code { font-family: ui-monospace, monospace; font-size: 10.5px; color: var(--muted); }
  .prompt-box { background: #101218; border: 1px solid #2b3040; border-radius: 10px; padding: 10px 12px; }
  .prompt-box pre { margin: 4px 0 0; white-space: pre-wrap; font-family: ui-monospace, monospace;
    font-size: 11.5px; color: #b8c2d8; line-height: 1.45; }
  .btn-copy { background: #292e3d; border: 1px solid #3c4358; color: var(--ink);
    padding: 5px 10px; border-radius: 7px; font-size: 11.5px; cursor: pointer; float: right; }
  .btn-copy:hover { background: var(--accent); color: #111; border-color: var(--accent); }
  .costume-list { margin: 0; padding-left: 16px; font-size: 13px; color: #d6dae5; }
  .costume-list li { margin-bottom: 4px; }
  .costume-list strong { color: #f3dfb8; text-transform: capitalize; }
</style>
</head>
<body>
<header>
  <div class="brand">
    <span class="badge">LIVE-ACTION 1843</span>
    <strong>Character Consistency Bible</strong>
  </div>
  <nav>
    <a href="../index.html">← Web Reader</a>
    <a href="index.html" class="active">Characters (26)</a>
    <a href="../locations/index.html">Locations (20)</a>
  </nav>
</header>
<main>
  <h1>A Christmas Carol — Character Consistency Meta Page</h1>
  <p class="sub">실사 영화 스틸(1843 Victorian London, 35mm film) 고정 기준표입니다. AI 생성 시 얼굴이 비슷해지는 <strong>Same-Face Syndrome</strong>을 원천 차단하기 위해 18명의 골격·코/눈/턱 비율·연령·피부 질감·체격·키(cm)·고유 컬러 팔레트를 모두 극단적으로 분리했습니다.</p>

  <div class="policy-box">
    <h2>🔒 Style Lock &amp; Anti-Same-Face Guard</h2>
    <p id="styleLock"></p>
    <p style="margin-top:8px; color:#f2d7a4;" id="antiSame"></p>
  </div>

  <div class="lineup-card">
    <h2>📏 Official Height Lineup (Relative Scale: 108 cm → 212 cm)</h2>
    <div id="lineupSvg"></div>
  </div>

  <div class="controls">
    <input type="text" id="searchInput" placeholder="Search character name, trait, prop (e.g., nose, crutch, scarf, Marley)..." />
    <button class="chip active" data-stave="all">All Staves</button>
    <button class="chip" data-stave="1">Stave I</button>
    <button class="chip" data-stave="2">Stave II</button>
    <button class="chip" data-stave="3">Stave III</button>
    <button class="chip" data-stave="4">Stave IV</button>
    <button class="chip" data-stave="5">Stave V</button>
  </div>

  <div class="grid" id="charGrid"></div>
  <div class="lineup-card" style="margin-top:28px;border-color:rgba(181,58,58,.45)">
    <h2 style="color:#f0a8a8">🚫 Mentioned-Only Exclusion List (Do NOT Render in Scene)</h2>
    <p style="font-size:13.5px;color:#cbd2e0;margin:0 0 12px">원문에 비유·독서·대사로만 언급되는 인물들입니다. 이미지 생성 시 장면에 실제 등장시키지 않도록 명시적으로 차단합니다.</p>
    <div id="exclList" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:10px"></div>
  </div>
</main>
<script>
const DATA = __CHARS_JSON__;
document.getElementById("styleLock").textContent = "STYLE: " + DATA.meta.styleLock;
document.getElementById("antiSame").textContent = "ANTI-SAME-FACE: " + DATA.meta.antiSameFacePolicy;

// Height Lineup SVG
const lineupChars = DATA.characters
  .filter(c => !["CHAR-16","CHAR-18","CHAR-05"].includes(c.id))
  .sort((a,b) => a.heightCm - b.heightCm);
const W = 1220, H = 265, baseY = 225, scale = 0.90;
let svg = `<svg viewBox="0 0 ${W} ${H}" width="100%" style="min-width:860px;display:block">`;
[100,140,170,200].forEach(cm => {
  const y = baseY - cm * scale;
  svg += `<line x1="36" y1="${y}" x2="${W-10}" y2="${y}" stroke="#2b3040" stroke-dasharray="4 4"/>`;
  svg += `<text x="4" y="${y+4}" fill="#6e778b" font-size="10" font-family="monospace">${cm}cm</text>`;
});
svg += `<line x1="36" y1="${baseY}" x2="${W-10}" y2="${baseY}" stroke="#d4a359" stroke-width="1.5"/>`;
const step = (W - 70) / lineupChars.length;
lineupChars.forEach((c, i) => {
  const cx = 55 + i * step + step/2;
  const bh = c.heightCm * scale;
  const col = c.palette[0] === "#08090c" ? "#3b4252" : (c.palette[0] === "#f7f3e8" ? "#e5d9b6" : c.palette[0]);
  const headR = Math.max(9, Math.min(14, bh * 0.085));
  const topY = baseY - bh;
  svg += `<rect x="${cx-14}" y="${topY+headR*2}" width="28" height="${bh-headR*2}" rx="8" fill="${col}" stroke="rgba(255,255,255,0.28)"/>`;
  svg += `<circle cx="${cx}" cy="${topY+headR}" r="${headR}" fill="#d8c3a5" stroke="${col}" stroke-width="2"/>`;
  svg += `<text x="${cx}" y="${topY-6}" text-anchor="middle" fill="#d4a359" font-size="10" font-weight="700">${c.heightCm}</text>`;
  const shortName = c.name.split(" (")[0].replace("Ghost of Christmas ", "G. ");
  svg += `<text x="${cx}" y="${baseY+15}" text-anchor="middle" fill="#dfe3ec" font-size="9.5">${shortName.slice(0,14)}</text>`;
});
svg += `</svg>`;
document.getElementById("lineupSvg").innerHTML = svg;

let activeStave = "all";
const grid = document.getElementById("charGrid");
const search = document.getElementById("searchInput");

function buildSheetPrompt(c) {
  const firstState = Object.values(c.costumeStates)[0];
  return `Seamless borderless 16:9 horizontal editorial photorealistic live-action CHARACTER TURNAROUND SHEET on a single continuous smooth neutral mid-grey studio backdrop with soft even studio lighting (NO grid lines, NO white dividers, NO frames, NO text, NO labels, NO expression grid, NO color swatches, NO watermarks). LEFT (~40% width): large chest-up front portrait (slight natural 3/4 angle) with ultra-sharp facial detail. CENTER-LEFT (smaller): clean side-profile bust facing right (nose, jaw, ear, back-of-head hair silhouette). CENTER-RIGHT: full-body FRONT standing pose (head to shoe tips completely visible, simpler face). FAR RIGHT: full-body BACK standing pose (head to shoe tips completely visible, identical rear coat, hair, and shoes). SUBJECT: ${c.name} (${c.age}, height ${c.heightCm}cm, ${c.build}). FACE LOCK: ${c.faceLock}. COSTUME: ${firstState}. STYLE: Photorealistic 35mm Kodak film photography, natural skin pores, zero CGI/3D/illustration look.`;
}

function render() {
  const q = search.value.trim().toLowerCase();
  const filtered = DATA.characters.filter(c => {
    const matchStave = activeStave === "all" || c.staves.includes(Number(activeStave));
    const blob = JSON.stringify(c).toLowerCase();
    return matchStave && (!q || blob.includes(q));
  });
  grid.innerHTML = filtered.map(c => {
    const prompt = buildSheetPrompt(c);
    const costumes = Object.entries(c.costumeStates).map(([k,v]) => `<li><strong>${k}:</strong> ${v}</li>`).join("");
    const swatches = c.palette.map(hex => `<span class="swatch" style="background:${hex}" title="${hex}"></span><span class="swatch-code">${hex}</span>`).join(" ");
    const castBox = c.dreamCast ? `<div style="display:flex;gap:12px;align-items:center;background:#131620;border:1px solid #353b50;border-radius:10px;padding:9px 11px">
        ${c.dreamCast.portrait ? `<img src="${c.dreamCast.portrait}" alt="${c.dreamCast.actor}" style="width:54px;height:68px;object-fit:cover;object-position:top;border-radius:7px;border:1px solid rgba(212,163,89,.45);flex-shrink:0" loading="lazy"/>` : `<div style="width:54px;height:68px;border-radius:7px;background:#1e2230;display:flex;align-items:center;justify-content:center;font-size:18px;flex-shrink:0">🎭</div>`}
        <div style="min-width:0">
          <div style="font-size:10px;font-weight:700;letter-spacing:.08em;color:#d4a359;text-transform:uppercase">Dream Cast Reference</div>
          <div style="font-size:13.5px;font-weight:700;color:#f3f5f9">${c.dreamCast.actor}</div>
          <div style="font-size:11.5px;color:#9ba3b4">${c.dreamCast.knownFor}</div>
          ${c.dreamCast.source ? `<div style="font-size:9.5px;color:#6e778c;margin-top:2px">Portrait: ${c.dreamCast.source}</div>` : ``}
        </div>
      </div>` : "";
  return `<article class="card">
      <div class="card-head">
        <div>
          <div class="char-id">${c.id} · ${c.heightCm} CM · ${c.age}</div>
          <h3>${c.name}</h3>
          <div class="role">${c.role}</div>
        </div>
        <div class="meta-pills">
          ${c.staves.map(s => `<span class="pill stave">S${s}</span>`).join("")}
        </div>
      </div>
      ${castBox}
      <div style="background:#101218;border:1px dashed #333a4e;border-radius:10px;padding:8px;text-align:center">
        <img src="sheets/${c.id}.jpg" alt="${c.name} sheet" style="width:100%;border-radius:7px;display:block"
             onerror="this.style.display='none';this.nextElementSibling.style.display='block'" />
        <div style="display:none;font-size:11.5px;color:#7f899e;padding:12px 6px">⏳ Reference Sheet Pending → <code>characters/sheets/${c.id}.jpg</code></div>
      </div>
      <div>
        <div class="sec-label">Anti-Same-Face Cranial &amp; Facial Lock</div>
        <p class="sec-text">${c.faceLock}</p>
      </div>
      <div>
        <div class="sec-label">Build &amp; Silhouette</div>
        <p class="sec-text">${c.build}</p>
      </div>
      <div>
        <div class="sec-label">1843 Costume States</div>
        <ul class="costume-list">${costumes}</ul>
      </div>
      <div>
        <div class="sec-label">Signature Color Palette</div>
        <div class="swatches">${swatches}</div>
      </div>
      <div>
        <div class="sec-label">Key Props</div>
        <div class="meta-pills">${c.props.map(p => `<span class="pill">${p}</span>`).join("")}</div>
      </div>
      <div class="drift"><strong>⚠ Anti-Drift Rule:</strong> ${c.antiDrift}</div>
      <div class="prompt-box">
        <button class="btn-copy" onclick="copyText(this, ${JSON.stringify(prompt).replace(/"/g,'&quot;')})">Copy 16:9 Ref Sheet Prompt</button>
        <div class="sec-label" style="margin:0">Seamless 16:9 Reference Sheet Prompt (Meta Spec)</div>
        <pre>${prompt}</pre>
      </div>
    </article>`;
  }).join("");
}

window.copyText = (btn, text) => {
  navigator.clipboard.writeText(text);
  const old = btn.textContent; btn.textContent = "Copied ✓";
  setTimeout(() => btn.textContent = old, 1400);
};
search.addEventListener("input", render);
document.querySelectorAll(".chip").forEach(btn => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".chip").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    activeStave = btn.dataset.stave;
    render();
const exclEl = document.getElementById("exclList");
if (exclEl && DATA.mentionedOnlyExclusions) {
  exclEl.innerHTML = DATA.mentionedOnlyExclusions.map(x =>
    `<div style="background:#13151d;border:1px solid #3c272c;border-radius:10px;padding:10px 12px">
      <div style="font-size:12px;color:#f08c8c;font-weight:700">${x.name} <span style="opacity:.7">· Stave ${x.stave}</span></div>
      <div style="font-size:12.5px;color:#c9cedb;margin-top:4px">${x.note}</div>
    </div>`
  ).join("");
}
  });
});
render();
const exclEl = document.getElementById("exclList");
if (exclEl && DATA.mentionedOnlyExclusions) {
  exclEl.innerHTML = DATA.mentionedOnlyExclusions.map(x =>
    `<div style="background:#13151d;border:1px solid #3c272c;border-radius:10px;padding:10px 12px">
      <div style="font-size:12px;color:#f08c8c;font-weight:700">${x.name} <span style="opacity:.7">· Stave ${x.stave}</span></div>
      <div style="font-size:12.5px;color:#c9cedb;margin-top:4px">${x.note}</div>
    </div>`
  ).join("");
}
</script>
</body>
</html>
""".replace("__CHARS_JSON__", json.dumps(chars_data, ensure_ascii=False))

LOC_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Location Consistency Bible — A Christmas Carol (1843)</title>
<style>
  :root {
    --bg: #0e1116; --surface: #151a22; --card: #1b212c; --border: #2a3344;
    --ink: #eef1f6; --muted: #98a3b6; --accent: #7ec4cf; --gold: #d4a359;
    --crimson: #b84444; --radius: 14px;
  }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans KR", sans-serif;
    background: var(--bg); color: var(--ink); line-height: 1.55; }
  header { position: sticky; top: 0; z-index: 20; background: rgba(14,17,22,0.92);
    backdrop-filter: blur(12px); border-bottom: 1px solid var(--border); padding: 14px 24px;
    display: flex; flex-wrap: wrap; gap: 14px; align-items: center; justify-content: space-between; }
  .badge { background: linear-gradient(135deg, #2b6777, #1d4350); color: #e8f8fb;
    padding: 4px 10px; border-radius: 999px; font-size: 11px; font-weight: 700; letter-spacing: .06em; }
  nav a { color: var(--muted); text-decoration: none; font-size: 13px; margin-left: 16px;
    padding: 6px 10px; border-radius: 8px; transition: .15s; }
  nav a:hover, nav a.active { color: var(--ink); background: var(--card); }
  main { max-width: 1320px; margin: 0 auto; padding: 28px 20px 80px; }
  h1 { margin: 0 0 8px; font-size: clamp(24px, 3vw, 34px); }
  .sub { color: var(--muted); margin: 0 0 22px; max-width: 880px; }
  .controls { display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 22px; }
  .controls input { flex: 1; min-width: 220px; background: var(--surface); border: 1px solid var(--border);
    color: var(--ink); padding: 10px 14px; border-radius: 10px; font-size: 14px; }
  .chip { background: var(--surface); border: 1px solid var(--border); color: var(--muted);
    padding: 8px 14px; border-radius: 999px; font-size: 13px; cursor: pointer; }
  .chip.active, .chip:hover { background: var(--accent); color: #0b1116; border-color: var(--accent); font-weight: 600; }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(400px, 1fr)); gap: 18px; }
  @media (max-width: 480px) { .grid { grid-template-columns: 1fr; } }
  .card { background: var(--card); border: 1px solid var(--border); border-radius: var(--radius);
    padding: 20px; display: flex; flex-direction: column; gap: 11px; }
  .loc-id { font-family: ui-monospace, monospace; font-size: 11px; color: var(--accent); }
  .card h3 { margin: 2px 0; font-size: 19px; }
  .type { font-size: 13px; color: var(--gold); }
  .sec-label { font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: .08em;
    color: var(--accent); margin-bottom: 3px; }
  .sec-text { font-size: 13.5px; color: #dfe4ee; margin: 0; }
  .meta-pills { display: flex; flex-wrap: wrap; gap: 6px; }
  .pill { font-size: 11px; padding: 3px 9px; border-radius: 999px; background: #263042; color: #d8e1f0; }
  .pill.stave { background: rgba(212,163,89,.16); color: var(--gold); }
  .ban { background: rgba(184,68,68,.12); border-left: 3px solid var(--crimson);
    padding: 8px 11px; border-radius: 6px; font-size: 12.5px; color: #f2cfcf; }
  .prompt-box { background: #0d1118; border: 1px solid #293244; border-radius: 10px; padding: 10px 12px; }
  .prompt-box pre { margin: 4px 0 0; white-space: pre-wrap; font-family: ui-monospace, monospace;
    font-size: 11.5px; color: #b5c4d8; line-height: 1.45; }
  .btn-copy { background: #253042; border: 1px solid #394861; color: var(--ink);
    padding: 5px 10px; border-radius: 7px; font-size: 11.5px; cursor: pointer; float: right; }
  .btn-copy:hover { background: var(--accent); color: #0c1218; }
</style>
</head>
<body>
<header>
  <div style="display:flex;align-items:center;gap:12px">
    <span class="badge">SPATIAL ANCHOR LOCK</span>
    <strong>Location Consistency Bible</strong>
  </div>
  <nav>
    <a href="../index.html">← Web Reader</a>
    <a href="../characters/index.html">Characters (26)</a>
    <a href="index.html" class="active">Locations (20)</a>
  </nav>
</header>
<main>
  <h1>A Christmas Carol — Location Consistency Meta Page</h1>
  <p class="sub">문장이 넘어갈 때 <strong>배경이 갑자기 바뀌거나 방 구조가 뒤집히는 현상</strong>을 막기 위해, 전편 16개 장소의 좌·우·중앙 공간 배치(Architectural Anchor), 조명 색온도, 고정 소품, 금지 요소를 고정한 기준표입니다.</p>

  <div class="controls">
    <input type="text" id="searchInput" placeholder="Search location, prop, lighting (e.g., Dutch tile, fog, hearth, graveyard)..." />
    <button class="chip active" data-stave="all">All Staves</button>
    <button class="chip" data-stave="1">Stave I</button>
    <button class="chip" data-stave="2">Stave II</button>
    <button class="chip" data-stave="3">Stave III</button>
    <button class="chip" data-stave="4">Stave IV</button>
    <button class="chip" data-stave="5">Stave V</button>
  </div>
  <div class="grid" id="locGrid"></div>
</main>
<script>
const DATA = __LOCS_JSON__;
let activeStave = "all";
const grid = document.getElementById("locGrid");
const search = document.getElementById("searchInput");

function buildLocPrompt(l) {
  return `Photorealistic 1843 Victorian London cinema establishing shot, 35mm film grain, centered 1:1 safe composition, EMPTY SET (no characters). LOCATION: ${l.name} (${l.type}). TIME & WEATHER: ${l.timeWeather}. LIGHTING: ${l.lighting}. FIXED SPATIAL LAYOUT: ${l.layout}. HERO PROPS: ${l.fixedProps.join(", ")}. AVOID: ${l.banned}. Zero modern objects, zero text, zero watermark.`;
}

function render() {
  const q = search.value.trim().toLowerCase();
  const filtered = DATA.locations.filter(l => {
    const matchStave = activeStave === "all" || l.staves.includes(Number(activeStave));
    return matchStave && (!q || JSON.stringify(l).toLowerCase().includes(q));
  });
  grid.innerHTML = filtered.map(l => {
    const prompt = buildLocPrompt(l);
    return `<article class="card">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:10px">
        <div>
          <div class="loc-id">${l.id}</div>
          <h3>${l.name}</h3>
          <div class="type">${l.type}</div>
        </div>
        <div class="meta-pills">${l.staves.map(s => `<span class="pill stave">S${s}</span>`).join("")}</div>
      </div>
      <div style="background:#0d1118;border:1px dashed #2d384c;border-radius:10px;padding:8px;text-align:center">
        <img src="sheets/${l.id}.jpg" alt="${l.name}" style="width:100%;aspect-ratio:1/1;object-fit:cover;border-radius:7px;display:block"
             onerror="this.style.display='none';this.nextElementSibling.style.display='block'" />
        <div style="display:none;font-size:11.5px;color:#7f8ea3;padding:12px 6px">⏳ Establishing Sheet Pending → <code>locations/sheets/${l.id}.jpg</code></div>
      </div>
      <div><div class="sec-label">Time &amp; Weather</div><p class="sec-text">${l.timeWeather}</p></div>
      <div><div class="sec-label">Lighting &amp; Color Temperature</div><p class="sec-text">${l.lighting}</p></div>
      <div><div class="sec-label">Fixed Spatial Layout (Never Flip Walls)</div><p class="sec-text">${l.layout}</p></div>
      <div><div class="sec-label">Anchored Hero Props</div><div class="meta-pills">${l.fixedProps.map(p => `<span class="pill">${p}</span>`).join("")}</div></div>
      <div class="ban"><strong>🚫 Banned Mismatches:</strong> ${l.banned}</div>
      <div class="prompt-box">
        <button class="btn-copy" onclick="copyText(this, ${JSON.stringify(prompt).replace(/"/g,'&quot;')})">Copy Establishing Prompt</button>
        <div class="sec-label" style="margin:0">Flow Establishing Shot Prompt</div>
        <pre>${prompt}</pre>
      </div>
    </article>`;
  }).join("");
}
window.copyText = (btn, text) => {
  navigator.clipboard.writeText(text);
  const old = btn.textContent; btn.textContent = "Copied ✓";
  setTimeout(() => btn.textContent = old, 1400);
};
search.addEventListener("input", render);
document.querySelectorAll(".chip").forEach(btn => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".chip").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    activeStave = btn.dataset.stave;
    render();
const exclEl = document.getElementById("exclList");
if (exclEl && DATA.mentionedOnlyExclusions) {
  exclEl.innerHTML = DATA.mentionedOnlyExclusions.map(x =>
    `<div style="background:#13151d;border:1px solid #3c272c;border-radius:10px;padding:10px 12px">
      <div style="font-size:12px;color:#f08c8c;font-weight:700">${x.name} <span style="opacity:.7">· Stave ${x.stave}</span></div>
      <div style="font-size:12.5px;color:#c9cedb;margin-top:4px">${x.note}</div>
    </div>`
  ).join("");
}
  });
});
render();
const exclEl = document.getElementById("exclList");
if (exclEl && DATA.mentionedOnlyExclusions) {
  exclEl.innerHTML = DATA.mentionedOnlyExclusions.map(x =>
    `<div style="background:#13151d;border:1px solid #3c272c;border-radius:10px;padding:10px 12px">
      <div style="font-size:12px;color:#f08c8c;font-weight:700">${x.name} <span style="opacity:.7">· Stave ${x.stave}</span></div>
      <div style="font-size:12.5px;color:#c9cedb;margin-top:4px">${x.note}</div>
    </div>`
  ).join("");
}
</script>
</body>
</html>
""".replace("__LOCS_JSON__", json.dumps(locs_data, ensure_ascii=False))

with open(os.path.join(PROJ, "characters", "index.html"), "w", encoding="utf-8") as f:
    f.write(CHAR_HTML)
with open(os.path.join(PROJ, "locations", "index.html"), "w", encoding="utf-8") as f:
    f.write(LOC_HTML)

print("Generated characters/index.html:", len(CHAR_HTML)//1024, "KB")
print("Generated locations/index.html:", len(LOC_HTML)//1024, "KB")
