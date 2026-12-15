'''Upload Batch 79 (18 visually verified interwar Second Polish Republic photographs from Viliejka, Wilno, Kuraniec, Liubca & Ivianiec, 1920-1939, PD-Poland, from dkmf.by).

All 18 items come from the Vileyka Local History Museum and Ivianiec Museum of
Traditional Culture on dkmf.by, visually verified on contact sheets (and full-
resolution checks on #05, #14, #23) as crisp flat 2D scans of interwar Polish
photographs published without copyright notice (Template:PD-Poland):
- Polish Borderland & KOP Heritage (Ivianiec, 3 items): 1232x800 Polish Army
  officers with touring car and mounted rider outside wooden lodge (1920-1939);
  704x512 1933 sports stadium pavilion opposite KOP barracks; 1934 wedding.
- Viliejka Studio of Berka Berman & Wilno Studios (7 items): 1933 Wilno girl
  with kitten by Leonard Siemaszko (685x1024); 1920-1939 Wilno portrait by
  B. Brudner (678x1024); five Viliejka studio portraits by B. Berman (982x768,
  740x1024, 1024x660, 768x1016, 480x640).
- Viliejka, Subacy, Kniahinin, Kuraniec & Liubca Family Chronicles (8 items):
  1080x1577 1934 wedding of Mikalaj & Juzefa Budzko (Subacy, Vaukavysk County);
  1080x1584 1930s wedding of Anton & Nina Antonovicy (Kniahinin, Viliejka);
  three 1937-1939 Stankievic family photographs in Liubca (1024x701, 768x981,
  768x954); two Kuraniec portraits (682x1024, 674x1024); and 768x938 Viliejka
  gymnasium student portrait.

Supports `--dry-run`, SHA-1 deduplication, cached perceptual Commons higher-res
deduplication, incremental receipts in `batch79_receipts.json`, and a post-upload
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
	# --- 1. Interwar Ivianiec & KOP Heritage (3) ---
	{
		'idx': 23,
		'filename': 'Polish Army officers, mounted rider and civilians with touring car outside wooden lodge in Ivianiec (1920-1939) - Ivianiec Museum.jpg',
		'description_en': 'Interwar Second Polish Republic photograph taken in the Ivianiec borderlands showing civilians seated on the running board of an open-top touring car alongside two standing Polish Army officers and a mounted officer on horseback in front of a timber building with carved balcony railing (1920-1939; Ivianiec Museum of Traditional Culture).',
		'categories': ('Ivianiec', 'Valožyn District', 'Military of the Second Polish Republic', 'Second Polish Republic'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Ивенец автомобиль польские военные', 'Ivianiec Polish soldiers car'),
		'dedup_categories': ('Ivianiec',),
	},
	{
		'idx': 5,
		'filename': 'Polish officers and townspeople under sports stadium pavilion opposite KOP barracks in Ivianiec (1933) - Ivianiec Museum.jpg',
		'description_en': 'Interwar photograph showing Polish KOP officers in rogatywka caps, civilians, children, and a hunting dog seated at tables under an open pavilion at the sports ground opposite the border guards barracks in Ivianiec, Second Polish Republic (1933; Ivianiec Museum of Traditional Culture).',
		'categories': ('Ivianiec', 'Valožyn District', 'Border Protection Corps', '1933 in Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Ивенец стадион 1933', 'Ivianiec KOP 1933'),
		'dedup_categories': ('Ivianiec', 'Border Protection Corps'),
	},
	{
		'idx': 6,
		'filename': 'Interwar newlywed couple standing outside wooden house in Ivianiec (1934) - Ivianiec Museum.jpg',
		'description_en': 'Full-length wedding photograph of a bride in white dress and veil carrying a handbag alongside the groom in dark suit outside a log house in Ivianiec, Second Polish Republic (1934; Ivianiec Museum of Traditional Culture).',
		'categories': ('Ivianiec', 'Valožyn District', '1934 in Poland', 'Wedding ceremonies in Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Ивенец свадьба 1934',),
		'dedup_categories': ('Ivianiec',),
	},
	# --- 2. Wilno & Viliejka Interwar Studio Photography (7) ---
	{
		'idx': 4,
		'filename': 'Young girl holding kitten on carved leather armchair in Wilno by Leonard Siemaszko (1933) - Vileyka Museum.jpg',
		'description_en': 'Studio portrait of a young girl standing on a high-backed carved leather armchair cradling a small kitten, photographed by Leonard Siemaszko in Wilno (Second Polish Republic, no copyright notice, PD-Poland; from the Kuryłovič family album, 1933; Vileyka Local History Museum).',
		'categories': ('History of Vilnius', '1933 in Poland', 'Children with cats'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Leonard Siemaszko Wilno 1933',),
		'dedup_categories': ('History of Vilnius',),
	},
	{
		'idx': 14,
		'filename': 'Portrait of young woman in Wilno photographed by B. Brudner (1920-1939) - Vileyka Museum.jpg',
		'description_en': 'Studio portrait of a young woman stamped "FOT. B. BRUDNER WILNO" without copyright notice (Second Polish Republic, PD-Poland; from the Kuryłovič family album, 1920-1939; Vileyka Local History Museum).',
		'categories': ('History of Vilnius', 'Second Polish Republic', 'People of Poland in the 1930s'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Brudner Wilno portrait',),
		'dedup_categories': ('History of Vilnius',),
	},
	{
		'idx': 3,
		'filename': 'Young peasant family with infant photographed by Berka Berman in Viliejka (1920-1929) - Vileyka Museum.jpg',
		'description_en': 'Studio portrait of a young Belarusian family (mother in white headscarf holding infant on high chair beside seated father) photographed by Berka Berman in Viliejka, Wilno Voivodeship, Second Polish Republic (1920-1929; Vileyka Local History Museum).',
		'categories': ('Vileyka', 'Vileyka District', 'Second Polish Republic'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Берман Вилейка семья',),
		'dedup_categories': ('Vileyka',),
	},
	{
		'idx': 8,
		'filename': 'Halina Dzmitryjeuna Uscinovic with six female friends photographed by B. Berman in Viliejka (1937) - Vileyka Museum.jpg',
		'description_en': 'Interwar studio group portrait of Halina Dzmitryjeŭna Uścinovič with six female friends seated in wicker chairs and beside a studio balustrade, photographed by Berka Hendelevič Berman in Viliejka, Wilno Voivodeship, Second Polish Republic (1937; Vileyka Local History Museum).',
		'categories': ('Vileyka', 'Vileyka District', '1937 in Poland', 'People of Poland in the 1930s'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Устинович Вилейка 1937 Берман',),
		'dedup_categories': ('Vileyka',),
	},
	{
		'idx': 9,
		'filename': 'Viera Ihnatyeuna Cabatar with friends photographed by B. Berman in Viliejka (1930-1939) - Vileyka Museum.jpg',
		'description_en': 'Interwar studio group portrait of Viera Ihnatyeŭna Čabatar with six young friends photographed by Berka Hendelevič Berman in Viliejka, Wilno Voivodeship, Second Polish Republic (1930-1939; Vileyka Local History Museum).',
		'categories': ('Vileyka', 'Vileyka District', 'Second Polish Republic', 'People of Poland in the 1930s'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Чеботарь Вилейка Берман',),
		'dedup_categories': ('Vileyka',),
	},
	{
		'idx': 16,
		'filename': 'Two young women in berets and fur-collared coats photographed by B. Berman in Viliejka (1930-1939) - Vileyka Museum.jpg',
		'description_en': 'Interwar studio portrait of two young women wearing dark berets, scarves, and fur-collared coats, photographed by Berka Hendelevič Berman in Viliejka, Wilno Voivodeship, Second Polish Republic (1930-1939; Vileyka Local History Museum).',
		'categories': ('Vileyka', 'Vileyka District', 'Second Polish Republic', 'People of Poland in the 1930s'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Берман Вилейка две женщины',),
		'dedup_categories': ('Vileyka',),
	},
	{
		'idx': 17,
		'filename': 'Oval studio portrait of young woman photographed by B. Berman in Viliejka (1930-1939) - Vileyka Museum.jpg',
		'description_en': 'Oval-vignetted interwar studio portrait of a young woman in a patterned short-sleeved dress, photographed by Berka Hendelevič Berman in Viliejka, Wilno Voivodeship, Second Polish Republic (1930-1939; Vileyka Local History Museum).',
		'categories': ('Vileyka', 'Vileyka District', 'Second Polish Republic', 'People of Poland in the 1930s'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Берман Вилейка девушка',),
		'dedup_categories': ('Vileyka',),
	},
	# --- 3. Subacy, Kniahinin, Viliejka, Kuraniec & Liubca Family Heritage (8) ---
	{
		'idx': 7,
		'filename': 'Wedding portrait of Mikalaj and Juzefa Budzko from Subacy, Vaukavysk County (1934) - Vileyka Museum.jpg',
		'description_en': 'Full-length interwar wedding portrait of Mikalaj and Juzefa Budźko from the village of Subačy (Vaŭkavysk County, Białystok Voivodeship, Second Polish Republic, 1934; Vileyka Local History Museum).',
		'categories': ('Vaŭkavysk District', '1934 in Poland', 'Wedding ceremonies in Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Будзько Субочи 1934',),
		'dedup_categories': ('Wedding ceremonies in Poland',),
	},
	{
		'idx': 19,
		'filename': 'Wedding portrait of Anton and Nina Antonovicy from Kniahinin, Viliejka County (1930-1939) - Vileyka Museum.jpg',
		'description_en': 'Interwar wedding portrait of Anton and Nina Antonovičy from the village of Kniahinin, Viliejka County, Wilno Voivodeship, Second Polish Republic (1930-1939; Vileyka Local History Museum).',
		'categories': ('Vileyka', 'Vileyka District', 'Second Polish Republic', 'Wedding ceremonies in Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Антоновичи Княгинин Вилейка',),
		'dedup_categories': ('Vileyka',),
	},
	{
		'idx': 15,
		'filename': 'Gymnasium schoolgirl portrait from Kurylovic family album in Viliejka (1930-1939) - Vileyka Museum.jpg',
		'description_en': 'Interwar bust portrait of a gymnasium schoolgirl in dark uniform dress and white Peter Pan collar from the Kuryłovič family album in Viliejka, Wilno Voivodeship, Second Polish Republic (1930-1939; Vileyka Local History Museum).',
		'categories': ('Vileyka', 'Vileyka District', 'Second Polish Republic', 'People of Poland in the 1930s'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Курилович гимназистка Вилейка',),
		'dedup_categories': ('Vileyka',),
	},
	{
		'idx': 10,
		'filename': 'Viera Ihnatyeuna Cabatar with two female friends holding bouquet in Kuraniec (1930-1939) - Vileyka Museum.jpg',
		'description_en': 'Interwar studio portrait of Viera Ihnatyeŭna Čabatar and two friends in dark dresses with white collars and flower bouquet photographed in Kuraniec, Viliejka County, Second Polish Republic (1930-1939; Vileyka Local History Museum).',
		'categories': ('Vileyka District', 'Second Polish Republic', 'People of Poland in the 1930s'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Чеботарь Куренец 1930',),
		'dedup_categories': ('Vileyka District',),
	},
	{
		'idx': 18,
		'filename': 'Young woman seated in studio portrait in Kuraniec, Viliejka County (1930-1939) - Vileyka Museum.jpg',
		'description_en': 'Interwar full-length studio portrait of a young woman seated on a high-backed wooden chair in Kuraniec, Viliejka County, Wilno Voivodeship, Second Polish Republic (1930-1939; Vileyka Local History Museum).',
		'categories': ('Vileyka District', 'Second Polish Republic', 'People of Poland in the 1930s'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Куренец Вилейский портрет',),
		'dedup_categories': ('Vileyka District',),
	},
	{
		'idx': 20,
		'filename': 'Adolf (Adam) Stankievic family with cat on wooden porch in Liubca, Viliejka County (1937-1939) - Vileyka Museum.jpg',
		'description_en': 'Interwar family photograph of Adolf (Adam) Stankievič, his wife Sofija, daughter Alena (with cat at her feet), and son Vacłaŭ on the columned porch of their wooden home in the village of Liubča, Viliejka County, Wilno Voivodeship, Second Polish Republic (1937-1939; Vileyka Local History Museum).',
		'categories': ('Vileyka District', 'Second Polish Republic', 'Wooden houses in Belarus', 'People of Poland in the 1930s'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Станкевич Любча Вилейка 1938',),
		'dedup_categories': ('Vileyka District',),
	},
	{
		'idx': 21,
		'filename': 'Vaclau Stankievic with young woman beside lilac bush in Liubca, Viliejka County (1937-1939) - Vileyka Museum.jpg',
		'description_en': 'Interwar outdoor photograph of Vacłaŭ Stankievič standing beside a young woman near a blooming lilac bush and wooden house in Liubča, Viliejka County, Wilno Voivodeship, Second Polish Republic (1937-1939; Vileyka Local History Museum).',
		'categories': ('Vileyka District', 'Second Polish Republic', 'People of Poland in the 1930s'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Станкевич Вацлав Любча',),
		'dedup_categories': ('Vileyka District',),
	},
	{
		'idx': 22,
		'filename': 'Vaclau Stankievic with four young friends in garden in Liubca, Viliejka County (1937-1939) - Vileyka Museum.jpg',
		'description_en': 'Interwar garden group photograph of Vacłaŭ Stankievič with two male and two female friends standing amidst garden greenery in Liubča, Viliejka County, Wilno Voivodeship, Second Polish Republic (1937-1939; Vileyka Local History Museum).',
		'categories': ('Vileyka District', 'Second Polish Republic', 'People of Poland in the 1930s'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Станкевич Вацлав друзья Любча',),
		'dedup_categories': ('Vileyka District',),
	},
]


def main() -> None:
	'''Run Batch 79 validation, deduplication, Commons upload, and live audit.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	base = Path('downloads/batch79_poland_viliejka_wilno')
	meta_by_idx = {
		m['idx']: m
		for m in json.loads((base / 'candidates_meta.json').read_text(encoding='utf-8'))
	}
	receipts_path = Path('batch79_receipts.json')
	receipts: list[dict[str, Any]] = (
		json.loads(receipts_path.read_text(encoding='utf-8'))
		if receipts_path.exists()
		else []
	)
	done_slugs = {r['slug'] for r in receipts}

	commons_site = pywikibot.Site('commons', 'commons')
	dedup_cache: dict[str, Any] = {}

	all_cats = sorted({c for item in ITEMS for c in item['categories']} | {DKMF_COMMON_CATEGORY})
	missing_or_bad: list[str] = []
	for i in range(0, len(all_cats), 40):
		chunk = [f'Category:{c}' for c in all_cats[i:i + 40]]
		res = commons_site.simple_request(
			action='query',
			titles='|'.join(chunk),
			redirects='1',
			prop='templates',
			tllimit='max',
		).submit()
		if res['query'].get('redirects'):
			missing_or_bad.append(f'REDIRECT: {res["query"]["redirects"]}')
		for p in res['query']['pages'].values():
			if 'missing' in p:
				missing_or_bad.append(f'MISSING: {p["title"]}')
			for tm in p.get('templates', []):
				if tm['title'] == 'Template:Category redirect':
					missing_or_bad.append(f'SOFT_REDIR: {p["title"]}')
	if missing_or_bad:
		raise RuntimeError('Category validation errors:\n' + '\n'.join(missing_or_bad))

	total = len(ITEMS)
	seen_filenames: set[str] = set()
	for pos, item in enumerate(ITEMS, 1):
		m = meta_by_idx[item['idx']]
		rec = parse_exhibit_json(dict(m['raw']))
		img_path = Path(m['file'])
		if not img_path.exists():
			raise FileNotFoundError(f'Missing image file: {img_path}')

		fname = item['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate target filename in ITEMS: {fname}')
		seen_filenames.add(fname)

		if rec.slug in done_slugs and not dry_run:
			print(f'[{pos}/{total}] SKIP already processed #{item["idx"]} {rec.slug}', flush=True)
			continue

		dec = rights.evaluate_rights(
			rec,
			visual_2d_verified=True,
			current_year=2026,
			**item['rights_kwargs'],
		)
		if not dec.eligible:
			raise RuntimeError(f'Rights blocked #{item["idx"]} {rec.slug}: {dec.reason}')

		img_bytes = img_path.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()
		with Image.open(img_path) as im:
			img_w, img_h = im.size
		dims_tag = f'{img_w}x{img_h} px'
		if len(fname.encode('utf-8')) > 235:
			raise ValueError(f'Filename too long: {fname}')
		if 'high-res' in fname.lower() and max(img_w, img_h) < 1500:
			raise ValueError(f'Low-res file uses high-res in filename: {fname}')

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

		summary = f'Upload public domain 2D interwar Polish photograph ({dims_tag}) from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
		print(f'BATCH 79 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
		f'BATCH 79 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, '
		f'redlinks={len(redlinks)} {redlinks}, '
		f'dedup_cache=(cats={len(dedup_cache.get("categories", {}))}, '
		f'info={len(dedup_cache.get("imageinfo", {}))}, '
		f'hashes={len(dedup_cache.get("dhashes", {}))})',
		flush=True,
	)


if __name__ == '__main__':
	main()
