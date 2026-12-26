"""
Builds the complete American English Sentence-by-Sentence Reading Comprehension
& Literary Analysis Study Website (study/index.html + data/study_qa.json)
covering ALL 1,753 sentences across Staves 1-5 with identical numbering (S#-P#-S#).
"""
import os, re, json

PROJ = r"C:\Users\고보민\.gemini\antigravity\scratch\christmas-carol-reader"
BOOK_PATH = os.path.join(PROJ, "data", "book.json")
STUDY_DIR = os.path.join(PROJ, "study")
os.makedirs(STUDY_DIR, exist_ok=True)

book = json.load(open(BOOK_PATH, encoding="utf-8"))

# Contextual American English character & allusion encyclopedia
CHAR_CONTEXT = [
    (r"\bScrooge\b|\bEbenezer\b", "Ebenezer Scrooge",
     "The protagonist — a wealthy, cold-hearted London moneylender who begins the story isolated by greed and undergoes a complete moral awakening."),
    (r"\bMarley\b|\bJacob\b", "Jacob Marley",
     "Scrooge's late business partner who died seven years earlier on Christmas Eve; his shackled ghost returns to warn Scrooge to change his ways."),
    (r"\bCratchit\b|\bBob\b|\bclerk\b", "Bob Cratchit",
     "Scrooge's underpaid, humble, devoted office clerk who supports a large, loving family in Camden Town despite harsh poverty."),
    (r"\bFred\b|\bnephew\b", "Fred (Scrooge's Nephew)",
     "The cheerful son of Scrooge's late sister Fan; he embodies unconditional warmth, generosity, and persistent family love."),
    (r"\bHamlet\b", "Hamlet (Literary Allusion)",
     "The prince in Shakespeare's tragedy 'Hamlet' — Dickens jokes that just as we must know Hamlet's father is dead for his ghost to amaze us, we must be 100% sure Marley is dead."),
    (r"\bDunstan\b", "Saint Dunstan (Folklore Allusion)",
     "A 10th-century English archbishop famous in legend for pinching the Devil's nose with red-hot blacksmith tongs."),
    (r"\bFan\b", "Fan (Scrooge's Little Sister)",
     "Scrooge's deeply affectionate younger sister (Fred's mother), who once rescued young Ebenezer from his lonely boarding school."),
    (r"\bFezziwig\b", "Mr. Fezziwig",
     "Scrooge's joyful, generous former master during his apprenticeship — proof that an employer can create immense happiness with modest means."),
    (r"\bWilkins\b", "Dick Wilkins",
     "Young Scrooge's upbeat fellow apprentice at Fezziwig's warehouse who adored Ebenezer."),
    (r"\bBelle\b", "Belle",
     "Young Scrooge's former fiancée, who sorrowfully broke off their engagement when she realized money had replaced her in his heart."),
    (r"\bTiny Tim\b|\bTim\b", "Tiny Tim Cratchit",
     "Bob Cratchit's frail, crippled youngest son who walks with a wooden crutch yet radiates boundless gratitude and hope ('God bless us, every one!')."),
    (r"\bMrs\.\s*Cratchit\b", "Mrs. Cratchit",
     "Bob's spirited, hardworking wife who dresses her worn gown in cheap ribbons and fiercely loves her family."),
    (r"\bMartha\b", "Martha Cratchit",
     "The eldest Cratchit daughter, working long hours as a milliner's apprentice to help feed the family."),
    (r"\bPeter\b", "Peter Cratchit",
     "The eldest Cratchit son, proudly wearing his father's oversized starched shirt collar on Christmas Day."),
    (r"\bBelinda\b", "Belinda Cratchit",
     "One of the younger Cratchit daughters helping prepare the Christmas goose and pudding."),
    (r"\bTopper\b", "Topper",
     "Fred's witty, playful bachelor friend who joins the Christmas parlor games and secretly admires the plump sister."),
    (r"\bplump sister\b", "The Plump Sister",
     "Fred's wife's charming sister in a lace tucker, a lively guest at Fred's Christmas night party."),
    (r"\bniece\b", "Fred's Wife (Scrooge's Niece)",
     "Fred's graceful, musically gifted wife who warmly hosts Christmas night and plays the harp."),
    (r"\bIgnorance\b|\bWant\b", "Ignorance & Want (Allegorical Figures)",
     "Two starved, feral children hidden beneath the Ghost of Christmas Present's robe, representing society's neglect of education and poverty."),
    (r"\bOld Joe\b|\bJoe\b", "Old Joe",
     "A shady London slum pawnshop dealer who buys stolen belongings stripped from Scrooge's unattended deathbed."),
    (r"\bDilber\b|\bcharwoman\b", "Mrs. Dilber",
     "Scrooge's charwoman (housecleaner) who, in the grim future vision, loots his bed-curtains and blankets after his lonely death."),
    (r"\bCaroline\b", "Caroline & Her Husband",
     "A poor young couple deeply in debt to Scrooge; in the future vision, his death brings them bittersweet relief because a new creditor might show mercy."),
    (r"\bAli Baba\b|\bOrson\b|\bValentine\b", "Storybook Figures (Allusion)",
     "Characters from 'The Arabian Nights' and old chivalric tales that comforted lonely young Scrooge during his solitary school holidays."),
    (r"\bGhost\b|\bSpirit\b|\bPhantom\b|\bSpectre\b", "Supernatural Spirit",
     "One of the spectral visitors guiding Scrooge through memory, empathy, and consequence to save his soul."),
]

