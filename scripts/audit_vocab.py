import json, re
from collections import Counter

# Core Grade 1-3 sight/basic words (Dolch + Fry top 600 basic elementary words)
BASIC_G3 = set("""
a about above across after again against air all almost alone along already also always am among an and
another any anything are around as ask asked at away back bad be because been before began begin behind
being believe below best better between big black blue boat body book both boy bring brought build built
but buy by call called came can cannot car care carry case cat catch change child children city clean close
cold come coming could country course cry cut dark day dead dear deep did different do does dog done door
down draw dream drink drive drop dry each ear early earth east eat edge else end enough even ever every
everyone everything eye eyes face fact fall family far fast father feel feet fell felt few field fight fill
final find fine fire first fish five floor fly follow food foot for form found four free friend from front
full funny game garden gave get getting girl give given glass go goes going gold gone good got great green
ground group grow had hair half hand hands happen happy hard has hat have he head hear heard heart heat
heavy held help her here high hill him himself his hit hold home hope horse hot hour house how however
hundred i ice idea if in inside into is it its itself job join joy jump just keep kept key kill kind king
knew know known land large last late laugh lay lead learn least leave led left leg less let letter lie life
light like line list listen little live lived living long look looked looking lost lot loud love low made
make making man many map mark matter may maybe me mean meant meet men might mile milk mind mine minute miss
money month moon more morning most mother mountain move moved much music must my myself name near need never
new next nice night nine no nobody none nor north not nothing notice now number of off offer often oh old
on once one only open or order other our out outside over own page paid pair paper part party pass past pay
people perhaps person pick picture piece place plan play played please point poor possible power pretty
pull put question quick quickly quiet quite rain ran rather reach read ready real really reason red
remember rest rich ride right ring river road rock roll room round run running said same sat save saw say
saying says school sea second see seem seemed seen self sell send sense sent set seven several shall she
ship shoe short should show showed shown shut side sign simple since sing sir sister sit sitting six size
sky sleep slow small smile snow so some someone something sometimes son song soon sorry sound south space
speak special spell spend spent spoke spot spring stand star start started state stay step still stood stop
stopped story strange street strong study such suddenly summer sun sure surprise sweet table take taken
taking talk talked tall tell ten than thank that the their them themselves then there these they thing
things think thinking third this those though thought thousand three through throw tie time tiny to today
together told tomorrow too took top touch toward town tree tried true try turn turned twelve twenty two
type under understand until up upon us use used usual very voice wait waited walk walked wall want wanted
warm was wash watch water way we wear weather week well went were west wet what whatever wheel when where
whether which while white who whole whom whose why wide wife wild will wind window winter wish with within
without woman women won wonder wood word words work worked working world worse worst would write written
wrong wrote year years yellow yes yet you young your yourself
""".split())

book = json.load(open(r"C:\Users\고보민\.gemini\antigravity\scratch\christmas-carol-reader\data\book.json", encoding="utf-8"))
counts = Counter()
for st in book["staves"]:
    for b in st["blocks"]:
        if b["type"] == "paragraph":
            for s in b["sentences"]:
                for w in re.findall(r"[A-Za-z]+(?:-[A-Za-z]+)?", s["text"]):
                    wl = w.lower()
                    if len(wl) >= 4 and wl not in BASIC_G3:
                        counts[wl] += 1

print("Total unique above-G3 tokens:", len(counts))
print("Top 120 frequent above-G3 words in A Christmas Carol:")
for i, (w, c) in enumerate(counts.most_common(120), 1):
    print(f"{w}({c})", end=", " if i % 10 else "\n")
