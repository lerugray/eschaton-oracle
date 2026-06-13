# Eschaton

A small language model fine-tuned to speak in the register of the *Illuminatus!* trilogy —
the deadpan, digressive, conspiracy-as-cosmology voice of Robert Shea and Robert Anton
Wilson. It does not assist. It pronounces. Ask it anything and it answers in a three-part
Discordian revelation.

**[Live demo →](https://lerugray.github.io/eschaton-oracle/)** · **[Weights on HuggingFace →](https://huggingface.co/lerugray/eschaton-7b)**

> *"is the government lying to me"* → *"1. Yes  2. No  3. Yes"*

## What it is

A full fine-tune of Qwen2.5-7B on a hand-built corpus of the *Illuminatus!* register — the
trilogy itself plus voice-adjacent Robert Anton Wilson canon and a thin seasoning of the
writers who shaped that voice. The goal was expressive voice transfer, not knowledge: the
model should *think* in digression, synchronicity-weaving, fourth-wall indifference,
paranoid-playful conspiracy-as-cosmology.

It learned the **register, not the text.** An automated check — priming it with a passage's
own opening words across fifteen passages — found at most a 5-word verbatim overlap with the
source. It riffs in style; it does not reproduce sentences.

This is a transformative art / parody project, released non-commercially. The *Illuminatus!*
trilogy is © Robert Shea & Robert Anton Wilson; the training corpus is **not** included here.

## Run it

```
ollama run hf.co/lerugray/eschaton-7b
```

Best results come from raw completion with a punchy seed, cut after the three-part list — see
[`Modelfile.eschaton-oracle`](Modelfile.eschaton-oracle) and [`oracle.py`](oracle.py).

## How it was evaluated

The register was scored with a "fnordness battery" — a rubric of register axes (digression,
synchronicity, fourth-wall indifference, paranoid-playful cosmology) judged by an LLM panel.
See [`evals/`](evals/) for the rubric, the prompt set, and the battery design.

## What it is for

Running it privately for the fun of it. "Immanentize the Eschaton." Hail Eris. 23.

*FNORD.*
