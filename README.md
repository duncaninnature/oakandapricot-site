## Data and Use

This project is an independent, public-interest effort focused on San José’s urban forest.

Content and data presented here are provided for general informational purposes.  
Reuse is permitted with attribution.

This work does not include exact tree locations, homeowner-specific findings, or property-level conclusions.

## Plant cross-links

`plants.json` is the shared species list behind Santa Clara County Species List: one entry per species, with its summary and origin, naming the O&A pages that cover it. The Tree ID Field Guide reads it directly to link species to their ethnobotany profiles. After editing it, run `python3 scripts/build_site.py` to rebuild the species pages under `/nature/`, the A–Z index, and the cross-links on the ethnobotany profiles. To add a photo to a species page, save it as `nature/<slug>/photo.jpg` and rebuild. Extra photos saved as `photo-2.jpg`, `photo-3.jpg` and so on appear as a gallery of thumbnails under the main photo. Originals live in Duncan's Google Drive (Open Arboretum → 01 — Plant Photos); new uploads land in its Inbox folder, and everything there is meant for the website.

## County records check

`data/county_records.csv` lists every species in the Tree ID Field Guide with its Santa Clara County evidence: iNaturalist observations (wild and cultivated, place 1250) and, where iNaturalist had none, the San José street tree inventory. Species with no record are hidden in the key by default (a "Show them" link brings them back). The list of hidden species lives in `NOREC` near the top of the key's script; update both when new records turn up.
