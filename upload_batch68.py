'''Upload Batch 68 (25 visually verified historical photographs 1910-1937 from dkmf.by).

Covers:
- 19 pre-1918 published/commercial Russian Empire & Belarus photographs, postcards, and stereographs
  (PD-US-expired + PD-Russia-expired):
  - 1910 published photo-postcard of Ihnat Bujnicki, founder of the first Belarusian theater
  - 1910 Horki commercial stereograph views (4 views: Zarechye, Sloboda Street, Romanovskaya Street)
  - 1910 & 1917 Barysaŭ historical views (incl. 960x652 Berezina drawbridge & 960x689 Skha River descent)
  - 1913 Ivianiec market square & St. Michael Church view (976x656)
  - 1916 WWI Caucasus Front Kars Fortress captioned photographic series (4 views, up to 960x598)
  - 1917 Maladziečna Minsk Street & February 1917 Revolution mass rally real-photo postcards
- 6 interwar Second Polish Republic commercial studio & institutional photographs (PD-Poland, no copyright notice):
  - 4 full-HD (1920px) photographs by Polski Zakład Fotograficzny Dominika Aneryka (Grodno, ul. Skarbowa 10):
    1925 & 1929 First Communion and 1929 festive procession inside St. Francis Xavier Cathedral (Hrodna),
    and 1926 Łapienki village primary school pupils
  - 1934 Čyžy / Czyżew Primary School 4th-grade classes postcard-format photograph (1609x1161)
  - 1936-1937 First Graduating Class Tableau of the Belarusian Gymnasium of Vilnia (Fot. Wajsbord Wilno, cropped)

Supports `--dry-run`, SHA-1 deduplication, cached perceptual Commons higher-res
deduplication, incremental receipts in `batch68_receipts.json`, and a post-upload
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
	# --- 1. Pre-1918 Published / Commercial Views, Postcards & Stereographs (19) ---
	{
		'idx': 8,
		'filename': 'Ihnat Bujnicki founder of the Belarusian theater published photo-postcard (c. 1910) - Museum of Theater and Music of Belarus.jpg',
		'description_en': 'Pre-WWI published photo-postcard captioned "Arganizator biełaruskaho teatra Ignat Bujnicki." portraying Belarusian actor, director, and founder of the first professional Belarusian theater Ihnat Bujnicki (1861-1917) wearing traditional Belarusian costume (State Museum of the History of Theatrical and Musical Culture of the Republic of Belarus).',
		'categories': ('Ihnat Bujnicki', 'Postcards of Belarus', '1910 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Ignat Bujnicki postcard', 'Ihnat Bujnicki'),
		'dedup_categories': ('Ihnat Bujnicki',),
	},
	{
		'idx': 12,
		'filename': 'Horki Zarechye district panoramic stereograph view (1910) - Horki Museum.jpg',
		'description_en': 'Early 20th-century commercial stereograph card showing a panoramic view of the Zarechye district of Horki, Mogilev Governorate (c. 1910; Horki Regional Historical and Ethnographic Museum).',
		'categories': ('History of Horki', 'Horki', 'Stereo cards', '1910 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Горки Заречье 1910', 'Horki stereograph'),
		'dedup_categories': ('History of Horki', 'Horki'),
	},
	{
		'idx': 13,
		'filename': 'Horki Sloboda street stereograph view (1910) - Horki Museum.jpg',
		'description_en': 'Early 20th-century commercial stereograph card showing Sloboda Street in Horki, Mogilev Governorate (c. 1910; Horki Regional Historical and Ethnographic Museum).',
		'categories': ('History of Horki', 'Horki', 'Stereo cards', '1910 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Горки Слобода 1910',),
		'dedup_categories': ('History of Horki', 'Horki'),
	},
	{
		'idx': 14,
		'filename': 'Barysau wooden drawbridge across the Berezina River (c. 1910) - Barysau United Museum.jpg',
		'description_en': 'Pre-revolutionary photograph showing the wooden drawbridge raised for river traffic across the Berezina River in Barysaŭ (Borisov), Minsk Governorate (c. 1910; Barysaŭ United Museum).',
		'categories': ('History of Barysaŭ', 'Barysaŭ', 'Berezina', '1910 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Борисов мост Березина 1910', 'Barysau bridge Berezina'),
		'dedup_categories': ('History of Barysaŭ', 'Barysaŭ'),
	},
	{
		'idx': 15,
		'filename': 'Barysau street descent to the Skha River (c. 1910) - Barysau United Museum.jpg',
		'description_en': 'Pre-revolutionary photograph showing wooden log houses and a street descending toward the Skha River in Barysaŭ (Borisov), Minsk Governorate (c. 1910; Barysaŭ United Museum).',
		'categories': ('History of Barysaŭ', 'Barysaŭ', '1910 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Борисов река Сха 1910',),
		'dedup_categories': ('History of Barysaŭ', 'Barysaŭ'),
	},
	{
		'idx': 16,
		'filename': 'Horki Romanovskaya Street stereograph view (1910) - Horki Museum.jpg',
		'description_en': 'Early 20th-century commercial stereograph card showing Romanovskaya Street in Horki, Mogilev Governorate (c. 1910; Horki Regional Historical and Ethnographic Museum).',
		'categories': ('History of Horki', 'Horki', 'Stereo cards', '1910 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Горки Романовская улица 1910',),
		'dedup_categories': ('History of Horki', 'Horki'),
	},
	{
		'idx': 17,
		'filename': 'Horki panoramic view from Zarechye stereograph (1910) - Horki Museum.jpg',
		'description_en': 'Early 20th-century commercial stereograph card showing a panoramic view of Horki from the Zarechye side, Mogilev Governorate (c. 1910; Horki Regional Historical and Ethnographic Museum).',
		'categories': ('History of Horki', 'Horki', 'Stereo cards', '1910 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Вид Горки Заречье 1910',),
		'dedup_categories': ('History of Horki', 'Horki'),
	},
	{
		'idx': 30,
		'filename': 'Ivianiec market square and St. Michael Church (1913) - Ivianiec Museum of Traditional Culture.jpg',
		'description_en': 'Historical photograph inscribed "Iwieniec 1913 rok gubernia Mińska" showing the market square, wooden arcade trading rows, horse carts, and the baroque towers of the Church of Saint Michael the Archangel in Ivianiec, Minsk Governorate (1913; Ivianiec Museum of Traditional Culture).',
		'categories': ('History of Ivianiec', 'Ivianiec', 'Monastery of Franciscans, Ivianiec', '1913 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Iwieniec 1913', 'Ивенец площадь 1913'),
		'dedup_categories': ('History of Ivianiec', 'Ivianiec'),
	},
	{
		'idx': 34,
		'filename': 'Kars Fortress town and citadel panoramic view (1916) - Gomel Palace and Park Ensemble.jpg',
		'description_en': 'World War I era documentary photograph captioned "Крепость Карс" showing a panoramic view of the fortified town and citadel of Kars on the Caucasus Front (c. 1916; Gomel Palace and Park Ensemble).',
		'categories': ('Kars Castle', 'Kars', 'Caucasus Campaign'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Крепость Карс 1916', 'Kars fortress 1916'),
		'dedup_categories': ('Kars Castle', 'Kars'),
	},
	{
		'idx': 35,
		'filename': 'Kars Fortress artillery positions and stone fortifications (1916) - Gomel Palace and Park Ensemble.jpg',
		'description_en': 'World War I era documentary photograph showing stone fortifications and artillery emplacements at Kars Fortress on the Caucasus Front (c. 1916; Gomel Palace and Park Ensemble).',
		'categories': ('Kars Castle', 'Kars', 'Caucasus Campaign'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Крепость Карс 1916 укрепления',),
		'dedup_categories': ('Kars Castle',),
	},
	{
		'idx': 36,
		'filename': 'Kars Fortress garrison buildings in mountain valley (1916) - Gomel Palace and Park Ensemble.jpg',
		'description_en': 'World War I era documentary photograph showing Russian Imperial garrison buildings and poplar trees in the valley below Kars Fortress on the Caucasus Front (c. 1916; Gomel Palace and Park Ensemble).',
		'categories': ('Kars Castle', 'Kars', 'Caucasus Campaign'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Карс крепость казармы 1916',),
		'dedup_categories': ('Kars Castle',),
	},
	{
		'idx': 37,
		'filename': 'Kars Fortress hillside garrison buildings and tunnel road (1916) - Gomel Palace and Park Ensemble.jpg',
		'description_en': 'World War I era documentary photograph captioned "Кр. Карс" showing hillside garrison buildings, retaining walls, and a road tunnel at Kars Fortress on the Caucasus Front (c. 1916; Gomel Palace and Park Ensemble).',
		'categories': ('Kars Castle', 'Kars', 'Caucasus Campaign'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Кр Карс 1916', 'Kars 1916 tunnel'),
		'dedup_categories': ('Kars Castle', 'Kars'),
	},
	{
		'idx': 38,
		'filename': 'Maladziecna view from Minsk Street photo-postcard (1917) - Minsk Regional Museum.jpg',
		'description_en': 'Real-photo postcard showing Minsk Street and the bell towers of the Protection of the Mother of God Church in Maladziečna (Molodechno) in 1917 (Minsk Regional Museum of Local Lore).',
		'categories': ('History of Maladziečna', 'Maladziečna', 'Postcards of Belarus', '1917 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Молодечно улица Минская 1917',),
		'dedup_categories': ('History of Maladziečna', 'Maladziečna'),
	},
	{
		'idx': 39,
		'filename': 'Maladziecna February 1917 Revolution rally on town square photo-postcard (1917) - Minsk Regional Museum.jpg',
		'description_en': 'Real-photo postcard showing a mass rally of soldiers and townspeople with a military staff automobile on the central square of Maladziečna during the February Revolution of 1917 (Minsk Regional Museum of Local Lore).',
		'categories': ('History of Maladziečna', 'Maladziečna', 'February Revolution (Russia)', 'Postcards of Belarus', '1917 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Митинг Молодечно февраль 1917',),
		'dedup_categories': ('History of Maladziečna', 'Maladziečna'),
	},
	{
		'idx': 42,
		'filename': 'Barysau cobblestone road across the Berezina floodplain (1917) - Barysau United Museum.jpg',
		'description_en': 'Historical photograph showing pedestrians along the tree-lined cobblestone road across the Berezina River floodplain in Barysaŭ (c. 1917; Barysaŭ United Museum).',
		'categories': ('History of Barysaŭ', 'Barysaŭ', 'Berezina', '1917 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Борисов дорога пойма Березины',),
		'dedup_categories': ('History of Barysaŭ',),
	},
	{
		'idx': 43,
		'filename': 'Barysau long wooden drawbridge across the Berezina River (1917) - Barysau United Museum.jpg',
		'description_en': 'Historical panoramic photograph showing the wooden drawbridge spanning the Berezina River in Barysaŭ during spring high water (c. 1917; Barysaŭ United Museum).',
		'categories': ('History of Barysaŭ', 'Barysaŭ', 'Berezina', '1917 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Борисов разводной мост Березина 1917',),
		'dedup_categories': ('History of Barysaŭ',),
	},
	{
		'idx': 44,
		'filename': 'Barysau Minsk Street cobblestone road view (1917) - Barysau United Museum.jpg',
		'description_en': 'Historical photograph showing Minsk Street (ulitsa Minskaya) paved with cobblestones and flanked by wooden fences in Barysaŭ (c. 1917; Barysaŭ United Museum).',
		'categories': ('History of Barysaŭ', 'Barysaŭ', '1917 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Борисов улица Минская 1917',),
		'dedup_categories': ('History of Barysaŭ',),
	},
	{
		'idx': 45,
		'filename': 'Barysau district timber bridge construction during WWI (1917) - Barysau United Museum.jpg',
		'description_en': 'Historical photograph showing military engineers inspecting timber bridge construction across a river in the Barysaŭ district (c. 1917; Barysaŭ United Museum).',
		'categories': ('History of Barysaŭ', 'Barysaŭ', '1917 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Строительство моста Борисовщина 1917',),
		'dedup_categories': ('History of Barysaŭ',),
	},
	{
		'idx': 46,
		'filename': 'Stara-Barysau estate road through pine woods (1917) - Barysau United Museum.jpg',
		'description_en': 'Historical photograph showing a country road winding through pine forest near the Stara-Barysaŭ (Staro-Borisov) estate in the Barysaŭ district (c. 1917; Barysaŭ United Museum).',
		'categories': ('History of Barysaŭ', 'Barysaŭ', '1917 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Старо-Борисов дорога 1917',),
		'dedup_categories': ('History of Barysaŭ',),
	},

	# --- 2. Interwar Second Polish Republic Commercial Studio & School Photographs (6, PD-Poland) ---
	{
		'idx': 47,
		'filename': 'First Communion in St. Francis Xavier Cathedral Hrodna by Dominik Aneryk (1925) - Hrodna Museum of History of Religion.jpg',
		'description_en': 'Group photograph of children and Catholic priests celebrating First Communion in front of the Baroque high altar of St. Francis Xavier Cathedral (Fara Church) in Hrodna (Grodno, Second Polish Republic, 1925), mounted on studio passe-partout stamped "Polski Zakład Fotograficzny DOMINIKA ANERYKA, Grodno, ul. Skarbowa Nr. 10" without copyright notice (Hrodna State Museum of the History of Religion).',
		'categories': ('Interior of Church of Saint Francis Xavier, Hrodna', 'Church of Saint Francis Xavier, Hrodna', 'First Communion in Poland', 'Catholicism in Belarus', 'History of Hrodna', '1925 in Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Dominika Aneryka Grodno Fara', 'First Communion Hrodna 1925'),
		'dedup_categories': ('Interior of Church of Saint Francis Xavier, Hrodna',),
	},
	{
		'idx': 48,
		'filename': 'Lapienki primary school pupils near Hrodna by Dominik Aneryk (1926) - Hrodna Museum of History of Religion.jpg',
		'description_en': 'Group photograph of pupils and teachers of the public primary school in Łapienki village (Hrodna region, Second Polish Republic, 1926), mounted on embossed studio passe-partout stamped "Polski Zakład Fotograficzny DOMINIKA ANERYKA, Grodno, ul. Skarbowa Nr. 10" without copyright notice (Hrodna State Museum of the History of Religion).',
		'categories': ('History of Hrodna', 'Hrodna', 'Schools in Belarus', 'Schools in Poland', '1926 in Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Dominika Aneryka Lapienki', 'Лапенки школа 1926'),
		'dedup_categories': ('History of Hrodna',),
	},
	{
		'idx': 49,
		'filename': 'First Communion before the high altar of St. Francis Xavier Cathedral Hrodna by Dominik Aneryk (1929) - Hrodna Museum of History of Religion.jpg',
		'description_en': 'Group photograph of First Communion children and priests before the carved wooden Baroque altar of St. Francis Xavier Cathedral (Fara Church) in Hrodna (Grodno, Second Polish Republic, 1929), mounted on studio passe-partout stamped "Polski Zakład Fotograficzny DOMINIKA ANERYKA, Grodno, ul. Skarbowa Nr. 10" without copyright notice (Hrodna State Museum of the History of Religion).',
		'categories': ('Interior of Church of Saint Francis Xavier, Hrodna', 'Church of Saint Francis Xavier, Hrodna', 'First Communion in Poland', 'Catholicism in Belarus', 'History of Hrodna', '1929 in Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('First Communion Hrodna 1929 Aneryk',),
		'dedup_categories': ('Interior of Church of Saint Francis Xavier, Hrodna',),
	},
	{
		'idx': 50,
		'filename': 'Festive liturgical procession inside St. Francis Xavier Cathedral Hrodna by Dominik Aneryk (1929) - Hrodna Museum of History of Religion.jpg',
		'description_en': 'Photograph of a festive Catholic liturgical procession with girls in white dresses, priest, church banners, and Baroque side altar sculpture inside St. Francis Xavier Cathedral (Fara Church) in Hrodna (Grodno, Second Polish Republic, 1929), mounted on Art Nouveau embossed passe-partout stamped "Polski Zakład Fotograficzny DOMINIKA ANERYKA, Grodno, ul. Skarbowa Nr. 10" without copyright notice (Hrodna State Museum of the History of Religion).',
		'categories': ('Interior of Church of Saint Francis Xavier, Hrodna', 'Church of Saint Francis Xavier, Hrodna', 'Catholicism in Belarus', 'History of Hrodna', '1929 in Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Hrodna Fara procession 1929 Aneryk',),
		'dedup_categories': ('Interior of Church of Saint Francis Xavier, Hrodna',),
	},
	{
		'idx': 52,
		'filename': 'Cyzy primary school 4th-grade classes Viliejka County (1934) - Viliejka Museum.jpg',
		'description_en': 'Postcard-format group photograph of fourth-grade pupils of the primary school in Čyžy / Czyżew (Viliejka County, Wilno Voivodeship, Second Polish Republic, 1934), published without copyright notice (Viliejka Regional Museum of Local Lore).',
		'categories': ('Viliejka District', 'Schools in Belarus', 'Schools in Poland', '1934 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Чижевская начальная школа 1934',),
		'dedup_categories': ('Viliejka District',),
	},
	{
		'idx': 53,
		'file_override': 'downloads/batch68_historic_photos/053_cropped.jpg',
		'filename': 'Belarusian Gymnasium of Vilnia first graduating class tableau 1936-1937 by Fot. Wajsbord (1937) - Viliejka Museum.jpg',
		'description_en': 'Graduation tableau ("Віленская Беларуская Гімназія. Выпуск I-шы 1936/37 год") of the Belarusian Gymnasium of Vilnia bearing the Pahonia emblem, central views of the Basilian Gate and school corridor, and named portraits of director M. Ancukievič, faculty, and graduates (including Lavon Łuckievič), produced by "Fot. Wajsbord Wilno" without copyright notice (Viliejka Regional Museum of Local Lore).',
		'categories': ('Belarusian Gymnasium of Vilnia', '1937 in Vilnius', 'Schools in Belarus', 'Schools in Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Віленская Беларуская Гімназія 1936 1937', 'Belarusian Gymnasium Vilnia Wajsbord'),
		'dedup_categories': ('Belarusian Gymnasium of Vilnia',),
	},
]


def main() -> None:
	'''Run Batch 68 validation, cached higher-res Commons dedup, upload, and live audit.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	meta_path = Path('downloads/batch68_historic_photos/candidates_meta.json')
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

	receipts_path = Path('batch68_receipts.json')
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

		img_path = Path(item['file_override']) if item.get('file_override') else Path(m['file'])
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
		print(f'BATCH 68 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
		f'BATCH 68 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, '
		f'redlinks={len(redlinks)} {redlinks}, '
		f'dedup_cache=(cats={len(dedup_cache.get("categories", {}))}, '
		f'info={len(dedup_cache.get("imageinfo", {}))}, '
		f'hashes={len(dedup_cache.get("dhashes", {}))})',
		flush=True,
	)


if __name__ == '__main__':
	main()
