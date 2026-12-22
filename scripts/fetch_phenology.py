"""Pull month-by-month flowering counts for the Seasonal Wildflowers from iNaturalist.

Writes data/phenology.json. Counts are research-grade observations in Santa Clara
County (place 1250) that iNaturalist users annotated "Flowers". "effort" is every
verifiable observation of anything in the county by month, used to correct for
people observing more in spring. Run once or twice a year, then build_site.py.
Resumes where it left off; pass --fresh to start over.
"""
import datetime, json, pathlib, sys, time, urllib.error, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "phenology.json"
API = "https://api.inaturalist.org/v1/"
PLACE = 1250


# Entries whose listed name iNaturalist has no single taxon for: use this taxon instead.
OVERRIDE = {"wild-radish": "Raphanus"}  # hybrid swarm; the genus covers all of it here


def get(path, **q):
    url = API + path + "?" + urllib.parse.urlencode(q)
    for n in range(5):
        try:
            time.sleep(1)
            req = urllib.request.Request(url, headers={"User-Agent": "oakandapricot.com phenology"})
            return json.load(urllib.request.urlopen(req, timeout=40))
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or n == 4:
                raise
            time.sleep(15 * (n + 1))


def hist(**q):
    r = get("observations/histogram", place_id=PLACE, interval="month_of_year", date_field="observed", **q)
    return [r["results"]["month_of_year"].get(str(m), 0) for m in range(1, 13)]


def resolve(names):
    """Exact name match first; otherwise a synonym iNaturalist itself maps to one taxon."""
    for i, name in enumerate(names):
        res = get("taxa", q=name, iconic_taxa="Plantae", per_page=10)["results"]
        for t in res:
            if t["name"].lower() == name.lower():
                return t, "exact" if i == 0 else "synonym"
        for t in res:
            if (t.get("matched_term") or "").lower() == name.lower():
                return t, "synonym"
    return None, None


def main():
    plants = {p["slug"]: p for p in json.loads((ROOT / "plants.json").read_text())["plants"] if p.get("slug")}
    species = json.loads((ROOT / "data" / "wildflowers.json").read_text())["species"]
    out = json.loads(OUT.read_text()) if OUT.exists() and "--fresh" not in sys.argv else {"species": {}}
    out["about"] = "Made by scripts/fetch_phenology.py; see its notes. fl = flowering observations, January to December."
    out["pulled"] = datetime.date.today().isoformat()
    out["effort"] = hist(verifiable="true")
    for s in species:
        if out["species"].get(s["slug"]):
            continue
        p = plants[s["slug"]]
        t, how = resolve([OVERRIDE.get(s["slug"], p["sci"])] + p.get("syn", []))
        out["species"][s["slug"]] = {"taxon": t["id"], "name": t["name"], "match": how,
            "fl": hist(taxon_id=t["id"], quality_grade="research", term_id=12, term_value_id=13)} if t else None
        OUT.write_text(json.dumps(out, ensure_ascii=False, indent=0))
    print(len(out["species"]), "species")


main()
