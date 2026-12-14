'''Add missing Wikidata P18 (image) statements with P854 dkmf.by references for Batch 42 Yakub Kolas items.

Targets two Wikidata items that currently lack any P18 image:
- Q13032896 (Symon-muzyka, Yakub Kolas poem)
- Q13133785 (Na rostaniach, Yakub Kolas trilogy / U paleskaj hlusy first edition)

Idempotent and supports `--dry-run`. Writes `wikidata_batch39_43_receipts.json`.
'''

import json
from pathlib import Path
import sys
import time

from wikidata_ops import add_image_to_wikidata_item


LINKS: list[tuple[str, str, str]] = [
	(
		'Q13032896',
		'Yakub Kolas - Symon Muzyka portrait cover edition (1928) - Minsk Regional Museum.jpg',
		'https://dkmf.by/catalog/knga-simon-muzika',
	),
	(
		'Q13133785',
		'Yakub Kolas (Taras Husca) - U paleskaj hlusy first edition cover (Wilno, 1923) - Maksim Bahdanovich Museum.jpg',
		'https://dkmf.by/catalog/knga-u-paleskaji-glushi-2',
	),
]


def main() -> None:
	'''Add missing P18 claims to Batch 42 Wikidata items.'''
	dry_run = '--dry-run' in sys.argv
	receipts_path = Path('wikidata_batch39_43_receipts.json')
	receipts: list[dict[str, str]] = []
	for qid, fname, source_url in LINKS:
		if dry_run:
			print(f'DRY-RUN P18: {qid} -> {fname} ({source_url})', flush=True)
			continue
		added = add_image_to_wikidata_item(
			qid,
			fname,
			source_url=source_url,
			summary='Add public domain 1920s Yakub Kolas edition cover from State Catalog of the Museum Fund of the Republic of Belarus (dkmf.by)',
		)
		status = 'added' if added else 'already_present'
		receipts.append({'qid': qid, 'filename': fname, 'source_url': source_url, 'status': status})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'{qid}: {status} -> {fname}', flush=True)
		time.sleep(1.0)


if __name__ == '__main__':
	main()
