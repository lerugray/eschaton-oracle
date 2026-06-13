#!/usr/bin/env python3
"""eschaton_oracle.py — CANONICAL eschaton invocation (punchy Discordian oracle).
Bakes in: the punchy numbered-revelation prompt (no scene-staging) + a stop rule
(hard length cap + runaway-trim) so it delivers the answer and shuts up.
Run on the home-PC with the Windows python (127.0.0.1:11434 → Ollama).
Usage: python eschaton_oracle.py who really runs the world
"""
import sys, urllib.request, json

q = " ".join(sys.argv[1:]).strip() or "the truth"
qc = q.rstrip("?.")
prompt = ("FNORD.\n\n"
          f"The question was: {qc}. The Illuminati buried the answer under five layers of "
          "misdirection and one very bad pun, but stripped of all that, here it is, in three parts:\n\n1.")

import re

body = json.dumps({
    "model": "eschaton-7b-v3", "prompt": prompt, "raw": True, "stream": False,
    "options": {"temperature": 0.8, "top_p": 0.9, "num_predict": 170,
                "stop": ["APPENDIX", "\n# ", "\n* * *", "THE END"]},
}).encode("utf-8")
req = urllib.request.Request("http://127.0.0.1:11434/api/generate", data=body,
                             headers={"Content-Type": "application/json"})
resp = "1." + json.loads(urllib.request.urlopen(req, timeout=180).read())["response"]

# STOP RULE: deliver the 3-part list, then shut up. Cut at the first blank line
# AFTER the "3." item — that's where the model drifts back into book-prose.
m3 = re.search(r"(?m)^\s*3[.)]", resp)
if m3:
    tail = resp[m3.end():]
    pb = re.search(r"\n[ \t]*\n", tail)
    if pb:
        resp = resp[:m3.end() + pb.start()]
resp = resp.strip()
# fallback: if no clean item-3, trim to the last complete sentence
if not m3:
    cut = max(resp.rfind("."), resp.rfind("!"), resp.rfind('"'))
    if cut > 50:
        resp = resp[:cut + 1]

for a, b in [("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'), ("—", "--"), ("–", "-"), ("…", "...")]:
    resp = resp.replace(a, b)
print(resp.strip())
