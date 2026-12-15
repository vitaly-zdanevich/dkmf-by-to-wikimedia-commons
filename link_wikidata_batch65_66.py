'''Link Batches 65-66 high-resolution Wikimedia Commons uploads to verified Wikidata items lacking P18 (image).

Targets:
- Q7165128 (Pentecostarion / Триодь цветная, liturgical book in Eastern Christianity, P18=0)
  -> 1591 Moscow Church Slavonic Triodion printed by Andronik Timofeyevich Nevezha (800x533 px, Vetka Museum)

Supports `--dry-run` and saves receipts to `wikidata_batch65_66_receipts.json`.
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
		'qid': 'Q7165128',
		'label': 'Pentecostarion (Triodion / Triod Tsvetnaya)',
		'file': 'Triodion (Triod Tsvetnaya) printed by Andronik Timofeyevich Nevezha in Moscow (1591) - Vetka Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/kniga-triod-cvetnaja-2',
	},
]


def main() -> None:
	'''Dry-run or execute Wikidata P18 linking for Batches 65-66.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	receipts_path = Path('wikidata_batch65_66_receipts.json')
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
	print(f'WIKIDATA BATCH 65-66 {mode} COMPLETE!', flush=True)


if __name__ == '__main__':
	main()
