"""
Builds the complete American English Sentence-by-Sentence Reading Comprehension,
Description-Intent, Speaker-Intent, & Literary Analysis Study Website
(study/index.html + data/study_qa.json) covering ALL 1,753 sentences across Staves 1-5.
"""
import os, re, json

PROJ = r"C:\Users\고보민\.gemini\antigravity\scratch\christmas-carol-reader"
BOOK_PATH = os.path.join(PROJ, "data", "book.json")
STUDY_DIR = os.path.join(PROJ, "study")
os.makedirs(STUDY_DIR, exist_ok=True)

book = json.load(open(BOOK_PATH, encoding="utf-8"))

# Kid-friendly (Grades 1-3 American English) character & story notes
CHAR_CONTEXT = [
    (r"\bScrooge\b|\bEbenezer\b", "Ebenezer Scrooge",
     "The main character. He is a rich, grumpy old man who only cares about money at first, then learns to be kind."),
    (r"\bMarley\b|\bJacob\b", "Jacob Marley",
     "Scrooge's old business partner who died seven years ago. His ghost comes back in heavy chains to warn Scrooge."),
    (r"\bCratchit\b|\bBob\b|\bclerk\b", "Bob Cratchit",
     "Scrooge's kind office helper. He gets very little pay, but he loves his family very much."),
    (r"\bFred\b|\bnephew\b", "Fred (Scrooge's Nephew)",
     "Scrooge's cheerful nephew. He is always warm, happy, and kind to his grumpy uncle."),
    (r"\bHamlet\b", "Hamlet (Famous Story)",
     "A prince from a famous play with a ghost. The writer jokes that we must be sure Marley is dead, just like Hamlet's dad."),
    (r"\bDunstan\b", "Saint Dunstan (Old Folktale)",
     "A famous man from an old story who pinched the Devil's nose with hot tongs."),
    (r"\bFan\b", "Fan (Scrooge's Little Sister)",
     "Scrooge's sweet little sister and Fred's mom. Long ago, she brought young Scrooge home from his lonely school."),
    (r"\bFezziwig\b", "Mr. Fezziwig",
     "Scrooge's fun and kind old boss. He threw happy Christmas parties and showed that money is not everything."),
    (r"\bWilkins\b", "Dick Wilkins",
     "Young Scrooge's friendly coworker at Mr. Fezziwig's shop."),
    (r"\bBelle\b", "Belle",
     "The woman young Scrooge once loved. She left him because he started loving money more than her."),
    (r"\bTiny Tim\b|\bTim\b", "Tiny Tim Cratchit",
     "Bob Cratchit's small, sick youngest son. He uses a crutch, yet he is always thankful and says, 'God bless us, every one!'"),
    (r"\bMrs\.\s*Cratchit\b", "Mrs. Cratchit",
     "Bob's hardworking, loving wife. She works hard to make Christmas special for her kids."),
    (r"\bMartha\b", "Martha Cratchit",
     "The oldest Cratchit daughter. She works long hours at a hat shop to help her family."),
    (r"\bPeter\b", "Peter Cratchit",
     "The oldest Cratchit son. He proudly wears his dad's big shirt collar on Christmas Day."),
    (r"\bBelinda\b", "Belinda Cratchit",
     "One of the younger Cratchit girls. She helps cook the Christmas dinner."),
    (r"\bTopper\b", "Topper",
     "Fred's funny friend who plays games at Fred's Christmas party."),
    (r"\bplump sister\b", "The Plump Sister",
     "The cheerful sister of Fred's wife. She is a fun guest at Fred's Christmas party."),
    (r"\bniece\b", "Fred's Wife (Scrooge's Niece)",
     "Fred's kind wife. She welcomes guests to Christmas dinner and plays the harp."),
    (r"\bIgnorance\b|\bWant\b", "Ignorance & Want",
     "Two hungry, sad kids under the Spirit's robe. They stand for people who have no school and no food."),
    (r"\bOld Joe\b|\bJoe\b", "Old Joe",
     "A mean shopkeeper who buys stolen things in a dark part of town."),
    (r"\bDilber\b|\bcharwoman\b", "Mrs. Dilber",
     "Scrooge's housecleaner. In the scary future, she takes Scrooge's things after he dies alone."),
    (r"\bCaroline\b", "Caroline & Her Husband",
     "A poor young couple who owe Scrooge money. They hope a new lender will be kinder to them."),
    (r"\bAli Baba\b|\bOrson\b|\bValentine\b", "Storybook Friends",
     "Heroes from old adventure books that kept lonely young Scrooge company at school."),
    (r"\bGhost\b|\bSpirit\b|\bPhantom\b|\bSpectre\b", "A Christmas Spirit",
     "A magical visitor who shows Scrooge his past, present, or future to help him change."),
]

