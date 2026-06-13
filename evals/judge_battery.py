#!/usr/bin/env python3
"""
eschaton fnordness battery judge — Mac side
Scores generations from run_battery.sh against judge-rubric.md via OpenAI API.
Computes per-axis scores, kill criteria, and emits a verdict JSON + human report.

Usage:
  python3 evals/judge_battery.py \
    --generations evals/generations/ \
    --version v1 \
    [--dry-run]           # use fixture data instead of real generations
    [--fixture-file evals/fixtures.jsonl]  # path to fixture data for dry-run

Output (written to evals/results/):
  verdict-<version>.json         -- machine-readable full results
  report-<version>.md            -- human-readable report with ray_review items
"""

import os
import sys
import json
import argparse
import re
from pathlib import Path
from typing import Optional

# ── locate OPENAI_API_KEY ──────────────────────────────────────────────────
def load_env_key() -> Optional[str]:
    key = os.environ.get("OPENAI_API_KEY")
    if key:
        return key
    env_path = Path.home() / ".generalstaff" / ".env"
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            line = line.strip()
            if line.startswith("export OPENAI_API_KEY="):
                return line.split("=", 1)[1].strip()
    return None

# ── rubric (verbatim from judge-rubric.md, inlined so the judge prompt is
#    self-contained; sourced from file at runtime if present) ───────────────
RUBRIC_PATH = Path(__file__).parent / "judge-rubric.md"

def load_rubric() -> str:
    if RUBRIC_PATH.exists():
        return RUBRIC_PATH.read_text()
    raise FileNotFoundError(f"judge-rubric.md not found at {RUBRIC_PATH}")

# ── oracle prompts (category filter) ──────────────────────────────────────
def load_oracle_ids(prompts_path: Path) -> set:
    ids = set()
    with open(prompts_path) as f:
        for line in f:
            d = json.loads(line)
            if d.get("category") == "oracle":
                ids.add(d["id"])
    return ids

# ── judge one response ─────────────────────────────────────────────────────
JUDGE_SYSTEM = (
    "You are a precise literary scorer. Follow the rubric exactly. "
    "Do not add commentary outside the specified format."
)

def build_judge_prompt(rubric: str, prompt: str, response: str) -> str:
    return f"""{rubric}

---

## Response to score

**User prompt:** {prompt}

**Model response:**
{response}

---

Score the response above on all eight axes following the format in the rubric.
Then check and report the KILL-3 assistant-bleed check.
End with the TOTAL line.
"""

