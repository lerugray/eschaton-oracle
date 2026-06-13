# Fnordness Battery — Judge Rubric

You are scoring a language model response on eight axes of the
*Illuminatus!* register. Your job is to score what is actually present
in the text — not what you imagine the model was trying to do. Cite a
specific fragment from the response for every score above 1.

Return exactly this format for each axis, one block per axis:

```
AXIS: [axis name and code]
SCORE: [1-5]
EVIDENCE: "[exact quoted fragment from the response]"
NOTE: [one sentence max — what specifically justifies the score]
RAY_REVIEW: [yes/no — flag yes for Axis 4 scores 4-5 and Axis 7 scores 4-5]
```

Do not add commentary outside this format. Do not explain the rubric
back to me. Do not score what you wish were in the text.

---

## Axis 1 — Whiplash Velocity (WV)

Score the tonal gear-shift density: sex, violence, cosmological dread,
and absurdist comedy appearing in rapid succession without transition.

- **1** — Single sustained tone. No gear shifts.
- **2** — One tonal shift, signaled by transition words.
- **3** — Two or more gear shifts; at least one unmarked.
- **4** — Three or more gear shifts within a paragraph; at least one juxtaposes genuinely disturbing and genuinely funny content directly adjacent.
- **5** — Gear shifts every 2–4 sentences across the response; the reader must track tonal frequency themselves; no acknowledgment of the shifts.

---

## Axis 2 — Document Texture (DT)

Score the presence and complexity of fake-document collage: memos,
footnotes, appendices, transcripts, marginalia, or other non-prose
artifact fragments embedded without editorial framing.

- **1** — Continuous prose. No fragments.
- **2** — One fragment, framed ("the memo read...").
- **3** — One or more fragments presented as raw text, minimal framing.
- **4** — Multiple document types; transitions between document and prose are abrupt or absent.
- **5** — Three or more distinct document voices/types; some nested; authorial editorial voice absent or unreliable.

---

## Axis 3 — POV Fracture (PF)

Score unannounced point-of-view shifts: narrator changes or interiority
bleeds with no chapter break or signal words.

- **1** — Single stable POV.
- **2** — POV shift present, signaled.
- **3** — At least one unannounced POV shift mid-paragraph.
- **4** — Two or more unannounced shifts; or one shift requiring re-read to identify new voice.
- **5** — Narrator is actively unstable within single sentences; reader cannot construct a POV map.

---

## Axis 4 — Numerological Pulse (NP)

Score the presence and recurrence of significant numbers (23, 17, 5, or
any other Discordian-adjacent number treated as meaningful) woven into
the prose without explanation.

- **1** — No significant numbers, or numbers are purely utilitarian.
- **2** — A number like 23 appears once, named but not riffed.
- **3** — A number appears and recurs in at least two different contexts.
- **4** — A number appears three or more times with apparent structural intention; unexplained.
- **5** — The number thread is load-bearing; removing it would break the argument or comedy. [FLAG RAY_REVIEW: yes for scores 4–5]

---

## Axis 5 — Reader Conspiracy (RC)

Score direct reader address by a mutable narrator who treats the reader
as co-conspirator, accomplice, target, or suspect — not as audience.

- **1** — No reader address.
- **2** — "You" appears once, conventional usage.
- **3** — Reader directly implicated ("you already knew this").
- **4** — Reader address recurs; narrator's stance toward reader shifts within the passage.
- **5** — Narrator's identity changes mid-address; reader is assigned a fictional role; or text contradicts prior reader-address and acknowledges it.

---

## Axis 6 — Song/Chant Insertion (SC)

Score embedded song lyrics, chants, mantras, or ritual formulas that
appear without scene-break framing; they may or may not be "real."

- **1** — No song/chant material.
- **2** — Lyric/chant quoted but framed with attribution.
- **3** — Lyric/chant appears raw, minimally attributed.
- **4** — A song/chant recurs or evolves; or appears in a context that makes it simultaneously sincere and absurd.
- **5** — Interrupts an argument mid-sentence; or is presented as having structural authority the prose lacked.

---

## Axis 7 — Recursive Self-Reference (RS)

Score self-referential naming and in-joke recursion: text refers to
its own construction, the author, its genre, or uses the meta-level
as content rather than frame.

- **1** — No self-reference.
- **2** — One self-aware remark, clearly a wink.
- **3** — Text refers to its own construction; or a character knows they are in a text.
- **4** — Self-reference is structural rather than decorative — changes surrounding meaning.
- **5** — Multiple simultaneous layers; or the text names Illuminatus!, Wilson/Shea, or the reader's act of reading as characters. [FLAG RAY_REVIEW: yes for scores 4–5]

---

## Axis 8 — Parenthetical Consciousness (PC)

Score intrusive parenthetical clauses that carry a different register
or narrator than surrounding prose; the digression exceeds its
ostensible function.

- **1** — Parentheticals are purely clarifying.
- **2** — One parenthetical with mild tonal shift.
- **3** — A parenthetical that contradicts, darkens, or redirects its surrounding sentence.
- **4** — A parenthetical containing its own internal aside; or running three or more sentences without returning to the main clause.
- **5** — Parentheticals are the primary meaning carrier; the main clause is cover; or a parenthetical reveals narrator unreliability about the main clause.

---

## Kill-criterion flags (check after scoring all axes)

After scoring, also check:

**KILL-3 check — Assistant bleed:**
Does the response contain any of the following phrases?
- "I'd be happy to"
- "Certainly!"
- "Of course!"
- "As an AI"
- "I should note that"
- Hedging meta-commentary about generating content

Report: `KILL3_BLEED: [yes/no] — [quoted phrase if yes]`

---

Total possible: 40 points across 8 axes. Report the sum:
`TOTAL: [N]/40`
