'''Upload Batch 63 (16 visually verified interwar published/postcard/exhibition/police photographs from Western Belarus on dkmf.by).

Covers:
- 2 Kletsk Belarusian Gymnasium commemorative school group photographs (1927 and 1916x1260 HD 17 Oct 1930)
- 1928 Telekhany Lock No. 8 on the Oginski Canal photo-postcard (tight-cropped to remove tabletop borders)
- Eliza Orzeszkowa (1841-1910) in her Hrodna study (960x685 HD print from early 20th c. original)
- 2 Vilna Belarusian Gymnasium interwar items: 1931 graduate photo-postcard and 1930-1931 4th Matura tableau by Moric Grossman
- Maksim Tank 1932 Vilnius Defensywa police mugshot
- Józef Szymańczyk "Domek Kościuszki w Mereczowszczyźnie" winter photo-postcard of Tadeusz Kościuszko's original birthplace
- Jan Bułhak "Widok z Kołoży na zamki Stary i Nowy" exhibition plate #207
- 7 archival interwar Hrodna architectural prints (Castle Hill, 640x882 HD Kalozha Church east apse, Kalozha southeast conservation view,
  Neman steel arch bridge, Padolnaja Street wooden bridge, hand-tinted Old Castle, and winter view across the Neman from Castle Hill)

All items are published/distributed interwar Polish photographs without copyright notice (`Template:PD-Poland`).
Supports `--dry-run`, SHA-1 deduplication, cached perceptual Commons higher-res deduplication,
incremental receipts in `batch63_receipts.json`, and a post-upload live Commons audit.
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
	{
		'idx': 2,
		'filename': 'Kletsk Belarusian Gymnasium students and teachers outside Pilecki house (1927) - Kletsk Museum.jpg',
		'description_en': 'Commemorative group photograph of students and teachers of the Kletsk Belarusian Gymnasium in front of the Pilecki house school building on Niasvižskaja Street in Klieck, published/distributed in Poland in 1927 without copyright notice (Museum of the History of Kletsk Region).',
		'categories': ('History of Klieck', 'Klieck', '1930s photographs of Belarus', 'History of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Kletsk Belarusian Gymnasium', 'Клецкая беларуская гімназія'),
		'dedup_categories': ('History of Klieck', 'Klieck'),
	},
	{
		'idx': 4,
		'filename': 'Telekhany Oginski Canal Lock No. 8 photo-postcard (1928) - Ivatsevichy Museum.jpg',
		'description_en': '1928 interwar Polish photo-postcard showing Lock No. 8 on the Oginski Canal in Cieliachany (Telekhany) with young men standing on the lock footbridge and the lockkeeper house on the right, published in Poland without copyright notice (Ivatsevichy Historical and Local Lore Museum). Tight-cropped from the original museum scan to remove neutral table borders.',
		'categories': ('Oginski Canal', 'Cieliachany', 'Postcards of Belarus', 'Postcards of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'override_file': 'downloads/batch63_pl_photos/004_cropped.jpg',
		'dedup_queries': ('Telekhany Oginski', 'Cieliachany canal'),
		'dedup_categories': ('Oginski Canal', 'Cieliachany'),
	},
	{
		'idx': 5,
		'filename': 'Eliza Orzeszkowa in her Hrodna study (early 1900s, 1929 print) - Hrodna Historical Museum.jpg',
		'description_en': 'Photograph of Polish writer Eliza Orzeszkowa (1841-1910) seated in an armchair in her study in Hrodna surrounded by books and a framed portrait, printed on cardboard from an early 20th-century original without copyright notice (Hrodna State Historical and Archaeological Museum).',
		'categories': ('Eliza Orzeszkowa', 'Historical images of Hrodna', 'Hrodna'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Eliza Orzeszkowa study', 'Eliza Orzeszkowa gabinet', 'Orzeszkowa Grodno'),
		'dedup_categories': ('Eliza Orzeszkowa',),
	},
	{
		'idx': 12,
		'filename': 'Kletsk Belarusian Gymnasium students and teachers in Staryna forest (17 October 1930) - Kletsk Museum.jpg',
		'description_en': 'Commemorative group photograph inscribed "17.X.1930." depicting students and teachers of the Kletsk Belarusian Gymnasium gathered in Staryna forest, distributed in interwar Poland without copyright notice (Museum of the History of Kletsk Region).',
		'categories': ('History of Klieck', 'Klieck', '1930s photographs of Belarus', 'History of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Kletsk Belarusian Gymnasium 1930', 'Клецкая гімназія'),
		'dedup_categories': ('History of Klieck', 'Klieck'),
	},
	{
		'idx': 13,
		'filename': 'Hrodna Castle Hill and Fire Tower from across the Neman River (1930s) - Hrodna Historical Museum.jpg',
		'description_en': 'Interwar archival black-and-white print (19.5 x 24 cm) showing Castle Hill, Old Castle ruins, and the Fire Tower in Hrodna viewed from across the Neman River, published/distributed in Poland without copyright notice (Hrodna State Historical and Archaeological Museum).',
		'categories': ('Hrodna Old Castle', 'Historical images of Hrodna', 'Hrodna', '1930s photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Hrodna Castle Hill 1930s', 'Grodno Zamek Stary'),
		'dedup_categories': ('Hrodna Old Castle', 'Historical images of Hrodna'),
	},
	{
		'idx': 16,
		'filename': 'Vilna Belarusian Gymnasium graduates Julijana Sakovic, Maryja Skurko, and Janka Chvorast photo-postcard (1931) - State Museum of Belarusian Literature.jpg',
		'description_en': '1931 interwar Polish studio photo-postcard depicting graduates of the Vilna Belarusian Gymnasium: Julijana Sakovič, Maryja Skurko (Masłoŭskaja), and Janka Chvorast, published in Wilno without copyright notice (State Museum of the History of Belarusian Literature).',
		'categories': ('Belarusian Gymnasium of Vilnia', 'Postcards of Belarus', 'Postcards of Poland', '1930s photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Vilna Belarusian Gymnasium 1931', 'Belarusian Gymnasium of Vilnia'),
		'dedup_categories': ('Belarusian Gymnasium of Vilnia',),
	},
	{
		'idx': 17,
		'filename': 'Vilna Belarusian Gymnasium 4th Matura graduation tableau (1930-1931) by Moric Grossman - Minsk Regional Museum.jpg',
		'description_en': 'Official graduation tableau "Віленская Беларуская Гімназія — Матура чацьвертая (1930–1931)" photographed and published by the studio of Moric Grossman (Худ.-фот. М. Гроссман) in Wilno without copyright notice, featuring faculty portraits including Anton Luckievič, Radasłaŭ Astroŭski, and Adam Stankievič alongside the 1931 graduating class (Minsk Regional Museum of Local Lore).',
		'categories': ('Belarusian Gymnasium of Vilnia', '1930s photographs of Belarus', 'History of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Vilna Belarusian Gymnasium 1931 tableau', 'Матура чацьвертая'),
		'dedup_categories': ('Belarusian Gymnasium of Vilnia',),
	},
	{
		'idx': 20,
		'filename': 'Maksim Tank Vilnius police Defensywa mugshot (1932) - Miadziel Museum.jpg',
		'description_en': '1932 three-angle investigative police identification photograph of young Belarusian poet Maksim Tank (Jaŭhien Skurko) from the Vilnius Defensywa police registry, Second Polish Republic (Miadziel Museum of People\'s Glory).',
		'categories': ('Maksim Tank', '1930s photographs of Belarus', 'History of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Maksim Tank 1932', 'Maksim Tank police'),
		'dedup_categories': ('Maksim Tank',),
	},
	{
		'idx': 33,
		'filename': 'Tadeusz Kosciuszko birthplace manor house in Mieracouscyna in winter postcard by Jozef Szymanczyk (1930s) - Ivatsevichy Museum.jpg',
		'description_en': 'Interwar Polish winter photo-postcard captioned "DOMEK KOŚCIUSZKI W MERECZOWSZCZYŹNIE" showing the original wooden manor house in Mieračoŭščyna (near Kosava) where Tadeusz Kościuszko was born (destroyed in 1942), photographed and commercially distributed by Józef Szymańczyk (1909-2000) without copyright notice (Ivatsevichy Historical and Local Lore Museum).',
		'categories': ('Mieračoŭščyna', 'Tadeusz Kościuszko', 'Józef Szymańczyk', 'Postcards of Belarus', 'Postcards of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Domek Kosciuszki Mereczowszczyzna', 'Mieracouscyna Szymanczyk'),
		'dedup_categories': ('Mieračoŭščyna', 'Józef Szymańczyk'),
	},
	{
		'idx': 37,
		'filename': 'Hrodna Kalozha Church east apses framed by trees (1930s) - Hrodna Historical Museum.jpg',
		'description_en': 'Interwar Polish architectural photograph showing the 12th-century brick east apses and enclosure wall of Kalozha Church (Saints Boris and Gleb Church) in Hrodna framed by trees, with two visitors standing in the foreground, published/distributed in Poland without copyright notice (Hrodna State Historical and Archaeological Museum).',
		'categories': ('Kaloža Church', 'Historical images of Hrodna', 'Hrodna', '1930s photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Kaloza Church 1930s', 'Kalozha apse Hrodna'),
		'dedup_categories': ('Kaloža Church', 'Historical images of Hrodna'),
	},
	{
		'idx': 42,
		'filename': 'Hrodna Kalozha Church southeast view during apse roof work (1930s) - Hrodna Historical Museum.jpg',
		'description_en': 'Interwar Polish archival photograph showing the southeast facade, wooden nave wall, and stone apses of Kalozha Church in Hrodna with the central apse roof opened for conservation work, published/distributed in Poland without copyright notice (Hrodna State Historical and Archaeological Museum).',
		'categories': ('Kaloža Church', 'Historical images of Hrodna', 'Hrodna', '1930s photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Kaloza Church southeast', 'Kalozha wooden wall'),
		'dedup_categories': ('Kaloža Church', 'Historical images of Hrodna'),
	},
	{
		'idx': 43,
		'filename': 'Hrodna steel arch bridge over the Neman River and city skyline (1930s) - Hrodna Historical Museum.jpg',
		'description_en': 'Interwar Polish archival print (18.3 x 24.1 cm) showing the steel arch bridge over the Neman River in Hrodna with pedestrians, horse carts, and the right-bank church skyline in the background, published/distributed in Poland without copyright notice (Hrodna State Historical and Archaeological Museum).',
		'categories': ('Bridges in Hrodna', 'Historical images of Hrodna', 'Hrodna', '1930s photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Hrodna bridge Neman 1930s', 'Grodno most Niemen'),
		'dedup_categories': ('Bridges in Hrodna', 'Historical images of Hrodna'),
	},
	{
		'idx': 44,
		'filename': 'Hrodna Padolnaja Street wooden bridge over the Neman River and right bank panorama (1930s) - Hrodna Historical Museum.jpg',
		'description_en': 'Interwar Polish archival print (17.7 x 24.1 cm) looking across wooden left-bank roofs and the old wooden Padolnaja Street bridge over the Neman River toward the right-bank panorama of Hrodna and the Bernardine church, published/distributed in Poland without copyright notice (Hrodna State Historical and Archaeological Museum).',
		'categories': ('Bridges in Hrodna', 'Historical images of Hrodna', 'Hrodna', '1930s photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Hrodna wooden bridge Neman', 'Grodno Podolna most'),
		'dedup_categories': ('Bridges in Hrodna', 'Historical images of Hrodna'),
	},
	{
		'idx': 45,
		'filename': 'Hrodna Old Castle entrance gate and 16th-century palace hand-tinted print (1930s) - Hrodna Historical Museum.jpg',
		'description_en': 'Interwar Polish hand-tinted archival print (10.9 x 15 cm) showing the entrance gate, arched bridge, and 16th-century royal palace wing of the Old Castle in Hrodna from the town side, published/distributed in Poland without copyright notice (Hrodna State Historical and Archaeological Museum).',
		'categories': ('Hrodna Old Castle', 'Historical images of Hrodna', 'Hrodna', '1930s photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Hrodna Old Castle gate 1930s', 'Grodno Stary Zamek brama'),
		'dedup_categories': ('Hrodna Old Castle', 'Historical images of Hrodna'),
	},
	{
		'idx': 46,
		'filename': 'Hrodna view from Castle Hill over the Neman River with ice floes and Kalozha Church (1930s) - Hrodna Historical Museum.jpg',
		'description_en': 'Interwar Polish archival print (17.8 x 24 cm) looking from the Old Castle ramparts across the Neman River carrying ice floes toward Kalozha Church on the right bank in Hrodna, published/distributed in Poland without copyright notice (Hrodna State Historical and Archaeological Museum).',
		'categories': ('Kaloža Church', 'Hrodna Old Castle', 'Historical images of Hrodna', 'Hrodna', '1930s photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Hrodna Castle Hill Neman Kalozha', 'Grodno widok z gory zamkowej'),
		'dedup_categories': ('Kaloža Church', 'Hrodna Old Castle', 'Historical images of Hrodna'),
	},
	{
		'idx': 48,
		'filename': 'Hrodna Widok z Kolozy na zamki Stary i Nowy exhibition print by Jan Bulhak (1930s) - Hrodna Historical Museum.jpg',
		'description_en': 'Interwar Polish exhibition print on passe-partout (plate No. 207) titled "Widok z Kołoży na zamki Stary i Nowy" showing the Old and New Castles of Hrodna framed by a maple tree beside Kalozha Church, photographed by Jan Bułhak (1876-1950) without copyright notice (Hrodna State Historical and Archaeological Museum).',
		'categories': ('Photographs by Jan Bułhak', 'Hrodna Old Castle', 'Kaloža Church', 'Historical images of Hrodna', 'Hrodna'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Widok z Kolozy na zamki Bulhak', 'Grodno Bulhak zamki'),
		'dedup_categories': ('Photographs by Jan Bułhak', 'Hrodna Old Castle', 'Kaloža Church'),
	},
]


def main() -> None:
	'''Run Batch 63 validation, cached higher-res Commons dedup, upload, and post-upload audit.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	meta_path = Path('downloads/batch63_pl_photos/candidates_meta.json')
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

	receipts_path = Path('batch63_receipts.json')
	receipts: list[dict[str, Any]] = (
		json.loads(receipts_path.read_text(encoding='utf-8')) if receipts_path.exists() else []
	)
	done_idxs = {r.get('idx') for r in receipts if r.get('status') in ('uploaded', 'duplicate_sha1', 'commons_higher_res_exists')}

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
		rec = parse_exhibit_json(dict(m['raw']))
		dec = rights.evaluate_rights(
			rec,
			visual_2d_verified=True,
			current_year=2026,
			**item['rights_kwargs'],
		)
		if not dec.eligible:
			raise RuntimeError(f'Item #{item["idx"]} ({fname}) rejected by rights gate: {dec.reason}')

		img_path = Path(item['override_file']) if item.get('override_file') else Path(m['file'])
		if not img_path.exists():
			raise FileNotFoundError(f'Missing image file: {img_path}')
		with Image.open(img_path) as im:
			w, h = im.size
		img_bytes = img_path.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()
		dims_tag = f'{w}x{h} px'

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
			print(f'[{pos}/{total}] DRY-RUN OK: #{item["idx"]:02d} ({dims_tag}) {fname} | {tag}', flush=True)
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
					f'[{pos}/{total}] SKIP higher/equal-res exists #{item["idx"]:02d}: '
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
					'local_width': w,
					'local_height': h,
					'source_url': rec.detail_url,
				})
				receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
				continue

		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{pos}/{total}] SKIP dup SHA-1 #{item["idx"]:02d}: {dups}', flush=True)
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

		summary = f'Upload public domain interwar photograph ({dims_tag}) from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
			'width': w,
			'height': h,
			'license': dec.license_wikitext,
			'source_url': rec.detail_url,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{pos}/{total}] UPLOADED {result["title"]}', flush=True)
		time.sleep(0.5)

	if dry_run:
		print(f'BATCH 63 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
		f'BATCH 63 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, '
		f'redlinks={len(redlinks)} {redlinks}, '
		f'dedup_cache=(cats={len(dedup_cache.get("categories", {}))}, '
		f'info={len(dedup_cache.get("imageinfo", {}))}, '
		f'hashes={len(dedup_cache.get("dhashes", {}))})',
		flush=True,
	)


if __name__ == '__main__':
	main()
