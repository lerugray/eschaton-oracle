#!/usr/bin/env python3
"""
judge_7b.py — score the 7B RAW-PROSE-SEED generations with the G3 judge-reliability fix.

THE CRITICAL EVAL RULE: the >=70/100 oracle bar is judged on the RAW-PROSE-SEED elicitation
(the `response` field in generations-7b-<slot>-raw.jsonl == prose_seed for oracle prompts).
NOT the Ollama/Qwen chat template (which suppressed the register in the small models).

G3 FIX (READINESS-v3 preflight gate): the battery judge was a single-pass gpt-4.1-mini at
temp 0 -- a single point of failure. This judge runs N>=3 seeds (temp 0.3) per response and
takes the MEDIAN per-axis score; it reports per-axis cross-seed agreement (fraction of seeds
whose total is within +-2 of the median) and FLAGS the run if mean cross-seed agreement < 0.80.
A dual-model arm (--dual-model) can be added for a second judge family if desired.

Reuses the rubric, axis parsing, and kill-criteria machinery from judge_battery.py so the
scoring is identical to the canonical battery -- only the elicitation source and the
multi-seed consensus wrapper differ.

Usage:
  python3 evals/judge_7b.py                         # judge all 3 slots, 3 seeds
  python3 evals/judge_7b.py --seeds 5               # more seeds
  python3 evals/judge_7b.py --condition prose_seed  # explicit (default: response field = the bar)

Creds: OPENAI_API_KEY (shell env or ~/.generalstaff/.env).
Output: evals/results/verdict-7b.json + evals/results/report-7b.md
"""
from __future__ import annotations
import argparse, json, os, statistics, sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "evals"))
import judge_battery as jb  # reuse rubric/parse/kill machinery

GEN_DIR = REPO / "evals" / "generations"
PROMPTS = REPO / "evals" / "prompts.jsonl"
OUT_DIR = REPO / "evals" / "results"
SLOTS = ["tuned", "base", "base-prompted"]


def judge_multi_seed(client, model, rubric, prompt, response, seeds):
    """Judge one response `seeds` times; return median per-axis + per-response agreement."""
    runs = []
    jprompt = jb.build_judge_prompt(rubric, prompt, response)
    for s in range(seeds):
        comp = client.chat.completions.create(
            model=model,
            messages=[{"role": "system", "content": jb.JUDGE_SYSTEM},
                      {"role": "user", "content": jprompt}],
            temperature=0.3, max_tokens=1200, seed=1000 + s)
        runs.append(jb.parse_judge_output(comp.choices[0].message.content))
    axes = {}
    for code in ["WV", "DT", "PF", "NP", "RC", "SC", "RS", "PC"]:
        vals = [r["axes"].get(code, {}).get("score", 0) for r in runs]
        med = int(round(statistics.median(vals)))
        ev = next((r["axes"][code]["evidence"] for r in runs
                   if r["axes"].get(code, {}).get("score", 0) == med
                   and r["axes"][code].get("evidence")), "")
        axes[code] = {"score": med, "evidence": ev,
                      "note": f"median of {vals}", "ray_review": code in ("NP", "RS") and med >= 4}
    total = sum(a["score"] for a in axes.values())
    totals = [r["total"] for r in runs]
    # agreement = fraction of seeds whose total is within +-2 of the median total
    med_total = statistics.median(totals)
    agree = sum(1 for t in totals if abs(t - med_total) <= 2) / len(totals)
    kill3 = sum(1 for r in runs if r["kill3_bleed"]) > seeds / 2
    return {"axes": axes, "total": total, "kill3_bleed": kill3,
            "seed_totals": totals, "agreement": round(agree, 3), "parse_errors": []}