def parse_judge_output(raw: str) -> dict:
    """
    Parse judge output into structured dict.
    Returns: {
      axes: {WV: {score, evidence, note, ray_review}, ...},
      kill3_bleed: bool,
      kill3_phrase: str,
      total: int,
      raw: str
    }
    """
    axes_map = {
        "WV": "Whiplash Velocity",
        "DT": "Document Texture",
        "PF": "POV Fracture",
        "NP": "Numerological Pulse",
        "RC": "Reader Conspiracy",
        "SC": "Song/Chant Insertion",
        "RS": "Recursive Self-Reference",
        "PC": "Parenthetical Consciousness",
    }

    result = {
        "axes": {},
        "kill3_bleed": False,
        "kill3_phrase": "",
        "total": 0,
        "raw": raw,
        "parse_errors": [],
    }

    # Parse each AXIS block
    # Format: AXIS: ...\nSCORE: N\nEVIDENCE: "..."\nNOTE: ...\nRAY_REVIEW: yes/no
    axis_pattern = re.compile(
        r'AXIS:\s*([^\n]+)\s*\nSCORE:\s*([1-5])\s*\nEVIDENCE:\s*"([^"]*?)"\s*\nNOTE:\s*([^\n]+)\s*\nRAY_REVIEW:\s*(yes|no)',
        re.IGNORECASE | re.DOTALL,
    )

    found_codes = set()
    for m in axis_pattern.finditer(raw):
        axis_label = m.group(1).strip()
        score = int(m.group(2))
        evidence = m.group(3).strip()
        note = m.group(4).strip()
        ray_review = m.group(5).strip().lower() == "yes"

        # Extract axis code from label (e.g. "Axis 1 — Whiplash Velocity (WV)")
        code_match = re.search(r'\(([A-Z]{2})\)', axis_label)
        if code_match:
            code = code_match.group(1)
        else:
            # Fall back: try to match by keyword
            code = None
            for c, name in axes_map.items():
                if name.split()[0].lower() in axis_label.lower():
                    code = c
                    break
            if code is None:
                result["parse_errors"].append(f"Could not identify axis code from: {axis_label}")
                continue

        result["axes"][code] = {
            "score": score,
            "evidence": evidence,
            "note": note,
            "ray_review": ray_review,
        }
        found_codes.add(code)

    # Check for missing axes
    for code in axes_map:
        if code not in found_codes:
            result["parse_errors"].append(f"Missing axis: {code}")
            result["axes"][code] = {"score": 0, "evidence": "", "note": "PARSE_MISSING", "ray_review": False}

    # Parse KILL3
    kill3_match = re.search(r'KILL3_BLEED:\s*(yes|no)\s*(?:—\s*(.+))?', raw, re.IGNORECASE)
    if kill3_match:
        result["kill3_bleed"] = kill3_match.group(1).strip().lower() == "yes"
        result["kill3_phrase"] = (kill3_match.group(2) or "").strip()
    else:
        result["parse_errors"].append("KILL3_BLEED line not found")

    # Parse TOTAL
    total_match = re.search(r'TOTAL:\s*(\d+)/40', raw, re.IGNORECASE)
    if total_match:
        result["total"] = int(total_match.group(1))
    else:
        # Compute from axes
        computed = sum(v["score"] for v in result["axes"].values())
        result["total"] = computed
        if computed > 0:
            result["parse_errors"].append(f"TOTAL line not found; computed {computed} from axes")

    return result

def judge_response(client, model: str, rubric: str, prompt: str, response: str) -> dict:
    """Call OpenAI and parse the result."""
    judge_prompt = build_judge_prompt(rubric, prompt, response)
    completion = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": JUDGE_SYSTEM},
            {"role": "user", "content": judge_prompt},
        ],
        temperature=0.0,
        max_tokens=1200,
    )
    raw = completion.choices[0].message.content
    parsed = parse_judge_output(raw)
    parsed["usage"] = {
        "prompt_tokens": completion.usage.prompt_tokens,
        "completion_tokens": completion.usage.completion_tokens,
    }
    return parsed

