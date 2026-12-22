# State Catalog of the Museum Fund of the Republic of Belarus (`dkmf.by`) to Wikimedia Commons

[![CI](https://github.com/vitaly-zdanevich/dkmf-by-to-wikimedia-commons/actions/workflows/ci.yml/badge.svg)](https://github.com/vitaly-zdanevich/dkmf-by-to-wikimedia-commons/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Cultural preservation tools for curating, legally verifying, deduplicating, archiving, and uploading eligible public-domain two-dimensional museum artifacts from the [State Catalog of the Museum Fund of the Republic of Belarus (`dkmf.by`)](https://dkmf.by) to Wikimedia Commons, with Wikidata linking and Wikipedia integration.

- **Wikimedia Commons category:** [`Category:State Catalog of the Museum Fund of the Republic of Belarus`](https://commons.wikimedia.org/wiki/Category:State_Catalog_of_the_Museum_Fund_of_the_Republic_of_Belarus) (3,365 files total, visible)
- **Wikidata database item:** [`Q142420441`](https://www.wikidata.org/wiki/Q142420441)

## Verified Results

- **Wikimedia Commons uploads:** 3,163 unique verified flat 2D public-domain artifacts across 85 batches (`289.49 MiB`), all visually inspected on contact sheets, SHA-1 deduplicated, and checked against existing higher-resolution Wikimedia Commons copies ([`commons_dedup.py`](commons_dedup.py)), bringing [`Category:State Catalog of the Museum Fund of the Republic of Belarus`](https://commons.wikimedia.org/wiki/Category:State_Catalog_of_the_Museum_Fund_of_the_Republic_of_Belarus) to 3,365 files (including backfilled pre-existing `dkmf.by` uploads).
- **Global live Commons audit ([`audit_all_batches.py`](audit_all_batches.py)):** `batches=85`, `checked=3163`, `total_mib=289.49`, `missing_files=0`, `warnings=0`, `redlinks=0`, `soft_redirs=0`, `dup_titles=0`, `dup_sha1s=0`, `bad_sha1s=0`.
- **Dedicated newspaper & periodical categories ([`organize_press_categories.py`](organize_press_categories.py), [`create_batch46_press_categories.py`](create_batch46_press_categories.py), [`fix_remaining_press_categories.py`](fix_remaining_press_categories.py), [`create_batch50_press_categories.py`](create_batch50_press_categories.py), [`create_batch80_press_categories.py`](create_batch80_press_categories.py)):** 28 dedicated newspaper and periodical categories created or aligned on Commons and 100% linked to Wikidata (`P373` and `commonswiki` sitelinks on all 28/28, including 11 new Wikidata items `Q142564327`, `Q142564340`, `Q142564350`, `Q142566091`, `Q142571708`, `Q142571732`, `Q142571754`, `Q142571967`, `Q142571985`, `Q142862288`, `Q142862310`), alongside existing Wikidata-linked periodical categories (`Category:Nature and People` / `Q4379041`, `Category:Russkaya Mysl` / `Q15628820`, `Category:Šliach moladzi` / `Q13033445`, `Category:Bielaruskaja borć` / `Q12086770`, `Category:Golos Tserkvi (1912—1918)` / `Q16512641`, `Category:Lietapis Tavarystva bielaruskaj školy` / `Q13028779`, `Category:Nasha zarya` / `Q6966823`, `Category:Rabotnitsa` / `Q7278804`), so 100% of all uploaded newspapers and periodicals (134/134) belong to dedicated Wikidata-linked categories.
- **Wikidata:** 163 items created or linked (`Q142420441` for the State Catalog, 134 exhibit/artwork/subject QIDs linked to Commons uploads including `wikidata_batch34_38_receipts.json`, `wikidata_batch39_43_receipts.json`, `wikidata_batch44_47_receipts.json`, `wikidata_batch50_53_receipts.json`, `wikidata_batch54_55_receipts.json`, `wikidata_batch57_60_receipts.json`, `wikidata_batch61_64_receipts.json`, `wikidata_batch65_66_receipts.json`, `wikidata_batch67_68_receipts.json`, `wikidata_batch69_71_receipts.json`, `wikidata_batch72_73_receipts.json`, `wikidata_batch74_receipts.json`, `wikidata_batch75_79_receipts.json`, `wikidata_batch81_82_receipts.json`, and `wikidata_batch83_85_receipts.json`, plus 28 newspaper/periodical QIDs linked to dedicated Commons categories).
- **Wikipedia embeds:** 1,033 net live article integrations across 8 languages (`be`: 262, `be-tarask`: 170, `ru`: 167, `pl`: 135, `en`: 109, `uk`: 97, `de`: 56, `lt`: 37), using universal `|thumb|` markup, strict high-resolution gating (`>= 800px` in Waves 11–23, including embedding existing high-resolution Commons files discovered by [`commons_dedup.py`](commons_dedup.py) instead of re-uploading lower-resolution copies; low-resolution Wave 10 embeds pruned via [`fix_wikipedia_wave10_thumbs.py`](fix_wikipedia_wave10_thumbs.py)), and strict direct-subject topical matching.

## Key Rules Implemented

- **Direct connection (no VPN):** Runs under `sg vitaly` so both `dkmf.by` (Belarus-only) and Wikimedia APIs connect directly without VPN.
- **Per-file legal eligibility gate ([`rights.py`](rights.py)):**
  - Excludes 3D museum species (sculptures, coins, furniture, weapons, clothing, ceramics, etc.) because modern museum photography of 3D objects carries separate copyright.
  - Requires explicit visual 2D faithful-reproduction verification even inside 2D species (`zhivopis`, `grafika`, `grafika-prikladnaja`, `fotodokumenti`, `dokumenti`, `pechatnie-izdanija`, `rukopisi`, `bonistika`).
  - Enforces dual-jurisdiction public domain status in **Belarus** / country of origin (accounting for Belarus's non-retroactive 19 November 2024 extension from life+50 to life+70, pre-1931 anonymous publications under `PD-Belarus` / `PD-Russia-expired` / `PD-anon-70-EU`, pre-1946 anonymous/corporate Polish publications under `PD-1996|country=Poland` + `PD-anon-70-EU` per Poland's 50-year anonymous term on the 1 January 1996 URAA date, pre-1994 Polish photographs published without a copyright notice under `PD-Poland` per Art. 3 of the 1926 Act and Art. 2 of the 1952 Act, and official currency, postage-stamp, and state-edict exemptions `PD-BY-exempt` / `PD-RU-exempt` / `PD-RusEmpire` / `PD-Poland-exempt` / `PD-Polishsymbol` / `PD-UA-exempt` / `PD-UAGov-Money` / `PD-GermanGov` / `PD-USGov` / `PD-UKGov` / `PD-Australia` / `PD-Brazil-Gov` / `PD-RO-exempt` / `PD-LT-exempt` / `PD-Japan` / `PD-FinlandGov` / `PD-AR-Anonymous` / `PD-China` / `PD-Colombia` / `PD-PhilippinesGov` / `PD-New Zealand` / `PD-Guatemala` / `PD-Liberia` / `PD-Yugoslavia` / `PD-anon-70`) and the **United States** (pre-1931 publication, URAA-safe death year `<= 1946` before Belarus's 12 December 1997 URAA date, Poland URAA 1996 pre-1946 anonymous / `PD-Poland` rules, Commons-accepted post-1930 currency/stamp/edict exemptions, or `>120` years for anonymous works).
- **SHA-1 & cached perceptual higher-resolution deduplication ([`commons_ops.py`](commons_ops.py), [`commons_dedup.py`](commons_dedup.py)):** Computes each downloaded file's SHA-1 digest against the MediaWiki `allimages` API and runs cached 64-bit dHash perceptual matching (filtering to raster images and recovering gracefully from remote `urlparamnormal` errors) against existing higher/equal-resolution Wikimedia Commons files before uploading.
- **Shared Commons category:** Every uploaded file and existing `dkmf.by`-sourced file belongs to [`Category:State Catalog of the Museum Fund of the Republic of Belarus`](https://commons.wikimedia.org/wiki/Category:State_Catalog_of_the_Museum_Fund_of_the_Republic_of_Belarus).
- **Descriptive filenames and full multilingual metadata:** Replaces raw UUID filenames with descriptive titles, includes pixel resolution (`{w}x{h} px`) in upload summaries, and preserves Belarusian, Russian, and English descriptions, museum attribution, dimensions, materials, techniques, dating, condition, and source URLs.
- **Upload, press-category, Wikidata, and Wikipedia receipts:** JSON receipts (`batch1_receipts.json`–`batch85_receipts.json`, `press_categories_receipts.json`, `press_categories_batch46_receipts.json`, `press_categories_fix_receipts.json`, `press_categories_batch50_receipts.json`, `press_categories_batch80_receipts.json`, `wikidata_batch12_14_receipts.json`, `wikidata_batch18_22_receipts.json`, `wikidata_batch34_38_receipts.json`, `wikidata_batch39_43_receipts.json`, `wikidata_batch44_47_receipts.json`, `wikidata_batch50_53_receipts.json`, `wikidata_batch54_55_receipts.json`, `wikidata_batch57_60_receipts.json`, `wikidata_batch61_64_receipts.json`, `wikidata_batch65_66_receipts.json`, `wikidata_batch67_68_receipts.json`, `wikidata_batch69_71_receipts.json`, `wikidata_batch72_73_receipts.json`, `wikidata_batch74_receipts.json`, `wikidata_batch75_79_receipts.json`, `wikidata_batch81_82_receipts.json`, `wikidata_batch83_85_receipts.json`, `wikipedia_wave2_receipts.json`–`wikipedia_wave23_receipts.json`, `wikipedia_wave10_fix_receipts.json`) record every uploaded Commons filename, SHA-1 checksum, byte size, license tag, press category, Wikidata QID, Wikipedia target, and `dkmf.by` source URL.

## Usage

Run unit tests with coverage:

```bash
pytest -v --cov=dkmf_client --cov=rights --cov=commons_ops --cov=wikidata_ops --cov=commons_dedup --cov-report=term-missing
```

Discover pre-1906 two-dimensional candidates:

```bash
sg vitaly -c 'python3 discover_candidates.py'
```

Dry-run or apply category backfill for existing Commons files citing `dkmf.by`:

```bash
sg vitaly -c 'python3 backfill_category.py --dry-run'
sg vitaly -c 'python3 backfill_category.py --apply --throttle 1.5'
```

Run the global live Wikimedia Commons audit across all uploaded batches:

```bash
sg vitaly -c 'python3 audit_all_batches.py'
```

Dry-run or apply soft category redirect cleanup on uploaded files:

```bash
sg vitaly -c 'python3 fix_soft_category_redirects.py --dry-run'
sg vitaly -c 'python3 fix_soft_category_redirects.py'
```

## License

Licensed under the [MIT License](LICENSE).

## Related Documentation

- [Wikimedia Commons: `Category:State Catalog of the Museum Fund of the Republic of Belarus`](https://commons.wikimedia.org/wiki/Category:State_Catalog_of_the_Museum_Fund_of_the_Republic_of_Belarus)
- [Wikidata: `Q142420441` (State Catalog of the Museum Fund of the Republic of Belarus)](https://www.wikidata.org/wiki/Q142420441)
- [State Catalog of the Museum Fund of the Republic of Belarus (`dkmf.by`)](https://dkmf.by/)
- [Wikimedia Commons: Copyright rules by territory/Belarus](https://commons.wikimedia.org/wiki/Commons:Copyright_rules_by_territory/Belarus)
- [Wikimedia Commons: Copyright rules by territory/Poland](https://commons.wikimedia.org/wiki/Commons:Copyright_rules_by_territory/Poland)
- [Wikimedia Commons: Copyright rules by territory/Russia](https://commons.wikimedia.org/wiki/Commons:Copyright_rules_by_territory/Russia)
- [Wikimedia Commons: Licensing](https://commons.wikimedia.org/wiki/Commons:Licensing)
- [Wikimedia Commons: When to use the PD-Art tag](https://commons.wikimedia.org/wiki/Commons:When_to_use_the_PD-Art_tag)
- [MediaWiki API: `allimages` (SHA-1 lookup)](https://www.mediawiki.org/wiki/API:Allimages)
- [Pywikibot Documentation](https://doc.wikimedia.org/pywikibot/stable/)
- [Wikidata: Data access and Pywikibot](https://www.wikidata.org/wiki/Wikidata:Pywikibot_-_Python_3_Tutorial)
