'''Link high-resolution Batches 53-55 Wikimedia Commons uploads to Wikidata items lacking P18 (image).

Targets 7 verified Wikidata items with P18=0:
- Q567488 (Aldine Press) -> 1558 Venice Orationes XII title page spread (1200x900)
- Q136113160 (Nesvizh Printing House) -> 1764 Nesvizh Jesuit Press Rhetoricae title page
- Q2502886 (Benedykt Herbest) -> 1762 Nesvizh Jesuit Press Cicero commentary title page
- Q16680048 (Andronik Nevezha) -> 1591 Moscow Triod tsvetnaya headpiece spread (800x533)
- Q13423481 (Grodno Tobacco Factory) -> 1910 J. L. Szereszewski Rozkosz label (709x796)
- Q4146421 (Gosstrakh USSR) -> 1947 Gosstrakh BSSR insurance policy (1007x1500)
- Q4336028 (USSR Order Book / Орденская книжка) -> 1985 Order Book cover (564x842)

Supports `--dry-run` and saves receipts to `wikidata_batch54_55_receipts.json`.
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
		'qid': 'Q567488',
		'label': 'Aldine Press',
		'file': 'Girolamo Falletti - Orationes XII (Venice, Aldus Manutius, 1558) title page spread - Polotsk Museum-Reserve.jpg',
		'source_url': 'https://dkmf.by/catalog/kniga-staropechatnaia-orationes-xii-12-rechei',
	},
	{
		'qid': 'Q136113160',
		'label': 'Nesvizh Printing House',
		'file': 'Cypriano Soarez - Rhetoricae Explanatio (Nesvizh Jesuit Press, 1764) title page.jpg',
		'source_url': 'https://dkmf.by/catalog/rhetoricae-ritorika',
	},
	{
		'qid': 'Q2502886',
		'label': 'Benedykt Herbest',
		'file': 'Benedykt Herbest - M. Tullii Ciceronis ad Quirites post reditum oratio (Nesvizh Jesuit Press, 1762) title page.jpg',
		'source_url': 'https://dkmf.by/catalog/mtullii-ciceronis-ad-quirites-poft-redirum-oratio--rechi-mt-cicerona',
	},
	{
		'qid': 'Q16680048',
		'label': 'Andronik Nevezha',
		'file': 'Andronik Nevezha - Triod tsvetnaya (Moscow, 1591) decorated headpiece spread - Vetka Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/kniga-triod-cvetnaja-3',
	},
	{
		'qid': 'Q13423481',
		'label': 'Grodno Tobacco Factory',
		'file': 'J. L. Szereszewski Tobacco Factory in Hrodna Rozkosz cigarette label (1910) - Hrodna Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/etiketka-tjutjunovaji-fabriki-sharasheskaga',
	},
	{
		'qid': 'Q4146421',
		'label': 'Gosstrakh USSR',
		'file': 'Gosstrakh USSR BSSR mandatory agricultural insurance policy No. 18-20 (1947) - Baranavichy Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/strakhovoe-svidetelstvo-18-20-gr-nu-zeidel-frantc-adamovich-adres-s-s-lesnianskii-der-svoiashki',
	},
	{
		'qid': 'Q4336028',
		'label': 'USSR Order Book',
		'file': 'USSR Order Book cover for Order of the Patriotic War 1st Class (1985) - Lyuban Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/knizhka-ordenskaia-nagrazhdennogo-ordenom-otechestvennoi-voiny-i-stepeni-3',
	},
]


def main() -> None:
	'''Dry-run or execute Wikidata P18 linking for Batches 53-55.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	receipts_path = Path('wikidata_batch54_55_receipts.json')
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
	print(f'WIKIDATA BATCH 54-55 {mode} COMPLETE!', flush=True)


if __name__ == '__main__':
	main()
