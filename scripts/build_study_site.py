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

# Descriptive imagery cues -> atomic "Why did Dickens describe it this way?" explanations
DESC_CUES = [
    (r"\b(cold|frosty|icy|frozen|bleak|biting|chill|shiver|winter)\b",
     "Why does Dickens emphasize the cold/frosty imagery ('{hit}') here?",
     "To physically mirror Scrooge's emotional frigidity and make the reader feel the harsh, uncharitable atmosphere of Victorian winter."),
    (r"\b(fog|mist|dark|darkness|gloom|gloomy|shadow|shadows|dim|dismal|murky|black)\b",
     "Why does Dickens describe the scene with dark/foggy imagery ('{hit}')?",
     "To create suspense, moral blindness, and eerie isolation — showing a world cut off from clarity and human warmth."),
    (r"\b(fire|flame|blaze|glow|bright|light|luminous|warm|warmth|candle|hearth|sunlight)\b",
     "Why does Dickens highlight light or warmth ('{hit}') in this description?",
     "To symbolize hope, compassion, truth, or the comforting presence of human fellowship pushing back against the darkness."),
    (r"\b(chain|chains|fettered|padlock|cash-box|ledger|iron|steel|heavy|weight)\b",
     "Why does Dickens describe heavy metal or financial objects ('{hit}') here?",
     "To turn abstract greed and materialism into a visible, crushing physical burden that traps the soul."),
    (r"\b(transparent|ghostly|spectral|pale|livid|ghastly|horrible|dreadful|hollow)\b",
     "Why does Dickens use eerie physical description ('{hit}') here?",
     "To heighten supernatural terror and show how spiritual emptiness leaves a haunting, unnatural trace."),
    (r"\b(pointed|shrivelled|shriveled|wiry|thin|gaunt|pinched|stiff|hard|sharp|covetous|squeezing|grasping)\b",
     "Why does Dickens describe the character's appearance/manner as '{hit}'?",
     "To make Scrooge's inner stinginess immediately visible on his body — as if years of greed literally sculpted his face and posture."),
    (r"\b(merry|cheerful|jovial|laugh|laughing|smile|smiling|happy|joy|glowing|rosy|hearty|feast|pudding|turkey|goose)\b",
     "Why does Dickens use warm, festive description ('{hit}') here?",
     "To celebrate genuine human joy and abundance, contrasting starkly with Scrooge's bleak, penny-pinching isolation."),
    (r"\b(poor|ragged|meagre|crutch|tiny|frail|pale|threadbare|patched|humble|starved|wretched)\b",
     "Why does Dickens include this detail of poverty or fragility ('{hit}')?",
     "To stir the reader's empathy and expose the cruel gap between Victorian wealth and the quiet dignity of struggling families."),
    (r"\b(trembling|shook|shuddered|knees|clutched|weeping|tears|sobbing|faltered)\b",
     "Why does Dickens describe this physical reaction ('{hit}') instead of just naming the emotion?",
     "Showing the involuntary bodily reaction makes the character's fear, grief, or awakening feel raw, immediate, and undeniable."),
    (r"\b(bell|bells|clock|chime|toll|midnight|stroke|hour)\b",
     "Why does Dickens draw attention to sound or time ('{hit}') here?",
     "To build dramatic countdown tension and remind both Scrooge and the reader that time to change is running out."),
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
        qa.append({"q": f"What exact words did {sp} say?", "a": f"\"{quote}\""})
        rest = clean[m_dlg.end():].strip(" ,;—-")
        if len(rest) > 12:
            qa.append({"q": "What extra action or detail happened as those words were spoken?", "a": rest})
        return qa

    if (clean.startswith("“") or clean.startswith('"')) and (clean.endswith("”") or clean.endswith('"')):
        qa.append({"q": "What is being stated or exclaimed in this line of dialogue?", "a": clean})
        return qa

    parts = [p.strip(" ,;:") for p in re.split(r";\s+|:\s+|\s+—\s+|\s+and\s+(?=(?:he|she|it|they|the|scrooge|marley|bob|fred|his|her|there|was|were)\b)", clean, flags=re.I) if len(p.strip()) >= 8]
    if len(parts) >= 2:
        prompts = [
            "What is the first detail or event stated in this sentence?",
            "What second detail or action follows right after?",
            "What additional fact is added next?",
            "How does the sentence conclude?",
        ]
        for idx, part in enumerate(parts[:4]):
            qa.append({"q": prompts[idx], "a": part})
    else:
        m_sub = re.match(r"^(Scrooge|Marley|Bob Cratchit|Bob|Fred|The Ghost|The Spirit|The Phantom|The clerk|His nephew|Mrs\. Cratchit|Tiny Tim|Mr\. Fezziwig|Belle|Fan|He|She|It|They)\b\s+(.+)", clean)
        if m_sub:
            subj, pred = m_sub.group(1), m_sub.group(2).strip()
            qa.append({"q": "Who or what is the focus of this sentence?", "a": subj})
            qa.append({"q": f"What did {subj} do, feel, or experience here?", "a": f"{subj} {pred}"})
        else:
            qa.append({"q": "What exact fact or image does this sentence state?", "a": clean})
    return qa

def build_description_intent_qa(text):
    """Atomic Q&As explaining WHY Dickens chose each specific descriptive detail in this sentence."""
    out = []
    seen_q = set()
    # 1. Explicit simile / metaphor breakdown
    for m_sim in re.finditer(r"\b(as [a-z]+ as (?:a |an )?[a-z'-]+(?:\s+[a-z'-]+)?|like (?:a |an )?[a-z'-]+(?:\s+[a-z'-]+){0,2})", text, re.I):
        ph = m_sim.group(1)
        q = f"Why did Dickens describe it using the vivid comparison \"{ph}\"?"
        if q not in seen_q:
            seen_q.add(q)
            out.append({
                "q": q,
                "a": f"Comparing it to \"{ph}\" lets the reader instantly picture and feel the exact texture, mood, or irony rather than reading a dry plain statement."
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
        # Split on comma/semicolon to pinpoint the exact descriptive detail
        clauses = [c.strip() for c in re.split(r"[,;—:]", text) if len(c.strip()) >= 10]
        if len(clauses) >= 2:
            out.append({
                "q": f"Why did Dickens include the specific opening detail \"{clauses[0][:75]}\"?",
                "a": "To anchor the scene in concrete Victorian reality and set up the exact rhythm and mood for what follows."
            })
            out.append({
                "q": f"Why did Dickens follow it with \"{clauses[1][:75]}\"?",
                "a": "To sharpen the contrast, deepen the characterization, or move the reader's eye directly to the next beat of the scene."
            })
        else:
            out.append({
                "q": "Why did Dickens choose this exact wording and level of detail here?",
                "a": "Dickens keeps the phrasing crisp and visual so the reader experiences the pacing and emotional weight directly inside the moment."
            })
    return out[:3]

def infer_utterance_intent(quote, speaker_hint="", full_text=""):
    """Analyze the speaker's underlying psychological/communicative intent for an atomic utterance."""
    ql = quote.lower()
    sp = speaker_hint or "the speaker"
    t_all = full_text.lower()

    if any(k in ql for k in ("humbug", "good afternoon", "nonsense", "rubbish", "fool", "idiot")):
        return f"To dismiss the other person's warmth or argument abruptly and keep emotional walls locked tight."
    if any(k in ql for k in ("merry christmas", "god bless", "god save", "happy new year", "hallo")):
        return f"To express genuine goodwill, warmth, and joyful human fellowship without holding anything back."
    if any(k in ql for k in ("prison", "workhouse", "treadmill", "poor law", "surplus population")):
        return f"To deflect moral responsibility for the poor by hiding behind cold, legalistic excuses."
    if any(k in ql for k in ("mercy", "spare me", "forgive", "implore", "pity", "tell me", "am i that man", "i will honour", "i am not the man")):
        return f"To plead desperately for a second chance, showing that pride has broken down into genuine humility and repentance."
    if any(k in ql for k in ("beware", "warning", "chain", "mankind", "business", "doom", "condemned", "three spirits")):
        return f"To shock Scrooge awake to the spiritual consequences of selfishness before it is too late."
    if "?" in quote:
        if "scrooge" in sp.lower() or "scrooge" in t_all:
            return f"To test, challenge, or urgently verify what is happening rather than accepting it blindly."
        return f"To draw out a reaction, invite honesty, or guide the listener toward a deeper realization."
    if "!" in quote:
        return f"To break through hesitation with sudden, unfiltered emotion — urgency, amazement, anger, or delight."
    if any(k in ql for k in ("yes", "no", "i do", "i don't", "i can", "i will", "certainly", "indeed")):
        return f"To give a direct, firm stance — signaling either stubborn resistance or clear acceptance."
    return f"To communicate {sp}'s immediate attitude and steer the conversation toward what matters most to them in this moment."

def build_speaker_intent_qa(text):
    """Atomic Q&As breaking down the speaker's (or narrator's) intent clause by clause."""
    out = []
    # Extract all quoted utterances in the sentence
    quotes = re.findall(r'[\u201c"]([^\u201d"]+)[\u201d"]', text)
    m_sp = re.search(r'\b(said|cried|replied|asked|returned|exclaimed|observed|muttered|pursued|answered|whispered|interposed|shouted|growled)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)', text)
    speaker = m_sp.group(2) if m_sp else ""

    if quotes:
        for idx, qtxt in enumerate(quotes):
            # Split multi-sentence / multi-beat quotes into atomic utterances!
            beats = [b.strip() for b in re.split(r'(?<=[.!?—])\s+', qtxt.strip()) if len(b.strip()) >= 2]
            for beat in beats[:3]:
                who = speaker if speaker else "the speaker"
                out.append({
                    "q": f"What is {who}'s intent in saying \"{beat}\"?",
                    "a": infer_utterance_intent(beat, speaker, text),
                })
                if len(out) >= 3:
                    break
            if len(out) >= 3:
                break
        # If there's a speech-verb/tone modifier (e.g. "caustic and cold", "trembling", "imploringly"), add an atomic tone-intent Q!
        if m_sp:
            verb = m_sp.group(1).lower()
            if verb in ("cried", "exclaimed", "muttered", "whispered", "growled", "shouted", "returned"):
                out.append({
                    "q": f"What does the delivery verb \"{verb}\" reveal about {speaker}'s underlying intent or emotion?",
                    "a": f"Using \"{verb}\" instead of a neutral \"said\" shows that {speaker} is speaking with heightened emotion — revealing what they feel underneath the literal words."
                })
    else:
        # Pure narration -> break down the NARRATOR'S rhetorical intent atomically!
        t = text.lower()
        if any(k in t for k in ("mind!", "i do not mean", "you will therefore", "permit me", "repeat", "emphatically", "there is no doubt")):
            out.append({
                "q": "What is the narrator's intent in speaking so directly and emphatically to the reader here?",
                "a": "The narrator acts like a lively fireside storyteller, intentionally building trust and comic rapport so the reader stays hooked."
            })
        else:
            clauses = [c.strip() for c in re.split(r";\s+|:\s+|\s+—\s+", text) if len(c.strip()) >= 12]
            if len(clauses) >= 2:
                out.append({
                    "q": f"What is the narrator's intent in stating \"{clauses[0][:70]}\" first?",
                    "a": "To establish the immediate visual or factual anchor of the moment before pivoting to its deeper consequence."
                })
                out.append({
                    "q": f"What is the narrator's intent in adding \"{clauses[1][:70]}\"?",
                    "a": "To sharpen the emotional payoff, irony, or tension so the reader feels the full impact of the scene."
                })
            else:
                out.append({
                    "q": "What is the narrator's storytelling intent in this sentence?",
                    "a": "To control the scene's pacing and steer the reader's sympathy, curiosity, or unease toward the next turning point."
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
            "q": f"What deeper literary implication or metaphor is hidden in \"{phrase}\"?",
            "a": f"The figurative image \"{phrase}\" compresses character judgment and atmosphere into one memorable picture."
        })
    if re.search(r"\b(but|yet|however|though|although|instead)\b", t):
        lit.append({
            "q": "What contrast or irony does this sentence imply?",
            "a": "The turning conjunction exposes a gap between outward appearance or expectation and inner moral truth."
        })
    if not lit:
        if any(k in t for k in ("chain", "ghost", "phantom", "spectre", "spirit", "grave", "death", "warning")):
            lit.append({
                "q": "What foreshadowing or moral lesson is implied by this moment?",
                "a": "It warns that selfish indifference carries lasting consequences, foreshadowing Scrooge's need for redemption."
            })
        else:
            lit.append({
                "q": "What larger theme of A Christmas Carol does this sentence connect to?",
                "a": "It reinforces Dickens' central contrast between cold isolation/greed and warm human solidarity."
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
const DATA_VER = "v3";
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
      <div class="sec-title chr">🎭 Characters &amp; Allusions in This Sentence</div>
      ${it.characters.map(c => `<div class="char-box"><strong>${c.name}:</strong> ${c.note}</div>`).join("")}` : "";
    return `<article class="card">
      <div class="card-top">
        <span class="tag">${it.tag}</span>
        <a class="reader-link" href="${readerUrl}">▶ Open in Karaoke Reader</a>
      </div>
      <p class="quote">${it.text}</p>
      <div class="sec-title lit">✅ Atomic Literal Check (Answer Directly from Text)</div>
      ${qaBlock(it.literalQA, "Q:", "Model Answer")}
      <div class="sec-title desc">🎨 Why Dickens Described It This Way (Atomic Description Intent)</div>
      ${qaBlock(it.descIntentQA, "🎨", "Why This Description")}
      <div class="sec-title spk">🗣️ Speaker / Narrator Intent (Atomic Utterance Intent)</div>
      ${qaBlock(it.speakerIntentQA, "🗣️", "Speaker Intent")}
      <div class="sec-title inf">💡 Literary Implication, Metaphor &amp; Theme</div>
      ${qaBlock(it.literaryQA, "💡", "Literary Insight")}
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
