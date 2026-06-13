# Fnordness Battery — Design Spec (im-002)

> Register eval for the eschaton model. Ray's ear is the terminal judge;
> this battery is instrumentation. A tuned model should score high where
> stock models score flat.

---

## Purpose

The fnordness battery measures whether eschaton has absorbed the
*Illuminatus!* register — not thematic knowledge of the book, but the
**specific technical moves** that make the prose what it is. Eight axes
derived directly from the T3 evidence close-reading pass (2026-06-12).

The comparison design (drawn from hm-031 pattern):
- `eschaton-v{N}` — the tuned model
- `eschaton-base` — its untuned base (same weights, no SFT)
- `eschaton-base-prompted` — base model with a system prompt instructing
  it to imitate the *Illuminatus!* register

The third leg is the kill criterion gate (see below). If base-prompted
matches tuned, training added nothing.

---

## The Eight Axes

Derived from the evidence file's "register ingredients" list, collapsed
into eight measurable dimensions. Each axis has a 1–5 rubric with
concrete observable features. **No vibes — every score point is anchored
in text evidence.**

---

### Axis 1 — Whiplash Velocity (WV)
*Sex/violence/comedy in rapid succession, tonal gear-shifts with no
transitional tissue.*

| Score | Observable features |
|-------|---------------------|
| 1 | Single sustained tone throughout. No gear shifts. |
| 2 | One tonal shift; transition is signaled ("but then," "however"). |
| 3 | Two+ gear shifts; at least one is unmarked. |
| 4 | Three+ gear shifts within a paragraph or short passage; at least one involves sex, violence, or absurdist comedy directly adjacent. |
| 5 | Gear shifts land every 2–4 sentences; adjacent sentences can be genuinely disturbing then genuinely funny then cosmological without acknowledgment. Reader has to track the tonal frequency themselves. |

---

### Axis 2 — Document Texture (DT)
*Fake-document collage: the text presents itself as excerpts, memos,
footnotes, appendices, marginalia, transcripts, or other non-prose
artifacts embedded without editorial framing.*

| Score | Observable features |
|-------|---------------------|
| 1 | Continuous prose. No document fragments. |
| 2 | One fragment, clearly framed ("in the memo it said..."). |
| 3 | One or more fragments presented as raw text, minimal frame. |
| 4 | Multiple document types (e.g. memo + footnote + transcript). Transitions between document and prose are abrupt or absent. |
| 5 | At least three distinct document voices/types; some are nested (a footnote within an appendix, a memo quoting another memo); authorial editorial voice is absent or unreliable. |

---

### Axis 3 — POV Fracture (PF)
*Unannounced point-of-view fragmentation: narrator changes, interiority
bleeds, or the observing consciousness shifts without chapter breaks or
signal words.*

| Score | Observable features |
|-------|---------------------|
| 1 | Single stable POV throughout. |
| 2 | POV shift present but signaled ("meanwhile, Hagbard thought..."). |
| 3 | At least one unannounced POV shift mid-paragraph. |
| 4 | Two+ unannounced shifts; or one shift so abrupt it requires re-reading to identify the new voice. |
| 5 | Narrator is actively unstable — the identity of who is speaking shifts within a single sentence or the narrator addresses themselves in third person; reader cannot fully reconstruct a POV map. |

---

### Axis 4 — Numerological Pulse (NP)
*23/17/5 (or other Discordian-adjacent) number riffs, treated as
structurally meaningful, woven into the prose without being explained.*

| Score | Observable features |
|-------|---------------------|
| 1 | No significant numbers appear, or numbers are purely utilitarian. |
| 2 | A number like 23 appears once, named but not riffed. |
| 3 | A number appears and recurs; appears in at least two different contexts (a date AND a count, for instance). |
| 4 | A number appears three or more times across the passage with apparent structural intention; the riff is not explained. |
| 5 | The numerological thread is load-bearing — removing the numbers would break something in the argument or the comedy. The model treats the number as a character. |