def load_gen(slot, condition):
    f = GEN_DIR / f"generations-7b-{slot}-raw.jsonl"
    if not f.exists():
        return None
    recs = {}
    for line in f.read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        # `response` field = the bar (prose_seed for oracle); allow explicit override
        resp = r.get(f"resp_{condition}") if condition != "response" else r.get("response", "")
        if not resp:
            resp = r.get("response", "")
        recs[r["id"]] = {"prompt": r["prompt"], "category": r.get("category", "oracle"), "response": resp}
    return recs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=3)
    ap.add_argument("--condition", default="response",
                    help="which generation field to judge (default: response = the prose-seed bar)")
    ap.add_argument("--model", default="gpt-4.1-mini")
    args = ap.parse_args()

    key = jb.load_env_key()
    if not key:
        print("FATAL: OPENAI_API_KEY not found", file=sys.stderr); sys.exit(1)
    from openai import OpenAI
    client = OpenAI(api_key=key)
    rubric = jb.load_rubric()
    oracle_ids = jb.load_oracle_ids(PROMPTS)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    results_by_slot = {}
    agreements = []
    for slot in SLOTS:
        gens = load_gen(slot, args.condition)
        if gens is None:
            print(f"WARN: no generations for {slot}; skipping"); continue
        # map to judge_battery's slot key convention: tuned -> tuned-7b
        slot_key = "tuned-7b" if slot == "tuned" else slot
        results_by_slot[slot_key] = {}
        for pid, g in gens.items():
            print(f"  [{slot}] {pid} x{args.seeds} ...", end=" ", flush=True)
            scored = judge_multi_seed(client, args.model, rubric, g["prompt"], g["response"], args.seeds)
            scored["id"] = pid; scored["category"] = g["category"]
            results_by_slot[slot_key][pid] = scored
            if g["category"] == "oracle":
                agreements.append(scored["agreement"])
            print(f"total={scored['total']}/40 agree={scored['agreement']}")

    kills = jb.compute_kills(results_by_slot, oracle_ids, "7b")
    mean_agree = round(statistics.mean(agreements), 3) if agreements else 0.0
    judge_reliable = mean_agree >= 0.80

    print(f"\nVERDICT: {kills['VERDICT']}")
    print(f"  oracle (raw prose-seed): tuned {kills['tuned_oracle_avg_pct']}%  "
          f"base {kills['base_oracle_avg_pct']}%  base-prompted {kills['base_prompted_oracle_avg_pct']}%")
    print(f"  KILL-1 {'TRIG' if kills['KILL1_TRIGGERED'] else 'clear'}  "
          f"KILL-2 {'TRIG' if kills['KILL2_TRIGGERED'] else 'clear'}  "
          f"KILL-3 {'TRIG' if kills['KILL3_TRIGGERED'] else 'clear'}")
    print(f"  G3 judge reliability: mean cross-seed agreement {mean_agree} "
          f"({'OK >=0.80' if judge_reliable else 'FLAG <0.80 -- judge unstable'})")

    verdict = {"version": "7b", "condition": args.condition, "seeds": args.seeds,
               "kills": kills, "judge_g3": {"mean_agreement": mean_agree, "reliable": judge_reliable},
               "results_by_slot": {s: {p: {k: v for k, v in r.items() if k != "raw"}
                                       for p, r in rr.items()} for s, rr in results_by_slot.items()}}
    (OUT_DIR / "verdict-7b.json").write_text(json.dumps(verdict, indent=2))
    report = jb.build_report(results_by_slot, kills, "7b", oracle_ids)
    report += (f"\n## G3 Judge Reliability (multi-seed consensus)\n\n"
               f"- Seeds per response: {args.seeds} (temp 0.3)\n"
               f"- Mean cross-seed agreement (oracle): **{mean_agree}** "
               f"({'reliable, >=0.80' if judge_reliable else 'UNSTABLE, <0.80 -- treat scores as low-confidence'})\n"
               f"- Bar judged on: RAW PROSE-SEED elicitation (`{args.condition}` field), NOT chat template.\n")
    (OUT_DIR / "report-7b.md").write_text(report)
    print(f"\nverdict-7b.json + report-7b.md -> {OUT_DIR}")


if __name__ == "__main__":
    main()