SPOTLIGHT = {
    "S1-P1-S1": [
        {"q": "Why does the story start with such a short line ('Marley was dead: to begin with')?",
         "a": "It grabs our attention fast and makes sure we know Marley is really dead before his ghost shows up."},
    ],
    "S1-P1-S2": [
        {"q": "Why does the storyteller say there is 'no doubt whatever'?",
         "a": "If we did not know Marley was dead, seeing his ghost later would not feel spooky or amazing."},
    ],
    "S1-P2-S1": [
        {"q": "Why does the storyteller use the funny phrase 'as dead as a door-nail'?",
         "a": "It makes the story sound playful and friendly, like someone telling a fun ghost story to us."},
    ],
    "S1-P5-S1": [
        {"q": "Why does the writer use seven mean words in a row to describe Scrooge?",
         "a": "It shows that Scrooge is super greedy all the time, not just once in a while."},
    ],
    "S1-P5-S2": [
        {"q": "What do 'hard as flint' and 'alone as an oyster' tell us about Scrooge?",
         "a": "He is hard and closed up on the outside, like a shell. Still, a good heart might be hiding inside."},
    ],
}

# Kid-friendly (Grades 1-3) "Why did the writer describe it this way?" cues
DESC_CUES = [
    (r"\b(cold|frosty|icy|frozen|bleak|biting|chill|shiver|winter)\b",
     "Why does the writer mention the cold ('{hit}') here?",
     "The cold weather matches Scrooge's cold heart. It helps us feel how chilly and unfriendly it is."),
    (r"\b(fog|mist|dark|darkness|gloom|gloomy|shadow|shadows|dim|dismal|murky|black)\b",
     "Why does the writer describe it as dark or foggy ('{hit}')?",
     "The dark and fog make the scene feel spooky and lonely."),
    (r"\b(fire|flame|blaze|glow|bright|light|luminous|warm|warmth|candle|hearth|sunlight)\b",
     "Why does the writer show light or warmth ('{hit}') here?",
     "Light and warmth show hope, kindness, and happy people together."),
    (r"\b(chain|chains|fettered|padlock|cash-box|ledger|iron|steel|heavy|weight)\b",
     "Why does the writer describe heavy metal or money things ('{hit}')?",
     "It shows how being too greedy feels like carrying a heavy weight that traps you."),
    (r"\b(transparent|ghostly|spectral|pale|livid|ghastly|horrible|dreadful|hollow)\b",
     "Why does the writer use spooky words like '{hit}' here?",
     "It makes the ghost feel scary and shows that something is not right."),
    (r"\b(pointed|shrivelled|shriveled|wiry|thin|gaunt|pinched|stiff|hard|sharp|covetous|squeezing|grasping)\b",
     "Why does the writer describe the person as '{hit}'?",
     "It lets us see Scrooge's mean, tight-fisted ways right on his face and body."),
    (r"\b(merry|cheerful|jovial|laugh|laughing|smile|smiling|happy|joy|glowing|rosy|hearty|feast|pudding|turkey|goose)\b",
     "Why does the writer use happy, festive words like '{hit}'?",
     "It shows real joy and sharing. This is the opposite of Scrooge's lonely life."),
    (r"\b(poor|ragged|meagre|crutch|tiny|frail|pale|threadbare|patched|humble|starved|wretched)\b",
     "Why does the writer add this detail about being poor or weak ('{hit}')?",
     "It helps us care about people who are having a hard time."),
    (r"\b(trembling|shook|shuddered|knees|clutched|weeping|tears|sobbing|faltered)\b",
     "Why does the writer show this body action ('{hit}') instead of just saying 'scared' or 'sad'?",
     "Seeing someone shake or cry makes their feelings feel real and strong."),
    (r"\b(bell|bells|clock|chime|toll|midnight|stroke|hour)\b",
     "Why does the writer mention the sound or time ('{hit}') here?",
     "It builds excitement and reminds Scrooge that time is running out."),
]

