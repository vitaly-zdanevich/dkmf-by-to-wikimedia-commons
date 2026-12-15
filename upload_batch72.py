'''Upload Batch 72 (37 visually verified WWI Caucasus Campaign & Imperial Russian Aeronautical Troops photographic postcards, 1914-1916, from dkmf.by).

All 37 items come from the World War I Caucasus Front postcard archive of the
Gomel Palace and Park Ensemble (Гомельскі палацава-паркавы ансамбль), visually
verified on contact sheets as crisp flat 2D scans of pre-1918 published
photographic postcards (PD-US-expired + PD-Russia-expired):
- Imperial Russian Aeronautical Troops & Observation Balloons (9 items):
  aeronautical troops unit emblem, Parseval-Sigsfeld kite balloons aloft with
  observers, spherical free balloon, gas inflation on the steppe, Caucasian
  Aeronautical Companies camp, and balloon aerial reconnaissance photographs
  of Kars and Caucasus military camps.
- WWI Imperial Russian Aviation (4 items): overturned and damaged biplanes
  (incl. Imperial Russian cockade roundel) and aerial photograph from aircraft.
- Kars, Karaurgan, Ardahan & Oltu (10 items): 29 Dec 1914 Ottoman POWs in Kars,
  Kars Citadel & Fortress in winter snow, Kars from the west, Kars City Garden,
  Russo-Turkish War monument in Kars, Karaurgan fortifications, Ardahan river
  truss bridge panorama, and 960x588 Red Cross tent hospital camp in Oltu.
- Trabzon / Trebizond (7 items): Black Sea coastal & gymnasium panoramas
  ("TREBISONDA") and four interior photographs of the French Catholic Church
  (Santa Maria Church) in September-December 1916.
- Caucasus Logistics, Red Cross & Combat Engineering (7 items): winter mountain
  camel supply caravans, 2nd Caucasian Railway Battalion narrow-gauge Red Cross
  sanitary train, Red Cross medics with wheeled stretchers, land & river mine
  (fugas) explosions, and Radyvyliv wooden Catholic church postcard.

Supports `--dry-run`, SHA-1 deduplication, cached perceptual Commons higher-res
deduplication, incremental receipts in `batch72_receipts.json`, and a post-upload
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
	# --- 1. Imperial Russian Aeronautical Troops & Observation Balloons (9) ---
	{
		'idx': 1,
		'filename': 'Imperial Russian Aeronautical Troops soldiers beneath unit emblem on Caucasus Front (1915) - Gomel Palace Museum.jpg',
		'description_en': 'World War I group photographic postcard of Imperial Russian Army aeronautical troops posing in winter papakha headgear beneath the official aeronautical corps anchor-and-wings emblem on a stone barracks building on the Caucasus Front (1915; Gomel Palace and Park Ensemble).',
		'categories': ('Caucasus Campaign', 'Imperial Russian Army', 'Aviation in the Russian Empire', '1915 in the Russian Empire', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('воздухоплавательных войск 1915',),
		'dedup_categories': ('Aviation in the Russian Empire',),
	},
	{
		'idx': 3,
		'filename': 'Aerial photograph of Kars outskirts taken from Imperial Russian observation balloon (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I aerial reconnaissance photograph taken from an Imperial Russian Army observation balloon showing the outskirts, river, bridge, and military camp near Kars (inscribed "Вид с шара окрестности Карса" / "с высоты птичьего полета", 1916; Gomel Palace and Park Ensemble).',
		'categories': ('Aerial photographs of World War I', 'Kars', 'History of Kars', 'Kars Oblast', 'Caucasus Campaign', '1916 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Карса с воздушного шара 1916', 'Kars aerial 1916'),
		'dedup_categories': ('Aerial photographs of World War I', 'History of Kars'),
	},
	{
		'idx': 4,
		'filename': 'Imperial Russian Parseval-Sigsfeld observation balloon aloft with two observers on Caucasus Front (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing a tethered Imperial Russian Parseval-Sigsfeld kite observation balloon aloft with two military observers standing in the suspended basket on the Caucasus Front (1916; Gomel Palace and Park Ensemble).',
		'categories': ('Observation balloons', 'World War I balloons', 'Aviation in the Russian Empire', 'Caucasus Campaign', '1916 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('observation balloon Russia 1916',),
		'dedup_categories': ('World War I balloons',),
	},
	{
		'idx': 5,
		'filename': 'Imperial Russian kite observation balloon ascending above barracks on Caucasus Front (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing an Imperial Russian Army kite observation balloon ascending with two observers in its basket above stone military barracks and lined-up soldiers on the Caucasus Front (1916; Gomel Palace and Park Ensemble).',
		'categories': ('Observation balloons', 'World War I balloons', 'Aviation in the Russian Empire', 'Caucasus Campaign', '1916 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('kite balloon Caucasus 1916',),
		'dedup_categories': ('World War I balloons',),
	},
	{
		'idx': 6,
		'filename': 'Imperial Russian observation balloon above stone bridge and supply convoy on Caucasus Front (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing an Imperial Russian kite observation balloon floating above a stone-arch bridge, horse-drawn supply wagons, and soldiers on the Caucasus Front (1916; Gomel Palace and Park Ensemble).',
		'categories': ('Observation balloons', 'World War I balloons', 'Caucasus Campaign', 'Imperial Russian Army', '1916 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('balloon bridge Caucasus 1916',),
		'dedup_categories': ('World War I balloons',),
	},
	{
		'idx': 7,
		'filename': 'Imperial Russian soldiers launching spherical military balloon in pine forest (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing Imperial Russian Army soldiers holding the rigging and basket of a spherical military balloon amidst coniferous trees on the Caucasus Front (1916; Gomel Palace and Park Ensemble).',
		'categories': ('Observation balloons', 'World War I balloons', 'Aviation in the Russian Empire', 'Caucasus Campaign', '1916 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('spherical balloon Russia 1916',),
		'dedup_categories': ('World War I balloons',),
	},
	{
		'idx': 8,
		'filename': 'Inflating Imperial Russian observation balloons with gas on Caucasus steppe (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing Imperial Russian aeronautical troops inflating multiple observation balloons with lifting gas on an open mountain plain on the Caucasus Front (1916; Gomel Palace and Park Ensemble).',
		'categories': ('Observation balloons', 'World War I balloons', 'Aviation in the Russian Empire', 'Caucasus Campaign', '1916 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('inflating balloon Russia 1916',),
		'dedup_categories': ('World War I balloons',),
	},
	{
		'idx': 9,
		'filename': 'Camp of the Caucasian Aeronautical Companies on Caucasus Front (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard inscribed "Расположение Кавказск. воздухоп. рот" showing the timber barracks and encampment of the Caucasian Aeronautical Companies on the Caucasus Front (1916; Gomel Palace and Park Ensemble).',
		'categories': ('Caucasus Campaign', 'Imperial Russian Army', 'Aviation in the Russian Empire', '1916 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Кавказских воздухоплавательных рот 1916',),
		'dedup_categories': ('Caucasus Campaign',),
	},
	{
		'idx': 15,
		'filename': 'Aerial photograph of mountain military tent camp from observation balloon (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I aerial reconnaissance photograph taken from an Imperial Russian observation balloon showing rows of military tents in a mountain valley beside stone barracks on the Caucasus Front (1916; Gomel Palace and Park Ensemble).',
		'categories': ('Aerial photographs of World War I', 'Caucasus Campaign', 'Imperial Russian Army', '1916 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Caucasus tent camp balloon aerial 1916',),
		'dedup_categories': ('Aerial photographs of World War I',),
	},

	# --- 2. WWI Imperial Russian Aviation & Aerial Views (5) ---
	{
		'idx': 11,
		'filename': 'Overturned World War I biplane on airfield grass on Caucasus Front (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing an overturned Imperial Russian military biplane resting upside down on airfield grass on the Caucasus Front (1916; Gomel Palace and Park Ensemble).',
		'categories': ('Aviation in the Russian Empire', 'Caucasus Campaign', '1916 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('overturned Russian biplane 1916',),
		'dedup_categories': ('Aviation in the Russian Empire',),
	},
	{
		'idx': 12,
		'filename': 'Overturned Imperial Russian military aircraft number 4 with soldiers on Caucasus Front (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing two Imperial Russian soldiers standing beside an overturned military airplane marked with the number "4" on its tail on the Caucasus Front (1916; Gomel Palace and Park Ensemble).',
		'categories': ('Aviation in the Russian Empire', 'Caucasus Campaign', 'Imperial Russian Army', '1916 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Russian crashed airplane 1916 Caucasus',),
		'dedup_categories': ('Aviation in the Russian Empire',),
	},
	{
		'idx': 13,
		'filename': 'Damaged Imperial Russian biplane wing with tricolor roundel on Caucasus Front (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing the wreckage of a crashed Imperial Russian military biplane with the Imperial Russian Air Service tricolor cockade roundel clearly visible on its upper wing (1916; Gomel Palace and Park Ensemble).',
		'categories': ('Aviation in the Russian Empire', 'Caucasus Campaign', '1916 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Russian roundel crashed aircraft 1916',),
		'dedup_categories': ('Aviation in the Russian Empire',),
	},
	{
		'idx': 14,
		'filename': 'Aerial reconnaissance photograph of plateau settlement from aircraft on Caucasus Front (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I aerial reconnaissance photograph taken from an Imperial Russian aircraft over a plateau settlement and road network on the Caucasus Front (1916; Gomel Palace and Park Ensemble).',
		'categories': ('Aerial photographs of World War I', 'Aviation in the Russian Empire', 'Caucasus Campaign', '1916 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Caucasus aerial aircraft 1916',),
		'dedup_categories': ('Aerial photographs of World War I',),
	},
	{
		'idx': 16,
		'filename': 'Aerial view of mountain river gorge and stone arch bridge on Caucasus Front (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I oblique aerial photograph showing a mountain river gorge, stone multi-arch bridge, and surrounding slopes on the Caucasus Front (1916; Gomel Palace and Park Ensemble).',
		'categories': ('Aerial photographs of World War I', 'Caucasus Campaign', '1916 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Caucasus river stone bridge aerial 1916',),
		'dedup_categories': ('Aerial photographs of World War I',),
	},

	# --- 3. Kars, Karaurgan, Ardahan & Oltu (9) ---
	{
		'idx': 2,
		'filename': 'Ottoman prisoners of war in Kars during Battle of Sarikamish (29 December 1914) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard inscribed on reverse "Пленные турки в гор. Карс. 29.12.1914 г." showing captured Ottoman Army soldiers escorted by Imperial Russian troops in Kars during the Battle of Sarikamish (29 December 1914; Gomel Palace and Park Ensemble).',
		'categories': ('Prisoners of war in World War I', 'Ottoman Empire in World War I', 'Caucasus Campaign', 'History of Kars', 'Kars', '1914 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Ottoman prisoners Kars 1914', 'Пленные турки Карс 1914'),
		'dedup_categories': ('Prisoners of war in World War I', 'Caucasus Campaign'),
	},
	{
		'idx': 17,
		'filename': 'Panorama of Kars Citadel and outskirts in Kars Oblast (1915) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard inscribed "Предместье гор. Карс" and on reverse "Вид Карской цитадели. 1915 г." showing a wide panorama of Kars Citadel, river, and surrounding town in Kars Oblast (1915; Gomel Palace and Park Ensemble).',
		'categories': ('Kars Castle', 'Kars', 'History of Kars', 'Kars Oblast', '1915 in the Russian Empire', 'Postcards of Turkey'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Карской цитадели 1915', 'Kars Citadel 1915'),
		'dedup_categories': ('Kars Castle', 'History of Kars'),
	},
	{
		'idx': 18,
		'filename': 'Snow-covered Kars Castle and fortifications overlooking town (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I winter photographic postcard showing snow-covered Kars Castle atop its rocky promontory with lower bastions and town quarters spread behind it in Kars Oblast (1916; Gomel Palace and Park Ensemble).',
		'categories': ('Kars Castle', 'Kars', 'History of Kars', 'Kars Oblast', 'Caucasus Campaign', '1916 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Kars Castle winter 1916', 'Крепость Карс зима 1916'),
		'dedup_categories': ('Kars Castle', 'History of Kars'),
	},
	{
		'idx': 19,
		'filename': 'View of Kars from the west in Kars Oblast (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard inscribed "Карс с запада" showing a western view across wooded gardens toward the stone buildings and skyline of Kars (1916; Gomel Palace and Park Ensemble).',
		'categories': ('Kars', 'History of Kars', 'Kars Oblast', '1916 in the Russian Empire', 'Postcards of Turkey'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Карс с запада 1916',),
		'dedup_categories': ('History of Kars',),
	},
	{
		'idx': 20,
		'filename': 'Tree-lined promenade in Kars City Garden (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard inscribed "г. Карс городской сад" showing pedestrians strolling along a tree-lined avenue in the City Garden of Kars (1916; Gomel Palace and Park Ensemble).',
		'categories': ('Kars', 'History of Kars', 'Kars Oblast', '1916 in the Russian Empire', 'Postcards of Turkey'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Карс городской сад 1916',),
		'dedup_categories': ('History of Kars',),
	},
	{
		'idx': 21,
		'filename': 'Russo-Turkish War bayonet and eagle monument to Russian soldiers in Kars (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing the Imperial Russian bayonet-and-eagle monument in Kars commemorating Russian soldiers who fell during the siege of Kars Fortress in the Russo-Turkish Wars (1916; Gomel Palace and Park Ensemble).',
		'categories': ('History of Kars', 'Kars', 'Kars Oblast', '1916 in the Russian Empire', 'Postcards of Turkey'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('памятник Карс 1877', 'Kars Russian monument'),
		'dedup_categories': ('History of Kars',),
	},
	{
		'idx': 22,
		'filename': 'Fortifications and stone walls of Karaurgan on Caucasus Front (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard inscribed "Караурган" showing riverside stone walls and fortifications of Karaurgan (site of the 1915 Battle of Karaurgan, Kars Oblast, 1916; Gomel Palace and Park Ensemble).',
		'categories': ('Caucasus Campaign', 'Kars Oblast', '1916 in the Russian Empire', 'Postcards of Turkey'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Караурган 1916', 'Karaurgan 1916'),
		'dedup_categories': ('Caucasus Campaign', 'Kars Oblast'),
	},
	{
		'idx': 23,
		'filename': 'Panorama of Ardahan with iron truss river bridge and mountains (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing a panorama of Ardahan (inscribed "Аргадон") with its steel-truss river bridge, riverside town buildings, and distant mountains in Kars Oblast (1916; Gomel Palace and Park Ensemble).',
		'categories': ('Ardahan', 'Kars Oblast', 'Caucasus Campaign', '1916 in the Russian Empire', 'Postcards of Turkey'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Ardahan bridge 1916', 'Ардаган мост 1916'),
		'dedup_categories': ('Ardahan',),
	},
	{
		'idx': 36,
		'filename': 'Imperial Russian Army truck and Red Cross tent hospital camp in Oltu (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard captioned "Въ Ольты" showing an Imperial Russian Army military truck flying the Russian tricolor flag beside Russian Red Cross field hospital tents in the mountains of Oltu, Kars Oblast (1916; Gomel Palace and Park Ensemble).',
		'categories': ('Oltu', 'Russian Red Cross', 'Caucasus Campaign', 'Imperial Russian Army', 'Kars Oblast', '1916 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Ольты Красный крест 1916', 'Oltu 1916 Red Cross'),
		'dedup_categories': ('Oltu', 'Russian Red Cross'),
	},

	# --- 4. Trabzon / Trebizond Panoramas & French Catholic Church (7) ---
	{
		'idx': 26,
		'filename': 'Panorama of Trabzon waterfront and Black Sea coast (1 October 1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard titled "TREBISONDA" (inscribed on reverse "Трапезунд 1 октября 1916 г.") showing coastal residential quarters and the Black Sea shore of Trabzon during the Russian occupation (1916; Gomel Palace and Park Ensemble).',
		'categories': ('History of Trabzon', 'Trabzon', 'Caucasus Campaign', '1916 in the Ottoman Empire', '1916 in Turkey', 'Postcards of Turkey'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Trebisonda 1916', 'Трапезунд 1916'),
		'dedup_categories': ('History of Trabzon',),
	},
	{
		'idx': 27,
		'filename': 'Trabzon view toward gymnasium building and Black Sea bay (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard titled "TREBISONDA" (inscribed on reverse "Трапезунд. вид на гимназию и море") showing the multi-story gymnasium building and coastal neighborhoods overlooking the Black Sea bay in Trabzon (1916; Gomel Palace and Park Ensemble).',
		'categories': ('History of Trabzon', 'Trabzon', 'Caucasus Campaign', '1916 in the Ottoman Empire', '1916 in Turkey', 'Postcards of Turkey'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Trebisonda gymnasium 1916',),
		'dedup_categories': ('History of Trabzon',),
	},
	{
		'idx': 28,
		'filename': 'Eastern waterfront panorama of Trabzon across Black Sea cove (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard titled "TREBISONDA" showing an eastern coastal view of Trabzon waterfront buildings across a Black Sea cove (1916; Gomel Palace and Park Ensemble).',
		'categories': ('History of Trabzon', 'Trabzon', 'Caucasus Campaign', '1916 in the Ottoman Empire', '1916 in Turkey', 'Postcards of Turkey'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Trebisonda coast 1916',),
		'dedup_categories': ('History of Trabzon',),
	},
	{
		'idx': 29,
		'filename': 'Side altar inside French Catholic Santa Maria Church in Trabzon (September 1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard inscribed on reverse "Внутренность французского храма. Трапезунд. Сентябрь 1916 г." showing a carved side altar and statues inside the Catholic Santa Maria Church in Trabzon (September 1916; Gomel Palace and Park Ensemble).',
		'categories': ('Churches in Trabzon', 'Roman Catholic churches in Turkey', 'History of Trabzon', 'Trabzon', '1916 in Turkey'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Santa Maria Church Trabzon 1916',),
		'dedup_categories': ('Churches in Trabzon',),
	},
	{
		'idx': 30,
		'filename': 'Sculpted chapel altar inside French Catholic Church in Trabzon (September 1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard inscribed on reverse "Внутренность французского храма гор. Трапезунд. Сентябрь 1916" showing a sculpted side chapel altar inside the Catholic church in Trabzon (September 1916; Gomel Palace and Park Ensemble).',
		'categories': ('Churches in Trabzon', 'Roman Catholic churches in Turkey', 'History of Trabzon', 'Trabzon', '1916 in Turkey'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Trabzon Catholic church altar 1916',),
		'dedup_categories': ('Churches in Trabzon',),
	},
	{
		'idx': 31,
		'filename': 'High altar and nave pews of French Catholic Church in Trabzon (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing the main canopy-draped high altar, chandeliers, and nave pews of the Catholic Santa Maria Church in Trabzon (1916; Gomel Palace and Park Ensemble).',
		'categories': ('Churches in Trabzon', 'Roman Catholic churches in Turkey', 'History of Trabzon', 'Trabzon', '1916 in Turkey'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Trabzon Santa Maria high altar 1916',),
		'dedup_categories': ('Churches in Trabzon',),
	},
	{
		'idx': 32,
		'filename': 'Christmas nativity scene inside French Catholic Church in Trabzon (December 1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard inscribed "Внутренность французского храма Трапезунд. Справа видны ясли на Рождество Христово" showing the high altar and Christmas nativity creche inside the Catholic Santa Maria Church in Trabzon (December 1916; Gomel Palace and Park Ensemble).',
		'categories': ('Churches in Trabzon', 'Roman Catholic churches in Turkey', 'History of Trabzon', 'Trabzon', '1916 in Turkey'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Trabzon church Christmas 1916',),
		'dedup_categories': ('Churches in Trabzon',),
	},

	# --- 5. Caucasus Winter Camel Logistics, Red Cross, Mine Explosions & Radyvyliv (7) ---
	{
		'idx': 33,
		'filename': 'Imperial Russian Army camel and horse supply convoy on winter mountain road in Caucasus (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing an Imperial Russian Army winter logistics convoy of pack camels, horse-drawn carts, and soldiers along a snow-covered mountain road near a Caucasus village (1916; Gomel Palace and Park Ensemble).',
		'categories': ('Camels in World War I', 'Caucasus Campaign', 'Imperial Russian Army', '1916 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Caucasus winter camel convoy 1916',),
		'dedup_categories': ('Camels in World War I',),
	},
	{
		'idx': 34,
		'filename': 'Laden camel pack train supplying Imperial Russian troops in snow-covered Caucasus hills (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing a long caravan of heavily laden camels and supply wagons moving through snow-covered highlands on the Caucasus Front (1916; Gomel Palace and Park Ensemble).',
		'categories': ('Camels in World War I', 'Caucasus Campaign', 'Imperial Russian Army', '1916 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Russian army camels snow 1916',),
		'dedup_categories': ('Camels in World War I',),
	},
	{
		'idx': 35,
		'filename': 'Narrow-gauge Red Cross sanitary train of 2nd Caucasian Railway Battalion (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing a narrow-gauge military railway train of the 2nd Caucasian Railway Battalion with Red Cross emblem painted on its sanitary car and Russian soldiers alongside on the Caucasus Front (1916; Gomel Palace and Park Ensemble).',
		'categories': ('Narrow gauge railways in Turkey', 'Narrow gauge railways in Russia', 'Russian Red Cross', 'Caucasus Campaign', 'Imperial Russian Army', '1916 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('2-го Кавказского железнодорожного батальона', 'Caucasian railway battalion 1916'),
		'dedup_categories': ('Narrow gauge railways in Turkey', 'Russian Red Cross'),
	},
	{
		'idx': 37,
		'filename': 'Imperial Russian Red Cross orderlies with wounded soldiers on wheeled stretchers (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard showing Imperial Russian military medics wearing Red Cross armbands alongside wounded soldiers on wheeled field stretchers outside a medical tent on the Caucasus Front (1916; Gomel Palace and Park Ensemble).',
		'categories': ('Russian Red Cross', 'Caucasus Campaign', 'Imperial Russian Army', '1916 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Russian Red Cross wheeled stretchers 1916',),
		'dedup_categories': ('Russian Red Cross',),
	},
	{
		'idx': 38,
		'filename': 'Explosion of land mine behind barbed wire entanglements on Caucasus Front (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard inscribed "взрыв земляного фугаса" showing a dark plume of earth and smoke rising from a detonated land mine behind wooden chevaux-de-frise barbed-wire obstacles on the Caucasus Front (1916; Gomel Palace and Park Ensemble).',
		'categories': ('Landmines', 'Caucasus Campaign', 'Imperial Russian Army', '1916 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('взрыв земляного фугаса 1916',),
		'dedup_categories': ('Caucasus Campaign',),
	},
	{
		'idx': 39,
		'filename': 'Detonation of river mine throwing tall water plume on Caucasus Front (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I photographic postcard inscribed "взрыв речного фугаса" capturing a tall column of water thrown skyward by the detonation of an underwater river mine on the Caucasus Front (1916; Gomel Palace and Park Ensemble).',
		'categories': ('Caucasus Campaign', 'Imperial Russian Army', '1916 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('взрыв речного фугаса 1916',),
		'dedup_categories': ('Caucasus Campaign',),
	},
	{
		'idx': 40,
		'filename': 'Wooden Catholic church in Radyvyliv postcard No 3 (1916) - Gomel Palace Museum.jpg',
		'description_en': 'World War I printed Russian Empire postcard captioned "Радзивилловъ. Костелъ № 3." showing the wooden Roman Catholic church surrounded by trees and wooden fence in Radyvyliv (Volhynia, 1916; Gomel Palace and Park Ensemble).',
		'categories': ('Radyvyliv', '1916 in the Russian Empire', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Радзивиллов Костел', 'Radyvyliv church 1916'),
		'dedup_categories': ('Radyvyliv',),
	},
]


def _load_pool(meta_path: Path) -> dict[int, dict[str, Any]]:
	'''Load downloaded Batch 72 candidate metadata keyed by integer index.'''
	rows = json.loads(meta_path.read_text(encoding='utf-8'))
	return {int(r['idx']): r for r in rows}


def main() -> None:
	'''Run Batch 72 dry-run validation or live Wikimedia Commons upload + audit.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	pool = _load_pool(Path('downloads/batch72_wwi_caucasus/candidates_meta.json'))

	all_cats = sorted({DKMF_COMMON_CATEGORY, *(c for item in ITEMS for c in item['categories'])})
	missing_cats: list[str] = []
	for cat_name in all_cats:
		cat_page = pywikibot.Category(commons_site, f'Category:{cat_name}')
		if not cat_page.exists() or cat_page.isCategoryRedirect():
			missing_cats.append(cat_name)
	if missing_cats:
		raise RuntimeError(f'Missing or redirected Commons categories: {missing_cats}')

	receipts_path = Path('batch72_receipts.json')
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
		print(f'BATCH 72 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
		f'BATCH 72 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, '
		f'redlinks={len(redlinks)} {redlinks}, '
		f'dedup_cache=(cats={len(dedup_cache.get("categories", {}))}, '
		f'info={len(dedup_cache.get("imageinfo", {}))}, '
		f'hashes={len(dedup_cache.get("dhashes", {}))})',
		flush=True,
	)


if __name__ == '__main__':
	main()
