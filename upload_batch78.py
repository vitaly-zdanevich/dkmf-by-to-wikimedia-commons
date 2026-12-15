'''Upload Batch 78 (31 visually verified remaining WWI Caucasus Front & Imperial Russian Aviation photographic postcards, 1914-1916, from dkmf.by).

Completes the World War I Caucasus Front postcard archive of the Gomel Palace
and Park Ensemble (Гомельскі палацава-паркавы ансамбль), visually verified on
contact sheets as clean flat 2D scans of pre-1918 published photographic
postcards (skipping duplicates #17/#22, hazy #13/#31, and photographer-signed
#20):
- Imperial Russian WWI Aviation & Weather Service (6 items): Morane-Saulnier
  type monoplane in hangar, overturned monoplane, close-up of aircraft rotary
  engine, two crash wreckage scenes, and WWI meteorological station with three
  Stevenson screens, rain gauge, and pilot-balloon theodolite.
- Kars, Oltu, Ardasa & Trabzon (9 items): Kars Fortress Headquarters, Kars
  Fortress Aeronautical Company barracks, two views of Kars Citadel across the
  Kars River, ruins of Oltu Castle, road to Oltu, front-line trenches 400 paces
  from Ottoman positions, stuck military car near Ardasa (Torul), and interior
  of Santa Maria French Catholic Church in Trabzon (27 Sep 1916).
- Caucasus Front Military Transport & Camp Life (16 items): WWI military truck
  "Ш.С. 9", staff automobile with sentry box, soldiers with donkeys, railway
  engineers group, mountain tents, field wagons, and portrait postcards.

Supports `--dry-run`, SHA-1 deduplication, cached perceptual Commons higher-res
deduplication, incremental receipts in `batch78_receipts.json`, and a post-upload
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
	# --- 1. WWI Imperial Russian Aviation & Meteorological Service (6) ---
	{
		'idx': 1,
		'filename': 'Imperial Russian WWI monoplane inside wooden aircraft hangar on Caucasus Front (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing an Imperial Russian Air Service monoplane parked inside a timber-truss aircraft hangar on the Caucasus Front (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Aviation in the Russian Empire', 'Caucasus Campaign', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('самолет в ангаре 1915', 'Russian WWI aircraft hangar'),
		'dedup_categories': ('Aviation in the Russian Empire',),
	},
	{
		'idx': 7,
		'filename': 'Close-up of rotary engine on crashed WWI Imperial Russian aircraft on Caucasus Front (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing a close-up of the exposed rotary engine and nose wreckage of a crashed Imperial Russian aircraft on the Caucasus Front (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Aviation in the Russian Empire', 'Caucasus Campaign', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('поврежденный самолет Кавказ 1915',),
		'dedup_categories': ('Aviation in the Russian Empire',),
	},
	{
		'idx': 21,
		'filename': 'Overturned WWI Imperial Russian monoplane in meadow on Caucasus Front (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing a flipped, nose-down Imperial Russian Air Service monoplane resting upside-down on a grassy airfield on the Caucasus Front (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Aviation in the Russian Empire', 'Caucasus Campaign', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('перевернутый самолет 1915 Кавказ',),
		'dedup_categories': ('Aviation in the Russian Empire',),
	},
	{
		'idx': 23,
		'filename': 'Wreckage of crashed WWI Imperial Russian aircraft with soldier standing behind (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard depicting the shattered fuselage and engine wreckage of a crashed Imperial Russian aircraft with a soldier standing behind on the Caucasus Front (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Aviation in the Russian Empire', 'Caucasus Campaign', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('разбитый самолет 1915 Кавказ',),
		'dedup_categories': ('Aviation in the Russian Empire',),
	},
	{
		'idx': 36,
		'filename': 'Damaged WWI Imperial Russian biplane wreckage on field on Caucasus Front (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing the crumpled wings and tail wreckage of a crashed Imperial Russian aircraft lying in an open field on the Caucasus Front (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Aviation in the Russian Empire', 'Caucasus Campaign', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('упавший самолет Кавказ 1915',),
		'dedup_categories': ('Aviation in the Russian Empire',),
	},
	{
		'idx': 30,
		'filename': 'WWI Imperial Russian meteorological station with Stevenson screens, rain gauge and pilot-balloon theodolite (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing an Imperial Russian Army meteorological observation station on the Caucasus Front with three wooden Stevenson screens, a shielded rain gauge at left, and two aeronautical officers operating a pilot-balloon theodolite on a tripod (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Weather stations', 'Stevenson screen', 'Aviation in the Russian Empire', 'Caucasus Campaign', 'Imperial Russian Army'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('метеостанция Кавказ 1915', 'theodolite weather station 1915'),
		'dedup_categories': ('Stevenson screen', 'Weather stations'),
	},
	# --- 2. Kars, Oltu, Ardasa & Trabzon Landmarks (9) ---
	{
		'idx': 3,
		'filename': 'Imperial Russian soldiers at the Headquarters of Kars Fortress (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I group photographic postcard inscribed "У штаба Карской крепости" (At the Headquarters of Kars Fortress) showing eight Imperial Russian Army soldiers standing along a wooden picket fence (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('History of Kars', 'Kars Oblast', 'Caucasus Campaign', 'Imperial Russian Army'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('штаб Карской крепости 1915',),
		'dedup_categories': ('History of Kars',),
	},
	{
		'idx': 8,
		'filename': 'Wooden bridge over the Kars River below Kars Citadel (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing a timber lattice bridge crossing the Kars River with the stone fortifications of Kars Citadel visible on the rocky ridge at upper right (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Kars Castle', 'History of Kars', 'Kars Oblast', 'Bridges in Turkey', 'Caucasus Campaign'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Карс мост крепость 1915', 'Kars bridge 1915'),
		'dedup_categories': ('Kars Castle', 'History of Kars'),
	},
	{
		'idx': 11,
		'filename': 'Barracks of the Kars Fortress Aeronautical Company in Kars (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard inscribed "Вид Воздухоплават. рот" and on reverse "Вид Карской крепост. воздухоплават. роты. г. Карс К.И. Позняк" showing four soldiers overlooking the stone barracks of the Kars Fortress Aeronautical Company (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('History of Kars', 'Kars Oblast', 'Aviation in the Russian Empire', 'Caucasus Campaign', 'Imperial Russian Army'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Карской крепостной воздухоплавательной роты',),
		'dedup_categories': ('History of Kars',),
	},
	{
		'idx': 12,
		'filename': 'Imperial Russian soldiers in front-line trenches 400 paces from Ottoman positions on Caucasus Front (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard inscribed "В окопах передовой линии 400 шаг. от турок" (In the front-line trenches 400 paces from the Turks) depicting Imperial Russian soldiers resting on a mountain slope beside a canvas shelter tent (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Caucasus Campaign', 'Imperial Russian Army', 'World War I trench warfare', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('400 шагов от турок 1915',),
		'dedup_categories': ('Caucasus Campaign',),
	},
	{
		'idx': 19,
		'filename': 'Kars Citadel reflected in the Kars River (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing Kars Citadel crowning the rocky bluff above calm river waters and stone riverside buildings in Kars (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Kars Castle', 'History of Kars', 'Kars Oblast', 'Caucasus Campaign'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Kars Castle river 1915',),
		'dedup_categories': ('Kars Castle', 'History of Kars'),
	},
	{
		'idx': 25,
		'filename': 'Imperial Russian soldiers beneath the ruins of Oltu Castle on the WWI Caucasus Front (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard inscribed "развалины Ольтин. крепости" (Ruins of Oltu Fortress) showing a group of Imperial Russian Army soldiers including Kazimir Poznyak standing at the foot of the rocky hill topped by Oltu Castle (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Oltu', 'Caucasus Campaign', 'Imperial Russian Army', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Ольтинская крепость 1915', 'Oltu Castle 1915'),
		'dedup_categories': ('Oltu',),
	},
	{
		'idx': 27,
		'filename': 'Stuck Imperial Russian military automobile at forward position near Ardasa on Caucasus Front (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard inscribed "Застрявший автомобиль на передовой позиции у Ардоса" (Stuck automobile at the forward position near Ardasa/Torul) showing soldiers standing around a bogged-down military car against mountain peaks (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Caucasus Campaign', 'Imperial Russian Army', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Застрявший автомобиль Ардоса',),
		'dedup_categories': ('Caucasus Campaign',),
	},
	{
		'idx': 33,
		'filename': 'Imperial Russian soldiers seated on wooden bench on the road to Oltu (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I group photographic postcard inscribed "По дороге в Ольты" (On the road to Oltu) showing soldiers, including K. Poznyak in leather jacket and peaked cap, resting along a hillside timber bench (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Oltu', 'Caucasus Campaign', 'Imperial Russian Army', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('По дороге в Ольты 1915',),
		'dedup_categories': ('Oltu',),
	},
	{
		'idx': 35,
		'filename': 'Interior of Santa Maria French Catholic Church in Trabzon (27 September 1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard inscribed on reverse "Poznk Внутренность храма французского вправо ясли в Рождество Христово. Трапезунд 27 сентября" showing the sanctuary, altar, chandelier, and pews of the Santa Maria Catholic Church in Trabzon (Trebizond, 27 September 1916; Gomel Palace and Park Ensemble).',
		'categories': ('Churches in Trabzon', 'History of Trabzon', 'Roman Catholic churches in Turkey', 'Caucasus Campaign', '1916 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Santa Maria Trabzon 1916', 'Трапезунд костел 1916'),
		'dedup_categories': ('Churches in Trabzon', 'History of Trabzon'),
	},
	# --- 3. WWI Caucasus Front Transport, Barracks & Camp Life (16) ---
	{
		'idx': 2,
		'filename': 'Stone military barracks and horses on Caucasus Front plain with soldier K. Poznyak (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing Imperial Russian soldier K. Poznyak in the foreground before long stone military barracks, tethered horses, and low mountains on the Caucasus Front (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Caucasus Campaign', 'Imperial Russian Army', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('казармы Кавказ 1915',),
		'dedup_categories': ('Caucasus Campaign',),
	},
	{
		'idx': 4,
		'filename': 'Imperial Russian staff touring car and soldiers beside wooden observation booth on Caucasus Front (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard depicting an Imperial Russian military touring car with driver and officers alongside K. Poznyak, soldiers, and a raised wooden booth against forested hills on the Caucasus Front (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Caucasus Campaign', 'Imperial Russian Army', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('автомобиль Кавказ 1915 солдаты',),
		'dedup_categories': ('Caucasus Campaign',),
	},
	{
		'idx': 5,
		'filename': 'Three Imperial Russian soldiers resting in shade of WWI military truck Sh.S. 9 (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I oval-framed photographic postcard showing three Imperial Russian soldiers (K. Poznyak on the right) resting beside a supply truck stenciled "Ш.С. 9" on the Caucasus Front (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Military trucks of World War I', 'Military trucks of Russia', 'Caucasus Campaign', 'Imperial Russian Army'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('грузовик ШС 9 1915',),
		'dedup_categories': ('Military trucks of Russia',),
	},
	{
		'idx': 6,
		'filename': 'WWI commemorative lily-of-the-valley postcard with dual oval portrait medallions of K. Poznyak and woman (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I decorative composite postcard framing oval portraits of Imperial Russian soldier K. Poznyak and a woman beside a painted spray of lilies of the valley and forget-me-nots (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Postcards of the Russian Empire', 'Imperial Russian Army'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('открытка ландыши 1915',),
		'dedup_categories': ('Postcards of the Russian Empire',),
	},
	{
		'idx': 9,
		'filename': 'Two young men in Imperial Russian gymnasium uniforms portrait postcard (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'Early 20th-century photographic postcard depicting two young men wearing Imperial Russian gymnasium student uniforms beside a studio curtain (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Postcards of the Russian Empire', 'People of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('гимназисты 1915 открытка',),
		'dedup_categories': ('Postcards of the Russian Empire',),
	},
	{
		'idx': 10,
		'filename': 'Imperial Russian soldiers and local children riding white donkeys in Transcaucasia (c. 1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing Imperial Russian Army soldiers and two local children seated on white donkeys outside a stone courtyard wall in Transcaucasia (c. 1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Caucasus Campaign', 'South Caucasus', 'Imperial Russian Army', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('солдаты на ослах Кавказ 1915',),
		'dedup_categories': ('Caucasus Campaign',),
	},
	{
		'idx': 14,
		'filename': 'Three Imperial Russian soldiers shaking hands among boulders on Caucasus Front (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing three Imperial Russian soldiers (including Kazimir Poznyak) shaking hands between large rock outcrops on the Caucasus Front (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Caucasus Campaign', 'Imperial Russian Army', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('три солдата скалы Кавказ 1915',),
		'dedup_categories': ('Caucasus Campaign',),
	},
	{
		'idx': 15,
		'filename': 'Imperial Russian soldiers beside covered wagon and field awning on Caucasus Front (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing Imperial Russian soldiers resting beside a horse-drawn wagon and canvas awning amidst trees on the Caucasus Front (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Caucasus Campaign', 'Imperial Russian Army', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('солдаты телега Кавказ 1915',),
		'dedup_categories': ('Caucasus Campaign',),
	},
	{
		'idx': 16,
		'filename': 'Three Imperial Russian soldiers beside mountain pup tent on Caucasus Front (20 June 1915) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard dated 20 June 1915 on reverse showing three Imperial Russian Army soldiers including K. Poznyak beside a small canvas tent against rocky slopes on the Caucasus Front (1915; Gomel Palace and Park Ensemble).',
		'categories': ('Caucasus Campaign', 'Imperial Russian Army', '1915 in the Russian Empire', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('палатка горы Кавказ 1915',),
		'dedup_categories': ('Caucasus Campaign',),
	},
	{
		'idx': 18,
		'filename': 'Four Imperial Russian soldiers gathered around small table portrait postcard (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I studio photographic postcard showing four Imperial Russian Army soldiers (two seated, two standing) around a small cloth-covered table (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Imperial Russian Army', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('четыре солдата 1915 открытка',),
		'dedup_categories': ('Postcards of the Russian Empire',),
	},
	{
		'idx': 24,
		'filename': 'Two Imperial Russian officers seated on forest bench inscribed Me and my adjutant (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard inscribed on reverse "Я и мой адъютант, 16 г." (Me and my adjutant, 1916) showing two Imperial Russian officers seated on a rustic wooden bench against pine trees (1916; Gomel Palace and Park Ensemble).',
		'categories': ('Imperial Russian Army', '1916 in the Russian Empire', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Я и мой адъютант 1916',),
		'dedup_categories': ('Imperial Russian Army',),
	},
	{
		'idx': 26,
		'filename': 'Group of 18 Imperial Russian railway and engineering personnel with women outside stone building (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I group photographic postcard depicting 18 men and women outside a stone building in Transcaucasia; a man at upper left wears a peaked cap bearing the crossed axe-and-anchor emblem of Imperial Russian railway/communications troops (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Rail transport in the Russian Empire', 'People of the Russian Empire', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('групповой снимок Закавказье 1915',),
		'dedup_categories': ('Rail transport in the Russian Empire',),
	},
	{
		'idx': 28,
		'filename': 'Woman in dark dress standing beside carved studio pedestal real photo postcard (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'Early 20th-century real photo postcard sent during World War I depicting a woman in a dark dress standing beside a carved wooden studio pedestal (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Postcards of the Russian Empire', 'People of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('женщина в темном платье открытка 1915',),
		'dedup_categories': ('Postcards of the Russian Empire',),
	},
	{
		'idx': 29,
		'filename': 'Three Imperial Russian soldiers resting in garden postcard dated 1 November 1915 - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard dated 1 November 1915 on reverse showing three Imperial Russian soldiers including Kazimir Poznyak resting outdoors in a wooded park (1915; Gomel Palace and Park Ensemble).',
		'categories': ('Caucasus Campaign', 'Imperial Russian Army', '1915 in the Russian Empire', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Позняк 1915 открытка',),
		'dedup_categories': ('Caucasus Campaign',),
	},
	{
		'idx': 32,
		'filename': 'Five Imperial Russian soldiers beside mountain pup tent in Transcaucasia (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard inscribed "В горах Закавказья" (In the mountains of Transcaucasia) showing five Imperial Russian soldiers seated beside a small canvas tent with K. Poznyak raising his cap (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Caucasus Campaign', 'South Caucasus', 'Imperial Russian Army', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('В горах Закавказья палатка 1915',),
		'dedup_categories': ('Caucasus Campaign',),
	},
	{
		'idx': 34,
		'filename': 'Tree-lined public park avenue in Transcaucasia during WWI (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing a shaded tree-lined public park walkway with streetlamp and strolling soldiers in Transcaucasia (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('South Caucasus', 'Caucasus Campaign', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('парк Закавказье 1915',),
		'dedup_categories': ('Caucasus Campaign',),
	},
]


def main() -> None:
	'''Run Batch 78 validation, deduplication, Commons upload, and live audit.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	base = Path('downloads/batch78_wwi_caucasus_rem')
	meta_by_idx = {
		m['idx']: m
		for m in json.loads((base / 'candidates_meta.json').read_text(encoding='utf-8'))
	}
	receipts_path = Path('batch78_receipts.json')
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

		summary = f'Upload public domain 2D WWI photographic postcard ({dims_tag}) from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
		print(f'BATCH 78 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
		f'BATCH 78 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, '
		f'redlinks={len(redlinks)} {redlinks}, '
		f'dedup_cache=(cats={len(dedup_cache.get("categories", {}))}, '
		f'info={len(dedup_cache.get("imageinfo", {}))}, '
		f'hashes={len(dedup_cache.get("dhashes", {}))})',
		flush=True,
	)


if __name__ == '__main__':
	main()