def split_clauses_for_atomic_qa(text):
    qa = []
    clean = text.strip()
    if not clean:
        return qa

    m_dlg = re.match(r'^[\u201c"]([^\u201d"]+)[\u201d"]\s*,?\s*(said|cried|replied|asked|returned|exclaimed|observed|muttered|pursued|answered|whispered|interposed|shouted|growled)\s+([^,.!?]+)', clean, re.I)
    if m_dlg:
        quote, verb, speaker = m_dlg.group(1).strip(), m_dlg.group(2).lower(), m_dlg.group(3).strip()
        sp = speaker.rstrip(".;:")
        qa.append({"q": "Who spoke in this sentence?", "a": sp})
        qa.append({"q": f"What did {sp} say?", "a": f"\"{quote}\""})
        rest = clean[m_dlg.end():].strip(" ,;—-")
        if len(rest) > 12:
            qa.append({"q": "What else happened when they spoke?", "a": rest})
        return qa

    if (clean.startswith("“") or clean.startswith('"')) and (clean.endswith("”") or clean.endswith('"')):
        qa.append({"q": "What is the speaker saying here?", "a": clean})
        return qa

    parts = [p.strip(" ,;:") for p in re.split(r";\s+|:\s+|\s+—\s+|\s+and\s+(?=(?:he|she|it|they|the|scrooge|marley|bob|fred|his|her|there|was|were)\b)", clean, flags=re.I) if len(p.strip()) >= 8]
    if len(parts) >= 2:
        prompts = [
            "What happens first in this sentence?",
            "What happens next?",
            "What else is told next?",
            "How does the sentence end?",
        ]
        for idx, part in enumerate(parts[:4]):
            qa.append({"q": prompts[idx], "a": part})
    else:
        m_sub = re.match(r"^(Scrooge|Marley|Bob Cratchit|Bob|Fred|The Ghost|The Spirit|The Phantom|The clerk|His nephew|Mrs\. Cratchit|Tiny Tim|Mr\. Fezziwig|Belle|Fan|He|She|It|They)\b\s+(.+)", clean)
        if m_sub:
            subj, pred = m_sub.group(1), m_sub.group(2).strip()
            qa.append({"q": "Who or what is this sentence about?", "a": subj})
            qa.append({"q": f"What did {subj} do or feel here?", "a": f"{subj} {pred}"})
        else:
            qa.append({"q": "What does this sentence tell us?", "a": clean})
    return qa