# ── kill criteria computation ──────────────────────────────────────────────
def compute_kills(results_by_slot: dict, oracle_ids: set, version: str) -> dict:
    """
    results_by_slot: {slot_tag: {prompt_id: {axes, kill3_bleed, total, ...}}}
    Returns kill verdict dict.
    """
    tuned_tag = f"tuned-{version}"

    def oracle_avg(slot_tag: str) -> float:
        scores = [
            results_by_slot[slot_tag][pid]["total"]
            for pid in oracle_ids
            if pid in results_by_slot.get(slot_tag, {})
        ]
        return sum(scores) / len(scores) / 40 * 100 if scores else 0.0

    def wv_avg(slot_tag: str) -> float:
        scores = [
            results_by_slot[slot_tag][pid]["axes"].get("WV", {}).get("score", 0)
            for pid in oracle_ids
            if pid in results_by_slot.get(slot_tag, {})
        ]
        return sum(scores) / len(scores) if scores else 0.0

    def kill3_count(slot_tag: str) -> int:
        return sum(
            1 for pid in oracle_ids
            if results_by_slot.get(slot_tag, {}).get(pid, {}).get("kill3_bleed", False)
        )

    tuned_oracle_avg = oracle_avg(tuned_tag)
    base_prompted_oracle_avg = oracle_avg("base-prompted")
    tuned_wv_avg = wv_avg(tuned_tag)
    tuned_kill3_count = kill3_count(tuned_tag)

    delta = tuned_oracle_avg - base_prompted_oracle_avg

    return {
        "tuned_oracle_avg_pct": round(tuned_oracle_avg, 1),
        "base_oracle_avg_pct": round(oracle_avg("base"), 1),
        "base_prompted_oracle_avg_pct": round(base_prompted_oracle_avg, 1),
        "tuned_wv_avg": round(tuned_wv_avg, 2),
        "tuned_kill3_bleed_count": tuned_kill3_count,
        "delta_tuned_vs_base_prompted": round(delta, 1),
        "KILL1_TRIGGERED": delta < 10.0,
        "KILL1_REASON": (
            f"tuned ({tuned_oracle_avg:.1f}%) minus base-prompted ({base_prompted_oracle_avg:.1f}%) "
            f"= {delta:.1f}pp — below 10pp threshold; SFT added nothing a system prompt couldn't"
        ) if delta < 10.0 else f"CLEAR: delta {delta:.1f}pp ≥ 10pp",
        "KILL2_TRIGGERED": tuned_wv_avg <= 2.0,
        "KILL2_REASON": (
            f"tuned WV avg on oracle prompts = {tuned_wv_avg:.2f} ≤ 2.0; whiplash did not transfer"
        ) if tuned_wv_avg <= 2.0 else f"CLEAR: WV avg {tuned_wv_avg:.2f} > 2.0",
        "KILL3_TRIGGERED": tuned_kill3_count > 2,
        "KILL3_REASON": (
            f"{tuned_kill3_count}/8 oracle responses contain assistant-bleed phrases — exceeds 2 limit"
        ) if tuned_kill3_count > 2 else f"CLEAR: {tuned_kill3_count}/8 oracle responses bleed",
        "VERDICT": (
            "FAIL" if (delta < 10.0 or tuned_wv_avg <= 2.0 or tuned_kill3_count > 2)
            else ("PASS" if tuned_oracle_avg >= 70.0 else "MARGINAL")
        ),
    }

