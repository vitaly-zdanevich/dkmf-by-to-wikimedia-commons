'''Upload Batch 51 (60 visually verified pre-1931 Belarusian city-view and historical art postcards from dkmf.by, Part 1).

Covers:
- Polotsk (20 distinct high-res pre-1925 views: St. Sophia Cathedral, Teachers Seminary,
  Upper Castle, Epiphany Monastery, St. Euphrosyne Monastery, 1812 Monument, Dvina bridges,
  Market Square, Girls Gymnasium, winter sleighs, steamboats)
- Gomel (9 pre-1918 views: Palace & Park, Railway Station, Feldmarshalskaya & Rumyantsevskaya
  Streets, Poniatowski equestrian monument, Paskevich statue, Chinese Gazebo, Sozh River)
- Nesvizh (7 pre-1918 views: Great Synagogue, Radziwill Castle, Radziwill Estate HQ,
  Higher Primary School, Rosenberg Girls Gymnasium, 40th Artillery Brigade, Seminary boarding)
- Vitebsk (5 pre-1917 views: Evangelical Lutheran Church, Dvina embankment, Zamkovaya Street,
  Smolenskaya Street & Stone Bridge, Assumption Cathedral)
- Baranavichy (3), Hrodna (4), Minsk (2), Hlybokaye (2: 2K House of Podnos Trading Row +
  Prof. I. M. Minsky), Slonim (1), Studyanka/Barysau (1: 1812 Berezina crossing), Druya (1),
  Dobramysl (1), plus master art postcards by Ivan Bilibin (d. 1942), Vasily Vereshchagin
  (d. 1904), Artur Grottger (d. 1867), and Cuno von Bodenhausen (d. 1931).

Supports `--dry-run`, SHA-1 deduplication, incremental receipts in
`batch51_receipts.json`, and a post-upload live Commons audit.
'''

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
from dkmf_client import parse_exhibit_json
import rights