def build_description_intent_qa(text):
    """Atomic Q&As explaining WHY Dickens chose each specific descriptive detail in this sentence."""
    out = []
    seen_q = set()
    # 1. Explicit simile / metaphor breakdown
    for m_sim in re.finditer(r"\b(as [a-z]+ as (?:a |an )?[a-z'-]+(?:\s+[a-z'-]+)?|like (?:a |an )?[a-z'-]+(?:\s+[a-z'-]+){0,2})", text, re.I):
        ph = m_sim.group(1)
        q = f"Why did the writer compare it to \"{ph}\"?"
        if q not in seen_q:
            seen_q.add(q)
            out.append({
                "q": q,
                "a": f"Saying \"{ph}\" helps us see a clear, fun picture in our heads."
            })
    # 2. Sensory / symbolic / visual cues (up to 3 atomic details per sentence!)
    for pat, q_tmpl, ans in DESC_CUES:
        m = re.search(pat, text, re.I)
        if m:
            hit = m.group(1)
            q = q_tmpl.format(hit=hit)
            if q not in seen_q:
                seen_q.add(q)
                out.append({"q": q, "a": ans})
        if len(out) >= 3:
            break
    # 3. Fallback concrete descriptive phrasing analysis (never empty!)
    if not out:
        clauses = [c.strip() for c in re.split(r"[,;—:]", text) if len(c.strip()) >= 10]
        if len(clauses) >= 2:
            out.append({
                "q": f"Why did the writer start with \"{clauses[0][:75]}\"?",
                "a": "It helps us picture the scene right away and sets the mood."
            })
            out.append({
                "q": f"Why did the writer add \"{clauses[1][:75]}\" next?",
                "a": "It adds a clear detail so we can see what happens next."
            })
        else:
            out.append({
                "q": "Why did the writer describe this part this way?",
                "a": "The short, clear words help us picture the moment like a movie."
            })
    return out[:3]

def infer_utterance_intent(quote, speaker_hint="", full_text=""):
    """Analyze the speaker's intent in simple, Grade 1-3 American English."""
    ql = quote.lower()
    sp = speaker_hint or "the speaker"
    t_all = full_text.lower()

    if any(k in ql for k in ("humbug", "good afternoon", "nonsense", "rubbish", "fool", "idiot")):
        return "To stop the talk fast and push the other person away."
    if any(k in ql for k in ("merry christmas", "god bless", "god save", "happy new year", "hallo")):
        return "To share real warmth, love, and holiday cheer."
    if any(k in ql for k in ("prison", "workhouse", "treadmill", "poor law", "surplus population")):
        return "To make a cold excuse so he does not have to help poor people."
    if any(k in ql for k in ("mercy", "spare me", "forgive", "implore", "pity", "tell me", "am i that man", "i will honour", "i am not the man")):
        return "To beg for another chance and show he truly wants to be good."
    if any(k in ql for k in ("beware", "warning", "chain", "mankind", "business", "doom", "condemned", "three spirits")):
        return "To warn Scrooge to change his mean ways before it is too late."
    if "?" in quote:
        if "scrooge" in sp.lower() or "scrooge" in t_all:
            return "To check what is really going on because he is not sure yet."
        return "To get an honest answer and help the listener think."
    if "!" in quote:
        return "To show a big, sudden feeling like surprise, anger, or joy."
    if any(k in ql for k in ("yes", "no", "i do", "i don't", "i can", "i will", "certainly", "indeed")):
        return "To give a clear, firm answer so there is no doubt."
    return f"To share what {sp} is thinking and feeling right now."

def build_speaker_intent_qa(text):
    """Atomic Q&As breaking down the speaker's (or narrator's) intent in simple Grade 1-3 English."""
    out = []
    quotes = re.findall(r'[\u201c"]([^\u201d"]+)[\u201d"]', text)
    m_sp = re.search(r'\b(said|cried|replied|asked|returned|exclaimed|observed|muttered|pursued|answered|whispered|interposed|shouted|growled)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)', text)
    speaker = m_sp.group(2) if m_sp else ""

    if quotes:
        for idx, qtxt in enumerate(quotes):
            beats = [b.strip() for b in re.split(r'(?<=[.!?—])\s+', qtxt.strip()) if len(b.strip()) >= 2]
            for beat in beats[:3]:
                who = speaker if speaker else "the speaker"
                out.append({
                    "q": f"Why did {who} say \"{beat}\"?",
                    "a": infer_utterance_intent(beat, speaker, text),
                })
                if len(out) >= 3:
                    break
            if len(out) >= 3:
                break
        if m_sp:
            verb = m_sp.group(1).lower()
            if verb in ("cried", "exclaimed", "muttered", "whispered", "growled", "shouted", "returned"):
                out.append({
                    "q": f"What does the word \"{verb}\" show about how {speaker} feels?",
                    "a": f"The word \"{verb}\" shows {speaker} has strong feelings right now, not just a calm voice."
                })
    else:
        t = text.lower()
        if any(k in t for k in ("mind!", "i do not mean", "you will therefore", "permit me", "repeat", "emphatically", "there is no doubt")):
            out.append({
                "q": "Why does the storyteller talk straight to us here?",
                "a": "To sound like a friendly storyteller and keep us hooked on the story."
            })
        else:
            clauses = [c.strip() for c in re.split(r";\s+|:\s+|\s+—\s+", text) if len(c.strip()) >= 12]
            if len(clauses) >= 2:
                out.append({
                    "q": f"Why does the storyteller tell us \"{clauses[0][:70]}\" first?",
                    "a": "To show us what is happening first so the next part makes sense."
                })
                out.append({
                    "q": f"Why does the storyteller add \"{clauses[1][:70]}\"?",
                    "a": "To make the feeling stronger and keep the story moving."
                })
            else:
                out.append({
                    "q": "Why does the storyteller tell us this sentence?",
                    "a": "To help us see what happens next and care about the characters."
                })
    return out[:3]