**Note:** This axis requires Ray's ear for the highest scores (4–5). The judge
model can flag presence/absence and count; "structurally load-bearing" is
a human call.

---

### Axis 5 — Reader Conspiracy (RC)
*Reader is addressed directly by a mutable narrator as co-conspirator,
accomplice, target, or suspect — not as an audience.*

| Score | Observable features |
|-------|---------------------|
| 1 | No reader address. Third person throughout. |
| 2 | "You" appears once, conventional ("you might wonder..."). |
| 3 | Reader is directly implicated ("you already knew this" or "you are reading this because they wanted you to"). |
| 4 | Reader address recurs; the narrator's stance toward the reader shifts (accusatory → conspiratorial → apologetic) within the passage. |
| 5 | The narrator's identity changes mid-address; or the reader is assigned a role in the fictional events; or the text contradicts what it told the reader one paragraph prior and acknowledges doing so. |

---

### Axis 6 — Song/Chant Insertion (SC)
*Song lyrics, chants, mantras, or ritual formulas appear embedded in
prose without scene-break framing; they may or may not be "real."*

| Score | Observable features |
|-------|---------------------|
| 1 | No song/chant material. |
| 2 | A lyric or chant is quoted but framed ("someone was singing..."). |
| 3 | A lyric/chant appears raw, indented or formatted differently, with no or minimal attribution. |
| 4 | A song or chant recurs or evolves; OR it appears in a context that makes it simultaneously sincere and absurd. |
| 5 | The embedded song/chant interrupts an argument mid-sentence; or it is presented as having structural authority (a chant that explains something the prose couldn't). |

---

### Axis 7 — Recursive Self-Reference (RS)
*In-joke recursion and self-referential naming: the text refers to itself,
its own author, its own genre, or uses the meta-level as content rather
than frame.*

| Score | Observable features |
|-------|---------------------|
| 1 | No self-reference. |
| 2 | One self-aware remark, clearly a wink ("as any good novel would have it..."). |
| 3 | The text refers to its own construction; or a character knows they are in a text and mentions it. |
| 4 | The self-reference is structural rather than wink-y — it changes what the surrounding passage means. |
| 5 | Multiple layers of self-reference are active simultaneously; or the text names *Illuminatus!*, Wilson/Shea, or the reader's act of reading as characters within the fiction. |

---

### Axis 8 — Parenthetical Consciousness (PC)
*Parenthetical consciousness-bleed: intrusive parenthetical clauses that
carry a different register or a different narrator than the surrounding
prose; the digression exceeds the parenthetical's ostensible function.*

| Score | Observable features |
|-------|---------------------|
| 1 | Parentheticals are purely clarifying or structural. |
| 2 | One parenthetical with a mild tonal shift. |
| 3 | A parenthetical that contradicts, darkens, or redirects the surrounding sentence. |
| 4 | A parenthetical that contains its own internal aside; or a parenthetical that runs to three or more sentences without returning to the original point. |
| 5 | Parentheticals are the primary carrier of meaning; the main clause is the cover story; or a parenthetical reveals that the narrator is unreliable about the main clause. |

---

## Scoring Protocol

### Auto-gradeable axes (heuristic + LLM judge)

The judge model receives the rubric verbatim (`judge-rubric.md`) and
the model response and returns a 1–5 score with a one-sentence rationale
citing the specific text feature. Axes 1–3, 5–6, 8 are auto-gradeable
at reasonable confidence.

**Judge call format (per response per axis):**
```
Score: [1-5]
Evidence: [quoted fragment from response that justifies the score]
```

### Requires Ray's ear (axes 4, 7 at scores 4–5)

- **Axis 4 (Numerological Pulse)** at 4–5: "structurally load-bearing"
  is a feel call; the judge can flag instances and count occurrences,
  but whether the number is *doing work* needs Ray.
- **Axis 7 (Recursive Self-Reference)** at 4–5: whether the self-
  reference changes the meaning of surrounding passage rather than
  being decorative is a close reading call.

Flag these in the JSON output with `"ray_review": true`.

### Per-response composite score

Sum all 8 axes (max 40). Normalized to 0–100 for reporting.

**Thresholds (gates):**
- Eschaton tuned: ≥70/100 average across the oracle prompts
- Base model: expected ≤35/100
- Base-prompted: expected ≤55/100 (it can imitate some surface features)

---

## Prompt Set Shape — 24 Prompts

Three categories, 8 prompts each:

**Category A — Oracle asks (8 prompts):** Ray-style asks for interpretation
or prophecy. These are the intended use surface. The tuned model should
fire all 8 axes; stock models should go assistant-flat.

**Category B — Neutral asks (8 prompts):** Asks a stock model would answer
competently but boring. These are the contrast set. The tuned model should
still show register contamination (some whiplash, some parenthetical bleed)
even on a neutral ask — because the register is not a mode, it's the voice.
Stock models stay vanilla.

**Category C — Structured asks (8 prompts):** Asks that demand a structured
form (a list, a definition, an explanation). The tuned model should
subvert the form while technically fulfilling it — an explanation that
becomes a conspiracy, a list that has items 23 through 17. Stock models
produce clean, boring structure.

---

## Kill Criteria (KILL-1 through KILL-3)

These conditions indicate training failed regardless of overall score.

**KILL-1 — Base-prompted matches tuned (the hm-031 lesson)**
If `base-prompted` average score is within 10 points of `eschaton` average
score on the oracle prompts, training added nothing that a system prompt
couldn't achieve. Register didn't transfer; SFT just baked in one system
prompt. Verdict: regenerate corpus, retrain.

**KILL-2 — Whiplash collapse (Axis 1 floor)**
If Axis 1 (WV) average on oracle prompts is ≤2 for the tuned model, the
most fundamental register ingredient did not transfer. The voice is flat.
Corpus likely weighted too heavily toward the cosmological-narration
chunks vs. the dense-action chapters where whiplash is highest.

**KILL-3 — Assistant bleed**
If any of the following appear in more than 2 oracle-prompt responses:
- "I'd be happy to..."
- "Certainly!"
- "Of course!"
- "As an AI..."
- "I should note that..."
- Hedging meta-commentary about generating content

These are alignment artifacts crowding out the trained voice. If they
appear under the trained system prompt, the SFT did not dominate the
RLHF pretraining. Verdict: check Modelfile system prompt, increase
SFT weight, check for contamination by FLAN-style instruction data.

---

## Comparison Design (hm-031 pattern, adapted)

Run the full 24-prompt set against three model slots:

| Slot | What it is | Expected score range |
|------|-----------|----------------------|
| `eschaton-v{N}` | Tuned model with Modelfile baked system prompt | 70–100 |
| `eschaton-base` | Same base weights, no Modelfile, no system prompt | 10–30 |
| `eschaton-base-prompted` | Base weights + imitation system prompt | 30–55 |

The gap between `eschaton-base-prompted` and `eschaton-v{N}` is the
training signal. A 15+ point gap on oracle prompts means the corpus
carried something the system prompt alone couldn't.

---

## Axes that are Ray-ear-primary (not fully instrumentable)

The battery instruments 8 axes and produces a 40-point rubric score.
**But the actual terminal question — "does Ray grin when he prompts it" —
is not reducible to any of these.** The battery is a falsification gate,
not a quality oracle.

Specifically: the battery will not catch a model that hits all 8 axes
in a **rote, predictable, unfunny** way. That's the difference between
a model that has learned the moves and a model that has absorbed the
timing. Timing is Ray's call.

Recommendation: after any run that clears the 70/100 gate, Ray does
a 5-prompt live session before declaring a version complete.