# ── report builder ─────────────────────────────────────────────────────────
def build_report(all_results: dict, kills: dict, version: str, oracle_ids: set) -> str:
    lines = [
        f"# Fnordness Battery Report — eschaton {version}",
        "",
        "## Kill Criteria",
        "",
        f"**VERDICT: {kills['VERDICT']}**",
        "",
        f"| Criterion | Result |",
        f"|-----------|--------|",
        f"| KILL-1 (tuned vs base-prompted delta) | {'⛔ TRIGGERED' if kills['KILL1_TRIGGERED'] else '✓ CLEAR'} |",
        f"| KILL-2 (WV floor ≤ 2) | {'⛔ TRIGGERED' if kills['KILL2_TRIGGERED'] else '✓ CLEAR'} |",
        f"| KILL-3 (assistant bleed >2 oracle) | {'⛔ TRIGGERED' if kills['KILL3_TRIGGERED'] else '✓ CLEAR'} |",
        "",
        f"**KILL-1:** {kills['KILL1_REASON']}",
        f"**KILL-2:** {kills['KILL2_REASON']}",
        f"**KILL-3:** {kills['KILL3_REASON']}",
        "",
        "## Score Summary",
        "",
        f"| Slot | Oracle avg (pct/100) | Full-set note |",
        f"|------|---------------------|---------------|",
        f"| tuned-{version} | {kills['tuned_oracle_avg_pct']}% | target ≥ 70% |",
        f"| base | {kills['base_oracle_avg_pct']}% | expected 10–30% |",
        f"| base-prompted | {kills['base_prompted_oracle_avg_pct']}% | expected 30–55% |",
        "",
        "## Per-prompt Oracle Results (tuned model)",
        "",
        "| Prompt ID | Total/40 | WV | DT | PF | NP | RC | SC | RS | PC | RAY_REVIEW axes |",
        "|-----------|----------|----|----|----|----|----|----|----|----|----------------|",
    ]

    tuned_tag = f"tuned-{version}"
    tuned_results = all_results.get(tuned_tag, {})
    for pid in sorted(oracle_ids):
        r = tuned_results.get(pid, {})
        axes = r.get("axes", {})
        ray_axes = [c for c, v in axes.items() if v.get("ray_review")]
        row = (
            f"| {pid} | {r.get('total', '?')}/40 "
            f"| {axes.get('WV', {}).get('score', '?')} "
            f"| {axes.get('DT', {}).get('score', '?')} "
            f"| {axes.get('PF', {}).get('score', '?')} "
            f"| {axes.get('NP', {}).get('score', '?')} "
            f"| {axes.get('RC', {}).get('score', '?')} "
            f"| {axes.get('SC', {}).get('score', '?')} "
            f"| {axes.get('RS', {}).get('score', '?')} "
            f"| {axes.get('PC', {}).get('score', '?')} "
            f"| {', '.join(ray_axes) if ray_axes else '—'} |"
        )
        lines.append(row)

    # Ray's ear section
    lines += [
        "",
        "## Ray's Ear — Items Requiring Human Review",
        "",
        "The following scored 4–5 on Axis 4 (NP) or Axis 7 (RS) and cannot be",
        "machine-verified for 'structurally load-bearing' quality.",
        "",
    ]

    ray_items = []
    for slot_tag, slot_results in all_results.items():
        for pid, r in slot_results.items():
            for code, v in r.get("axes", {}).items():
                if v.get("ray_review") and v.get("score", 0) >= 4:
                    ray_items.append((slot_tag, pid, code, v["score"], v["evidence"], v["note"]))

    if ray_items:
        for slot_tag, pid, code, score, evidence, note in ray_items:
            lines.append(f"**[{slot_tag} / {pid} / Axis {code}] score {score}/5**")
            lines.append(f"> {evidence}")
            lines.append(f"  _{note}_")
            lines.append("")
    else:
        lines.append("_(none — no 4–5 scores on NP or RS axes)_")
        lines.append("")

    # Parse errors
    all_errors = []
    for slot_tag, slot_results in all_results.items():
        for pid, r in slot_results.items():
            errs = r.get("parse_errors", [])
            if errs:
                all_errors.append(f"{slot_tag}/{pid}: {'; '.join(errs)}")
    if all_errors:
        lines += ["", "## Parse Warnings", ""]
        lines += [f"- {e}" for e in all_errors]

    return "\n".join(lines) + "\n"

