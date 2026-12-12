# State Catalog of the Museum Fund of the Republic of Belarus (`dkmf.by`) to Wikimedia Commons

[![CI](https://github.com/vitaly-zdanevich/dkmf-by-to-wikimedia-commons/actions/workflows/ci.yml/badge.svg)](https://github.com/vitaly-zdanevich/dkmf-by-to-wikimedia-commons/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Cultural preservation tools for curating, legally verifying, deduplicating, archiving, and uploading eligible public-domain two-dimensional museum artifacts from the [State Catalog of the Museum Fund of the Republic of Belarus (`dkmf.by`)](https://dkmf.by) to Wikimedia Commons, with Wikidata linking and Wikipedia integration.

- **Wikimedia Commons category:** [`Category:State Catalog of the Museum Fund of the Republic of Belarus`](https://commons.wikimedia.org/wiki/Category:State_Catalog_of_the_Museum_Fund_of_the_Republic_of_Belarus) (1,571 files total)
- **Wikidata database item:** [`Q142420441`](https://www.wikidata.org/wiki/Q142420441)

## Verified Results

- **Wikimedia Commons uploads:** 1,375 unique verified flat 2D public-domain artifacts across 38 batches (`150.46 MiB`), all visually inspected on contact sheets and SHA-1 deduplicated, bringing [`Category:State Catalog of the Museum Fund of the Republic of Belarus`](https://commons.wikimedia.org/wiki/Category:State_Catalog_of_the_Museum_Fund_of_the_Republic_of_Belarus) to 1,571 files (including backfilled pre-existing `dkmf.by` uploads).
- **Global live Commons audit ([`audit_all_batches.py`](audit_all_batches.py)):** `checked=1375`, `total_mib=150.46`, `missing_files=0`, `warnings=0`, `redlinks=0`, `soft_redirs=0`, `dup_titles=0`, `dup_sha1s=0`.
- **Wikidata:** 88 items created or linked (`Q142420441` for the State Catalog + 87 unique exhibit/artwork QIDs linked to Commons uploads), with [`link_wikidata_batch34_38.py`](link_wikidata_batch34_38.py) prepared for 5 additional `P18` links once Wikidata write lag clears.
- **Wikipedia embeds:** 320 article integrations across 8 languages (`be`: 128, `be-tarask`: 70, `ru`: 46, `en`: 29, `pl`: 29, `uk`: 9, `de`: 6, `lt`: 3).

## Key Rules Implemented

- **Direct connection (no VPN):** Runs under `sg vitaly` so both `dkmf.by` (Belarus-only) and Wikimedia APIs connect directly without VPN.
- **Per-file legal eligibility gate ([`rights.py`](rights.py)):**
  - Excludes 3D museum species (sculptures, coins, furniture, weapons, clothing, ceramics, etc.) because modern museum photography of 3D objects carries separate copyright.
  - Requires explicit visual 2D faithful-reproduction verification even inside 2D species (`zhivopis`, `grafika`, `grafika-prikladnaja`, `fotodokumenti`, `dokumenti`, `pechatnie-izdanija`, `rukopisi`, `bonistika`).
  - Enforces dual-jurisdiction public domain status in **Belarus** / country of origin (accounting for Belarus's non-retroactive 19 November 2024 extension from life+50 to life+70, pre-1931 anonymous publications under `PD-Belarus` / `PD-Russia-expired` / `PD-anon-70-EU`, and official currency, postage-stamp, and state-edict exemptions `PD-BY-exempt` / `PD-RU-exempt` / `PD-Poland-exempt` / `PD-UA-exempt` / `PD-UAGov-Money` / `PD-GermanGov` / `PD-USGov`) and the **United States** (pre-1931 publication, URAA-safe death year `<= 1946` before Belarus's 12 December 1997 URAA date, Commons-accepted post-1930 currency/edict exemptions, or `>120` years for anonymous works).
- **SHA-1 deduplication ([`commons_ops.py`](commons_ops.py)):** Computes each downloaded file's SHA-1 digest and queries the MediaWiki `allimages` API before uploading.
- **Shared Commons category:** Every uploaded file and existing `dkmf.by`-sourced file belongs to [`Category:State Catalog of the Museum Fund of the Republic of Belarus`](https://commons.wikimedia.org/wiki/Category:State_Catalog_of_the_Museum_Fund_of_the_Republic_of_Belarus).
- **Descriptive filenames and full multilingual metadata:** Replaces raw UUID filenames with descriptive titles and preserves Belarusian, Russian, and English descriptions, museum attribution, dimensions, materials, techniques, dating, condition, and source URLs.
- **Upload, Wikidata, and Wikipedia receipts:** JSON receipts (`batch1_receipts.json`–`batch38_receipts.json`, `wikidata_batch12_14_receipts.json`, `wikidata_batch18_22_receipts.json`, `wikipedia_wave2_receipts.json`, `wikipedia_wave3_multilang_receipts.json`, `wikipedia_wave4_receipts.json`, `wikipedia_wave5_receipts.json`, `wikipedia_wave6_receipts.json`, `wikipedia_wave7_receipts.json`) record every uploaded Commons filename, SHA-1 checksum, byte size, license tag, Wikidata QID, Wikipedia target, and `dkmf.by` source URL.

## Usage

Run unit tests with coverage:

```bash
pytest -v --cov=dkmf_client --cov=rights --cov=commons_ops --cov=wikidata_ops --cov-report=term-missing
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
- [Wikimedia Commons: Licensing](https://commons.wikimedia.org/wiki/Commons:Licensing)
- [Wikimedia Commons: When to use the PD-Art tag](https://commons.wikimedia.org/wiki/Commons:When_to_use_the_PD-Art_tag)
- [MediaWiki API: `allimages` (SHA-1 lookup)](https://www.mediawiki.org/wiki/API:Allimages)
- [Pywikibot Documentation](https://doc.wikimedia.org/pywikibot/stable/)
- [Wikidata: Data access and Pywikibot](https://www.wikidata.org/wiki/Wikidata:Pywikibot_-_Python_3_Tutorial)
