'''Upload Batch 56 (31 visually verified pre-1931 postage stamps of Guatemala, Liberia, and the Dominican Republic from dkmf.by).

Covers:
- 1 Dominican Republic 1915 overprinted 1 centavo postage stamp (`PD-anon-70` + `PD-US-expired`,
  expired under Dominican Law 1381/1947 15-year corporate term and CAFTA-DR 70-year term).
- 18 Guatemala 1907-1926 postage stamps (`PD-Guatemala` + `PD-US-expired`, Decree 33-98 Art. 44
  75-year term for state/collective/anonymous works; visual denomination corrections applied
  where dkmf.by misread overprints).
- 12 Liberia 1906-1921 postage stamps (`PD-Liberia` + `PD-US-expired`, Liberia IP Act 2016
  70-year state / 50-year anonymous term; #29 rotated 180 degrees upright).

Supports `--dry-run`, SHA-1 deduplication, incremental receipts in `batch56_receipts.json`,
and a post-upload live Commons audit.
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
	# --- 1. Dominican Republic (1) ---
	{
		'idx': 1,
		'filename': 'Dominican Republic 1 centavo Habilitado 1915 overprinted postage stamp (1915) - dkmf.by.jpg',
		'description_en': '1915 Dominican Republic 1 centavo green postage stamp with red "Habilitado 1915" overprint (State Catalog of the Museum Fund of the Republic of Belarus).',
		'categories': ('Postage stamps of the Dominican Republic',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-anon-70'},
	},

	# --- 2. Guatemala (18, 1907-1926) ---
	{
		'idx': 2,
		'filename': 'Guatemala 1.50 peso Monolith of Quirigua 1924 overprinted postage stamp (1924) - dkmf.by.jpg',
		'description_en': '1924 Guatemala 1.50 peso ("Un Peso Cincuenta Centavos") postage stamp depicting the Monolith of Quiriguá with "1924 / UN PESO" overprint.',
		'categories': ('Postage stamps of Guatemala',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Guatemala'},
	},
	{
		'idx': 3,
		'filename': 'Guatemala 12.5 centavos Proceres de la Independencia postage stamp (1907) - dkmf.by.jpg',
		'description_en': '1907 Guatemala 12½ centavos blue-and-black postage stamp depicting the "Próceres de la Independencia" (signed Act of Independence).',
		'categories': ('Postage stamps of Guatemala',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Guatemala'},
	},
	{
		'idx': 4,
		'filename': 'Guatemala 1 centavo on 10 centavos Lake Amatitlan 1908 overprinted postage stamp (1908) - dkmf.by.jpg',
		'description_en': '1908 Guatemala 10 centavos orange-and-blue Lake Amatitlán postage stamp overprinted "1908 / UN 1 UN / CENTAVO".',
		'categories': ('Postage stamps of Guatemala',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Guatemala'},
	},
	{
		'idx': 5,
		'filename': 'Guatemala 6 centavos Miguel Garcia Granados centenary postage stamp (1909) - dkmf.by.jpg',
		'description_en': '1909 Guatemala 6 centavos commemorative postage stamp honoring the centenary of President Miguel García Granados (1809-1909).',
		'categories': ('Postage stamps of Guatemala',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Guatemala'},
	},
	{
		'idx': 6,
		'filename': 'Guatemala 2 centavos on 5 centavos Palacio de la Reforma 1911 overprinted stamp (1911) - dkmf.by.jpg',
		'description_en': '1911 Guatemala 5 centavos Palacio de la Reforma postage stamp with red overprint "DOS CENTAVOS. Correos de Guatemala. 1911".',
		'categories': ('Postage stamps of Guatemala',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Guatemala'},
	},
	{
		'idx': 7,
		'filename': 'Guatemala 25 centavos Direccion General de Correos postage stamp (1911) - dkmf.by.jpg',
		'description_en': '1911 Guatemala 25 centavos blue-and-black postage stamp depicting the General Post Office (Dirección General de Correos).',
		'categories': ('Postage stamps of Guatemala',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Guatemala'},
	},
	{
		'idx': 8,
		'filename': 'Guatemala 1 centavo on 10 centavos Cathedral 1912 overprinted postage stamp (1912) - dkmf.by.jpg',
		'description_en': '1912 Guatemala 10 centavos La Catedral postage stamp overprinted "1912 / UN CENTAVO".',
		'categories': ('Postage stamps of Guatemala',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Guatemala'},
	},
	{
		'idx': 9,
		'filename': 'Guatemala 2 centavos on 12.5 centavos Instituto de Indigenas 1913 overprinted stamp (1913) - dkmf.by.jpg',
		'description_en': '1913 Guatemala 12½ centavos orange Instituto de Indígenas postage stamp overprinted "1913 / 2 CENTAVOS".',
		'categories': ('Postage stamps of Guatemala',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Guatemala'},
	},
	{
		'idx': 10,
		'filename': 'Guatemala 1 centavo on 50 centavos Teatro Colon 1913 overprinted postage stamp (1913) - dkmf.by.jpg',
		'description_en': '1913 Guatemala 50 centavos Teatro Colón postage stamp overprinted "1913 / UN CENTAVO".',
		'categories': ('Postage stamps of Guatemala',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Guatemala'},
	},
	{
		'idx': 11,
		'filename': 'Guatemala 60 centavos Asilo de Maternidad Joaquina postage stamp (1918) - dkmf.by.jpg',
		'description_en': '1918 Guatemala 60 centavos olive-and-black postage stamp depicting the Asilo de Maternidad Joaquina.',
		'categories': ('Postage stamps of Guatemala',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Guatemala'},
	},
	{
		'idx': 12,
		'filename': 'Guatemala 90 centavos Escuela Practica Estrada Cabrera postage stamp (1918) - dkmf.by.jpg',
		'description_en': '1918 Guatemala 90 centavos red-brown-and-black postage stamp depicting the Escuela Práctica Estrada Cabrera.',
		'categories': ('Postage stamps of Guatemala',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Guatemala'},
	},
	{
		'idx': 13,
		'filename': 'Guatemala 12.5 centavos on 15 pesos Penitenciaria 1922 overprinted postage stamp (1922) - dkmf.by.jpg',
		'description_en': '1922 Guatemala 15 pesos Penitenciaría postage stamp with red overprint "1922 / DOCE Y MEDIO CENTAVOS".',
		'categories': ('Postage stamps of Guatemala',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Guatemala'},
	},
	{
		'idx': 14,
		'filename': 'Guatemala 25 centavos on 1 peso Columbus Monument 1922 overprinted postage stamp (1922) - dkmf.by.jpg',
		'description_en': '1922 Guatemala 1 peso brown Columbus Monument postage stamp overprinted "1922 / 25 CENTAVOS".',
		'categories': ('Postage stamps of Guatemala',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Guatemala'},
	},
	{
		'idx': 15,
		'filename': 'Guatemala 25 centavos on 60 centavos Asilo de Maternidad 1922 overprinted stamp (1922) - dkmf.by.jpg',
		'description_en': '1922 Guatemala 60 centavos Asilo de Maternidad Joaquina postage stamp overprinted "1922 / 25".',
		'categories': ('Postage stamps of Guatemala',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Guatemala'},
	},
	{
		'idx': 16,
		'filename': 'Guatemala 1 peso Quetzal bird green postage stamp (1924) - dkmf.by.jpg',
		'description_en': '1924 Guatemala 1 peso green postage stamp featuring the resplendent quetzal national emblem.',
		'categories': ('Postage stamps of Guatemala',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Guatemala'},
	},
	{
		'idx': 17,
		'filename': 'Guatemala half centavo de Quetzal Observatorio Nacional postage stamp (1926) - dkmf.by.jpg',
		'description_en': '1926 Guatemala ½ centavo de quetzal green postage stamp depicting the National Observatory (Observatorio Nacional), engraved by Thomas De La Rue & Co., London.',
		'categories': ('Postage stamps of Guatemala',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Guatemala'},
	},
	{
		'idx': 18,
		'filename': 'Guatemala 1.25 peso Justo Rufino Barrios portrait postage stamp (1926) - dkmf.by.jpg',
		'description_en': '1926 Guatemala 1.25 peso ("Un Peso Veinticinco Centavos") blue-and-black postage stamp bearing portrait of President Justo Rufino Barrios.',
		'categories': ('Postage stamps of Guatemala',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Guatemala'},
	},
	{
		'idx': 19,
		'filename': 'Guatemala 25 centavos Palacio Nacional de Antigua postage stamp (1926) - dkmf.by.jpg',
		'description_en': '1926 Guatemala 25 centavos brown postage stamp depicting the Palacio Nacional de Antigua, printed by Waterlow & Sons Limited, London.',
		'categories': ('Postage stamps of Guatemala',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Guatemala'},
	},

	# --- 3. Liberia (12, 1906-1921) ---
	{
		'idx': 20,
		'filename': 'Liberia 25 cents Liberty head blue postage stamp (1906) - dkmf.by.jpg',
		'description_en': '1906 Republic of Liberia 25 cents blue-and-grey postage stamp depicting the allegorical head of Liberty.',
		'categories': ('Postage stamps of Liberia',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Liberia'},
	},
	{
		'idx': 21,
		'filename': 'Liberia 50 cents Liberian flag green-and-black postage stamp (1906) - dkmf.by.jpg',
		'description_en': '1906 Republic of Liberia 50 cents green-and-black postage stamp featuring the national flag and motto "The Love of Liberty Brought Us Here".',
		'categories': ('Postage stamps of Liberia',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Liberia'},
	},
	{
		'idx': 22,
		'filename': 'Liberia 30 cents violet numeral postage stamp (1906) - dkmf.by.jpg',
		'description_en': '1906 Republic of Liberia 30 cents violet numeral postage stamp.',
		'categories': ('Postage stamps of Liberia',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Liberia'},
	},
	{
		'idx': 23,
		'filename': 'Liberia 1 cent tropical landscape green postage stamp (1909) - dkmf.by.jpg',
		'description_en': '1909 Republic of Liberia 1 cent green-and-black postage stamp depicting a Liberian palm-tree settlement.',
		'categories': ('Postage stamps of Liberia',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Liberia'},
	},
	{
		'idx': 24,
		'filename': 'Liberia 30 cents President Arthur Barclay portrait postage stamp (1909) - dkmf.by.jpg',
		'description_en': '1909 Republic of Liberia 30 cents grey-brown postage stamp depicting President Arthur Barclay.',
		'categories': ('Postage stamps of Liberia',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Liberia'},
	},
	{
		'idx': 25,
		'filename': 'Liberia 3 cents on 10 cents triangular Inland Postage overprinted stamp (1910) - dkmf.by.jpg',
		'description_en': '1910 Republic of Liberia triangular 10 cents postage stamp with red overprint "3 Cents Inland Postage".',
		'categories': ('Postage stamps of Liberia',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Liberia'},
	},
	{
		'idx': 26,
		'filename': 'Liberia 2 cents red village hut postage stamp (1914) - dkmf.by.jpg',
		'description_en': '1914 Republic of Liberia 2 cents red postage stamp depicting a palm-shaded Liberian house.',
		'categories': ('Postage stamps of Liberia',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Liberia'},
	},
	{
		'idx': 27,
		'filename': 'Liberia 3 cents lilac village landscape postage stamp (1914) - dkmf.by.jpg',
		'description_en': '1914 Republic of Liberia 3 cents lilac-purple postage stamp depicting a coastal village under trees.',
		'categories': ('Postage stamps of Liberia',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Liberia'},
	},
	{
		'idx': 28,
		'filename': 'Liberia 1 cent green coastal view postage stamp (1920) - dkmf.by.jpg',
		'description_en': '1920 Republic of Liberia 1 cent green postage stamp depicting a coastal landscape.',
		'categories': ('Postage stamps of Liberia',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Liberia'},
	},
	{
		'idx': 29,
		'rotated': True,
		'filename': 'Liberia 20 cents Official overprinted floral postage stamp (1921) - dkmf.by.jpg',
		'description_en': '1921 Republic of Liberia 20 cents blue-and-grey botanical postage stamp with vertical "OFFICIAL" overprint (rotated upright).',
		'categories': ('Postage stamps of Liberia',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Liberia'},
	},
	{
		'idx': 30,
		'filename': 'Liberia 30 cents OS Official Service overprinted postage stamp (1921) - dkmf.by.jpg',
		'description_en': '1921 Republic of Liberia 30 cents salmon-and-brown landscape postage stamp overprinted "O S" (Official Service).',
		'categories': ('Postage stamps of Liberia',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Liberia'},
	},
	{
		'idx': 31,
		'filename': 'Liberia 5 cents President Charles D. B. King blue postage stamp (1921) - dkmf.by.jpg',
		'description_en': '1921 Republic of Liberia 5 cents blue-and-black postage stamp bearing portrait of President Charles D. B. King.',
		'categories': ('Postage stamps of Liberia',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Liberia'},
	},
]


def main() -> None:
	'''Dry-run or execute Batch 56 uploads to Wikimedia Commons.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	pool_path = Path('downloads/batch56_stamps_final/candidates_meta.json')
	pool_by_idx = {m['idx']: m for m in json.loads(pool_path.read_text(encoding='utf-8'))}

	receipts_path = Path('batch56_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists() and not dry_run:
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_titles = {r.get('commons_title', '').removeprefix('File:') for r in receipts}

	commons_site = pywikibot.Site('commons', 'commons')
	all_cats = sorted({c for item in ITEMS for c in item['categories']} | {DKMF_COMMON_CATEGORY})
	bad_cats: list[tuple[str, str]] = []
	for i in range(0, len(all_cats), 40):
		chunk = [f'Category:{c}' for c in all_cats[i:i + 40]]
		res = commons_site.simple_request(
			action='query',
			titles='|'.join(chunk),
			prop='templates',
			tltemplates='Template:Category redirect',
			tllimit='max',
		).submit()
		for p in res['query']['pages'].values():
			if 'missing' in p:
				bad_cats.append(('MISSING', p['title']))
			elif p.get('templates') or 'redirect' in p:
				bad_cats.append(('REDIR', p['title']))
	if bad_cats:
		raise RuntimeError(f'Invalid categories in Batch 56: {bad_cats}')

	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for pos, item in enumerate(ITEMS, start=1):
		fname = item['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate filename in Batch 56: {fname}')
		seen_filenames.add(fname)

		if not dry_run and fname in done_titles:
			print(f'[{pos}/{total}] Already done: {fname}', flush=True)
			continue

		m = pool_by_idx[item['idx']]
		rec = parse_exhibit_json(dict(m['raw']))
		dec = rights.evaluate_rights(
			rec,
			visual_2d_verified=True,
			current_year=2026,
			**item['rights_kwargs'],
		)
		if not dec.eligible:
			raise RuntimeError(f"Item #{item['idx']} ({fname}) rejected by rights gate: {dec.reason}")

		orig_path = Path(m['file'])
		img_path = (orig_path.parent / 'rotated' / orig_path.name) if item.get('rotated') else orig_path
		if not img_path.exists():
			raise FileNotFoundError(f'Missing image file: {img_path}')
		img_bytes = img_path.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()
		dims_tag = f"{m.get('w')}x{m.get('h')} px" if m.get('w') and m.get('h') else ''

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

		summary = f'Upload public domain pre-1931 postage stamp ({dims_tag}) from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
		print(f'BATCH 56 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
	print(f'BATCH 56 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
