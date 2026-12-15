'''Link Batches 67-68 high-resolution Wikimedia Commons uploads to verified Wikidata items lacking P18 (image).

Targets 5 verified non-disambiguation Wikidata items with P18=0:
- Q2034911 (Skha River, river in Belarus) -> c. 1910 Barysaŭ street descent to the Skha River (960x689 px)
- Q148962 (Borisovsky Uyezd, subdivision of the Russian Empire) -> c. 1910 Barysaŭ wooden drawbridge across the Berezina River (960x652 px)
- Q60011 (Kars Oblast, Russian Empire) -> 1916 Kars Fortress hillside garrison & tunnel road (960x598 px)
- Q656211 (Catholic Church in Belarus) -> 1929 festive liturgical procession inside St. Francis Xavier Cathedral in Hrodna by Dominik Aneryk (1920x1590 px)
- Q64149429 (Viliejka County, Second Polish Republic) -> 1934 Čyžy primary school 4th-grade classes in Viliejka County (1609x1161 px)

Supports `--dry-run` and saves receipts to `wikidata_batch67_68_receipts.json`.
'''

import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR
from wikidata_ops import add_image_to_wikidata_item


LINKS: list[dict[str, str]] = [
	{
		'qid': 'Q2034911',
		'label': 'Skha River',
		'file': 'Barysau street descent to the Skha River (c. 1910) - Barysau United Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/fotografija-gorod-borisovspusk-k-reke-she',
	},
	{
		'qid': 'Q148962',
		'label': 'Borisovsky Uyezd (Barysau County)',
		'file': 'Barysau wooden drawbridge across the Berezina River (c. 1910) - Barysau United Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/fotografija-gorod-borisovrazvodnoji-most-cherez-reku-berezinu',
	},
	{
		'qid': 'Q60011',
		'label': 'Kars Oblast',
		'file': 'Kars Fortress hillside garrison buildings and tunnel road (1916) - Gomel Palace and Park Ensemble.jpg',
		'source_url': 'https://dkmf.by/catalog/fotografija-vid-kreposti-kars',
	},
	{
		'qid': 'Q656211',
		'label': 'Catholic Church in Belarus',
		'file': 'Festive liturgical procession inside St. Francis Xavier Cathedral Hrodna by Dominik Aneryk (1929) - Hrodna Museum of History of Religion.jpg',
		'source_url': 'https://dkmf.by/catalog/fatagrafiia-sviatochnaia-pratcesiia-u-grodzenskim-farnym-kastcele',
	},
	{
		'qid': 'Q64149429',
		'label': 'Viliejka County (1919-1939)',
		'file': 'Cyzy primary school 4th-grade classes Viliejka County (1934) - Viliejka Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/fotografiia-chizhevskaia-nachalnaia-shkola-4-ye-klassy',
	},
]


def main() -> None:
	'''Dry-run or execute Wikidata P18 linking for Batches 67-68.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	receipts_path = Path('wikidata_batch67_68_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists() and not dry_run:
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_qids = {r['qid'] for r in receipts}

	commons_site = pywikibot.Site('commons', 'commons')
	for entry in LINKS:
		qid = entry['qid']
		fname = entry['file']
		if not dry_run and qid in done_qids:
			print(f'Already done: {qid} ({entry["label"]})', flush=True)
			continue

		file_page = pywikibot.FilePage(commons_site, f'File:{fname}')
		if not file_page.exists():
			raise RuntimeError(f'Commons file missing for {qid}: File:{fname}')

		if dry_run:
			print(f'DRY-RUN OK: {qid} ({entry["label"]}) <- File:{fname}', flush=True)
			continue

		changed = add_image_to_wikidata_item(
			qid=qid,
			commons_filename=fname,
			source_url=entry['source_url'],
			summary=f'Add P18 image from State Catalog of the Museum Fund of the Republic of Belarus ({entry["source_url"]})',
		)
		status = 'added' if changed else 'already_present'
		receipts.append({
			'qid': qid,
			'label': entry['label'],
			'filename': fname,
			'source_url': entry['source_url'],
			'status': status,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'LINKED {qid} ({entry["label"]}): {status} <- File:{fname}', flush=True)
		time.sleep(0.5)

	mode = 'DRY-RUN' if dry_run else 'LIVE'
	print(f'WIKIDATA BATCH 67-68 {mode} COMPLETE!', flush=True)


if __name__ == '__main__':
	main()