ITEMS: list[dict[str, Any]] = [
	# --- Nesvizh (7) ---
	{
		'idx': 2,
		'filename': 'Nesvizh Higher Primary School pre-1917 postcard (Aizenshtadt pub.) - Nesvizh Museum.jpg',
		'description_en': 'Pre-1917 Russian Empire postcard showing the Higher Primary School in Nesvizh ("Высшее начальное училище въ г. Несвиже", published by Aizenshtadt, Nesvizh Historical and Local Lore Museum).',
		'categories': ('Postcards of Belarus', 'Niasviž'),
		'rights_kwargs': {'anonymous_published_country': 'RU', 'allow_anonymous_override': True},
	},
	{
		'idx': 4,
		'filename': 'Nesvizh 6th Battery of 40th Artillery Brigade pre-1917 postcard (Aizenshtadt pub.) - Nesvizh Museum.jpg',
		'description_en': 'Pre-1917 Russian Empire postcard showing the 6th Battery of the 40th Artillery Brigade and regimental band quarters in Nesvizh (published by Aizenshtadt, Nesvizh Historical and Local Lore Museum).',
		'categories': ('Postcards of Belarus', 'Niasviž'),
		'rights_kwargs': {'anonymous_published_country': 'RU', 'allow_anonymous_override': True},
	},
	{
		'idx': 5,
		'filename': 'Nesvizh 5th Battery of 40th Artillery Brigade pre-1917 postcard (Aizenshtadt pub.) - Nesvizh Museum.jpg',
		'description_en': 'Pre-1917 Russian Empire postcard showing the 5th Battery of the 40th Artillery Brigade barracks in Nesvizh (published by Aizenshtadt, Nesvizh Historical and Local Lore Museum).',
		'categories': ('Postcards of Belarus', 'Niasviž'),
		'rights_kwargs': {'anonymous_published_country': 'RU', 'allow_anonymous_override': True},
	},
	{
		'idx': 26,
		'filename': 'Nesvizh Rosenberg Private Girls Gymnasium pre-1917 postcard (Aizenshtadt pub.) - Nesvizh Museum.jpg',
		'description_en': 'Pre-1917 Russian Empire postcard showing the Rosenberg Private Girls Gymnasium in Nesvizh (published by Aizenshtadt, Nesvizh Historical and Local Lore Museum).',
		'categories': ('Postcards of Belarus', 'Niasviž'),
		'rights_kwargs': {'anonymous_published_country': 'RU', 'allow_anonymous_override': True},
	},
	{
		'idx': 41,
		'filename': 'Nesvizh 2nd Battalion 40th Artillery Brigade courtyard pre-1917 postcard - Nesvizh Museum.jpg',
		'description_en': 'Pre-1917 Russian Empire postcard showing the courtyard of the 2nd Battalion of the 40th Artillery Brigade in Nesvizh (published by Aizenshtadt, Nesvizh Historical and Local Lore Museum).',
		'categories': ('Postcards of Belarus', 'Niasviž'),
		'rights_kwargs': {'anonymous_published_country': 'RU', 'allow_anonymous_override': True},
	},
	{
		'idx': 42,
		'filename': 'Nesvizh Teachers Seminary boarding house pre-1917 postcard - Nesvizh Museum.jpg',
		'description_en': 'Pre-1917 Russian Empire postcard showing the boarding house and teachers\' quarters of the Nesvizh Teachers Seminary (published by Aizenshtadt, Nesvizh Historical and Local Lore Museum).',
		'categories': ('Postcards of Belarus', 'Niasviž'),
		'rights_kwargs': {'anonymous_published_country': 'RU', 'allow_anonymous_override': True},
	},
	{
		'idx': 84,
		'filename': 'Nesvizh Great Synagogue pre-1917 historical postcard (Aizenshtadt pub.) - Nesvizh Museum.jpg',
		'description_en': 'Pre-1917 Russian Empire postcard depicting the historic Great Synagogue in Nesvizh ("Большая Синагога въ г. Несвиже", published by Aizenshtadt, Nesvizh Historical and Local Lore Museum).',
		'categories': ('Postcards of Belarus', 'Niasviž'),
		'rights_kwargs': {'anonymous_published_country': 'RU', 'allow_anonymous_override': True},
	},
	{
		'idx': 88,
		'filename': 'Nesvizh Radziwill Castle from the lake pre-1917 postcard - Nesvizh Museum.jpg',
		'description_en': 'Pre-1917 postcard showing Nesvizh Radziwiłł Castle seen across the lake ("Замокъ князей Радзивилловъ со стороны озера", published by N. Kaplan, Nesvizh Historical and Local Lore Museum).',
		'categories': ('Postcards of Belarus', 'Niasviž'),
		'rights_kwargs': {'anonymous_published_country': 'RU', 'allow_anonymous_override': True},
	},
	{
		'idx': 190,
		'filename': 'Nesvizh Prince Radziwill Chief Estate Administration pre-1917 postcard - Nesvizh Castle Museum.jpg',
		'description_en': 'Pre-1917 postcard showing the Chief Administration building of the Prince Radziwiłł estates in Nesvizh ("Главное управленіе Князя Радзивилла въ г. Несвижѣ", Nesvizh Museum-Reserve).',
		'categories': ('Postcards of Belarus', 'Niasviž'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},

	# --- Polotsk (20 distinct views) ---
	{
		'idx': 6,
		'filename': 'Polotsk Teachers Seminary historical postcard (1915) - Polotsk Museum-Reserve.jpg',
		'description_en': '1915 Russian Empire postcard showing the Polotsk Teachers Seminary ("Полоцкъ. Учительская Семинарія", National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Postcards of Belarus', 'Polotsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 7,
		'filename': 'Polotsk Upper Castle and Saint Sophia Cathedral historical postcard (pre-1917) - Polotsk Museum-Reserve.jpg',
		'description_en': 'Pre-1917 postcard showing the Upper Castle and Saint Sophia Cathedral in Polotsk ("Полоцкъ. Верхній замок, Софійскій соборъ", National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Postcards of Belarus', 'Polotsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 8,
		'filename': 'Polotsk Lutheran Church WWI German postcard Kirche in Polozk (1918-1920) - Polotsk Museum-Reserve.jpg',
		'description_en': '1918-1920 WWI German postcard showing the church and crowd in Polotsk ("Kirche in Polozk", National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Postcards of Belarus', 'Polotsk', 'World War I postcards'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 9,
		'filename': 'Polotsk main street and St. Nicholas Cathedral WWI postcard Gruss aus Polozk (1918-1920) - Polotsk Museum-Reserve.jpg',
		'description_en': 'High-resolution 1918-1920 WWI German postcard "Gruss aus Polozk" showing pedestrians on the main street looking toward St. Nicholas Cathedral (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Postcards of Belarus', 'Polotsk', 'World War I postcards'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 10,
		'filename': 'Polotsk St. Nicholas Cathedral and 1812 Monument colorized postcard (pre-1917) - Polotsk Museum-Reserve.jpg',
		'description_en': 'Pre-1917 colorized postcard depicting St. Nicholas Cathedral and the Monument to the Patriotic War of 1812 in Polotsk (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Postcards of Belarus', 'Polotsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 11,
		'filename': 'Polotsk Dvina iron bridge WWI German postcard Blick auf Polozk (1918-1920) - Polotsk Museum-Reserve.jpg',
		'description_en': 'High-resolution 1918-1920 WWI German postcard "Blick auf Polozk" showing the iron truss bridge over the Western Dvina River (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Postcards of Belarus', 'Polotsk', 'World War I postcards'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 51,
		'filename': 'Polotsk Market arcade WWI German postcard Polozk Markt (1918-1925) - Polotsk Museum-Reserve.jpg',
		'description_en': '1918-1925 German postcard "Polozk. Markt" showing the market arcade and street life in Polotsk (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Postcards of Belarus', 'Polotsk', 'World War I postcards'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 52,
		'filename': 'Polotsk View of the city from Red Bridge pre-1917 postcard - Polotsk Museum-Reserve.jpg',
		'description_en': 'Pre-1917 postcard showing Polotsk viewed from Red Bridge ("Полоцкъ. Видъ съ Красного Моста на Городъ", National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Postcards of Belarus', 'Polotsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 53,
		'filename': 'Polotsk Chapel on road to St. Euphrosyne Monastery pre-1917 postcard - Polotsk Museum-Reserve.jpg',
		'description_en': 'Pre-1917 postcard depicting the wayside chapel on the road to the Saviour and Saint Euphrosyne Monastery in Polotsk (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Postcards of Belarus', 'Polotsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 54,
		'filename': 'Polotsk Bridge across the Western Dvina River pre-1917 postcard - Polotsk Museum-Reserve.jpg',
		'description_en': 'Pre-1917 postcard showing the bridge across the Western Dvina River in Polotsk ("Полоцкъ. Мостъ черезъ реку З-Двины", National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Postcards of Belarus', 'Polotsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 55,
		'filename': 'Polotsk St. Sophia Cathedral and ruins of former Seminary pre-1917 postcard - Polotsk Museum-Reserve.jpg',
		'description_en': 'Pre-1917 postcard depicting Saint Sophia Cathedral and the ruins of the former Basilian monastery/seminary in Polotsk (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Postcards of Belarus', 'Polotsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 56,
		'filename': 'Polotsk St. Nicholas Cathedral and 1812 Obelisk vertical postcard (pre-1917) - Polotsk Museum-Reserve.jpg',
		'description_en': 'Pre-1917 vertical postcard showing St. Nicholas Cathedral and the 1812 War Memorial obelisk in Polotsk (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Postcards of Belarus', 'Polotsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 57,
		'filename': 'Polotsk skyline across the Western Dvina River pre-1917 postcard - Polotsk Museum-Reserve.jpg',
		'description_en': 'Pre-1917 postcard showing the Polotsk riverfront skyline across the Western Dvina with a wooden rowboat in the foreground (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Postcards of Belarus', 'Polotsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 58,
		'filename': 'Polotsk winter horse sleighs WWI German postcard Gruss aus Polozk (1918-1920) - Polotsk Museum-Reserve.jpg',
		'description_en': '1918-1920 German WWI postcard "Gruss aus Polozk" showing horse-drawn sleighs on a snowy road in Polotsk (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Postcards of Belarus', 'Polotsk', 'World War I postcards'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 59,
		'filename': 'Polotsk riverfront houses WWI German postcard Polozk (1918-1920) - Polotsk Museum-Reserve.jpg',
		'description_en': '1918-1920 German postcard "Polozk" showing wooden houses along the Western Dvina embankment (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Postcards of Belarus', 'Polotsk', 'World War I postcards'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 60,
		'filename': 'Polotsk eastern panorama pre-1917 postcard - Polotsk Museum-Reserve.jpg',
		'description_en': 'Pre-1917 postcard showing the eastern panorama of Polotsk ("Полоцкъ - Видъ на восточную сторону", National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Postcards of Belarus', 'Polotsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 61,
		'filename': 'Polotsk wide riverfront panorama postcard Polozk (1917) - Polotsk Museum-Reserve.jpg',
		'description_en': 'High-resolution 1917 postcard "Polozk" showing the wide riverfront panorama of St. Sophia Cathedral and the Upper Castle across the Western Dvina (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Postcards of Belarus', 'Polotsk'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 64,
		'filename': 'Polotsk Saviour and St. Euphrosyne Monastery distant view pre-1917 postcard - Polotsk Museum-Reserve.jpg',
		'description_en': 'Pre-1917 postcard showing the distant view of the Saviour and Saint Euphrosyne Monastery in Polotsk (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Postcards of Belarus', 'Polotsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 66,
		'filename': 'Polotsk Saviour and St. Euphrosyne Monastery gate and cathedral pre-1917 postcard - Polotsk Museum-Reserve.jpg',
		'description_en': 'Pre-1917 postcard depicting the bell tower gate and Exaltation of the Cross Cathedral of the Saint Euphrosyne Monastery in Polotsk (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Postcards of Belarus', 'Polotsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 67,
		'filename': 'Polotsk Saviour and St. Euphrosyne Monastery general panorama pre-1917 postcard - Polotsk Museum-Reserve.jpg',
		'description_en': 'Pre-1917 postcard showing a wide field panorama of the Saint Euphrosyne Monastery complex in Polotsk (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Postcards of Belarus', 'Polotsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 68,
		'filename': 'Polotsk Girls Gymnasium street view pre-1917 postcard - Polotsk Museum-Reserve.jpg',
		'description_en': 'Pre-1917 postcard depicting the Polotsk Girls Gymnasium ("Полоцкъ. Женская гимназія", National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Postcards of Belarus', 'Polotsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 70,
		'filename': 'Polotsk Upper Castle St. Nicholas Cathedral and Epiphany Monastery pre-1917 postcard - Polotsk Museum-Reserve.jpg',
		'description_en': 'Pre-1917 postcard showing the Upper Castle, St. Nicholas Cathedral, and Epiphany Monastery along the Western Dvina in Polotsk (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Postcards of Belarus', 'Polotsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 75,
		'filename': 'Polotsk Upper Castle hill and St. Sophia Cathedral side view pre-1917 postcard - Polotsk Museum-Reserve.jpg',
		'description_en': 'Pre-1917 postcard showing the steep Upper Castle mound crowned by Saint Sophia Cathedral in Polotsk (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Postcards of Belarus', 'Polotsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 76,
		'filename': 'Polotsk Western Dvina steamboat and timber stacks postcard Polozk (1918-1925) - Polotsk Museum-Reserve.jpg',
		'description_en': '1918-1925 postcard "Polozk" showing a passenger riverboat and timber stacks along the Western Dvina River in Polotsk (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Postcards of Belarus', 'Polotsk'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 79,
		'filename': 'Polotsk cathedral skyline on the Western Dvina postcard Polozk (1918-1920) - Polotsk Museum-Reserve.jpg',
		'description_en': '1918-1920 postcard "Polozk" showing the historic cathedral skyline along the Western Dvina River (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Postcards of Belarus', 'Polotsk'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 81,
		'filename': 'Polotsk Fire Tower and 1812 War Monument square pre-1917 postcard - Polotsk Museum-Reserve.jpg',
		'description_en': 'Pre-1917 postcard depicting the Fire Tower ("Каланча") and the 1812 War Memorial Square in Polotsk (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Postcards of Belarus', 'Polotsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},

	# --- Gomel (9) ---
	{
		'idx': 21,
		'filename': 'Gomel Feldmarshalskaya Street pre-1910 postcard (1909) - Gomel Palace and Park Ensemble.jpg',
		'description_en': '1909 Russian Empire postcard showing Feldmarshalskaya Street in Gomel ("Гомель. Фельдмаршальская улица", Gomel Palace and Park Ensemble).',
		'categories': ('Postcards of Belarus', 'Gomel'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 22,
		'filename': 'Gomel Railway Station historical postcard (1914) - Gomel Palace and Park Ensemble.jpg',
		'description_en': '1914 Russian Empire postcard showing the Gomel Railway Station ("Гомель, Вокзал", Gomel Palace and Park Ensemble).',
		'categories': ('Postcards of Belarus', 'Gomel'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 24,
		'filename': 'Gomel Rumyantsevskaya Street historical postcard (1910) - Gomel Palace and Park Ensemble.jpg',
		'description_en': '1910 Russian Empire postcard showing Rumyantsevskaya Street in Gomel ("ГОМЕЛЬ. Румянцевская улица", Gomel Palace and Park Ensemble).',
		'categories': ('Postcards of Belarus', 'Gomel'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 25,
		'filename': 'Gomel Park statue of Prince Poniatowski near Paskevich Palace (1910) - Gomel Palace and Park Ensemble.jpg',
		'description_en': '1910 Russian Empire postcard depicting the Thorvaldsen monument in the Paskevich Palace Park in Gomel (Gomel Palace and Park Ensemble).',
		'categories': ('Postcards of Belarus', 'Gomel'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 27,
		'filename': 'Gomel Park Chinese pavilion over the pond (1910) - Gomel Palace and Park Ensemble.jpg',
		'description_en': '1910 Russian Empire postcard showing the decorative pavilion over the Swan Pond in the Paskevich Palace Park in Gomel (Gomel Palace and Park Ensemble).',
		'categories': ('Postcards of Belarus', 'Gomel'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 28,
		'filename': 'Gomel Park equestrian statue of Jozef Poniatowski (pre-1917) - Gomel Palace and Park Ensemble.jpg',
		'description_en': 'Pre-1917 Russian Empire postcard showing Bertel Thorvaldsen\'s equestrian monument to Prince Józef Poniatowski in the Paskevich Palace Park in Gomel (before its 1922 return to Warsaw, Gomel Palace and Park Ensemble).',
		'categories': ('Postcards of Belarus', 'Gomel'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 29,
		'filename': 'Gomel view of Paskevich Palace from the Sozh River (1910) - Gomel Palace and Park Ensemble.jpg',
		'description_en': '1910 Russian Empire postcard showing the Rumyantsev-Paskevich Palace seen across the Sozh River ("Гомель. Видъ замка съ рѣки", Gomel Palace and Park Ensemble).',
		'categories': ('Postcards of Belarus', 'Gomel'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 30,
		'filename': 'Gomel Rumyantsev-Paskevich Palace facade and gardens (1910) - Gomel Palace and Park Ensemble.jpg',
		'description_en': '1910 Russian Empire postcard depicting the Rumyantsev-Paskevich Palace ("Гомель. Замокъ") and surrounding gardens (Gomel Palace and Park Ensemble).',
		'categories': ('Postcards of Belarus', 'Gomel'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 40,
		'filename': 'Gomel Palace of Prince Paskevich wide river panorama (1910) - Gomel Palace and Park Ensemble.jpg',
		'description_en': '1910 Russian Empire postcard showing a wide riverfront panorama of Prince Paskevich\'s Palace in Gomel ("ГОМЕЛЬ. Замокъ князя Паскевича", Gomel Palace and Park Ensemble).',
		'categories': ('Postcards of Belarus', 'Gomel'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},

	# --- Hlybokaye, Baranavichy, Hrodna, Minsk, Slonim, Studyanka, Druya, Art Postcards (16) ---
	{
		'idx': 31,
		'filename': 'Professor I. M. Minsky portrait postcard (1918) - Hlybokaye Museum.jpg',
		'description_en': 'High-resolution 1918 portrait postcard of Professor I. M. Minsky, editor-publisher of "Nasha Niva" (Hlybokaye Historical and Ethnographic Museum).',
		'categories': ('Postcards of Belarus', 'Hlybokaje'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 32,
		'filename': 'Hlybokaye Trading Row and House of Podnos 2K historical postcard (1918) - Hlybokaye Museum.jpg',
		'description_en': 'High-resolution (2020x1314) 1918 colorized postcard showing the Trading Row and House of Podnos ("Торговый рядъ — Д. Подноса") in Hlybokaye (Hlybokaye Historical and Ethnographic Museum).',
		'categories': ('Postcards of Belarus', 'Hlybokaje'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 34,
		'filename': 'Baranavichy Mariinskaya Street pre-1910 postcard (M. Litvak pub.) - Baranavichy Museum.jpg',
		'description_en': 'Pre-1910 Russian Empire postcard depicting Mariinskaya Street in Baranavichy (published by M. Litvak, Baranavichy Local Lore Museum).',
		'categories': ('Postcards of Belarus', 'Baranavičy'),
		'rights_kwargs': {'anonymous_published_country': 'RU', 'allow_anonymous_override': True},
	},
	{
		'idx': 35,
		'filename': 'Baranavichy View of Myshanka River pre-1914 postcard - Baranavichy Museum.jpg',
		'description_en': 'Pre-1914 Russian Empire postcard showing a view of the Myshanka River near Baranavichy (Baranavichy Local Lore Museum).',
		'categories': ('Postcards of Belarus', 'Baranavičy'),
		'rights_kwargs': {'anonymous_published_country': 'RU', 'allow_anonymous_override': True},
	},
	{
		'idx': 46,
		'filename': 'Baranavichy Mariinskaya Street colorized pre-1910 postcard (M. Litvak pub.) - Baranavichy Museum.jpg',
		'description_en': 'Pre-1910 hand-colorized postcard depicting Mariinskaya Street in Baranavichy (published by M. Litvak, Baranavichy Local Lore Museum).',
		'categories': ('Postcards of Belarus', 'Baranavičy'),
		'rights_kwargs': {'anonymous_published_country': 'RU', 'allow_anonymous_override': True},
	},
	{
		'idx': 36,
		'filename': 'Hrodna Augustow Canal bridge pre-1914 postcard (D. Vizun pub.) - Baranavichy Museum.jpg',
		'description_en': 'Pre-1914 Russian Empire postcard showing the Augustów Canal ("ГРОДНО - GRODNO. Августовскій Каналъ - Kanał Augustowski", published by D. Vizun, Baranavichy Local Lore Museum).',
		'categories': ('Postcards of Belarus', 'Hrodna'),
		'rights_kwargs': {'anonymous_published_country': 'RU', 'allow_anonymous_override': True},
	},
	{
		'idx': 38,
		'filename': 'Hrodna Swiss Valley arch bridge pre-1914 postcard (D. Vizun pub.) - Baranavichy Museum.jpg',
		'description_en': 'Pre-1914 Russian Empire postcard depicting the stone arch bridge in Swiss Valley, Hrodna ("Швейцарская долина - Dolina Szwajcarska", published by D. Vizun, Baranavichy Local Lore Museum).',
		'categories': ('Postcards of Belarus', 'Hrodna'),
		'rights_kwargs': {'anonymous_published_country': 'RU', 'allow_anonymous_override': True},
	},
	{
		'idx': 39,
		'filename': 'Hrodna Neman riverfront steamboat Nadbrzezna pre-1914 postcard (A. Fialko pub.) - Baranavichy Museum.jpg',
		'description_en': 'Pre-1914 Russian Empire postcard showing a steamboat and sailboats on the Neman embankment in Hrodna ("Grodno. Nadbrzeżna", published by A. Fialko, Baranavichy Local Lore Museum).',
		'categories': ('Postcards of Belarus', 'Hrodna'),
		'rights_kwargs': {'anonymous_published_country': 'RU', 'allow_anonymous_override': True},
	},
	{
		'idx': 112,
		'filename': 'Hrodna View of the Neman River postcard Widok na Niemen (1920) - Maksim Bahdanovich Museum.jpg',
		'description_en': 'Early 20th-century bilingual postcard showing boats on the Neman River in Hrodna ("Гродно / Grodno. Видъ на Нѣманъ / Widok na Niemen", Maksim Bahdanovich Literary Museum).',
		'categories': ('Postcards of Belarus', 'Hrodna'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 37,
		'filename': 'Minsk Girls Gymnasium pre-1914 postcard (A. Fialko pub.) - Baranavichy Museum.jpg',
		'description_en': 'Pre-1914 Russian Empire postcard depicting the Minsk Girls Gymnasium ("Минскъ. Женская Гимназія / Mińsk. Gimnazium żeńskie", published by A. Fialko, Baranavichy Local Lore Museum).',
		'categories': ('Postcards of Belarus', 'Minsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU', 'allow_anonymous_override': True},
	},
	{
		'idx': 100,
		'filename': 'Minsk Orthodox Cathedral Souvenir de Minsk pre-1917 postcard (Miransky pub.) - Maksim Bahdanovich Museum.jpg',
		'description_en': 'Pre-1917 postcard "Souvenir de Minsk. 6. Cathédrale orthodoxe" depicting the Alexander Nevsky / Orthodox church architecture in Minsk (published by Miransky, Maksim Bahdanovich Literary Museum).',
		'categories': ('Postcards of Belarus', 'Minsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU', 'allow_anonymous_override': True},
	},
	{
		'idx': 101,
		'filename': 'Slonim Market Square Plac Targowy pre-1917 postcard - Maksim Bahdanovich Museum.jpg',
		'description_en': 'Pre-1917 bilingual postcard showing Market Square in Slonim ("Слонимъ. Базарная площадь / Słonim. Plac Targowy", Maksim Bahdanovich Literary Museum).',
		'categories': ('Postcards of Belarus', 'Slonim'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 113,
		'filename': 'Barysau Studyanka site of Napoleon 1812 Berezina crossing postcard (1915) - Barysau Museum.jpg',
		'description_en': 'High-resolution 1915 postcard showing the village of Studyanka near Barysau, the historic site of Napoleon\'s 1812 crossing of the Berezina River (Barysau United Museum).',
		'categories': ('Postcards of Belarus', 'Barysaŭ'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 119,
		'filename': 'Druya ruins of former Dominican Church pre-1910 postcard (1909) - Hrodna Museum of History of Religion.jpg',
		'description_en': '1909 postcard depicting the ruins of the former Dominican church in Druya ("Druja gub. Wileńska. Ruiny kościoła po-Dominikańskiego", Hrodna State Museum of the History of Religion).',
		'categories': ('Postcards of Belarus', 'Druja'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 82,
		'filename': 'Ivan Bilibin - Nemetskaya Ptichka WWI satirical postcard (1914-1917) - Minsk Regional Museum.jpg',
		'description_en': 'World War I Russian satirical postcard "Нѣмецкая птичка" (The German Bird) illustrated by Ivan Bilibin (1876-1942) (Minsk Regional Museum of Local Lore).',
		'categories': ('Ivan Bilibin', 'World War I postcards', 'Postcards of Russia'),
		'rights_kwargs': {'author_death_years': {'Білібін Іван Якаўлевіч': 1942}},
	},
	{
		'idx': 114,
		'filename': 'Vasily Vereshchagin - Retreat from Moscow 1812 French postcard (pre-1917) - Barysau Museum.jpg',
		'description_en': 'High-resolution pre-1917 French postcard reproducing Vasily Vereshchagin\'s (1842-1904) painting of Napoleon\'s 1812 retreat from Moscow (Barysau United Museum).',
		'categories': ('Vasily Vereshchagin', 'Postcards of Russia'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
]


def main() -> None:
	'''Dry-run or execute live uploads for Batch 51 with Commons verification.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		commons_site.login()

	meta_map = {
		m['idx']: m
		for m in json.loads(Path('downloads/batch50_postcards/candidates_meta.json').read_text(encoding='utf-8'))
	}
	receipts_path = Path('batch51_receipts.json')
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
		raise RuntimeError(f'Invalid categories in Batch 51: {bad_cats}')

	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for pos, item in enumerate(ITEMS, start=1):
		fname = item['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate filename in Batch 51: {fname}')
		seen_filenames.add(fname)

		if not dry_run and fname in done_titles:
			print(f'[{pos}/{total}] Already done: {fname}', flush=True)
			continue

		m = meta_map[item['idx']]
		rec = parse_exhibit_json(m['raw'])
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

		summary = f'Upload public domain 2D historical postcard from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
		print(f'BATCH 51 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
	print(f'BATCH 51 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
