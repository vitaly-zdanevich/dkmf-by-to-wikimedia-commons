'''Upload Batch 50 (7 verified remaining periodicals and almanacs from dkmf.by).

Every periodical is placed directly into its dedicated Wikidata-linked Commons
category:
- Pedagogicheskie Sovety (1912) -> Category:Pedagogicheskie Sovety
- Plon (1935, 1937, Poland PL_URAA_1996) -> Category:Plon (magazine)
- Bielaruski kalendar na 1922 hod (1921) -> Category:Biełaruski kalendar (Q142564350)
- Zaranka (1927, 1931) -> Category:Zaranka (magazine) (Q18667431)
- Ziarno (1907, Warsaw) -> Category:Ziarno (magazine) (Q9390911)

Supports `--dry-run`, SHA-1 deduplication, incremental receipts in
`batch50_receipts.json`, and a post-upload live Commons audit.
'''

import hashlib
import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from commons_ops import (
	DEFAULT_PYWIKIBOT_DIR,
	DKMF_COMMON_CATEGORY,
	build_commons_wikitext,
	check_commons_sha1,
	upload_to_commons,
)
from dkmf_client import parse_exhibit_json
import rights


ITEMS: list[dict[str, Any]] = [
	{
		'idx': 2,
		'filename': 'Pedagogicheskie Sovety Russian Empire pedagogical journal page (1912) - Maksim Bahdanovich Museum.jpg',
		'description_en': 'Printed page ("Записки молодого педагога — Педагогическіе совѣты") from the Russian Empire pedagogical journal Pedagogicheskie Sovety (1912, Maksim Bahdanovich Literary Museum).',
		'categories': ('Pedagogicheskie Sovety', 'Magazines of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 3,
		'filename': 'Plon Polish agricultural magazine cover and spread (1935) - Karelichy Museum.jpg',
		'description_en': 'Open cover and interior page of the interwar Polish agricultural magazine "Plon: Wydawnictwo poświęcone zagadnieniom rolniczym" (1935, Karelichy District Local Lore Museum).',
		'categories': ('Plon (magazine)', 'Magazines of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 8,
		'filename': 'Bielaruski Kalendar na 1922 hod green ornamented cover (Wilno, 1921) - Minsk Regional Museum.jpg',
		'description_en': 'Ornamented green front cover of "Biełaruski kalendar na 1922 hod" (Беларускі каляндар на 1922 год), published by the Belarusian Publishing Society in Wilno in 1921 (Minsk Regional Museum of Local Lore).',
		'categories': ('Biełaruski kalendar', 'Calendars of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'EU', 'allow_anonymous_override': True},
	},
	{
		'idx': 11,
		'filename': 'Plon Polish agricultural magazine cover and spread (1937) - Karelichy Museum.jpg',
		'description_en': 'Open cover and interior spread of the interwar Polish agricultural magazine "Plon: Wydawnictwo poświęcone zagadnieniom rolniczym" (1937, Karelichy District Local Lore Museum).',
		'categories': ('Plon (magazine)', 'Magazines of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 18,
		'filename': 'Zaranka Belarusian childrens magazine Issue 2 illustrated cover (Wilno, 1931) - Minsk Regional Museum.jpg',
		'description_en': 'Illustrated cover of Issue 2 of the West Belarusian children\'s magazine "Zaranka" (Заранка, Кніжка 2), published in Wilno in 1931 (Minsk Regional Museum of Local Lore).',
		'categories': ('Zaranka (magazine)', 'Magazines of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 22,
		'filename': 'Ziarno Polish illustrated weekly magazine open spread (Warsaw, 1907) - Maksim Bahdanovich Museum.jpg',
		'description_en': 'Open printed spread from a bound volume of the Warsaw Polish illustrated weekly magazine "Ziarno" (1907, Maksim Bahdanovich Literary Museum).',
		'categories': ('Ziarno (magazine)', 'Magazines of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 23,
		'filename': 'Zaranka Belarusian childrens magazine Issue 4 illustrated cover (Wilno, 1927) - Hudzievichy Museum.jpg',
		'description_en': 'Illustrated cover of Issue 4 of the West Belarusian children\'s magazine "Zaranka" (Заранка, Кніжка 4-ая), published in Wilno in 1927 (Hudzievichy State Literary and Local Lore Museum).',
		'categories': ('Zaranka (magazine)', 'Magazines of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
]


def main() -> None:
	'''Dry-run or execute live uploads for Batch 50 with Commons verification.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		commons_site.login()

	meta_map = {
		m['idx']: m
		for m in json.loads(Path('downloads/batch50_press/candidates_meta.json').read_text(encoding='utf-8'))
	}
	receipts_path = Path('batch50_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists() and not dry_run:
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_titles = {
		r['commons_title'].removeprefix('File:')
		for r in receipts
		if r.get('status') == 'uploaded' and r.get('commons_title')
	}

	all_cats = sorted({f'Category:{c}' for item in ITEMS for c in item['categories']} | {f'Category:{DKMF_COMMON_CATEGORY}'})
	if not dry_run:
		bad_cats: list[tuple[str, str]] = []
		for i in range(0, len(all_cats), 40):
			res = commons_site.simple_request(
				action='query',
				titles='|'.join(all_cats[i:i + 40]),
				prop='info|templates',
				tltemplates='Template:Category redirect',
				tllimit='max',
			).submit()
			for p in res['query']['pages'].values():
				if 'missing' in p:
					bad_cats.append(('MISSING', p['title']))
				elif p.get('templates') or 'redirect' in p:
					bad_cats.append(('REDIR', p['title']))
		if bad_cats:
			raise RuntimeError(f'Invalid categories in Batch 50: {bad_cats}')

	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for pos, item in enumerate(ITEMS, start=1):
		fname = item['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate filename in Batch 50: {fname}')
		seen_filenames.add(fname)

		if not dry_run and fname in done_titles:
			print(f'[{pos}/{total}] Already done: {fname}', flush=True)
			continue

		m = meta_map[item['idx']]
		rec = parse_exhibit_json(m['raw'])
		dec = rights.evaluate_rights(
			rec,
			visual_2d_verified=True,
			current_year=2026,
			**item['rights_kwargs'],
		)
		if not dec.eligible:
			raise RuntimeError(f"Item #{item['idx']} ({fname}) rejected by rights gate: {dec.reason}")

		img_path = Path(m['file'])
		if not img_path.exists():
			raise FileNotFoundError(f'Missing image file: {img_path}')
		img_bytes = img_path.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()

		wt = build_commons_wikitext(
			rec,
			dec,
			description_en=item['description_en'],
			categories=item['categories'],
			use_artwork_template=False,
			image_url=rec.image_urls[0],
		)

		if dry_run:
			tag = dec.license_wikitext.replace('\n', ' + ')
			print(f'[{pos}/{total}] DRY-RUN OK: {fname} | {tag}', flush=True)
			continue

		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{pos}/{total}] SKIP dup SHA-1 #{item["idx"]}: {dups}', flush=True)
			receipts.append({
				'slug': rec.slug,
				'idx': item['idx'],
				'status': 'duplicate_sha1',
				'existing': dups,
				'sha1': sha1_hex,
				'source_url': rec.detail_url,
			})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			continue

		summary = f'Upload public domain 2D historical periodical from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
		result = upload_to_commons(
			local_path=img_path,
			target_filename=fname,
			wikitext=wt,
			summary=summary,
		)
		if result['sha1'].lower() != sha1_hex.lower() or result['size'] != len(img_bytes):
			raise RuntimeError(f'Post-upload verification mismatch for #{item["idx"]}: {result}')

		receipts.append({
			'slug': rec.slug,
			'idx': item['idx'],
			'status': 'uploaded',
			'commons_title': result['title'],
			'commons_url': result['url'],
			'sha1': sha1_hex,
			'bytes': len(img_bytes),
			'license': dec.license_wikitext,
			'source_url': rec.detail_url,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{pos}/{total}] UPLOADED {result["title"]}', flush=True)
		time.sleep(0.5)

	if dry_run:
		print(f'BATCH 50 DRY-RUN COMPLETE: {total}/{total} OK!', flush=True)
		return

	uploaded_titles = [r['commons_title'] for r in receipts if r.get('status') == 'uploaded']
	all_used_cats: set[str] = set()
	bad: list[tuple[str, str]] = []
	for i in range(0, len(uploaded_titles), 20):
		params: dict[str, str] = {
			'action': 'query',
			'titles': '|'.join(uploaded_titles[i:i + 20]),
			'prop': 'categories',
			'cllimit': 'max',
		}
		while True:
			res = commons_site.simple_request(**params).submit()
			for p in res['query']['pages'].values():
				t = p['title']
				for c in p.get('categories', []):
					ct = c['title']
					all_used_cats.add(ct)
					low = ct.lower()
					if any(k in low for k in ('error', 'incorrect', 'unknown (other)', 'problem', 'untagged', 'no license', 'deletion')):
						bad.append((t, ct))
			if 'continue' not in res:
				break
			params.update(res['continue'])

	redlinks: list[str] = []
	cat_list = sorted(all_used_cats)
	for i in range(0, len(cat_list), 40):
		res = commons_site.simple_request(action='query', titles='|'.join(cat_list[i:i + 40])).submit()
		for p in res['query']['pages'].values():
			if 'missing' in p:
				redlinks.append(p['title'])
	print(f'BATCH 50 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
