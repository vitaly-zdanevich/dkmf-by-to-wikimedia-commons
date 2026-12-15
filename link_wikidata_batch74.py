'''Link Batch 74 high-resolution Wikimedia Commons uploads to verified Wikidata items lacking P18 (image).

Targets 2 verified non-disambiguation Wikidata items with P18=0:
- Q1885588 (Ivanava District, Brest Region) -> 1930s Polesie rural youth in traditional shirts in Motaĺ by Aliaksiej Miniuk (720x1083 px)
- Q1423032 (Polotsk District, Vitebsk Region) -> 1901-1917 Polotsk railway truss bridge across Western Dvina River postcard (817x511 px)

Supports `--dry-run` and saves receipts to `wikidata_batch74_receipts.json`.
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
		'qid': 'Q1885588',
		'label': 'Ivanava District',
		'file': 'Polesie rural youth in traditional shirts against painted folk backdrop in Motal by Aliaksiej Miniuk (1930s) - Motal Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/fotografija-280',
	},
	{
		'qid': 'Q1423032',
		'label': 'Polotsk District',
		'file': 'Polotsk railway truss bridge across Western Dvina River postcard by M M Livshits (1901-1917) - Polotsk Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/pashtoka-polock-most-cherez-reku-z-dvini-2',
	},
]


def main() -> None:
	'''Dry-run or execute Wikidata P18 linking for Batch 74.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	receipts_path = Path('wikidata_batch74_receipts.json')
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
	print(f'WIKIDATA BATCH 74 {mode} COMPLETE!', flush=True)


if __name__ == '__main__':
	main()
