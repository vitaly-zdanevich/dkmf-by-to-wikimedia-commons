'''Upload Batch 57 (52 visually verified flat 2D Western Belarusian press, Pastavy, Braslaŭ, Polotsk, and pre-1931 postcards from dkmf.by).

Covers:
- 4 Western Belarusian interwar press and trade publications (1937-1939):
  - 1937 Stankievič Belarusian Bookshop catalog (Wilno)
  - 1937 & 1938 Biełaruski letapis Nos. 8 and 1 (placed in Wikidata-linked Category:Lietapis Tavarystva bielaruskaj školy, Q13028779)
  - 1939 Firma "Woszczyna" Radziwiłłów beekeeping price list
- 3 HD interwar Pastavy photo-postcards by Wacław Białkowski (1655-1722 px, PD-Poland)
- 14 interwar Braslaŭ photo-postcards by Adolf Bejnarowicz (PD-Poland)
- 31 pre-1931 Polotsk, Belarusian rural, Crimean, Polish, French, British, German, and Russian Empire postcards
  (including 1914 Paris Place de l'Opéra mobilization postcard by Henri Rudaux, d. 1927, and two 1500 px 1910 German postcards)
- 3 lower/equal-resolution perceptual duplicates detected by `commons_dedup.py` (#43 Orsha, #58 & #64 Polotsk) recorded as `commons_higher_res_exists`.

Supports `--dry-run`, SHA-1 deduplication, perceptual Commons higher-res deduplication,
incremental receipts in `batch57_receipts.json`, and a post-upload live Commons audit.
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
	# --- 1. Western Belarusian Interwar Press & Trade Catalogs (4) ---
	{
		'idx': 5,
		'filename': 'Katalioh bielaruskich knih — Stankievic Bookshop catalog Wilno (1937) - Hudzevicy Museum.jpg',
		'description_en': '1937 Belarusian-language book catalog ("Каталёг беларускіх кніг") published by St. Stankievič Bookshop (Ostrobramska 2, Wilno) and printed at the Francysk Skaryna Belarusian Printing House (Hudzevicy State Literary and Local Lore Museum).',
		'categories': ('Belarusian-language books', 'Book catalogs', 'Vilnius'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 15,
		'filename': 'Bielaruski letapis magazine No. 8 (July 1937) - Minsk Regional Museum.jpg',
		'description_en': 'Front cover of Belarusian cultural and literary monthly magazine "Biełaruski letapis" (Беларускі летапіс), No. 8, July 1937 (Year II), published in Wilno, featuring the photograph "Narach" by Bolesława and Edmund Zdanowski (Minsk Regional Museum of Local Lore).',
		'categories': ('Lietapis Tavarystva bielaruskaj školy', 'Vilnius'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
	},
	{
		'idx': 17,
		'filename': 'Bielaruski letapis magazine No. 1 (April 1938) - Minsk Regional Museum.jpg',
		'description_en': 'Front cover of Belarusian cultural and literary monthly magazine "Biełaruski letapis" (Беларускі летапіс), No. 1, April 1938 (Year III), published in Wilno, featuring the photograph "Viasna" (Spring) by Bolesława and Edmund Zdanowski (Minsk Regional Museum of Local Lore).',
		'categories': ('Lietapis Tavarystva bielaruskaj školy', 'Vilnius'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
	},
	{
		'idx': 24,
		'filename': 'Firma Woszczyna Radziwillow beekeeping equipment price list (1939) - Nesvizh Museum.jpg',
		'description_en': '1939 Polish-language commercial price list for beeswax foundation and beekeeping supplies from Firma "Woszczyna" in Radziwiłłów near Brody (Nesvizh Museum of History and Local Lore).',
		'categories': ('Price lists', 'Documents of Poland', 'Niasviž'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},

	# --- 2. Interwar HD Pastavy Photo-Postcards by Wacław Białkowski (3, 1.7K HD, PD-Poland) ---
	{
		'idx': 73,
		'filename': 'Pastavy Market Square (Rynek w Postawach) photo-postcard by Waclaw Bialkowski (1930s) - Braslaw Museum.jpg',
		'description_en': 'Interwar Polish photo-postcard "Rynek w Postawach" showing a crowded market day on Pastavy Market Square in front of the Municipal Savings Bank building, photographed by Wacław Białkowski in 1930-1939 without copyright notice (Braslaŭ District Association of Museums).',
		'categories': ('Pastavy', 'Postcards of Belarus', 'Postcards of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
	},
	{
		'idx': 74,
		'filename': 'Pastavy County Administration (Starostwo Powiatowe w Postawach) photo-postcard by Waclaw Bialkowski (1930s) - Braslaw Museum.jpg',
		'description_en': 'Interwar Polish photo-postcard "Starostwo Powiatowe w Postawach" showing the neoclassical two-storey Pastavy County Administration building with the Polish national flag, photographed by Wacław Białkowski in 1930-1939 without copyright notice (Braslaŭ District Association of Museums).',
		'categories': ('Pastavy', 'Postcards of Belarus', 'Postcards of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
	},
	{
		'idx': 75,
		'filename': 'Pastavy Cloth Hall (Sukiennice w Postawach) photo-postcard by Waclaw Bialkowski (1930s) - Braslaw Museum.jpg',
		'description_en': 'Interwar Polish photo-postcard "Sukiennice w Postawach" showing the historic trading rows (Cloth Hall) and Orthodox church dome in Pastavy, photographed by Wacław Białkowski in 1930-1939 without copyright notice (Braslaŭ District Association of Museums).',
		'categories': ('Pastavy', 'Postcards of Belarus', 'Postcards of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
	},

	# --- 3. Interwar Braslaŭ Photo-Postcards by Adolf Bejnarowicz (14, PD-Poland) ---
	{
		'idx': 66,
		'filename': 'Braslaw Lake Naviaty and Castle Hill (Jezioro Nowiato i gora Zamkowa) postcard by Adolf Bejnarowicz (1930s) - Braslaw Museum.jpg',
		'description_en': 'Interwar Polish photo-postcard "BRASŁAW. Jezioro Nowiato i góra Zamkowa" showing Lake Naviaty and Castle Hill in Braslaŭ, photographed by Adolf Bejnarowicz in 1930-1939 without copyright notice (Braslaŭ District Association of Museums).',
		'categories': ('Braslaŭ', 'Postcards of Belarus', 'Postcards of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
	},
	{
		'idx': 67,
		'filename': 'Braslaw Lake Dryviaty open water view (Jezioro Drywiaty) postcard by Adolf Bejnarowicz (1930s) - Braslaw Museum.jpg',
		'description_en': 'Interwar Polish photo-postcard "BRASŁAW. Jezioro Drywiaty" showing an expanse of Lake Dryviaty in Braslaŭ, photographed by Adolf Bejnarowicz in 1930-1939 without copyright notice (Braslaŭ District Association of Museums).',
		'categories': ('Braslaŭ', 'Dryviaty Lake', 'Postcards of Belarus', 'Postcards of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
	},
	{
		'idx': 68,
		'filename': 'Braslaw Lake Dryviaty sailing regatta start (Start zaglowek do regat) postcard by Adolf Bejnarowicz (1930s) - Braslaw Museum.jpg',
		'description_en': 'Interwar Polish photo-postcard "BRASŁAW. Jezioro Drywiaty. Start żaglówek do regat" showing sailboats lined up for a regatta on Lake Dryviaty, photographed by Adolf Bejnarowicz in 1930-1939 without copyright notice (Braslaŭ District Association of Museums).',
		'categories': ('Braslaŭ', 'Dryviaty Lake', 'Postcards of Belarus', 'Postcards of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
	},
	{
		'idx': 69,
		'filename': 'Braslaw Lake Dryviaty LMK marina sailboats (Przystan L.M.K.) postcard by Adolf Bejnarowicz (1930s) - Braslaw Museum.jpg',
		'description_en': 'Interwar Polish photo-postcard "BRASŁAW. Jezioro Drywiaty. Przystań L.M.K." showing sailboats moored at the Maritime and Colonial League (LMK) yacht pier on Lake Dryviaty, photographed by Adolf Bejnarowicz in 1930-1939 without copyright notice (Braslaŭ District Association of Museums).',
		'categories': ('Braslaŭ', 'Dryviaty Lake', 'Postcards of Belarus', 'Postcards of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
	},
	{
		'idx': 70,
		'filename': 'Braslaw Lake Dryviaty LMK wooden boathouse (Przystan L.M.K.) postcard by Adolf Bejnarowicz (1930s) - Braslaw Museum.jpg',
		'description_en': 'Interwar Polish photo-postcard "BRASŁAW. Jezioro Drywiaty. Przystań L.M.K." showing the wooden LMK yacht club boathouse and watchtower on Lake Dryviaty, photographed by Adolf Bejnarowicz in 1930-1939 without copyright notice (Braslaŭ District Association of Museums).',
		'categories': ('Braslaŭ', 'Dryviaty Lake', 'Postcards of Belarus', 'Postcards of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
	},
	{
		'idx': 71,
		'filename': 'Braslaw panorama from Castle Hill (Widok z gory Zamkowej) postcard by Adolf Bejnarowicz (1930s) - Braslaw Museum.jpg',
		'description_en': 'Interwar Polish photo-postcard "BRASŁAW. Widok z góry Zamkowej" showing the eastern panorama of Braslaŭ with the Church of the Nativity of the Blessed Virgin Mary and Orthodox church, photographed by Adolf Bejnarowicz in 1930-1939 without copyright notice (Braslaŭ District Association of Museums).',
		'categories': ('Braslaŭ', 'Postcards of Belarus', 'Postcards of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
	},
	{
		'idx': 72,
		'filename': 'Braslaw 3 Maja Street and administrative square photo-postcard by Adolf Bejnarowicz (1930s) - Braslaw Museum.jpg',
		'description_en': 'Interwar Polish photo-postcard showing 3 Maja Street and a two-storey masonry building near the county administration square in Braslaŭ, photographed by Adolf Bejnarowicz in 1930-1939 without copyright notice (Braslaŭ District Association of Museums).',
		'categories': ('Braslaŭ', 'Postcards of Belarus', 'Postcards of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
	},
	{
		'idx': 76,
		'filename': 'Braslaw high shore of Lake Dryviaty (Brzeg jeziora Drywiaty) postcard by Adolf Bejnarowicz (1930s) - Braslaw Museum.jpg',
		'description_en': 'Interwar Polish photo-postcard "BRASŁAW. Brzeg jeziora Drywiaty" showing the steep shoreline of Lake Dryviaty, photographed by Adolf Bejnarowicz in 1930-1939 without copyright notice (Braslaŭ District Association of Museums).',
		'categories': ('Braslaŭ', 'Dryviaty Lake', 'Postcards of Belarus', 'Postcards of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
	},
	{
		'idx': 77,
		'filename': 'Braslaw Czerwony Bor pine forest and Lake Bierazhe shore postcard by Adolf Bejnarowicz (1930s) - Braslaw Museum.jpg',
		'description_en': 'Interwar Polish photo-postcard "BRASŁAW. Czerwony Bór i brzeg jeziora Bereże" showing the pine woods and sandy beach along Lake Bierazhe, photographed by Adolf Bejnarowicz in 1930-1939 without copyright notice (Braslaŭ District Association of Museums).',
		'categories': ('Braslaŭ', 'Postcards of Belarus', 'Postcards of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
	},
	{
		'idx': 78,
		'filename': 'Braslaw County Administration Building (Gmach Starostwa Powiat.) postcard by Adolf Bejnarowicz (1930s) - Braslaw Museum.jpg',
		'description_en': 'Interwar Polish photo-postcard "BRASŁAW. Gmach Starostwa Powiat." showing the Braslaŭ County Administration headquarters, photographed by Adolf Bejnarowicz in 1930-1939 without copyright notice (Braslaŭ District Association of Museums).',
		'categories': ('Braslaŭ', 'Postcards of Belarus', 'Postcards of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
	},
	{
		'idx': 79,
		'filename': 'Braslaw reedy shore of Lake Dryviaty (Jezioro Drywiaty) postcard by Adolf Bejnarowicz (1930s) - Braslaw Museum.jpg',
		'description_en': 'Interwar Polish photo-postcard "BRASŁAW. Jezioro Drywiaty" showing the reed-lined shoreline of Lake Dryviaty, photographed by Adolf Bejnarowicz in 1930-1939 without copyright notice (Braslaŭ District Association of Museums).',
		'categories': ('Braslaŭ', 'Dryviaty Lake', 'Postcards of Belarus', 'Postcards of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
	},
	{
		'idx': 80,
		'filename': 'Braslaw Lake Bierazhe view (Jezioro Bereze) postcard by Adolf Bejnarowicz (1930s) - Braslaw Museum.jpg',
		'description_en': 'Interwar Polish photo-postcard "BRASŁAW. Jezioro Bereże" showing Lake Bierazhe and surrounding fields near Braslaŭ, photographed by Adolf Bejnarowicz in 1930-1939 without copyright notice (Braslaŭ District Association of Museums).',
		'categories': ('Braslaŭ', 'Postcards of Belarus', 'Postcards of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
	},
	{
		'idx': 81,
		'filename': 'Braslaw Monument to Marshal Jozef Pilsudski (Pomnik Marszalka J. Pilsudskiego) postcard by Adolf Bejnarowicz (1935-1939) - Braslaw Museum.jpg',
		'description_en': 'Interwar Polish photo-postcard "BRASŁAW. Pomnik Marszałka J. Piłsudskiego" showing the 1935 monument bust to Marshal Józef Piłsudski in Braslaŭ, photographed by Adolf Bejnarowicz in 1935-1939 without copyright notice (Braslaŭ District Association of Museums).',
		'categories': ('Braslaŭ', 'Postcards of Belarus', 'Postcards of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
	},
	{
		'idx': 82,
		'filename': 'Braslaw Castle Hill view of Lake Naviaty and surroundings postcard by Adolf Bejnarowicz (1930s) - Braslaw Museum.jpg',
		'description_en': 'Interwar Polish photo-postcard "BRASŁAW. Widok z góry Zamkowej na jezioro Nowiato i okolice" looking northeast across Lake Naviaty from Castle Hill, photographed by Adolf Bejnarowicz in 1930-1939 without copyright notice (Braslaŭ District Association of Museums).',
		'categories': ('Braslaŭ', 'Postcards of Belarus', 'Postcards of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
	},

	# --- 4. Polotsk Unique Pre-1917 Postcards (6) ---
	{
		'idx': 54,
		'filename': 'Polotsk Gruss aus Polotzk 1812 Monument and St. Nicholas Cathedral postcard (1901) - Polotsk Museum-Reserve.jpg',
		'description_en': 'Early Russian Empire postcard "Полацкъ. Gruss aus Polotzk" (published by Sh. Gofenshefer bookshop, dated 1901 in manuscript) showing the 1812 Patriotic War Monument in front of St. Nicholas Cathedral in Polotsk (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Polotsk', 'Postcards of Belarus', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 55,
		'filename': 'Polotsk 1812 Monument and St. Nicholas Cathedral street postcard (pre-1917) - Polotsk Museum-Reserve.jpg',
		'description_en': 'Pre-1917 Russian Empire postcard "Полоцкъ. Памятникъ 1812 г. Николаевскій соборъ" showing the 1812 Monument and St. Nicholas Cathedral in Polotsk (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Polotsk', 'Postcards of Belarus', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 56,
		'filename': 'Polotsk panorama from Zadvinnie across the Western Dvina postcard (pre-1917) - Polotsk Museum-Reserve.jpg',
		'description_en': 'Pre-1917 Russian Empire postcard "Полоцкъ" showing a riverfront view of Polotsk from Zadvinnie across the Western Dvina River with a boat in the foreground (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Polotsk', 'Postcards of Belarus', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 59,
		'filename': 'Polotsk Spaso-Yevfrosiniyevsky Monastery gate bell tower sepia postcard (pre-1917) - Polotsk Museum-Reserve.jpg',
		'description_en': 'Pre-1917 Russian Empire sepia postcard "Полоцкъ. Спасо-Евфросиньевскій монастырь" showing the gate bell tower and domes of Saint Euphrosyne Convent in Polotsk (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Polotsk', 'Postcards of Belarus', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 61,
		'filename': 'Polotsk Upper Castle Saint Sophia Cathedral Livshits edition postcard (pre-1917) - Polotsk Museum-Reserve.jpg',
		'description_en': 'Pre-1917 Russian Empire postcard "Полоцкъ. Верхній Замокъ. Софійскій Соборъ." published by M. M. Livshits stationery store showing Saint Sophia Cathedral and the Basilian Monastery from the south (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Polotsk', 'Postcards of Belarus', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 63,
		'filename': 'Polotsk aerial panorama looking east Livshits edition postcard (pre-1917) - Polotsk Museum-Reserve.jpg',
		'description_en': 'Pre-1917 Russian Empire postcard "Полоцкъ. Видъ На Восточную Сторону" published by M. M. Livshits stationery store showing an elevated panorama of Polotsk with Epiphany Cathedral on the right (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Polotsk', 'Postcards of Belarus', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},

	# --- 5. Belarusian Rural & Church Pre-1931 Postcards (3) ---
	{
		'idx': 52,
		'filename': 'In the village (Na vioscy) Belarusian rural postcard (pre-1917) - Bahdanovich Museum.jpg',
		'description_en': 'Pre-1917 Russian Empire photographic postcard "На вёсцы" depicting rural wooden houses and villagers in Belarus (Maksim Bahdanovich Museum).',
		'categories': ('Postcards of Belarus', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 53,
		'filename': 'At the pasture (Na vyganie) Belarusian rural postcard (pre-1917) - Bahdanovich Museum.jpg',
		'description_en': 'Pre-1917 Russian Empire photographic postcard "На выгане" depicting Belarusian villagers herding livestock under a tree (Maksim Bahdanovich Museum).',
		'categories': ('Postcards of Belarus', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 65,
		'filename': 'Roman Catholic church in Dobromysl (Kasciol u Dabramysli) postcard (1920) - Bahdanovich Museum.jpg',
		'description_en': '1920 photographic postcard mounted on card depicting the wooden Roman Catholic church and belfry in Dobromysl (Касцёл у Дабрамыслі) (Maksim Bahdanovich Museum).',
		'categories': ('Roman Catholic churches in Belarus', 'Postcards of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
	},

	# --- 6. European, WWI & Crimean Pre-1931 Postcards (6) ---
	{
		'idx': 20,
		'filename': 'Czestochowa Jasna Gora church courtyard and Potocki Gate postcard (1910) - Minsk Regional Museum.jpg',
		'description_en': 'Early 20th-century tinted postcard "Pamiątka z Częstochowy. Cmentarz kościelny z Bramą Potockich" depicting Jasna Góra Monastery courtyard in Częstochowa (Minsk Regional Museum of Local Lore).',
		'categories': ('Postcards of Częstochowa', 'Jasna Góra', 'Postcards of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 23,
		'filename': 'Jack race sack race on steamship deck British postcard (1920) - Minsk Regional Museum.jpg',
		'description_en': '1920 British postcard titled "Jack Race" showing passengers competing in a sack race on the deck of a steamship (Minsk Regional Museum of Local Lore).',
		'categories': ('Postcards of the United Kingdom',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-anon-70'},
	},
	{
		'idx': 28,
		'filename': 'Krakow Main Market Square Sukiennice and Town Hall Tower postcard (1910) - Minsk Regional Museum.jpg',
		'description_en': 'Early 20th-century postcard showing Kraków Main Market Square (Rynek Główny), Cloth Hall (Sukiennice), Town Hall Tower, and Church of St. Adalbert (Minsk Regional Museum of Local Lore).',
		'categories': ('Postcards of Kraków', 'Postcards of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 45,
		'filename': 'Paris Place de l Opera mobilization demonstration 2 August 1914 postcard by Henri Rudaux - Klimavichy Museum.jpg',
		'description_en': '1914 Russian Empire World War I postcard reproducing Henri-Edmond Rudaux\'s (1870-1927) drawing "Place de l\'Opéra, Dimanche 2 août 1914" ("Парижъ въ ночь на 20 іюля. Манифестація по поводу объявленія Германіей войны Россіи") depicting crowds waving Allied flags in Paris on the outbreak of WWI (Klimavichy District Museum of Local Lore).',
		'categories': ('World War I postcards', 'Postcards of Paris', 'Postcards of France'),
		'rights_kwargs': {'force_authors': ['Henri Rudaux'], 'author_death_year': 1927},
	},
	{
		'idx': 50,
		'filename': 'Simeiz seashore Crimea Yu. Volkova Yalta postcard (pre-1917) - Bahdanovich Museum.jpg',
		'description_en': 'Pre-1917 Russian Empire postcard "Берегъ моря Симеизъ" published by Yu. Volkova Bookshop in Yalta showing the Crimean coast at Simeiz (Maksim Bahdanovich Museum).',
		'categories': ('Postcards of Crimea', 'Simeiz', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 51,
		'filename': 'Oreanda seashore Crimea Granbergs Stockholm Yu. Volkova postcard (pre-1917) - Bahdanovich Museum.jpg',
		'description_en': 'Pre-1917 Russian Empire postcard "Берегъ моря Ореанда" printed by Granbergs K. Stockholm for Yu. Volkova Bookshop in Yalta showing coastal cliffs at Oreanda, Crimea (Maksim Bahdanovich Museum).',
		'categories': ('Postcards of Crimea', 'Oreanda', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},

	# --- 7. Pre-1918 Art & Greeting Postcards (16) ---
	{
		'idx': 19,
		'filename': 'Madonna and Child after Cuno von Bodenhausen postcard (1910) - Minsk Regional Museum.jpg',
		'description_en': 'Early 20th-century Russian Empire postcard "Боденгаузенъ. Мадонна" reproducing the Madonna and Child painting ("Eine Vision") by German painter Cuno von Bodenhausen (1852-1931) (Minsk Regional Museum of Local Lore).',
		'categories': ('Postcards of the Russian Empire',),
		'rights_kwargs': {'force_authors': ['Cuno von Bodenhausen'], 'author_death_year': 1931},
	},
	{
		'idx': 25,
		'filename': 'Happy Easter woman and girl with egg Russian Empire postcard (1910) - NHM Belarus.jpg',
		'description_en': 'Early 20th-century Russian Empire Easter greeting postcard "Со Светлой Пасхой" printed in Germany showing a woman and a girl holding a decorated Easter egg (National Historical Museum of the Republic of Belarus).',
		'categories': ('Easter postcards of the Russian Empire', 'Postcards of Germany'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 26,
		'filename': 'Merry Christmas three deer in winter forest Russian Empire postcard (1910) - NHM Belarus.jpg',
		'description_en': 'Early 20th-century Russian Empire Christmas greeting postcard "Съ Рождествомъ Христовымъ!" printed in Germany depicting three deer by a snow-covered chapel in a pine forest (National Historical Museum of the Republic of Belarus).',
		'categories': ('Christmas postcards', 'Postcards of Germany', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 27,
		'filename': 'Happy New Year two girls with umbrella Russian Empire postcard (1910) - NHM Belarus.jpg',
		'description_en': 'Early 20th-century Russian Empire New Year greeting postcard "Съ Новымъ годомъ" depicting two children under an umbrella (National Historical Museum of the Republic of Belarus).',
		'categories': ('New Year postcards', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 29,
		'filename': 'Happy New Year daisies and horseshoe Russian Empire postcard (1910) - NHM Belarus.jpg',
		'description_en': 'Early 20th-century Russian Empire New Year greeting postcard "Поздравляю съ Новымъ Годомъ!" printed in Germany featuring daisies and a lucky horseshoe medallion (National Historical Museum of the Republic of Belarus).',
		'categories': ('New Year postcards', 'Postcards of Germany', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 30,
		'filename': 'Frohliche Weihnachten angel with Christmas bell postcard (1910) - NHM Belarus.jpg',
		'description_en': 'Early 20th-century German-language Christmas greeting postcard "Fröhliche Weihnachten" showing an angel ringing a golden bell over a snowy forest (National Historical Museum of the Republic of Belarus).',
		'categories': ('Christmas postcards', 'Postcards of Germany'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 31,
		'filename': 'Christ is Risen woman portrait Russian Empire Easter postcard (1910) - NHM Belarus.jpg',
		'description_en': 'Early 20th-century Russian Empire photographic Easter greeting postcard "Христосъ Воскресъ" showing a woman in a wide-brimmed hat (National Historical Museum of the Republic of Belarus).',
		'categories': ('Easter postcards of the Russian Empire', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 32,
		'filename': 'Latvian Easter postcard hare in spectacles with willow twigs and chicks (1910) - Hrodna Museum of History of Religion.jpg',
		'description_en': 'Early 20th-century Latvian Easter greeting postcard "Priecīgas Lieldienas" depicting a dressed hare in spectacles carrying pussy willow branches and chicks (Grodno State Museum of History of Religion).',
		'categories': ('Easter postcards', 'Postcards of Latvia'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 33,
		'filename': 'Merry Christmas snowy village bridge Russian Empire postcard (1910) - NHM Belarus.jpg',
		'description_en': 'Early 20th-century Russian Empire Christmas greeting postcard "Съ Рождествомъ Христовымъ!" featuring an oval winter landscape of a stone bridge and snow-covered cottage (National Historical Museum of the Republic of Belarus).',
		'categories': ('Christmas postcards', 'Postcards of Germany', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 36,
		'filename': 'Die besten Gluckwunsche zum neuen Jahre German New Year photo-postcard (1910) - Minsk Regional Museum.jpg',
		'description_en': 'Early 20th-century German Empire photographic New Year greeting postcard "Die besten Glückwünsche zum neuen Jahre" showing a woman raising a punch ladle over a flaming bowl (Minsk Regional Museum of Local Lore).',
		'categories': ('New Year postcards', 'Postcards of Germany'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 37,
		'filename': 'Herzlichste Gratulation zum Geburtstage German birthday family photo-postcard (1910) - Minsk Regional Museum.jpg',
		'description_en': 'Early 20th-century German Empire photographic birthday greeting postcard "Herzlichste Gratulation zum Geburtstage" showing a family gathered around a festive table (Minsk Regional Museum of Local Lore).',
		'categories': ('Postcards of Germany',),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 39,
		'filename': 'Christ is Risen decorated blue Easter egg Russian Empire postcard (1914) - Klimavichy Museum.jpg',
		'description_en': 'Pre-1915 Russian Empire Easter greeting postcard "Христосъ Воскресе" printed in Germany featuring a floral decorated Easter egg (Klimavichy District Museum of Local Lore).',
		'categories': ('Easter postcards of the Russian Empire', 'Postcards of Germany'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 40,
		'filename': 'Happy Easter chick in eggshell Russian Empire postcard (1914) - Klimavichy Museum.jpg',
		'description_en': 'Pre-1915 Russian Empire Easter greeting postcard "Съ праздникомъ Св. Пасхи" printed in Germany showing a chick dressed in an eggshell holding flowers (Klimavichy District Museum of Local Lore).',
		'categories': ('Easter postcards of the Russian Empire', 'Postcards of Germany'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 46,
		'filename': 'Happy New Year family at festive table Russian Empire postcard (pre-1917) - Klimavichy Museum.jpg',
		'description_en': 'Pre-1917 Russian Empire photographic New Year greeting postcard "Съ Новымъ Годомъ" depicting a family at a festive table with a samovar and fruit (Klimavichy District Museum of Local Lore).',
		'categories': ('New Year postcards', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 47,
		'filename': 'Merry Christmas snowy spruce branch Russian Empire postcard (pre-1917) - Klimavichy Museum.jpg',
		'description_en': 'Pre-1917 Russian Empire Christmas greeting postcard "Съ Рождествомъ Христовымъ!" featuring a snow-covered spruce branch with pinecones (Klimavichy District Museum of Local Lore).',
		'categories': ('Christmas postcards', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 49,
		'filename': 'New Year mother and children by Christmas tree Russian Empire postcard (pre-1917) - Bahdanovich Museum.jpg',
		'description_en': 'Pre-1917 Russian Empire hand-tinted photographic New Year postcard depicting a mother and two children beside a decorated Christmas tree (Maksim Bahdanovich Museum).',
		'categories': ('New Year postcards', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},

	# --- 8. Verified Higher/Equal-Resolution Commons Duplicates (live-checked by commons_dedup.py -> skipped) ---
	{
		'idx': 43,
		'filename': 'Orsha Post Office pre-1917 postcard duplicate candidate.jpg',
		'description_en': 'Duplicate candidate checked against existing higher-resolution Orsha Post Office postcard on Commons.',
		'categories': ('Postcards of Belarus',),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Orsha post office', 'Орша почта'),
		'dedup_categories': ('Orša', 'Postcards of Orsha'),
	},
	{
		'idx': 58,
		'filename': 'Polotsk Western Dvina Bridge pre-1917 postcard duplicate candidate.jpg',
		'description_en': 'Duplicate candidate checked against existing higher-resolution Polotsk bridge postcard on Commons.',
		'categories': ('Polotsk',),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Polotsk bridge Dvina',),
		'dedup_categories': ('Polotsk',),
	},
	{
		'idx': 64,
		'filename': 'Polotsk Polozk panorama 1917 postcard duplicate candidate.jpg',
		'description_en': 'Duplicate candidate checked against existing equal-resolution Polotsk Polozk panorama on Commons.',
		'categories': ('Polotsk',),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
		'dedup_queries': ('Polozk postcard',),
		'dedup_categories': ('Polotsk',),
	},
]


def main() -> None:
	'''Dry-run or upload Batch 57 to Wikimedia Commons with pre-upload dedup and live audit.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	pool = {m['idx']: m for m in json.loads(Path('downloads/batch57_postcards_press/candidates_meta.json').read_text(encoding='utf-8'))}

	commons_site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		commons_site.login()

	all_cats = sorted({c for item in ITEMS for c in item['categories']} | {DKMF_COMMON_CATEGORY})
	missing_cats: list[str] = []
	for i in range(0, len(all_cats), 40):
		chunk = [f'Category:{c}' for c in all_cats[i:i + 40]]
		res = commons_site.simple_request(action='query', titles='|'.join(chunk)).submit()
		for p in res['query']['pages'].values():
			if 'missing' in p:
				missing_cats.append(p['title'])
	if missing_cats:
		raise RuntimeError(f'Missing Commons categories before upload: {missing_cats}')

	receipts_path = Path('batch57_receipts.json')
	receipts: list[dict[str, Any]] = (
		json.loads(receipts_path.read_text(encoding='utf-8')) if receipts_path.exists() else []
	)
	done_idxs = {r.get('idx') for r in receipts if r.get('status') in ('uploaded', 'duplicate_sha1', 'commons_higher_res_exists')}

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
		force_authors = rkwargs.pop('force_authors', None)
		if force_authors is not None:
			raw_copy['Authors'] = force_authors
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
			dedup_note = ' [DEDUP-CHECK]' if item.get('dedup_queries') or item.get('dedup_categories') else ''
			print(f'[{pos}/{total}] DRY-RUN OK: #{item["idx"]} ({dims_tag}) {fname} | {tag}{dedup_note}', flush=True)
			continue

		if item.get('dedup_queries') or item.get('dedup_categories'):
			matches = find_commons_higher_res_matches(
				commons_site,
				img_path,
				search_queries=item.get('dedup_queries', ()),
				categories=item.get('dedup_categories', ()),
				max_hamming=10,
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

		summary = f'Upload public domain 2D postcard/periodical ({dims_tag}) from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
		print(f'BATCH 57 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
	print(f'BATCH 57 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