# Hand-crafted literary spotlight entries for iconic key sentences
SPOTLIGHT = {
    "S1-P1-S1": [
        {"q": "Why does Dickens open the entire novella with such a blunt, short sentence ('Marley was dead: to begin with')?",
         "a": "To grab the reader's attention immediately and establish an undeniable factual foundation so Marley's supernatural return later feels shocking and real."},
    ],
    "S1-P1-S2": [
        {"q": "Why does the narrator insist there is 'no doubt whatever'?",
         "a": "Dickens is playfully preparing us for a ghost story: if there were any doubt that Marley was dead, the ghost's appearance wouldn't be miraculous."},
    ],
    "S1-P2-S1": [
        {"q": "What does the idiom 'as dead as a door-nail' add to the tone of the opening?",
         "a": "It adds lively, conversational humor and shows the narrator's witty, personal storytelling voice right from the first page."},
    ],
    "S1-P5-S1": [
        {"q": "What does calling Scrooge 'a squeezing, wrenching, grasping, scraping, clutching, covetous, old sinner' imply about his daily life?",
         "a": "The rapid-fire list of seven harsh verbs shows that greed isn't just a flaw for Scrooge — it consumes every physical and moral action he takes."},
    ],
    "S1-P5-S2": [
        {"q": "What do the two similes 'hard and sharp as flint' and 'solitary as an oyster' suggest about Scrooge's inner nature?",
         "a": "'Flint' suggests coldness that resists human warmth yet hides a buried spark, while 'oyster' hints that a precious pearl (his buried goodness) might still be locked inside his hard shell."},
    ],
}