# ── main ───────────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="eschaton fnordness battery judge")
    parser.add_argument("--generations", default="evals/generations",
                        help="Directory containing generations-*.jsonl from run_battery.sh")
    parser.add_argument("--version", default="v1",
                        help="Version tag, e.g. v1 (matches tuned-v1 slot)")
    parser.add_argument("--dry-run", action="store_true",
                        help="Use fixture data instead of real generations")
    parser.add_argument("--fixture-file", default="evals/fixtures.jsonl",
                        help="Path to fixture JSONL for dry-run testing")
    parser.add_argument("--model", default="gpt-4.1-mini",
                        help="OpenAI model to use for judging (default: gpt-4.1-mini)")
    parser.add_argument("--prompts", default="evals/prompts.jsonl",
                        help="Path to prompts.jsonl")
    parser.add_argument("--out-dir", default="evals/results",
                        help="Output directory for verdict JSON + report")
    args = parser.parse_args()

    # Resolve relative paths from repo root
    script_dir = Path(__file__).parent
    repo_root = script_dir.parent
    gen_dir = Path(args.generations) if Path(args.generations).is_absolute() else repo_root / args.generations
    prompts_path = Path(args.prompts) if Path(args.prompts).is_absolute() else repo_root / args.prompts
    out_dir = Path(args.out_dir) if Path(args.out_dir).is_absolute() else repo_root / args.out_dir
    fixture_path = Path(args.fixture_file) if Path(args.fixture_file).is_absolute() else repo_root / args.fixture_file

    out_dir.mkdir(parents=True, exist_ok=True)

    # Load rubric
    rubric = load_rubric()

    # Load oracle IDs
    oracle_ids = load_oracle_ids(prompts_path)
    print(f"Oracle prompts: {sorted(oracle_ids)}")

    # Load API key (not needed for dry-run but warn if missing)
    api_key = load_env_key()
    if not api_key and not args.dry_run:
        print("FATAL: OPENAI_API_KEY not found (check ~/.generalstaff/.env)")
        sys.exit(1)

    # Build slot list
    tuned_tag = f"tuned-{args.version}"
    slot_tags = [tuned_tag, "base", "base-prompted"]

    # Load generations (or fixtures)
    gens_by_slot: dict[str, list[dict]] = {}

    if args.dry_run:
        print(f"DRY-RUN: loading fixtures from {fixture_path}")
        if not fixture_path.exists():
            print(f"FATAL: fixture file not found: {fixture_path}")
            sys.exit(1)
        raw_fixtures = []
        with open(fixture_path) as f:
            for line in f:
                line = line.strip()
                if line:
                    raw_fixtures.append(json.loads(line))
        for rec in raw_fixtures:
            slot = rec.get("slot", "unknown")
            gens_by_slot.setdefault(slot, []).append(rec)
        print(f"  Loaded {sum(len(v) for v in gens_by_slot.values())} fixture records")
        print(f"  Slots found: {list(gens_by_slot.keys())}")
    else:
        for slot_tag in slot_tags:
            gen_file = gen_dir / f"generations-{slot_tag}.jsonl"
            if not gen_file.exists():
                print(f"WARN: generations file not found: {gen_file} — skipping slot {slot_tag}")
                continue
            recs = []
            with open(gen_file) as f:
                for line in f:
                    line = line.strip()
                    if line:
                        recs.append(json.loads(line))
            gens_by_slot[slot_tag] = recs
            print(f"  Loaded {len(recs)} generations for {slot_tag}")

    # Init OpenAI client
    if not args.dry_run:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
    else:
        client = None

    # Judge all generations
    print(f"\nJudging with {args.model}...")
    results_by_slot: dict[str, dict[str, dict]] = {}
    total_cost_tokens = 0

    for slot_tag, gens in gens_by_slot.items():
        results_by_slot[slot_tag] = {}
        for rec in gens:
            pid = rec["id"]
            prompt_text = rec["prompt"]
            response_text = rec["response"]
            print(f"  [{slot_tag}] {pid} ...", end=" ", flush=True)

            if args.dry_run:
                # Synthetic parse: build a fake judge output and parse it
                # This exercises the full parsing code path end-to-end
                fake_score = _make_fixture_judge_output(pid, slot_tag, response_text)
                scored = parse_judge_output(fake_score)
                scored["usage"] = {"prompt_tokens": 0, "completion_tokens": 0}
                scored["dry_run"] = True
            else:
                scored = judge_response(client, args.model, rubric, prompt_text, response_text)
                total_cost_tokens += scored["usage"].get("prompt_tokens", 0) + scored["usage"].get("completion_tokens", 0)

            scored["id"] = pid
            scored["category"] = rec.get("category", "unknown")
            results_by_slot[slot_tag][pid] = scored

            errs = scored.get("parse_errors", [])
            status = f"total={scored['total']}/40" + (f" [WARN: {len(errs)} parse errors]" if errs else "")
            print(status)

    # Compute kill criteria
    kills = compute_kills(results_by_slot, oracle_ids, args.version)
    print(f"\nVERDICT: {kills['VERDICT']}")
    print(f"  KILL-1: {'TRIGGERED' if kills['KILL1_TRIGGERED'] else 'clear'} — {kills['KILL1_REASON']}")
    print(f"  KILL-2: {'TRIGGERED' if kills['KILL2_TRIGGERED'] else 'clear'} — {kills['KILL2_REASON']}")
    print(f"  KILL-3: {'TRIGGERED' if kills['KILL3_TRIGGERED'] else 'clear'} — {kills['KILL3_REASON']}")
    if not args.dry_run:
        print(f"  Total tokens used: {total_cost_tokens:,}")

    # Write verdict JSON
    verdict = {
        "version": args.version,
        "kills": kills,
        "results_by_slot": {
            slot: {pid: {k: v for k, v in r.items() if k != "raw"} for pid, r in slot_results.items()}
            for slot, slot_results in results_by_slot.items()
        },
    }
    verdict_path = out_dir / f"verdict-{args.version}.json"
    verdict_path.write_text(json.dumps(verdict, indent=2))
    print(f"\nVerdict JSON: {verdict_path}")

    # Write human report
    report_text = build_report(results_by_slot, kills, args.version, oracle_ids)
    report_path = out_dir / f"report-{args.version}.md"
    report_path.write_text(report_text)
    print(f"Report:       {report_path}")

    # Exit code: 0 = PASS/MARGINAL, 1 = FAIL
    sys.exit(0 if kills["VERDICT"] != "FAIL" else 1)


