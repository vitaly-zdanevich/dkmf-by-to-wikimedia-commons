'''Upload Batch 75 (34 visually verified WWI Caucasus Front & European photographic postcards, 1914-1916, from dkmf.by).

All 34 items come from the World War I postcard archive of the Gomel Palace and
Park Ensemble (Гомельскі палацава-паркавы ансамбль), visually verified on
contact sheets (and full-resolution check for #04 Zolochiv) as crisp flat 2D
scans of pre-1918 published photographic postcards:
- European & Baltic Postcards (4 items): trilingual Libau/Liepāja bathhouse
  postcard, 1915 Lviv multi-view postcard, Rhine Falls postcard ("21563 Der
  Rheinfall"), and bilingual Polish/German Zolochiv Catholic Church & k.k.
  District Office postcard.
- Caucasus Front Landmarks & Ethnography (11 items): 640x1039 mountain aul on
  the road to Kağızman (1915), stone mosque, Black Sea coastal towns,
  Sarıkamış barracks gate, cliffs of Transcaucasia, Caucasus farmers plowing
  with oxen, traditional Caucasus dress groups, and Kars Oblast mountains.
- Imperial Russian Army Logistics, Transport & Training (19 items): July 1915
  narrow-gauge railway near Kars, winter military square formation, mountain
  obstacle & prone rifle maneuvers, WWI field hospital with wheeled stretchers,
  railway-station troop farewells with military brass band, Eastern Orthodox
  cross processions over river bridge, 1914 departure-to-battle obelisk rally,
  winter mountain supply convoy, WWI military trucks (border checkpoint, road
  to Karaurgan 1915, trip to Oltu), Pratt truss bridge, Stevenson-screen
  weather station, tent camp, and land mine (fugas) explosion.

Supports `--dry-run`, SHA-1 deduplication, cached perceptual Commons higher-res
deduplication, incremental receipts in `batch75_receipts.json`, and a post-upload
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
	# --- 1. European & Baltic Pre-1918 Postcards (4) ---
	{
		'idx': 1,
		'filename': 'Libau (Liepaja) Herren-Kaltbad trilingual postcard (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'Pre-1918 trilingual postcard of Libau (Liepāja, Courland Governorate, Russian Empire) depicting the men\'s cold bathhouse ("Gruss aus Libau / Приветъ изъ Либавы / Das Herren-Kaltbad", 1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Postcards of Liepāja', 'History of Liepāja', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Herren-Kaltbad Libau', 'Gruss aus Libau'),
		'dedup_categories': ('Postcards of Liepāja',),
	},
	{
		'idx': 2,
		'filename': 'Lviv multi-view postcard dated 20 May 1915 - Gomel Palace Museum.jpg',
		'description_en': 'World War I multi-view postcard of Lviv (Lemberg, Austria-Hungary) with reverse inscription dated 20 May 1915 (Gomel Palace and Park Ensemble).',
		'categories': ('Postcards of Lviv', '1915 in Austria-Hungary', 'Postcards of Austria-Hungary'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
		'dedup_queries': ('Lviv postcard 1915', 'Lemberg postcard 1915'),
		'dedup_categories': ('Postcards of Lviv',),
	},
	{
		'idx': 3,
		'filename': 'Rhine Falls (Der Rheinfall No. 21563) early 20th-century postcard - Gomel Palace Museum.jpg',
		'description_en': 'Early 20th-century photographic postcard of the Rhine Falls captioned "21563 Der Rheinfall" (c. 1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Rhine Falls', 'Postcards of Switzerland'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
		'dedup_queries': ('21563 Der Rheinfall', 'Der Rheinfall postcard'),
		'dedup_categories': ('Rhine Falls',),
	},
	{
		'idx': 4,
		'filename': 'Zolochiv (Zloczow) Catholic Church and k.k. District Office bilingual postcard (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'Pre-1918 bilingual Polish and German postcard of Zolochiv (Złoczów, Kingdom of Galicia and Lodomeria, Austria-Hungary) showing the Assumption of Mary Catholic Church and k.k. District Office ("Złoczów — Kościół i c. k. Starostwo / Zloczow — Kirche k. k. Bezirkshauptmannschaft", c. 1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Postcards of Zolochiv', 'History of Zolochiv', 'Churches in Zolochiv', 'Postcards of Austria-Hungary'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
		'dedup_queries': ('Zloczow Starostwo', 'Zolochiv church postcard'),
		'dedup_categories': ('Postcards of Zolochiv', 'History of Zolochiv'),
	},
	# --- 2. Caucasus Front Landmarks, Towns & Ethnography (11) ---
	{
		'idx': 5,
		'filename': 'Stone mosque surrounded by trees on the WWI Caucasus Front (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard depicting a domed stone mosque surrounded by trees on the Caucasus Front (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Mosques in Turkey', 'Caucasus Campaign', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('mosque Caucasus Campaign 1915',),
		'dedup_categories': ('Caucasus Campaign',),
	},
	{
		'idx': 6,
		'filename': 'Mountain aul on the road to Kagizman with local residents, oxen and Imperial Russian soldier (1915) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard inscribed "По дороге Кагызман 1915 г." (On the road to Kağızman, 1915), showing a stone mountain aul dwelling with local residents on the flat roof, an Imperial Russian Army soldier (presumably K. I. Poznyak), carts, two oxen, and rugged cliffs behind (Kars Oblast, Russian Empire; Gomel Palace and Park Ensemble).',
		'categories': ('Kağızman', 'Kars Oblast', 'Caucasus Campaign', 'Imperial Russian Army', '1915 in the Russian Empire', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Кагызман 1915', 'Kagizman 1915'),
		'dedup_categories': ('Kağızman', 'Kars Oblast'),
	},
	{
		'idx': 8,
		'filename': 'Black Sea coastal town and harbor bay on the WWI Caucasus Front (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing a panorama of a Black Sea coastal town and harbor bay on the Caucasus Front (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Black Sea', 'Caucasus Campaign', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Black Sea coast Caucasus 1915',),
		'dedup_categories': ('Caucasus Campaign',),
	},
	{
		'idx': 18,
		'filename': 'Imperial Russian soldiers at stone barracks gate beneath Russian tricolor in Sarikamis (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I group photographic postcard inscribed "Поездка по Закавказью по Сорокомыш..." showing Imperial Russian Army soldiers lined along a fence and stone barracks gate flying the Russian tricolor in the Sarıkamış area of Transcaucasia (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Sarıkamış', 'Caucasus Campaign', 'Imperial Russian Army', 'South Caucasus', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Sarikamis Russian soldiers 1915', 'Сарыкамыш 1915'),
		'dedup_categories': ('Sarıkamış', 'Caucasus Campaign'),
	},
	{
		'idx': 19,
		'filename': 'Imperial Russian soldiers and women beneath rock cliffs of Transcaucasia (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard inscribed "Скалы Закавказья" (Cliffs of Transcaucasia) showing soldiers in uniform and women standing below towering rock cliffs in the Caucasus (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('South Caucasus', 'Caucasus Campaign', 'Imperial Russian Army', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Скалы Закавказья 1915',),
		'dedup_categories': ('Caucasus Campaign',),
	},
	{
		'idx': 21,
		'filename': 'Caucasus farmers plowing stony field with oxen and horses during WWI (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I ethnographic photographic postcard depicting local farmers in the Caucasus working a stony field with oxen and horses (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Plowing with oxen', 'Peoples of the Caucasus', 'History of the Caucasus', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('plowing oxen Caucasus 1915',),
		'dedup_categories': ('Peoples of the Caucasus',),
	},
	{
		'idx': 22,
		'filename': 'Hillside town seen from water with rowboat on the WWI Caucasus Front (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing a hillside town with stone buildings beneath mountains seen from the water with a rowboat in the foreground (Caucasus Front, 1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Caucasus Campaign', 'South Caucasus', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Caucasus town rowboat 1915',),
		'dedup_categories': ('Caucasus Campaign',),
	},
	{
		'idx': 24,
		'filename': 'Local inhabitants in traditional Caucasus dress and two Imperial Russian soldiers near pier (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing local women and men in traditional Caucasus dress seated on a square with two Imperial Russian soldiers beside a barrel in front of stone buildings and a pier (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Peoples of the Caucasus', 'Caucasus Campaign', 'Imperial Russian Army', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Peoples of the Caucasus Russian soldiers 1915',),
		'dedup_categories': ('Peoples of the Caucasus',),
	},
	{
		'idx': 25,
		'filename': 'Families in traditional dress in the Caucasus during WWI (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I ethnographic group photographic postcard depicting local men, women, and children in traditional Caucasus dress (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Peoples of the Caucasus', 'History of the Caucasus', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Caucasus families traditional dress 1915',),
		'dedup_categories': ('Peoples of the Caucasus',),
	},
	{
		'idx': 31,
		'filename': 'Mountain road and stone river bridge panorama on the WWI Caucasus Front (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard taken from a mountain ridge showing a winding road, stone bridge over a river, and scattered buildings on the Caucasus Front (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Bridges in Turkey', 'Caucasus Campaign', 'South Caucasus', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Caucasus mountain bridge 1915',),
		'dedup_categories': ('Caucasus Campaign',),
	},
	{
		'idx': 38,
		'filename': 'Imperial Russian soldiers seated on rocks in Kars Oblast mountains (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard inscribed "В горах Закавказья, Карской обл." (In the mountains of Transcaucasia, Kars Oblast) depicting Imperial Russian soldiers resting on rocky mountain slopes (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Kars Oblast', 'Caucasus Campaign', 'Imperial Russian Army', 'South Caucasus', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Карской области солдаты 1915', 'Kars Oblast soldiers 1915'),
		'dedup_categories': ('Kars Oblast', 'Caucasus Campaign'),
	},
	# --- 3. Imperial Russian Army Logistics, Transport, Training & Operations (19) ---
	{
		'idx': 9,
		'filename': 'Military narrow-gauge railway and timber bridge near Kars (27 July 1915) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing a military narrow-gauge railway line, timber overpass bridge, wooden buildings, and an Imperial Russian soldier on the left; reverse inscribed "К.К.В.Р. гор Карс 27/7 1915 г. К.И. Позняк" (Kars, 27 July 1915; Gomel Palace and Park Ensemble).',
		'categories': ('Narrow gauge railways in Turkey', 'Narrow gauge railways in Russia', 'History of Kars', 'Kars Oblast', 'Caucasus Campaign', '1915 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('narrow gauge Kars 1915', 'узкоколейка Карс 1915'),
		'dedup_categories': ('History of Kars', 'Narrow gauge railways in Turkey'),
	},
	{
		'idx': 10,
		'filename': 'Imperial Russian regiment formation on town square before Orthodox church on Caucasus Front (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing an Imperial Russian Army regiment drawn up in formation on a square in front of an Eastern Orthodox church and mountain backdrop on the Caucasus Front (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Caucasus Campaign', 'Imperial Russian Army', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Russian regiment Caucasus church 1915',),
		'dedup_categories': ('Caucasus Campaign',),
	},
	{
		'idx': 11,
		'filename': 'Imperial Russian Army mountain obstacle training maneuvers on Caucasus Front (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard depicting Imperial Russian Army soldiers conducting field obstacle-crossing maneuvers in mountainous terrain on the Caucasus Front (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('World War I military training', 'Caucasus Campaign', 'Imperial Russian Army', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Russian military training Caucasus 1915',),
		'dedup_categories': ('World War I military training',),
	},
	{
		'idx': 12,
		'filename': 'Imperial Russian soldiers in prone rifle firing maneuvers behind barbed wire (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard depicting Imperial Russian Army soldiers conducting prone rifle-firing maneuvers behind barbed wire on the Caucasus Front (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('World War I military training', 'Caucasus Campaign', 'Imperial Russian Army', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Russian soldiers rifle maneuvers 1915',),
		'dedup_categories': ('World War I military training',),
	},
	{
		'idx': 13,
		'filename': 'Imperial Russian WWI field hospital personnel with wheeled stretchers and supply wagon (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing Imperial Russian military field hospital personnel, officers, wheeled stretchers, and an equipment wagon on the Caucasus Front (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('World War I field hospitals', 'Field hospitals', 'Russian Red Cross', 'Caucasus Campaign', 'Imperial Russian Army'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Russian field hospital Caucasus 1915',),
		'dedup_categories': ('World War I field hospitals', 'Russian Red Cross'),
	},
	{
		'idx': 14,
		'filename': 'Troop farewell at railway station with Imperial Russian military band and dancing soldiers (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing a farewell to departing Imperial Russian soldiers at a railway station, with a military brass band on the right, soldiers dancing in the center, women and children watching, and an early automobile behind (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Military bands of the Russian Empire', 'Rail transport in the Russian Empire', 'Imperial Russian Army', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('проводы солдат вокзал 1914', 'Russian troop farewell 1914'),
		'dedup_categories': ('Military bands of the Russian Empire',),
	},
	{
		'idx': 15,
		'filename': 'Troop farewell of Imperial Russian soldiers at railway station (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing a crowd sending off Imperial Russian Army soldiers at a railway station (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Rail transport in the Russian Empire', 'Imperial Russian Army', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('troop departure railway station Russia 1914',),
		'dedup_categories': ('Rail transport in the Russian Empire',),
	},
	{
		'idx': 16,
		'filename': 'Eastern Orthodox cross procession crossing steel-truss river bridge in the Russian Empire (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I era photographic postcard showing an Eastern Orthodox cross procession (Krestny Khod) marching across a steel-truss river bridge with a town silhouette in the background (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Eastern Orthodox cross processions', 'Truss bridges', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('крестный ход мост 1915', 'Orthodox procession bridge Russia'),
		'dedup_categories': ('Eastern Orthodox cross processions',),
	},
	{
		'idx': 17,
		'filename': 'Eastern Orthodox cross procession marching across river bridge (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I era photographic postcard showing a dense Eastern Orthodox cross procession (Krestny Khod) advancing across a steel-truss river bridge (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Eastern Orthodox cross processions', 'Truss bridges', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('крестный ход по мосту 1915',),
		'dedup_categories': ('Eastern Orthodox cross processions',),
	},
	{
		'idx': 20,
		'filename': 'Imperial Russian soldiers gathered around obelisk before departure to Caucasus Front (1914) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard inscribed "Отправление в бой 1914 г. с турками" (Departure to battle against the Turks, 1914) depicting a mass gathering of Imperial Russian Army soldiers surrounding an obelisk monument (1914; Gomel Palace and Park Ensemble).',
		'categories': ('Caucasus Campaign', 'Imperial Russian Army', '1914 in the Russian Empire', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Отправление в бой 1914', 'Russian soldiers obelisk 1914'),
		'dedup_categories': ('Caucasus Campaign',),
	},
	{
		'idx': 23,
		'filename': 'Horse-drawn military supply convoy on winter mountain road in the Caucasus (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing a horse-drawn Imperial Russian Army supply convoy winding along a snow-covered mountain road through forest on the Caucasus Front (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Caucasus Campaign', 'Imperial Russian Army', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Russian supply convoy winter Caucasus 1915',),
		'dedup_categories': ('Caucasus Campaign',),
	},
	{
		'idx': 26,
		'filename': 'WWI military truck with passengers between Imperial Russian border posts (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard depicting a military truck carrying eleven men, a woman in a white headscarf, and a child halted between two striped Imperial Russian border posts on the Caucasus Front (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Military trucks of World War I', 'Military trucks of Russia', 'Border markers', 'Caucasus Campaign', 'Imperial Russian Army'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Russian military truck border post 1915',),
		'dedup_categories': ('Military trucks of World War I', 'Military trucks of Russia'),
	},
	{
		'idx': 27,
		'filename': 'Imperial Russian soldiers with military truck on the road to Karaurgan (1915) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard inscribed "По дороге в Караурган 1915 г." (On the road to Karaurgan, 1915) showing Imperial Russian soldiers seated in and standing beside a military truck on a forested mountain road (1915; Gomel Palace and Park Ensemble).',
		'categories': ('Military trucks of World War I', 'Military trucks of Russia', 'Caucasus Campaign', 'Imperial Russian Army', '1915 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Караурган 1915 автомобиль', 'Karaurgan truck 1915'),
		'dedup_categories': ('Military trucks of World War I', 'Caucasus Campaign'),
	},
	{
		'idx': 28,
		'filename': 'Imperial Russian soldiers with military truck on trip to Oltu (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard inscribed "Поездка в Ольты" (Trip to Oltu) showing Imperial Russian soldiers inside and beside a military truck with three additional soldiers perched on a wooden fence behind (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Oltu', 'Military trucks of World War I', 'Military trucks of Russia', 'Caucasus Campaign', 'Imperial Russian Army'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Ольты 1915 автомобиль', 'Oltu truck 1915'),
		'dedup_categories': ('Oltu', 'Military trucks of World War I'),
	},
	{
		'idx': 29,
		'filename': 'Steel Pratt truss river bridge with automobile and pedestrians on the WWI Caucasus Front (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing a steel Pratt truss bridge over a river with an early automobile on the left and men and women standing nearby on the Caucasus Front (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Truss bridges', 'Bridges in Turkey', 'Caucasus Campaign', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('truss bridge Caucasus 1915',),
		'dedup_categories': ('Caucasus Campaign',),
	},
	{
		'idx': 30,
		'filename': 'Three wooden Stevenson-screen meteorological observation booths and soldier on WWI Caucasus Front (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing three elevated wooden Stevenson-screen meteorological observation booths with an Imperial Russian soldier standing beside the rightmost booth on the Caucasus Front (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Weather stations', 'Stevenson screen', 'Caucasus Campaign', 'Imperial Russian Army', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('meteorological station Russia 1915', 'Stevenson screen 1915'),
		'dedup_categories': ('Stevenson screen',),
	},
	{
		'idx': 33,
		'filename': 'Seven Imperial Russian soldiers before mountain bridge and wire fence on Caucasus Front (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing seven Imperial Russian soldiers posing in front of a wire fence, stone mountain river bridge, and rugged hills on the Caucasus Front (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Caucasus Campaign', 'Imperial Russian Army', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Russian soldiers bridge Caucasus 1915',),
		'dedup_categories': ('Caucasus Campaign',),
	},
	{
		'idx': 34,
		'filename': 'Imperial Russian military tent camp beside bay and mountains on Caucasus Front (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard depicting an Imperial Russian Army tent camp arrayed near a coastal bay and mountain slopes on the Caucasus Front (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Military camps', 'Caucasus Campaign', 'Imperial Russian Army', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Russian military tent camp Caucasus 1915',),
		'dedup_categories': ('Military camps', 'Caucasus Campaign'),
	},
	{
		'idx': 35,
		'filename': 'Land mine (fugas) explosion plume on the WWI Caucasus Front (1914-1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard inscribed "Взрыв земляного фугаса" (Explosion of an earthen land mine) showing a tall column of earth and smoke rising from a mine detonation on the Caucasus Front (1914-1916; Gomel Palace and Park Ensemble).',
		'categories': ('Landmines', 'Explosions', 'Caucasus Campaign', 'Imperial Russian Army', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Взрыв земляного фугаса 1915', 'landmine explosion Caucasus 1915'),
		'dedup_categories': ('Landmines', 'Caucasus Campaign'),
	},
]


def main() -> None:
	'''Run Batch 75 validation, deduplication, Commons upload, and live audit.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	base = Path('downloads/batch75_wwi_caucasus_part2')
	meta_by_idx = {
		m['idx']: m
		for m in json.loads((base / 'candidates_meta.json').read_text(encoding='utf-8'))
	}
	receipts_path = Path('batch75_receipts.json')
	receipts: list[dict[str, Any]] = (
		json.loads(receipts_path.read_text(encoding='utf-8'))
		if receipts_path.exists()
		else []
	)
	done_slugs = {r['slug'] for r in receipts}

	commons_site = pywikibot.Site('commons', 'commons')
	dedup_cache: dict[str, Any] = {}

	all_cats = sorted({c for item in ITEMS for c in item['categories']} | {DKMF_COMMON_CATEGORY})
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
			raise RuntimeError(f'Redirected categories in Batch 75: {res["query"]["redirects"]}')
		for p in res['query']['pages'].values():
			if 'missing' in p:
				raise RuntimeError(f'Missing category in Batch 75: {p["title"]}')
			for tm in p.get('templates', []):
				if 'category redirect' in tm['title'].lower():
					raise RuntimeError(f'Soft-redirect category in Batch 75: {p["title"]}')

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
		print(f'BATCH 75 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
		f'BATCH 75 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, '
		f'redlinks={len(redlinks)} {redlinks}, '
		f'dedup_cache=(cats={len(dedup_cache.get("categories", {}))}, '
		f'info={len(dedup_cache.get("imageinfo", {}))}, '
		f'hashes={len(dedup_cache.get("dhashes", {}))})',
		flush=True,
	)


if __name__ == '__main__':
	main()
