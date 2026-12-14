'''Upload Batch 53 (22 visually verified regional paintings, flat icons, Hrodna tobacco labels, archival documents, and pre-1906 photographs from dkmf.by).

Covers:
- 4 frame-cropped regional masterpieces: 1616 Portrait of Chancellor Lew Sapieha (NHM),
  Portrait of Josephus Prozor d. 1766 Slonim (NHM), 1620 Icon of Mother of God Hodegetria
  (Hrodna), and 1842 Saint Barbara by Karol Antoni Falecki (Hrodna).
- 5 flat 2D painted regional Orthodox icons (1800-1901, Lyuban & Karelichy museums, no oklad).
- 4 pre-1918 flat printed labels & booklets: two J. L. Szereszewski Hrodna Tobacco Factory
  labels (1910, 700px), Marchevsky "Ukrainets" cigarette-paper booklet cover (1917), and
  1897 Moscow St. Barbara booklet title page.
- 5 official state documents: Zair Azgur WWII Red Army leave certificate, People's Artist
  of the BSSR certificate cover (Zair Azgur Museum), Piatrus Brouka 1978 Honored Worker of
  Science of the BSSR certificate, Imperial Russian Dzikushki parish clergy register, and
  1938 Polish primary school graduation certificate (Lida Museum).
- 4 pre-1906 photographs and photo postcards (1897, 1899, 1900, 1905).

Supports `--dry-run`, SHA-1 deduplication, incremental receipts in
`batch53_receipts.json`, and a post-upload live Commons audit.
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
	# --- 1. Frame-Cropped Regional Paintings & Icons (4, batch55_zhivopis_rem) ---
	{
		'pool': 'batch55_zhivopis_rem',
		'idx': 64,
		'crop': True,
		'artwork': True,
		'filename': 'Portrait of Grand Chancellor Lew Sapieha aged 60 (1616) - National Historical Museum of Belarus.jpg',
		'description_en': '1616 Sarmatian portrait of Grand Chancellor of the Grand Duchy of Lithuania Lew Sapieha ("LEO SAPIEHA CANCELL. M.D. LIT. ... AETATIS SUAE 60 ANNO DNI 1616") with Lis coat of arms, frame cropped (National Historical Museum of Belarus).',
		'categories': ('Lew Sapieha', 'Portraits of men'),
		'rights_kwargs': {},
	},
	{
		'pool': 'batch55_zhivopis_rem',
		'idx': 65,
		'crop': True,
		'artwork': True,
		'filename': 'Portrait of Josephus Prozor obiit Slonim 1766 (19th century) - National Historical Museum of Belarus.jpg',
		'description_en': '19th-century oil portrait inscribed "M.A.P.P.G. Josephus PROZOR obijt Slonim. An: 1766", frame cropped (National Historical Museum of Belarus).',
		'categories': ('Portraits of men', 'Slonim'),
		'rights_kwargs': {},
	},
	{
		'pool': 'batch55_zhivopis_rem',
		'idx': 68,
		'crop': True,
		'artwork': True,
		'filename': 'Icon of the Mother of God Hodegetria (1620) - Hrodna Museum of History of Religion.jpg',
		'description_en': '1620 Belarusian icon of the Mother of God Hodegetria ("Маці Божая Адзігітрыя"), frame cropped (Hrodna State Museum of the History of Religion).',
		'categories': ('Icons of Belarus',),
		'rights_kwargs': {},
	},
	{
		'pool': 'batch55_zhivopis_rem',
		'idx': 69,
		'crop': True,
		'artwork': True,
		'filename': 'Karol Antoni Falecki - Saint Barbara oil painting (1842) - Hrodna Museum of History of Religion.jpg',
		'description_en': '1842 oil-on-canvas painting of Saint Barbara by Karol Antoni Fałecki, frame cropped (Hrodna State Museum of the History of Religion).',
		'categories': ('Saint Barbara in art', 'Icons of Belarus'),
		'rights_kwargs': {'allow_anonymous_override': True},
	},

	# --- 2. Flat Painted Regional Icons (5, batch55_zhivopis_rem) ---
	{
		'pool': 'batch55_zhivopis_rem',
		'idx': 7,
		'artwork': True,
		'filename': 'Icon of the Mother of God Joy of All Who Sorrow (19th century) - Lyuban Museum.jpg',
		'description_en': '19th-century flat painted Orthodox icon of the Mother of God "Joy of All Who Sorrow" (Lyuban Museum of People\'s Glory).',
		'categories': ('Icons of Belarus',),
		'rights_kwargs': {},
	},
	{
		'pool': 'batch55_zhivopis_rem',
		'idx': 11,
		'artwork': True,
		'filename': 'Icon of the Resurrection and Descent into Hades with Twelve Great Feasts (1901) - Lyuban Museum.jpg',
		'description_en': '1901 flat painted Orthodox icon of the Resurrection and Descent into Hades surrounded by Twelve Great Feasts border scenes (Lyuban Museum of People\'s Glory).',
		'categories': ('Icons of Belarus',),
		'rights_kwargs': {},
	},
	{
		'pool': 'batch55_zhivopis_rem',
		'idx': 12,
		'artwork': True,
		'filename': 'Icon of the Mother of God Unexpected Joy (1820) - Lyuban Museum.jpg',
		'description_en': '1820 flat painted Orthodox icon of the Mother of God "Unexpected Joy" ("Богоматерь Нечаянная Радость", Lyuban Museum of People\'s Glory).',
		'categories': ('Icons of Belarus',),
		'rights_kwargs': {},
	},
	{
		'pool': 'batch55_zhivopis_rem',
		'idx': 14,
		'artwork': True,
		'filename': 'Icon of the Mother of God of Smolensk (1800) - Karelichy Museum.jpg',
		'description_en': '1800 flat painted Orthodox icon of the Mother of God of Smolensk (Karelichy District Local Lore Museum).',
		'categories': ('Icons of Belarus',),
		'rights_kwargs': {},
	},
	{
		'pool': 'batch55_zhivopis_rem',
		'idx': 39,
		'artwork': True,
		'filename': 'Icon of Our Lady of Kazan (1900) - Karelichy Museum.jpg',
		'description_en': '1900 flat painted Orthodox icon of Our Lady of Kazan (Karelichy District Local Lore Museum).',
		'categories': ('Icons of Belarus',),
		'rights_kwargs': {},
	},

	# --- 3. Hrodna Tobacco Labels & Pre-1918 Flat Prints (4, batch54_flat_prints) ---
	{
		'pool': 'batch54_flat_prints',
		'idx': 6,
		'artwork': False,
		'filename': 'J. L. Szereszewski Tobacco Factory in Hrodna Papierosy Mocne Arystokratyczne label (1910) - Hrodna Museum.jpg',
		'description_en': '1910 printed packaging label for "Papierosy Mocne Arystokratyczne" manufactured by the J. L. Szereszewski Tobacco Factory in Hrodna (Hrodna State Historical and Archaeological Museum).',
		'categories': ('Tobacco labels', 'Hrodna'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'pool': 'batch54_flat_prints',
		'idx': 7,
		'artwork': False,
		'filename': 'J. L. Szereszewski Tobacco Factory in Hrodna Rozkosz cigarette label (1910) - Hrodna Museum.jpg',
		'description_en': '1910 bilingual chromolithographed cigarette packaging label "Роскошь / Rozkosz" from the I. L. Szereszewski Tobacco Factory in Hrodna (Hrodna State Historical and Archaeological Museum).',
		'categories': ('Tobacco labels', 'Hrodna'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'pool': 'batch54_flat_prints',
		'idx': 3,
		'artwork': False,
		'filename': 'Marchevsky cigarette paper booklet cover Ukrainets chromolithograph (pre-1917) - Pruzhany Palatsyk Museum.jpg',
		'description_en': 'Pre-1917 chromolithographed cigarette-paper booklet cover "Украинец" from the B. Marchevsky factory (Pruzhany Palatsyk Museum-Estate).',
		'categories': ('Tobacco labels',),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'pool': 'batch54_flat_prints',
		'idx': 4,
		'artwork': False,
		'filename': 'Life and Passion of Great Martyr Saint Barbara booklet title page (Moscow, 1897) - Kruhlaye Museum.jpg',
		'description_en': '1897 Moscow printed booklet title page "Житіе и страданіе Святыя Великомученицы Варвары" (Kruhlaye District Historical and Local Lore Museum).',
		'categories': ('Documents of the Russian Empire',),
		'rights_kwargs': {},
	},

	# --- 4. Official State Documents & Archival Registers (5, batch53_docs_art) ---
	{
		'pool': 'batch53_docs_art',
		'idx': 6,
		'artwork': False,
		'filename': 'Red Army official WWII leave certificate for sculptor Zair Azgur (1941-1945) - Zair Azgur Museum.jpg',
		'description_en': 'Official WWII Red Army leave certificate ("Удостоверение") issued to Belarusian sculptor Zair Azgur (Zair Azgur Memorial Studio Museum).',
		'categories': ('Red Army documents', 'Zair Azgur', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch53_docs_art',
		'idx': 7,
		'artwork': False,
		'filename': 'Peoples Artist of the BSSR official certificate cover of Zair Azgur - Zair Azgur Museum.jpg',
		'description_en': 'Official Belarusian-language certificate cover of the honorary title "People\'s Artist of the BSSR" ("Пасведчанне Народнага мастака БССР") belonging to sculptor Zair Azgur (Zair Azgur Memorial Studio Museum).',
		'categories': ('Award certificates of the Soviet Union', 'Zair Azgur', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch53_docs_art',
		'idx': 9,
		'artwork': False,
		'filename': 'Honored Worker of Science of the BSSR official certificate for Piatrus Brouka (1978) - Piatrus Brouka Museum.jpg',
		'description_en': 'Official 1978 bilingual certificate No. 306 of the Presidium of the Supreme Soviet of the BSSR conferring the honorary title "Honored Worker of Science of the BSSR" on poet Piatrus Brouka (Piatrus Brouka Literary Museum).',
		'categories': ('Award certificates of the Soviet Union', 'Piatruś Broŭka', 'Documents of Belarus', 'Belarusian literature'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch53_docs_art',
		'idx': 12,
		'artwork': False,
		'filename': 'Imperial Russian clergy register of Dzikushki Orthodox Church Lida Uyezd - Lida Museum.jpg',
		'description_en': 'Official Imperial Russian church register ("Ведомость о церкви, состоящей в Лидском уезде Виленской епархии в с. Дикушках") (Lida Historical and Art Museum).',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus', 'Lida'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch53_docs_art',
		'idx': 14,
		'artwork': False,
		'filename': 'Interwar Polish primary school graduation certificate Swiadectwo Lida Powiat (1938) - Lida Museum.jpg',
		'description_en': 'Official 1938 interwar Polish primary school graduation certificate ("Świadectwo ukończenia szkoły powszechnej") with state eagle emblem, Lida County (Lida Historical and Art Museum).',
		'categories': ('Documents of Poland', 'Documents of Belarus', 'Lida'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996', 'force_year': 1938},
	},

	# --- 5. Pre-1906 Photographs & Postcards (4, batch53_docs_art) ---
	{
		'pool': 'batch53_docs_art',
		'idx': 20,
		'artwork': False,
		'filename': 'Nizhny Novgorod Gorodetskaya studio memorial cabinet photograph (1897) - Maksim Bahdanovich Museum.jpg',
		'description_en': '1897 cabinet photograph printed by Gorodetskaya photo studio in Nizhny Novgorod (Maksim Bahdanovich Literary Museum).',
		'categories': ('19th-century portrait photographs',),
		'rights_kwargs': {'allow_anonymous_override': True},
	},
	{
		'pool': 'batch53_docs_art',
		'idx': 21,
		'artwork': False,
		'filename': 'Zhelaber Walking on Water pre-1906 photo postcard (1905) - Baranavichy Museum.jpg',
		'description_en': '1905 Russian Empire photo postcard "Желаберъ. Хожденіе по водамъ" (Baranavichy Local Lore Museum).',
		'categories': ('Postcards of Russia',),
		'rights_kwargs': {},
	},
	{
		'pool': 'batch53_docs_art',
		'idx': 23,
		'artwork': False,
		'filename': 'Family portrait photograph couple with infant (1899) - Ivyanets Museum.jpg',
		'description_en': '1899 historical studio portrait photograph of a couple holding an infant (Ivyanets Museum of Traditional Culture).',
		'categories': ('19th-century portrait photographs',),
		'rights_kwargs': {},
	},
	{
		'pool': 'batch53_docs_art',
		'idx': 24,
		'artwork': False,
		'filename': 'Wedding portrait photograph bride and groom (1900) - Ivyanets Museum.jpg',
		'description_en': 'High-resolution (1080x713) 1900 historical wedding portrait photograph of a bride and groom (Ivyanets Museum of Traditional Culture).',
		'categories': ('20th-century portrait photographs',),
		'rights_kwargs': {},
	},
]


def main() -> None:
	'''Dry-run or execute live uploads for Batch 53 with Commons verification.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		commons_site.login()

	pools: dict[str, dict[int, dict[str, Any]]] = {}
	for pool_name in ('batch55_zhivopis_rem', 'batch54_flat_prints', 'batch53_docs_art'):
		pools[pool_name] = {
			m['idx']: m
			for m in json.loads(Path(f'downloads/{pool_name}/candidates_meta.json').read_text(encoding='utf-8'))
		}

	receipts_path = Path('batch53_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists() and not dry_run:
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_titles = {
		r['commons_title'].removeprefix('File:')
		for r in receipts
		if r.get('status') == 'uploaded' and r.get('commons_title')
	}

	all_cats = sorted({f'Category:{c}' for item in ITEMS for c in item['categories']} | {f'Category:{DKMF_COMMON_CATEGORY}'})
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
		raise RuntimeError(f'Invalid categories in Batch 53: {bad_cats}')

	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for pos, item in enumerate(ITEMS, start=1):
		fname = item['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate filename in Batch 53: {fname}')
		seen_filenames.add(fname)

		if not dry_run and fname in done_titles:
			print(f'[{pos}/{total}] Already done: {fname}', flush=True)
			continue

		m = pools[item['pool']][item['idx']]
		raw_copy = dict(m['raw'])
		rkwargs = dict(item['rights_kwargs'])
		force_year = rkwargs.pop('force_year', None)
		if force_year is not None and not raw_copy.get('CreatingTimes'):
			raw_copy['CreatingTimes'] = [{'StartYear': force_year, 'EndYear': force_year, 'IsSupposably': False, 'PeriodString': f'{force_year} г.'}]
		rec = parse_exhibit_json(raw_copy)
		dec = rights.evaluate_rights(
			rec,
			visual_2d_verified=True,
			current_year=2026,
			**rkwargs,
		)
		if not dec.eligible:
			raise RuntimeError(f"Item #{item['idx']} ({fname}) rejected by rights gate: {dec.reason}")

		orig_path = Path(m['file'])
		img_path = (orig_path.parent / 'cropped' / orig_path.name) if item.get('crop') else orig_path
		if not img_path.exists():
			raise FileNotFoundError(f'Missing image file: {img_path}')
		img_bytes = img_path.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()

		wt = build_commons_wikitext(
			rec,
			dec,
			description_en=item['description_en'],
			categories=item['categories'],
			use_artwork_template=bool(item.get('artwork')),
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

		summary = f'Upload public domain 2D artwork/label/document/photo from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
		print(f'BATCH 53 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
	print(f'BATCH 53 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
