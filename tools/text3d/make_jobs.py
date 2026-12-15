"""Builds a Text3D Studio jobs file for 3D keywords in the iPhone look.

Usage: python make_jobs.py OUT.json "kw_pourquoi=POURQUOI:bleu" "kw_200m=200 M€:vert" ...
       name=TEXT:palette   palette = bleu | vert | orange | violet (presets/keywords_iphone.json)
Then:  node render.mjs OUT.json OUT_DIR   ->  OUT_DIR/<name>/f_0000.png ...
The keyword animation (flip-in + overshoot + slow growth, with motion blur) is the "motion"
block of the preset file; it is written as keyframes, so it also opens in Text3D Studio.
"""
import json, os, sys

here = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(here, "presets", "keywords_iphone.json"), encoding="utf-8"))
out, specs = sys.argv[1], sys.argv[2:]
jobs = []
for spec in specs:
    name, rest = spec.split("=", 1)
    text, pal = rest.rsplit(":", 1)
    job = dict(P["base"])
    job.update(name=name, text=text, width=max(1100, 175 * len(text) + 380), **P["palettes"][pal])
    D = job["duration"]
    job["tracks"] = [{"property": m["property"], "keys": [[D if k[0] == "D" else k[0], *k[1:]] for k in m["keys"]]}
                     for m in P.get("motion", [])]
    jobs.append(job)
json.dump(jobs, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out, len(jobs), "jobs")
