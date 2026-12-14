'''Upload Batch 61 (visually verified flat 2D interwar Jan Bułhak / Western Belarusian photo-postcards and publications from dkmf.by).

Covers:
- 9 interwar Polish architectural & Easter photo-postcards (PD-Poland, no copyright notice):
  - 5 Jan Bułhak postcards (1935-1939): Hlybokaje Cathedral of the Nativity of the Blessed Virgin Mary (640x932),
    Grodno Kalozha Church (720x462), Grodno Neman view, and 2 Navahrudak views (Starostwo & Województwo)
  - 2 Nesvizh postcards: Benedictine Convent / Church of Saint Euphemia (Kondratowicz) and Nesvizh Castle bridge & gate (T. Tomaszewski)
  - 1 Baranavičy Monument to the Unknown Soldier postcard (M. Litvak)
  - 1 Polish Easter photo-postcard ("Wesołego Alleluja!")
- 8 interwar Western Belarusian & Polish publications (PL_URAA_1996 / author d. <= 1940):
  - 1938 Tadeusz Dołęga-Mostowicz (1898-1939) "Znachor" Vol. 1 frontispiece portrait & title page spread (1604x1226)
  - 1939 Wilno Archdiocesan Press booklet "Pan Jezus Jagielloński czyli Krasnosielski w Krasnem Siole czyli Plebanji" (1500x1156)
  - 1937 Wilno Muftiate Belarusian Tatar Arabic reading primer ("Praktyczny podręcznik początkowego czytania po arabsku")
  - 1934 Wilno Belarusian folk edition "Баўтручок"
  - 1939 Juliusz Słowacki (d. 1849) "Pisma" Vol. III edited by Stefan Kołaczkowski (d. 1940)
  - 2 interwar Wilno Belarusian woven folk ornament postcards ("Uzory biełaruskich pajasoŭ" & "Uzory biełaruskich tkaninaŭ")
  - 1933 "Гадавік Беларускага навуковага таварыства ў Вільні" Vol. I (checked via cached `commons_dedup.py` against the existing 768x1080 Commons copy)

Supports `--dry-run`, SHA-1 deduplication, cached perceptual Commons higher-res deduplication,
incremental receipts in `batch61_receipts.json`, and a post-upload live Commons audit.
'''