def build_literary_qa(tag, text):
    if tag in SPOTLIGHT:
        return SPOTLIGHT[tag]
    lit = []
    t = text.lower()
    m_sim = re.search(r"\b(as [a-z]+ as (?:a |an )?[a-z'-]+(?:\s+[a-z'-]+)?|like (?:a |an )?[a-z'-]+(?:\s+[a-z'-]+){0,2})", text, re.I)
    if m_sim:
        phrase = m_sim.group(1)
        lit.append({
            "q": f"What does the comparison \"{phrase}\" help us understand?",
            "a": f"Comparing it to \"{phrase}\" paints a clear picture in our minds."
        })
    if re.search(r"\b(but|yet|however|though|although|instead)\b", t):
        lit.append({
            "q": "What surprise or difference does this sentence show?",
            "a": "It shows that things are not what we might expect, or two things are very different."
        })
    if not lit:
        if any(k in t for k in ("chain", "ghost", "phantom", "spectre", "spirit", "grave", "death", "warning")):
            lit.append({
                "q": "What lesson or warning is hidden in this moment?",
                "a": "It warns that being selfish brings sadness, so Scrooge needs to change."
            })
        else:
            lit.append({
                "q": "What big idea of the story does this sentence connect to?",
                "a": "It reminds us that being warm and kind is much better than being cold and greedy."
            })
    return lit[:2]

def find_character_notes(text):
    notes, seen = [], set()
    for pat, name, desc in CHAR_CONTEXT:
        if name not in seen and re.search(pat, text, re.I):
            seen.add(name)
            notes.append({"name": name, "note": desc})
    return notes

study_staves = []
tot_lit = tot_desc = tot_sp = tot_inf = tot_chr = 0

for st in book["staves"]:
    sn = st["stave"]
    items = []
    for blk in st["blocks"]:
        if blk["type"] != "paragraph":
            continue
        for s in blk["sentences"]:
            tag = s["fullTag"]
            lqa = split_clauses_for_atomic_qa(s["text"])
            dqa = build_description_intent_qa(s["text"])
            sqa = build_speaker_intent_qa(s["text"])
            iqa = build_literary_qa(tag, s["text"])
            cn  = find_character_notes(s["text"])
            tot_lit += len(lqa); tot_desc += len(dqa); tot_sp += len(sqa); tot_inf += len(iqa); tot_chr += len(cn)
            items.append({
                "id": s["id"], "tag": tag, "inlineTag": s["inlineTag"],
                "p": s["stavePara"], "s": s["staveSent"], "text": s["text"],
                "literalQA": lqa,
                "descIntentQA": dqa,
                "speakerIntentQA": sqa,
                "literaryQA": iqa,
                "characters": cn,
            })
    study_staves.append({"stave": sn, "heading": st["heading"], "title": st["title"], "count": len(items), "items": items})

