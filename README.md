## Data and Use

This project is an independent, public-interest effort focused on San José’s urban forest.

Content and data presented here are provided for general informational purposes.  
Reuse is permitted with attribution.

This work does not include exact tree locations, homeowner-specific findings, or property-level conclusions.

## Plant cross-links

`plants.json` is the shared species list behind Santa Clara County Species List: one entry per species, with its summary and origin, naming the O&A pages that cover it. The Tree ID Field Guide is no longer part of the site (see "Tree ID Field Guide" below). After editing it, run `python3 scripts/build_site.py` to rebuild the species pages under `/nature/`, the A–Z index, and the cross-links on the ethnobotany profiles. To add a photo to a species page, save it as `nature/<slug>/photo.jpg` and rebuild. A borrowed Creative Commons photo gets `"photoCredit"` in `plants.json` (`by`, `license`, `licenseUrl`, `via`, `source`, optional `title` and `changes`): the build prints the credit line under the photo with the work's title (the Commons file name unless `title` is given), author, license link and a note of changes (default: cropped square for card images; say so in `changes` if the photo was also scaled down); for now the species counts in the "Only plants with photos" filter like any other (Duncan, December 29, 2026); record it in `data/photo_sources.json` with `"borrowed": true` and replace it when Duncan sends his own (December 29, 2026). An optional `"thumbPos": [x, y]` (0 to 1 each) sets where the square card image is cropped from, for photos whose subject is off center; delete `thumb.jpg` after changing it so the build remakes it. An optional `"compare": {"slug", "text"}` prints a "Telling it from …" line with a link to the look-alike's page (first pair: the two bottlebrushes, December 29, 2026; wording not yet checked by Duncan in the field). An optional `"photoCap"` in `plants.json` puts a caption under the main photo (text between asterisks is set in italics), for group pages where the photo shows one particular species. Extra photos saved as `photo-2.jpg`, `photo-3.jpg` and so on appear as a gallery of thumbnails under the main photo. The build makes a small tile for each one (`t-2.jpg`, `t-3.jpg`, ...) when Pillow is installed, so a page with many photos stays light; each tile links to the full photo. Originals live in Duncan's Google Drive (Open Arboretum → 01 — Plant Photos); new uploads land in its Inbox folder, and everything there is meant for the website.

## Photo credits and licenses

`/credits/` is built by `scripts/build_site.py` from every species with `"photoCredit"` (main photo) or `"photoCredits"` (borrowed gallery photos, keyed by file name such as `photo-2.jpg`, credited under the gallery as "Photo 2"); the shared page footer and a line on the palette page link to it. Borrowed photos are not Duncan's and are not covered by this repository's license: each stays under the Creative Commons license named in its credit (December 29, 2026).

Borrowed photos taken down again, not to be re-used: European white birch, `File:Betula_pendula_Finland.jpg` on Wikimedia Commons (up and down on December 31, 2026). It is labeled *Betula pendula* but was taken at Inari in northern Finland, where the birch stands are mostly downy birch (*B. pubescens*), and the trees look like it; Duncan did not want to risk an inaccurate photo. American arborvitae, two files, same day: `File:Thuja_occidentalis_at_Hyderabad_Botanical_Garden.jpg` was held back and never used (upright sprays, probably Oriental arborvitae), and `File:Thuja_occidentalis,_Campos_do_Jordão.jpg` went up and came down again because a photo at that distance cannot rule out western redcedar. For photos like these, ask Duncan before putting one up: he wants no photo whose species rests only on the Commons label when a look-alike cannot be ruled out.

## County records check

`data/county_records.csv` lists every species in the Tree ID Field Guide with its Santa Clara County evidence: iNaturalist observations (wild and cultivated, place 1250) and, where iNaturalist had none, the San José street tree inventory. Species with no record are hidden in the key by default (a "Show them" link brings them back). The list of hidden species lives in `NOREC` near the top of the key's script, which is now in Duncan's private copy of the key, not in this repository; update both when new records turn up.

## About page

The About page's wording is Duncan's own: he took the page down on December 31, 2026, rewrote it himself in a private draft, and had it put back the same day. Change the wording only with him. The text lives in the About block of `scripts/build_site.py`. `SHOW_ABOUT = False` there turns `/about/` into a redirect to the homepage and drops the About link from the shared footer; the hand-written pages carry their own About links (the `about-link` paragraph on the homepage, "About Oak & Apricot" beside the photo credits line on `/palette/`, and " · About" in the footers of `/research/`, `/sjtrees/`, `/wildflowers/` and every page under `/ethnobotany/`), which have to be removed or restored by hand. The headshot is `images/duncan-keller.jpg`.

## Tree ID Field Guide (private since December 31, 2026)

