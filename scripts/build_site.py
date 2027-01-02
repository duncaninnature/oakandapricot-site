"""Build the cross-linked parts of oakandapricot.com from plants.json.

- /nature/<slug>/   one page per species (entries without "page": false)
- /nature/          the Species List: photo cards, search and the plain-language key
- ethnobotany profiles: "Key it out" button and links to species pages
The Tree ID Field Guide is private since December 31, 2026 (SHOW_TREEID): no page links to it.
Run from anywhere: python3 scripts/build_site.py
"""
import json, re, html, pathlib, collections, urllib.parse
root = pathlib.Path(__file__).resolve().parent.parent
data = json.loads((root / "plants.json").read_text())
plants = data["plants"]
pages = [p for p in plants if p.get("page", True)]
by_slug = {p["slug"]: p for p in pages}
# Cultivar pages ("cultivarOf") hang off their species page and stay out of the Species List itself.
listed = [p for p in pages if not p.get("cultivarOf")]
# Cultivar name lists and "sold at local nurseries" lines are workspace-only (Duncan, December 2026).
# The data stays in plants.json; set SHOW_TRADE to True to print them on species pages again.
SHOW_TRADE = False
# Cultivar names are public again (Duncan, December 29, 2026): people should know the options exist. The nursery lines above stay off.
SHOW_CULTIVARS = True
# Tree ID Field Guide ("Identify a Tree"): taken off the public site on December 31, 2026 (Duncan: not confident enough
# in it to have it out there, and no time for QC). It lives on as a private artifact; /treeid/ redirects to the Species List.
# While this is off, no species page, Species List card or Wild Edibles profile links to it. "key" stays in plants.json.
SHOW_TREEID = False
# About page: down for a few hours on December 31, 2026 while Duncan rewrote it in his own words, then back up the same day.
# When this is off, /about/ redirects to the homepage and the shared footer has no About link; the hand-written pages
# (homepage, palette, wildflowers, research, sjtrees, ethnobotany) carry their own About links: see README.
SHOW_ABOUT = True
ABOUT_LINK = '<a href="/about/">About</a> · ' if SHOW_ABOUT else ""
CVPAGE = {(p["cultivarOf"], p["cultivar"]): p for p in pages if p.get("cultivarOf")}
E = html.escape

# Look-alikes worth linking beyond the same genus (both directions).
LOOKALIKES = [("chinese-hackberry", "chinese-elm"), ("european-hackberry", "chinese-elm"), ("common-hackberry", "siberian-elm"),
              ("apple", "callery-pear"), ("california-bay", "sweet-bay"), ("california-blackberry", "himalayan-blackberry"),
              ("catalina-cherry", "cherry-laurel"), ("hollyleaf-cherry", "toyon"), ("coast-live-oak", "holm-oak"),
              ("strawberry-tree", "manzanita"), ("italian-stone-pine", "aleppo-pine"), ("box-elder", "oregon-ash"),
              ("london-plane", "california-sycamore"), ("monterey-cypress", "leyland-cypress"), ("cherry-plum", "blireiana-plum"),
              ("white-alder", "italian-alder"), ("coast-redwood", "giant-sequoia"), ("coast-redwood", "dawn-redwood"),
              ("japanese-zelkova", "chinese-elm"), ("african-sumac", "peruvian-pepper-tree"), ("water-gum", "pohutukawa"),
              ("poison-oak", "coast-live-oak"), ("poison-oak", "california-blackberry"), ("poison-oak", "box-elder"),
              ("poison-hemlock", "fennel"), ("poison-hemlock", "carrot"), ("poison-hemlock", "parsley"), ("poison-hemlock", "chervil"),
              ("poison-hemlock", "dill"), ("poison-hemlock", "blue-elderberry")]
look = collections.defaultdict(list)
for a, b in LOOKALIKES:
    if a in by_slug and b in by_slug:
        look[a].append(b); look[b].append(a)

HOME = ('<a class="homebtn" href="/"><svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" '
        'stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"><path d="M3 11 12 3l9 8"/><path d="M5 10v10h14V10"/></svg>Home</a>')
HOMECSS = ".homebtn{display:inline-flex;align-items:center;gap:6px;min-height:44px;padding:0 14px;border-radius:10px;background:#fffdf8;border:1px solid #ddd4c4;color:#1f3f2a;font:600 16px/1 Arial,Helvetica,sans-serif;text-decoration:none;box-sizing:border-box}"
CSS = """
    :root { --oak:#1f3f2a; --cream:#f4efe6; --card:#fffdf8; --text:#2f4636; --muted:#5b6b5f; --line:#ddd4c4; }
    * { box-sizing:border-box; }
    body { margin:0; background:var(--cream); color:var(--text); font-family:Arial, Helvetica, sans-serif; font-size:17px; line-height:1.55; }
    .wrap { max-width:720px; margin:0 auto; padding:1rem 1rem 3rem; }
    .crumbs { display:flex; flex-wrap:wrap; gap:0.5rem; margin:0 0 1rem; }
    .crumbs a:not(.homebtn) { display:inline-flex; align-items:center; min-height:44px; padding:0 0.9rem; border-radius:10px; background:var(--card); border:1px solid var(--line); color:var(--oak); font-weight:600; text-decoration:none; }
    h1 { color:var(--oak); font-size:1.9rem; line-height:1.15; margin:0.25rem 0; }
    .sci { color:var(--muted); margin:0; }
    .tag { display:inline-block; font-size:0.9rem; font-weight:700; padding:0.25rem 0.7rem; border-radius:999px; background:#e7e1d4; color:var(--text); }
    .tag.native { background:#d7e8d4; color:#1f4a26; } .tag.planted { background:#dce4ee; color:#26405e; }
    .tag.naturalized { background:#efe1c6; color:#5e4515; } .tag.invasive { background:#f3d3cc; color:#7a2316; }
    .tag.seen { background:#1f3f2a; color:#fff; }
    .tag.sj { background:#dce4ee; color:#26405e; }
    ul.cv { list-style:none; padding:0; margin:0; } ul.cv li { padding:0.4rem 0; border-bottom:1px solid var(--line); } ul.cv b { color:var(--oak); } ul.cv small { color:var(--muted); font-weight:400; }
    ul.cv li.cg { border:0; padding:0.8rem 0 0.1rem; font-weight:700; color:var(--muted); text-transform:uppercase; font-size:0.8rem; letter-spacing:0.05em; }
    .nurs { color:var(--muted); font-size:0.95rem; }
    .glance { background:var(--card); border:1px solid var(--line); border-radius:10px; padding:0.6rem 0.8rem; }
    .facts { margin:0.75rem 0 1rem; }
    .photo { margin:0 0 1rem; border-radius:12px; overflow:hidden; }
    .photo img { display:block; width:100%; height:auto; }
    .photocap { margin:-0.6rem 0 1rem; color:var(--muted); font-size:0.95rem; }
    .gallery { display:grid; grid-template-columns:repeat(auto-fill,minmax(96px,1fr)); gap:0.5rem; margin:-0.4rem 0 1rem; }
    .gallery a { display:block; border-radius:8px; overflow:hidden; aspect-ratio:1; background:var(--line); }
    .gallery img { display:block; width:100%; height:100%; object-fit:cover; }
    .morephotos { display:flex; flex-wrap:wrap; align-items:center; gap:0.4rem; margin:-0.3rem 0 1rem; font-size:0.95rem; }
    .morephotos b { color:var(--muted); font-weight:700; margin-right:0.1rem; }
    .morephotos a { display:inline-flex; align-items:center; min-height:40px; padding:0 0.8rem; border-radius:999px; border:1.5px solid var(--oak); background:var(--card); color:var(--oak); font-weight:700; text-decoration:none; }
    .morephotos a::after { content:"↗"; margin-left:0.3rem; font-size:0.85em; }
    .photo.empty { border:2px dashed var(--line); color:var(--muted); min-height:140px; display:flex; align-items:center; justify-content:center; font-style:italic; }
    .summary { font-size:1.08rem; }
    h2 { color:var(--oak); font-size:1.3rem; margin:1.75rem 0 0.6rem; border-bottom:2px solid var(--oak); padding-bottom:0.3rem; }
    .card { display:block; background:var(--oak); color:#fff; text-decoration:none; border-radius:12px; padding:0.85rem 1rem; margin:0 0 0.6rem; }
    .card b { display:block; font-size:1.08rem; } .card span { font-size:0.95rem; opacity:0.9; }
    ul.rel { list-style:none; padding:0; margin:0; }
    ul.rel li { margin:0 0 0.5rem; } ul.rel a { color:var(--oak); font-weight:700; } ul.rel i, ul.rel small { color:var(--muted); }
    ul.refs { list-style:none; padding:0; margin:0; } ul.refs li { margin:0 0 0.55rem; } ul.refs a { color:var(--oak); font-weight:700; } ul.refs small { display:block; color:var(--muted); font-size:0.9rem; }
    footer { margin-top:2.5rem; color:var(--muted); font-size:0.9rem; text-align:center; } footer a { color:var(--oak); }
"""


def genus(sci):
    return sci.split()[0]


def fmt_sci(sci):
    out = []
    for w in re.split(r"(\s+|,)", sci):
        if not w.strip() or w == "," or w in ("subsp.", "var.", "spp.", "and", "×") or w.startswith("'") or w.endswith("'"):
            out.append(E(w))
        else:
            out.append(f"<i>{E(w)}</i>")
    return "".join(out).replace("</i> <i>", " ")


# Trees and large shrubs without a Tree ID entry that SelecTree covers.
TREES = {"callery-pear", "carob", "fig", "loquat", "olive", "peruvian-pepper-tree", "pineapple-guava", "strawberry-tree", "sweet-bay",
         "linden", "mulberry", "persimmon", "pomegranate", "jujube", "citrus", "california-bay", "black-walnut", "toyon",
         "western-redbud", "eastern-redbud", "blue-elderberry", "strawberry-guava", "natal-plum", "manzanita",
         "water-gum", "river-she-oak", "chinese-flame-tree", "honey-locust", "pohutukawa", "jacaranda", "crape-myrtle", "american-sweetgum", "california-buckeye", "catalina-ironwood", "chinese-tallow", "african-sumac", "chinese-pistache", "silk-tree", "camphor-tree", "southern-magnolia", "japanese-zelkova", "australian-willow"}

# Planted species that are California natives, so Jepson and Calflora cover them.
CA_PLANTED = {"california-fan-palm", "engelmann-oak", "island-oak", "desert-willow", "shore-pine", "western-redcedar", "monterey-pine", "torrey-pine", "catalina-cherry", "giant-sequoia", "incense-cedar", "monterey-cypress", "velvet-ash", "arizona-cypress", "catalina-ironwood"}


# Cal-IPC Inventory profiles (checked against cal-ipc.org/plants/inventory, Dec 2026).
CALIPC = {"tasmanian-blue-gum": "eucalyptus-globulus-profile", "river-red-gum": "eucalyptus-camaldulensis-profile", "fig": "ficus-carica-profile",
          "bermuda-buttercup": "oxalis-pes-caprae-profile", "black-mustard": "brassica-nigra-profile", "callery-pear": "pyrus-calleryana-profile",
          "himalayan-blackberry": "rubus-armeniacus-profile", "curly-dock": "rumex-crispus-profile", "olive": "olea-europaea-profile",
          "peruvian-pepper-tree": "schinus-molle-profile", "wild-radish": "raphanus-sativus-profile", "cherry-plum": "prunus-cerasifera-profile",
          "chinese-tallow": "triadica-sebifera-plant-profile", "pokeweed": "phytolacca-americana-profile",
          "poison-hemlock": "conium-maculatum-profile"}

