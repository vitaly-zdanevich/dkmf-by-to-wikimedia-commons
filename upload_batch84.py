'''Upload Batch 84 (12 visually verified flat 2D interwar Polish/Belarusian publications, pre-1918 postcards, and final official USSR/BSSR state documents).

Includes:
- Interwar publications (2 items):
  - Kalossie Belarusian literary-scientific journal Book 1 (Vilnia, 1935,
    PL_URAA_1996, linked to Wikidata Category:Kałośsie (1935–1939)).
  - Konrad Drzewiecki (1871-1922) O zyciu i dzielach Adama Mickiewicza 2nd ed.
    title page (Gebethner i Wolff, PD-old-auto-1996).
- Pre-1918 Russian Empire postcards (4 items, all front views only):
  - c. 1910 Polotsk Upper Castle, Basilian Monastery & St. Sophia Cathedral.
  - c. 1910 Gomel Paskevich Family Chapel & Burial Vault (D. Lozinsky edition).
  - 1913 Russian Empire Christmas greeting postcard.
  - 1917 Russian Empire Easter greeting postcard with roses.
- Final photo-free official USSR/BSSR state documents (6 items):
  - 1922 Red Army 1015th Field Military Hospital certificate (PD-RU-exempt +
    PD-US-expired).
  - USSR Ministry of Armed Forces Military ID interior spread (PD-RU-exempt).
  - 1944 Wartime Red Army Book interior spread (PD-RU-exempt).
  - 1944 USSR Ministry of Railways Honored Railwayman badge certificate
    (PD-RU-exempt).
  - 1962 BSSR Minsk Financial College bilingual diploma (PD-BY-exempt).
  - 1966 USSR Military Service Record Card (PD-RU-exempt).

Supports `--dry-run`, SHA-1 deduplication, cached perceptual Commons higher-res
deduplication, incremental receipts in `batch84_receipts.json`, and a post-upload
live Commons audit.
'''

import hashlib
import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from PIL import Image