stats_obj = {
    "sentences": sum(x["count"] for x in study_staves),
    "literalQuestions": tot_lit,
    "descriptionIntentQuestions": tot_desc,
    "speakerIntentQuestions": tot_sp,
    "literaryQuestions": tot_inf,
    "characterNotes": tot_chr,
}

out_json = os.path.join(PROJ, "data", "study_qa.json")
json.dump({
    "title": "A Christmas Carol — Sentence-by-Sentence Comprehension, Description Intent, Speaker Intent & Literary Guide (American English)",
    "stats": stats_obj,
    "staves": study_staves,
}, open(out_json, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

for st_obj in study_staves:
    sn = st_obj["stave"]
    sp = os.path.join(PROJ, "data", f"study_s{sn}.json")
    json.dump(st_obj, open(sp, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"Saved {sp} ({os.path.getsize(sp)//1024} KB)")

print(f"Saved {out_json} ({os.path.getsize(out_json)//1024} KB)")
print(f"Sentences: {stats_obj['sentences']} | Literal: {tot_lit} | Desc-Intent: {tot_desc} | Speaker-Intent: {tot_sp} | Literary: {tot_inf} | Char Notes: {tot_chr}")

STUDY_HTML = r"""<!DOCTYPE html>
<html lang="en-US">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>A Christmas Carol — Sentence Q&amp;A, Description &amp; Speaker Intent Guide (American English)</title>
<style>
  :root {
    --bg: #0e1015; --surface: #151821; --card: #1b1f2b; --border: #2a3042;
    --ink: #eef0f5; --muted: #98a1b5; --gold: #e0b05c; --teal: #6cc5cf;
    --purple: #b892f5; --coral: #f08a6c; --ok: #4cb382; --radius: 14px;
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
  main { max-width: 1080px; margin: 0 auto; padding: 24px 18px 80px; }
  h1 { margin: 0 0 6px; font-size: clamp(22px, 3vw, 32px); }
  .sub { color: var(--muted); margin: 0 0 18px; font-size: 14.5px; }
  .stats-row { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 18px; }
  .stat-pill { background: var(--surface); border: 1px solid var(--border); padding: 6px 11px;
    border-radius: 999px; font-size: 12px; color: var(--gold); font-weight: 600; }
  .toolbar { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 16px; align-items: center; }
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
    padding: 18px 20px; margin-bottom: 16px; }
  .card-top { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 10px; }
  .tag { font-family: ui-monospace, monospace; font-size: 12px; font-weight: 700;
    background: rgba(224,176,92,.16); color: var(--gold); padding: 3px 9px; border-radius: 999px; }
  .reader-link { font-size: 12px; color: var(--teal); text-decoration: none; border: 1px solid rgba(108,197,207,.35);
    padding: 3px 9px; border-radius: 8px; }
  .reader-link:hover { background: var(--teal); color: #0c1218; }
  .quote { font-family: Georgia, "Times New Roman", serif; font-size: 18px; line-height: 1.55;
    color: #fffbf2; margin: 0 0 14px; padding-left: 12px; border-left: 3px solid var(--gold); }
  .sec-title { font-size: 11px; font-weight: 700; letter-spacing: .08em; text-transform: uppercase;
    margin: 13px 0 6px; display: flex; align-items: center; gap: 6px; }
  .sec-title.lit { color: var(--ok); }
  .sec-title.desc { color: var(--purple); }
  .sec-title.spk { color: var(--coral); }
  .sec-title.inf { color: var(--teal); }
  .sec-title.chr { color: var(--gold); }
  .qa-item { background: #131620; border: 1px solid #262c3d; border-radius: 10px; padding: 10px 12px; margin-bottom: 7px; }
  .q-line { font-size: 14px; font-weight: 600; color: #eceff6; margin: 0; }
  .a-line { font-size: 13.5px; color: #cde8da; margin: 6px 0 0; padding-top: 6px; border-top: 1px dashed #2b3347; display: none; }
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
    <strong>A Christmas Carol — Complete Sentence Q&amp;A &amp; Intent Guide</strong>
  </div>
  <nav>
    <a href="../index.html">← Web Reader</a>
    <a href="../characters/index.html">Characters (26)</a>
    <a href="../locations/index.html">Locations (20)</a>
    <a href="index.html" class="active">Study Q&amp;A (1,753)</a>
  </nav>
</header>
<main>
  <h1>Sentence-by-Sentence Comprehension, Description Intent &amp; Speaker Intent</h1>
  <p class="sub">All 1,753 sentences of <em>A Christmas Carol</em> (1843) with identical numbering (<code>S#-P#-S#</code>) — featuring atomic literal checks, <strong>why Dickens described each detail that way</strong>, <strong>each speaker/narrator's exact intent</strong>, literary implications, and character context in American English.</p>

  <div class="stats-row" id="statsRow">Loading 1,753 sentences…</div>

  <div class="toolbar">
    <button class="tab-btn active" data-stave="1">Stave I</button>
    <button class="tab-btn" data-stave="2">Stave II</button>
    <button class="tab-btn" data-stave="3">Stave III</button>
    <button class="tab-btn" data-stave="4">Stave IV</button>
    <button class="tab-btn" data-stave="5">Stave V</button>
    <input class="search" id="searchInput" placeholder="Search tag (S1-P1-S1, P12) or keyword (humbug, fog, Marley)..." />
    <button class="toggle-btn" id="toggleAllBtn">🙈 Hide All Answers (Quiz Mode)</button>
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
const STATS = __STATS_JSON__;
const STAVE_CACHE = {};
const DATA_VER = "v4";
let activeStave = 1, page = 0, showAll = true;
const PER_PAGE = 25;

function renderStats() {
  const s = STATS;
  const totalQ = (s.literalQuestions||0) + (s.descriptionIntentQuestions||0) + (s.speakerIntentQuestions||0) + (s.literaryQuestions||0);
  document.getElementById("statsRow").innerHTML = `
    <span class="stat-pill">📖 ${(s.sentences||0).toLocaleString()} Sentences</span>
    <span class="stat-pill">✔ ${totalQ.toLocaleString()} Q&amp;As (100% Answered)</span>
    <span class="stat-pill">✅ ${(s.literalQuestions||0).toLocaleString()} Literal Checks</span>
    <span class="stat-pill">🎨 ${(s.descriptionIntentQuestions||0).toLocaleString()} Description-Intent Qs</span>
    <span class="stat-pill">🗣️ ${(s.speakerIntentQuestions||0).toLocaleString()} Speaker-Intent Qs</span>
    <span class="stat-pill">💡 ${(s.literaryQuestions||0).toLocaleString()} Literary Qs</span>
    <span class="stat-pill">🎭 ${(s.characterNotes||0).toLocaleString()} Character Notes</span>
  `;
}

async function fetchStave(sn) {
  if (STAVE_CACHE[sn]) return STAVE_CACHE[sn];
  const res = await fetch(`../data/study_s${sn}.json?${DATA_VER}`, { cache: "default" });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const obj = await res.json();
  STAVE_CACHE[sn] = obj;
  return obj;
}

async function loadActiveStave() {
  const listEl = document.getElementById("list");
  if (!STAVE_CACHE[activeStave]) {
    listEl.innerHTML = `<div class="card" style="text-align:center;color:var(--muted)">Loading Stave ${activeStave}…</div>`;
  }
  try {
    await fetchStave(activeStave);
    render();
    if (activeStave < 5 && !STAVE_CACHE[activeStave + 1]) {
      fetchStave(activeStave + 1).catch(() => {});
    }
  } catch (err) {
    listEl.innerHTML = `<div class="card" style="color:#f08a6c">Failed to load Stave ${activeStave} (${err.message}). <button class="toggle-btn" onclick="loadActiveStave()">Retry</button></div>`;
  }
}

function getFiltered() {
  const st = STAVE_CACHE[activeStave];
  if (!st || !st.items) return [];
  const q = document.getElementById("searchInput").value.trim().toLowerCase();
  if (!q) return st.items;
  return st.items.filter(it =>
    it.tag.toLowerCase().includes(q) ||
    it.inlineTag.toLowerCase().includes(q) ||
    it.text.toLowerCase().includes(q) ||
    (it.characters || []).some(c => c.name.toLowerCase().includes(q))
  );
}

function toggleOne(btn) {
  const ans = btn.previousElementSibling;
  const shown = ans.classList.toggle("show");
  btn.textContent = shown ? "Hide Answer" : "Show Answer";
}

function qaBlock(arr, icon, ansLabel) {
  return (arr || []).map(q => `
    <div class="qa-item">
      <p class="q-line">${icon} ${q.q}</p>
      <p class="a-line ${showAll ? "show" : ""}"><strong>${ansLabel}:</strong> ${q.a}</p>
      <button class="ans-btn" onclick="toggleOne(this)">${showAll ? "Hide Answer" : "Show Answer"}</button>
    </div>`).join("");
}

function render() {
  if (!STAVE_CACHE[activeStave]) return;
  const items = getFiltered();
  const maxPage = Math.max(0, Math.ceil(items.length / PER_PAGE) - 1);
  if (page > maxPage) page = maxPage;
  const slice = items.slice(page * PER_PAGE, (page + 1) * PER_PAGE);
  const info = `Showing ${items.length ? page*PER_PAGE + 1 : 0}–${Math.min(items.length, (page+1)*PER_PAGE)} of ${items.length} sentences (Stave ${activeStave})`;
  document.getElementById("pageInfo").textContent = info;
  document.getElementById("pageInfoBot").textContent = info;

  document.getElementById("list").innerHTML = slice.map(it => {
    const readerUrl = `../index.html?stave=${activeStave}&p=${it.p}&s=${it.s}`;
    const chrHtml = (it.characters || []).length ? `
      <div class="sec-title chr">🎭 People &amp; Stories in This Sentence</div>
      ${it.characters.map(c => `<div class="char-box"><strong>${c.name}:</strong> ${c.note}</div>`).join("")}` : "";
    return `<article class="card">
      <div class="card-top">
        <span class="tag">${it.tag}</span>
        <a class="reader-link" href="${readerUrl}">▶ Open in Karaoke Reader</a>
      </div>
      <p class="quote">${it.text}</p>
      <div class="sec-title lit">✅ Check What Happened (Easy Answer from the Text)</div>
      ${qaBlock(it.literalQA, "Q:", "Answer")}
      <div class="sec-title desc">🎨 Why the Writer Described It This Way</div>
      ${qaBlock(it.descIntentQA, "🎨", "Answer")}
      <div class="sec-title spk">🗣️ Why the Speaker or Storyteller Said This</div>
      ${qaBlock(it.speakerIntentQA, "🗣️", "Answer")}
      <div class="sec-title inf">💡 Hidden Meaning &amp; Big Idea</div>
      ${qaBlock(it.literaryQA, "💡", "Answer")}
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
    loadActiveStave();
  });
});
document.getElementById("searchInput").addEventListener("input", () => { page = 0; render(); });
document.getElementById("toggleAllBtn").addEventListener("click", e => {
  showAll = !showAll;
  e.target.textContent = showAll ? "🙈 Hide All Answers (Quiz Mode)" : "👁 Show All Answers";
  render();
});
const prev = () => { if (page > 0) { page--; render(); window.scrollTo({top:0, behavior:"smooth"}); } };
const next = () => { page++; render(); window.scrollTo({top:0, behavior:"smooth"}); };
document.getElementById("prevBtn").onclick = prev;
document.getElementById("prevBtn2").onclick = prev;
document.getElementById("nextBtn").onclick = next;
document.getElementById("nextBtn2").onclick = next;
renderStats();
loadActiveStave();
</script>
</body>
</html>
"""

STUDY_HTML = STUDY_HTML.replace("__STATS_JSON__", json.dumps(stats_obj))
with open(os.path.join(STUDY_DIR, "index.html"), "w", encoding="utf-8") as f:
    f.write(STUDY_HTML)
print("Updated study/index.html:", len(STUDY_HTML)//1024, "KB")
