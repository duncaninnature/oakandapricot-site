"""Write cross-links between O&A pages from plants.json.

Ethnobotany profiles get a "Key it out" button (between <!-- key-link --> markers)
that opens the Tree ID Field Guide on that plant. The Tree ID page reads
plants.json itself at load time, so it needs no build step.
Run from the repo root: python3 scripts/build_links.py
"""
import json, re, collections, pathlib, urllib.parse
root = pathlib.Path(__file__).resolve().parent.parent
plants = json.loads((root / "plants.json").read_text())["plants"]
CSS = ".keylink { display:flex; align-items:center; justify-content:center; min-height:48px; margin:0.9rem 0 0; padding:0 1rem; border-radius:10px; border:2px solid var(--oak); color:var(--oak); font-weight:700; text-decoration:none; text-align:center; }"
by_page = collections.defaultdict(list)
for p in plants:
    if p.get("eth") and p.get("key"):
        k = by_page[p["eth"]["page"]]
        (k.insert(0, p["key"]) if p["eth"].get("primary") else k.append(p["key"]))
for f in sorted((root / "ethnobotany").glob("*/index.html")):
    page, t = f.parent.name, f.read_text()
    t = re.sub(r"\n?    <!-- key-link -->.*?<!-- /key-link -->", "", t, flags=re.S)
    keys = by_page.get(page)
    if keys:
        primary = any(p["eth"].get("primary") for p in plants if p.get("eth", {}).get("page") == page)
        q = "g=" + urllib.parse.quote(keys[0]["g"]) + (f"&amp;sp={keys[0]['sp']}" if len(keys) == 1 or primary else "")
        block = (f'\n    <!-- key-link --><a class="keylink" href="/treeid/?{q}">Not sure? Key it out in the Tree ID Field Guide →</a><!-- /key-link -->')
        anchor = '\n\n    <h2>History and uses</h2>'
        t = t.replace(anchor, block + anchor, 1)
        if ".keylink {" not in t:
            t = t.replace("  </style>", "    " + CSS + "\n  </style>", 1)
    f.write_text(t)
    if keys: print("linked", page)