from commons_dedup import find_commons_higher_res_matches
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
	# --- 1. Interwar publications (2) ---
	{
		'slug': 'chasops-kalosse-knzhka-1-4',
		'meta_src': 'downloads/batch84_pl_books/meta.json',
		'file': 'downloads/batch84_pl_books/01_chasops-kalosse-knzhka-1-4_p2.jpg',
		'file_index': 1,
		'filename': 'Kalossie Belarusian literary-scientific journal Book 1 title page (Vilnia, 1935) - Minsk Regional Museum.jpg',
		'description_en': 'Illustrated title page of the Belarusian literary and scientific periodical "Kalossie" ("Калосьсе", Book 1, 1935), published in Vilnia in the Second Polish Republic (Minsk Regional Local History Museum).',
		'categories': ('Kałośsie (1935–1939)', 'Belarusian-language magazines', 'Magazines of Poland', '1935 in Poland', 'Vilnius in the 1930s'),
		'rights_kwargs': {'published_pre_cutoff': True, 'allow_anonymous_override': True, 'anonymous_published_country': 'PL_URAA_1996'},
		'dedup_queries': ('Калосьсе 1935 кніжка 1',),
		'dedup_categories': ('Kałośsie (1935–1939)',),
	},
	{
		'slug': 'kniga-o-zyciu-i-dzielach-adama-mickiewicza',
		'meta_src': 'downloads/batch84_pl_books/meta.json',
		'file': 'downloads/batch84_pl_books/13_kniga-o-zyciu-i-dzielach-adama_p1.jpg',
		'file_index': 0,
		'filename': 'Konrad Drzewiecki O zyciu i dzielach Adama Mickiewicza 2nd ed. title page (Gebethner i Wolff) - Baranavicy Museum.jpg',
		'description_en': 'Title page of the 2nd revised edition of Konrad Drzewiecki\'s (1871-1922) biography "O zyciu i dzielach Adama Mickiewicza" ("On the Life and Works of Adam Mickiewicz"), published by Gebethner i Wolff (Warsaw, Krakow, Lublin, Lodz, Poznan, Wilno, Zakopane; Baranavicy Local History Museum).',
		'categories': ('Adam Mickiewicz', 'Polish-language books', '1930s books from Poland'),
		'rights_kwargs': {'author_death_years': {'К. Девецкий': 1922}},
		'dedup_queries': ('O zyciu i dzielach Adama Mickiewicza Drzewiecki',),
		'dedup_categories': ('Adam Mickiewicz',),
	},
	# --- 2. Pre-1918 postcards (4) ---
	{
		'slug': 'pashtoka-polock-verhnji-zamok-sofjiskji-sobor-6',
		'meta_src': 'downloads/batch84_postcards/meta.json',
		'file': 'downloads/batch84_postcards/01_pashtoka-polock-verhnji-zamok-_p1.jpg',
		'file_index': 0,
		'filename': 'Polotsk Upper Castle Basilian Monastery and Saint Sophia Cathedral postcard (ca. 1910) - Polotsk Museum.jpg',
		'description_en': 'Pre-1917 Russian Empire postcard inscribed "Polotsk. Verkhniy zamok, Sofiyskiy sobor" showing the Upper Castle, former Basilian Monastery, and Saint Sophia Cathedral in Polotsk, ca. 1910 (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Cathedral of Saint Sophia in Polack', 'Postcards of Polack', '1910 in Belarus'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'BY'},
		'dedup_queries': ('Полоцк Верхний замок Софийский собор открытка',),
		'dedup_categories': ('Postcards of Polack', 'Cathedral of Saint Sophia in Polack'),
	},
	{
		'slug': 'otkritoe-pismo-4',
		'meta_src': 'downloads/batch84_postcards/meta.json',
		'file': 'downloads/batch84_postcards/05_otkritoe-pismo-4_p2.jpg',
		'file_index': 1,
		'filename': 'Paskevich Family Burial Vault Chapel in Gomel D. Lozinsky edition postcard (ca. 1910) - Gomel Palace Museum.jpg',
		'description_en': 'Pre-1917 Russian Empire postcard inscribed "Usypalnitsa knyazya Paskevicha" depicting the Paskevich Family Chapel and Burial Vault in Gomel, published by D. Lozinsky\'s book and stationery shop in Gomel, ca. 1910 (Gomel Palace and Park Ensemble).',
		'categories': ('Chapel-burial-vault of Paskevich family, Gomel', 'Postcards of Gomel', 'Gomel in the 1910s', '1910 in Belarus'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'BY'},
		'dedup_queries': ('Усыпальница князя Паскевича Гомель открытка',),
		'dedup_categories': ('Postcards of Gomel', 'Chapel-burial-vault of Paskevich family, Gomel'),
	},
	{
		'slug': 'kartka-pashtovaja-s-rozhdestvom-hristovim-2',
		'meta_src': 'downloads/batch84_postcards/meta.json',
		'file': 'downloads/batch84_postcards/06_kartka-pashtovaja-s-rozhdestvo_p2.jpg',
		'file_index': 1,
		'filename': 'Russian Empire Christmas greeting postcard S Rozhdestvom Khristovym (1913) - Minsk Museum.jpg',
		'description_en': 'Russian Empire Christmas greeting postcard inscribed "S Rozhdestvom Khristovym!" with winter medallion landscape and fir branches, postmarked 1913 (State Catalog of the Museum Fund of Belarus).',
		'categories': ('Christmas postcards of the Russian Empire', 'Christmas postcards', '1913 postcards'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'RU'},
		'dedup_queries': ('С Рождеством Христовым 1913 открытка',),
		'dedup_categories': ('Christmas postcards of the Russian Empire',),
	},
	{
		'slug': 'kartochka-pochtovaja-hristos-voskrese',
		'meta_src': 'downloads/batch84_postcards/meta.json',
		'file': 'downloads/batch84_postcards/07_kartochka-pochtovaja-hristos-v_p2.jpg',
		'file_index': 1,
		'filename': 'Russian Empire Easter greeting postcard Khristos Voskrese with embossed pink roses (1917) - Belarus Museum.jpg',
		'description_en': 'Pre-revolutionary Russian Empire Easter greeting postcard inscribed "Khristos Voskrese" with embossed pink roses and Easter egg motif (printed in Germany, 1917).',
		'categories': ('Easter postcards of the Russian Empire', 'Easter postcards', '1917 postcards'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'RU'},
		'dedup_queries': ('Христос Воскресе открытка розы 1917',),
		'dedup_categories': ('Easter postcards of the Russian Empire',),
	},
	# --- 3. Final official photo-free USSR/BSSR state documents (6) ---
	{
		'slug': 'null-1-4-1-2',
		'meta_src': 'downloads/batch84_official_docs/meta.json',
		'file': 'downloads/batch84_official_docs/01_null-1-4-1-2_p2.jpg',
		'file_index': 0,
		'filename': 'Official Red Army 1015th Field Military Hospital service certificate for P. Ya. Zakharyk (1922) - Liuban Museum.jpg',
		'description_en': 'Official Red Army service certificate issued by the 1015th Field Combined Hospital to medical assistant P. Ya. Zakharyk in 1922, with official hospital stamp and signatures (Liuban Museum of People\'s Glory).',
		'categories': ('Military documents of the Soviet Union', 'Red Army', '1922 documents'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt'},
		'dedup_queries': ('Удостоверение 1015 полевого госпиталя 1922',),
		'dedup_categories': ('Military documents of the Soviet Union',),
	},
	{
		'slug': 'voenniji-bilet-2',
		'meta_src': 'downloads/batch84_official_docs/meta.json',
		'file': 'downloads/batch84_official_docs/02_voenniji-bilet-2_p3.jpg',
		'file_index': 0,
		'filename': 'USSR Ministry of Armed Forces Military ID interior personal data spread (Series B No. 137774) - Belarus Museum.jpg',
		'description_en': 'Photo-free interior personal-data spread (pp. 2-3, Sections II-IV: general data, education, and birthplace in Polesye Region) of a USSR Ministry of Armed Forces Military ID (Series B No. 137774).',
		'categories': ('Military documents of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Военный билет СССР общие сведения',),
		'dedup_categories': ('Military documents of the Soviet Union',),
	},
	{
		'slug': 'knizhka-krasnoarmejiskaja-2',
		'meta_src': 'downloads/batch84_official_docs/meta.json',
		'file': 'downloads/batch84_official_docs/03_knizhka-krasnoarmejiskaja-2_p1.jpg',
		'file_index': 0,
		'filename': 'Wartime Red Army Book interior spread of A. M. Shevchenko (1944) - Belarus Museum.jpg',
		'description_en': 'Photo-free interior spread (pp. 2-3, Section I: general data) of the wartime Red Army Book ("Krasnoarmeyskaya knizhka") issued to soldier A. M. Shevchenko in 1944.',
		'categories': ('Military documents of the Soviet Union', 'Red Army', '1944 documents', '1944 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Красноармейская книжка 1944 общие сведения',),
		'dedup_categories': ('Military documents of the Soviet Union',),
	},
	{
		'slug': 'udostoverenie-k-znachku-pochetnomu-zheleznodorozhniku-marshina-nikolaja-timofeevicha',
		'meta_src': 'downloads/batch84_official_docs/meta.json',
		'file': 'downloads/batch84_official_docs/04_udostoverenie-k-znachku-pochetnomu-z_p2.jpg',
		'file_index': 0,
		'filename': 'USSR Ministry of Railways Honored Railwayman badge No. 20106 certificate for N. T. Marshin (1944) - Belarus Museum.jpg',
		'description_en': 'Photo-free interior spread of the official USSR Ministry of Railways (MPS) certificate for Honored Railwayman badge No. 20106 awarded to N. T. Marshin (UVVR-12) by Order No. 100 of 6 February 1944.',
		'categories': ('Documents of the Soviet Union', 'Rail transport in the Soviet Union', '1944 documents', '1944 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Почетному железнодорожнику удостоверение 1944',),
		'dedup_categories': ('Documents of the Soviet Union',),
	},
	{
		'slug': 'dokument-lichnyi-dyplom-ab-zakanchenni-minskaga-finansavaga-tekhnikuma',
		'meta_src': 'downloads/batch84_official_docs/meta.json',
		'file': 'downloads/batch84_official_docs/05_dokument-lichnyi-dyplom-ab-zakanchen_p1.jpg',
		'file_index': 0,
		'filename': 'BSSR Minsk Financial College bilingual diploma K No. 715032 for M. T. Zudryk (1962) - Liuban Museum.jpg',
		'description_en': 'Photo-free interior spread of the official bilingual Belarusian-Russian diploma (K No. 715032) of the Minsk Financial College of the Byelorussian SSR awarded to M. T. Zudryk in 1962 (Liuban Museum of People\'s Glory).',
		'categories': ('Documents of the Byelorussian Soviet Socialist Republic', 'Diplomas of the Soviet Union', 'Education in Minsk', '1962 in Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Дыплом Мінскага фінансавага тэхнікума 1962',),
		'dedup_categories': ('Documents of the Byelorussian Soviet Socialist Republic', 'Diplomas of the Soviet Union'),
	},
	{
		'slug': 'uchetno-posluzhnaja-kartochka',
		'meta_src': 'downloads/batch84_official_docs/meta.json',
		'file': 'downloads/batch84_official_docs/06_uchetno-posluzhnaja-kartochka_p1.jpg',
		'file_index': 0,
		'filename': 'USSR Military Service Record Card to Military ID Series NB No. 0657757 (1966) - Belarus Museum.jpg',
		'description_en': 'Photo-free official USSR Military Service Record Card ("Uchetno-posluzhnaya kartochka") accompanying Military ID Series NB No. 0657757 of M. N. Zasinets (1966).',
		'categories': ('Military documents of the Soviet Union', 'Documents of the Soviet Union', '1966 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Учетно-послужная карточка военный билет СССР',),
		'dedup_categories': ('Military documents of the Soviet Union',),
	},
]


