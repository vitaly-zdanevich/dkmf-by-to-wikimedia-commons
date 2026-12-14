'''Add missing Wikidata P18 image claims with P854 dkmf.by references for Batch 50 periodicals.

Targets:
- Q9390911 (Ziarno Polish illustrated weekly, Warsaw 1907)
- Q142571967 (Plon interwar Polish agricultural magazine, 1935)
- Q142571985 (Pedagogicheskie Sovety Russian Empire journal, 1912)

Idempotent and supports `--dry-run`. Writes `wikidata_batch50_53_receipts.json`.
'''

import json
from pathlib import Path
import sys
from typing import Any

from wikidata_ops import add_image_to_wikidata_item


LINKS: list[tuple[str, str, str]] = [
	(
		'Q9390911',
		'Ziarno Polish illustrated weekly magazine open spread (Warsaw, 1907) - Maksim Bahdanovich Museum.jpg',
		'https://dkmf.by/catalog/chasopsa-padshika-ziarno',
	),
	(
		'Q142571967',
		'Plon Polish agricultural magazine cover and spread (1935) - Karelichy Museum.jpg',
		'https://dkmf.by/catalog/chasops-plon',
	),
	(
		'Q142571985',
		'Pedagogicheskie Sovety Russian Empire pedagogical journal page (1912) - Maksim Bahdanovich Museum.jpg',
		'https://dkmf.by/catalog/chasops-pedagogicheske-sovti',
	),
]


def main() -> None:
	'''Dry-run or execute live Wikidata P18 linking for Batch 50 periodicals.'''
	dry_run = '--dry-run' in sys.argv
	receipts_path = Path('wikidata_batch50_53_receipts.json')
	receipts: list[dict[str, Any]] = []
	for qid, fname, src_url in LINKS:
		if dry_run:
			print(f'DRY-RUN: {qid} <- {fname} ({src_url})')
			continue
		changed = add_image_to_wikidata_item(
			qid=qid,
			commons_filename=fname,
			source_url=src_url,
			summary='Add P18 periodical scan from State Catalog of the Museum Fund of the Republic of Belarus (dkmf.by)',
		)
		status = 'added' if changed else 'already_present'
		print(f'{qid}: {status} -> {fname}', flush=True)
		receipts.append({'qid': qid, 'filename': fname, 'source_url': src_url, 'status': status})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
	main()
