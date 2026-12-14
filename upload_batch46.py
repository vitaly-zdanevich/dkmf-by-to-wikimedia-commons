'''Upload Batch 46 (64 verified stamps, postcards, and periodicals from dkmf.by).

Covers:
- 18 official postage stamps (17 USSR 1942-1991 stamps under PD-RU-exempt|type=stamps,
  1 US Panama Canal Zone 1939 stamp under PD-USGov).
- 20 historical postcards of Belarus & Poland (pre-1931 Russian Empire / WWI views
  and 1920-1939 anonymous Polish postcards under PL_URAA_1996 + PD-anon-70-EU,
  including high-res 1640x1080 Slabodka and 1723x1080 Pastavy views).
- 26 periodical issues and a 1936 Wilno leaflet, with EVERY newspaper/magazine
  placed inside its dedicated Wikidata-linked Commons category:
  Šliach moladzi (9 issues, Q13033445), Zaranka (8 issues, Q18667431),
  Bielaruskaja borć (4 issues, Q12086770), Praleski (1 issue, Q18690089),
  Kraj (1 issue, Q4042338), Russkaya Mysl (1 issue, Q15628820),
  Golos Minuvshego (1 issue, Q19908691), Novoye Slovo (1 issue).

Supports `--dry-run`, SHA-1 deduplication, incremental receipts in
`batch46_receipts.json`, and a post-upload live Commons audit.
'''

from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from commons_ops import (
	DEFAULT_PYWIKIBOT_DIR,
	DKMF_COMMON_CATEGORY,
	build_commons_wikitext,
	check_commons_sha1,
	upload_to_commons,
)
from dkmf_client import CreatingTime, parse_exhibit_json
import rights