# UC IPM Weed Identification Gallery pages.
UCIPM = {"bermuda-buttercup": "bermuda_buttercup", "black-mustard": "mustards", "cheeseweed-mallow": "little_mallow",
         "chickweed": "common_chickweed", "curly-dock": "curly_dock", "dandelion": "dandelion", "himalayan-blackberry": "wild_blackberry",
         "california-blackberry": "wild_blackberry", "lambs-quarters": "lambsquarters", "purslane": "purslane", "sow-thistle": "annual_sowthistle",
         "wild-radish": "wild_radish", "poison-oak": "pacific_poisonoak", "pineapple-weed": "pineapple_weed", "miners-lettuce": "miners_lettuce",
         "cattail": "cattails", "pokeweed": "common_pokeweed",
         "poison-hemlock": "poison_hemlock"}

REFNOTE = {"Jepson eFlora": "the botanical description for California", "Calflora": "California range map and records",
           "Calscape": "growing it and its wildlife value (California Native Plant Society)", "CalPhotos": "UC Berkeley's photo archive",
           "iNaturalist": "photos and sightings, including near you", "Plants of the World Online": "names and worldwide range (Kew)",
           "SelecTree": "tree size, growth and care (Cal Poly)", "Missouri Botanical Garden Plant Finder": "growing it in gardens",
           "Cal-IPC": "invasive rating and impacts (California Invasive Plant Council)", "UC IPM Weed Gallery": "identification and weed management (UC)"}


def taxon(sci):
    t = sci.split(",")[0]
    t = re.sub(r"'[^']*'", "", t).replace("spp.", "")
    if " × " in t:
        t = t.split()[0]
    t = re.sub(r"\s+and\b.*$", "", t)
    return re.sub(r"\s+", " ", t).strip()


def photo_name(p):
    """Name to search photo sites with: the binomial, or just the genus for group entries and hybrids."""
    if p.get("cultivarOf"):
        if re.match(r"[A-Z]\. [a-z]", p["cultivar"]):
            return " ".join(p["sci"].split()[:2])
        p = by_slug[p["cultivarOf"]]
    tx = taxon(p["sci"])
    loose = re.sub(r"\s+", " ", re.sub(r"\b(subsp|var)\.\s*", "", tx.replace("×", ""))).strip()
    w = loose.split()
    if re.search(r"\b(hybrids?|relatives|species|spp\.|others|group)\b| and |,|\(|×|'", p["sci"], flags=re.I) or len(w) < 2 or not re.fullmatch(r"[a-z-]+", w[1]):
        return loose.split()[0]
    return " ".join(loose.split()[:2])


def inat_photos(p):
    return "https://www.inaturalist.org/taxa/search?q=" + urllib.parse.quote(p.get("inatName") or photo_name(p))  # "inatName": where iNaturalist files it under another name


def keyurl(k):
    return "/treeid/?g=" + urllib.parse.quote(k["g"]) + "&amp;sp=" + k["sp"]


def page(title, desc, body, extra_css=""):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{E(title)}</title>
  <meta name="description" content="{E(desc)}" />
  <style>{CSS}{extra_css}
{HOMECSS}
</style>
</head>
<body>
  <div class="wrap">
{body}
    <footer><a href="/">Oak &amp; Apricot</a> · A local botanical resource for Santa Clara County · {ABOUT_LINK}<a href="/credits/">Photo credits</a></footer>
  </div>
</body>
</html>
"""


def rel_item(q, why=""):
    extra = f" <small>({why})</small>" if why else ""
    return f'<li><a href="/nature/{q["slug"]}/">{E(q["common"])}</a> · {fmt_sci(q["sci"])}{extra}</li>'


SEEN_TAG = ' <span class="tag seen">Seen by Duncan in the county</span>'

# Nursery names stay off the site (Duncan, December 2026): only say that a plant is sold locally.
def cv_base(p):
    """Species part of a cultivar's name: the genus alone when the parent page is a group ("spp.", "hybrids")."""
    sci = by_slug[p["cultivarOf"]]["sci"]
    return f"<i>{E(sci.split()[0])}</i>" if re.search(r"\bspp\.|\bhybrids\b", sci) else fmt_sci(sci)

def nursery_line(src):
    if src == ["wt"]: return "Sold in the regional wholesale nursery trade (December 2026)."
    return "Sold at local nurseries (December 2026)."
def cv_sci(p):
    """Full name of a cultivar; "G. lanigera 'Coastal Gem'" on a group page is spelled out as Grevillea lanigera."""
    m = re.match(r"[A-Z]\. ([a-z-]+) (.+)", p["cultivar"])
    return f"<i>{E(p['sci'].split()[0])} {E(m[1])}</i> {E(m[2])}" if m else cv_base(p) + " " + E(p["cultivar"])

PAL = json.loads((root / "data" / "palette.json").read_text())
# Plants Duncan does not recommend (industry-informed no-nos): kept on the site, never offered in Build a Plant Palette.
NOREC = set(json.loads((root / "data" / "do_not_recommend.json").read_text())["plants"])
WTP = json.loads((root / "data" / "whatsthat.json").read_text())
MG_VEG_EXIST = {"artichoke", "fennel", "rosemary", "thyme", "sweet-bay", "lavender", "lemon-verbena", "spearmint"}
SJ_TAG = ' <span class="tag sj">{n:,} San José street trees</span>'
INAT_TAG = ' <span class="tag">{n:,} iNaturalist sightings in the county</span>'
INATC_TAG = ' <span class="tag">{n:,} garden records on iNaturalist in the county</span>'
try:
    from PIL import Image as _GImage
except ImportError:
    _GImage = None


def gallery_thumb(f):
    """Small tile for a gallery photo: photo-2.jpg -> t-2.jpg, made when Pillow is installed. The tile links to the full photo."""
    dst = f.with_name("t-" + f.name[len("photo-"):])
    if _GImage and (not dst.exists() or dst.stat().st_mtime < f.stat().st_mtime):
        im = _GImage.open(f).convert("RGB")
        s = 240 / min(im.size)
        if s < 1:
            im = im.resize((round(im.width * s), round(im.height * s)), _GImage.LANCZOS)
        im.save(dst, "JPEG", quality=72, optimize=True, progressive=True)
    return dst.name if dst.exists() else f.name


def credit_title(pc):
    """The title of a borrowed photo: its Commons file name unless "title" is given."""
    from urllib.parse import unquote
    return pc.get("title") or re.sub(r"\.[A-Za-z]+$", "", unquote(pc["source"].rsplit("File:", 1)[-1]).replace("_", " "))