def main() -> None:
	'''Validate, deduplicate, upload, and live-audit Batch 84 items.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))

	import pywikibot

	pywikibot.config.usernames['commons']['commons'] = 'Vitaly Zdanevich'
	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	meta_cache: dict[str, dict[str, Any]] = {}
	for src in {it['meta_src'] for it in ITEMS}:
		meta_cache[src] = {m['slug']: m for m in json.loads(Path(src).read_text(encoding='utf-8'))}

	all_cats = sorted({f'Category:{c}' for it in ITEMS for c in it['categories']} | {f'Category:{DKMF_COMMON_CATEGORY}'})
	missing_or_bad: list[str] = []
	for i in range(0, len(all_cats), 40):
		chunk = all_cats[i:i + 40]
		res = commons_site.simple_request(
			action='query',
			titles='|'.join(chunk),
			prop='templates|info',
			tltemplates='Template:Category redirect',
			tllimit='max',
		).submit()
		for p in res.get('query', {}).get('pages', {}).values():
			t = p.get('title', '')
			if 'missing' in p:
				missing_or_bad.append(f'MISSING: {t}')
			elif p.get('templates'):
				missing_or_bad.append(f'SOFT_REDIR: {t}')
			elif 'redirect' in p:
				missing_or_bad.append(f'HARD_REDIR: {t}')
	if missing_or_bad:
		raise RuntimeError('Category validation errors:\n' + '\n'.join(missing_or_bad))

	receipts_path = Path('batch84_receipts.json')
	receipts: list[dict[str, Any]] = (
		json.loads(receipts_path.read_text(encoding='utf-8'))
		if receipts_path.exists() and not dry_run
		else []
	)
	done_slugs = {r['slug'] for r in receipts}
	dedup_cache: dict[str, Any] = {}
	seen_filenames: set[str] = set()
	total = len(ITEMS)

	for pos, item in enumerate(ITEMS, 1):
		slug = item['slug']
		fname = item['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate target filename: {fname}')
		seen_filenames.add(fname)
		if len(fname.encode('utf-8')) > 235:
			raise ValueError(f'Filename too long: {fname}')

		m = meta_cache[item['meta_src']][slug]
		rec = parse_exhibit_json(dict(m['raw']))

		if not dry_run and slug in done_slugs:
			print(f'[{pos}/{total}] SKIP already processed {slug}', flush=True)
			continue

		dec = rights.evaluate_rights(
			rec,
			visual_2d_verified=True,
			current_year=2026,
			**item['rights_kwargs'],
		)
		if not dec.eligible:
			raise RuntimeError(f'Rights blocked {slug}: {dec.reason}')

		fpath = Path(item['file'])
		if not fpath.exists():
			raise FileNotFoundError(f'Missing image file for {slug}: {fpath}')
		img_bytes = fpath.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()
		with Image.open(fpath) as im:
			img_w, img_h = im.size
		dims_tag = f'{img_w}x{img_h} px'

		if 'image_url' in m:
			img_url = m['image_url']
		else:
			file_idx = int(item.get('file_index', 0))
			all_files = m.get('all_files', [])
			img_url = all_files[file_idx]['url'] if file_idx < len(all_files) else (rec.image_urls[0] if rec.image_urls else '')

		wt = build_commons_wikitext(
			rec,
			dec,
			description_en=item['description_en'],
			categories=item['categories'],
			use_artwork_template=False,
			image_url=img_url,
		)
		if f'[[Category:{DKMF_COMMON_CATEGORY}]]' not in wt:
			raise RuntimeError(f'Missing shared category for {slug}')

		if dry_run:
			tag = dec.license_wikitext.replace('\n', ' + ')
			print(f'[{pos}/{total}] DRY-RUN OK: ({dims_tag}) {fname} | {tag}', flush=True)
			continue

		if item.get('dedup_queries') or item.get('dedup_categories'):
			matches = find_commons_higher_res_matches(
				commons_site,
				fpath,
				search_queries=item.get('dedup_queries', ()),
				categories=item.get('dedup_categories', ()),
				max_hamming=10,
				cache=dedup_cache,
			)
			if matches:
				top = matches[0]
				print(
					f'[{pos}/{total}] SKIP higher/equal-res exists {slug}: '
					f'{top["title"]} ({top["width"]}x{top["height"]}, d={top["hamming"]})',
					flush=True,
				)
				receipts.append({
					'slug': slug,
					'status': 'commons_higher_res_exists',
					'existing_title': top['title'],
					'existing_width': top['width'],
					'existing_height': top['height'],
					'hamming': top['hamming'],
					'local_width': img_w,
					'local_height': img_h,
					'source_url': rec.detail_url,
				})
				receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
				continue

		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{pos}/{total}] SKIP dup SHA-1 {slug}: {dups}', flush=True)
			receipts.append({
				'slug': slug,
				'status': 'duplicate_sha1',
				'existing': dups,
				'sha1': sha1_hex,
				'source_url': rec.detail_url,
			})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			continue

		summary = f'Upload public domain 2D museum artifact ({dims_tag}) from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
		result = upload_to_commons(
			local_path=fpath,
			target_filename=fname,
			wikitext=wt,
			summary=summary,
		)
		if result['sha1'].lower() != sha1_hex.lower() or result['size'] != len(img_bytes):
			raise RuntimeError(f'Post-upload verification mismatch for {slug}: {result}')

		receipts.append({
			'slug': slug,
			'status': 'uploaded',
			'commons_title': result['title'],
			'commons_url': result['url'],
			'sha1': sha1_hex,
			'bytes': len(img_bytes),
			'width': img_w,
			'height': img_h,
			'license': dec.license_wikitext,
			'source_url': rec.detail_url,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{pos}/{total}] UPLOADED {result["title"]} ({dims_tag})', flush=True)
		time.sleep(0.5)

	if dry_run:
		print(f'BATCH 84 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
	print(f'BATCH 84 LIVE AUDIT: uploaded={len(uploaded_titles)}/{total} warnings={len(bad)} redlinks={len(redlinks)}', flush=True)
	if bad or redlinks:
		print('BAD:', bad, 'REDLINKS:', redlinks, flush=True)
		sys.exit(1)


if __name__ == '__main__':
	main()
