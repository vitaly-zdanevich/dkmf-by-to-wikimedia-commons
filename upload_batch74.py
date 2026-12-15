'''Upload Batch 74 (27 visually verified interwar Second Polish Republic photographs & Polotsk 1901-1917 postcards from dkmf.by).

Covers:
- 24 interwar Second Polish Republic photographs under PD-Poland (zero copyright
  notices, 1920-1939), including 12 high-resolution >= 800 px prints up to
  1080x705 px:
  - 5 Polish Border Protection Corps (KOP) photographs from Ivianiec (soldiers
    with violins/mandolins, group in uniform, with local families, military
    bandsmen with brass horns, and corporal portrait)
  - Ivianiec ethnographic photographs (1930 village wedding with cymbaly,
    accordion & violin; 1929 wedding party before patterned rug; 1936 wedding
    couple; stonemasons building rubble-stone wall; young girl spinning flax
    with distaff & spindle beside handwoven bedspread; 1929 portrait)
  - 1938 Klieck schoolchildren and teachers by Fotograf A. Łukasik (965x640) &
    former Klieck Belarusian Gymnasium pupil Mikalaj Kazuščyk
  - Interwar Niasviž volunteer fire brigade on ladders and roof by M. Fajans
  - Interwar Polesie youth portrait in Motaĺ by Aliaksiej Miniuk (720x1083)
  - Interwar Hrodna & Maladziečna studio family and wedding portraits (Chonowicz,
    Beineson, Grossman, Rubinshtein, Chomul, Hrodna wedding 720x894)
- 3 pre-1918 Polotsk printed postcards (1901-1917, PD-US-expired + PD-Belarus):
  - Polotsk railway bridge across the Western Dvina River (817x511, M. M. Livshits)
  - Saviour and Saint Euphrosyne Monastery gatehouse belfry in Polotsk
  - Upper Castle, Saint Sophia Cathedral, and Basilian Monastery in Polotsk

Supports `--dry-run`, SHA-1 deduplication, cached perceptual Commons higher-res
deduplication, incremental receipts in `batch74_receipts.json`, and a post-upload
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
	# --- 1. Interwar Second Polish Republic Photographs (24, PD-Poland) ---
	{
		'idx': 1,
		'filename': 'Alena Ausiukievic of Malinauscyna portrait by Wulf Chonowicz (1930s) - Minsk Regional Museum.jpg',
		'description_en': 'Interwar studio portrait by Wulf Chonowicz (Second Polish Republic, 1930s, no copyright notice) of Alena Iosifaŭna Aŭsiukievič from Malinaŭščyna holding flowers (Minsk Regional Museum of Local Lore).',
		'categories': ('History of Maladziečna', '1939 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Авсюкевич Елена Chonowicz',),
		'dedup_categories': ('History of Maladziečna',),
	},
	{
		'idx': 2,
		'filename': 'Ausiukievic family studio portrait by N Beineson (1930s) - Minsk Regional Museum.jpg',
		'description_en': 'Interwar studio family portrait by N. Beineson (Second Polish Republic, 1930s, no copyright notice) showing Iosif and Yuliya Aŭsiukievič with daughter Alena and two sons (Minsk Regional Museum of Local Lore).',
		'categories': ('History of Maladziečna', '1939 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Семья Авсюкевичей Бейнесон',),
		'dedup_categories': ('History of Maladziečna',),
	},
	{
		'idx': 3,
		'filename': 'Mikalaj Kazuscyk former student of Klieck Belarusian Gymnasium (1930s) - Klieck Museum.jpg',
		'description_en': 'Interwar studio portrait of Mikalaj Maksimaŭič Kazuščyk, former student of the Klieck Belarusian Gymnasium (Second Polish Republic, 1930s, no copyright notice; Museum of the History of Klieččyna).',
		'categories': ('History of Klieck', 'Klieck', '1939 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Казущик Николай Клецкой гимназии',),
		'dedup_categories': ('Klieck',),
	},
	{
		'idx': 4,
		'filename': 'Schoolchildren and teachers in Klieck by Fotograf A Lukasik (1920-1938) - Klieck Museum.jpg',
		'description_en': 'Interwar group photograph by Fotograf A. Łukasik (Second Polish Republic, 1920-1938, no copyright notice) showing school pupils and teachers in Klieck (Museum of the History of Klieččyna).',
		'categories': ('History of Klieck', 'Klieck', 'Schools in Belarus', '1938 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Lukasik Kleck children',),
		'dedup_categories': ('Klieck',),
	},
	{
		'idx': 5,
		'filename': 'Volunteer fire brigade on ladders and roof of brick firehouse in Niasviz by M Fajans (1921-1939) - Niasviz Museum.jpg',
		'description_en': 'Interwar photograph attributed to M. Fajans (Nieśwież, Second Polish Republic, 1921-1939, no copyright notice) showing uniformed firefighters on ladders, roof, and beside a horse-drawn pump wagon outside a brick firehouse in Niasviž (Niasviž Historical and Local Lore Museum).',
		'categories': ('Firefighting in Belarus', 'Firefighters of Poland', 'Firefighters', 'History of Niasviž', 'Niasviž', '1939 in Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Пожарные Несвиж Фаянс', 'Nieswiez straz pozarna'),
		'dedup_categories': ('History of Niasviž', 'Firefighting in Belarus'),
	},
	{
		'idx': 6,
		'filename': 'Alena Ausiukievic full-length studio portrait by Moryc Grossman (1930s) - Minsk Regional Museum.jpg',
		'description_en': 'Interwar full-length studio portrait by Moryc Grossman (Second Polish Republic, 1930s, no copyright notice) of Alena Iosifaŭna Aŭsiukievič wearing a cloche hat and coat (Minsk Regional Museum of Local Lore).',
		'categories': ('History of Maladziečna', '1939 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Авсюкевич Гросман',),
		'dedup_categories': ('History of Maladziečna',),
	},
	{
		'idx': 7,
		'filename': 'Polish Border Protection Corps (KOP) soldiers playing violin and mandolin near Ivianiec (1930s) - Ivianiec Museum.jpg',
		'description_en': 'Interwar candid photograph of Polish Border Protection Corps (Korpus Ochrony Pogranicza) soldiers playing violin and mandolin outdoors near Ivianiec (Second Polish Republic, 1930s, no copyright notice; Ivianiec Museum of Traditional Culture).',
		'categories': ('Border Protection Corps', 'History of Ivianiec', 'Ivianiec', '1939 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('KOP Iwieniec musicians',),
		'dedup_categories': ('Border Protection Corps',),
	},
	{
		'idx': 8,
		'filename': 'Four Polish Border Protection Corps soldiers in Ivianiec (1920-1929) - Ivianiec Museum.jpg',
		'description_en': 'Interwar group photograph of four uniformed Polish soldiers (Border Protection Corps / Polish Army) posing outdoors in Ivianiec (Second Polish Republic, 1920-1929, no copyright notice; Ivianiec Museum of Traditional Culture).',
		'categories': ('Border Protection Corps', 'History of Ivianiec', 'Ivianiec', '1929 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Военные Ивенец 1929',),
		'dedup_categories': ('History of Ivianiec',),
	},
	{
		'idx': 9,
		'filename': 'Traditional village wedding with cymbaly, accordion and violin musicians in Ivianiec (1930) - Ivianiec Museum.jpg',
		'description_en': 'Interwar ethnographic group photograph of a traditional Belarusian village wedding in Ivianiec with folk musicians playing hammered dulcimer (cymbaly), accordion, and violin in the foreground (Second Polish Republic, 1930, no copyright notice; Ivianiec Museum of Traditional Culture).',
		'categories': ('History of Ivianiec', 'Ivianiec', '1930 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Свадьба Ивенец цимбалы 1930',),
		'dedup_categories': ('History of Ivianiec',),
	},
	{
		'idx': 10,
		'filename': 'Polish Border Protection Corps (KOP) soldiers with local families in Ivianiec (1930s) - Ivianiec Museum.jpg',
		'description_en': 'Interwar group photograph of Polish Border Protection Corps (KOP) soldiers posing outdoors with local women and a small child in Ivianiec (Second Polish Republic, 1930s, no copyright notice; Ivianiec Museum of Traditional Culture).',
		'categories': ('Border Protection Corps', 'History of Ivianiec', 'Ivianiec', '1939 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('KOP Iwieniec family',),
		'dedup_categories': ('Border Protection Corps',),
	},
	{
		'idx': 11,
		'filename': 'Stonemasons building a rubble-stone wall in Ivianiec (1920-1939) - Ivianiec Museum.jpg',
		'description_en': 'Interwar documentary photograph showing five stonemasons with masonry tools standing beside a newly constructed rubble-stone wall in Ivianiec (Second Polish Republic, 1920-1939, no copyright notice; Ivianiec Museum of Traditional Culture).',
		'categories': ('Stonemasons', 'History of Ivianiec', 'Ivianiec', '1939 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Каменщики Ивенец',),
		'dedup_categories': ('History of Ivianiec',),
	},
	{
		'idx': 12,
		'filename': 'Wedding couple portrait in Ivianiec (1936) - Ivianiec Museum.jpg',
		'description_en': 'Interwar full-length wedding photograph of a bride in white dress and veil and groom in dark suit in Ivianiec (Second Polish Republic, 1936, no copyright notice; Ivianiec Museum of Traditional Culture).',
		'categories': ('History of Ivianiec', 'Ivianiec', '1936 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Молодые Ивенец 1936',),
		'dedup_categories': ('History of Ivianiec',),
	},
	{
		'idx': 13,
		'filename': 'Girl spinning flax with distaff and spindle beside handwoven bedspread in Ivianiec (1920-1939) - Ivianiec Museum.jpg',
		'description_en': 'Interwar ethnographic photograph showing a young girl seated at a wooden distaff spinning flax thread with a hand spindle beside a bed covered with a traditional patterned handwoven Belarusian bedspread in Ivianiec (Second Polish Republic, 1920-1939, no copyright notice; Ivianiec Museum of Traditional Culture).',
		'categories': ('History of Ivianiec', 'Ivianiec', '1939 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Мастерица Ивенец прялка',),
		'dedup_categories': ('History of Ivianiec',),
	},
	{
		'idx': 14,
		'filename': 'Polish Border Protection Corps (KOP) military bandsmen with brass instruments and women in Ivianiec (1930s) - Ivianiec Museum.jpg',
		'description_en': 'Interwar group photograph showing two uniformed Polish Border Protection Corps (KOP) soldiers with two women holding brass horns and a child in Ivianiec (Second Polish Republic, 1930s, no copyright notice; Ivianiec Museum of Traditional Culture).',
		'categories': ('Border Protection Corps', 'History of Ivianiec', 'Ivianiec', '1939 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('KOP Iwieniec horns',),
		'dedup_categories': ('Border Protection Corps',),
	},
	{
		'idx': 15,
		'filename': 'Polish Border Protection Corps corporal and young woman in Ivianiec (1930s) - Ivianiec Museum.jpg',
		'description_en': 'Interwar studio portrait of a uniformed Polish Border Protection Corps (KOP) corporal standing beside a young woman in Ivianiec (Second Polish Republic, 1930s, no copyright notice; Ivianiec Museum of Traditional Culture).',
		'categories': ('Border Protection Corps', 'History of Ivianiec', 'Ivianiec', '1939 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('KOP Iwieniec portrait',),
		'dedup_categories': ('Border Protection Corps',),
	},
	{
		'idx': 16,
		'filename': 'Wedding party gathered before patterned Belarusian woven wall rug in Ivianiec (1920-1929) - Ivianiec Museum.jpg',
		'description_en': 'Interwar ethnographic photograph framed in a decorative border showing a bride, groom, and wedding guests gathered before a traditional patterned woven wall tapestry in Ivianiec (Second Polish Republic, 1920-1929, no copyright notice; Ivianiec Museum of Traditional Culture).',
		'categories': ('History of Ivianiec', 'Ivianiec', '1929 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Свадьба Ивенец 1929',),
		'dedup_categories': ('History of Ivianiec',),
	},
	{
		'idx': 17,
		'filename': 'Child portrait Tamarachka in Hrodna by M A Rubinshtein (4 March 1928) - Maksim Bahdanovic Museum.jpg',
		'description_en': 'Interwar studio portrait dated 4 March 1928 by M. A. Rubinshtein (Second Polish Republic, no copyright notice) depicting a three-year-old girl in a white dress (Maksim Bahdanovič Literary Museum).',
		'categories': ('History of Hrodna', '1928 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Тамарочка Рубинштейн 1928',),
		'dedup_categories': ('History of Hrodna',),
	},
	{
		'idx': 18,
		'filename': 'Young girl on wooden sled by I Chomul (27 March 1932) - Maksim Bahdanovic Museum.jpg',
		'description_en': 'Interwar studio portrait dated 27 March 1932 by I. Chomul (Second Polish Republic, no copyright notice) showing a small girl seated on a wooden sled (Maksim Bahdanovič Literary Museum).',
		'categories': ('1932 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Хомуль 1932',),
		'dedup_categories': ('1932 in Belarus',),
	},
	{
		'idx': 19,
		'filename': 'Polesie rural youth in traditional shirts against painted folk backdrop in Motal by Aliaksiej Miniuk (1930s) - Motal Museum.jpg',
		'description_en': 'Interwar ethnographic studio photograph by village photographer Aliaksiej Andrejevič Miniuk in Motaĺ (Polesie, Second Polish Republic, 1930s, no copyright notice) showing four rural youths wearing traditional linen shirts against a hand-painted nature backdrop (Motaĺ Folk Art Museum).',
		'categories': ('Motaĺ', 'Ivanava District', 'Traditional clothing of Belarus', '1939 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Мінюк Моталь 1930', 'Motal Miniuk'),
		'dedup_categories': ('Motaĺ',),
	},
	{
		'idx': 20,
		'filename': 'Portrait of a woman in Ivianiec (1920-1929) - Ivianiec Museum.jpg',
		'description_en': 'Interwar studio portrait of a woman wearing a dark dress with white collar and beaded necklace in Ivianiec (Second Polish Republic, 1920-1929, no copyright notice; Ivianiec Museum of Traditional Culture).',
		'categories': ('History of Ivianiec', 'Ivianiec', '1929 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Женщина Ивенец 1929',),
		'dedup_categories': ('History of Ivianiec',),
	},
	{
		'idx': 21,
		'filename': 'Jadwiga Szulcowa with children Ewa and Wladyslaw in Hrodna (1930s) - Hrodna Historical Museum.jpg',
		'description_en': 'Interwar family portrait of Jadwiga Szulcowa (née Czartkowska) with her daughter Ewa and son Władysław in Hrodna (Second Polish Republic, 1930s, no copyright notice; Hrodna State Historical and Archaeological Museum).',
		'categories': ('History of Hrodna', 'Hrodna', '1939 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Шульцова Ядвига Гродно',),
		'dedup_categories': ('History of Hrodna',),
	},
	{
		'idx': 22,
		'filename': 'Wedding portrait of Tacciana Chmialnickaja and Aliaksandr Prymanka in Hrodna (5 February 1939) - Hrodna Historical Museum.jpg',
		'description_en': 'Interwar salon wedding photograph dated 5 February 1939 of Hrodna residents Tacciana Chmiaĺnickaja and Aliaksandr Prymanka (Second Polish Republic, no copyright notice; Hrodna State Historical and Archaeological Museum).',
		'categories': ('History of Hrodna', 'Hrodna', '1939 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Хмельницкой Гродно 1939',),
		'dedup_categories': ('History of Hrodna',),
	},
	{
		'idx': 23,
		'filename': 'Volha Hierasimava with son Aliaksiej and toy car in Hrodna (1920-1939) - Hrodna Historical Museum.jpg',
		'description_en': 'Interwar salon postcard portrait showing Volha Hierasimava with her young son Aliaksiej and a toy automobile in Hrodna (Second Polish Republic, 1920-1939, no copyright notice; Hrodna State Historical and Archaeological Museum).',
		'categories': ('History of Hrodna', 'Hrodna', '1939 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Герасимова Ольга Гродно',),
		'dedup_categories': ('History of Hrodna',),
	},
	{
		'idx': 24,
		'filename': 'Newlywed couple in bridal attire in Hrodna (1920-1929) - Hrodna Historical Museum.jpg',
		'description_en': 'Interwar studio wedding portrait mounted on passe-partout showing a newlywed couple in bridal dress and suit in Hrodna (Second Polish Republic, 1920-1929, no copyright notice; Hrodna State Historical and Archaeological Museum).',
		'categories': ('History of Hrodna', 'Hrodna', '1929 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Молодые в брачном наряде Гродно',),
		'dedup_categories': ('History of Hrodna',),
	},

	# --- 2. Pre-1918 Polotsk Postcards (3, PD-US-expired + PD-Belarus) ---
	{
		'idx': 27,
		'filename': 'Polotsk Saviour and Saint Euphrosyne Monastery gatehouse belfry postcard (1901-1917) - Polotsk Museum.jpg',
		'description_en': 'Pre-1918 Russian Empire postcard titled "Полоцкъ. Спасо-Евфросиньевскій монастырь" showing the entrance gatehouse belfry and churches of the Saviour and Saint Euphrosyne Monastery in Polotsk (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('History of Polack', 'Polotsk', 'Postcards of Belarus', '1917 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Полоцк Спасо-Евфросиньевский монастырь открытка', 'Polotsk Euphrosyne postcard'),
		'dedup_categories': ('History of Polack',),
	},
	{
		'idx': 28,
		'filename': 'Polotsk railway truss bridge across Western Dvina River postcard by M M Livshits (1901-1917) - Polotsk Museum.jpg',
		'description_en': 'Pre-1918 Russian Empire postcard titled "Полоцкъ. Мостъ Черезъ Рѣку З-Двины" published by M. M. Livshits stationery shop, showing the steel-truss railway bridge across the Western Dvina (Daugava) River in Polotsk (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('History of Polack', 'Polotsk', 'Postcards of Belarus', '1917 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Полоцк Мост Через Реку Двины открытка', 'Polotsk bridge Dvina postcard'),
		'dedup_categories': ('History of Polack',),
	},
	{
		'idx': 29,
		'filename': 'Polotsk Upper Castle, Saint Sophia Cathedral and Basilian Monastery postcard (1901-1917) - Polotsk Museum.jpg',
		'description_en': 'Pre-1918 Russian Empire postcard titled "Полоцкъ. Верхній Замокъ, Софійскій Соборъ" showing Saint Sophia Cathedral and the former Basilian Monastery rising above the Western Dvina River in Polotsk (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('History of Polack', 'Polotsk', 'Postcards of Belarus', '1917 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Полоцк Верхний Замок Софийский Собор открытка', 'Polotsk Sophia Cathedral postcard'),
		'dedup_categories': ('History of Polack',),
	},
]


def _load_pool(meta_path: Path) -> dict[int, dict[str, Any]]:
	'''Load downloaded Batch 74 candidate metadata keyed by integer index.'''
	rows = json.loads(meta_path.read_text(encoding='utf-8'))
	return {int(r['idx']): r for r in rows}


def main() -> None:
	'''Run Batch 74 dry-run validation or live Wikimedia Commons upload + audit.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	pool = _load_pool(Path('downloads/batch74_interwar_poland_polotsk/candidates_meta.json'))

	all_cats = sorted({DKMF_COMMON_CATEGORY, *(c for item in ITEMS for c in item['categories'])})
	missing_cats: list[str] = []
	for cat_name in all_cats:
		cat_page = pywikibot.Category(commons_site, f'Category:{cat_name}')
		if not cat_page.exists() or cat_page.isCategoryRedirect():
			missing_cats.append(cat_name)
	if missing_cats:
		raise RuntimeError(f'Missing or redirected Commons categories: {missing_cats}')

	receipts_path = Path('batch74_receipts.json')
	receipts: list[dict[str, Any]] = json.loads(receipts_path.read_text(encoding='utf-8')) if receipts_path.exists() else []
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

		summary = f'Upload public domain 2D historical photograph or postcard ({dims_tag}) from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
		print(f'BATCH 74 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
		f'BATCH 74 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, '
		f'redlinks={len(redlinks)} {redlinks}, '
		f'dedup_cache=(cats={len(dedup_cache.get("categories", {}))}, '
		f'info={len(dedup_cache.get("imageinfo", {}))}, '
		f'hashes={len(dedup_cache.get("dhashes", {}))})',
		flush=True,
	)


if __name__ == '__main__':
	main()
