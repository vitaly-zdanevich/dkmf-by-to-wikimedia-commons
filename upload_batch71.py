'''Upload Batch 71 (32 visually verified historical photographs 1906-1939 from dkmf.by).

Covers:
- 8 pre-1918 photographs (PD-US-expired + PD-Belarus / PD-EU-no author disclosure):
  - 1890-1910 Niasviž Teachers' Seminary where Yakub Kolas studied
  - 1911 Yanka Kupala with Belarusian students in traditional costumes
  - 1906-1911 Staff Captain I. O. Belinsky with Brest-Litovsk Fortress officers' families
  - 1913 Yanka Kupala in the editorial office of Nasa Niva (dedup-checked)
  - 9 Feb 1913 Yanka Kupala with Belarusian students after Paulinka staging (dedup-checked)
  - 2 Dec 1915 Russian Imperial Army artillery trenches near Komarishki (1024x752)
  - 1917 German Imperial Army artillery soldiers in Baranavičy
  - 1916-1917 WWI military hospital and nurses in Maladziečna
- 19 interwar Second Polish Republic photographs (PD-Poland, zero copyright notice):
  - 9 M. Fajans (Nieśwież) studio prints of Niasviž Castle and the Radziwiłł family
    (Prince Antoni Albrecht Radziwiłł, Princess Maria Róża Radziwiłł née Branicka,
    Princes Leon & Karol Radziwiłł, castle bridge/gate, courtyard, terrace, banquet halls)
  - Klieck Belarusian Gymnasium classroom (1928-1929) & staff/students (1924-1931, 1314x1982)
  - Dębniaki wooden Catholic cemetery chapel near Klieck (1930, 1624x1046)
  - Navahrudak Belarusian Gymnasium students incl. Nina Taras (1931-1932) & national costumes (1932)
  - Bliačyn Orthodox Church parishioners (1936-1937) & Klieck Market Square (1930-1937)
  - Maladziečna railway sleeper impregnation plant (1936-1937)
  - Pusłoŭski Palace in Kosava (Kosava Castle) by Jan Błaziński (1935-1938)
  - Pružany, Horka Street (1939, 800x600)
- 5 pre-1931 BSSR historical photographs (PD-US-expired + PD-Belarus):
  - 1923 Belarusian writer Maksim Harecki with wife and children
  - July 1922 Political Department staff of the 2nd Border Division of Western Front (3149x2458)
  - 1925 1st Trade Union Conference of Kojdanaŭ District / Dziaržynsk (2483x1940)
  - 1925 7th All-Belarusian Congress of Soviet Trade Employees
  - 1925 1st All-Belarusian Congress of Village Correspondents (Selkors)

Supports `--dry-run`, SHA-1 deduplication, cached perceptual Commons higher-res
deduplication, incremental receipts in `batch71_receipts.json`, and a post-upload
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
	# --- 1. Pre-1918 Historical Photographs (8) ---
	{
		'idx': 2,
		'filename': 'Niasviz Teachers Seminary faculty and students outside main building (1890-1910) - Yakub Kolas Museum.jpg',
		'description_en': 'Group photograph of faculty and students standing outside the Niasviž Teachers\' Seminary (Nesvizh, Russian Empire, 1890-1910), where Belarusian writer Yakub Kolas (Kanstancin Mickievič) studied in 1898-1902 (Yakub Kolas State Literary Memorial Museum).',
		'categories': ('History of Niasviž', 'Niasviž', 'Schools in Belarus', '1910 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Несвижская учительская семинария', 'Niasviz Teachers Seminary'),
		'dedup_categories': ('History of Niasviž',),
	},
	{
		'idx': 3,
		'filename': 'Yanka Kupala with Belarusian students in traditional costumes (1911) - Belarusian Literature Museum.jpg',
		'description_en': 'Group portrait showing Belarusian poet Yanka Kupala (standing at rear) with Belarusian students dressed in festive traditional folk costumes in 1911 (State Museum of the History of Belarusian Literature).',
		'categories': ('Yanka Kupala', 'Traditional clothing of Belarus', '1911 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Yanka Kupala 1911', 'Янка Купала 1911'),
		'dedup_categories': ('Yanka Kupala',),
	},
	{
		'idx': 4,
		'filename': 'Staff Captain I O Belinsky with officers families of Brest-Litovsk Fortress (1906-1911) - Brest Fortress Museum.jpg',
		'description_en': 'Cabinet-portrait photograph of Imperial Russian Army Staff Captain I. O. Belinsky with members of officers\' families of the Brest-Litovsk Fortress (1906-1911; Brest Hero-Fortress Memorial Complex).',
		'categories': ('Brest Fortress', 'History of Brest (Belarus)', 'Brest (Belarus)', 'Imperial Russian Army', '1911 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Брест-Литовской крепости Белинский',),
		'dedup_categories': ('Brest Fortress',),
	},
	{
		'idx': 5,
		'filename': 'Yanka Kupala in the editorial office of Nasa Niva newspaper (1913) - Yanka Kupala Museum.jpg',
		'description_en': 'Photograph of Belarusian poet Yanka Kupala standing in the editorial office of the Belarusian newspaper "Naša Niva" in Vilnia (1913; Yanka Kupala State Literary Museum).',
		'categories': ('Yanka Kupala', 'Nasha Niva', '1913 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Yanka Kupala Nasha Niva 1913', 'Янка Купала Наша Ніва 1913'),
		'dedup_categories': ('Yanka Kupala', 'Nasha Niva'),
	},
	{
		'idx': 6,
		'filename': 'Yanka Kupala with Belarusian students after staging of Paulinka (9 February 1913) - Yanka Kupala Museum.jpg',
		'description_en': 'Group photograph of Belarusian playwright Yanka Kupala with Belarusian students on 9 February 1913 following a stage performance of his comedy "Paŭlinka" (Yanka Kupala State Literary Museum).',
		'categories': ('Yanka Kupala', '1913 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Yanka Kupala Paulinka 1913', 'Янка Купала Паўлінка 1913'),
		'dedup_categories': ('Yanka Kupala',),
	},
	{
		'idx': 7,
		'filename': 'Imperial Russian Army artillery trenches in snow near Komarishki (2 December 1915) - Viliejka Museum.jpg',
		'description_en': 'World War I Eastern Front photograph taken on 2 December 1915 showing an Imperial Russian Army officer in winter papakha and a woman inside a snow-covered timber-and-earth artillery trench near the village of Komarishki, Švenčionys County (Viliejka Regional Museum of Local Lore).',
		'categories': ('Eastern Front theatre of World War I', 'Imperial Russian Army', '1915 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('окопах артиллерийских позиций 1915', 'Komarishki 1915 trench'),
		'dedup_categories': ('Imperial Russian Army',),
	},
	{
		'idx': 36,
		'filename': 'German Imperial Army artillery soldiers in Baranavicy during World War I (1917) - Baranavicy Museum.jpg',
		'description_en': 'World War I group photograph of six German Imperial Army artillery soldiers wearing Pickelhaube helmets and dark uniforms in Baranavičy (c. 1917; Baranavičy Museum of Local Lore).',
		'categories': ('History of Baranavičy', 'Baranavičy', 'Eastern Front theatre of World War I', 'Military of the German Empire', '1917 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
		'dedup_queries': ('Baranovichi German soldiers 1917', 'Барановичи германской армии 1917'),
		'dedup_categories': ('History of Baranavičy',),
	},
	{
		'idx': 38,
		'filename': 'World War I military hospital and nurses in Maladziecna (1916-1917) - Minsk Regional Museum.jpg',
		'description_en': 'World War I photograph showing nurses on an exterior wooden staircase and military personnel beside timber hospital buildings in Maladziečna (Molodechno, 1916-1917; Minsk Regional Museum of Local Lore).',
		'categories': ('History of Maladziečna', 'Maladziečna', 'Hospitals in Belarus', 'Eastern Front theatre of World War I', '1916 in Belarus', '1917 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Больница Молодечно 1916 1917',),
		'dedup_categories': ('History of Maladziečna',),
	},

	# --- 2. Interwar Second Polish Republic Photographs (19, PD-Poland, zero copyright notice) ---
	{
		'idx': 9,
		'filename': 'Prince Antoni Albrecht Radziwill with hunting trophies in Niasviz Castle courtyard by M Fajans (1920) - Niasviz Museum.jpg',
		'description_en': 'Studio print by M. Fajans in Nieśwież (Second Polish Republic, c. 1920, no copyright notice) showing Prince Antoni Albrecht Radziwiłł (16th Ordynat of Niasviž) standing before a castle entrance with three brown bears in the courtyard of Niasviž Castle (Niasviž Historical and Local Lore Museum).',
		'categories': ('Niasviž Castle Complex', 'House of Radziwiłł', 'History of Niasviž', 'Niasviž', '1920 in Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Альбрехт Радзивилл Несвижского замка', 'Albrecht Radziwill Nieswiez'),
		'dedup_categories': ('Niasviž Castle Complex', 'House of Radziwiłł'),
	},
	{
		'idx': 10,
		'filename': 'Prince Antoni Albrecht Radziwill with guests at festive table in Niasviz Castle by M Fajans (1921-1935) - Niasviz Museum.jpg',
		'description_en': 'Interwar photograph attributed to M. Fajans (Nieśwież, Second Polish Republic, 1921-1935, no copyright notice) showing Prince Antoni Albrecht Radziwiłł (16th Ordynat of Niasviž) seated with guests at a candlelit banquet table inside Niasviž Castle (Niasviž Historical and Local Lore Museum).',
		'categories': ('Interior of Niasviž Castle', 'Niasviž Castle Complex', 'House of Radziwiłł', 'History of Niasviž', '1935 in Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Radziwill Nieswiez banquet',),
		'dedup_categories': ('Interior of Niasviž Castle',),
	},
	{
		'idx': 11,
		'filename': 'Prince Antoni Albrecht Radziwill and guests with hunting game in Niasviz Castle courtyard by M Fajans (1921-1935) - Niasviz Museum.jpg',
		'description_en': 'Interwar photograph by M. Fajans (Nieśwież, Second Polish Republic, 1921-1935, no copyright notice) showing Prince Antoni Albrecht Radziwiłł and hunting guests posing beside a rack of game birds and an automobile in the courtyard of Niasviž Castle (Niasviž Historical and Local Lore Museum).',
		'categories': ('Niasviž Castle Complex', 'House of Radziwiłł', 'History of Niasviž', 'Niasviž', '1935 in Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Радзивилл во дворе Несвижского замка охота',),
		'dedup_categories': ('Niasviž Castle Complex',),
	},
	{
		'idx': 12,
		'filename': 'Bridge and entrance gate of Niasviz Castle by M Fajans (1921) - Niasviz Museum.jpg',
		'description_en': 'Studio print by M. Fajans in Nieśwież (Second Polish Republic, c. 1921, no copyright notice) showing the arched bridge across the defensive moat and the entrance gatehouse of Niasviž Castle (Niasviž Historical and Local Lore Museum).',
		'categories': ('Niasviž Castle Complex', 'History of Niasviž', 'Niasviž', '1921 in Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Мост въездные ворота Несвижского замка', 'Nieswiez bridge gate'),
		'dedup_categories': ('Niasviž Castle Complex',),
	},
	{
		'idx': 13,
		'filename': 'Princess Maria Roza Radziwill with sons Leon, Antoni Albrecht, Karol and granddaughter at Niasviz Castle by M Fajans (1927) - Niasviz Museum.jpg',
		'description_en': 'Interwar photograph by M. Fajans (Nieśwież, Second Polish Republic, 1927, no copyright notice) showing Princess Maria Róża Radziwiłł (née Branicka) with her sons Leon, Antoni Albrecht, and Karol Radziwiłł and granddaughter Elżbieta on the terrace of Niasviž Castle (Niasviž Historical and Local Lore Museum).',
		'categories': ('Niasviž Castle Complex', 'House of Radziwiłł', 'History of Niasviž', '1927 in Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Мария Роза Радзивилл 1927', 'Maria Roza Radziwill 1927'),
		'dedup_categories': ('House of Radziwiłł',),
	},
	{
		'idx': 14,
		'filename': 'Students and teacher Jan Rudakievic in classroom of Klieck Belarusian Gymnasium (1928-1929) - Klieck Museum.jpg',
		'description_en': 'Interwar classroom photograph showing teacher Jan Rudakievič and students during a lesson at the Klieck Belarusian Gymnasium (Second Polish Republic, 1928-1929, no copyright notice; Museum of the History of Klieččyna).',
		'categories': ('History of Klieck', 'Klieck', 'Schools in Belarus', '1929 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Клецкой Белорусской Гимназии', 'Kleck Belarusian Gymnasium'),
		'dedup_categories': ('Klieck',),
	},
	{
		'idx': 15,
		'filename': 'Wooden cemetery chapel in Debniaki near Klieck (1930) - Klieck Museum.jpg',
		'description_en': 'Interwar photograph of the wooden cemetery chapel and local residents in the hamlet of Dębniaki (Dubniaki, Zaastraviečča commune, Niasviž County, Second Polish Republic, 1930, no copyright notice; Museum of the History of Klieččyna).',
		'categories': ('Wooden chapels in Belarus', 'Klieck District', 'History of Klieck', '1930 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Kaplica cwentarna Debniaki Kleck',),
		'dedup_categories': ('Wooden chapels in Belarus',),
		'name_fallback': 'Фотография «Кладбищенская часовня на хуторе Дубняки (Dębniaki)»',
	},
	{
		'idx': 16,
		'filename': 'Staff and female students of Klieck Belarusian Gymnasium (1924-1931) - Klieck Museum.jpg',
		'description_en': 'Interwar group photograph of staff and female students of the Klieck Belarusian Gymnasium (including Alena Maksimaŭna Novik née Kazuščyk, seated first left in the front row; Second Polish Republic, 1924-1931, no copyright notice; Museum of the History of Klieččyna).',
		'categories': ('History of Klieck', 'Klieck', 'Schools in Belarus', '1931 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Клецкой белорусской гимназии 1931',),
		'dedup_categories': ('Klieck',),
	},
	{
		'idx': 17,
		'filename': 'Writer Nina Taras among female students of Navahrudak Belarusian Gymnasium (1931-1932) - Belarusian Literature Museum.jpg',
		'description_en': 'Interwar group photograph showing future Belarusian writer Nina Taras (1916-2006, front row left) with fellow female students of the Navahrudak Belarusian Gymnasium (Second Polish Republic, 1931-1932, no copyright notice; State Museum of the History of Belarusian Literature).',
		'categories': ('Navahrudak', 'Schools in Belarus', '1932 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Новогрудской белорусской гимназии Нина Тарас',),
		'dedup_categories': ('Navahrudak',),
	},
	{
		'idx': 18,
		'filename': 'Sixth-grade students of Navahrudak Belarusian Gymnasium in traditional Belarusian costumes (22 May 1932) - Belarusian Literature Museum.jpg',
		'description_en': 'Studio group photograph taken on 22 May 1932 showing five sixth-grade female students of the Navahrudak Belarusian Gymnasium (K. Hłavinskaja, Z. Jeŭtuchoŭskaja, V. Alieškievič, A. Kavielič, and classmate) wearing richly embroidered traditional Belarusian folk costumes (Second Polish Republic, no copyright notice; State Museum of the History of Belarusian Literature).',
		'categories': ('Navahrudak', 'Traditional clothing of Belarus', 'Schools in Belarus', '1932 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Ученицы Новогрудской гимназии 1932',),
		'dedup_categories': ('Traditional clothing of Belarus', 'Navahrudak'),
	},
	{
		'idx': 19,
		'filename': 'Candlelit banquet of Radziwill family and guests in Niasviz Castle dining hall by M Fajans (1921-1935) - Niasviz Museum.jpg',
		'description_en': 'Interwar photograph by M. Fajans (Nieśwież, Second Polish Republic, 1921-1935, no copyright notice) showing 28 guests and members of the Radziwiłł family, including Princess Maria Róża Radziwiłł (née Branicka), seated along a candlelit banquet table inside Niasviž Castle (Niasviž Historical and Local Lore Museum).',
		'categories': ('Interior of Niasviž Castle', 'Niasviž Castle Complex', 'House of Radziwiłł', 'History of Niasviž', '1935 in Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Гости хозяева Несвижского замка за столом',),
		'dedup_categories': ('Interior of Niasviž Castle',),
	},
	{
		'idx': 20,
		'filename': 'Radziwill family and guests dining in Niasviz Castle hall side view by M Fajans (1921-1935) - Niasviz Museum.jpg',
		'description_en': 'Interwar photograph by M. Fajans (Nieśwież, Second Polish Republic, 1921-1935, no copyright notice) showing Princess Maria Róża Radziwiłł (née Branicka) and guests seated at a formal candlelit banquet inside Niasviž Castle (Niasviž Historical and Local Lore Museum).',
		'categories': ('Interior of Niasviž Castle', 'Niasviž Castle Complex', 'House of Radziwiłł', 'History of Niasviž', '1935 in Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Radziwill Nieswiez dining table',),
		'dedup_categories': ('Interior of Niasviž Castle',),
	},
	{
		'idx': 21,
		'filename': 'Princes Leon, Antoni Albrecht and Karol Radziwill on terrace of Niasviz Castle by M Fajans (1921-1935) - Niasviz Museum.jpg',
		'description_en': 'Interwar photograph by M. Fajans (Nieśwież, Second Polish Republic, 1921-1935, no copyright notice) showing Princes Leon, Antoni Albrecht, and Karol Radziwiłł seated in wicker armchairs with a hound on the terrace of Niasviž Castle (Niasviž Historical and Local Lore Museum).',
		'categories': ('Niasviž Castle Complex', 'House of Radziwiłł', 'History of Niasviž', '1935 in Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Князья Радзивиллы на террасе Несвижского замка',),
		'dedup_categories': ('House of Radziwiłł',),
	},
	{
		'idx': 22,
		'filename': 'Radziwill family and guests gathered in colonnaded hall of Niasviz Castle by M Fajans (1921-1935) - Niasviz Museum.jpg',
		'description_en': 'Interwar group photograph attributed to M. Fajans (Nieśwież, Second Polish Republic, 1921-1935, no copyright notice) showing hosts and guests assembled in an arched colonnaded reception hall of Niasviž Castle (Niasviž Historical and Local Lore Museum).',
		'categories': ('Interior of Niasviž Castle', 'Niasviž Castle Complex', 'House of Radziwiłł', 'History of Niasviž', '1935 in Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Гости и хозяева в одном из залов Несвижского замка',),
		'dedup_categories': ('Interior of Niasviž Castle',),
	},
	{
		'idx': 23,
		'filename': 'Parishioners and clergy outside Orthodox Church of St John the Baptist in Bliacyn (1936-1937) - Klieck Museum.jpg',
		'description_en': 'Interwar photograph showing Orthodox priests (including rector Father Mikalaj Chiltov) and parishioners gathered outside St. John the Baptist Orthodox Church in Bliačyn, Klieck District (Second Polish Republic, 1936-1937, no copyright notice; Museum of the History of Klieččyna).',
		'categories': ('Belarusian Orthodox Church', 'Klieck District', 'History of Klieck', '1937 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Блечинской церкви Клецк',),
		'dedup_categories': ('Klieck District',),
	},
	{
		'idx': 24,
		'filename': 'Market Square in Klieck on market day (1930-1937) - Klieck Museum.jpg',
		'description_en': 'Interwar street photograph inscribed "Kleck Rynek" showing crowds, wagons, and timber buildings on Market Square in Klieck near Słonimskaja Street (Second Polish Republic, 1930-1937, no copyright notice; Museum of the History of Klieččyna).',
		'categories': ('History of Klieck', 'Klieck', '1937 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Kleck Rynek', 'Рыночная площадь в Клецке'),
		'dedup_categories': ('History of Klieck', 'Klieck'),
	},
	{
		'idx': 25,
		'filename': 'Railway workers at timber sleeper impregnation plant in Maladziecna (1936-1937) - Minsk Regional Museum.jpg',
		'description_en': 'Interwar photograph showing railway workers beside tracks and industrial boilers at the timber sleeper impregnation plant ("Nasycalnia") at Maladziečna railway station (Second Polish Republic, 1936-1937, no copyright notice; Minsk Regional Museum of Local Lore).',
		'categories': ('History of Maladziečna', 'Maladziečna', '1937 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('шпалопропиточного завода Молодечно',),
		'dedup_categories': ('History of Maladziečna',),
	},
	{
		'idx': 26,
		'filename': 'Puslouski Palace in Kosava main Neo-Gothic facade by Jan Blazinski (1935-1938) - Pruzany Palace Museum.jpg',
		'description_en': 'Interwar photograph by Jan Błaziński showing the crenellated Neo-Gothic main facade and towers of Pusłoŭski Palace in Kosava (Second Polish Republic, 1935-1938, no copyright notice; Pružany Palace Estate Museum).',
		'categories': ('Kosava Castle', 'Kosava', '1938 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Kosava Castle 1938', 'Дворец в Коссово 1938'),
		'dedup_categories': ('Kosava Castle',),
	},
	{
		'idx': 29,
		'filename': 'Horka Street in Pruzany (1939) - Pruzany Palace Museum.jpg',
		'description_en': 'Interwar street photograph dated 1939 showing wooden houses, picket fences, trees, and local residents along Horka Street in Pružany (Second Polish Republic, spring-summer 1939, no copyright notice; Pružany Palace Estate Museum).',
		'categories': ('History of Pružany', 'Pružany', '1939 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Пружаны Улица Горка 1939', 'Pruzany 1939'),
		'dedup_categories': ('History of Pružany', 'Pružany'),
	},

	# --- 3. Pre-1931 BSSR Historical Photographs (5) ---
	{
		'idx': 31,
		'filename': 'Belarusian writer Maksim Harecki with wife Leanila Carniauskaja-Hareckaja and children (1923) - Belarusian Literature Museum.jpg',
		'description_en': 'Family studio portrait of Belarusian writer and lexicographer Maksim Harecki (1893-1938) with his wife, writer Leaniła Čarniaŭskaja-Hareckaja (1893-1976), son Leanid, and daughter Halina in 1923 (State Museum of the History of Belarusian Literature).',
		'categories': ('Maksim Harecki', '1923 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Maksim Harecki 1923', 'Максім Гарэцкі 1923'),
		'dedup_categories': ('Maksim Harecki',),
	},
	{
		'idx': 32,
		'filename': 'Delegates of the 1st Trade Union Conference of Kojdanau District (1925) - Dziarzynsk Museum.jpg',
		'description_en': 'Group photograph of delegates to the 1st Trade Union Conference of Kojdanaŭ District (modern Dziaržynsk, Byelorussian SSR) in 1925 (Dziaržynsk Regional Museum of History and Local Lore).',
		'categories': ('History of Dziaržynsk', 'Dziaržynsk', 'Dziaržynsk District', '1925 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('канферэнцыя прафсаюзаў Койданаўскага 1925',),
		'dedup_categories': ('History of Dziaržynsk', 'Dziaržynsk'),
	},
	{
		'idx': 33,
		'filename': 'Delegates of the 7th All-Belarusian Congress of Soviet Trade Employees (1925) - Dziarzynsk Museum.jpg',
		'description_en': 'Group photograph of delegates to the 7th All-Belarusian Congress of Soviet Trade Employees (Sovtorgsluzhashchie) in autumn 1925 (Dziaržynsk Regional Museum of History and Local Lore).',
		'categories': ('1925 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Всебелорусский съезд совторгслужащих 1925',),
		'dedup_categories': ('1925 in Belarus',),
	},
	{
		'idx': 34,
		'filename': 'Delegates of the 1st All-Belarusian Congress of Village Correspondents (1925) - Dziarzynsk Museum.jpg',
		'description_en': 'Group photograph of delegates to the 1st All-Belarusian Congress of Village Correspondents (Selkors) in 1925 (Dziaržynsk Regional Museum of History and Local Lore).',
		'categories': ('1925 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Всебелорусский Съезд Селькоров 1925',),
		'dedup_categories': ('1925 in Belarus',),
	},
	{
		'idx': 35,
		'filename': 'Political Department staff of the 2nd Border Division of the Western Front (July 1922) - Dziarzynsk Museum.jpg',
		'description_en': 'Group photograph mounted on embossed cardboard passe-partout showing officers and staff of the Political Department of the 2nd Border Division of the Western Front in early Red Army budenovka headgear (July 1922; Dziaržynsk Regional Museum of History and Local Lore).',
		'categories': ('Soviet Border Troops', 'History of Dziaržynsk', 'Dziaržynsk', '1922 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Политического отдела 2-й пограничной дивизии 1922',),
		'dedup_categories': ('Soviet Border Troops',),
	},
]


def _load_pool(meta_path: Path) -> dict[int, dict[str, Any]]:
	'''Load downloaded Batch 71 candidate metadata keyed by integer index.'''
	rows = json.loads(meta_path.read_text(encoding='utf-8'))
	return {int(r['idx']): r for r in rows}


def main() -> None:
	'''Run Batch 71 dry-run validation or live Wikimedia Commons upload + audit.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	pool = _load_pool(Path('downloads/batch71_historic_photos/candidates_meta.json'))

	all_cats = sorted({DKMF_COMMON_CATEGORY, *(c for item in ITEMS for c in item['categories'])})
	missing_cats: list[str] = []
	for cat_name in all_cats:
		cat_page = pywikibot.Category(commons_site, f'Category:{cat_name}')
		if not cat_page.exists() or cat_page.isCategoryRedirect():
			missing_cats.append(cat_name)
	if missing_cats:
		raise RuntimeError(f'Missing or redirected Commons categories: {missing_cats}')

	receipts_path = Path('batch71_receipts.json')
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
		if not raw_copy.get('Name') and item.get('name_fallback'):
			raw_copy['Name'] = item['name_fallback']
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
		print(f'BATCH 71 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
		f'BATCH 71 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, '
		f'redlinks={len(redlinks)} {redlinks}, '
		f'dedup_cache=(cats={len(dedup_cache.get("categories", {}))}, '
		f'info={len(dedup_cache.get("imageinfo", {}))}, '
		f'hashes={len(dedup_cache.get("dhashes", {}))})',
		flush=True,
	)


if __name__ == '__main__':
	main()