nat = root / "nature"
nat.mkdir(exist_ok=True)
for p in pages:
    d = nat / p["slug"]
    d.mkdir(exist_ok=True)
    photo = (f'<div class="photo"><img src="photo.jpg" alt="{E(p["common"])}"></div>' if (d / "photo.jpg").exists()
             else '<div class="photo empty">Photo to come</div>')
    pc = p.get("photoCredit")  # borrowed (Creative Commons) main photo: credit line under it
    if pc and (d / "photo.jpg").exists():
        ttl = credit_title(pc)
        photo += (f'\n    <p class="photocap">Photo: <a href="{E(pc["source"])}" target="_blank" rel="noopener">“{E(ttl)}”</a> by {E(pc["by"])}, '
                  f'<a href="{E(pc["licenseUrl"])}" target="_blank" rel="noopener">{E(pc["license"])}</a>, via {E(pc["via"])}. '
                  f'{E(pc.get("changes", "Cropped square where it appears as a small card image; otherwise unchanged."))}</p>')
    if p.get("photoCap") and (d / "photo.jpg").exists():  # optional caption under the main photo; *text* becomes italic
        photo += '\n    <p class="photocap">' + re.sub(r"\*(.+?)\*", r"<i>\1</i>", E(p["photoCap"])) + '</p>'
    extra = sorted(d.glob("photo-*.jpg"), key=lambda f: [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", f.name)])
    if extra and (d / "photo.jpg").exists():
        photo += ('\n    <div class="gallery" aria-label="More photos">' + "".join(
            f'<a href="{f.name}"><img src="{gallery_thumb(f)}" alt="{E(p["common"])}, photo {i}" loading="lazy"></a>' for i, f in enumerate(extra, 2)) + '</div>')
        for i, f in enumerate(extra, 2):  # credit lines for borrowed gallery photos ("photoCredits": {"photo-2.jpg": {...}})
            xc = p.get("photoCredits", {}).get(f.name)
            if xc:
                photo += (f'\n    <p class="photocap">Photo {i}: <a href="{E(xc["source"])}" target="_blank" rel="noopener">“{E(credit_title(xc))}”</a> by {E(xc["by"])}, '
                          f'<a href="{E(xc["licenseUrl"])}" target="_blank" rel="noopener">{E(xc["license"])}</a>, via {E(xc["via"])}. '
                          f'{E(xc.get("changes", "Cropped square where it appears as a small image; otherwise unchanged."))}</p>')
    cards = []
    if SHOW_TREEID and p.get("key"):
        cards.append(f'<a class="card" href="{keyurl(p["key"])}"><b>Key it out →</b><span>Confirm it in Identify a Tree</span></a>')
    if p.get("sj"):
        cards.append('<a class="card" href="/sjtrees/"><b>San José Street Tree Project →</b><span>Street tree survival and replacement in San José District 10</span></a>')
    if p.get("wf"):
        cards.append(f'<a class="card" href="/wildflowers/?sp={p["slug"]}"><b>Key it out →</b><span>Confirm it in the Seasonal Wildflowers key</span></a>')
    if p["slug"] in PAL and p["slug"] not in NOREC:
        cards.append(f'<a class="card" href="/palette/?add={p["slug"]}"><b>Build a palette with it →</b><span>Start a plant palette around it and see what grows well alongside</span></a>')
    if p.get("eth"):
        e = p["eth"]
        cards.append(f'<a class="card" href="/ethnobotany/{e["page"]}/"><b>Edible {E(e["label"])} →</b><span>History and harvest in Wild Edibles</span></a>')
    if p.get("cultivarOf"):
        same = [by_slug[p["cultivarOf"]]] + sorted((q for q in CVPAGE.values() if q is not p and q["cultivarOf"] == p["cultivarOf"]), key=lambda q: q["common"])
    else:
        same = sorted((q for q in listed if q is not p and genus(q["sci"]) == genus(p["sci"])), key=lambda q: q["common"])
    looks = [by_slug[s] for s in look.get(p["slug"], []) if by_slug[s] not in same]
    rel = "".join(rel_item(q) for q in same) + "".join(rel_item(q, "look-alike") for q in looks)
    tx = taxon(p["sci"])
    loose = re.sub(r"\s+", " ", re.sub(r"\b(subsp|var)\.\s*", "", tx.replace("×", ""))).strip()
    q = urllib.parse.quote(loose)
    refs = []
    native_ca = p["origin"] != "planted" or p["slug"] in CA_PLANTED
    bino = " ".join(loose.split()[:2]) if len(loose.split()) >= 2 else ""
    if native_ca or "naturaliz" in p["originText"].lower():
        jep = urllib.parse.quote(tx.replace("×", "").strip()).replace("%20", "+")
        refs += [("Jepson eFlora", "https://ucjeps.berkeley.edu/eflora/search_eflora.php?name=" + jep),
                 ("Calflora", "https://www.calflora.org/entry/psearch.html?namesoup=" + jep)]
    if (p["origin"] == "native" or p["slug"] in CA_PLANTED) and bino:
        refs.append(("Calscape", "https://calscape.org/" + bino.replace(" ", "-") + "-()"))
    refs.append(("CalPhotos", "https://calphotos.berkeley.edu/cgi/img_query?where-taxon=" + loose.replace(" ", "+")
                 + ("" if bino else "&rel-taxon=begins+with")))
    refs += [("iNaturalist", "https://www.inaturalist.org/taxa/search?q=" + q),
             ("Plants of the World Online", "https://powo.science.kew.org/results?q=" + q)]
    if p.get("key") or p["slug"] in TREES or p.get("sjTrees"):
        refs.append(("SelecTree", "https://selectree.calpoly.edu/search-results#searchTerm=" + q + "&activePage=1&resultsPerPage=50&sort=1"))
    if p["origin"] == "planted" and p["slug"] not in CA_PLANTED:
        refs.append(("Missouri Botanical Garden Plant Finder", "https://www.missouribotanicalgarden.org/PlantFinder/PlantFinderProfileResults.aspx?basic=" + q))
    if p["slug"] in CALIPC:
        refs.append(("Cal-IPC", "https://www.cal-ipc.org/plants/profile/" + CALIPC[p["slug"]] + "/"))
    if p["slug"] in UCIPM:
        refs.append(("UC IPM Weed Gallery", "https://ipm.ucanr.edu/PMG/WEEDS/" + UCIPM[p["slug"]] + ".html"))
    pn = photo_name(p)
    more = [("iNaturalist", inat_photos(p)),
            ("CalPhotos", "https://calphotos.berkeley.edu/cgi/img_query?where-taxon=" + pn.replace(" ", "+") + ("" if " " in pn else "&rel-taxon=begins+with"))]
    more += [(n, u) for n, u in refs if n in ("Calscape", "SelecTree")]
    photo += ('\n    <p class="morephotos"><b>More photos:</b> ' + "".join(
        f'<a href="{E(u)}" target="_blank" rel="noopener">{n}</a>' for n, u in more) + "</p>")
    body = f"""    <nav class="crumbs" aria-label="Back">
      {HOME}
      {f'<a href="/nature/{p["cultivarOf"]}/">← {E(by_slug[p["cultivarOf"]]["common"])}</a>' if p.get("cultivarOf") else '<a href="/nature/">← Santa Clara County Species List</a>'}
    </nav>
    <h1>{E(p["common"])}</h1>
    <p class="sci">{cv_sci(p) if p.get("cultivarOf") else fmt_sci(p["sci"])} · {E(p["family"])}{"<br>Formerly " + ", ".join(fmt_sci(x) for x in p["syn"]) if p.get("syn") else ""}</p>
    <p class="facts"><span class="tag {p["origin"]}">{E(p["originText"])}</span>{SJ_TAG.format(n=p["sjTrees"]) if p.get("sjTrees") else ""}{INAT_TAG.format(n=p["inat"]) if p.get("inat") else ""}{INATC_TAG.format(n=p["inatCult"]) if p.get("inatCult") else ""}</p>
    {photo}
    <p class="summary">{E(p["summary"])}</p>{f'<p style="background:#f3d3cc;color:#7a2316;border-radius:10px;padding:0.6rem 0.8rem"><b>⚠ Warning.</b> {E(p["warn"])}</p>' if p.get("warn") else ""}{f'<p style="background:#f6e3c2;color:#5e3a00;border-radius:10px;padding:0.6rem 0.8rem"><b>Hard to contain.</b> {E(p["contain"])}</p>' if p.get("contain") else ""}
"""
    if p.get("compare"):  # "compare": {"slug": other page, "text": how to tell the two apart}
        o = by_slug.get(p["compare"]["slug"])
        if o:
            body += f"""    <p class="glance"><b>Telling it from {E(o["common"][0].lower() + o["common"][1:])}.</b> {E(p["compare"]["text"])} <a href="/nature/{o["slug"]}/">See {E(o["common"][0].lower() + o["common"][1:])} →</a></p>
"""
    if p.get("glance"):
        body += f"""    <p class="glance">{E(p["glance"])}</p>
"""
    if p.get("habit") == "annual":
        body += f"""    <p class="glance"><b>{"Cool" if p["season"] == "cool" else "Warm"}-season annual</b> · {E(p["sun"])} · {E(p["ht"])} · Blooms {E(p["bloom"])}</p>
""" + ("" if p.get("mg") else f"""    <p><b>When to plant:</b> {E(p["plant"])}</p>
""")
    if SHOW_CULTIVARS and p.get("cultivars"):
        rows, grp = "", None
        for c in p["cultivars"]:
            if c.get("group") and c["group"] != grp:
                grp = c["group"]; rows += f'<li class="cg">{E(grp)}</li>'
            latin = bool(re.match(r"^(?:[A-Z]\.|Tilia|Lavandula|Arctostaphylos|Cistus) [a-z×]", c["name"]))
            nm = (f'{E(c["trade"])} <small>({fmt_sci(c["name"]) if latin else E(c["name"])})</small>' if c.get("trade")
                  else (fmt_sci(c["name"]) if latin else E(c["name"])))
            if (p["slug"], c["name"]) in CVPAGE:
                nm = f'<a href="/nature/{CVPAGE[p["slug"], c["name"]]["slug"]}/" style="color:inherit">{nm} →</a>'
            rows += f'<li><b>{nm}</b>{" · " + E(c["note"]) if c.get("note") else ""}</li>'
        body += f"""
    <h2>Cultivars and selections</h2>
    <ul class="cv">{rows}</ul>
"""
    if SHOW_TRADE and p.get("nursery"):
        body += f"""
    <p class="nurs">{nursery_line(p["nursery"])} Stock changes, so call ahead.</p>
"""
    if p.get("mg"):
        vrows, grp = "", None
        for c in p.get("varieties", []):
            if c.get("group") and c["group"] != grp:
                grp = c["group"]; vrows += f'<li class="cg">{fmt_sci(grp) if grp.startswith("Cucurbita ") else E(grp)}</li>'
            vrows += f'<li><b>{E(c["name"])}</b>{" · " + E(c["note"]) if c.get("note") else ""}</li>'
        body += f"""
    <h2>Growing it in Santa Clara County</h2>
""" + (f"""    <p><b>When to plant:</b> {E(p["plant"])}</p>
""" if p.get("plant") else "") + (f"""    <p><b>Varieties that do well here:</b></p>
    <ul class="cv">{vrows}</ul>
""" if vrows else "") + f"""    <p class="nurs">{"Grown and trialed here by the" if p.get("habit") not in ("vegetable", "herb") and "varieties" not in p else ("Varieties trialed here by the" if p.get("habit") not in ("vegetable", "herb") and p["slug"] not in MG_VEG_EXIST else "Planting times and varieties from the")} <a href="{E(p["mg"])}" target="_blank" rel="noopener">UC Master Gardeners of Santa Clara County</a>{", based on their trials and taste tests. Many other varieties also do well here." if p.get("habit") in ("vegetable", "herb") or p["slug"] in MG_VEG_EXIST else "."}</p>
"""
    if cards:
        body += f"""
    <h2>On Oak &amp; Apricot</h2>
    {"".join(cards)}
"""
    if rel:
        body += f"""
    <h2>Related</h2>
    <ul class="rel">{rel}</ul>
"""
    body += f"""
    <h2>Learn more</h2>
    <ul class="refs">{"".join(f'<li><a href="{E(u)}" target="_blank" rel="noopener">{n}</a> <small>{REFNOTE[n]}</small></li>' for n, u in refs)}</ul>"""
    (d / "index.html").write_text(page(f'{p["common"]} ({p["sci"] if p.get("cultivarOf") else tx or p["sci"]}) | Santa Clara County Species List | Oak & Apricot',
                                       f'{p["common"]} in Santa Clara County. {p["summary"][:140]}', body))

# remove pages for species no longer listed (keep any folder holding a photo)
for d in nat.iterdir():
    if d.is_dir() and d.name not in by_slug and not any(d.glob("photo.*")):
        for f in d.iterdir():
            f.unlink()
        d.rmdir()

# ---- Species List: photo cards, search, filters and the plain-language key
# The key (formerly its own page, What's That Plant?) reads data/whatsthat.json. A species with no entry
# there is never ruled out by a trait question: it is listed under "Might also match" instead.
try:
    from PIL import Image, ImageOps
except ImportError:
    Image = None


def thumb_for(d):
    """Card thumbnail for a species folder: thumb.jpg, made from photo.jpg when Pillow is installed."""
    src, dst = d / "photo.jpg", d / "thumb.jpg"
    if not src.exists():
        return None
    if Image and (not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime):
        im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
        pos = by_slug.get(d.name, {}).get("thumbPos")  # optional [x, y] from 0 to 1: where the square card crop is centered, so the subject is not cut off
        if pos:
            im = ImageOps.fit(im, (400, 400), Image.LANCZOS, centering=(pos[0], pos[1]))
        else:
            s = 400 / min(im.size)
            if s < 1:
                im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        im.save(dst, "JPEG", quality=75, optimize=True, progressive=True)
    return "thumb.jpg" if dst.exists() else "photo.jpg"



def board_for(d):
    """Photo for the palette's photo board: board.jpg, a square made from the gallery photo named in "board" (optional). Without one, the board uses the card photo."""
    p = by_slug.get(d.name, {})
    src, dst = d / p.get("board", ""), d / "board.jpg"
    if not p.get("board") or not src.is_file():
        return None
    if Image and (not dst.exists() or dst.stat().st_mtime < max(src.stat().st_mtime, (root / "plants.json").stat().st_mtime)):
        pos = p.get("boardPos", [0.5, 0.5])
        ImageOps.fit(ImageOps.exif_transpose(Image.open(src)).convert("RGB"), (400, 400), Image.LANCZOS, centering=(pos[0], pos[1])).save(dst, "JPEG", quality=75, optimize=True, progressive=True)
    return "board.jpg" if dst.exists() else None


KIND = {"t": "Tree", "s": "Shrub", "p": "Perennial", "g": "Grass-like", "v": "Vine", "c": "Groundcover", "b": "Bulb", "a": "Annual"}
COLN = {"w": "white", "y": "yellow", "o": "orange", "r": "red", "p": "pink", "v": "purple", "b": "blue", "g": "not showy"}


def facts(v):
    h = v["h"]
    hs = f"{round(h * 12)} in" if h < 1 else f"{h:g} ft"
    fl = ", ".join(COLN[c] for c in v["col"]) + " flowers" if v["col"] else ""
    return " · ".join(x for x in (KIND[v["t"]], "to " + hs, fl, {"e": "evergreen", "d": "bare in winter", "m": ""}[v["ev"]]) if x)


def where(p):
    """Where a plant turns up: g planted on purpose, w growing wild, x a weed."""
    ot, w = p["originText"].lower(), ""
    if p["origin"] == "planted" or p.get("nursery") or p.get("sjTrees") or p.get("habit") in ("vegetable", "herb", "annual"):
        w += "g"
    if p["origin"] != "planted" or "invasive" in ot or "naturaliz" in ot:
        w += "w"
    if p["origin"] in ("naturalized", "invasive") or "invasive" in ot or p["slug"] in UCIPM:
        w += "x"
    return w


rows = sorted(listed, key=lambda p: p["common"].lower())
lis, letter = "", None
for p in rows:
    L = p["common"][0].upper()
    if L != letter:
        letter = L
        lis += f'      <li class="letter"><h2 class="lt">{L}</h2></li>\n'
    slug, v = p["slug"], WTP.get(p["slug"])
    th = thumb_for(nat / slug)
    ipx = E(inat_photos(p))
    ph = (f'<a class="ph" href="/nature/{slug}/" tabindex="-1" aria-hidden="true"><img src="/nature/{slug}/{th}" alt="" loading="lazy"></a>' if th
          else f'<a class="ph none" href="{ipx}" target="_blank" rel="noopener"><span>No photo here yet</span><u>See photos on iNaturalist ↗</u></a>')
    hay = E((p["common"] + " " + p["sci"] + " " + " ".join(p.get("syn", [])) + " " + p["family"] + " " + " ".join(c["name"] + " " + c.get("trade", "") for c in (p.get("cultivars", []) if SHOW_CULTIVARS else []) + p.get("varieties", []))).lower())
    tell = re.split(r"(?<=[.!?]) ", p["summary"])[0]
    links = ((f'<a href="{ipx}" target="_blank" rel="noopener">More photos ↗</a>' if th else "")
             + (f'<a href="{keyurl(p["key"])}">Identify a Tree →</a>' if SHOW_TREEID and p.get("key") else "")
             + (f'<a href="/wildflowers/?sp={slug}">Wildflower key →</a>' if p.get("wf") else ""))
    lis += (f'      <li class="pc" data-k="{slug}" data-o="{p["origin"]}" data-ph="{1 if th else 0}" data-n="{1 if p.get("nursery") else 0}" '
            f'data-e="{1 if p.get("habit") in ("vegetable", "herb") or slug in MG_VEG_EXIST else 0}" data-a="{1 if p.get("habit") == "annual" else 0}" '
            f'data-w="{where(p)}" data-s="{hay}">'
            f'{ph}<a class="pm" href="/nature/{slug}/"><b>{E(p["common"])}</b><span class="az-sci">{fmt_sci(p["sci"])}</span></a>'
            f'<span class="tag {p["origin"]}">{E(p["origin"].capitalize())}</span>'
            + '<span class="kx">' + (f'<span class="fx">{E(facts(v))}</span>' if v else "") + f'<span>{E(tell)}</span>'
            + (f'<span class="lk">{links}</span>' if links else "") + '</span></li>\n')
counts = collections.Counter(p["origin"] for p in listed)
idx_css = """
    .lede { margin:0.25rem 0 1rem; }
    input[type=search] { width:100%; font:inherit; min-height:48px; padding:0 0.9rem; border-radius:10px; border:1px solid var(--line); background:var(--card); }
    .keybtn { display:flex; align-items:center; gap:0.6rem; width:100%; margin:0.6rem 0 0; min-height:56px; padding:0.5rem 0.9rem; border-radius:10px; border:2px solid var(--oak); background:var(--oak); color:#fff; font:inherit; text-align:left; cursor:pointer; }
    .keybtn b { display:block; } .keybtn small { display:block; font-size:0.88rem; opacity:0.9; }
    .keybtn .lab { flex:1; }
    .keybtn .chev { flex:none; width:10px; height:10px; border-right:2.5px solid #fff; border-bottom:2.5px solid #fff; transform:rotate(45deg); margin:0 6px 4px 0; }
    .keybtn[aria-expanded="true"] .chev { transform:rotate(-135deg); margin:4px 6px 0 0; }
    #key { background:var(--card); border:1px solid var(--line); border-radius:10px; padding:0.8rem; margin:0.5rem 0 0; }
    #key > p { margin:0 0 0.6rem; }
    details.q { border-top:1px solid var(--line); }
    h2.gh { border:0; padding:0; margin:1.1rem 0 0.3rem; font-size:0.82rem; letter-spacing:0.06em; text-transform:uppercase; color:var(--muted); }
    #qs > h2.gh:first-child { margin-top:0.2rem; }
    details.grp { border-top:2px solid var(--oak); margin-top:0.9rem; }
    details.grp > summary { display:flex; align-items:center; gap:0.5rem; min-height:48px; cursor:pointer; font-weight:700; color:var(--oak); }
    details.grp > summary .gt { flex:1; } details.grp > summary small { font-weight:400; color:var(--muted); }
    #flhint { padding:0.5rem 0 0; }
    .miss { display:block; padding:0 0.65rem 0.65rem; font-size:0.86rem; font-weight:700; color:#7a2316; }
    details.q summary { display:flex; align-items:center; gap:0.5rem; min-height:48px; cursor:pointer; list-style:none; }
    details.q summary::-webkit-details-marker { display:none; }
    details.q .qq { flex:1; font-weight:700; color:var(--oak); }
    details.q .qa { flex:none; max-width:48%; font-size:0.9rem; padding:0.15rem 0.6rem; border-radius:999px; background:#e7e1d4; color:var(--muted); text-align:right; }
    details.q .qa.on { background:var(--oak); color:#fff; font-weight:700; }
    .help { color:var(--muted); font-size:0.92rem; margin:0 0 0.4rem; }
    .opts { display:flex; flex-wrap:wrap; gap:0.45rem; padding:0 0 0.8rem; }
    .opts button, .act { min-height:44px; padding:0.35rem 0.85rem; border-radius:10px; border:1.5px solid var(--line); background:#fff; color:var(--text); font:inherit; cursor:pointer; text-align:left; }
    .opts button small { display:block; color:var(--muted); font-size:0.84rem; }
    .opts button[aria-pressed=true] { background:var(--oak); border-color:var(--oak); color:#fff; }
    .opts button[aria-pressed=true] small { color:#dbe7dc; }
    .opts button.skip, .opts button.nx { border-style:dashed; color:var(--muted); }
    .opts button.skip[aria-pressed=true] { background:#e7e1d4; border-color:var(--line); color:var(--text); }
    .opts button.nx { border-style:solid; border-color:var(--oak); color:var(--oak); font-weight:700; }
    .sw { display:inline-block; width:0.85em; height:0.85em; border-radius:50%; border:1px solid #0003; margin-right:0.35em; vertical-align:-1px; }
    button:focus-visible, a:focus-visible, summary:focus-visible, input:focus-visible { outline:3px solid #c98a3a; outline-offset:2px; }
    .aside { font-size:0.93rem; color:var(--muted); border-top:1px solid var(--line); padding-top:0.6rem; margin:0 !important; }
    .aside a { color:var(--oak); font-weight:700; }
    .filter { display:flex; flex-wrap:wrap; gap:0.4rem; margin:0.75rem 0 0.25rem; }
    .filter button { font:inherit; font-size:0.95rem; font-weight:700; min-height:40px; padding:0 0.85rem; border-radius:999px; border:2px solid var(--oak); background:var(--card); color:var(--oak); cursor:pointer; }
    .filter button[aria-pressed="true"] { background:var(--oak); color:#fff; }
    details.more summary { display:flex; align-items:center; min-height:44px; font-weight:700; color:var(--oak); cursor:pointer; }
    .seenbox { display:flex; align-items:center; gap:0.5rem; min-height:44px; font-weight:700; color:var(--oak); }
    .seenbox input { width:20px; height:20px; accent-color:var(--oak); }
    .shown { color:var(--muted); margin:0.25rem 0 0.5rem; scroll-margin-top:0.5rem; }
    .shown.keyed { color:var(--oak); font-weight:700; font-size:1.08rem; }
    ul.cards { list-style:none; padding:0; margin:0; display:grid; grid-template-columns:repeat(auto-fill,minmax(150px,1fr)); gap:0.6rem; }
    ul.cards li.letter { grid-column:1/-1; }
    h2.lt { border:0; padding:0; margin:0.7rem 0 0; font-size:1.1rem; }
    li.pc { display:flex; flex-direction:column; align-items:flex-start; background:var(--card); border:1px solid var(--line); border-radius:12px; overflow:hidden; content-visibility:auto; contain-intrinsic-size:auto 260px; }
    .pm { display:block; width:100%; color:var(--oak); text-decoration:none; }
    .pm b { display:block; padding:0.5rem 0.65rem 0; line-height:1.25; }
    .az-sci { display:block; padding:0.1rem 0.65rem 0; color:var(--muted); font-size:0.88rem; line-height:1.3; }
    .ph { display:flex; align-items:center; justify-content:center; width:100%; aspect-ratio:1; background:#e9e3d6; }
    .ph img { display:block; width:100%; height:100%; object-fit:cover; }
    .ph.none { flex-direction:column; gap:0.35rem; padding:0.5rem; text-align:center; text-decoration:none; background:repeating-linear-gradient(135deg,#efe9dd 0 10px,#f4efe6 10px 20px); border-bottom:1px dashed var(--line); color:var(--muted); font-size:0.85rem; }
    .ph.none span { font-style:italic; } .ph.none u { color:var(--oak); font-weight:700; text-underline-offset:3px; }
    li.pc .tag { font-size:0.78rem; padding:0.1rem 0.5rem; margin:0.4rem 0.65rem 0.6rem; }
    .kx { display:none; padding:0 0.65rem 0.65rem; font-size:0.86rem; line-height:1.35; }
    .kx > span { display:block; margin:0 0 0.3rem; } .kx .fx { color:var(--muted); }
    .kx a { display:inline-block; color:var(--oak); font-weight:700; padding:0.25rem 0; margin-right:0.6rem; }
    ul.cards.keyed .kx { display:block; } ul.cards.keyed li.pc .tag { margin-bottom:0.4rem; }
    details.maybe, details.out { margin-top:1.2rem; }
    details.maybe summary, details.out summary { min-height:44px; display:flex; align-items:center; font-weight:700; color:var(--oak); cursor:pointer; }
    details.maybe p { margin:0 0 0.6rem; color:var(--muted); font-size:0.93rem; }
    details.out ul { margin:0.2rem 0; padding-left:1.1rem; color:var(--muted); font-size:0.93rem; } details.out a { color:var(--oak); }
    .note { color:var(--muted); font-size:0.9rem; margin-top:2rem; }
    #bar { position:fixed; left:0; right:0; bottom:0; background:var(--oak); color:#fff; z-index:5; }
    #bar .in { max-width:720px; margin:0 auto; padding:0.5rem 1rem; display:flex; align-items:center; gap:0.6rem; }
    #bar b { flex:1; }
    #bar button, #bar a { min-height:44px; display:inline-flex; align-items:center; border-radius:10px; border:1.5px solid #fff; background:transparent; color:#fff; font:inherit; font-weight:700; padding:0 0.9rem; cursor:pointer; text-decoration:none; }
    body.hasbar .wrap { padding-bottom:6rem; }
    [hidden] { display:none !important; }
"""
n = len(listed)
nph = sum(1 for p in listed if (nat / p["slug"] / "photo.jpg").exists())
nnurs = sum(1 for p in listed if p.get("nursery"))
nveg = sum(1 for p in listed if p.get("habit") in ("vegetable", "herb") or p["slug"] in MG_VEG_EXIST)
nann = sum(1 for p in listed if p.get("habit") == "annual")
WFHAB = {s["slug"]: s["hab"] for s in json.loads((root / "data" / "wildflowers.json").read_text())["species"]}
SQUARE = {"california-bee-plant", "stinging-nettle", "sweet-woodruff", "princess-flower"}  # square stems outside the mint and verbena families
traits = {}
for s, v in WTP.items():
    if s not in by_slug:
        continue
    p, x = by_slug[s], {k: y for k, y in v.items() if k != "wild"}
    x["sq"] = 1 if "(Lamiaceae)" in p["family"] or "(Verbenaceae)" in p["family"] or s in SQUARE else 0
    pal = PAL.get(s)
    if pal:
        x["su"], x["wa"] = pal["sun"], pal["w"]
    # setting: g grassland, o oak woodland, c chaparral or scrub, r creekside or marsh, w redwood or mixed forest, d roadside
    hb = "".join({"o": "o", "c": "c", "k": "c", "g": "g", "r": "r", "m": "r", "w": "w"}[c] for c in (pal["c"] if pal else ""))
    hb += "".join({"g": "g", "w": "ow", "c": "c", "m": "r", "d": "d", "s": "g"}[c] for c in WFHAB.get(s, []))
    if p["origin"] in ("naturalized", "invasive"):
        hb += "d"
    if hb and p["origin"] != "planted":
        x["hb"] = "".join(dict.fromkeys(hb))
    traits[s] = x
IDX_JS = r"""
const T=__TRAITS__, TOTAL=__TOTAL__;
const COL={w:["White","#ffffff"],y:["Yellow","#f2d21b"],o:["Orange","#f08a1c"],r:["Red","#c8231d"],p:["Pink","#f08fb4"],v:["Purple","#7b3fa0"],b:["Blue","#3b6fd0"],g:["Green or not showy","#8fae6b"]};
const FRC={r:["Red","#c8231d"],o:["Orange","#f08a1c"],y:["Yellow","#f2d21b"],p:["Pink","#f08fb4"],v:["Purple","#7b3fa0"],b:["Blue","#3b6fd0"],k:["Black","#1d1d1d"],w:["White","#ffffff"],g:["Green","#8fae6b"],n:["Brown or tan","#a07a4a"]};
// Groups run from what anyone can see at a glance to what takes a closer look. Groups marked fold start closed.
const G=[
 {t:"Start here"},
 {t:"Leaves"},
 {t:"Flowers",h:"Skip this group if it isn't in flower."},
 {t:"Fruit and features"},
 {t:"A closer look",h:"These take more care to check. Use them when the list is still long, and skip any you aren't sure of.",fold:1},
 {t:"The spot it's growing in",h:"Plants turn up outside their usual spots, so answer these only at the extremes.",fold:1}
];
const Q=[
 {g:0,k:"wh",q:"Where is it growing?",opts:[["g","Planted","in a yard, along a street or in park landscaping"],["w","Growing wild","along a trail, creek, hillside or roadside"],["x","A weed","came up on its own in a lawn, garden bed or pavement"]]},
 {g:0,k:"type",q:"What kind of plant is it?",opts:[["t","Tree","one trunk, taller than a person"],["s","Shrub or hedge","woody, many stems from the base"],["p","Soft-stemmed flower","not woody; a clump, a single stem or a wildflower"],["g","Grass-like","a tuft of narrow blades"],["v","Vine or climber","twines, clings or sprawls over a support"],["c","Low groundcover","a mat under knee height"],["m","Palm-like","fronds or sword leaves on a trunk"],["a","Seasonal flower","a bedding plant or an annual wildflower that lasts one season"]]},
 {g:0,k:"ht",q:"How tall is it?",help:"The key allows for pruning and young plants.",opts:[["1","Ankle-high","under 9 in"],["2","Knee-high","to 2 ft"],["3","Waist-high","to 4 ft"],["4","Head-high","to 7 ft"],["5","One story","to 20 ft"],["6","Taller","over 20 ft"]]},
 {g:1,k:"lf",q:"What are the leaves like?",help:"Look at one whole leaf, from where its stalk joins the stem.",opts:[["s","Ordinary single leaf","one flat piece: oval, heart-shaped, toothed or lobed, like ivy, oak or camellia"],["c","Made of leaflets, or lacy","several small leaflets on one stalk, like a rose, or finely cut like a fern"],["n","Needles or scales","like a pine, juniper or rosemary"],["g","Long and narrow","straps or swords, like an iris, flax, agapanthus or grass"],["p","Fronds","palm or cycad leaves"],["u","Fleshy","thick and juicy, like a succulent"]]},
 {g:1,k:"ls",q:"How big is one leaf?",help:"Size up one leaf blade. If the leaf is made of leaflets, size up one leaflet. Skip this for needles, grass blades and fronds.",opts:[["1","Tiny","smaller than a fingernail"],["2","Small","fingernail to thumb length"],["3","Medium","thumb length to palm-sized"],["4","Large","bigger than your hand"]]},
 {g:1,k:"fc",q:"What color are the leaves?",opts:[["g","Green",""],["s","Gray or silver",""],["b","Blue-green",""],["r","Purple, bronze or red",""],["v","Striped, edged or gold",""]]},
 {g:1,k:"ev",q:"Does it keep its leaves in winter?",opts:[["e","Yes, evergreen",""],["d","No, it goes bare or dies back",""]]},
 {g:2,k:"col",q:"What color are the flowers?",help:"Pick up to two if you're between colors or it has both.",multi:2,opts:Object.entries(COL).map(([k,[n,c]])=>[k,n,"",c])},
 {g:2,k:"mo",q:"What month did you see it in bloom?",opts:[["now","This month",""],...["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"].map((m,i)=>[String(i+1),m,""])]},
 {g:2,k:"fs",need:1,q:"What shape is one flower?",opts:[["d","Daisy","petals around a button center"],["o","Open and flat, or a cup","separate petals, like a wild rose or poppy"],["t","Trumpet or tube","like a petunia or honeysuckle"],["b","Bell or urn","often hanging, like a fuchsia or manzanita flower"],["p","Pea-like","like a sweet pea or lupine"],["l","Two-lipped","like a snapdragon or sage"],["m","Pompom, brush or ball","a puff of threads or tiny flowers, like bottlebrush or clover"]]},
 {g:2,k:"pc",need:1,q:"How many petals does one flower have?",help:"Skip this if they're hard to count.",opts:[["3","3",""],["4","4",""],["5","5",""],["6","6",""],["m","Many","more than 6, or a daisy"]]},
 {g:2,k:"fz",need:1,q:"How big is one flower?",help:"For a daisy, size up the whole flower head.",opts:[["1","Tiny","smaller than a pea"],["2","Small","pea to dime"],["3","Medium","dime to golf ball"],["4","Large","bigger than a golf ball"]]},
 {g:2,k:"fi",need:1,q:"How are the flowers carried?",opts:[["s","One at a time","single flowers, or scattered along the stems"],["c","In bunches","rounded or loose clusters"],["k","In spikes","upright wands, candles or brushes"],["u","In flat-topped heads","like an umbrella or a plate"],["h","Hanging","drooping chains or dangling bells"]]},
 {g:3,k:"ft",q:"Does anything stand out?",help:"Pick any that apply.",multi:9,opts:[["T","Thorns or spines",""],["A","Leaves smell when crushed",""],["S","Sticky or resinous leaves",""],["H","Fuzzy, woolly or velvety leaves",""],["M","Milky sap","from a snapped leaf or stem"],["F","Fragrant flowers",""],["B","Berries or showy fruit",""],["P","Pods","like beans, peas or long capsules"],["N","Cones, acorns or nuts","including eucalyptus gumnuts"],["Y","Catkins or dangling tassels",""],["X","Fluffy or feathery seeds","seed fluff, silky plumes"],["W","Winged seeds","that spin or flutter down"],["U","Burs or seeds that stick to clothes","or spiky seed balls"],["K","Peeling, patchy or showy bark",""],["R","Red, purple or colorful stems or twigs",""],["D","Weeping or drooping branches",""],["C","Fall color",""]]},
 {g:3,k:"fr",q:"What color is the fruit or berries?",help:"Pick up to two, for unripe and ripe. Skip this if you can't see any.",multi:2,opts:Object.entries(FRC).map(([k,[n,c]])=>[k,n,"",c])},
 {g:4,k:"la",q:"How do the leaves sit on the stem?",opts:[["o","In pairs","two leaves opposite each other"],["a","Staggered","one leaf at a time, on alternating sides"],["w","In rings","three or more around the stem at one point"],["b","All from the base","a rosette or clump at ground level"]]},
 {g:4,k:"le",q:"What is the leaf edge like?",opts:[["s","Smooth",""],["t","Toothed or scalloped","like a saw blade or a rose leaf"],["l","Lobed or deeply cut","like an oak, maple or fern"],["p","Spiny","prickly points, like holly"]]},
 {g:4,k:"gl",q:"Is the top of the leaf glossy or dull?",help:"Skip this if it's somewhere in between.",opts:[["g","Glossy","shines like a camellia or citrus leaf"],["d","Dull","matte, dusty, rough or fuzzy"]]},
 {g:4,k:"un",q:"Turn a leaf over. Is the underside a different color?",opts:[["y","Yes","white, silver, tan or rusty underneath"],["n","No","about the same green, or only a little paler"]]},
 {g:4,k:"ng",q:"What color is the new growth at the branch tips?",help:"Skip this unless you can see fresh leaves.",opts:[["r","Red, bronze or purple",""],["g","Green",""]]},
 {g:4,k:"sq",q:"Roll a young stem between your fingers. Is it square?",opts:[["y","Square","four flat sides, like mint"],["n","Round",""]]},
 {g:4,k:"sh",q:"What is its overall shape?",help:"Pruning changes this, so skip it for a clipped hedge.",opts:[["n","Narrow and upright",""],["c","Cone or pyramid","like a Christmas tree"],["r","Rounded",""],["v","Wide-spreading or vase","broader than tall, or fanning out from the trunk"],["m","Low mound",""],["s","Mat, trailing or sprawling",""],["f","Fountain of blades","a clump of strap or grass leaves"]]},
 {g:5,k:"su",q:"How much sun does the spot get?",help:"Skip this for anything in between.",opts:[["f","Sun most of the day",""],["s","Shade most of the day",""]]},
 {g:5,k:"wa",q:"How wet is the spot?",help:"Skip this for an ordinary watered garden.",opts:[["d","Dry","never watered in summer"],["w","Wet","by a creek or pond, or in soggy ground"]]},
 {g:5,k:"hb",q:"For a wild plant, what is around it?",opts:[["g","Open grassland",""],["o","Oak woodland",""],["c","Chaparral or scrub",""],["r","Creekside or marsh",""],["w","Redwood or mixed forest",""],["d","Roadside or disturbed ground",""]]}
];
const TK=Q.map(x=>x.k).filter(k=>k!=="wh"), FLOWER=Q.filter(x=>x.need).map(x=>x.k);
const HT={1:[0,.75],2:[.75,2],3:[2,4],4:[4,7],5:[7,20],6:[20,999]}, SEASON=m=>m===12||m<=2?"w":m<=5?"s":m<=8?"u":"f";
const st={}; Q.forEach(x=>st[x.k]=[]);
const $=id=>document.getElementById(id), esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function typeOK(p,v){
  if(p.t2&&p.t2===v)return true;
  if(v==="m")return p.lf==="p"||(p.lf==="g"&&(p.t==="t"||p.t==="s")&&p.h>=6);
  if(v==="t")return p.t==="t"||(p.t==="s"&&p.h>=12);
  if(v==="s")return p.t==="s"||(p.t==="t"&&p.h<=25)||(p.t==="p"&&p.h>=4);
  if(v==="p")return p.t==="p"||p.t==="b"||(p.t==="c"&&p.h>=1)||(p.t==="s"&&p.h<=4);
  if(v==="c")return p.t==="c"||((p.t==="p"||p.t==="s"||p.t==="a")&&p.h<=1.5);
  if(v==="g")return p.t==="g"||p.lf==="g";
  if(v==="a")return p.t==="a"||(p.t==="p"&&p.h<=2)||(p.t==="c"&&!!p.col);
  return p.t===v;
}
// A blank value never rules a plant out: any() passes when the plant has nothing recorded for that trait.
const any=(k,msg)=>(p,v)=>!p[k]||v.some(c=>p[k].includes(c))?"":msg;
const TESTS={
 type:(p,v)=>typeOK(p,v[0])?"":"a different kind of plant",
 ht:(p,v)=>{const [lo,hi]=HT[v[0]];if(p.h<lo*.7)return"doesn't get that tall";if(p.t==="t"?hi<=4:p.h>hi*3)return"much larger than that";return""},
 col:(p,v)=>v.some(c=>p.col.includes(c))?"":(p.col?"flowers are "+[...p.col].map(c=>COL[c][0].toLowerCase()).join(" or "):"no flowers to speak of"),
 mo:(p,v)=>{if(!p.b)return"";const m=v[0]==="now"?new Date().getMonth()+1:+v[0];return p.b.includes(SEASON(m))?"":"not in bloom then"},
 lf:(p,v)=>p.lf.includes(v[0])?"":"leaves are "+({s:"ordinary single leaves",c:"made of leaflets or lacy",n:"needles or scales",g:"long and narrow",p:"fronds",u:"fleshy"}[p.lf[0]]),
 ls:any("ls","leaves are a different size"),
 fc:(p,v)=>p.fc.includes(v[0])?"":"leaves are a different color",
 ev:(p,v)=>p.ev==="m"||p.ev===v[0]?"":(p.ev==="e"?"evergreen":"bare in winter"),
 fs:any("fs","flowers are a different shape"),
 pc:any("pc","a different number of petals"),
 fz:any("fz","flowers are a different size"),
 fi:any("fi","flowers are carried differently"),
 ft:(p,v)=>{const miss=v.filter(f=>!p.ft.includes(f));return miss.length?"no "+miss.map(f=>({T:"thorns",A:"leaf scent",S:"sticky leaves",H:"fuzzy leaves",M:"milky sap",F:"flower scent",B:"showy fruit",P:"pods",N:"cones or nuts",Y:"catkins",X:"fluffy seeds",W:"winged seeds",U:"burs",K:"showy bark",R:"colorful stems",D:"weeping branches",C:"fall color"}[f])).join(" or "):""},
 fr:any("fr","fruit is a different color"),
 la:any("la","leaves sit differently on the stem"),
 le:any("le","a different leaf edge"),
 gl:(p,v)=>p.gl&&p.gl!==v[0]?(p.gl==="g"?"leaves are glossy":"leaves are dull"):"",
 un:(p,v)=>!p.un||(p.un==="p")===(v[0]==="y")?"":(p.un==="p"?"underside is pale or rusty":"underside is plain green"),
 ng:(p,v)=>p.ng&&p.ng!==v[0]?(p.ng==="r"?"new growth is red or bronze":"new growth is green"):"",
 sq:(p,v)=>v[0]==="y"?(p.sq?"":"stems are round"):(p.sq&&p.t!=="s"&&p.t!=="t"?"stems are square":""),
 sh:any("sh","a different overall shape"),
 su:(p,v)=>!p.su||[...(v[0]==="f"?"fa":"sp")].some(c=>p.su.includes(c))?"":(v[0]==="f"?"a shade plant":"needs sun"),
 wa:(p,v)=>!p.wa||(v[0]==="d"?p.wa<=2:p.wa>=3)?"":(v[0]==="d"?"needs regular water":"a dry-ground plant"),
 hb:any("hb","grows in a different setting")
};
const WHY={g:"not planted in gardens here",w:"only grows where it's planted",x:"not a weed here"};
// Every answer a plant fails, as [question, reason]. A plant with no traits on file (it.tr is null) can only fail "Where is it growing?".
function fails(it){
  const out=[];
  if(st.wh.length&&!it.w.includes(st.wh[0]))out.push(["wh",WHY[st.wh[0]]]);
  if(it.tr)for(const k of TK)if(st[k].length){const r=TESTS[k](it.tr,st[k]);if(r)out.push([k,r])}
  return out;
}
const list=$("list"), maybe=$("maybe"), close=$("close"), q=$("q"), keybtn=$("keybtn"), key=$("key");
const boxes=["photo","nurs","veg","ann"].map($).filter(Boolean), picked=new Set(), items=[];
{let cur=null;for(const li of [...list.children]){if(li.classList.contains("letter"))cur=li;else{const m=document.createElement("span");m.className="miss";m.hidden=true;li.appendChild(m);items.push({li,m,L:cur,d:li.dataset,w:li.dataset.w,tr:T[li.dataset.k]||null,n:li.querySelector("b").textContent})}}}
const KEYS={photo:"ph",nurs:"n",veg:"e",ann:"a"};
function base(){
  const t=q.value.trim().toLowerCase(), on=boxes.filter(b=>b.checked).map(b=>KEYS[b.id]);
  return items.filter(it=>(!picked.size||picked.has(it.d.o))&&(!t||it.d.s.includes(t))&&on.every(k=>it.d[k]==="1"));
}
// fit: passes every answer. near: fails exactly one answer (shown as close matches once three or more
// questions are answered). may: no traits on file. out: everything else.
function sort(pool){
  const answered=Q.filter(x=>st[x.k].length).length, anyTrait=TK.some(k=>st[k].length), fit=[], near=[], may=[], out=[];
  for(const it of pool){
    const f=fails(it);
    if(!f.length){(anyTrait&&!it.tr?may:fit).push(it);continue}
    if(f.length===1&&answered>=3&&it.tr)near.push([it,f[0][1]]);
    out.push([it,f[0][1]]);
  }
  return {fit,near,may,out,answered};
}
function draw(){
  let n=0;
  $("qs").innerHTML=G.map((g,gi)=>{
    const qs=Q.filter(x=>x.g===gi), body=(g.h?`<p class="help">${g.h}</p>`:"")+qs.map(x=>{n++;return `<details class="q" data-k="${x.k}"${n===1?" open":""}><summary><span class="qq">${n}. ${x.q}</span><span class="qa"></span></summary>${x.help?`<p class="help">${x.help}</p>`:""}<div class="opts" data-k="${x.k}">${x.opts.map(o=>`<button type="button" data-v="${o[0]}" aria-pressed="false">${o[3]?`<span class="sw" style="background:${o[3]}"></span>`:""}${o[1]}${o[2]?`<small>${o[2]}</small>`:""}</button>`).join("")}<button type="button" class="skip" data-v="">Not sure, skip</button>${x.multi?`<button type="button" class="nx" data-nx="1">Next question</button>`:""}</div></details>`}).join("")+(gi===2?`<p class="help" id="flhint">Answer either question above and four more about the flowers appear.</p>`:"");
    return g.fold?`<details class="grp" data-g="${gi}"><summary><span class="gt">${g.t}</span><small>${qs.length} more questions</small></summary>${body}</details>`:`<h2 class="gh">${g.t}</h2>${body}`;
  }).join("");
}
function apply(){
  const inFlower=st.col.length||st.mo.length;
  if(!inFlower)FLOWER.forEach(k=>st[k]=[]);
  const anyQ=Q.some(x=>st[x.k].length), pool=base(), {fit,near,may,out,answered}=sort(pool);
  document.querySelectorAll(".filter button").forEach(b=>b.setAttribute("aria-pressed",b.dataset.o==="all"?String(!picked.size):String(picked.has(b.dataset.o))));
  document.querySelectorAll("details.q").forEach(d=>{
    const k=d.dataset.k, x=Q.find(y=>y.k===k), a=st[k], qa=d.querySelector(".qa");
    d.hidden=!!x.need&&!inFlower;
    d.querySelectorAll(".opts button[data-v]").forEach(b=>b.setAttribute("aria-pressed",b.dataset.v===""?String(!a.length):String(a.includes(b.dataset.v))));
    qa.textContent=a.length?a.map(v=>x.opts.find(o=>o[0]===v)[1]).join(", "):"Not answered";qa.classList.toggle("on",!!a.length);
  });
  $("flhint").hidden=!!inFlower;
  document.querySelectorAll("details.grp").forEach(d=>{const n=Q.filter(x=>x.g===+d.dataset.g&&st[x.k].length).length;d.querySelector("small").textContent=n?n+" answered":Q.filter(x=>x.g===+d.dataset.g).length+" more questions"});
  const f=document.createDocumentFragment();let L=null;
  for(const it of fit){it.m.hidden=true;if(!anyQ&&it.L!==L){L=it.L;f.appendChild(L)}f.appendChild(it.li)}
  list.replaceChildren(f);list.classList.toggle("keyed",anyQ);
  for(const it of may)it.m.hidden=true;
  maybe.replaceChildren(...may.map(it=>it.li));
  $("maybebox").hidden=!may.length;$("maybesum").textContent="Might also match ("+may.length+"): details not yet recorded";
  const shown=near.slice(0,60);
  for(const [it,r] of shown){it.m.hidden=false;it.m.textContent="Left out because: "+r}
  close.replaceChildren(...shown.map(x=>x[0].li));
  $("closebox").hidden=!near.length;$("closesum").textContent="Close matches ("+near.length+"): left out by one answer only";
  $("closemore").hidden=near.length<=60;
  const n=fit.length, sh=$("shown");sh.classList.toggle("keyed",anyQ);
  sh.textContent=!anyQ?n+" of "+TOTAL+" species":n===0?"Nothing fits every answer."+(near.length?" Look under Close matches, or undo the answer you're least sure of.":" Undo the answer you're least sure of."):n===1?"One plant fits. If it doesn't look right, check Close matches below the list.":n<=10?n+" plants fit. That's a shortlist: compare the cards before answering more.":n+" plants fit."+(n>25?" Answer another question to narrow it.":"");
  $("barn").textContent=anyQ?(n===1?"1 plant fits":n+" plants fit"):n+" plants";
  let rescue="";
  if(anyQ&&!n){
    const alt=[];
    for(const x of Q)if(st[x.k].length){const keep=st[x.k];st[x.k]=[];const m=sort(pool).fit.length;st[x.k]=keep;if(m)alt.push([m,x])}
    alt.sort((a,b)=>b[0]-a[0]);
    rescue=alt.length?"<p class='help'><b>One answer may be off.</b> Dropping it brings plants back:</p><div class='opts'>"+alt.map(([m,x])=>`<button type="button" data-drop="${x.k}">${esc(x.q)}<small>skip this one: ${m} ${m===1?"plant fits":"plants fit"}</small></button>`).join("")+"</div>":"";
  }
  $("rescue").innerHTML=rescue;
  $("outbox").hidden=!out.length;$("outsum").textContent="Ruled out ("+out.length+"), and why";
  $("out").innerHTML=out.slice(0,400).map(([it,r])=>`<li><a href="/nature/${it.d.k}/">${esc(it.n)}</a>: ${r}</li>`).join("");
  const open=!key.hidden;
  $("bar").hidden=!(open||anyQ);document.body.classList.toggle("hasbar",open||anyQ);
  const on=boxes.filter(b=>b.checked).length;$("moresum").textContent="More filters"+(on?" ("+on+" on)":"");
  const u=new URLSearchParams();for(const x of Q)if(st[x.k].length)u.set(x.k,st[x.k].join("."));
  if(open&&!anyQ)u.set("key","1");
  history.replaceState(null,"",location.pathname+(u.toString()?"?"+u:""));
}
function showKey(on){key.hidden=!on;keybtn.setAttribute("aria-expanded",String(on));apply()}
keybtn.addEventListener("click",()=>showKey(key.hidden));
document.addEventListener("click",e=>{
  const d=e.target.closest("[data-drop]");if(d){st[d.dataset.drop]=[];apply();return}
  const fb=e.target.closest(".filter button");
  if(fb){const o=fb.dataset.o;if(o==="all")picked.clear();else picked.has(o)?picked.delete(o):picked.add(o);apply();return}
  const b=e.target.closest("#qs .opts button");if(!b)return;
  const det=b.closest("details.q"), k=det.dataset.k, x=Q.find(y=>y.k===k), a=st[k], v=b.dataset.v;
  let next=!!b.dataset.nx;
  if(v===""){a.length=0;next=true}
  else if(v!==undefined){const i=a.indexOf(v);if(i>=0)a.splice(i,1);else{a.push(v);while(a.length>(x.multi||1))a.shift();next=!x.multi}}
  apply();
  if(next){
    det.open=false;
    // open the next visible question in the same group; never unfold a closed group for the user
    let nx=det.nextElementSibling;while(nx&&!(nx.matches("details.q")&&!nx.hidden))nx=nx.matches("h2,details.grp")?null:nx.nextElementSibling;
    if(!nx&&!det.closest("details.grp")){const all=[...document.querySelectorAll("#qs > details.q")],i=all.indexOf(det);nx=all.slice(i+1).find(d=>!d.hidden)}
    if(nx)nx.open=true;
  }
});
boxes.forEach(b=>b.addEventListener("change",apply));
q.addEventListener("input",apply);
$("reset").addEventListener("click",()=>{for(const k in st)st[k]=[];document.querySelectorAll("details.q").forEach((d,i)=>d.open=!i);document.querySelectorAll("details.grp").forEach(d=>d.open=false);apply();keybtn.scrollIntoView({behavior:"smooth",block:"start"})});
(function init(){
  const u=new URLSearchParams(location.search);let anyQ=false;
  for(const x of Q){const ok=new Set(x.opts.map(o=>o[0]));st[x.k]=(u.get(x.k)||"").split(".").filter(v=>ok.has(v)).slice(0,x.multi||1);if(st[x.k].length)anyQ=true}
  draw();
  if(anyQ){
    const qs=[...document.querySelectorAll("details.q")],first=qs.find(d=>!st[d.dataset.k].length&&!Q.find(y=>y.k===d.dataset.k).need&&!d.closest("details.grp"));qs.forEach(d=>d.open=d===first);
    document.querySelectorAll("details.grp").forEach(d=>d.open=Q.some(x=>x.g===+d.dataset.g&&st[x.k].length));
  }
  showKey(anyQ||u.has("key"));
})();
"""
idx_body = f"""    <nav class="crumbs" aria-label="Back">
      {HOME}
    </nav>
    <h1>Santa Clara County Species List</h1>
    <p class="lede">Every plant on Oak &amp; Apricot in one place: wild, naturalized and planted species from the Valley floor to the hills. Search by name, or narrow the list by what you can see.</p>
    <input type="search" id="q" placeholder="Search by name or variety" aria-label="Search species">
    <button type="button" class="keybtn" id="keybtn" aria-expanded="false" aria-controls="key"><span class="lab"><b>Don't know the name?</b><small>Narrow the list by what you can see</small></span><span class="chev" aria-hidden="true"></span></button>
    <section id="key" aria-label="Narrow the list by what you can see" hidden>
      <p>Answer what you can see, in any order, and skip what you can't. Each answer rules plants out, so a guess can rule out the right one: when in doubt, skip. Two or three sure answers beat ten shaky ones.</p>
      <div id="qs"></div>
      <p class="aside">These answers are first drafts and have not been checked plant by plant. Many entries stand for a whole group, such as "Ceanothus" or "Viburnums", so expect a shortlist more often than a single answer.{' For a tree, <a href="/treeid/">Identify a Tree</a> goes further, genus by genus.' if SHOW_TREEID else ''} For a wildflower, the <a href="/wildflowers/">Seasonal Wildflowers</a> key asks about flower shape and petals.</p>
    </section>
    <div class="filter" role="group" aria-label="Filter by origin">
      <button type="button" data-o="all" aria-pressed="true">All</button>
      <button type="button" data-o="native" aria-pressed="false">Native {counts["native"]}</button>
      <button type="button" data-o="naturalized" aria-pressed="false">Naturalized {counts["naturalized"]}</button>
      <button type="button" data-o="invasive" aria-pressed="false">Invasive {counts["invasive"]}</button>
      <button type="button" data-o="planted" aria-pressed="false">Planted {counts["planted"]}</button>
    </div>
    <details class="more" open><summary id="moresum">More filters</summary>
{f'      <label class="seenbox"><input type="checkbox" id="photo"> Only plants with photos ({nph})</label>' if nph else ""}
      <label class="seenbox"><input type="checkbox" id="nurs"> Only plants listed by local nurseries ({nnurs})</label>
      <label class="seenbox"><input type="checkbox" id="veg"> Only vegetables and herbs ({nveg})</label>
      <label class="seenbox"><input type="checkbox" id="ann"> Only garden annuals ({nann})</label>
    </details>
    <p class="shown" id="shown" aria-live="polite">{n} of {n} species</p>
    <div id="rescue"></div>
    <ul class="cards" id="list">
{lis}    </ul>
    <details class="maybe" id="closebox" hidden><summary id="closesum"></summary>
      <p>Each of these fits every answer but one. If one answer was a guess, or a plant's details on file are off, the right plant may be here.</p>
      <ul class="cards keyed" id="close"></ul>
      <p id="closemore" hidden>Only the first 60 are shown. Skip an answer you aren't sure of to bring more back into the main list.</p>
    </details>
    <details class="maybe" id="maybebox" hidden><summary id="maybesum"></summary>
      <p>The key has no details on file for these plants yet, so it can't rule them in or out.</p>
      <ul class="cards keyed" id="maybe"></ul>
    </details>
    <details class="out" id="outbox" hidden><summary id="outsum"></summary><ul id="out"></ul></details>
    <div id="bar" hidden><div class="in"><b id="barn"></b><a href="#shown">See list</a><button type="button" id="reset">Reset</button></div></div>
    <script>{IDX_JS.replace("__TRAITS__", json.dumps(traits, ensure_ascii=False, separators=(",", ":"))).replace("__TOTAL__", str(n))}</script>"""
(nat / "index.html").write_text(page("Santa Clara County Species List | Oak & Apricot",
    "Wild, naturalized and planted species of Santa Clara County. Search by name, or identify a plant in plain language by what you can see.", idx_body, idx_css))

# ---- ethnobotany profiles: key-it-out button and species-page links
KEYCSS = ".keylink { display:flex; align-items:center; justify-content:center; min-height:48px; margin:0.9rem 0 0; padding:0 1rem; border-radius:10px; border:2px solid var(--oak); color:var(--oak); font-weight:700; text-decoration:none; text-align:center; }"
keys, specs = collections.defaultdict(list), collections.defaultdict(list)
for p in plants:
    e = p.get("eth")
    if not e:
        continue
    if p.get("key"):
        if e.get("primary"):
            keys[e["page"]].insert(0, p["key"])
        else:
            keys[e["page"]].append(p["key"])
    if p.get("page", True):
        specs[e["page"]].append(p)
for f in sorted((root / "ethnobotany").glob("*/index.html")):
    pg, t = f.parent.name, f.read_text()
    t = re.sub(r"\n?    <!-- key-link -->.*?<!-- /key-link -->", "", t, flags=re.S)
    t = re.sub(r"\n*    <!-- nature-link -->.*?<!-- /nature-link -->", "", t, flags=re.S)
    k = keys.get(pg) if SHOW_TREEID else None
    if k:
        primary = any(p["eth"].get("primary") for p in plants if p.get("eth", {}).get("page") == pg)
        qs = "g=" + urllib.parse.quote(k[0]["g"]) + (f"&amp;sp={k[0]['sp']}" if len(k) == 1 or primary else "")
        t = t.replace("\n\n    <h2>History and uses</h2>",
                      f'\n    <!-- key-link --><a class="keylink" href="/treeid/?{qs}">Not sure? Key it out in Identify a Tree →</a><!-- /key-link -->\n\n    <h2>History and uses</h2>', 1)
        if ".keylink {" not in t:
            t = t.replace("  </style>", "    " + KEYCSS + "\n  </style>", 1)
    s = specs.get(pg)
    if s:
        links = " · ".join(f'<a href="/nature/{p["slug"]}/">{E(p["common"])}</a>' for p in sorted(s, key=lambda p: p["common"]))
        lab = "Species page" if len(s) == 1 else "Species pages"
        t = t.replace("\n\n    <h2>Sources</h2>",
                      f'\n\n    <!-- nature-link --><h2>Santa Clara County Species List</h2>\n    <p>{lab}: {links}</p><!-- /nature-link -->\n\n    <h2>Sources</h2>', 1)
    f.write_text(t)
# ---- Annual Wildflowers key: inject traits merged with names from plants.json
wfp = root / "wildflowers" / "index.html"
wfd = json.loads((root / "data" / "wildflowers.json").read_text())["species"]
allp = {p["slug"]: p for p in plants if p.get("slug")}
PHEN = json.loads((root / "data" / "phenology.json").read_text())
def peak_months(s):
    """Peak bloom months, or None. See "Bloom timing" in README.md for the rule."""
    fl = (PHEN["species"].get(s["slug"]) or {}).get("fl")
    if not fl or sum(fl) < 30:
        return None
    rate = [f / e for f, e in zip(fl, PHEN["effort"])]
    k = max(range(12), key=lambda i: rate[i])
    listed = [(s["mo"][0] - 1 + i) % 12 for i in range((s["mo"][1] - s["mo"][0]) % 12 + 1)]
    if k not in listed:
        return None
    a = b = k
    while b - a < 11 and rate[(a - 1) % 12] >= 0.6 * rate[k]:
        a -= 1
    while b - a < 11 and rate[(b + 1) % 12] >= 0.6 * rate[k]:
        b += 1
    span = {i % 12 for i in range(a, b + 1)}
    if sum(fl[i] for i in span) < 20:  # too thin to call a peak
        return None
    return [m + 1 for m in listed if m in span]
merged = []
for s in wfd:
    p = allp[s["slug"]]
    pk = peak_months(s)
    merged.append({**s, **({"pk": pk} if pk else {}), "sci": taxon(p["sci"]) if "×" not in p["sci"] else p["sci"], "common": p["common"], "family": p["family"],
                   "origin": p["origin"], "originText": p["originText"], "ph": 1 if (nat / s["slug"] / "photo.jpg").exists() else 0})
wt = wfp.read_text()
wt = re.sub(r"/\*WF\*/.*?/\*END WF\*/", lambda m: "/*WF*/" + json.dumps(merged, ensure_ascii=False, separators=(",", ":")) + "/*END WF*/", wt, flags=re.S)
wfp.write_text(wt)
# ---- Wild Edibles: strip of months when fruit (any stage) is recorded in the county
FRUIT_NOUN = {"acorns": "acorns", "california-bay-nuts": "bay nuts", "california-rose-hips": "rose hips"}
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
wep = root / "ethnobotany" / "index.html"
we = re.sub(r"\s*<!-- fruit -->.*?<!-- /fruit -->", "", wep.read_text(), flags=re.S)
nfruit = 0
for key, v in PHEN["fruit"].items():
    if sum(v["fr"]) < 100:  # too few records for a trustworthy shape
        continue
    m = re.search(rf'<details class="plant" id="{key}" data-months="([^"]*)">.*?(\n\s*<a class="more")', we, re.S)
    pick = {int(x) for x in m.group(1).split(",")}
    rate = [f / e for f, e in zip(v["fr"], PHEN["effort"])]
    top, noun, cells, most = max(rate), FRUIT_NOUN.get(key, "fruit"), "", []
    for i, r in enumerate(rate):
        lv = 2 if r >= 0.6 * top else 1 if r >= 0.15 * top else 0
        if lv == 2:
            most.append(MONTHS[i])
        cells += f'<span class="l{lv}{" pick" if i + 1 in pick else ""}">{MONTHS[i][0]}</span>'
    block = f"""
          <!-- fruit --><p class="fh"><b>When {noun} {"is" if noun == "fruit" else "are"} seen here</b></p>
          <div class="fr" role="img" aria-label="Most often recorded in {", ".join(most)}">{cells}</div>
          <p class="fn">Darker means recorded more often in the county, <b>unripe included</b>. Outlined months are the picking season.</p><!-- /fruit -->"""
    we = we[:m.start(2)] + block + we[m.start(2):]
    nfruit += 1
wep.write_text(we)
print(nfruit, "fruiting strips")
# ---- Build a Plant Palette (formerly Garden Ideas, Plan a Garden and Plant Palette Builder): inject traits merged with names from plants.json
palp = root / "palette" / "index.html"
pal_rows = []
for s, v in PAL.items():
    p = allp[s]
    if not p.get("page", True):  # workspace-only entries (cultivars) stay out of the public Build a Plant Palette page
        continue
    if s in NOREC:  # on the do-not-recommend list
        continue
    pal_rows.append({"s": s, "n": p["common"], "i": p["sci"], "o": {"native": "n", "naturalized": "z"}.get(p["origin"], "p"), "t": v["t"], "u": v["sun"], "w": v["w"],
                     "h": v["h"], "b": v["b"], "c": v["c"], "e": v.get("e", 0), "k": (len(p.get("cultivars", [])) if SHOW_CULTIVARS else 0) + len(p.get("varieties", [])),
                     "g": v.get("g", ""), "col": WTP.get(s, {}).get("col", "").replace("g", ""), "fc": WTP.get(s, {}).get("fc", "").replace("g", ""),
                     "ev": WTP.get(s, {}).get("ev", ""), "x": ("C" if "C" in WTP.get(s, {}).get("ft", "") else "") + ("F" if set("FA") & set(WTP.get(s, {}).get("ft", "")) else ""),
                     "ph": thumb_for(nat / s) or "", "iq": photo_name(p), **({"bd": board_for(nat / s)} if board_for(nat / s) else {}), **({"w2": v["w2"]} if v.get("w2") else {}), **({"wn": p["warn"]} if p.get("warn") else {}), **({"ct": p["contain"]} if p.get("contain") else {})})
# ---- Photo credits: every borrowed (Creative Commons) photo in one list, linked from the footers
CHG = "Cropped square where it appears as a small card image; otherwise unchanged."
def _crow(p, c, img):
    return (f'      <li><a class="cth" href="/nature/{p["slug"]}/"><img src="/nature/{p["slug"]}/{img}" alt="" loading="lazy"></a>'
            f'<div><a class="cpl" href="/nature/{p["slug"]}/">{E(p["common"])}</a><br>'
            f'<a href="{E(c["source"])}" target="_blank" rel="noopener">“{E(credit_title(c))}”</a> by {E(c["by"])}, '
            f'<a href="{E(c["licenseUrl"])}" target="_blank" rel="noopener">{E(c["license"])}</a>, via {E(c["via"])}. '
            f'<span class="cch">{E(c.get("changes", CHG))}</span></div></li>\n')
crows = ""
for p in sorted(pages, key=lambda p: p["common"].lower()):
    if p.get("photoCredit") and (nat / p["slug"] / "photo.jpg").exists():
        crows += _crow(p, p["photoCredit"], thumb_for(nat / p["slug"]))
    for fn, c in sorted(p.get("photoCredits", {}).items()):
        if (nat / p["slug"] / fn).exists():
            crows += _crow(p, c, gallery_thumb(nat / p["slug"] / fn))
(root / "credits").mkdir(exist_ok=True)
(root / "credits" / "index.html").write_text(page("Photo credits | Oak & Apricot",
    "Credits for the photos on Oak & Apricot that were taken by other photographers and are used under Creative Commons licenses.",
    f"""    <p class="crumb"><a href="/">Oak &amp; Apricot</a> › <a href="/nature/">Species List</a></p>
    <h1>Photo credits</h1>
    <p>Most photos on this site were taken by Duncan Keller. The ones listed here were taken by other photographers, who shared them under Creative Commons licenses. Thank you to each of them. Each photo keeps its own license, linked beside it.</p>
    <ul class="credits">
{crows}    </ul>
""", """
    .credits { list-style:none; margin:1rem 0; padding:0; }
    .credits li { display:flex; gap:0.9rem; align-items:flex-start; padding:0.8rem 0; border-top:1px solid var(--line); }
    .credits .cth img { display:block; width:88px; height:88px; object-fit:cover; border-radius:8px; }
    .credits .cpl { font-weight:700; }
    .credits .cch { color:var(--muted); font-size:0.92rem; }
    .crumb { font-size:0.95rem; }
"""))

# ---- About page: who makes the site. The wording is Duncan's own (rewritten by him on December 31, 2026, in his private draft doc;
# the Plant Suitability Assessment part was rewritten at his request on January 2, 2027). Change the wording only with him.
(root / "about").mkdir(exist_ok=True)
ABOUT_STUB = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Oak &amp; Apricot</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="https://oakandapricot.com/">
<script>
// The About page is down for a rewrite (December 31, 2026). Old links land on the homepage.
location.replace("/");
</script>
<noscript><meta http-equiv="refresh" content="0; url=/"></noscript>
</head>
<body>
<p>This page is being rewritten. Back to <a href="/">Oak &amp; Apricot</a>.</p>
</body>
</html>
'''
if not SHOW_ABOUT:
    (root / "about" / "index.html").write_text(ABOUT_STUB)
else:
    (root / "about" / "index.html").write_text(page("About | Oak & Apricot",
    "About Oak & Apricot and Duncan Keller, who makes it: a local plant guide for the Santa Clara Valley.",
    """    <p class="crumb"><a href="/">Oak &amp; Apricot</a></p>
    <h1>About</h1>
    <h2>The importance of place</h2>
    <p>Thanks for visiting Oak &amp; Apricot. The name is inspired by two iconic trees associated with the Santa Clara Valley and its surrounding hills.</p>
    <p class="sub"><strong>Oak</strong> has occupied the region for millions of years. However, only in “recent” times (~10,000 years ago) did the valley oak (<i>Quercus lobata</i>), coast live oak (<i>Quercus agrifolia</i>), and human beings (<i>Homo sapiens</i>) begin to co-exist in the valley. Indigenous peoples formed a reciprocal relationship with these trees, which included collecting acorns as a staple food source and conducting controlled burns of surrounding vegetation that supported tree health.</p>
    <p class="sub"><strong>Apricot</strong> has no evolutionary roots in the valley, but it represents a revolution in fruit production and preservation. The arrival of foreign populations, innovations in rail transportation, and the ubiquity of excellent topsoil helped drive the conversion of oak savannah to a blanket of orchards covering the valley. Like the closely related cherry, prune, peach, and nectarine, the apricot is characterized by early-season blooms. The stunning spectacle of trees blooming <i>en masse</i> early in the season was the basis for the name, “Valley of Heart’s Delight.”</p>
    <p class="sub"><strong>Place</strong> is a concept distinct from mere “space.” It looks beyond a position that objects happen to occupy through a succession of chance events. While the “where” is inextricable from Place, the interplay of the human person with lived experience, social interaction, work, memories, land, family history, and more brings to life a complex source of meaning.</p>
    <p class="sub">Two books have been an important part of my formation on this subject—<i>Belonging: A Culture of Place</i> by bell hooks, and <i>Valley of Heart’s Delight: Environment and Sense of Place in the Santa Clara Valley</i> by Anne Marie Todd.</p>
    <h2>About Duncan Keller</h2>
    <div class="who">
    <img class="headshot" src="/images/duncan-keller.jpg" alt="Duncan Keller" width="900" height="1200" />
    <p class="sub"><strong>Bio:</strong> I’m a homegrown Santa Clara County resident, and I’ve spent my working life with plants in and around this valley. Those who know me are aware of how fiercely I claim it as home. I feel most grounded when visiting Martial Cottle Park, Santa Teresa County Park, Sierra Azul Open Space Preserve, Los Alamitos Creek Trail, Coyote Creek Trail, and Coyote Valley.</p>
    <p class="sub">A couple of times a year I take friends and family up the coast on mushroom forays, wandering through stands of redwood, tanoak, and Douglas-fir. At least one trip each year includes someone who has never been out before, and my favorite part is watching the change in the adults, who take on a childlike curiosity and excitement. At home I do some light gardening, lately leaning toward drought-tolerant, low-maintenance natives.</p>
    </div>
    <p class="sub"><strong>Professional profile:</strong> From 2020 to 2025 I worked in fine gardening and at a retail nursery, finishing my Master of Science degree in Environmental Studies at San José State University during the first half of that time. In the summer of 2025 I visited more than 1,300 street trees in South San José to study how newly planted trees survive and how replacement species are chosen. Now a Certified Arborist (WE-15539A) and Certified Urban Forest Professional with the International Society of Arboriculture (ISA), I serve as Staff Arborist for an amazing firm of consulting arborists. Oak &amp; Apricot is my side venture; <i>I don’t offer arborist services through Oak &amp; Apricot.</i></p>
    <p class="sub"><strong>Martial Cottle Park:</strong> Martial Cottle Park, a working farm preserved in the middle of San José, is the source of much of my inspiration. My graduate research was there, and I’ve kept coming back as a volunteer:</p>
    <ul class="sub">
      <li>helping Our City Forest water trees in the arboretum</li>
      <li>maintaining the crop education signs</li>
      <li>mapping the park’s regulatory signs into an inventory for the ranger</li>
      <li>inventorying the plants in the pollinator hedgerow and where each one grows</li>
      <li>leading a pollinator walk at a park event</li>
    </ul>
    <h2>What does Oak &amp; Apricot offer?</h2>
    <p><strong>1) A local botanical resource:</strong> If you have grown plants, you’re probably well aware that what thrives in one place may die in another. I believe that no single person can become an expert on growing all plants in all places. The many words I read and online videos I watched early on were marginally helpful, but until I began unintentionally killing plants, observing local plant phenology (how plants “behave” throughout the seasons), and speaking with many locals about their own difficulties, I didn’t truly learn. This website is primarily a resource for those who would like to learn about all kinds of local plants in the context of Place, rather than find generic plant information.</p>
    <p><strong>2) On the horizon, Plant Suitability Assessments:</strong></p>
    <p>A question I often hear is some version of, “I don’t necessarily want a complete design, I just want to know what will and won’t work in my yard.” I’m developing a service around that question. It has three parts:</p>
    <ul>
      <li><strong>Plant Palette Builder (free, available now):</strong> on the <a href="/palette/">Build a Plant Palette</a> page, you put together a list of plants that suit your spot and each other.</li>
      <li><strong>Plant Suitability Report (in development):</strong> you send me your list, and I visit the site to look at conditions such as sun, soil, drainage, irrigation, and what is already growing. You then get a written report covering which of your plants should work, which could work and under what conditions, which likely won’t and why, and what to consider instead.</li>
      <li><strong>Garden Care Plan (optional add-on, in development):</strong> once your plants are chosen, a season-by-season guide to watering, pruning, and what to watch for, written for your garden.</li>
    </ul>
    <p>The report will be written for you first, and clear enough to hand to a landscaper or designer. It won’t include a planting design or installation.</p>
    <p>I’m not taking paid work yet. For now the best help is feedback: try the tools and tell me what works and what doesn’t (my email is under Contact below).</p>
    <h2>Privacy</h2>
    <p>This site doesn’t track you. There are no ads, no analytics, no cookies and no sign-up. The only information I receive is what you choose to email me.</p>
    <h2>About AI on this site</h2>
    <p>I actively curate this website, but much of it is possible only with the help of AI. A project of this size would simply be impossible for me without it. I use my own expertise to curate what goes in and to check it for accuracy, but there may be the occasional error.</p>
    <p>The project is still in an early phase: some plants lack photos, and gaps in the information are still being filled and corrected. If anything looks like it needs correcting, please let me know, so this can become, and continue to be, an authoritative local botanical guide.</p>
    <h2>Contact</h2>
    <p><a href="mailto:duncan@oakandapricot.com">duncan@oakandapricot.com</a></p>
""", """
    .crumb { font-size:0.95rem; }
    .headshot { float:right; width:min(38%, 230px); height:auto; margin:0.2rem 0 0.8rem 1.1rem; border-radius:12px; }
    .who { display:flow-root; }
    .sub { margin-left:1.2rem; }
    ul.sub { padding-left:1.4rem; }
    @media (max-width:480px) { .headshot { float:none; display:block; width:min(70%, 260px); margin:0.4rem 0 1rem; } }
"""))
pt = palp.read_text()
pt = re.sub(r"/\*PAL\*/.*?/\*END PAL\*/", lambda m: "/*PAL*/" + json.dumps(pal_rows, ensure_ascii=False, separators=(",", ":")) + "/*END PAL*/", pt, flags=re.S)
palp.write_text(pt)
# ---- San José Street Tree Project: link each study taxon to its species page
sjp = root / "sjtrees" / "index.html"
st = re.sub(r'<a class="sp" href="/nature/[^"]*/">(.*?)</a>', r"\1", sjp.read_text())
sjsci = {taxon(p["sci"]).replace("×", "").replace("  ", " ").split(" '")[0].strip(): p["slug"] for p in pages if p.get("sj")}
sjsci = {re.sub(r"\s+", " ", k): v for k, v in sjsci.items()}
# Study taxa named at genus level ("Lagerstroemia spp.") that link to one species page.
SJ_GENUS = {"Lagerstroemia": "crape-myrtle"}
def sjlink(m):
    name = re.sub(r"\s+", " ", m.group(2).replace("×", "")).strip()
    slug = sjsci.get(name) or SJ_GENUS.get(name)
    return f'<a class="sp" href="/nature/{slug}/">{m.group(1)}</a>' if slug else m.group(1)
st = re.sub(r"(<em>([^<]+)</em>(?: spp\.)? \([^)]+\))", sjlink, st)
if "a.sp{" not in st:
    st = st.replace("</style>", "a.sp{color:inherit;text-decoration:underline;text-decoration-style:dotted;text-underline-offset:3px}\n</style>", 1)
sjp.write_text(st)
print(len(pages), "species pages,", len(merged), "wildflowers,", st.count('class="sp"'), "study links")
