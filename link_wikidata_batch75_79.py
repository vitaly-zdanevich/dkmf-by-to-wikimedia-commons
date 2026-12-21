'''Link Batches 75-79 verified Wikimedia Commons uploads to Wikidata items lacking P18 (image).

Targets 3 strictly topically matched non-disambiguation Wikidata items with P18=0:
- Q4207152 (Kaghizman Okrug, Kars Oblast, Russian Empire) -> 1915 mountain aul on the road to Kagizman (640x1039 px)
- Q156002 (Minsk Okrug, BSSR) -> 22 Dec 1925 2nd Minsk Okrug Congress of Peasant Mutual Aid Societies (2847x2154 px)
- Q109383855 (Oltu Castle, Erzurum Province, Turkey) -> 1914-1916 ruins of Oltu Castle on the WWI Caucasus Front (394x640 px)

Supports `--dry-run` and saves receipts to `wikidata_batch75_79_receipts.json`.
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
		'qid': 'Q4207152',
		'label': 'Kaghizman Okrug',
		'file': 'Mountain aul on the road to Kagizman with local residents, oxen and Imperial Russian soldier (1915) - Gomel Palace Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/fotografija-343',
	},
	{
		'qid': 'Q156002',
		'label': 'Minsk Okrug',
		'file': '2nd Minsk Okrug Congress of Committees of Peasant Mutual Aid Societies outside Stsiapan Bulat Veterans Home (22 Dec 1925) - Dziarzynsk Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/fototgrafiia-ii-minski-akruzhny-z-ezd-kamitetau-sialianskikh-tavarystvau-uzaemadapamogi',
	},
	{
		'qid': 'Q109383855',
		'label': 'Oltu Castle',
		'file': 'Imperial Russian soldiers beneath the ruins of Oltu Castle on the WWI Caucasus Front (1914-1916) - Gomel Palace Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/fotografija-328',
	},
]


def main() -> None:
	'''Dry-run or execute Wikidata P18 linking for Batches 75-79.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	receipts_path = Path('wikidata_batch75_79_receipts.json')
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
	print(f'WIKIDATA BATCHES 75-79 {mode} COMPLETE!', flush=True)


if __name__ == '__main__':
	main()
