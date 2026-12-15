'''Link Batches 72-73 high-resolution Wikimedia Commons uploads to verified Wikidata items lacking P18 (image).

Targets 5 verified non-disambiguation Wikidata items with P18=0:
- Q4225850 (217th Kovrov Infantry Regiment, Russian Empire) -> 1916 Officers of the 217th Kovrov Infantry Regiment celebrating Easter in forest (1024x768 px)
- Q4031806 (55th Infantry Division, Russian Empire) -> 1916 Officers of the 217th Kovrov Infantry Regiment celebrating Easter in forest (1024x768 px)
- Q2091734 (Liubań District, Minsk Region) -> 7 November 1928 Mass public rally on Market Square in Lubań (2396x1694 px)
- Q4334188 (Olti Okrug, Kars Oblast) -> 1916 Imperial Russian Army truck and Red Cross tent hospital camp in Oltu (960x588 px)
- Q4398040 (Russian Red Cross Society) -> 1916 Imperial Russian Army truck and Red Cross tent hospital camp in Oltu (960x588 px)

Supports `--dry-run` and saves receipts to `wikidata_batch72_73_receipts.json`.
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
		'qid': 'Q4225850',
		'label': '217th Kovrov Infantry Regiment',
		'file': 'Officers of the 217th Kovrov Infantry Regiment celebrating Easter in forest (1916) - Viliejka Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/fotografiia-ofitcery-217-go-pekhotnogo-kovrovskogo-polka-prazdnuiut-paskhu',
	},
	{
		'qid': 'Q4031806',
		'label': '55th Infantry Division (Russian Empire)',
		'file': 'Officers of the 217th Kovrov Infantry Regiment celebrating Easter in forest (1916) - Viliejka Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/fotografiia-ofitcery-217-go-pekhotnogo-kovrovskogo-polka-prazdnuiut-paskhu',
	},
	{
		'qid': 'Q2091734',
		'label': 'Liuban District',
		'file': 'Mass public rally on Market Square in Luban on 11th anniversary of October Revolution (7 November 1928) - Luban Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/fotografiia-miting-na-ploshchadi-v-liubani-v-den-prazdnovaniia-11-i-godovshchiny-oktiabrskoi-sotcialisticheskoi-revoliutcii',
	},
	{
		'qid': 'Q4334188',
		'label': 'Olti Okrug',
		'file': 'Imperial Russian Army truck and Red Cross tent hospital camp in Oltu (1916) - Gomel Palace Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/fotografija-88',
	},
	{
		'qid': 'Q4398040',
		'label': 'Russian Red Cross Society',
		'file': 'Imperial Russian Army truck and Red Cross tent hospital camp in Oltu (1916) - Gomel Palace Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/fotografija-88',
	},
]


def main() -> None:
	'''Dry-run or execute Wikidata P18 linking for Batches 72-73.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	receipts_path = Path('wikidata_batch72_73_receipts.json')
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
	print(f'WIKIDATA BATCH 72-73 {mode} COMPLETE!', flush=True)


if __name__ == '__main__':
	main()