def split_clauses_for_atomic_qa(text):
    """Break a sentence into smallest atomic factual Q&As answerable directly from the sentence."""
    qa = []
    clean = text.strip()
    if not clean:
        return qa

    # 1. Dialogue detection: “quote,” said/cried/replied Speaker...
    m_dlg = re.match(r'^[\u201c"]([^\u201d"]+)[\u201d"]\s*,?\s*(said|cried|replied|asked|returned|exclaimed|observed|muttered|pursued|answered|whispered|interposed|shouted|growled)\s+([^,.!?]+)', clean, re.I)
    if m_dlg:
        quote, verb, speaker = m_dlg.group(1).strip(), m_dlg.group(2).lower(), m_dlg.group(3).strip()
        qa.append({"q": f"Who spoke in this sentence?", "a": speaker.rstrip(".;:")})
        qa.append({"q": f"What exact words did {speaker.rstrip('.;:')} say?", "a": f"\"{quote}\""})
        rest = clean[m_dlg.end():].strip(" ,;—-")
        if len(rest) > 12:
            qa.append({"q": "What extra action or detail happened as those words were spoken?", "a": rest})
        return qa

    # 2. Pure quoted line without speaker tag
    if (clean.startswith("“") or clean.startswith('"')) and (clean.endswith("”") or clean.endswith('"')):
        qa.append({"q": "What is being stated or exclaimed in this line of dialogue?", "a": clean})
        return qa

    # 3. Multi-clause sentence splitting (semicolons, colons, coordinating conjunctions)
    parts = [p.strip(" ,;:") for p in re.split(r";\s+|:\s+|\s+—\s+|\s+and\s+(?=(?:he|she|it|they|the|scrooge|marley|bob|fred|his|her|there|was|were)\b)", clean, flags=re.I) if len(p.strip()) >= 8]
    if len(parts) >= 2:
        for idx, part in enumerate(parts[:4], 1):
            if idx == 1:
                qa.append({"q": "What is the first detail or event stated in this sentence?", "a": part})
            elif idx == 2:
                qa.append({"q": "What second detail or action follows right after?", "a": part})
            elif idx == 3:
                qa.append({"q": "What additional fact is added next?", "a": part})
            else:
                qa.append({"q": "How does the sentence conclude?", "a": part})
    else:
        # Single-clause atomic decomposition: Who/What + What happened/detail
        m_sub = re.match(r"^(Scrooge|Marley|Bob Cratchit|Bob|Fred|The Ghost|The Spirit|The Phantom|The clerk|His nephew|Mrs\. Cratchit|Tiny Tim|Mr\. Fezziwig|Belle|Fan|He|She|It|They)\b\s+(.+)", clean)
        if m_sub:
            subj, pred = m_sub.group(1), m_sub.group(2).strip()
            qa.append({"q": f"Who or what is the focus of this sentence?", "a": subj})
            qa.append({"q": f"What did {subj} do, feel, or experience here?", "a": f"{subj} {pred}"})
        else:
            qa.append({"q": "What exact fact or image does this sentence state?", "a": clean})
    return qa

def build_literary_qa(tag, text):
    """Generate literary implication, metaphor, foreshadowing, and motivation questions."""
    if tag in SPOTLIGHT:
        return SPOTLIGHT[tag]
    lit = []
    t = text.lower()
    # Simile / metaphor detection
    m_sim = re.search(r"\b(as [a-z]+ as (?:a |an )?[a-z'-]+(?:\s+[a-z'-]+)?|like (?:a |an )?[a-z'-]+(?:\s+[a-z'-]+){0,2})", text, re.I)
    if m_sim:
        phrase = m_sim.group(1)
        lit.append({
            "q": f"Why does Dickens use the comparison \"{phrase}\"? What mood or deeper meaning does it create?",
            "a": f"The vivid figurative image \"{phrase}\" turns an abstract idea into something instantly visual and memorable, sharpening the emotional tone of the scene."
        })
    # Contrast / irony cue
    if re.search(r"\b(but|yet|however|though|although|instead)\b", t):
        lit.append({
            "q": "What contrast or tension does this sentence highlight, and why is it important to the character's state of mind?",
            "a": "The turning word introduces a sharp contrast between outward appearances, expectations, and deeper reality — a hallmark of Dickens' irony."
        })
    # Emotion / atmosphere / symbolism cues
    if any(k in t for k in ("cold", "frost", "fog", "dark", "gloom", "shadow", "icy", "bleak")):
        lit.append({
            "q": "How does the weather or darkness in this sentence mirror Scrooge's inner emotional condition?",
            "a": "Dickens uses pathetic fallacy — external cold, fog, and darkness symbolize Scrooge's frozen empathy and spiritual isolation."
        })
    elif any(k in t for k in ("fire", "warm", "light", "bright", "glow", "merry", "laugh", "cheerful", "bless", "christmas")):
        lit.append({
            "q": "What does the warmth, light, or joy in this sentence symbolize in contrast to Scrooge's world?",
            "a": "Warmth and light represent human connection, generosity, and moral awakening — the exact forces challenging Scrooge's isolation."
        })
    elif any(k in t for k in ("chain", "ghost", "phantom", "spectre", "spirit", "grave", "death", "bell", "warning")):
        lit.append({
            "q": "What warning or foreshadowing is implied by the supernatural imagery here?",
            "a": "The eerie detail signals that selfish choices carry inescapable moral consequences, pushing Scrooge closer to self-examination."
        })
    elif "?" in text or "!" in text:
        lit.append({
            "q": "Why does the speaker express this line with such strong emotion or questioning? What is their unspoken motive?",
            "a": "The exclamation or question reveals the speaker's immediate emotional instinct — whether defensiveness, disbelief, urgency, or heartfelt sincerity."
        })
    else:
        lit.append({
            "q": "Why did Dickens include this specific detail here? How does it move the scene or character arc forward?",
            "a": "Dickens layers concrete Victorian details to ground the story in reality and build momentum toward the scene's emotional turning point."
        })
    return lit[:2]

