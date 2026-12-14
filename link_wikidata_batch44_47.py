'''Add missing Wikidata P18 image claims with P854 dkmf.by source URLs for Batch 46 periodicals.

Targets:
- Q18690089 (Praleski magazine, Wilno 1935)
- Q142566091 (Novoye Slovo 1909-1914 magazine, Saint Petersburg)

Idempotent and supports `--dry-run`. Writes `wikidata_batch44_47_receipts.json`.
'''

import json
from pathlib import Path
import sys
from typing import Any

from wikidata_ops import add_image_to_wikidata_item


LINKS: list[tuple[str, str, str]] = [
	(
		'Q18690089',
		'Praleski Belarusian childrens magazine Year II No. 1 cover with Franciszak Bahuszewicz (Wilno, January 1935) - Minsk Regional Museum.jpg',
		'https://dkmf.by/catalog/chasops-pralesk',
	),
	(
		'Q142566091',
		'Novoye Slovo literary magazine poetry page No. 2 (St. Petersburg, 1914) - Minsk Regional Museum.jpg',
		'https://dkmf.by/catalog/chasops-novoe-slovo-2',
	),
]


def main() -> None:
	'''Dry-run or execute live Wikidata P18 linking for Batches 44-47.'''
	dry_run = '--dry-run' in sys.argv
	receipts_path = Path('wikidata_batch44_47_receipts.json')
	receipts: list[dict[str, Any]] = []
	for qid, fname, src_url in LINKS:
		if dry_run:
			print(f'DRY-RUN: {qid} <- {fname} ({src_url})')
			continue
		changed = add_image_to_wikidata_item(
			qid=qid,
			commons_filename=fname,
			source_url=src_url,
			summary='Add P18 image from State Catalog of the Museum Fund of the Republic of Belarus (dkmf.by)',
		)
		status = 'added' if changed else 'already_present'
		print(f'{qid}: {status} -> {fname}', flush=True)
		receipts.append({'qid': qid, 'filename': fname, 'source_url': src_url, 'status': status})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
	main()
