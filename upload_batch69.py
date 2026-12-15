'''Upload Batch 69 (15 visually verified interwar historical photographs 1918-1939 from dkmf.by).

Covers:
- 7 pre-1931 BSSR / USSR institutional & labor photographs (PD-US-expired + PD-Belarus / PD-Russia-expired):
  - 1918 Maladziečna locomotive depot workers beside steam engine
  - 1920 2nd Babrujsk County Congress of the Komsomol of Belarus
  - 1921 Yakub Kolas among participants of the 2nd Belarusian Teachers' Courses in Słuck
  - 1922 3rd Graduating Class of Čačersk Zootechnical College (2408x1547)
  - 1925 Workers of the Dobruš Paper Mill holding a large iron gear wheel (1080x810)
  - 1929 Delegates of the 7th Słuck County Congress of Soviets beneath Belarusian banner (1600x994)
  - 1930 5th Graduating Class of the Regimental School of the 88th Cavalry Regiment (1024x708)
- 8 interwar Second Polish Republic commercial/institutional photographs (PD-Poland, no copyright notice):
  - 1929 Catholic funeral/liturgical ceremony beside PKP boxcar No. 134 605 in Hrodna by Dominik Aneryk (1920x1353)
  - 1929 Polish Border Protection Corps (KOP) soldiers outside timber barracks & watchtower near Ivianiec (832x528)
  - 1934 Doctors and nurses of a Wilno hospital embossed "Fot. Zamsztejgman" (1024x712)
  - Four interwar Zeĺva / Vaŭkavysk Baptist congregation photographs (800-1924 px, incl. bilingual Russian/Polish chapel banners & 18 June 1933 Wołkowysk print)
  - 1939 Female teachers and schoolgirls in Viliejka County by L. Bezprozwany (925x1141)

Supports `--dry-run`, SHA-1 deduplication, cached perceptual Commons higher-res
deduplication, incremental receipts in `batch69_receipts.json`, and a post-upload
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
	# --- 1. Pre-1931 BSSR / USSR Institutional & Labor Photographs (7) ---
	{
		'idx': 1,
		'filename': 'Maladziecna locomotive depot workers beside steam engine (1918) - Minsk Regional Museum.jpg',
		'description_en': 'Group photograph of railway workers of the Maladziečna (Molodechno) locomotive depot standing beside a steam engine in 1918 (Minsk Regional Museum of Local Lore).',
		'categories': ('History of Maladziečna', 'Maladziečna', '1918 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Молодечненского паровозного депо 1918',),
		'dedup_categories': ('History of Maladziečna',),
	},
	{
		'idx': 4,
		'filename': 'Second Babrujsk County Congress of the Komsomol of Belarus (1920) - Babrujsk Museum.jpg',
		'description_en': 'Group photograph of delegates to the 2nd Babrujsk County Congress of the Communist Youth League (KSM) of Belarus in 1920 (Babrujsk Regional Museum of Local Lore).',
		'categories': ('History of Babrujsk', 'Babrujsk', '1920 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Бобруйский уездный съезд 1920',),
		'dedup_categories': ('History of Babrujsk',),
	},
	{
		'idx': 5,
		'filename': 'Yakub Kolas with participants of the 2nd Belarusian Teachers Courses in Sluck (1921) - Yakub Kolas Museum.jpg',
		'description_en': 'Group photograph showing Belarusian writer Yakub Kolas (1882-1956) among participants of the 2nd Belarusian Teachers\' Courses in Słuck on 15 July 1921 (Yakub Kolas State Literary Memorial Museum).',
		'categories': ('Yakub Kolas', 'History of Sluck', 'Sluck', '1921 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Якуб Колас Слуцк 1921', 'Yakub Kolas Sluck 1921'),
		'dedup_categories': ('Yakub Kolas', 'History of Sluck'),
	},
	{
		'idx': 6,
		'filename': 'Cacersk Zootechnical College 3rd graduating class and faculty (1922) - Cacersk Museum.jpg',
		'description_en': 'Group photograph inscribed "(3) Выпуск 1922 г." showing graduates and faculty of the Čačersk Zootechnical College (Chechersk, Byelorussian SSR) in 1922 (Čačersk Historical and Ethnographic Museum).',
		'categories': ('History of Čačersk', 'Čačersk', 'Schools in Belarus', '1922 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Чечерского Зоотехникума 1922',),
		'dedup_categories': ('History of Čačersk', 'Čačersk'),
	},
	{
		'idx': 8,
		'filename': 'Dobrus Paper Mill workers posing with iron gear wheel (1925) - Dobrus Museum.jpg',
		'description_en': 'Group photograph of male and female factory workers of the Dobruš Paper Mill ("Добрушская бумажная фабрика") posing with a large cast-iron gear wheel in 1925 (Dobruš Regional Museum of Local Lore).',
		'categories': ('History of Dobruš', 'Dobruš', 'Industry in Belarus', '1925 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Добрушской бумажной фабрики 1925',),
		'dedup_categories': ('History of Dobruš', 'Dobruš'),
	},
	{
		'idx': 11,
		'filename': 'Delegates of the 7th Sluck County Congress of Soviets beneath Belarusian banner (1920s) - Sluck Museum.jpg',
		'description_en': 'Group photograph of delegates to the 7th Słuck County Congress of Soviets (with M. F. Laŭrynovič) on the colonnaded steps of the museum building in Słuck beneath a Belarusian-language banner reading "Шчыры прывет дэлегатам VII Павятовага Зьезду Саветаў ад працоўных м. Слуцку!" (1920s; Słuck Regional Museum of Local Lore).',
		'categories': ('History of Sluck', 'Sluck', '1929 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Слуцк делегаты съезда Советов',),
		'dedup_categories': ('History of Sluck', 'Sluck'),
	},
	{
		'idx': 13,
		'filename': '88th Cavalry Regiment Regimental School 5th graduating class (1930) - Viliejka Museum.jpg',
		'description_en': 'Group photograph inscribed "5-ый выпуск Полк. Школы 88-го Кав. Полка 1930 г." showing graduates and officers of the Regimental School of the Red Army 88th Cavalry Regiment (including Aleksei Petrovich Suslov) in 1930 (Viliejka Regional Museum of Local Lore).',
		'categories': ('Cavalry of the Soviet Union', 'Red Army'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('88-го Кавалерийского полка 1930',),
		'dedup_categories': ('Cavalry of the Soviet Union',),
	},

	# --- 2. Interwar Second Polish Republic Commercial & Institutional Photographs (8, PD-Poland) ---
	{
		'idx': 9,
		'filename': 'Catholic liturgical ceremony beside PKP railway wagon in Hrodna by Dominik Aneryk (1929) - Hrodna Museum of History of Religion.jpg',
		'description_en': 'Photograph of a solemn Catholic liturgical ceremony with clergy, military honor guard, banners, wreaths, and crowd gathered around Polish State Railways (P.K.P. 134 605) boxcar in Hrodna (Second Polish Republic, 1929), mounted on studio passe-partout stamped "Zakład Fotograficzny DOMINIKA ANERYKA, Grodno, ul. Skarbowa Nr. 10" without copyright notice (Hrodna State Museum of the History of Religion).',
		'categories': ('History of Hrodna', 'Hrodna', 'Polskie Koleje Państwowe', 'Rail transport in Poland', 'Catholicism in Belarus', '1929 in Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Dominika Aneryka Grodno PKP', 'Богослужение возле поезда Гродно'),
		'dedup_categories': ('History of Hrodna',),
	},
	{
		'idx': 10,
		'filename': 'Polish Border Protection Corps (KOP) soldiers outside wooden barracks near Ivianiec (1929) - Ivianiec Museum of Traditional Culture.jpg',
		'description_en': 'Interwar Polish group photograph showing uniformed Border Protection Corps (Korpus Ochrony Pogranicza) soldiers standing with rifles in snow outside a timber barracks with observation watchtower ("Koszary") in the Ivianiec area (Second Polish Republic, 1929), published without copyright notice (Ivianiec Museum of Traditional Culture).',
		'categories': ('Border Protection Corps', 'History of Ivianiec', 'Ivianiec', '1929 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Korpus Ochrony Pogranicza Iwieniec', 'Кошары Ивенец 1929'),
		'dedup_categories': ('Border Protection Corps', 'History of Ivianiec'),
	},
	{
		'idx': 15,
		'filename': 'Medical staff of a Vilnius hospital by Lazarz Zamsztejgman (1934) - Viliejka Museum.jpg',
		'description_en': 'Interwar Polish postcard-format photograph of doctors and nurses of a Vilnius hospital in 1934, bearing the blind studio stamp "Fot. Zamsztejgman" (Łazarz Zamsztejgman, Wilno) without copyright notice (Viliejka Regional Museum of Local Lore).',
		'categories': ('Hospitals in Vilnius', 'History of Vilnius', 'History of medicine in Poland', 'Medicine in Lithuania', '1934 in Vilnius'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Zamsztejgman Wilno szpital', 'Медицинский персонал виленской больницы'),
		'dedup_categories': ('Hospitals in Vilnius',),
	},
	{
		'idx': 16,
		'filename': 'Zelva Baptist congregation outdoor group gathering (1930s) - Hrodna Museum of History of Religion.jpg',
		'description_en': 'Interwar Polish postcard-format photograph of members and children of the Zeĺva Baptist congregation gathered outdoors in Western Belarus (Second Polish Republic, 1930s), published without copyright notice (Hrodna State Museum of the History of Religion).',
		'categories': ('Baptist Christianity in Belarus', 'Baptists', 'Protestantism in Belarus', 'Protestantism in Poland', 'Zeĺva', '1939 in Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Зельвенская община баптистов', 'Zelva Baptists 1930s'),
		'dedup_categories': ('Baptist Christianity in Belarus', 'Zeĺva'),
	},
	{
		'idx': 17,
		'filename': 'Zelva Baptist congregation inside chapel with bilingual Russian and Polish scripture banners (1930s) - Hrodna Museum of History of Religion.jpg',
		'description_en': 'Interwar Polish postcard-format photograph of the Zeĺva Baptist congregation inside their prayer hall beneath bilingual Russian ("Я свет миру") and Polish ("Jeden Pan, jedna wiara, jeden chrzest, Ef. 4:5") scripture banners in Western Belarus (Second Polish Republic, 1930s), published without copyright notice (Hrodna State Museum of the History of Religion).',
		'categories': ('Baptist Christianity in Belarus', 'Baptists', 'Protestantism in Belarus', 'Protestantism in Poland', 'Zeĺva', '1939 in Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Зельвенская община баптистов Я свет миру',),
		'dedup_categories': ('Baptist Christianity in Belarus', 'Zeĺva'),
	},
	{
		'idx': 18,
		'filename': 'Zelva Baptist congregation assembly outside timber prayer house (1930s) - Hrodna Museum of History of Religion.jpg',
		'description_en': 'Interwar Polish postcard-format photograph showing a large assembly of the Zeĺva Baptist congregation gathered outside a wooden prayer house in Western Belarus (Second Polish Republic, 1930s), published without copyright notice (Hrodna State Museum of the History of Religion).',
		'categories': ('Baptist Christianity in Belarus', 'Baptists', 'Protestantism in Belarus', 'Protestantism in Poland', 'Zeĺva', '1939 in Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Зельвенская община баптистов дом молитвы',),
		'dedup_categories': ('Baptist Christianity in Belarus', 'Zeĺva'),
	},
	{
		'idx': 19,
		'filename': 'Zelva and Vaukavysk Baptist congregation group in pine woods (18 June 1933) - Hrodna Museum of History of Religion.jpg',
		'description_en': 'Interwar Polish real-photo postcard inscribed "Wołkowysk 18/6 33" showing members of the Zeĺva / Vaŭkavysk Baptist congregation seated in a pine forest (Second Polish Republic, 18 June 1933), published without copyright notice (Hrodna State Museum of the History of Religion).',
		'categories': ('Baptist Christianity in Belarus', 'Baptists', 'Protestantism in Belarus', 'Protestantism in Poland', 'Zeĺva', 'Vaŭkavysk'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Wolkowysk 1933 baptists', 'Зельва баптисты Волковыск 1933'),
		'dedup_categories': ('Baptist Christianity in Belarus', 'Vaŭkavysk'),
	},
	{
		'idx': 20,
		'filename': 'Teachers and schoolgirls in Viliejka County by L. Bezprozwany (1930s) - Viliejka Museum.jpg',
		'description_en': 'Interwar Polish group photograph of female teachers and schoolgirls in Viliejka County (Second Polish Republic, 1930s), photographed by L. Bezprozwany without copyright notice (Viliejka Regional Museum of Local Lore).',
		'categories': ('Viliejka District', 'Schools in Belarus', 'Schools in Poland', '1939 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Bezprozwany Wilejka', 'Преподаватели с ученицами Вилейка'),
		'dedup_categories': ('Viliejka District',),
	},
]


def main() -> None:
	'''Run Batch 69 validation, cached higher-res Commons dedup, upload, and live audit.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	meta_path = Path('downloads/batch69_interwar_photos/candidates_meta.json')
	pool = {m['idx']: m for m in json.loads(meta_path.read_text(encoding='utf-8'))}

	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	# Pre-verify every target category exists and is not a redirect on Commons.
	all_cats = sorted({c for item in ITEMS for c in item['categories']} | {DKMF_COMMON_CATEGORY})
	missing_cats: list[str] = []
	redir_cats: list[str] = []
	for cat_name in all_cats:
		cat_page = pywikibot.Category(commons_site, f'Category:{cat_name}')
		if not cat_page.exists():
			missing_cats.append(cat_name)
		else:
			txt_low = cat_page.text.lower()
			if cat_page.isCategoryRedirect() or '{{catredir' in txt_low or '{{category redirect' in txt_low:
				redir_cats.append(cat_name)
	if missing_cats or redir_cats:
		raise RuntimeError(f'Category check failed: missing={missing_cats}, redir={redir_cats}')

	receipts_path = Path('batch69_receipts.json')
	receipts: list[dict[str, Any]] = (
		json.loads(receipts_path.read_text(encoding='utf-8')) if receipts_path.exists() else []
	)
	done_idxs = {
		r.get('idx')
		for r in receipts
		if r.get('status') in ('uploaded', 'duplicate_sha1', 'commons_higher_res_exists')
	}

	dedup_cache: dict[str, Any] = {}
	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for pos, item in enumerate(ITEMS, 1):
		fname = item['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate target filename in ITEMS: {fname}')
		seen_filenames.add(fname)

		if not dry_run and item['idx'] in done_idxs:
			print(f'[{pos}/{total}] Already done: #{item["idx"]} {fname}', flush=True)
			continue

		m = pool[item['idx']]
		raw_copy = dict(m['raw'])
		rkwargs = dict(item['rights_kwargs'])
		rec = parse_exhibit_json(raw_copy)
		dec = rights.evaluate_rights(
			rec,
			visual_2d_verified=True,
			current_year=2026,
			**rkwargs,
		)
		if not dec.eligible:
			raise RuntimeError(f'Item #{item["idx"]} ({fname}) rejected by rights gate: {dec.reason}')

		img_path = Path(m['file'])
		if not img_path.exists():
			raise FileNotFoundError(f'Missing image file: {img_path}')
		img_bytes = img_path.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()
		with Image.open(img_path) as im:
			img_w, img_h = im.size
		dims_tag = f'{img_w}x{img_h} px'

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
			print(f'[{pos}/{total}] DRY-RUN OK: #{item["idx"]} ({dims_tag}) {fname} | {tag}', flush=True)
			continue

		if item.get('dedup_queries') or item.get('dedup_categories'):
			matches = find_commons_higher_res_matches(
				commons_site,
				img_path,
				search_queries=item.get('dedup_queries', ()),
				categories=item.get('dedup_categories', ()),
				max_hamming=10,
				cache=dedup_cache,
			)
			if matches:
				top = matches[0]
				print(
					f'[{pos}/{total}] SKIP higher/equal-res exists #{item["idx"]}: '
					f'{top["title"]} ({top["width"]}x{top["height"]}, d={top["hamming"]})',
					flush=True,
				)
				receipts.append({
					'slug': rec.slug,
					'idx': item['idx'],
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

		summary = f'Upload public domain 2D historical photograph ({dims_tag}) from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
			'width': img_w,
			'height': img_h,
			'license': dec.license_wikitext,
			'source_url': rec.detail_url,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{pos}/{total}] UPLOADED {result["title"]}', flush=True)
		time.sleep(0.5)

	if dry_run:
		print(f'BATCH 69 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
	print(
		f'BATCH 69 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, '
		f'redlinks={len(redlinks)} {redlinks}, '
		f'dedup_cache=(cats={len(dedup_cache.get("categories", {}))}, '
		f'info={len(dedup_cache.get("imageinfo", {}))}, '
		f'hashes={len(dedup_cache.get("dhashes", {}))})',
		flush=True,
	)


if __name__ == '__main__':
	main()