import hashlib
import json
import os
from pathlib import Path
import sys
import time
from typing import Any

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
	# --- 1. Interwar Western Belarusian & Polish Publications (8) ---
	{
		'idx': 8,
		'filename': 'Hadavik Bielaruskaha navukovaha tavarystva u Vilni Vol. 1 (1933) - Hudzevicy Museum.jpg',
		'description_en': 'Front cover of Volume 1 of the Yearbook of the Belarusian Scientific Society in Vilnius ("Гадавік Беларускага навуковага таварыства ў Вільні", Кніжка I, 1933), printed at the Belarusian Printing House in Wilno (Hudzevicy State Literary and Local Lore Museum).',
		'categories': ('Belarusian-language books published in Vilnius', 'Belarusian-language books', 'Books published in Vilnius'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
		'dedup_queries': ('Hadavik Belaruskaha Navukovaha',),
		'dedup_categories': ('Belarusian-language books published in Vilnius', 'Belarusian-language books'),
	},
	{
		'idx': 11,
		'filename': 'Bautruchok Belarusian folk work Wilno (1934) - Hudzevicy Museum.jpg',
		'description_en': 'Front cover of the 1934 Belarusian folk edition "Баўтручок (Беларускі народны твор)", published by V. Znamierowski in Wilno (Hudzevicy State Literary and Local Lore Museum).',
		'categories': ('Belarusian-language books published in Vilnius', 'Belarusian-language books', 'Books published in Vilnius'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
		'dedup_queries': ('Bautruchok', 'Баўтручок'),
		'dedup_categories': ('Belarusian-language books published in Vilnius',),
	},
	{
		'idx': 26,
		'filename': 'Praktyczny podrecznik poczatkowego czytania po arabsku — Muftiate Wilno (1937) - Kletsk Museum.jpg',
		'description_en': 'Front cover of "Praktyczny podręcznik początkowego czytania po arabsku" (Practical textbook for beginner Arabic reading), published by the Muftiate of the Republic of Poland (Wydawnictwo Muftjatu na Rzeczpospolitą Polską) in Wilno in 1937 for the Polish-Belarusian Lipka Tatar community (Museum of the History of Kletsk Region).',
		'categories': ('Lipka Tatars in Belarus', 'Arabic-language books', 'Polish-language books', 'Books published in Vilnius'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
		'dedup_queries': ('Praktyczny podrecznik', 'Muftjatu'),
		'dedup_categories': ('Lipka Tatars in Belarus', 'Arabic-language books', 'Books published in Vilnius'),
	},
	{
		'idx': 29,
		'filename': 'Tadeusz Dolega-Mostowicz — Znachor Vol. 1 portrait and title page Poznan (1938) - Hlybokaje Museum.jpg',
		'description_en': 'Frontispiece portrait photograph with facsimile signature and title page spread of Volume I of "Znachor. Powieść-film" by Tadeusz Dołęga-Mostowicz (1898-1939), published in Poznań in 1938 by Drukarnia Polska S.A. as a supplement to "Wielkopolanin" and "Pomorzanin" (Hlybokaje Historical and Ethnographic Museum). The interwar Polish frontispiece photograph bears no copyright notice (PD-Poland).',
		'categories': ('Znachor (1938)', 'Tadeusz Dołęga-Mostowicz', 'Polish-language books'),
		'rights_kwargs': {'author_death_year': 1939},
		'dedup_queries': ('Znachor 1938', 'Dolega-Mostowicz Znachor'),
		'dedup_categories': ('Znachor (1938)', 'Tadeusz Dołęga-Mostowicz'),
	},
	{
		'idx': 30,
		'filename': 'Pan Jezus Jagiellonski czyli Krasnosielski w Krasnem Siole czyli Plebanji booklet Wilno (1939) - Minsk Regional Museum.jpg',
		'description_en': 'Outer spread of the 1939 Polish devotional booklet "Pan Jezus Jagielloński czyli Krasnosielski w Krasnem Siole czyli Plebanji. Krucyfiks z XV wieku" (Archdiocesan Press, Wilno; imprimatur N. R-73/1939, pseudonymously published by "X. M. M."), featuring a photograph of the 15th-century crucifix and historical notes on the Krasnaje / Pliabań parish church (Minsk Regional Museum of Local Lore).',
		'categories': ('Krasnaje, Maladziečna District', 'Pliabań', 'Polish-language books', 'Books published in Vilnius'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
		'dedup_queries': ('Krasnosielski', 'Pan Jezus Jagiellonski'),
		'dedup_categories': ('Krasnaje, Maladziečna District', 'Pliabań'),
	},
	{
		'idx': 33,
		'filename': 'Juliusz Slowacki — Pisma Vol. 3 edited by Stefan Kolaczkowski title page (1930s) - Maksim Bahdanovic Museum.jpg',
		'description_en': 'Title page spread of "Juljusz Słowacki. Pisma. Tom III" (Bibljoteka Klasyków, Kraków-Warszawa), edited with introduction and commentary by Dr. Stefan Kołaczkowski (1887-1940) (Maksim Bahdanovič Literary Museum).',
		'categories': ('Juliusz Słowacki', 'Polish-language books'),
		'rights_kwargs': {'author_death_year': 1940},
		'dedup_queries': ('Slowacki Pisma Kolaczkowski',),
		'dedup_categories': ('Juliusz Słowacki',),
	},
	{
		'idx': 41,
		'filename': 'Uzory bielaruskich pajasou — Belarusian sash folk ornament postcard (1930s) - Minsk Regional Museum.jpg',
		'description_en': 'Interwar Belarusian folk textile ornament postcard "Uzory biełaruskich pajasoŭ" (Patterns of Belarusian woven sashes) printed in red ink on white card stock in Wilno (Minsk Regional Museum of Local Lore).',
		'categories': ('Belarusian ornaments', 'Embroidery of Belarus', 'Postcards of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
		'dedup_queries': ('Uzory bielaruskich', 'Belarusian ornament postcard'),
		'dedup_categories': ('Belarusian ornaments', 'Embroidery of Belarus'),
	},
	{
		'idx': 42,
		'filename': 'Uzory bielaruskich tkaninau — Belarusian textile folk ornament postcard (1930s) - Minsk Regional Museum.jpg',
		'description_en': 'Interwar Belarusian folk textile ornament postcard "Uzory biełaruskich tkaninaŭ" (Patterns of Belarusian woven fabrics) printed in red ink on white card stock in Wilno (Minsk Regional Museum of Local Lore).',
		'categories': ('Belarusian ornaments', 'Embroidery of Belarus', 'Postcards of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
		'dedup_queries': ('Uzory bielaruskich', 'Belarusian textile ornament'),
		'dedup_categories': ('Belarusian ornaments', 'Embroidery of Belarus'),
	},

	# --- 2. Interwar Polish Architectural & Easter Photo-Postcards (9, PD-Poland) ---
	{
		'idx': 16,
		'filename': 'Grodno view of the Neman River postcard by Jan Bulhak (1935) - Maksim Bahdanovic Museum.jpg',
		'description_en': 'Interwar Polish photo-postcard "GRODNO. Widok na Niemen" showing a view of the Neman River in Hrodna, photographed by Jan Bułhak (1876-1950) without copyright notice (Maksim Bahdanovič Literary Museum).',
		'categories': ('Photographs by Jan Bułhak', 'Postcards of Hrodna', 'Hrodna', 'Postcards of Belarus', 'Postcards of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Grodno Niemen Bulhak',),
		'dedup_categories': ('Photographs by Jan Bułhak', 'Postcards of Hrodna', 'Hrodna'),
	},
	{
		'idx': 35,
		'filename': 'Baranavichy Monument to the Unknown Soldier postcard by M. Litvak (1930s) - Baranavichy Museum.jpg',
		'description_en': 'Interwar Polish photo-postcard "BARANOWICZE. Mogiła Nieznanego Żołnierza" showing the Monument to the Unknown Soldier erected in Baranavičy in 1920, photographed by M. Litvak without copyright notice (Baranavičy Regional Museum).',
		'categories': ('Baranavičy', 'Postcards of Belarus', 'Postcards of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Baranowicze Mogila Nieznanego', 'Baranavichy Unknown Soldier'),
		'dedup_categories': ('Baranavičy',),
	},
	{
		'idx': 36,
		'filename': 'Hlybokaje Cathedral of the Nativity of the Blessed Virgin Mary reflected in lake postcard by Jan Bulhak (1930s) - Hrodna Museum of History of Religion.jpg',
		'description_en': 'Interwar Polish photo-postcard "Carkva ŭ Hłybokim" from the series "Landscapes of Belarus", showing the Cathedral of the Nativity of the Blessed Virgin Mary (former Carmelite Monastery) in Hlybokaje reflected in the lake, photographed by Jan Bułhak (1876-1950) without copyright notice (Hrodna State Museum of the History of Religion).',
		'categories': ('Church of Saint Mary in Hłybokaje', 'Hlybokaje', 'Photographs by Jan Bułhak', 'Postcards of Belarus', 'Postcards of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Hlybokaje Bulhak', 'Glebokie Bulhak'),
		'dedup_categories': ('Church of Saint Mary in Hłybokaje', 'Hlybokaje', 'Photographs by Jan Bułhak'),
	},
	{
		'idx': 37,
		'filename': 'Grodno Kalozha Church apse and south facade postcard by Jan Bulhak (1930s) - Hrodna Museum of History of Religion.jpg',
		'description_en': 'Interwar Polish photo-postcard "GRODNO. Świątynia po-bazyljańska na Kołoży z XI-XII w." showing the apse and south facade of the 12th-century Kalozha Church (Saints Boris and Gleb Church) in Hrodna, photographed by Jan Bułhak (1876-1950) without copyright notice (Hrodna State Museum of the History of Religion).',
		'categories': ('Kaloža Church', 'Postcards of Hrodna', 'Photographs by Jan Bułhak', 'Postcards of Belarus', 'Postcards of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Koloza Bulhak', 'Kalozha Bulhak'),
		'dedup_categories': ('Kaloža Church', 'Postcards of Hrodna', 'Photographs by Jan Bułhak'),
	},
	{
		'idx': 38,
		'filename': 'Niasviz Benedictine Convent postcard by Kondratowicz (1930s) - Nesvizh Museum.jpg',
		'description_en': 'Interwar Polish photo-postcard "NIEŚWIEŻ. Klasztor S. S. Benedyktynek" showing the Church of Saint Euphemia and Benedictine Monastery in Niasviž, photographed by Kondratowicz without copyright notice (Nesvizh Museum of History and Local Lore).',
		'categories': ('Church of Saint Euphemia in Niasviž', 'Postcards of Niasviž', 'Postcards of Belarus', 'Postcards of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Nieswiez Benedyktynek',),
		'dedup_categories': ('Church of Saint Euphemia in Niasviž', 'Postcards of Niasviž'),
	},
	{
		'idx': 39,
		'filename': 'Navahrudak County Office (Nowogrodek Starostwo) postcard by Jan Bulhak (1930s) - Maksim Bahdanovic Museum.jpg',
		'description_en': 'Interwar Polish photo-postcard "NOWOGRÓDEK. Starostwo" showing the County Office (Starostwo) building in Navahrudak, photographed by Jan Bułhak (1876-1950) without copyright notice (Maksim Bahdanovič Literary Museum).',
		'categories': ('Navahrudak', 'Photographs by Jan Bułhak', 'Postcards of Belarus', 'Postcards of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Nowogrodek Starostwo', 'Navahrudak Bulhak'),
		'dedup_categories': ('Navahrudak', 'Photographs by Jan Bułhak'),
	},
	{
		'idx': 40,
		'filename': 'Navahrudak Voivodeship Office (Nowogrodek Wojewodztwo) postcard by Jan Bulhak (1930s) - Maksim Bahdanovic Museum.jpg',
		'description_en': 'Interwar Polish photo-postcard "NOWOGRÓDEK. Województwo" showing the Nowogródek Voivodeship administration building in Navahrudak, photographed by Jan Bułhak (1876-1950) without copyright notice (Maksim Bahdanovič Literary Museum).',
		'categories': ('Navahrudak', 'Photographs by Jan Bułhak', 'Postcards of Belarus', 'Postcards of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Nowogrodek Wojewodztwo', 'Navahrudak Bulhak'),
		'dedup_categories': ('Navahrudak', 'Photographs by Jan Bułhak'),
	},
	{
		'idx': 43,
		'filename': 'Wesolego Alleluja Polish Easter greeting photo-postcard (1930s) - Hrodna Museum of History of Religion.jpg',
		'description_en': 'Interwar Polish Easter greeting photo-postcard "Wesołego Alleluja!" depicting a young couple holding Easter eggs and pussy willow branches, published in Poland without copyright notice (Hrodna State Museum of the History of Religion).',
		'categories': ('Easter postcards', 'Postcards of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Wesolego Alleluja postcard',),
		'dedup_categories': ('Easter postcards',),
	},
	{
		'idx': 45,
		'filename': 'Nesvizh Castle bridge and entrance gate postcard by T. Tomaszewski (1930s) - Nesvizh Museum.jpg',
		'description_en': 'Interwar Polish photo-postcard showing the moat, bridge, and entrance gate of Nesvizh Castle (Radziwiłł Castle) in Niasviž, photographed by T. Tomaszewski without copyright notice (Nesvizh Museum of History and Local Lore).',
		'categories': ('Niasviž Castle Complex', 'Postcards of Niasviž', 'Postcards of Belarus', 'Postcards of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Nieswiez zamek Tomaszewski',),
		'dedup_categories': ('Niasviž Castle Complex', 'Postcards of Niasviž'),
	},
]


def main() -> None:
	'''Run Batch 61 validation, cached higher-res Commons dedup, upload, and post-upload audit.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	meta_path = Path('downloads/batch61_pl_postcards_books/candidates_meta.json')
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

	receipts_path = Path('batch61_receipts.json')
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
		raw_copy = dict(m['raw'])
		rkwargs = dict(item['rights_kwargs'])
		rec = parse_exhibit_json(raw_copy)
		death_yr = rkwargs.pop('author_death_year', None)
		if death_yr is not None and rec.authors:
			rkwargs['author_death_years'] = {a: death_yr for a in rec.authors}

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
		dims_tag = f'{m.get("w")}x{m.get("h")} px' if m.get('w') and m.get('h') else ''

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
					'local_width': m.get('w'),
					'local_height': m.get('h'),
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

		summary = f'Upload public domain 2D postcard/publication ({dims_tag}) from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
			'width': m.get('w'),
			'height': m.get('h'),
			'license': dec.license_wikitext,
			'source_url': rec.detail_url,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{pos}/{total}] UPLOADED {result["title"]}', flush=True)
		time.sleep(0.5)

	if dry_run:
		print(f'BATCH 61 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
		f'BATCH 61 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, '
		f'redlinks={len(redlinks)} {redlinks}, '
		f'dedup_cache=(cats={len(dedup_cache.get("categories", {}))}, '
		f'info={len(dedup_cache.get("imageinfo", {}))}, '
		f'hashes={len(dedup_cache.get("dhashes", {}))})',
		flush=True,
	)


if __name__ == '__main__':
	main()
