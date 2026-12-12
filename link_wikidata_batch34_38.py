'''Add P18 (image) with P854 (dkmf.by reference URL) to 5 Wikidata items missing images from Batches 34-38.

Targets:
- Q125472519: Bielaruskaja hramatyka dla skol (Branislau Taraskievic, 1919)
- Q21994217: Hapon (Vintsent Dunin-Martsinkyevich, 1908)
- Q7465477: Kitabs (Belarusian Lipka Tatar manuscripts, c. 1830)
- Q13032459: Rodnyja honi (West Belarusian literary monthly, 1927)
- Q11756828: Lilla Weneda (Adam Setkowicz illustration, 1911-1912)

Idempotent: skips any item that already has a P18 claim.
'''

import json
from pathlib import Path
import time

from wikidata_ops import add_image_to_wikidata_item


LINKS: list[tuple[str, str, str]] = [
	(
		'Q125472519',
		'Branislau Taraskievic - Bielaruskaja hramatyka dla skol cover (Wilno, 1919) - Hudzievichy Museum.jpg',
		'https://dkmf.by/exhibit/knga-belaruskaja-gramatika-dlja-shkol-2',
	),
	(
		'Q21994217',
		'Vintsent Dunin-Martsinkyevich - Hapon Belarusian Lacinka edition cover (St. Petersburg, 1908) - Maksim Bahdanovich Museum.jpg',
		'https://dkmf.by/exhibit/knga-gapon',
	),
	(
		'Q7465477',
		'Belarusian Lipka Tatar manuscript Kitab in Belarusian Arabic script (c. 1830) - Navahrudak Museum.jpg',
		'https://dkmf.by/exhibit/knga-ktab',
	),
	(
		'Q13032459',
		'Rodnyja honi West Belarusian literary and cultural monthly Book 1 cover (Wilno, 1927) - Hudzievichy Museum.jpg',
		'https://dkmf.by/exhibit/knga-rodnija-gon',
	),
	(
		'Q11756828',
		'Adam Setkowicz - Illustration to Juliusz Slowacki Lilla Weneda postcard (1911-1912) - Maksim Bahdanovich Museum.jpg',
		'https://dkmf.by/exhibit/pashtoka-ljustracija-da-paemi-juslavackaga--llla-weneda',
	),
]


def main() -> None:
	'''Add P18 claims to 5 Wikidata items and write wikidata_batch34_38_receipts.json.'''
	receipts_path = Path('wikidata_batch34_38_receipts.json')
	receipts: list[dict[str, str]] = []
	for qid, fname, source_url in LINKS:
		added = add_image_to_wikidata_item(
			qid,
			fname,
			source_url=source_url,
			summary='Add P18 image from State Catalog of the Museum Fund of the Republic of Belarus (dkmf.by)',
		)
		status = 'added' if added else 'already_has_p18'
		receipts.append({'qid': qid, 'filename': fname, 'source_url': source_url, 'status': status})
		print(f'{qid}: {status} -> {fname}', flush=True)
		time.sleep(0.5)
	receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
	main()