The Tree ID Field Guide ("Identify a Tree", formerly at `/treeid/`) was taken off the public site on December 31, 2026: Duncan is not confident enough in it to have it out there and does not have the time to check it. He keeps it as a private artifact outside this repository. `/treeid/` now redirects to the Species List, the homepage button is gone, and `SHOW_TREEID = False` in `scripts/build_site.py` leaves out every link to it (the "Key it out" card on species pages, "Identify a Tree →" on Species List cards, the line in the key's note, and the button on Wild Edibles profiles). `"key"` (`g` group, `sp` species code) stays in `plants.json`: the build still uses it to tell which species are trees, and the private key is matched to species by it. Do not put the key's page back in this repository unless Duncan asks.

## Learn more links

Every species page ends with a "Learn more" list built by `scripts/build_site.py`: CalPhotos, iNaturalist and Plants of the World Online on all pages; Jepson eFlora and Calflora for wild and naturalized plants; Calscape for California natives; SelecTree for trees; Missouri Botanical Garden Plant Finder for planted non-natives; Cal-IPC (`CALIPC`) for species in the Cal-IPC Inventory; and the UC IPM Weed Gallery (`UCIPM`) for weeds. Add a species to `CALIPC` or `UCIPM` by hand when it has a page on those sites.

## Street tree study links

Species in `plants.json` with `"sj": true` appear in the San José Street Tree Project. `scripts/build_site.py` gives their species pages a button to the study and links each *Genus species* (common name) on `/sjtrees/` to its species page. To link a new taxon, add `"sj": true` to its entry and rebuild.

## Seasonal Wildflowers

`data/wildflowers.json` holds the traits behind `/wildflowers/`; names, families and origins come from `plants.json` (entries with `"wf": true`). The build injects the merged data into the page.

## San José street tree counts

`data/sj_street_tree_counts.csv` holds tree counts by name from the City of San José's street tree inventory (Open Data "Street Trees" layer, queried December 2026; names with 20 or more trees, as the city spells them). Species with 20 or more trees have pages, except two likely misidentifications (Castanea dentata, Juglans californica). `"sjTrees"` in `plants.json` is the count for that species with its cultivars and synonyms pooled, shown as a tag on the species page.

## Nursery plants and cultivars

Species with `"nursery"` in `plants.json` were listed by a local nursery (`ocf` and `sw` are codes for two local nurseries; lists read December 2026). Nursery names, tags and prices stay off the site and out of its photos. Don't blur, soften or otherwise retouch a photo unless Duncan asks for it; if a nursery name or tag shows, check with him first (Duncan, December 24, 2026). `"cultivars"` holds the named selections those nurseries listed, each with `name`, an optional `trade` name, an optional `group` heading and an optional `note`. Cultivars appear as a section on the species page, not as pages of their own, and the Species List search matches them. From December 29, 2026 each cultivar `note` gives basic features and size, added plant by plant as photos come in; `data/cultivar_sources.json` records where each note came from and which names have no trusted source yet. They were hidden from December 22 to 29, 2026 and are public again under the heading "Cultivars and selections" (`SHOW_CULTIVARS` in the build); the "sold at local nurseries" line stays off (`SHOW_TRADE`).
`wt` in `"nursery"` marks plants found in a regional wholesale availability list (December 2026); the supplier is not named on the site, and no prices, sizes or quantities were kept.
Perennials, grasses and vines from the same list carry `"habit"` (`perennial`, `grass` or `vine`); the import lives outside the repo and was run once (December 2026).
Vegetables and herbs carry `"habit"` (`vegetable` or `herb`), `"plant"` (when to plant), `"mg"` (the UC Master Gardeners of Santa Clara County page the entry draws on) and `"varieties"` (their recommended and plant-sale varieties). Summaries are Oak & Apricot's own.
The ethnobotany guide covers only native, naturalized and invasive plants (December 2026). Planted-only species have species pages but no profile; removed profiles remain in the git history before this change.
Garden annuals carry `"habit": "annual"` plus `"season"` (cool or warm), `"sun"`, `"ht"` and `"bloom"`, shown as an at-a-glance line; these fields are the start of a plant-selection index. Annuals with `"mg"` come from the UC Master Gardeners of Santa Clara County ornamental trial and plant-sale lists.

## Plan a Garden (formerly Plant Palette Builder)

`/palette/` is Plan a Garden: every question is optional. Sun, water and the "More about the spot" answers rule plants out; the "Nice to have" answers (style, flower and foliage color, features) only mark matching plants and list them first. Plants are grouped into layers, with a bloom-season tally for the plants picked. Traits live in `data/palette.json` (per slug: `t` type, `sun` the spots it suits from f full sun, a afternoon sun, p morning sun or dappled light, s shade, `w` water 1–4, `h` height in feet, `b` bloom seasons from w/s/u/f, `c` native communities, `e` edible, `g` garden flags) and are injected by `scripts/build_site.py`, which adds flower color, foliage color, evergreen or deciduous, fall color and fragrance from `data/whatsthat.json`. A species appears only if it is in `data/palette.json`; invasive plants are left out.

`g` flags (December 2026): styles D modern, J Japanese, T tropical, C cottage, M Mediterranean; limits X frost tender, N not for hot spots, Z needs fast drainage (left out for heavy clay); uses P good in pots, B bees and butterflies, U hummingbirds, R deer resistant, Q cut flowers, S screen or hedge, L lawn replacement. Oak woodland and xeriscape styles, food forest, raised bed, container (for small plants) and "under oaks" are worked out on the page from type, height, water, sun and community. All traits are unchecked first drafts. Safety filters (pet- and kid-safe, low pollen, fire-resistant) are deliberately not included yet.

## Species List key (formerly What's That Plant?)

The Species List (`/nature/`) shows every species as a photo card and has a plain-language elimination key built in: the "Don't know the name?" button. It replaced the separate What's That Plant? page in December 2026; `/whatsthat/` now redirects to it and passes old answers along. The Tree ID Field Guide was its botanical counterpart until it was taken off the site on December 31, 2026.

The first question, "Where is it growing?", is worked out by `where()` in `scripts/build_site.py` from each species' origin, nursery listing and street tree count. The other questions read `data/whatsthat.json` (per slug: `t` type, `t2` an optional second type, `h` height, `b` bloom seasons, `col` flower colors, `lf` leaf kind, `fc` foliage color, `ev` evergreen/deciduous/mixed, `ft` features: T thorns, A aromatic leaves, S sticky or resinous leaves, H fuzzy leaves, M milky sap, F fragrant flowers, B showy fruit, P pods, N cones, acorns or nuts (incl. gumnuts), Y catkins, X fluffy or feathery seeds, W winged seeds, U burs or sticky seeds, K bark, R colorful stems or twigs, D weeping branches, C fall color). `b` bloom seasons use w = Dec–Feb, s = Mar–May, u = Jun–Aug, f = Sep–Nov; a plant is listed for every season it blooms in, even partly (bloom seasons reviewed December 2026). Traits are unchecked first drafts; invasive plants are included.

The closer-look questions added in December 2026 use more keys in the same file, each a string of every value that fits, and each optional: `ls` leaf size (1 smaller than a fingernail, 2 to thumb length, 3 to palm-sized, 4 bigger than a hand; one leaflet for compound leaves), `la` arrangement (o pairs, a staggered, w rings, b from the base), `le` edge (s smooth, t toothed, l lobed, p spiny), `gl` surface (g glossy, d dull, left out when in between), `un` underside (p pale, white or rusty; s plain), `ng` new growth (r red or bronze, g green), `fs` flower shape (d daisy, o open or cup, t trumpet, b bell, p pea, l two-lipped, m pompom or brush), `pc` petals (3, 4, 5, 6, m many), `fz` flower size (1 under a pea, 2 to a dime, 3 to a golf ball, 4 larger), `fi` how flowers are carried (s single, c bunches, k spikes, u flat-topped heads, h hanging), `sh` overall shape (n narrow, c cone, r rounded, v wide or vase, m mound, s mat or trailing, f fountain of blades) and `fr` fruit color (r o y p v b k w g, n brown). These too are unchecked first drafts. Square stems, sun, water and setting are not stored: the build works them out from the plant family, `data/palette.json` and `data/wildflowers.json`.

Safeguards against over-eliminating: a blank value never rules a plant out; one-sided traits (gloss, underside, new growth, square stems, sun, water) only rule out plants recorded as the opposite; the four flower-detail questions appear only after flower color or bloom month is answered; the closer-look and spot groups start folded; and once three questions are answered, plants that miss on exactly one answer are listed under "Close matches" with the reason.

A species with no entry in `data/whatsthat.json` is never ruled out by those questions. It is listed under "Might also match (details not yet recorded)" until its traits are added, so that group doubles as the to-do list. Vegetables and kitchen herbs have no entries yet.

Cards show `nature/<slug>/thumb.jpg`, which the build makes from `photo.jpg` when Pillow is installed (`pip install pillow`); without it the card uses `photo.jpg`. Species without a photo get a "Photo to come" card.

## Page names (December 2026)

Homepage buttons, in order: Species List (`/nature/`), Wild Edibles (`/ethnobotany/`, formerly the South Bay Ethnobotany Guide), Build a Plant Palette (`/palette/`; called Plan a Garden until December 28, 2026, then Garden Ideas for a few hours), Identify a Tree (`/treeid/`, formerly the Tree ID Field Guide), Seasonal Wildflowers (`/wildflowers/`) and Research (`/research/`). Addresses did not change. Research is a hub page listing research projects; the San José Street Tree Project (`/sjtrees/`) is the first. Older sections of this README still use the former names.

Wild Edibles profiles no longer carry recipes (removed December 2026; they remain in the git history before that change). Each profile keeps identification, look-alikes, safety notes, history and uses, harvest and sources.

## Photo links

Outside photo sources are a core feature, not a fallback. Every species page has a "More photos" row under the photo (iNaturalist and CalPhotos always; Calscape for natives; SelecTree for trees), and it stays when Duncan's own photo is added. On the Species List, a card with no photo links to iNaturalist from the photo area, and in key results a card with a photo gets a "More photos" link. Plan a Garden rows without a photo link the same way. `photo_name()` in `scripts/build_site.py` picks the search name: the binomial, or the genus alone for group entries, hybrids and cultivars. These are plain links, so nothing loads from those sites until a visitor taps.

## Species gleaned from county records (December 2026)

195 wild species were added from iNaturalist's Santa Clara County records (place 1250, research-grade observations, queried 21 December 2026): the most-observed native and introduced plants that were not yet on the list. `"inat"` in `plants.json` is that species' research-grade observation count on that date, shown as a tag on its page. Whether a species is native or introduced follows iNaturalist's listing for the county, except cleavers and watercress, which follow the Jepson eFlora (native). Invasive is used only for the best-known wildland invaders and has not been checked against the Cal-IPC Inventory.

Summaries, key traits and Plan a Garden entries for these species were written from general knowledge and are unchecked first drafts. Not done for this batch: Cal-IPC or UC IPM links. Wild Edibles profiles, Seasonal Wildflowers entries and Identify a Tree links followed later the same day (next section). iNaturalist lists 981 native and 739 introduced plant taxa for the county; only the top 300 natives and top 150 introduced were reviewed.

### Follow-up: edibles, wildflowers and tree key (21 December 2026)

- **Wild Edibles:** 11 new profiles (thimbleberry, Pacific madrone, osoberry, watercress, purple salsify, plantains, shepherd's purse, artichoke thistle, yerba santa, horehound, woolly mullein). Edibility and safety statements were checked against the pages listed under each profile's Sources; identification details are from general knowledge. Eleven more species point to existing profiles through `"eth"` in `plants.json` (two manzanitas, three gooseberries and currants, wood rose, prickly sow thistle, bull and Cretan mallow, dwarf nettle, shortpod mustard), each with a line added to that profile.
- Passed over on purpose: prickly lettuce (the sow thistle profile already says to skip it), filarees, cow parsnip and yampah (carrot-family lookalikes), all wild onions and other bulbs (brodiaeas, mariposa lilies; a three-cornered leek profile was written and then removed at Duncan's direction), pickleweed (protected bayland), pennyroyal (toxic), bracken, and minor edibles such as white clover, English daisy, cleavers, henbit, creeping woodsorrel, milkmaids and California tea.
- **Seasonal Wildflowers:** 123 species added to `data/wildflowers.json` (76 native, 47 introduced), bringing the key to 220. Traits are unchecked first drafts; where a species varies, several values are listed so the key does not rule it out. Left out: woody shrubs and vines, grasses, ferns, salt-marsh plants, and species with inconspicuous flowers. Four rare serpentine plants (Abrams' liveforever, fountain thistle, Loma Prieta hoita, smooth lessingia) are included at Duncan's direction, each with "Rare: look, don't pick" in its clue and no locations.
- **Identify a Tree:** ponderosa pine and California nutmeg were already in the key (Pines `po`, Conifer genera `to`); their species pages now link to it through `"key"` in `plants.json`.

### Second pass: more wild species and recorded ornamentals (21 December 2026)

186 more species, from three iNaturalist queries for Santa Clara County (place 1250) made on 21 December 2026:

- **Natives:** 83 species, from the natives ranked 301 onward, down to 50 research-grade observations.
- **Introduced:** 61 species, from the introduced plants ranked 151 onward, down to about 40 observations, plus a few well-known weeds below that (Bermuda grass, panic veldtgrass, Russian thistle, lawn burweed and others).
- **Ornamentals:** 37 planted species, 3 natives that are mostly sown or planted, and 2 invasive escapes (kikuyu grass, Algerian ivy), from the 400 most-recorded cultivated ("captive") plants in the county. About four in five of those 400 were already on the list, many under group entries such as Ceanothus, Lavandula or Cistus. `"inatCult"` in `plants.json` is the number of cultivated records and shows as a "garden records" tag.

Shreve oak is on the Species List but not yet in the oak group of Identify a Tree. Follow-up the same evening: four more Wild Edibles profiles (blackcap raspberry, sheep sorrel, crown daisy, borage, with sources) and four species linked to existing profiles; 96 of this pass added to the Seasonal Wildflowers key (316 total), with rare species marked "Rare: look, don't pick"; and 31 more natives and planted trees given Plan a Garden entries. Crown daisy was relabeled Invasive (Cal-IPC rates it Limited). Deep searches are closed: new species are added one at a time by name or photo. As before, summaries, traits and Plan a Garden entries are unchecked first drafts from general knowledge.

`"syn"` in `plants.json` is an optional list of older scientific names. They show as "Formerly …" on the species page and are searchable on the Species List.

## Established tree photos (December 22, 2026)

Every photo in an "Established" folder of Duncan's Drive photo archive (Open Arboretum → 01 — Plant Photos → genus → species → Established → specimen) is on its species page: 296 photos, 40 species. "Establishing" folders are left out on purpose. `data/photo_sources.json` records which Drive photo each site file came from (specimen number and camera file name) and any crop, so a later pass can tell what is already here.

How they were prepared: orientation applied, longest side 1600 px, saved again with no embedded data (about half the originals carried GPS coordinates). The card photo (`photo.jpg`) is the clearest whole-tree view; the gallery then runs flowers, fruit and leaves, bark, and defects or litter last. Twenty-nine photos are cropped (fractions of the upright photo, in `photo_sources.json`) to take out a recognizable person, a readable licence plate or company van, a street-name or park-name sign, or Duncan's own shadow or boot. Distant passers-by too small to recognize were left in.

Three older card photos that did not come from an Established folder were kept as the card photo, with the Established photos added after them: California buckeye, strawberry tree and coast live oak. Two Drive folders carry a caution in their names: "Casuarina sp. (ID pending)" (shown on the river she-oak page) and "Eucalyptus polyanthemos (provisional)" (shown on the silver dollar gum page, which mixes two trees with differently shaped leaves).

## Plan a Garden: the palette builder (December 22, 2026)

Plan a Garden now builds a starter palette instead of only filtering a list. A visitor can tap a ready-made starting point (`STARTS` in `palette/index.html`), or type plants they already want ("olive", "lomandra"); those are kept, and sun and water are read from them until the visitor answers those questions. Two chosen plants that can't share sun or water get a plain warning. "Build my palette" keeps every plant marked Keep and fills the rest by layer, using the counts under "How many of each" (default 1 tree, 3 shrubs, 3 perennials, 1 grass, 1 groundcover).

Picks are ranked by `score()`: bloom in a season nothing else covers, style and feature wishes, wanted flower colors (each wanted color represented, off-color flowers marked down), styles shared with the kept plants, and penalties for a second plant of the same genus or the same height in a layer. Origin is not scored: every non-invasive plant is treated equally. Each pick shows why it is there, and has Swap (next best fit for the same slot), Keep and Remove. "Shuffle the rest" redraws everything not kept. The full list stays below as "Browse all that fit"; adding a plant there keeps it. Kept plants and counts travel in the link (`k`, `n`).

Next step Duncan has in mind: enter the size of the area and get counts and choices from spacing and height. The counts are the hook for that; the data has mature height (`h`) but no mature width yet, which that step needs.

Correction, same day: the specimen filed in Drive as *Corymbia citriodora* (OA-S00008) was re-identified by Duncan as river red gum. Its five photos moved to the river red gum page; lemon-scented gum has no photo.

Later the same day the eight starters became 54 ideas in seven groups (Styles, California wild, Wildlife, Color and scent, The spot, Food and flowers to pick). Each `STARTS` entry is `[group, name, note, answers]`. An idea may carry its own test `m` (for example the Japanese flag, a list of desert genera, or "blooms in winter"): plants that pass are chosen first, and others fill a slot only when none pass. The idea in use is shown above the questions, travels in the link (`i`), survives Swap and Shuffle, and can be dropped.

## Bloom timing

`data/phenology.json` holds monthly flowering counts for each wildflower (research-grade iNaturalist observations in Santa Clara County annotated "Flowers") and `effort`, all verifiable county observations by month. Refresh it with `python3 scripts/fetch_phenology.py --fresh`, then rebuild. The build divides counts by effort and marks as peak the highest month plus adjoining months at 60% of it or more, kept within the listed bloom months (`mo`). No peak is given with fewer than 30 records, fewer than 20 within the peak months, or when the highest month falls outside `mo`.

`"fruit"` in the same file holds monthly counts of the "Fruits or Seeds" annotation for Wild Edibles entries. That annotation includes unripe fruit, so the strips on `/ethnobotany/` say so and never drive the "In season" tag, which comes only from each entry's hand-set `data-months`. Entries with fewer than 100 fruiting records get no strip.

## Poison warnings

`"warn"` in `plants.json` is an optional safety sentence. The build shows it as a red box on the species page and passes it to Plan a Garden, where it appears on the plant's row, in the palette and in the copied list. The Seasonal Wildflowers warning is written into that plant's `clue` in `data/wildflowers.json`. Fremont's star lily (deathcamas) is the first plant with one; other poisonous plants have not been reviewed, so a missing warning does not mean a plant is safe.

## Hard-to-contain notes

`"contain"` in `plants.json` is an optional sentence for garden plants that spread past where they are planted and are hard to remove (Duncan, December 28, 2026). The build shows it as an amber "Hard to contain" box on the species page and passes it to Build a Plant Palette as `ct`, where it appears on the plant's row, in the palette, in the plant finder and in the copied or emailed list. It is a caution, not a reason to leave the plant out. Jerusalem artichoke and Matilija poppy were the first two, followed by garden mints, spearmint, Mexican evening primrose, scouring rush, bamboos (running kinds) and bog sage; other spreaders have not been reviewed.

## Cultivar pages

Retired: see "The repository stops at species" at the end of this file. No entry in `plants.json` carries `"cultivarOf"` any more, and none should be added. What follows is kept as history.

A cultivar gets its own page once Duncan photographs it (one at a time; no blank pages ahead of photos). Add an entry to `plants.json` with `"cultivarOf"` (the species slug), `"cultivar"` (the name exactly as it appears in the species' `"cultivars"` list) and an optional `"glance"` line, and save the photo as `nature/<slug>/photo.jpg`. The species page then links the name in "Selections sold locally" to the cultivar page. Cultivar pages stay out of the Species List and its counts, where searching the cultivar name finds the species. Give the cultivar its own entries in `data/palette.json` and `data/whatsthat.json` and it appears in Plan a Garden as its own plant. First one: Catherine de la Mare penstemon. Then golden feverfew, purple Arctotis and Ebony conebush. Then Crystal Palace lobelia, Coastal Gem grevillea and Angelina stonecrop.

## Mature widths (December 22, 2026)

Every plant in `data/palette.json` now has `"wd"`, its mature width in feet, so Plan a Garden can work out how many plants fit a bed. For trees it is the mature canopy spread, for vines the spread on a support, and for vegetables the usual spacing. `"wdc": 1` marks a width checked against a published size; `data/width_sources.json` gives that published size and its source for each (58 plants). The other 913 are estimates from general horticultural knowledge, at the same standard as the other first drafts here, and still need checking. Group entries ("Ceanothus spp.", "Garden roses") use a typical garden-sized form. No page shows widths yet: a private test planner uses them first.

## Two projects (December 22, 2026)

Oak & Apricot is now two things. This site is the public guide, Explore Santa Clara County: species pages, keys, Wild Edibles, Seasonal Wildflowers and a simple Plan a Garden. Garden design and plant care tools are a separate, private workspace. Cultivar pages moved to the workspace side: the seven cultivar entries in `plants.json` carry `"page": false`, so the build makes no page for them and leaves them out of Plan a Garden and the Species List key, and their photos sit in `_workspace/cultivars/`, which GitHub Pages does not publish (folders starting with an underscore are skipped). Their data stays in `plants.json`, `data/palette.json` and `data/whatsthat.json` for the workspace to read. (No longer true from December 31, 2026: see "The repository stops at species".) The "Cultivar pages" section above describes how they were built and no longer applies to the public site.

Later the same day the cultivar name lists ("Selections sold locally") and the "Sold at local nurseries" lines came off the species pages too: `SHOW_TRADE = False` near the top of `scripts/build_site.py` hides both, keeps cultivar names out of the Species List search, and drops them from Plan a Garden's "kinds listed" count. The `"cultivars"` and `"nursery"` data stay in `plants.json`. Vegetable and herb varieties from the UC Master Gardeners are still shown, and the Species List still has its "Only plants listed by local nurseries" filter.

## Seasonal Wildflowers: the field list (23 December 2026)

Visitors can tick flowers they find and see how many they get on one outing. It is all in `wildflowers/index.html`; the build only swaps the plant data between the `/*WF*/` markers, so the feature survives a rebuild.

- **What is stored:** a list of outings in the visitor's own browser (`localStorage`, key `oa-wf-outings`): `{ "2027-03-14": ["california-poppy", ...] }`. The all-time list is worked out from it (a flower's first day). Nothing is sent anywhere, and there are no accounts. Photos already show in this list (see `ph` in the injected data); the tick is separate from photos.
- **Today's outing comes first** on the "My field list" view (`?view=mine`): the day's count, five one-outing goals (5, 10 and 20 in a day, five colors, three kinds of place), then past outings, "Still to find" by month, and the all-time score, milestones, kinds and sets (genera with three or more species on the list).
- **Keeping a list:** browsers can clear site data, and Safari may after a week of browsing without a visit. "Copy my list link" packs the outings into the part of the link after `#f=` (`YYMMDD~slug.slug_YYMMDD~slug`), which never reaches the server; opening the link, or pasting it or the text copy into "Put back a saved list", adds the finds back. Putting a list back only ever adds.
- **Rare plants** count like any other and have no milestone of their own, so nothing rewards seeking them out. The page says to look and photograph, not pick. No locations are recorded.

Hybrids that exist only as a named plant get a public page of their own, under the hybrid name with the parentage in the summary; they are not filed under either parent. A named selection of a species that has a page stays workspace-only, or its photo goes on the species page without the variety name. First one: African blue basil (Duncan, December 24, 2026).

When a species page has no photo of the plain species, Duncan's photo of a named selection can stand in as its main photo, with a `"photoCap"` naming the selection by name and nothing more ("Pictured: golden oregano ('Aureum')"). When a photo of the plain species arrives it becomes `photo.jpg` and the selection's photo moves to the gallery. First one: golden oregano on the Oregano page (Duncan, December 24, 2026).

Standing rule from here on (Duncan, December 24, 2026): a variety, subspecies or cultivar may appear on its species page with its photo and a caption giving its name, and nothing more. The fuller profile of each one (traits, care, notes) belongs to the private workspace, not the public site. This is meant for species with many kinds, such as tomatoes and roses. `SHOW_TRADE = False` still applies: no cultivar lists and no nursery names.

## Do-not-recommend list

`data/do_not_recommend.json` is Duncan's blacklist of industry-informed no-nos: plants he does not want recommended (started December 24, 2026, with red ironbark). A plant on it keeps its species page, photos and keys, but the build leaves it out of Plan a Garden and drops the "Plan a garden with it" card from its page. Its traits stay in `data/palette.json`. The private workspace mirrors the list with `"avoid": true` on the plant's database record. Add a slug with the date and Duncan's reason; don't add plants on your own judgment.

## Boxwood split (December 24, 2026)

The genus-level boxwood entry was split at Duncan's request: English boxwood (`english-boxwood`, *Buxus sempervirens*; "English" is the name used locally, not "common") and Japanese boxwood (`japanese-boxwood`, *B. microphylla*, grown here as var. *japonica*) have their own pages, each carrying its own selections in `"cultivars"`. `boxwood` stays at its old address as "Boxwood hybrids and others" for the English × Korean hybrids and *B. harlandii*. 'Winter Gem' is filed under Japanese boxwood, where the trade lists it; some references place it in Korean boxwood (*B. sinica* var. *insularis*). Traits for the two new pages are unchecked first drafts. English boxwood is planned at 4 × 4 ft in `data/palette.json` (Duncan: it takes forever to reach full size); the key in `data/whatsthat.json` keeps 10 ft as what an old plant can reach. Other genus-level entries ("spp.") have not been split.

## Mealycup sage (December 24, 2026)

Duncan sent a photo as mealycup sage, so *Salvia farinacea* has its own page (`mealycup-sage`) and is no longer lumped under "Bedding salvias". That entry keeps its address (`bedding-salvia`) and is now scarlet sage (*S. splendens*) alone.

## Mexican evening primrose (December 24, 2026)

Duncan sent a photo as Mexican evening primrose, so *Oenothera speciosa* has its own page (`mexican-evening-primrose`) with its two selections. The old group entry keeps its address (`evening-primroses`) and is now the yellow-flowered kinds only (*O. fruticosa* and *O. macrocarpa*).

## Bog sage and Jerusalem artichoke (December 24, 2026)

Both added when Duncan sent photos. Bog sage (*Salvia uliginosa*) moved out of the Garden sages selections onto a page of its own (`bog-sage`). Jerusalem artichoke (*Helianthus tuberosus*) is new (`jerusalem-artichoke`); it has no UC Master Gardeners page behind it, so its planting note sits in the summary and it is filed as a perennial, not under the vegetables.

## Warrior's plume (December 24, 2026)

*Pedicularis densiflora* is now shown as "Warrior's plume", the name Duncan uses; the summary notes the older name, Indian warrior. Its address and data keys keep the old slug (`indian-warrior`) so links and saved wildflower lists still work.

## No nursery-pot photos (December 24, 2026)

Duncan decided photos of plants in nursery pots, packs or flats are not right for the site. Removed: feverfew, African daisy (Arctotis), conebush, grevillea, calendula (2), edging lobelia, stock, pansies (2) and the sweet alyssum flat; those pages show "Photo to come" again, except sweet alyssum, whose in-ground photo is now its main photo. Their `"photoCap"` lines came out with them. Don't add a photo of a plant in a nursery container to a public page; a plant growing in the ground or a garden bed is what he wants. The same goes for the private workspace, which is kept consistent with the site: the five nursery-pot cultivar photos (golden feverfew, purple Arctotis, Ebony conebush, Coastal Gem grevillea, Crystal Palace lobelia) came out of `_workspace/cultivars/` and the workspace's own photo files, and those records plus calendula, pansies and stock have `photo` off there.

## Card photos: close-ups over distant trees (December 28, 2026)

Many trees look alike from far away, so Duncan is changing card photos (`photo.jpg`) to ones that show what sets the species apart, such as leaves, fruit or bark. The whole-tree view moves to the gallery. This replaces the December 22 rule that the card is the clearest whole-tree view. First one: American sweetgum. He picks which photo; don't change others without asking.

## Tree photo review (December 28, 2026)

Duncan went through every tree with two or more photos on a private tick-box sheet and chose, per tree, which photos come off its page and which one is the card photo. Applied the same day: 132 photos removed from 37 trees (mostly defect photos he took for his own purposes at the time) and 15 card photos changed. The remaining photos were renumbered with the card photo first, and `data/photo_sources.json` follows the new file names. `data/photo_removed.json` lists what came off, by specimen and camera file name. Those photos stay in his Drive archive: don't add them back in a later pass over the "Established" folders.

He also asked for eleven card photos to be cropped closer on the tree: coast redwood, Chinese flame tree, Catalina ironwood, deodar cedar, London plane, European hackberry, holm oak, honey locust, Italian stone pine, Japanese zelkova and Monterey pine, then California sycamore broadleaf mistletoe and olive (Australian willow earlier the same day). The crops were cut from the site's 1600 px copies, so those files are smaller; each crop is in `photo_sources.json` as fractions of the upright original.

## Garden Ideas (December 28, 2026)

Duncan renamed Plan a Garden to Garden Ideas. The address is still `/palette/`. The homepage button, the page's title and heading, and the card on species pages ("Garden ideas with it") use the new name. Other sections of this README still say Plan a Garden; they mean this page. The private workspace keeps its own "Plan a Garden" tab name.

## Garden Ideas: top-to-bottom flow (December 28, 2026)

Duncan found the page frustrating: it looked like a form, but tapping an idea built a palette and threw the visitor far down the page. It now runs in one direction, and nothing builds until the Build button:

1. Plants you already want (the must-haves)
2. Sun
3. Summer water
4. More about the spot (folded)
5. Style, color and features
6. How many of each (folded)
7. Build my palette; the palette appears right under the button, and "Browse all that fit" is folded below it.

**Warnings, not blocks.** Must-have plants no longer fill in sun and water. Each answer is checked against them (`QT` and `QWHY` in `palette/index.html`): an option that doesn't suit a must-have carries "Not ideal for Olive", options that do suit carry a tick (sun and water only), and choosing a flagged option adds a note under the question. Nothing is off-limits; the must-have stays and the rest of the palette is matched to the spot as answered. `issues(p)` lists every mismatch for a plant and is empty exactly when `fits(p)` is true; the palette row shows it. Warnings name the mismatch ("wants little or no summer water") and don't predict what will happen to the plant. They are only as good as the trait data, which is still unchecked first drafts.

**Ideas folded into style.** The 54 one-tap ideas are gone as a step. The 18 entries in the "Styles" and "California wild" groups of `STARTS` are now the Garden style question (pick one or none, `LOOKS` and `setLook()`). A style sets which plants are chosen first (its `m` test), the style wish and the mix of layers; it never changes sun, water or spot answers and no longer adds plants. A style with fewer than six matching plants for the spot is flagged. The other 36 `STARTS` entries are still in the file but not offered; their questions cover them. The old `sty` buttons are hidden and kept only so old links parse.

**Other changes.** When sun or water is skipped, Build assumes what suits the must-haves, then the style's usual, then full sun and little water, and says so. Each Swap button shows how many other plants fit that slot. Changing an answer after building shows a "Build again" prompt in the palette. The intro is one line. A private working copy ("Garden Ideas draft" artifact) is where changes are tried first.

## Build a Plant Palette (December 28, 2026)

Later the same evening Duncan renamed Garden Ideas to Build a Plant Palette. The address is still `/palette/`. The homepage button, the page's title and heading, and the species-page card ("Build a palette with it") use the new name. Sections above that say Plan a Garden or Garden Ideas mean this page.

Homepage button order from December 28, 2026 (Duncan): Species List, Build a Plant Palette, Seasonal Wildflowers, Wild Edibles, Identify a Tree, Research. He named the first four and Research; Identify a Tree was placed before Research.

## Citrus split and more fruit trees (December 28, 2026)

Duncan tried "lemon tree" in Build a Plant Palette and found nothing: lemon sat inside the single `citrus` entry. At his request Citrus was split, as boxwood was. Lemon (`lemon`, *Citrus ×limon*), lime (`lime`), mandarin and tangerine (`mandarin`, *C. reticulata*), orange (`orange`, *C. ×sinensis*), grapefruit and pummelo (`grapefruit`) and kumquat (`kumquat`, *C. japonica*, formerly *Fortunella*) have their own pages, each carrying its own selections in `"cultivars"`. `citrus` stays at its old address as "Other citrus" for tangelo, calamondin, yuzu, Buddha's hand citron, finger lime and New Zealand lemonade. Selections once filed under "Others" with a kind in their name (the extra mandarins, oranges, 'Star Ruby' grapefruit and the pummelo) moved to that kind's page. 'Seville' sour orange is listed under Orange with a note that it is *C. ×aurantium*. The kinds carry no `"nursery"` codes: the parent's two codes don't say which list each selection came from.

Eleven fruiting plants that were missing were added the same day (Duncan approved the list): Asian pear (`asian-pear`, taking the two Asian varieties that had been filed under Pear), pluot and plumcot (`pluot`), quince (`quince`, the fruiting *Cydonia*; flowering quince is separate), sour cherry (`sour-cherry`, which was already in the Identify a Tree key as `cs` and now links to its page), kiwi (`kiwi`), banana (`banana`, typed as a perennial like canna), macadamia, cherimoya, white sapote (`white-sapote`), chestnut (`chestnut`, European chestnut and its hybrids) and pistachio. Pluot is not in the Prunus key: it is a hybrid group, not a species.

All 17 have entries in `data/palette.json` (with `"wd"` estimates, none checked against a published size) and `data/whatsthat.json`. Summaries are Oak & Apricot's own, and the traits are unchecked first drafts like the rest. None has a photo. The private workspace has the same 17 plants and the trimmed Citrus and Pear records.

## Send to Duncan, and a smarter plant finder (December 28, 2026)

Build a Plant Palette now ends with "Want a design from this palette?". **Email my palette to Duncan** is a `mailto:` link to duncan@oakandapricot.com with the message already written: the palette's link, the sun and water answers, the plant list by layer, and a prompt for city, front or back yard and rough size. **Copy the message instead** copies the same text. The visitor sends it from their own mail app; the page sends and stores nothing. Very long palettes drop the scientific names, then the list, so the link stays under about 1,700 characters (`mailHref()`). The client questionnaire is not linked here on purpose: it is anonymous and keyed to a project code, so Duncan sends it after the first email. The printout ends with a contact line (`.printfoot`). "Copy link to this palette" always gives the oakandapricot.com address (`plink()`).

Wording (Duncan): nothing that suggests he will override a visitor's choices. The offer says "we walk the yard and settle the plants together". This is the first place his name and email appear on the public site; he approved it.

The plant finder (`findPlants()`) ignores words such as "tree" and "bush", so "lemon tree" finds Lemon, and matches other names kept in `ALSO` (nectarine finds Peach and nectarine, feijoa finds Pineapple guava, clementine finds Mandarin). Add a name to `ALSO` only when that plant's page covers it. Results list names that start with what was typed first, then food plants.

The page also hands its answers back after a reload when it runs as a Claude draft (`window.claude.hot`); on the site that code does nothing.

The homepage has one line under the tagline, linking to `/palette/`: "Planning a garden? Build a plant palette, then send it to Duncan for a design." The business cards' QR code points at the homepage, so this line is what routes a nursery referral to the palette. Private working copies: "Build a Plant Palette draft" and "Oak & Apricot homepage draft".

## Evergreen miscanthus split (December 31, 2026)

Duncan sent a borrowed photo for Maiden grass that turned out to be a labeled *Miscanthus transmorrisonensis*, and asked for that plant to have its own page and card. `evergreen-miscanthus` (*M. transmorrisonensis*) is the new page and carries the photo. `maiden-grass` keeps its address and is now *M. sinensis* alone, with its selections, and has no photo yet. Each page has a `"compare"` note pointing at the other. Traits for the new page in `data/palette.json` and `data/whatsthat.json` are first drafts copied from maiden grass and adjusted (evergreen, green leaves only, 4 ft of foliage, 5 ft wide, plumes summer and fall); size is unchecked: sources range from 3 to 8 ft wide.

## Holly split (December 31, 2026)

The genus-level holly entry was split at Duncan's request, as boxwood was: Japanese holly (`japanese-holly`, *Ilex crenata*, with 'Sky Pencil') and English holly (`english-holly`, *I. aquifolium*) have their own pages, each with a `"compare"` note pointing at the other. `holly` stays at its old address as "Holly hybrids and others" for 'Centennial Dragon', Wilson holly and 'Blue Princess'. English holly was not on the nursery list, so it has no `"nursery"` code. Its summary says it has escaped into Bay Area woods (Cal-IPC rates it Limited); its `"origin"` is still `planted` until Duncan says otherwise. Traits for the two new pages in `data/palette.json` and `data/whatsthat.json` are first drafts copied from the group entry and adjusted (Japanese holly 6 × 3 ft, small toothed spineless leaves, black berries; English holly 20 × 12 ft, spiny leaves); sizes are unchecked.

## The repository stops at species (December 31, 2026)

Duncan's rule: the public site and this repository stop at the species level. Anything below it (cultivars, varieties and subspecies kept as their own plants) is a private layer in his workspace, with fuller profiles he uses for jobs and deliverables, and it is not open access.

What a species page still shows, unchanged: the names in `"cultivars"` and `"varieties"` with their short notes (plain text, never links), and a photo of a named selection standing in on its species page with a caption giving the name.

What left the repository on this date: the eleven `"cultivarOf"` entries in `plants.json` (golden feverfew, Kodiak mustard, purple Arctotis, Ebony conebush, Roger's Red grape, Crystal Palace lobelia, Coastal Gem grevillea, Angelina stonecrop, Catherine de la Mare penstemon, golden oregano, Frostproof gardenia), their entries in `data/palette.json`, `data/whatsthat.json`, `data/width_sources.json` and `data/photo_sources.json`, and the `_workspace/cultivars/` folder. The data files under `data/` are served by GitHub Pages, so those records could be fetched by address even though no page showed them. Everything in them was copied into the workspace's plant records first. The six photos were the same files as the species-page photos they stand in for, which stay. Earlier commits still hold the removed records.

Don't add a `"cultivarOf"` entry, a cultivar's own record in any `data/` file, or an AI-generated image to this repository. The code paths for cultivar pages in `scripts/build_site.py` are left in place and do nothing while no entry has `"cultivarOf"`.

## The workspace follows this page (December 31, 2026)

Duncan asked for the private workspace's Plan a Garden tab to be "virtually the same as the web page, but with additional features": a visitor passes over what they built and he takes it from there. Until this date the workspace still ran the December 22 flow with the one-tap ideas. It now runs the same top-to-bottom flow as `palette/index.html` (must-haves, sun, water, spot, one garden-style question, counts, Build; warnings instead of blocks; "Build again" after an answer changes).

The two share one state format: the query string in this page's address (`sun`, `w`, `pl`, `h`, `ev`, `food`, `nat`, `site`, `c`, `sty`, `fl`, `fo`, `ft`, `p`, `k`, `i`, `n`). The workspace reads a palette a visitor emails from this page: he pastes the email or its link and it opens as a new plan. So:

- When the flow, a question or a state key changes here, make the same change in the workspace's `plan.js`, and the other way round. Don't rename or reuse a state key.
- The email this page writes (`msgText()`) must keep the palette link on one line starting with `https://oakandapricot.com/palette/?`. The workspace finds the palette by that link, and falls back to the "- Name (Scientific name)" lines.
- The workspace adds things this page must not get: cultivars, varieties and subspecies as their own plants, AI-generated images, the do-not-recommend list, mature widths and the bed planner.

## Build a Plant Palette: fixed slots and a note (December 31, 2026)

Four changes Duncan asked for, so that a visitor hands him an idea of the plants they like within a set number of plants, and he settles the real quantities in his workspace:

- **More about the spot** is open when the page loads.
- **How many of each is gone** from this page. Quantities belong to the workspace.
- **Fixed slots.** A palette holds 2 trees, 3 shrubs, 3 perennials, 2 grasses and 2 groundcovers (`CNT0`, which is also the cap). Build fills the open slots. Every slot plant can be swapped. **Remove** in the palette takes the plant and its slot out; "Add a ... slot back" restores one, never past the cap. The × on a plant under step 1 takes the plant out and leaves the slot open. A plant the visitor names counts toward its type: Olive uses one of the two tree slots. If the type is full, it takes the place of a plant the builder chose; if the visitor chose every plant of that type, it is refused with the reason (`want()`, `room()`).
- **Other types by name only.** Vines, bulbs, annual flowers, vegetables and herbs are never filled in. A visitor may name up to three (`XMAX`); they show under "named by you" with Remove only.
- **A style no longer changes the mix.** The `cnt` values in `STARTS` are unused here (the workspace still uses them).
- **Step 6, "Anything else about your needs or vision?"** is free text (600 characters). It goes into the email under "My needs and vision:", is kept in the browser tab's session storage so a reload keeps it, and is never put in the address or stored by the site.

`n` in the address still records each layer's slot count where it differs from `CNT0`. The workspace uses the same `CNT0` as its default so the two read each other's links the same way; links made before this date that have no `n` now read as 2/3/3/2/2 where they meant 1/3/3/1/1 (only the counts for a rebuild change, never the plants). The workspace shows the sender's "My needs and vision" text when a palette is opened from an email, and does not save it.

Later the same evening (Duncan):

- **Remove** in the palette no longer shares the look of a disabled button.
- **"Nothing here is required"** is said once in the line under the title, and the "(optional)" labels are gone. Sun and water are optional too.
- **California natives only** is switched off and greyed out, with the reason, while a plant the visitor asked for is not native (`flags()`, and the first line of `render()`). This is the one answer that is blocked and not just flagged.
- **"Model it on a natural community" is gone from this page**: too technical for most visitors. `comm` is out of `SETS`, so `st.comm` stays empty and a `c` in an old link is ignored. The workspace keeps the question and still reads and writes `c`. The "California wild" garden styles are still offered.
- **Backing out** (Duncan: "not very graceful at backtracking"). The palette is always on screen, so a blank one shows its twelve open slots. "Add a ... slot back" brings the slot back open; it used to refill it at once, usually with the plant just removed, which looked like a caching fault. A plant the visitor removes goes in `gone`, and Build, Shuffle, Swap and "Pick one for me" don't bring it back while anything else fits; naming it again does. **Clear palette** takes every plant out and restores every slot, keeping the answers. **Reset** is a blank slate: answers, plants, the plant search, the note and the address are all cleared.


## Design email step switched off (January 1, 2027)

Duncan is not taking design jobs yet and wants the site to be something he can hand a card for without being "open for business": people visit, use the tools and give feedback while he develops the service. So the design offer is off the public pages for now:

- `/palette/`: the "Want a design from this palette?" block (`#send`) and question 6 ("Anything else about your needs or vision?", which only fed that email) carry the `hidden` attribute. The markup and script are still there; remove the two `hidden` attributes to bring them back. The print footer is back to "A plant list from oakandapricot.com."
- Homepage: the "Optional next step: a planting design" line is gone from the palette button (the `.also` style is left in place).
- About: item 2 under "What does Oak & Apricot offer?" is now "On the horizon, landscape design services": not taking design jobs yet, the service is in development, feedback on the tools is welcome. The Contact email stays, for feedback and corrections. The page's search description no longer mentions garden design.

Switch these back on only when Duncan says he is ready to take jobs.

## Build a Plant Palette: no limit on slots (January 1, 2027)

Duncan: no constraints on how many trees, shrubs and so on; the default is the same for each type, and people add or subtract as they need. This replaces the "Fixed slots" and "Other types by name only" points above.

- Trees, shrubs, perennials, grasses and groundcovers each start with three open slots (`CNT0`). "+ Add a ... slot" is always there, and nothing is refused for lack of room: naming a plant, or tapping + under Browse, takes an open slot or adds one.
- Vines, bulbs, annual flowers, vegetables and herbs start closed, under "Add another type". Opening one gives it three open slots (`NEW`), which Build fills like any other. Naming a plant of one of these types adds only that plant.
- **Remove** takes the plant and its slot. The × under step 1, or tapping the check mark under Browse, leaves the slot open unless it was added for that plant.
- `n` in the address is counted from `N0` (2/3/3/2/2), not `CNT0`, here and in the workspace's `plan.js`, so saved plans and older links keep their meaning. Counts can have two digits. Where a type appears twice (`t12t8`, written for a few minutes on January 1, 2027), the first number counts.
- The workspace starts from the same three of each and has no maximum (same day). There, a garden style still sets its own mix.

## Water ratings follow WUCOLS (January 1, 2027)

`w` in `data/palette.json` is the WUCOLS Region 1 class (1 very low, 2 low, 3 moderate, 4 high) for the 555 plants matched to WUCOLS by exact name, and an estimate for the rest. The ratings are the same as the workspace's: change one in both places. 229 changed on this date. Summer water on `/palette/` has one answer per class (`d`, `m`, `r`, `h`; `h` is new), and Build uses only plants in the chosen class. Links made before this date with `w=d` now mean very low only.

`w2` is an optional second water class next to `w`, for a plant that also does well one class up or down (Duncan approved the first 55 on January 1, 2027, from the sheet "Plants that straddle two water classes"). It is professional judgment, not WUCOLS. It only settles warnings about plants a visitor asked for by name; Build, Swap and Browse still go by `w` alone. The workspace keeps the same value as `water_also`. Flannelbush, ceanothus, manzanita, woolly blue curls, white sage, coast live oak and lavender were left at one class on purpose.

Exception: avocado is rated moderate (`w` 3) by Duncan's call, with WUCOLS's low as its `w2`.

**Back (January 1, 2027).** After a Swap, the slot shows a Back button that steps through the plants it held before, one tap each (`trail`, `goBack()`). It clears on Build, Shuffle, Clear and Reset. The workspace has the same button.

## Photo board in My palette (January 1, 2027)

`board()` in `palette/index.html` draws every plant in the palette side by side at the top of My palette, trees first, using each plant's card photo. A plant without a photo gets a tile in its leaf color with dots for its flower colors. Tapping a tile jumps to that plant in the list. Tried first in the private "Build a Plant Palette draft" artifact.

The card photo is for telling plants apart and the board photo is for picturing the plant in a garden, so they can differ. `"board": "photo-2.jpg"` in `plants.json` names a gallery photo to use on the board (whole plant, trunk and ground in view); the build makes `board.jpg` from it, centered by an optional `"boardPos": [x, y]`. Without it the board uses the card photo. The first 17 were picked by Claude at Duncan's request, January 1, 2027.

Later the same night: Duncan generally wants the card and board photos to be the same. Sixteen of the 17 picks became the card photo (`photo.jpg`), with the old card photo taking their place in the gallery; sweetgum went back to its leaf photo for both. A photo he sends now does both jobs unless he says otherwise. `"board"` still works for an exception, but nothing uses it now.

A note above the bottom bar (`barSet()`, tappable) says "Scroll up to see your plants together" with an arrow up or down to the board, and hides while the board is on screen (Duncan, January 2, 2027: people were choosing plants without knowing the board was there).

## About page: Plant Suitability Assessments replace design (January 2, 2027)

Duncan dropped landscape design from the public description. Item 2 under "What does Oak & Apricot offer?" is now "On the horizon, Plant Suitability Assessments", in three parts: the free Plant Palette Builder (available now), the paid Plant Suitability Report (in development, no design or installation) and an optional Garden Care Plan (add-on, in development), ordered once the plants are chosen. He is still not taking paid work. This supersedes the About bullet under "Design email step switched off". The hidden `#send` block in `/palette/` and its email text still say "planting design": reword them for the report before switching them back on.
