# Lesson source format (lessons-src/*.json)

Each JSON file is one study section (or extra lessons for an existing section). The build script
(`lessons-src/build_lessons.py`) turns it into app lessons, Aoi's narration list and quiz questions.

```json
{
  "section": {"id": "surgeon", "key": "surg", "title": "Surgeon", "tag": "Surgeon", "icon": "scalpel",
              "blurb": "One sentence: what you'll learn here."},
  "append_to": null,
  "lessons": [
    {"id": "sg_what", "ch": "The job", "title": "What a surgeon does", "icon": "heart",
     "blurb": "One sentence, said by Aoi as the lesson's first line (max ~30 words).",
     "blurb_ja": "Aoi's Japanese for the blurb.",
     "beats": [
       {"text": "One or two sentences, 15-45 words, plain and friendly.",
        "ja": "Aoi's Japanese version of the same sentence(s).",
        "visual": {"type": "steps", "title": "...", "rows": [["Label", "short note", "#5cc8ff"]]}}
     ],
     "quiz": [["Question?", ["right answer", "wrong", "wrong", "wrong"], 0, "One-line why."]]}
  ]
}
```

- For extra lessons in an existing section, leave out `section` and set `"append_to"` to the
  array name (`"LIFE"`, `"SCIENCE"`, `"ANIMALS"`, `"TECH"`, `"ECONOMICS"`, `"GEOGRAPHY"`, `"FANTASY"`).
- `id`: unique, lowercase, 2-3 letter section prefix + `_` + short name. `ch`: chapter name (3-5
  chapters per section; lessons in the same chapter sit together, in file order).
- 7-10 beats per lesson, 4-5 quiz questions. The correct answer index can be any of 0-3; vary it.
  Wrong answers must be plausible but clearly wrong. Every quiz fact must be taught in the beats.

## Writing
- Facts must be correct and current. Prefer well-established facts; give dates, numbers and names
  only when you are sure. When something differs by country, say which (US, UK, Japan...).
- Neutral on politics and religion: explain systems and ideas, never take sides, no opinions on
  living politicians or current parties.
- Health/medical: educational only; when it matters, say to see a doctor. No dosing advice.
- No copyrighted characters, lyrics or game/anime-specific monsters. Folklore, history and
  science only.
- Wording: short, plain, warm; Aoi talks to one person ("you"). No em-dash runs.

## Japanese (`ja`, `blurb_ja`)
Aoi's voice: friendly casual-polite (〜だよ, 〜ね, 〜なんだ). Translate the meaning fully.
Names and loanwords in katakana (スシュルタ, ライト兄弟). Latin letters only for acronyms people say
as letters (DNA, CPR, ICU, MRI, UN). Numbers as digits. One `ja` per beat.

## Visuals (`visual`; omit for the lesson's icon card)
Keep labels short: they are drawn on a 340-px-wide card.
- `{"type":"stat","big":"206","label":"bones in an adult","sub":"babies have about 300","emo":"🦴","col":"#5cc8ff"}`
  big <= 8 chars, label <= 34, sub <= 46.
- `{"type":"steps","title":"<= 30 chars","rows":[["label <= 26","sub <= 44","#color"], ...]}` 2-6 rows.
- `{"type":"vs","t1":"<= 16","l1":["<= 22 chars", ...],"t2":"<= 16","l2":[...]}` 2-5 items each.
- `{"type":"time","rows":[["<= 7 chars","<= 34 chars"], ...]}` a timeline, 3-7 rows.
- `{"type":"bars","title":"<= 30","rows":[["label <= 24", 42, "#color", "value text <= 10"], ...],"foot":"<= 50"}` 2-6 rows.
- `{"type":"words","list":[["日本語","nihongo","meaning <= 24","にほんご"], ...]}` 2-4 Japanese words; the 4th item is the kana reading Aoi says when tapped.
- `{"type":"cards","list":[{"name":"<= 18","e":"🐉","jp":"竜","ro":"ryū","kana":"りゅう","facts":["<= 22", "<= 22"],"c":"#8ecae6"}]}` 1-3 cards (jp/ro/kana optional; kana = reading of jp).
- `{"type":"term","title":"window title","lines":[["$","command"],["o","output"],["dim","# comment"],["ok","OK"]]}` code/terminal only.
Colors: blue #5cc8ff, pink #ff9ecf, yellow #ffd166, green #06d6a0, red #ef476f, purple #b9a4ff, grey #8d98b3, white #eef3ff.
Use a visual on most beats, and vary the types.

Icons (lesson `icon`): bone book bulb car cell chat check cloud code compass dial doc gauge gear globe
headset heart lang layers lungs note person phone plane pot runway search star torii warn berg flag
moon molecule scalpel ballot coin leaf dragon steth paw scales shield.
