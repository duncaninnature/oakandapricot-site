## Data and Use

This project is an independent, public-interest effort focused on San José’s urban forest.

Content and data presented here are provided for general informational purposes.  
Reuse is permitted with attribution.

This work does not include exact tree locations, homeowner-specific findings, or property-level conclusions.

## Plant cross-links

`plants.json` is the shared species list behind Nature of Santa Clara County: one entry per species, with its summary and origin, naming the O&A pages that cover it. The Tree ID Field Guide reads it directly to link species to their ethnobotany profiles. After editing it, run `python3 scripts/build_site.py` to rebuild the species pages under `/nature/`, the A–Z index, and the cross-links on the ethnobotany profiles. To add a photo to a species page, save it as `nature/<slug>/photo.jpg` and rebuild.