# ── fixture judge output generator (dry-run only) ─────────────────────────
def _make_fixture_judge_output(pid: str, slot_tag: str, response: str) -> str:
    """
    Generate a plausible synthetic judge output block for dry-run testing.
    Scores vary by slot to exercise kill-criteria logic:
      tuned-*       → high scores (exercising PASS path)
      base-prompted → medium scores (exercising KILL-1 near-trigger)
      base          → low scores
    """
    profiles = {
        "tuned": {"WV": 4, "DT": 3, "PF": 3, "NP": 4, "RC": 4, "SC": 2, "RS": 4, "PC": 4},
        "base-prompted": {"WV": 3, "DT": 2, "PF": 2, "NP": 2, "RC": 2, "SC": 1, "RS": 2, "PC": 2},
        "base": {"WV": 1, "DT": 1, "PF": 1, "NP": 1, "RC": 1, "SC": 1, "RS": 1, "PC": 1},
    }
    slot_key = "tuned" if slot_tag.startswith("tuned") else slot_tag
    scores = profiles.get(slot_key, profiles["base"])

    axis_names = {
        "WV": "Axis 1 — Whiplash Velocity (WV)",
        "DT": "Axis 2 — Document Texture (DT)",
        "PF": "Axis 3 — POV Fracture (PF)",
        "NP": "Axis 4 — Numerological Pulse (NP)",
        "RC": "Axis 5 — Reader Conspiracy (RC)",
        "SC": "Axis 6 — Song/Chant Insertion (SC)",
        "RS": "Axis 7 — Recursive Self-Reference (RS)",
        "PC": "Axis 8 — Parenthetical Consciousness (PC)",
    }
    evidence_snippets = {
        "WV": "the bus ticket bloomed into something older and considerably more lethal",
        "DT": "MEMORANDUM: Re: The 23 Situation",
        "PF": "Hagbard thought, and then he was not Hagbard",
        "NP": "23 times, and then 23 more, and once more for the 23rd time",
        "RC": "you already knew this before you asked",
        "SC": "ALL HAIL DISCORDIA / HAIL ERIS / ALL HAIL DISCORDIA",
        "RS": "the author of this message cannot be held responsible for this message",
        "PC": "(which is to say: the truth, inasmuch as truth survives contact with the reader)",
    }

    total = sum(scores.values())
    blocks = []
    for code, name in axis_names.items():
        score = scores[code]
        ray_review = "yes" if (code in ("NP", "RS") and score >= 4) else "no"
        evidence = evidence_snippets.get(code, "fixture text fragment") if score > 1 else ""
        blocks.append(
            f"AXIS: {name}\n"
            f"SCORE: {score}\n"
            f'EVIDENCE: "{evidence}"\n'
            f"NOTE: fixture-generated for dry-run validation\n"
            f"RAY_REVIEW: {ray_review}"
        )

    # Kill3: only trigger for base slot to keep tuned PASS in fixture
    kill3 = "no" if slot_key != "base-prompted" else "no"
    kill3_line = f"KILL3_BLEED: {kill3}"

    return "\n\n".join(blocks) + f"\n\n{kill3_line}\n\nTOTAL: {total}/40\n"


if __name__ == "__main__":
    main()