def find_character_notes(text):
    notes = []
    seen = set()
    for pat, name, desc in CHAR_CONTEXT:
        if name not in seen and re.search(pat, text, re.I):
            seen.add(name)
            notes.append({"name": name, "note": desc})
    return notes

study_staves = []
total_lit = 0
total_inf = 0
total_cnotes = 0

for st in book["staves"]:
    sn = st["stave"]
    items = []
    for blk in st["blocks"]:
        if blk["type"] != "paragraph":
            continue
        for s in blk["sentences"]:
            tag = s["fullTag"]
            lqa = split_clauses_for_atomic_qa(s["text"])
            iqa = build_literary_qa(tag, s["text"])
            cn  = find_character_notes(s["text"])
            total_lit += len(lqa)
            total_inf += len(iqa)
            total_cnotes += len(cn)
            items.append({
                "id": s["id"],
                "tag": tag,
                "inlineTag": s["inlineTag"],
                "p": s["stavePara"],
                "s": s["staveSent"],
                "text": s["text"],
                "literalQA": lqa,
                "literaryQA": iqa,
                "characters": cn,
            })
    study_staves.append({
        "stave": sn,
        "heading": st["heading"],
        "title": st["title"],
        "count": len(items),
        "items": items,
    })

out_json = os.path.join(PROJ, "data", "study_qa.json")
json.dump({
    "title": "A Christmas Carol — Sentence-by-Sentence Comprehension & Literary Analysis (American English)",
    "stats": {
        "sentences": sum(x["count"] for x in study_staves),
        "literalQuestions": total_lit,
        "literaryQuestions": total_inf,
        "characterNotes": total_cnotes,
    },
    "staves": study_staves,
}, open(out_json, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

print(f"Saved {out_json} ({os.path.getsize(out_json)//1024} KB)")
print(f"Sentences: {sum(x['count'] for x in study_staves)} | Literal Qs: {total_lit} | Literary Qs: {total_inf} | Char Notes: {total_cnotes}")

STUDY_HTML = r"""<!DOCTYPE html>
<html lang="en-US">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>A Christmas Carol — Sentence-by-Sentence Q&amp;A &amp; Literary Guide (American English)</title>
<style>
  :root {
    --bg: #0e1015; --surface: #151821; --card: #1b1f2b; --border: #2a3042;
    --ink: #eef0f5; --muted: #98a1b5; --gold: #e0b05c; --teal: #6cc5cf;
    --crimson: #b84444; --ok: #4cb382; --radius: 14px;
  }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: var(--bg); color: var(--ink); line-height: 1.6; }
  header { position: sticky; top: 0; z-index: 25; background: rgba(14,16,21,.95);
    backdrop-filter: blur(12px); border-bottom: 1px solid var(--border);
    padding: 12px 22px; display: flex; flex-wrap: wrap; gap: 12px; align-items: center; justify-content: space-between; }
  .brand { display: flex; align-items: center; gap: 10px; }
  .badge { background: linear-gradient(135deg, #9e2d2d, #6e1d1d); color: #fff;
    padding: 4px 10px; border-radius: 999px; font-size: 11px; font-weight: 700; letter-spacing: .06em; }
  nav a { color: var(--muted); text-decoration: none; font-size: 13px; margin-left: 12px;
    padding: 6px 10px; border-radius: 8px; }
  nav a:hover, nav a.active { color: var(--ink); background: var(--card); }
  main { max-width: 1060px; margin: 0 auto; padding: 24px 18px 80px; }
  h1 { margin: 0 0 6px; font-size: clamp(22px, 3vw, 32px); }
  .sub { color: var(--muted); margin: 0 0 18px; font-size: 14.5px; }
  .stats-row { display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 18px; }
  .stat-pill { background: var(--surface); border: 1px solid var(--border); padding: 6px 12px;
    border-radius: 999px; font-size: 12.5px; color: var(--gold); font-weight: 600; }
  .toolbar { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 18px; align-items: center; }
  .tab-btn { background: var(--surface); border: 1px solid var(--border); color: var(--muted);
    padding: 8px 14px; border-radius: 999px; font-size: 13px; cursor: pointer; }
  .tab-btn.active, .tab-btn:hover { background: var(--gold); color: #111; border-color: var(--gold); font-weight: 700; }
  .search { flex: 1; min-width: 210px; background: var(--surface); border: 1px solid var(--border);
    color: var(--ink); padding: 9px 13px; border-radius: 10px; font-size: 13.5px; }
  .toggle-btn { background: #242a3a; border: 1px solid #394158; color: var(--ink);
    padding: 8px 13px; border-radius: 10px; font-size: 12.5px; cursor: pointer; font-weight: 600; }
  .toggle-btn:hover { background: var(--teal); color: #0c1218; border-color: var(--teal); }
  .pager { display: flex; align-items: center; justify-content: space-between; margin: 14px 0; font-size: 13px; color: var(--muted); }
  .card { background: var(--card); border: 1px solid var(--border); border-radius: var(--radius);
    padding: 18px 20px; margin-bottom: 14px; }
  .card-top { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 10px; }
  .tag { font-family: ui-monospace, monospace; font-size: 12px; font-weight: 700;
    background: rgba(224,176,92,.16); color: var(--gold); padding: 3px 9px; border-radius: 999px; }
  .reader-link { font-size: 12px; color: var(--teal); text-decoration: none; border: 1px solid rgba(108,197,207,.35);
    padding: 3px 9px; border-radius: 8px; }
  .reader-link:hover { background: var(--teal); color: #0c1218; }
  .quote { font-family: Georgia, "Times New Roman", serif; font-size: 18px; line-height: 1.55;
    color: #fffbf2; margin: 0 0 14px; padding-left: 12px; border-left: 3px solid var(--gold); }
  .sec-title { font-size: 11px; font-weight: 700; letter-spacing: .08em; text-transform: uppercase;
    margin: 12px 0 6px; display: flex; align-items: center; gap: 6px; }
  .sec-title.lit { color: var(--ok); }
  .sec-title.inf { color: var(--teal); }
  .sec-title.chr { color: var(--gold); }
  .qa-item { background: #131620; border: 1px solid #262c3d; border-radius: 10px; padding: 10px 12px; margin-bottom: 7px; }
  .q-line { font-size: 14px; font-weight: 600; color: #eceff6; margin: 0; }
  .a-line { font-size: 13.5px; color: #b9e6d0; margin: 6px 0 0; padding-top: 6px; border-top: 1px dashed #2b3347; display: none; }
  .a-line.show { display: block; }
  .ans-btn { margin-top: 6px; background: transparent; border: 1px solid #39425a; color: var(--muted);
    font-size: 11.5px; padding: 3px 8px; border-radius: 6px; cursor: pointer; }
  .ans-btn:hover { color: var(--ink); border-color: var(--gold); }
  .char-box { background: rgba(224,176,92,.08); border: 1px solid rgba(224,176,92,.28);
    border-radius: 9px; padding: 8px 11px; margin-bottom: 6px; font-size: 13px; color: #e8dec8; }
  .char-box strong { color: var(--gold); }
</style>
</head>
<body>
<header>
  <div class="brand">
    <span class="badge">AMERICAN ENGLISH STUDY</span>
    <strong>A Christmas Carol — Sentence Q&amp;A &amp; Literary Guide</strong>
  </div>
  <nav>
    <a href="../index.html">← Web Reader</a>
    <a href="../characters/index.html">Characters (26)</a>
    <a href="../locations/index.html">Locations (20)</a>
    <a href="index.html" class="active">Study Q&amp;A (1,753)</a>
  </nav>
</header>
<main>
  <h1>Sentence-by-Sentence Comprehension &amp; Literary Analysis</h1>
  <p class="sub">Every single sentence of <em>A Christmas Carol</em> (1843) with identical numbering (<code>S#-P#-S#</code>), broken into atomic literal questions (answerable directly from the text), deeper literary &amp; metaphor questions, and contextual character notes in American English.</p>

  <div class="stats-row" id="statsRow">Loading 1,753 sentences…</div>

  <div class="toolbar">
    <button class="tab-btn active" data-stave="1">Stave I</button>
    <button class="tab-btn" data-stave="2">Stave II</button>
    <button class="tab-btn" data-stave="3">Stave III</button>
    <button class="tab-btn" data-stave="4">Stave IV</button>
    <button class="tab-btn" data-stave="5">Stave V</button>
    <input class="search" id="searchInput" placeholder="Filter by tag (e.g. S1-P1-S1, P12) or keyword (e.g. door-nail, Marley)..." />
    <button class="toggle-btn" id="toggleAllBtn">👁 Show All Answers</button>
  </div>

  <div class="pager">
    <span id="pageInfo"></span>
    <div style="display:flex;gap:8px">
      <button class="toggle-btn" id="prevBtn">← Prev 25</button>
      <button class="toggle-btn" id="nextBtn">Next 25 →</button>
    </div>
  </div>

  <div id="list"></div>

  <div class="pager">
    <span id="pageInfoBot"></span>
    <div style="display:flex;gap:8px">
      <button class="toggle-btn" id="prevBtn2">← Prev 25</button>
      <button class="toggle-btn" id="nextBtn2">Next 25 →</button>
    </div>
  </div>
</main>
<script>
let DATA = null, activeStave = 1, page = 0, showAll = false;
const PER_PAGE = 25;

async function init() {
  const res = await fetch("../data/study_qa.json");
  DATA = await res.json();
  const s = DATA.stats;
  document.getElementById("statsRow").innerHTML = `
    <span class="stat-pill">📖 ${s.sentences.toLocaleString()} Sentences (100%)</span>
    <span class="stat-pill">✅ ${s.literalQuestions.toLocaleString()} Atomic Literal Questions</span>
    <span class="stat-pill">💡 ${s.literaryQuestions.toLocaleString()} Literary &amp; Metaphor Questions</span>
    <span class="stat-pill">🎭 ${s.characterNotes.toLocaleString()} Character Context Notes</span>
  `;
  render();
}

function getFiltered() {
  const st = DATA.staves.find(x => x.stave === activeStave);
  const q = document.getElementById("searchInput").value.trim().toLowerCase();
  if (!q) return st.items;
  return st.items.filter(it =>
    it.tag.toLowerCase().includes(q) ||
    it.inlineTag.toLowerCase().includes(q) ||
    it.text.toLowerCase().includes(q) ||
    it.characters.some(c => c.name.toLowerCase().includes(q))
  );
}

function render() {
  if (!DATA) return;
  const items = getFiltered();
  const maxPage = Math.max(0, Math.ceil(items.length / PER_PAGE) - 1);
  if (page > maxPage) page = maxPage;
  const slice = items.slice(page * PER_PAGE, (page + 1) * PER_PAGE);
  const info = `Showing ${items.length ? page*PER_PAGE + 1 : 0}–${Math.min(items.length, (page+1)*PER_PAGE)} of ${items.length} sentences (Stave ${activeStave})`;
  document.getElementById("pageInfo").textContent = info;
  document.getElementById("pageInfoBot").textContent = info;

  document.getElementById("list").innerHTML = slice.map(it => {
    const readerUrl = `../index.html?stave=${activeStave}&p=${it.p}&s=${it.s}`;
    const litHtml = it.literalQA.map(q => `
      <div class="qa-item">
        <p class="q-line">Q: ${q.q}</p>
        <p class="a-line ${showAll ? "show" : ""}"><strong>Model Answer:</strong> ${q.a}</p>
        <button class="ans-btn" onclick="this.previousElementSibling.classList.toggle('show')">${showAll ? "Toggle Answer" : "Show Answer"}</button>
      </div>`).join("");
    const infHtml = it.literaryQA.map(q => `
      <div class="qa-item">
        <p class="q-line">💡 ${q.q}</p>
        <p class="a-line ${showAll ? "show" : ""}"><strong>Literary Insight:</strong> ${q.a}</p>
        <button class="ans-btn" onclick="this.previousElementSibling.classList.toggle('show')">${showAll ? "Toggle Insight" : "Show Insight"}</button>
      </div>`).join("");
    const chrHtml = it.characters.length ? `
      <div class="sec-title chr">🎭 Characters &amp; Allusions in This Sentence</div>
      ${it.characters.map(c => `<div class="char-box"><strong>${c.name}:</strong> ${c.note}</div>`).join("")}` : "";
    return `<article class="card">
      <div class="card-top">
        <span class="tag">${it.tag}</span>
        <a class="reader-link" href="${readerUrl}">▶ Open in Karaoke Reader</a>
      </div>
      <p class="quote">${it.text}</p>
      <div class="sec-title lit">✅ Atomic Comprehension Check (Answerable Directly from Text)</div>
      ${litHtml}
      <div class="sec-title inf">💡 Literary Implication, Metaphor &amp; Inference</div>
      ${infHtml}
      ${chrHtml}
    </article>`;
  }).join("");
}

document.querySelectorAll(".tab-btn").forEach(btn => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    activeStave = Number(btn.dataset.stave);
    page = 0;
    render();
  });
});
document.getElementById("searchInput").addEventListener("input", () => { page = 0; render(); });
document.getElementById("toggleAllBtn").addEventListener("click", e => {
  showAll = !showAll;
  e.target.textContent = showAll ? "🙈 Hide All Answers" : "👁 Show All Answers";
  render();
});
const prev = () => { if (page > 0) { page--; render(); window.scrollTo({top:0, behavior:"smooth"}); } };
const next = () => { page++; render(); window.scrollTo({top:0, behavior:"smooth"}); };
document.getElementById("prevBtn").onclick = prev;
document.getElementById("prevBtn2").onclick = prev;
document.getElementById("nextBtn").onclick = next;
document.getElementById("nextBtn2").onclick = next;
init();
</script>
</body>
</html>
"""

with open(os.path.join(STUDY_DIR, "index.html"), "w", encoding="utf-8") as f:
    f.write(STUDY_HTML)
print("Generated study/index.html:", len(STUDY_HTML)//1024, "KB")
