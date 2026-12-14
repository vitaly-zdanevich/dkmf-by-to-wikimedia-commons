'''Upload Batch 52 (58 visually verified pre-1931 & interwar Polish historical postcards from dkmf.by, Part 2).

Covers:
- Vitebsk (14 views: Lutheran Church, Dvina embankment, Zamkovaya Street, Smolenskaya
  Street & Stone Bridge, Assumption Cathedral, Markau Monastery, City Theater, Gogol Street,
  St. Anthony Catholic Church, Vitsba Bridge, 1918 colorized Zamkovaya Street)
- Mogilev (7 pre-1910 views: Governor Palace, Theater Square, Cathedral, Bykhovskaya,
  Bolshaya Sadovaya, Podnikolye)
- Orsha (5 views: Post Office, City Theater, Moskovskaya Street, Petersburgskaya Street &
  Fire Tower, Moscow-Brest Railway Station)
- Barysau (5 views: Road to Stary Barysau, Cathedral Square, River Pier panorama,
  Prison Castle, Moskovskaya Street)
- Minsk (3 views: Cathedral of St. Virgin Mary, Red Church of Sts. Simon & Helena,
  1906 Preobrazhenskaya Street 959x648)
- Lida (3 interwar anonymous PL_URAA_1996 views: Plac Chwaly, Castle ruins view, 3-panel)
- Brest Fortress Garrison Church (1939 PL_URAA_1996), Slutsk (2), Babruysk (1), Hrodna
  Kupetskaya St (1), Polotsk river panorama (1909 960x614), Druya Dominican Church facade
  (1909), Kirmash pottery fair (1918 960x636), Dobramysl church, rural views, Mikhas
  Lynkou (1929), plus Vilnius (2), Kaunas, Krakow (2), Czestochowa (2), Wilanow, Vyborg,
  Crimea (3), Yaroslavl, Vereshchagin, Artur Grottger, and Cuno von Bodenhausen.

Supports `--dry-run`, SHA-1 deduplication, incremental receipts in
`batch52_receipts.json`, and a post-upload live Commons audit.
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
	# --- Vitebsk (14) ---
	{
		'idx': 49,
		'filename': 'Vitebsk German Evangelical Lutheran Church pre-1910 postcard - Vitebsk Regional Museum.jpg',
		'description_en': '1910 Russian Empire postcard depicting the German Evangelical Lutheran Church ("Немецкая Кирха") in Vitebsk (Vitebsk Regional Museum of Local Lore).',
		'categories': ('Postcards of Belarus', 'Viciebsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 50,
		'filename': 'Vitebsk Privet iz Vitebska Zamkovaya Street greeting postcard (1916) - Vitebsk Regional Museum.jpg',
		'description_en': '1916 Russian Empire greeting postcard "Привѣтъ изъ Витебска" with inset view of Zamkovaya Street (Vitebsk Regional Museum of Local Lore).',
		'categories': ('Postcards of Belarus', 'Viciebsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 89,
		'filename': 'Vitebsk Western Dvina embankment and steamboats pre-1910 postcard - Vitebsk Regional Museum.jpg',
		'description_en': '1910 Russian Empire postcard showing river steamboats along the 3rd District Embankment and St. Simeon Church in Vitebsk (Vitebsk Regional Museum of Local Lore).',
		'categories': ('Postcards of Belarus', 'Viciebsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 90,
		'filename': 'Vitebsk Zamkovaya Street colorized pre-1910 postcard - Vitebsk Regional Museum.jpg',
		'description_en': '1910 colorized postcard depicting Zamkovaya Street looking toward Assumption Cathedral in Vitebsk (Vitebsk Regional Museum of Local Lore).',
		'categories': ('Postcards of Belarus', 'Viciebsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 91,
		'filename': 'Vitebsk Privet iz Vitebska illustrated greeting postcard (1910) - Vitebsk Regional Museum.jpg',
		'description_en': '1910 German-printed Russian greeting postcard "Привѣтъ изъ Витебска" (Vitebsk Regional Museum of Local Lore).',
		'categories': ('Postcards of Belarus', 'Viciebsk'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 92,
		'filename': 'Vitebsk Smolenskaya Street and Stone Bridge vertical colorized postcard (1910) - Vitebsk Regional Museum.jpg',
		'description_en': '1910 colorized vertical postcard showing Smolenskaya Street, Stone Bridge, and Assumption Cathedral in Vitebsk (Vitebsk Regional Museum of Local Lore).',
		'categories': ('Postcards of Belarus', 'Viciebsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 115,
		'filename': 'Vitebsk Assumption Cathedral Uspensky Sobor on hill pre-1910 postcard - Vitebsk Regional Museum.jpg',
		'description_en': '1910 colorized postcard depicting the Assumption Cathedral ("Успенскій соборъ") crowning Cathedral Hill in Vitebsk (Vitebsk Regional Museum of Local Lore).',
		'categories': ('Postcards of Belarus', 'Viciebsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 117,
		'filename': 'Vitebsk Holy Trinity Markau Monastery wooden church pre-1917 postcard - National Historical Museum of Belarus.jpg',
		'description_en': 'Pre-1917 postcard depicting the historic wooden Holy Trinity church of Markau Monastery in Vitebsk ("Привѣтъ изъ Витебска. Марковъ Монастырь", National Historical Museum of Belarus).',
		'categories': ('Postcards of Belarus', 'Viciebsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 118,
		'filename': 'Vitebsk general riverfront panorama pre-1917 postcard - National Historical Museum of Belarus.jpg',
		'description_en': 'Pre-1917 postcard showing a general riverfront view of Vitebsk and Assumption Cathedral (National Historical Museum of Belarus).',
		'categories': ('Postcards of Belarus', 'Viciebsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 132,
		'filename': 'Vitebsk City Theater pre-1917 historical postcard - National Historical Museum of Belarus.jpg',
		'description_en': 'Pre-1917 Russian Empire postcard depicting the Vitebsk City Theater ("Витебскъ. Городской театръ", National Historical Museum of Belarus).',
		'categories': ('Postcards of Belarus', 'Viciebsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 133,
		'filename': 'Vitebsk Gogol Street and Assumption Cathedral pre-1917 postcard - National Historical Museum of Belarus.jpg',
		'description_en': 'Pre-1917 postcard showing Gogol Street with tramway poles and cathedral skyline in Vitebsk (National Historical Museum of Belarus).',
		'categories': ('Postcards of Belarus', 'Viciebsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 134,
		'filename': 'Vitebsk St. Anthony Catholic Church pre-1917 historical postcard - National Historical Museum of Belarus.jpg',
		'description_en': 'Pre-1917 postcard depicting the former Baroque Church of Saint Anthony ("Костелъ Св. Антонія") in Vitebsk (National Historical Museum of Belarus).',
		'categories': ('Postcards of Belarus', 'Viciebsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 135,
		'filename': 'Vitebsk Zamkovaya Street tramway pre-1917 postcard - National Historical Museum of Belarus.jpg',
		'description_en': 'Pre-1917 postcard showing Zamkovaya Street and an electric tram heading toward St. Nicholas Cathedral in Vitebsk (National Historical Museum of Belarus).',
		'categories': ('Postcards of Belarus', 'Viciebsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 136,
		'filename': 'Vitebsk panorama at confluence of Western Dvina and Vitsba pre-1917 postcard - National Historical Museum of Belarus.jpg',
		'description_en': 'Pre-1917 postcard showing the general view of Vitebsk at the confluence of the Western Dvina and Vitsba rivers (National Historical Museum of Belarus).',
		'categories': ('Postcards of Belarus', 'Viciebsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 141,
		'filename': 'Vitebsk Zamkovaya Street tramway colorized high-res postcard (1918) - Hrodna Museum of History of Religion.jpg',
		'description_en': 'High-resolution (960x624) hand-colorized postcard depicting Zamkovaya Street and tramway in Vitebsk (1918, Hrodna State Museum of the History of Religion).',
		'categories': ('Postcards of Belarus', 'Viciebsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 142,
		'filename': 'Vitebsk Vitsba Bridge and cathedrals high-res postcard (1909) - Hrodna Museum of History of Religion.jpg',
		'description_en': 'High-resolution (960x606) 1909 postcard showing the Vitsba Bridge ("Видьбенскій мостъ") and Town Hall/Cathedral skyline in Vitebsk (Hrodna State Museum of the History of Religion).',
		'categories': ('Postcards of Belarus', 'Viciebsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},

	# --- Minsk, Hrodna, Polotsk, Druya, Babruysk, Slutsk, Kirmash (10) ---
	{
		'idx': 122,
		'filename': 'Minsk Cathedral of Saint Virgin Mary pre-1917 postcard (S. Rubinshtein pub.) - National Historical Museum of Belarus.jpg',
		'description_en': 'Pre-1917 postcard "Souvenir de Minsk. Église Catholique S-te Marie" depicting the Cathedral of Saint Virgin Mary in Minsk (published by S. Rubinshtein, National Historical Museum of Belarus).',
		'categories': ('Postcards of Belarus', 'Minsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU', 'allow_anonymous_override': True},
	},
	{
		'idx': 139,
		'filename': 'Minsk Church of Saints Simon and Helena Red Church colorized postcard (1909) - Hrodna Museum of History of Religion.jpg',
		'description_en': '1909 colorized postcard depicting the newly built Church of Saints Simon and Helena ("Red Church", "Minsk. Kościół Noworzymski") in Minsk (published by A. F. Vainshtein, Hrodna State Museum of the History of Religion).',
		'categories': ('Postcards of Belarus', 'Minsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU', 'allow_anonymous_override': True},
	},
	{
		'idx': 148,
		'filename': 'Minsk Preobrazhenskaya Street high-res postcard (1906) - Belarusian Folk Architecture Museum.jpg',
		'description_en': 'High-resolution (959x648) 1906 postcard showing Preobrazhenskaya Street ("Минскъ. Преображенская ул.") in Minsk (Belarusian State Museum of Folk Architecture and Rural Lifestyle).',
		'categories': ('Postcards of Belarus', 'Minsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 131,
		'filename': 'Hrodna Kupetskaya Street Ulica Kupiecka pre-1917 postcard - National Historical Museum of Belarus.jpg',
		'description_en': 'Pre-1917 postcard depicting Kupetskaya Street ("ГРОДНО — GRODNO. Купеческая улица — Ulica Kupiecka") in Hrodna (National Historical Museum of Belarus).',
		'categories': ('Postcards of Belarus', 'Hrodna'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 138,
		'filename': 'Polotsk St. Euphrosyne Monastery across Polota River high-res postcard (1909) - Hrodna Museum of History of Religion.jpg',
		'description_en': 'High-resolution (960x614) 1909 postcard showing the Saviour and Saint Euphrosyne Convent across the Polota River in Polotsk (Hrodna State Museum of the History of Religion).',
		'categories': ('Postcards of Belarus', 'Polotsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 140,
		'filename': 'Druya former Dominican Church baroque facade postcard (1909) - Hrodna Museum of History of Religion.jpg',
		'description_en': '1909 postcard depicting the Baroque facade of the former Dominican church in Druya, Vilna Governorate (Hrodna State Museum of the History of Religion).',
		'categories': ('Postcards of Belarus', 'Druja'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 143,
		'filename': 'Belarusian traditional pottery fair Na Kirmashu high-res postcard (1918) - Maksim Bahdanovich Museum.jpg',
		'description_en': 'High-resolution (960x636) 1918 ethnographic postcard "На кірмашу" depicting ceramic pots and peasants at a traditional Belarusian country fair (Maksim Bahdanovich Literary Museum).',
		'categories': ('Postcards of Belarus',),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
	},
	{
		'idx': 186,
		'filename': 'Babruysk Privet iz Bobruyska postman greeting postcard (1910) - Belarusian Literature Museum.jpg',
		'description_en': '1910 greeting postcard "Привѣтъ изъ Бобруйска" showing a postman beside a Babruysk mailbox (State Museum of the History of Belarusian Literature).',
		'categories': ('Postcards of Belarus', 'Babrujsk'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 154,
		'filename': 'Slutsk Orthodox Theological School pre-1917 postcard - Slutsk Museum.jpg',
		'description_en': 'Pre-1917 postcard depicting the Slutsk Orthodox Theological School ("м. Слуцкъ. Духовное училище", Slutsk Local Lore Museum).',
		'categories': ('Postcards of Belarus', 'Sluck'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 155,
		'filename': 'Slutsk Roman Catholic Church pre-1917 postcard - Slutsk Museum.jpg',
		'description_en': 'Pre-1917 postcard depicting the Roman Catholic church in Slutsk ("м. Слуцкъ. Польскій костелъ", Slutsk Local Lore Museum).',
		'categories': ('Postcards of Belarus', 'Sluck'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},

	# --- Orsha (5) & Barysau (5) ---
	{
		'idx': 147,
		'filename': 'Orsha Post Office building high-res pre-1917 postcard - Orsha Museum.jpg',
		'description_en': 'High-resolution (800x497) pre-1917 postcard depicting the Orsha Post Office building ("Орша. Почта", Orsha Museum Complex of History and Culture).',
		'categories': ('Postcards of Belarus', 'Orša'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 152,
		'filename': 'Orsha City Theater wooden building pre-1917 postcard - Orsha Museum.jpg',
		'description_en': 'Pre-1917 postcard depicting the wooden Orsha City Theater ("Орша. Городской театръ", Orsha Museum Complex of History and Culture).',
		'categories': ('Postcards of Belarus', 'Orša'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 161,
		'filename': 'Orsha Mogilevskaya Street historical postcard (1915) - Orsha Museum.jpg',
		'description_en': '1915 Russian Empire postcard depicting Mogilevskaya Street in Orsha (Orsha Museum Complex of History and Culture).',
		'categories': ('Postcards of Belarus', 'Orša'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 174,
		'filename': 'Orsha Petersburgskaya Street and Fire Tower pre-1910 postcard - Orsha Museum.jpg',
		'description_en': '1910 Russian Empire postcard showing Petersburgskaya Street and the Fire Tower in Orsha ("Орша. Видъ на Петербургскую улицу", Orsha Museum Complex of History and Culture).',
		'categories': ('Postcards of Belarus', 'Orša'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 175,
		'filename': 'Orsha Moscow-Brest Railway Station pre-1917 postcard - Orsha Museum.jpg',
		'description_en': 'Pre-1917 Russian Empire postcard showing Orsha Railway Station on the Moscow-Brest Railway line (Orsha Museum Complex of History and Culture).',
		'categories': ('Postcards of Belarus', 'Orša'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 87,
		'filename': 'Barysau Road to Stary Barysau pre-1917 postcard - Barysau Museum.jpg',
		'description_en': 'Pre-1917 Russian Empire postcard showing the cobblestone road to Stary Barysau ("Дорога на Ст. Борисовъ", Barysau United Museum).',
		'categories': ('Postcards of Belarus', 'Barysaŭ'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 156,
		'filename': 'Barysau Cathedral Square market carts pre-1917 postcard - Barysau Museum.jpg',
		'description_en': 'Pre-1917 Russian Empire postcard depicting horse carts on Cathedral Square in Barysau ("Соборная Площадь въ Борисовѣ", Barysau United Museum).',
		'categories': ('Postcards of Belarus', 'Barysaŭ'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 157,
		'filename': 'Barysau general panorama and river pier pre-1917 postcard - Barysau Museum.jpg',
		'description_en': 'Pre-1917 Russian Empire postcard showing a general view of Barysau and the Berezina river pier (Barysau United Museum).',
		'categories': ('Postcards of Belarus', 'Barysaŭ'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 159,
		'filename': 'Barysau Prison Castle pre-1917 historical postcard - Barysau Museum.jpg',
		'description_en': 'Pre-1917 Russian Empire postcard showing the Barysau Prison Castle ("Борисовскій Тюремный Замокъ", Barysau United Museum).',
		'categories': ('Postcards of Belarus', 'Barysaŭ'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 160,
		'filename': 'Barysau Moskovskaya Street commercial buildings pre-1917 postcard - Barysau Museum.jpg',
		'description_en': 'Pre-1917 Russian Empire postcard showing Moskovskaya Street and shops in Barysau ("г. Борисовъ. Московская ул.", Barysau United Museum).',
		'categories': ('Postcards of Belarus', 'Barysaŭ'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},

	# --- Mogilev (7) ---
	{
		'idx': 166,
		'filename': 'Mogilev Provincial Administration and Governors Palace pre-1910 postcard - Mogilev History Museum.jpg',
		'description_en': '1910 Russian Empire postcard showing the Provincial Administration and Governor\'s Palace in Mogilev ("Могилевъ губ. Губернское правленіе и дворецъ Губернатора", Mogilev History Museum).',
		'categories': ('Postcards of Belarus', 'Mogilev'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 167,
		'filename': 'Mogilev Theater Square and St. Francis Xavier Church pre-1910 postcard - Mogilev History Museum.jpg',
		'description_en': '1910 Russian Empire postcard depicting Theater Square and the Baroque church towers in Mogilev ("Могилевъ губ. Театральная площадь", Mogilev History Museum).',
		'categories': ('Postcards of Belarus', 'Mogilev'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 168,
		'filename': 'Mogilev St. Joseph Cathedral pre-1910 postcard - Mogilev History Museum.jpg',
		'description_en': '1910 Russian Empire postcard depicting the neoclassical St. Joseph Cathedral ("Могилевъ губ. Кафедральный соборъ") in Mogilev (Mogilev History Museum).',
		'categories': ('Postcards of Belarus', 'Mogilev'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 169,
		'filename': 'Mogilev Bykhovskaya Street pre-1910 postcard - Mogilev History Museum.jpg',
		'description_en': '1910 Russian Empire postcard showing Bykhovskaya Street in Mogilev ("г. Могилевъ губ. Быховская улица", Mogilev History Museum).',
		'categories': ('Postcards of Belarus', 'Mogilev'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 170,
		'filename': 'Mogilev Bolshaya Sadovaya Street tree-lined boulevard pre-1910 postcard - Mogilev History Museum.jpg',
		'description_en': '1910 Russian Empire postcard depicting the tree-lined Bolshaya Sadovaya Street in Mogilev (Mogilev History Museum).',
		'categories': ('Postcards of Belarus', 'Mogilev'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 171,
		'filename': 'Mogilev Pelageyevka river mill pre-1910 postcard - Mogilev History Museum.jpg',
		'description_en': '1910 Russian Empire postcard showing Pelageyevka mill and stream in Mogilev ("Могилевъ губ. Пелагѣевка", Mogilev History Museum).',
		'categories': ('Postcards of Belarus', 'Mogilev'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 172,
		'filename': 'Mogilev Bolshaya Sadovaya Street commercial row pre-1910 postcard - Mogilev History Museum.jpg',
		'description_en': '1910 Russian Empire postcard depicting historic commercial buildings along Bolshaya Sadovaya Street in Mogilev (Mogilev History Museum).',
		'categories': ('Postcards of Belarus', 'Mogilev'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},

	# --- Interwar Poland Anonymous (Brest & Lida, PL_URAA_1996) + Regional Views & Masters (15) ---
	{
		'idx': 123,
		'filename': 'Brest Fortress Garrison Church interwar postcard Brzesc nad Bugiem (1930-1939) - Brest Fortress Memorial.jpg',
		'description_en': 'Interwar Polish postcard showing the Garrison Church inside Brest Fortress ("Brześć nad Bugiem. Twierdza. Kościół garnizonowy", Brest Hero-Fortress Memorial Complex).',
		'categories': ('Postcards of Belarus', 'Brest (Belarus)', 'Brest Fortress'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 144,
		'filename': 'Lida Plac Chwaly square interwar Polish postcard (1930-1939) - Lida Museum.jpg',
		'description_en': 'Interwar Polish postcard showing Plac Chwały in Lida ("LIDA. Plac Chwały", Lida Historical and Art Museum).',
		'categories': ('Postcards of Belarus', 'Lida'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 145,
		'filename': 'Lida view from Lida Castle ruins interwar Polish postcard (1930-1939) - Lida Museum.jpg',
		'description_en': 'Interwar Polish postcard showing a panoramic view of wooden houses from Lida Castle ruins ("LIDA. Widok z ruin Zamku", Lida Historical and Art Museum).',
		'categories': ('Postcards of Belarus', 'Lida'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 146,
		'filename': 'Lida three-view interwar Polish postcard Suwalska Street and Gediminas Castle (1930-1939) - Lida Museum.jpg',
		'description_en': 'Interwar Polish three-panel postcard of Lida showing Suwalska Street, Lida Castle ruins ("Ruiny Zamku Giedymina"), and parish church (Lida Historical and Art Museum).',
		'categories': ('Postcards of Belarus', 'Lida'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 99,
		'filename': 'Vilnius Great Street Wilno ul. Wielka pre-1917 postcard - Maksim Bahdanovich Museum.jpg',
		'description_en': 'Pre-1917 bilingual postcard showing Great Street in Vilnius ("ВИЛЬНА. Большая улица / Wilno, ul. Wielka", Maksim Bahdanovich Literary Museum).',
		'categories': ('Postcards of Lithuania', 'Vilnius'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 111,
		'filename': 'Vilnius Gate of Dawn Ostra Brama historical postcard (1920) - Maksim Bahdanovich Museum.jpg',
		'description_en': 'Early 20th-century postcard depicting the Gate of Dawn ("Wilno. Ostra Brama") in Vilnius (Maksim Bahdanovich Literary Museum).',
		'categories': ('Postcards of Lithuania', 'Vilnius'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 12,
		'filename': 'Kaunas Town Hall Kowno Ratusz pre-1910 postcard - Minsk Regional Museum.jpg',
		'description_en': '1910 postcard depicting Kaunas Town Hall ("Kowno. Ratusz", Minsk Regional Museum of Local Lore).',
		'categories': ('Postcards of Lithuania', 'Kaunas'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 13,
		'filename': 'Vyborg Finnish Church Wiborg Wiipuri pre-1910 postcard - Minsk Regional Museum.jpg',
		'description_en': '1910 postcard depicting the Finnish Church in Vyborg ("Wiborg - Wiipuri. Finska kyrkan - Suomalainen kirkko", Minsk Regional Museum of Local Lore).',
		'categories': ('Postcards of Russia', 'Vyborg'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 14,
		'filename': 'Czestochowa Jasna Gora Monastery panorama pre-1910 postcard - Minsk Regional Museum.jpg',
		'description_en': '1910 postcard depicting the general panorama of Jasna Góra Monastery in Częstochowa (Minsk Regional Museum of Local Lore).',
		'categories': ('Postcards of Poland', 'Częstochowa'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 15,
		'filename': 'Wilanow Palace park terrace pre-1910 postcard - Minsk Regional Museum.jpg',
		'description_en': '1910 postcard showing the sculptural staircase terrace in the park of Wilanów Palace in Warsaw (Minsk Regional Museum of Local Lore).',
		'categories': ('Postcards of Poland', 'Wilanów'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 18,
		'filename': 'Krakow Cloth Hall Sukiennice pre-1910 postcard - Minsk Regional Museum.jpg',
		'description_en': '1910 postcard depicting the Kraków Cloth Hall ("Kraków. Sukiennice - Halle aux draps", Minsk Regional Museum of Local Lore).',
		'categories': ('Postcards of Poland', 'Kraków'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 96,
		'filename': 'Chufut-Kale Crimea general view pre-1917 postcard - Maksim Bahdanovich Museum.jpg',
		'description_en': 'Pre-1917 Russian Empire postcard depicting the cave fortress of Chufut-Kale in Crimea (Maksim Bahdanovich Literary Museum).',
		'categories': ('Postcards of Ukraine', 'Crimea'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 98,
		'filename': 'Yaroslavl Great Textile Manufactory pre-1917 colorized postcard - Maksim Bahdanovich Museum.jpg',
		'description_en': 'Pre-1917 colorized postcard showing the Yaroslavl Great Manufactory ("Фабрика Т-ва Ярославской Большой М-ры", Maksim Bahdanovich Literary Museum).',
		'categories': ('Postcards of Russia', 'Yaroslavl'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 104,
		'filename': 'Artur Grottger - Pinx painting reproduction pre-1917 postcard - Maksim Bahdanovich Museum.jpg',
		'description_en': 'Pre-1917 postcard reproducing a painting by Polish artist Artur Grottger (1837-1867) (Maksim Bahdanovich Literary Museum).',
		'categories': ('Artur Grottger', 'Postcards of Poland'),
		'rights_kwargs': {'author_death_years': {'Гротгер А.': 1867}},
	},
	{
		'idx': 158,
		'filename': 'Vasily Vereshchagin - Napoleon in the Kremlin 1812 pre-1917 postcard - Barysau Museum.jpg',
		'description_en': 'Pre-1917 postcard reproducing Vasily Vereshchagin\'s (1842-1904) painting "Napoleon in the Kremlin" (Barysau United Museum).',
		'categories': ('Vasily Vereshchagin', 'Postcards of Russia'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 192,
		'filename': 'Mikhas Lynkou Belarusian writer portrait photo postcard (1929) - Belarusian Literature Museum.jpg',
		'description_en': '1929 photo postcard portrait of Belarusian writer Mikhas Lynkou (State Museum of the History of Belarusian Literature).',
		'categories': ('Postcards of Belarus', 'Belarusian literature'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
	},
]


def main() -> None:
	'''Dry-run or execute live uploads for Batch 52 with Commons verification.'''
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
	receipts_path = Path('batch52_receipts.json')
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
		raise RuntimeError(f'Invalid categories in Batch 52: {bad_cats}')

	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for pos, item in enumerate(ITEMS, start=1):
		fname = item['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate filename in Batch 52: {fname}')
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
		print(f'BATCH 52 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
	print(f'BATCH 52 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