ITEMS: list[dict[str, Any]] = [
	# --- 1. Official USSR & US Canal Zone Postage Stamps (18) ---
	{
		'idx': 2,
		'filename': 'USSR postage stamp 4 kopeks Hero of the Soviet Union A. A. Morozova (1966) - Baranavichy Museum.jpg',
		'description_en': '1966 USSR 4-kopek commemorative postage stamp honoring Hero of the Soviet Union Anna Afanasyevna Morozova (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of the Soviet Union, 1966', 'Stamps of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'official_exempt_type': 'stamps', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 3,
		'filename': 'USSR postage stamp 4 kopeks 60th Anniversary of October Decree on Peace (1977) - Baranavichy Museum.jpg',
		'description_en': '1977 USSR 4-kopek postage stamp marking the 60th Anniversary of the October Revolution, Decree on Peace design (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of the Soviet Union, 1977', 'Stamps of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'official_exempt_type': 'stamps', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 4,
		'filename': 'USSR postage stamp 4 kopeks 60th Anniversary of October Lenin monument (1977) - Baranavichy Museum.jpg',
		'description_en': '1977 USSR 4-kopek postage stamp marking the 60th Anniversary of the October Revolution, Lenin monument design (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of the Soviet Union, 1977', 'Stamps of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'official_exempt_type': 'stamps', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 5,
		'filename': 'USSR postage stamp 4 kopeks 60th Anniversary of October Kremlin Star (1977) - Baranavichy Museum.jpg',
		'description_en': '1977 USSR 4-kopek postage stamp marking the 60th Anniversary of the October Revolution, Kremlin Star design (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of the Soviet Union, 1977', 'Stamps of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'official_exempt_type': 'stamps', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 7,
		'filename': 'USSR postage stamp 3 kopeks first passenger steam locomotive 2-2-0 series V 1845 (1978) - Baranavichy Museum.jpg',
		'description_en': '1978 USSR 3-kopek postage stamp depicting the 1845 Russian passenger steam locomotive type 2-2-0 series V built at Alexandrovsky Works (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of the Soviet Union, 1978', 'Stamps of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'official_exempt_type': 'stamps', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 8,
		'filename': 'USSR postage stamp 16 kopeks freight steam locomotive 0-3-0 series Gv 1863-1867 (1978) - Baranavichy Museum.jpg',
		'description_en': '1978 USSR 16-kopek postage stamp depicting the 1863-1867 Russian freight steam locomotive type 0-3-0 series Gv (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of the Soviet Union, 1978', 'Stamps of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'official_exempt_type': 'stamps', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 9,
		'filename': 'USSR postage stamp 30 kopeks Allied flags USSR UK USA Tehran Conference (1943) - Orsha Museum.jpg',
		'description_en': '1943 USSR 30-kopek wartime postage stamp displaying the state flags of the USSR, United Kingdom, and United States (Orsha Museum Complex).',
		'categories': ('Stamps of the Soviet Union, 1943', 'Stamps of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'official_exempt_type': 'stamps', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 10,
		'filename': 'USSR postage stamp 20 kopeks anti-tank artillerymen WWII (1942) - Orsha Museum.jpg',
		'description_en': '1942 USSR 20-kopek wartime postage stamp depicting Red Army artillerymen firing an anti-tank gun (Orsha Museum Complex).',
		'categories': ('Stamps of the Soviet Union, 1942', 'Stamps of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'official_exempt_type': 'stamps', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 11,
		'filename': 'USSR postage stamp 30 kopeks Major General Lev Dovator cavalry charge (1942) - Orsha Museum.jpg',
		'description_en': '1942 USSR 30-kopek wartime postage stamp honoring Major General Lev Mikhailovich Dovator (Orsha Museum Complex).',
		'categories': ('Stamps of the Soviet Union, 1942', 'Stamps of the Soviet Union', 'Lev Dovator'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'official_exempt_type': 'stamps', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 12,
		'filename': 'US Panama Canal Zone postage stamp 1 cent 25th Anniversary Balboa Before (1939) - Baranavichy Museum.jpg',
		'description_en': '1939 United States Panama Canal Zone 1-cent postage stamp commemorating the 25th anniversary of the opening of the Panama Canal, Balboa Before view (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of the Canal Zone',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-USGov', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 18,
		'filename': 'USSR postage stamp 15 kopeks Chernobyl 26.4.1986 5th anniversary (1991) - Hantsavichy Museum.jpg',
		'description_en': '1991 USSR 15-kopek commemorative postage stamp marking the fifth anniversary of the 26 April 1986 Chernobyl disaster (Hantsavichy Local Lore Museum).',
		'categories': ('Stamps of the Soviet Union, 1991', 'Stamps of the Soviet Union', 'Chernobyl disaster on stamps'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'official_exempt_type': 'stamps', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 21,
		'filename': 'USSR postage stamp 4 kopeks 70th anniversary of 1905 Russian Revolution (1975) - Orsha Museum.jpg',
		'description_en': '1975 USSR 4-kopek postage stamp marking the 70th anniversary of the 1905 Russian Revolution (Orsha Museum Complex).',
		'categories': ('Stamps of the Soviet Union, 1975', 'Stamps of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'official_exempt_type': 'stamps', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 22,
		'filename': 'USSR postage stamp 16 kopeks Victory Salute 1945-1965 (1965) - Orsha Museum.jpg',
		'description_en': '1965 USSR 16-kopek postage stamp "Victory Salute" marking the 20th anniversary of Victory in World War II (Orsha Museum Complex).',
		'categories': ('Stamps of the Soviet Union, 1965', 'Stamps of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'official_exempt_type': 'stamps', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 23,
		'filename': 'USSR postage stamp 4 kopeks New Year 1967 Ostankino Tower (1967) - Orsha Museum.jpg',
		'description_en': '1967 USSR 4-kopek New Year postage stamp depicting Ostankino Tower (Orsha Museum Complex).',
		'categories': ('Stamps of the Soviet Union, 1967', 'Stamps of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'official_exempt_type': 'stamps', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 24,
		'filename': 'USSR postage stamp 4 kopeks 900th Anniversary of Minsk (1967) - Orsha Museum.jpg',
		'description_en': '1967 USSR 4-kopek commemorative postage stamp celebrating the 900th anniversary of Minsk with Minsk Gate towers and historical view (Orsha Museum Complex).',
		'categories': ('Stamps of the Soviet Union, 1967', 'Stamps of the Soviet Union', 'Minsk on stamps'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'official_exempt_type': 'stamps', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 25,
		'filename': 'USSR postage stamp 15 kopeks Interkosmos USSR-Romania spaceflight (1981) - Orsha Museum.jpg',
		'description_en': '1981 USSR 15-kopek postage stamp commemorating the joint Soviet-Romanian Interkosmos Soyuz-40 spaceflight (Orsha Museum Complex).',
		'categories': ('Stamps of the Soviet Union, 1981', 'Stamps of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'official_exempt_type': 'stamps', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 26,
		'filename': 'USSR postage stamp 50 kopeks Vladimir Lenin portrait (1976) - Orsha Museum.jpg',
		'description_en': '1976 USSR 50-kopek definitive postage stamp depicting Vladimir Lenin (Orsha Museum Complex).',
		'categories': ('Stamps of the Soviet Union, 1976', 'Stamps of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'official_exempt_type': 'stamps', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 35,
		'filename': 'USSR postage stamp 4 kopeks Marshal K. Ye. Voroshilov (1976) - Orsha Museum.jpg',
		'description_en': '1976 USSR 4-kopek postage stamp honoring Marshal of the Soviet Union Kliment Voroshilov (Orsha Museum Complex).',
		'categories': ('Stamps of the Soviet Union, 1976', 'Stamps of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'official_exempt_type': 'stamps', 'allow_post_cutoff_exempt': True},
	},

	# --- 2. Historical Postcards of Belarus & Poland (20) ---
	{
		'idx': 13,
		'filename': 'Uzory bielaruskich tkaninau traditional Belarusian woven ornament postcard (Wilno, 1920-1939) - National Historical Museum of Belarus.jpg',
		'description_en': 'Interwar West Belarusian postcard "Uzory biełaruskich tkaninaŭ" depicting red geometric Belarusian folk weaving patterns (National Historical Museum of Belarus).',
		'categories': ('Postcards of Belarus', 'Textiles of Belarus', 'Embroidery of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 14,
		'filename': 'Uzory bielaruskich pajasou traditional Belarusian woven belt postcard (Wilno, 1920-1939) - National Historical Museum of Belarus.jpg',
		'description_en': 'Interwar West Belarusian postcard "Uzory biełaruskich pajasoŭ" depicting red traditional Belarusian woven belt patterns (National Historical Museum of Belarus).',
		'categories': ('Postcards of Belarus', 'Textiles of Belarus', 'Embroidery of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 15,
		'filename': 'Maladziecna Teachers Seminary historical postcard (1901-1915) - Minsk Regional Museum.jpg',
		'description_en': 'Early 20th-century Russian Empire postcard depicting the Teachers Seminary building and avenue in Maladziečna (Minsk Regional Museum of Local Lore).',
		'categories': ('Postcards of Belarus', 'History of Maladziečna', 'Maladziečna'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 16,
		'filename': 'Polesie historical church postcard (1921-1939) - Minsk Regional Museum.jpg',
		'description_en': 'Interwar Polish postcard titled "Polesie" with an inset view of a Baroque church facade (Minsk Regional Museum of Local Lore).',
		'categories': ('Postcards of Belarus', 'Polesia'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 17,
		'filename': 'Maladziecna Triumphal Arch City Gate postcard (1921-1939) - Minsk Regional Museum.jpg',
		'description_en': 'Interwar postcard showing the former Helenów Triumphal Arch city gate in Maladziečna (Minsk Regional Museum of Local Lore).',
		'categories': ('Postcards of Belarus', 'History of Maladziečna', 'Maladziečna'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 19,
		'filename': 'Lida Vilenskaya Street Ulica Wilenska historical postcard (1901-1917) - Lida Museum.jpg',
		'description_en': 'Early 20th-century Russian Empire postcard depicting Vilenskaya Street (Ulica Wileńska, today Savieckaja Street) in Lida (Lida Historical and Art Museum).',
		'categories': ('Postcards of Belarus', 'Lida'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 20,
		'filename': 'Vilejka Pilsudski Street historical postcard (1930-1939) - Vilejka Museum.jpg',
		'description_en': 'Interwar postcard depicting Piłsudski Street in Vilejka during a crowded market day (Vilejka Local Lore Museum).',
		'categories': ('Postcards of Belarus', 'Viliejka'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 27,
		'filename': 'Hrodna Plac Paradny Parade Square historical postcard (1901-1920) - Hrodna Museum.jpg',
		'description_en': 'Historical bilingual postcard "Гродна - Grodno. Парадная площадь - Plac Paradny" showing Parade Square and St. Sophia Cathedral (Hrodna State Historical and Archaeological Museum).',
		'categories': ('Postcards of Hrodna', 'Postcards of Belarus', 'Hrodna'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 28,
		'filename': 'Adam Mickiewicz after Joseph Schmeller portrait postcard (1934) - Adam Mickiewicz House-Museum.jpg',
		'description_en': '1934 Polish commemorative postcard depicting Adam Mickiewicz after the 1829 portrait by Joseph Schmeller (Adam Mickiewicz House-Museum in Navahrudak).',
		'categories': ('Adam Mickiewicz', 'Postcards of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 29,
		'filename': 'Krakow Tadeusz Kosciuszko Monument at Wawel postcard (1931-1939) - Adam Mickiewicz House-Museum.jpg',
		'description_en': 'Interwar Polish postcard "KRAKÓW. Pomnik Kościuszki na Wawelu" depicting the Tadeusz Kościuszko equestrian monument at Wawel Castle (Adam Mickiewicz House-Museum in Navahrudak).',
		'categories': ('Tadeusz Kościuszko Monument in Kraków', 'Postcards of Kraków'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 30,
		'filename': 'Adam Mickiewicz after Louis de Vivien miniature postcard (1934) - Adam Mickiewicz House-Museum.jpg',
		'description_en': '1934 Polish commemorative postcard depicting Adam Mickiewicz after the miniature portrait by Louis de Vivien (Adam Mickiewicz House-Museum in Navahrudak).',
		'categories': ('Adam Mickiewicz', 'Postcards of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 31,
		'filename': 'Slonim Paradnaya Street Ulica Paradna historical postcard (1901-1917) - Slonim Museum.jpg',
		'description_en': 'Early 20th-century Russian Empire bilingual postcard "Слонимъ. Парадная улица. Słonim. Ulica Paradna" (I. I. Stabrouski Slonim Local Lore Museum).',
		'categories': ('Postcards of Belarus', 'Slonim'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 32,
		'filename': 'Hrodna Kalozha Church colored postcard (1901-1920) - Hrodna Museum.jpg',
		'description_en': 'Early 20th-century hand-tinted postcard "Grodno. Kołoża" showing the 12th-century Kalozha Church overlooking the Neman River (Hrodna State Historical and Archaeological Museum).',
		'categories': ('Postcards of Hrodna', 'Postcards of Belarus', 'Hrodna'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 33,
		'filename': 'Hrodna Gesamtansicht Ogolny widok panoramic postcard (1915-1918) - Hrodna Museum.jpg',
		'description_en': 'WWI-era bilingual German-Polish panoramic postcard "Grodno, Gesamtansicht. Ogólny widok" viewed from the fire tower (Hrodna State Historical and Archaeological Museum).',
		'categories': ('Postcards of Hrodna', 'Postcards of Belarus', 'Hrodna'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 34,
		'filename': 'Hrodna Schweizertal Swiss Valley park postcard (1915-1918) - Hrodna Museum.jpg',
		'description_en': 'WWI-era German postcard "Grodno. Schweizertal" depicting the Swiss Valley park in Hrodna (Hrodna State Historical and Archaeological Museum).',
		'categories': ('Postcards of Hrodna', 'Postcards of Belarus', 'Hrodna'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 37,
		'filename': 'Hrodna winter moonlight view across the Neman postcard (1901-1910) - Hrodna Museum.jpg',
		'description_en': 'Early 20th-century illustrated winter night postcard "Гродна — Grodno" depicting the Franciscan church and frozen Neman River (Hrodna State Historical and Archaeological Museum).',
		'categories': ('Postcards of Hrodna', 'Postcards of Belarus', 'Hrodna'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 39,
		'filename': 'Hrodna Kosciol Farny St Francis Xavier Cathedral postcard (1920-1939) - Hrodna Museum.jpg',
		'description_en': 'Interwar Polish postcard "Grodno. Kościół Farny" showing the Baroque facade of St. Francis Xavier Cathedral (Hrodna State Historical and Archaeological Museum).',
		'categories': ('Postcards of Hrodna', 'Postcards of Belarus', 'Hrodna'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 59,
		'filename': 'Slabodka Braslau District main street and church interwar postcard (1930-1939) - Braslau Museum.jpg',
		'description_en': 'High-resolution interwar Polish photo postcard "Złobódka" showing the cobbled main street and Divine Providence Catholic Church in Słabodka, Brasłaŭ District (Brasłaŭ Museum Association).',
		'categories': ('Postcards of Belarus', 'Slabodka, Braslaŭ District', 'Braslaŭ District'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 60,
		'filename': 'Pastavy Rog rynka w Postawach Market Square interwar postcard (1930-1939) - Pastavy Museum.jpg',
		'description_en': 'High-resolution interwar Polish photo postcard "Róg rynku w Postawach" depicting the 18th-century Tyzenhauz townhouses and church on Market Square in Pastavy (Pastavy Local Lore Museum).',
		'categories': ('Postcards of Belarus', 'Pastavy'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 93,
		'filename': 'Hrodna Die Eisenbahnbruecke ueber den Niemen WWI postcard (1915-1918) - Hrodna Museum.jpg',
		'description_en': 'WWI German photograph postcard captioned "Die Eisenbahnbrücke über den Niemen bei Grodno" showing the railway bridge across the Neman River in Hrodna (Hrodna State Historical and Archaeological Museum).',
		'categories': ('Postcards of Hrodna', 'Bridges in Hrodna', 'Railway bridges in Belarus', 'Hrodna'),
		'override_year': 1918,
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},

	# --- 3. Periodicals in Dedicated Wikidata-Linked Categories + 1936 Wilno Leaflet (26) ---
	{
		'idx': 65,
		'filename': 'Slach Moladzi West Belarusian youth magazine No. 3 (38) cover (Wilno, March 1932) - Maksim Bahdanovich Museum.jpg',
		'description_en': 'Front page of the West Belarusian youth magazine "Šlach Moładzi" (Шлях моладзі), No. 3 (38), March 1932, published in Wilno (Maksim Bahdanovich Literary Museum).',
		'categories': ('Šliach moladzi', 'Magazines of Belarus', 'Magazines of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 43,
		'filename': 'Slach Moladzi West Belarusian youth magazine No. 1 (100) cover (Wilno, January 1937) - Minsk Regional Museum.jpg',
		'description_en': 'Cover of the West Belarusian magazine "Šlach Moładzi" (Шлях моладзі), Year IX, No. 1 (100), January 1937, Wilno, featuring the Pahonia emblem and Yanka Kupala epigraph (Minsk Regional Museum).',
		'categories': ('Šliach moladzi', 'Magazines of Belarus', 'Magazines of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996', 'allow_anonymous_override': True},
	},
	{
		'idx': 82,
		'filename': 'Slach Moladzi West Belarusian youth magazine No. 2 (101) cover (Wilno, February 1937) - Minsk Regional Museum.jpg',
		'description_en': 'Cover of the West Belarusian magazine "Šlach Moładzi" (Шлях моладзі), Year IX, No. 2 (101), February 1937, Wilno (Minsk Regional Museum).',
		'categories': ('Šliach moladzi', 'Magazines of Belarus', 'Magazines of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996', 'allow_anonymous_override': True},
	},
	{
		'idx': 81,
		'filename': 'Slach Moladzi West Belarusian youth magazine No. 3 (102) cover (Wilno, March 1937) - Minsk Regional Museum.jpg',
		'description_en': 'Cover of the West Belarusian magazine "Šlach Moładzi" (Шлях моладзі), Year IX, No. 3 (102), March 1937, Wilno (Minsk Regional Museum).',
		'categories': ('Šliach moladzi', 'Magazines of Belarus', 'Magazines of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996', 'allow_anonymous_override': True},
	},
	{
		'idx': 78,
		'filename': 'Slach Moladzi West Belarusian youth magazine No. 4 (103) cover (Wilno, April 1937) - Minsk Regional Museum.jpg',
		'description_en': 'Cover of the West Belarusian magazine "Šlach Moładzi" (Шлях моладзі), Year IX, No. 4 (103), April 1937, Wilno (Minsk Regional Museum).',
		'categories': ('Šliach moladzi', 'Magazines of Belarus', 'Magazines of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996', 'allow_anonymous_override': True},
	},
	{
		'idx': 80,
		'filename': 'Slach Moladzi West Belarusian youth magazine No. 7 (106) cover (Wilno, July 1937) - Minsk Regional Museum.jpg',
		'description_en': 'Cover of the West Belarusian magazine "Šlach Moładzi" (Шлях моладзі), Year IX, No. 7 (106), July 1937, Wilno (Minsk Regional Museum).',
		'categories': ('Šliach moladzi', 'Magazines of Belarus', 'Magazines of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996', 'allow_anonymous_override': True},
	},
	{
		'idx': 44,
		'filename': 'Slach Moladzi West Belarusian youth magazine No. 10 (109) cover (Wilno, 15 September 1937) - Minsk Regional Museum.jpg',
		'description_en': 'Cover of the West Belarusian magazine "Šlach Moładzi" (Шлях моладзі), Year IX, No. 10 (109), 15 September 1937, Wilno (Minsk Regional Museum).',
		'categories': ('Šliach moladzi', 'Magazines of Belarus', 'Magazines of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996', 'allow_anonymous_override': True},
	},
	{
		'idx': 79,
		'filename': 'Slach Moladzi West Belarusian youth magazine No. 11 (110) cover (Wilno, 1 October 1937) - Minsk Regional Museum.jpg',
		'description_en': 'Cover of the West Belarusian magazine "Šlach Moładzi" (Шлях моладзі), Year IX, No. 11 (110), 1 October 1937, Wilno (Minsk Regional Museum).',
		'categories': ('Šliach moladzi', 'Magazines of Belarus', 'Magazines of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996', 'allow_anonymous_override': True},
	},
	{
		'idx': 70,
		'filename': 'Slach Moladzi West Belarusian youth magazine No. 16 (115) cover (Wilno, 1 November 1937) - Maksim Bahdanovich Museum.jpg',
		'description_en': 'Cover of the West Belarusian magazine "Šlach Moładzi" (Шлях моладзі), Year IX, No. 16 (115), 1 November 1937, Wilno (Maksim Bahdanovich Literary Museum).',
		'categories': ('Šliach moladzi', 'Magazines of Belarus', 'Magazines of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 45,
		'filename': 'Praleski Belarusian childrens magazine Year II No. 1 cover with Franciszak Bahuszewicz (Wilno, January 1935) - Minsk Regional Museum.jpg',
		'description_en': 'Cover of the West Belarusian children\'s monthly magazine "Praleski" (Пралескі), Year II, No. 1, January 1935, Wilno, featuring a portrait of Franciszak Bahuszewicz (Maciej Buraczok) (Minsk Regional Museum).',
		'categories': ('Praleski (magazine)', 'Magazines of Belarus', 'Magazines of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 88,
		'filename': 'Bielaruskaja Borc Belarusian beekeeping magazine No. 7 (12) cover (Wilno, December 1935) - Yakub Kolas Museum.jpg',
		'description_en': 'Cover of the West Belarusian beekeeping and medicinal-herbs monthly "Biełaruskaja borć" (Беларуская борць), No. 7 (12), December 1935, edited by Zośka Vieras in Wilno (Yakub Kolas Museum).',
		'categories': ('Bielaruskaja borć', 'Magazines of Belarus', 'Magazines of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 89,
		'filename': 'Bielaruskaja Borc Belarusian beekeeping magazine No. 3 cover (Wilno, March 1936) - Yakub Kolas Museum.jpg',
		'description_en': 'Cover of the West Belarusian beekeeping monthly "Biełaruskaja borć" (Беларуская борць), No. 3, March 1936, Wilno (Yakub Kolas Museum).',
		'categories': ('Bielaruskaja borć', 'Magazines of Belarus', 'Magazines of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 86,
		'filename': 'Bielaruskaja Borc Belarusian beekeeping magazine No. 4-5 cover (Wilno, April-May 1936) - Yakub Kolas Museum.jpg',
		'description_en': 'High-resolution cover of the West Belarusian beekeeping monthly "Biełaruskaja borć" (Беларуская борць), No. 4-5, April-May 1936, Wilno (Yakub Kolas Museum).',
		'categories': ('Bielaruskaja borć', 'Magazines of Belarus', 'Magazines of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 90,
		'filename': 'Bielaruskaja Borc Belarusian beekeeping magazine No. 6 cover (Wilno, September 1936) - Yakub Kolas Museum.jpg',
		'description_en': 'Cover of the West Belarusian beekeeping monthly "Biełaruskaja borć" (Беларуская борць), No. 6, September 1936, Wilno (Yakub Kolas Museum).',
		'categories': ('Bielaruskaja borć', 'Magazines of Belarus', 'Magazines of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 77,
		'filename': 'Zaranka Belarusian childrens magazine Book 1 cover (Wilno, 1927) - Minsk Regional Museum.jpg',
		'description_en': 'Illustrated cover of the West Belarusian children\'s magazine "Zaranka" (Заранка), Book 1, 1927, edited by Zośka Vieras in Wilno (Minsk Regional Museum).',
		'categories': ('Zaranka (magazine)', 'Magazines of Belarus', 'Magazines of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'EU', 'allow_anonymous_override': True},
	},
	{
		'idx': 84,
		'filename': 'Zaranka Belarusian childrens magazine Book 2 cover (Wilno, 1927) - Minsk Regional Museum.jpg',
		'description_en': 'Illustrated cover of the West Belarusian children\'s magazine "Zaranka" (Заранка), Book 2, 1927, Wilno (Minsk Regional Museum).',
		'categories': ('Zaranka (magazine)', 'Magazines of Belarus', 'Magazines of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'EU', 'allow_anonymous_override': True},
	},
	{
		'idx': 83,
		'filename': 'Zaranka Belarusian childrens magazine Book 3 open spread (Wilno, 1927) - Minsk Regional Museum.jpg',
		'description_en': 'Open spread of the West Belarusian children\'s magazine "Zaranka" (Заранка), Book 3, 1927, Wilno (Minsk Regional Museum).',
		'categories': ('Zaranka (magazine)', 'Magazines of Belarus', 'Magazines of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'EU', 'allow_anonymous_override': True},
	},
	{
		'idx': 50,
		'filename': 'Zaranka Belarusian childrens magazine Book 4 cover (Wilno, 1927) - Maksim Bahdanovich Museum.jpg',
		'description_en': 'Illustrated cover of the West Belarusian children\'s magazine "Zaranka" (Заранка), Book 4, 1927, Wilno (Maksim Bahdanovich Literary Museum).',
		'categories': ('Zaranka (magazine)', 'Magazines of Belarus', 'Magazines of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'EU', 'allow_anonymous_override': True},
	},
	{
		'idx': 47,
		'filename': 'Zaranka Belarusian childrens magazine Book 8-9 cover (Wilno, 1927) - Maksim Bahdanovich Museum.jpg',
		'description_en': 'Illustrated cover of the West Belarusian children\'s magazine "Zaranka" (Заранка), Book 8-9, 1927, Wilno (Maksim Bahdanovich Literary Museum).',
		'categories': ('Zaranka (magazine)', 'Magazines of Belarus', 'Magazines of Poland'),
		'override_year': 1927,
		'rights_kwargs': {'anonymous_published_country': 'EU', 'allow_anonymous_override': True},
	},
	{
		'idx': 48,
		'filename': 'Zaranka Belarusian childrens magazine Year II Book 1-2 cover (Wilno, 1928) - Maksim Bahdanovich Museum.jpg',
		'description_en': 'Cover of the West Belarusian children\'s magazine "Zaranka" (Заранка), Year II, Book 1-2 (10-11), 1928, Wilno (Maksim Bahdanovich Literary Museum).',
		'categories': ('Zaranka (magazine)', 'Magazines of Belarus', 'Magazines of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'EU', 'allow_anonymous_override': True},
	},
	{
		'idx': 73,
		'filename': 'Zaranka Belarusian childrens magazine Year II May 1928 open spread (Wilno, 1928) - Minsk Regional Museum.jpg',
		'description_en': 'Open spread of the West Belarusian children\'s magazine "Zaranka" (Заранка), Year II, May 1928, printed at J. Levin press in Wilno (Minsk Regional Museum).',
		'categories': ('Zaranka (magazine)', 'Magazines of Belarus', 'Magazines of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'EU', 'allow_anonymous_override': True},
	},
	{
		'idx': 71,
		'filename': 'Zaranka Belarusian childrens magazine Book 2-3 (15-16) cover (Wilno, 1929) - Maksim Bahdanovich Museum.jpg',
		'description_en': 'Illustrated cover of the West Belarusian children\'s magazine "Zaranka" (Заранка), Book 2-3 (15-16), 1929, Wilno (Maksim Bahdanovich Literary Museum).',
		'categories': ('Zaranka (magazine)', 'Magazines of Belarus', 'Magazines of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'EU', 'allow_anonymous_override': True},
	},
	{
		'idx': 67,
		'filename': 'Kraj Polish weekly newspaper Saint Petersburg open spread (1899) - Maksim Bahdanovich Museum.jpg',
		'description_en': 'Open front-page spread from the 1899 bound volume of the Saint Petersburg Polish weekly newspaper "Kraj" (Maksim Bahdanovich Literary Museum).',
		'categories': ('Kraj (Saint Petersburg)', 'Newspapers of the Russian Empire'),
		'rights_kwargs': {},
	},
	{
		'idx': 85,
		'filename': 'Russkaya Mysl Russian literary magazine March 1889 spread with Eliza Orzeszkowa Cham (1889) - Minsk Regional Museum.jpg',
		'description_en': 'Open spread from "Russkaya Mysl" (Русская мысль), Year 10, March 1889, Moscow, featuring the Russian translation of Eliza Orzeszkowa\'s novella "Cham" (Minsk Regional Museum).',
		'categories': ('Russkaya Mysl', 'Magazines of the Russian Empire'),
		'rights_kwargs': {'author_death_years': {'Лаўроў В.М. В. М.': 1912}},
	},
	{
		'idx': 75,
		'filename': 'Golos Minuvshego historical journal page 134 (Moscow, 1914) - Minsk Regional Museum.jpg',
		'description_en': 'Printed page 134 of the Russian historical journal "Golos Minuvshego" (Голосъ Минувшаго), c. 1914 (Minsk Regional Museum).',
		'categories': ('Golos Minuvshego', 'Magazines of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 76,
		'filename': 'Novoye Slovo literary magazine poetry page No. 2 (St. Petersburg, 1914) - Minsk Regional Museum.jpg',
		'description_en': 'Ornamental poetry page from the Saint Petersburg monthly literary magazine "Novoye Slovo" (Новое слово), Year VI, No. 2, 1914 (Minsk Regional Museum).',
		'categories': ('Novoye Slovo (1909-1914)', 'Magazines of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 41,
		'filename': 'KPZB West Belarusian political leaflet Biestyjalskaja pomsta (Wilno, May 1936) - Baranavichy Museum.jpg',
		'description_en': 'Belarusian-language political leaflet "Biestyjalskaja pomsta" issued by the Central Committee of the Communist Party of Western Belarus (KPZB) in Wilno, May 1936 (Baranavichy Local Lore Museum).',
		'categories': ('Hand bills', 'Newspapers of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
]


def main() -> None:
	'''Dry-run or execute live uploads for Batch 46 with Commons verification.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		commons_site.login()

	meta_map = {
		m['idx']: m
		for m in json.loads(Path('downloads/batch46_press_stamps_postcards/candidates_meta.json').read_text(encoding='utf-8'))
	}
	receipts_path = Path('batch46_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists() and not dry_run:
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_titles = {
		r['commons_title'].removeprefix('File:')
		for r in receipts
		if r.get('status') == 'uploaded' and r.get('commons_title')
	}

	all_cats = sorted({f'Category:{c}' for item in ITEMS for c in item['categories']} | {f'Category:{DKMF_COMMON_CATEGORY}'})
	bad_cats: list[tuple[str, str]] = []
	for i in range(0, len(all_cats), 40):
		res = commons_site.simple_request(
			action='query',
			titles='|'.join(all_cats[i:i + 40]),
			prop='info|templates',
			tltemplates='Template:Category redirect',
			tllimit='max',
		).submit()
		for p in res['query']['pages'].values():
			if 'missing' in p:
				bad_cats.append(('MISSING', p['title']))
			elif p.get('templates') or 'redirect' in p:
				bad_cats.append(('REDIR', p['title']))
	if bad_cats:
		raise RuntimeError(f'Invalid categories in Batch 46: {bad_cats}')

	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for pos, item in enumerate(ITEMS, start=1):
		fname = item['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate filename in Batch 46: {fname}')
		seen_filenames.add(fname)

		if not dry_run and fname in done_titles:
			print(f'[{pos}/{total}] Already done: {fname}', flush=True)
			continue

		m = meta_map[item['idx']]
		rec = parse_exhibit_json(m['raw'])
		if 'override_year' in item:
			yr = item['override_year']
			rec = replace(rec, creating_times=(CreatingTime(yr, yr, False, f'{yr} г.'),))
		dec = rights.evaluate_rights(
			rec,
			visual_2d_verified=True,
			current_year=2026,
			**item['rights_kwargs'],
		)
		if not dec.eligible:
			raise RuntimeError(f"Item #{item['idx']} ({fname}) rejected by rights gate: {dec.reason}")

		img_path = Path(m['file'])
		if not img_path.exists():
			raise FileNotFoundError(f'Missing image file: {img_path}')
		img_bytes = img_path.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()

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
			print(f'[{pos}/{total}] DRY-RUN OK: {fname} | {tag}', flush=True)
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

		summary = f'Upload public domain 2D stamp/postcard/periodical from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
			'license': dec.license_wikitext,
			'source_url': rec.detail_url,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{pos}/{total}] UPLOADED {result["title"]}', flush=True)
		time.sleep(0.5)

	if dry_run:
		print(f'BATCH 46 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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

	cat_list = sorted(all_used_cats)
	redlinks: list[str] = []
	for i in range(0, len(cat_list), 40):
		cres = commons_site.simple_request(action='query', titles='|'.join(cat_list[i:i + 40])).submit()
		for p in cres['query']['pages'].values():
			if 'missing' in p:
				redlinks.append(p['title'])

	print(f'BATCH 46 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)
	if bad or redlinks:
		raise SystemExit(1)


if __name__ == '__main__':
	main()
