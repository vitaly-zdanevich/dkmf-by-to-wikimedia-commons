'''Link Batches 61-64 high-resolution Wikimedia Commons uploads to verified Wikidata items lacking P18 (image).

Targets 5 verified non-disambiguation Wikidata items with P18=0:
- Q9391574 (Znachor novel) -> 1938 Tadeusz Dołęga-Mostowicz Znachor Vol. 1 portrait & title page spread (1604x1226 px)
- Q3920268 (Kletsk Belarusian Gymnasium) -> 17 Oct 1930 students & teachers in Staryna forest (1916x1260 px)
- Q13028698 (Belarusian Scientific Society, 1918) -> existing 768x1080 px 1933 Yearbook cover surfaced during Batch 61 dedup
- Q13028790 (Belarusian Headquarters of the Partisan Movement) -> 1944 official partisan service certificate (800x573 px)
- Q137700606 (Belarusian ornament) -> 960x653 px interwar Wilno Belarusian woven belt ornament postcard

Supports `--dry-run` and saves receipts to `wikidata_batch61_64_receipts.json`.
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
		'qid': 'Q9391574',
		'label': 'Znachor (novel)',
		'file': 'Tadeusz Dolega-Mostowicz — Znachor Vol. 1 portrait and title page Poznan (1938) - Hlybokaje Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/kniga-znakhar',
	},
	{
		'qid': 'Q3920268',
		'label': 'Kletsk Belarusian Gymnasium',
		'file': 'Kletsk Belarusian Gymnasium students and teachers in Staryna forest (17 October 1930) - Kletsk Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/fatagrafiia-navuchentcy-kletckai-belaruskai-gimnazii-razam-z-vykladchykami-u-lese-staryna',
	},
	{
		'qid': 'Q13028698',
		'label': 'Belarusian Scientific Society (1918)',
		'file': 'Hadavik Belaruskaha Navukovaha tavarystva -ŭ Vilni- (1933) -libglebka-5-2-8-.jpg',
		'source_url': 'https://commons.wikimedia.org/wiki/File:Hadavik_Belaruskaha_Navukovaha_tavarystva_-%C5%AD_Vilni-_(1933)_-libglebka-5-2-8-.jpg',
	},
	{
		'qid': 'Q13028790',
		'label': 'Belarusian Headquarters of the Partisan Movement',
		'file': 'Belarusian Headquarters of the Partisan Movement service certificate for A. V. Kunickin (1944) - Krupki Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/davedka-16',
	},
	{
		'qid': 'Q137700606',
		'label': 'Belarusian ornament',
		'file': 'Uzory bielaruskich pajasou traditional Belarusian woven belt postcard (Wilno, 1920-1939) - National Historical Museum of Belarus.jpg',
		'source_url': 'https://dkmf.by/catalog/pashtoka-uzory-ielaruskich-pajasou-2',
	},
]


def main() -> None:
	'''Dry-run or execute Wikidata P18 linking for Batches 61-64.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	receipts_path = Path('wikidata_batch61_64_receipts.json')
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
			summary=f'Add P18 image from State Catalog of the Museum Fund of the Republic of Belarus / Wikimedia Commons ({entry["source_url"]})',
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
	print(f'WIKIDATA BATCH 61-64 {mode} COMPLETE!', flush=True)


if __name__ == '__main__':
	main()
