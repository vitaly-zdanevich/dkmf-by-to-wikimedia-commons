'''Upload Batch 77 (52 visually verified Belarusian historical, literary, theatre, and Second Polish Republic photographs, 1917-1930, from dkmf.by).

All 52 items come from Belarusian national and regional museums on dkmf.by,
visually verified on contact sheets and full-resolution inspections as clean
flat 2D scans of pre-1931 photographs free of unauthorized photographer/studio
imprints (skipping named Russian/BSSR studios Песькин, Толкачев, Портнов,
Yaroslavl embossed stamp, framed/3D items, tiny < 260 px files, and duplicates):
- High-Resolution Archival Photographs (16 items >= 800 px):
  2847x2154 22 Dec 1925 2nd Minsk Okrug Congress of Committees of Peasant
  Mutual Aid Societies outside the Stsiapan Bułat Disabled Veterans' Home;
  1650x1056 26 Jun 1927 Szkoła powszechna w Orli (Lida County, PD-Poland);
  1243x1749 1930 Hulevič family of Rudnia Nisimkavičskaja; 1149x1417 Priest
  Pavieł Sasnoŭski; 1080x676 1925 BSU Rabfak Belarusian Culture Circle with
  Yakub Kolas; 1024x653 & 634x1024 Janka Limanoŭski (Yalta & Gomel 1928);
  960x723 First Pioneers of Kličaŭ District; 926x1500 WWI aviation veteran
  Lieŭ Asipovič; 800x554 1926 Inbelkult members with Kupala & Kolas;
  739x1024 WWI officer Uładzimir Kuryłovič (Viliejka); 768x909 & 768x1000
  interwar Viliejka/Białystok portraits (PD-Poland); 720x960 1926 Ždanovičy
  gathering with Kolas, Kupala & BNR Prime Minister Alaksandar Cvikievič;
  640x997 Ivianiec family (PD-Poland); 641x1020 Uładzimir Kryłovič as Paŭluk
  (1924); 661x1024 I. Dziadovič (1927); 643x1024 Kanstancin Bylyč (1930).
- Belarusian Literary, Artistic & Theatre Heritage (36 items):
  Jazep Drazdovič (1928 Nowogródek, PD-Poland), Ihnat Bujnicki with daughters,
  Płaton Hałavač, Aleś Zvonak, Źmicier Astapienka, Maksim Lužanin / Viktar
  Kazłoŭski / Siarhiej Darožny in Simeiz, *Čyrvonaja Zmiena* reading with
  Uładzisłaŭ Hałubok, Połack *Maładniak* branch (Krapiva, Dudar, Kupala),
  BSU students (Hlebka, Zarecki, Lužanin), K. Bylyč / U. Dziedziuška / B. Busieł,
  Ciška Hartny's family, Yanka Kupala & Yakub Kolas (all deduplicated via
  cached perceptual Commons check), Pastavy WWI soldiers, and Mazyr Komsomol
  plenum (5 May 1927).

Supports `--dry-run`, SHA-1 deduplication, cached perceptual Commons higher-res
deduplication, incremental receipts in `batch77_receipts.json`, and a post-upload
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
	# --- 1. WWI & Late Russian Empire (1914-1917) ---
	{
		'idx': 1,
		'filename': 'Apalinaryj Vikencievic Javarouski cabinet portrait (1901-1917) - Maksim Bahdanovic Museum.jpg',
		'description_en': 'Cabinet bust portrait in profile of Apalinaryj Vikencievič Javaroŭski wearing evening dress with bow tie and lapel insignia on a generic "CABINET PORTRAIT" mount (1901-1917; Maksim Bahdanovič Literary Museum).',
		'categories': ('Cabinet cards from the Russian Empire', 'People of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Яворовский Аполлинарий',),
		'dedup_categories': ('Cabinet cards from the Russian Empire',),
	},
	{
		'idx': 2,
		'filename': 'Imperial Russian WWI soldiers drying footwraps near Pastavy (1916-1917) - Hrodna Historical Museum.jpg',
		'description_en': 'World War I frontline photograph taken near Pastavy showing three Imperial Russian Army soldiers around a campfire drying footwraps, captioned "Сушу портянки" (1916-1917; Hrodna State Historical and Archaeological Museum).',
		'categories': ('Pastavy', 'Eastern Front theatre of World War I', 'Imperial Russian Army', '1917 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Сушу портянки Поставы', 'Pastavy soldiers 1917'),
		'dedup_categories': ('Eastern Front theatre of World War I',),
	},
	{
		'idx': 3,
		'filename': 'World War I Imperial Russian soldiers dugout shelter in Belarus (1916-1917) - Minsk Regional Museum.jpg',
		'description_en': 'World War I photograph of a timber-and-earth Imperial Russian soldiers\' dugout shelter (zemlyanka) with an observation tower and wooden house in the background (1916-1917; Minsk Regional Local History Museum).',
		'categories': ('Eastern Front theatre of World War I', 'World War I trench warfare', 'Imperial Russian Army', '1917 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Землянка солдатская 1917',),
		'dedup_categories': ('Eastern Front theatre of World War I',),
	},
	{
		'idx': 4,
		'filename': 'Collegiate Secretary Uladzimir Vikencievic Kurylovic in WWI uniform with Orders of St. Anna and St. Stanislaus in Viliejka (1914-1917) - Vileyka Museum.jpg',
		'description_en': 'Full-length studio portrait of Provincial Secretary Uładzimir Vikencievič Kuryłovič of Viliejka (Vilna Governorate) in Imperial Russian military uniform with shashka saber, pistol holster, Order of St. Anna 3rd class, Order of St. Stanislaus 3rd class, and 300th Anniversary of the Romanov Dynasty Medal (1914-1917; Vileyka Local History Museum).',
		'categories': ('Vileyka', 'Imperial Russian Army', 'Eastern Front theatre of World War I', '1917 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Курилович Вилейка 1917',),
		'dedup_categories': ('Vileyka',),
	},
	{
		'idx': 5,
		'filename': 'Imperial Russian WWI medical orderly wearing Red Cross armband (1914-1917) - Baranavicy Railway Museum.jpg',
		'description_en': 'World War I studio portrait of an unidentified Imperial Russian Army medical orderly seated in military uniform wearing a Red Cross brassard on his left sleeve (1914-1917; Baranavičy Railway Museum).',
		'categories': ('Russian Red Cross', 'Imperial Russian Army', '1917 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Red Cross soldier Russia 1917',),
		'dedup_categories': ('Russian Red Cross',),
	},
	{
		'idx': 7,
		'filename': 'Imperial German Army WWI soldier in field uniform real photo postcard (1917) - Baranavicy Museum.jpg',
		'description_en': 'World War I real photo postcard depicting an Imperial German Army soldier in Feldgrau field uniform standing beside a studio table (1917; Baranavičy Local History Museum).',
		'categories': ('Imperial German Army', '1917 in Germany', 'World War I postcards'),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
		'dedup_queries': ('German soldier postcard 1917',),
		'dedup_categories': ('Imperial German Army',),
	},
	# --- 2. High-Resolution Belarusian Historical, Civic & Second Polish Republic Photographs (1920-1930) ---
	{
		'idx': 15,
		'filename': 'Russian Orthodox priest Paviel Ilaryjonavic Sasnouski of Viliejka Uyezd (1910-1920) - Vileyka Museum.jpg',
		'description_en': 'Oval-vignetted archival portrait of Russian Orthodox priest Pavieł Iłaryjonavič Sasnoŭski (Viliejka Uyezd, Vilna Governorate) seated in black cassock with pectoral cross (1910-1920; Vileyka Local History Museum).',
		'categories': ('Priests of the Russian Orthodox Church', 'Vileyka', 'Vileyka District'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Сосновский Павел священник',),
		'dedup_categories': ('Priests of the Russian Orthodox Church',),
	},
	{
		'idx': 21,
		'filename': 'WWI Petrograd aviation depot veteran Lieu Piatrovic Asipovic in bowler hat (1917-1921) - Minsk Regional Museum.jpg',
		'description_en': 'Mounted studio portrait of Lieŭ Piatrovič Asipovič (who served in the Petrograd Military Aviation Depot Company during World War I) wearing a dark suit and bowler hat (1917-1921; Minsk Regional Local History Museum).',
		'categories': ('People of Belarus', '1921 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Осипович Лев Петрович 1921',),
		'dedup_categories': ('1921 in Belarus',),
	},
	{
		'idx': 28,
		'filename': 'Portrait of young man in round eyeglasses from Kurylovic family album in Viliejka (1924) - Vileyka Museum.jpg',
		'description_en': 'Studio bust portrait of a young man in round spectacles and patterned tie from the Kuryłovič family album in Viliejka (Wilno Voivodeship, Second Polish Republic; Polish inscription on reverse, 1924; Vileyka Local History Museum).',
		'categories': ('Vileyka', '1924 in Poland', '1924 in Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Курилович Вилейка 1924',),
		'dedup_categories': ('Vileyka',),
	},
	{
		'idx': 30,
		'filename': 'Belarusian Culture Circle of the BSU Rabfak with Yakub Kolas in Minsk (1925) - Yakub Kolas Museum.jpg',
		'description_en': 'Group photograph inscribed "Гурток Беларускай культуры Рабфаку Б.Д.У. Менск, 1925 г." showing Belarusian poet Yakub Kolas seated in the center among students and members of the Belarusian Culture Circle of the Belarusian State University Workers\' Faculty in Minsk (1925; State Literary-Memorial Museum of Yakub Kolas).',
		'categories': ('Belarusian State University', 'Yakub Kolas', 'History of Minsk', '1925 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Гурток Беларускай культуры БДУ 1925', 'Yakub Kolas BSU 1925'),
		'dedup_categories': ('Yakub Kolas', 'Belarusian State University'),
	},
	{
		'idx': 32,
		'filename': 'Portrait of young man in suit photographed in Bialystok from Kurylovic album (1925) - Vileyka Museum.jpg',
		'description_en': 'Studio bust portrait of a young man in dark suit and tie photographed in Białystok, Second Polish Republic (Polish handwritten inscription on reverse; from the Kuryłovič family album, 1925; Vileyka Local History Museum).',
		'categories': ('History of Białystok', '1925 in Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Белосток 1925 юноша',),
		'dedup_categories': ('History of Białystok',),
	},
	{
		'idx': 33,
		'filename': '2nd Minsk Okrug Congress of Committees of Peasant Mutual Aid Societies outside Stsiapan Bulat Veterans Home (22 Dec 1925) - Dziarzynsk Museum.jpg',
		'description_en': 'Large group photograph dated 22 December 1925 inscribed "2-й Минский окр. съезд комитетов крестьянских обществ взаимопомощи" showing delegates gathered in the snow outside the NKSOB Civil War Disabled Veterans\' Home named after Stsiapan Bułat ("Дом инвалидов Гражданской войны имени Степана Булата") in Minsk; a delegate on the far left holds an issue of the newspaper Zviazda (1925; Dziaržynsk Local History Museum).',
		'categories': ('History of Minsk', '1925 in Belarus', 'Byelorussian Soviet Socialist Republic'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('2-й Минский окружной съезд 1925', 'Дом инвалидов имени Степана Булата'),
		'dedup_categories': ('1925 in Belarus', 'History of Minsk'),
	},
	{
		'idx': 35,
		'filename': 'Yakub Kolas, Yanka Kupala, Alaksandar Cvikievic and family at thatched cottage in Zdanovicy (1926) - Yakub Kolas Museum.jpg',
		'description_en': 'Summer group photograph taken outside a thatched log house at the Ivanoŭski khutor in Ždanovičy near Minsk (1926). Seated left to right: BNR statesman Alaksandar Cvikievič, Yakub Kolas holding his son Michaił, Zinaida Cvikievič, Maryja Dzmitryjeŭna Mickievič, Yanka Kupala, and Alaksandra Trempovič (1926; State Literary-Memorial Museum of Yakub Kolas).',
		'categories': ('Yakub Kolas', 'Yanka Kupala', 'Minsk District', '1926 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Ждановичи Колас Купала Цвикевич 1926', 'Yakub Kolas 1926 Zdanovicy'),
		'dedup_categories': ('Yakub Kolas', 'Yanka Kupala'),
	},
	{
		'idx': 36,
		'filename': 'Yanka Kupala and Yakub Kolas among members of the Institute of Belarusian Culture (Inbelkult) in Minsk (1926) - Yanka Kupala Museum.jpg',
		'description_en': 'Group portrait of Belarusian poets Yanka Kupala and Yakub Kolas alongside leading scholars and members of the Institute of Belarusian Culture (Inbelkult) in Minsk (1926; State Literary Museum of Yanka Kupala).',
		'categories': ('Institute of Belarusian Culture', 'Yanka Kupala', 'Yakub Kolas', 'History of Minsk', '1926 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Инбелкульт 1926 Купала Колас', 'Inbelkult 1926'),
		'dedup_categories': ('Institute of Belarusian Culture', 'Yanka Kupala'),
	},
	{
		'idx': 39,
		'filename': 'Pupils and teachers of Public Elementary School in Orla, Lida County (26 June 1927) - Hrodna Museum of History of Religion.jpg',
		'description_en': 'Large outdoor class photograph inscribed "SZKOŁA POWSZECHNA W ORLI. POW. LIDA. 26 VI 27 r." showing six rows of pupils and teachers in front of traditional wooden village houses in Orla, Lida County, Nowogródek Voivodeship, Second Polish Republic (26 June 1927; Hrodna State Museum of History of Religion).',
		'categories': ('Schools in Belarus', 'Lida District', '1927 in Poland', '1927 in Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Szkola powszechna w Orli 1927', 'Орля школа 1927'),
		'dedup_categories': ('1927 in Belarus', '1927 in Poland'),
	},
	{
		'idx': 42,
		'filename': 'Plenum of the Mazyr Okrug Committee of the LKSMB (5 May 1927) - Kalinkavicy Museum.jpg',
		'description_en': 'Group photograph inscribed "Пленум Мазырск. А. К. Л.К.С.М.Б. 5/V 27 г." depicting Komsomol activists of Polesie / Mazyr Okrug (5 May 1927; Kalinkavičy Local History Museum).',
		'categories': ('History of Mazyr', 'Komsomol', '1927 in Belarus', 'Byelorussian Soviet Socialist Republic'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Пленум Мозырского ЛКСМБ 1927',),
		'dedup_categories': ('1927 in Belarus',),
	},
	{
		'idx': 49,
		'filename': 'First Young Pioneers of Klicau District with bugle and drum (1920-1929) - Klicau Museum.jpg',
		'description_en': 'Group photograph of the first Young Pioneers and youth leaders of Kličaŭ District gathered indoors with a pioneer bugle and side drum in the foreground (1920s; Kličaŭ Local History Museum).',
		'categories': ('Kličaŭ District', 'Young Pioneer organization of the Soviet Union', 'Byelorussian Soviet Socialist Republic'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Первые пионеры Кличевского района',),
		'dedup_categories': ('Young Pioneer organization of the Soviet Union',),
	},
	{
		'idx': 55,
		'filename': 'Belarusian peasant family with infant and three children in Ivianiec, Valozyn County (1920-1929) - Ivianiec Museum.jpg',
		'description_en': 'Studio family portrait from Ivianiec (Vałožyn County, Nowogródek Voivodeship, Second Polish Republic) depicting a seated mother cradling a swaddled infant alongside the father and three young children (1920s; Ivianiec Museum of Traditional Culture).',
		'categories': ('Ivianiec', 'Valožyn District', 'Second Polish Republic'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Ивенец семья 1929',),
		'dedup_categories': ('Ivianiec',),
	},
	{
		'idx': 58,
		'filename': 'Hulevic family in winter coats and sheepskin hat in Rudnia Nisimkavitskaja (1930) - Cacersk Museum.jpg',
		'description_en': 'Studio family portrait of the Hulevič family from Rudnia Nisimkavičskaja (Čačersk District, BSSR), showing the father standing in a sheepskin-collared winter overcoat and kubanka fur hat beside his seated wife holding their bundled baby (1930; Čačersk Historical and Ethnographic Museum).',
		'categories': ('Čačersk District', '1930 in Belarus', 'Byelorussian Soviet Socialist Republic'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Семья Гулевич 1930 Чечерск',),
		'dedup_categories': ('1930 in Belarus',),
	},
	# --- 3. Belarusian Theatre Pioneers & Actors (1910-1930) ---
	{
		'idx': 14,
		'filename': 'Belarusian State Traveling Theatre actors Kanstancin Bylyc, Uladzimir Dziedziuska and B. Busiel (1920) - Museum of Theatre Culture.jpg',
		'description_en': 'Composite studio portrait of Belarusian State Traveling Theatre (under Uładzisłaŭ Hałubok) actors Kanstancin Bylyč, Uładzimir Dziedziuška, and B. Busieł (1920; State Museum of the History of Theatrical and Musical Culture of Belarus).',
		'categories': ('Theatre of Belarus', 'Actors from Belarus', '1920 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Былич Дедюшко Бусел',),
		'dedup_categories': ('Theatre of Belarus',),
	},
	{
		'idx': 20,
		'filename': 'Ivan Michalonak and Michail Rusak with theatrical troupe of the 4th Rifle Division (1921) - Minsk Regional Museum.jpg',
		'description_en': 'Group photograph of members of the divisional theatrical troupe of the 4th Rifle Division, including Ivan Adamavič Michałonak and Michaił Dzmitryjevič Rusak in the back row (1921; Minsk Regional Local History Museum).',
		'categories': ('Theatre of Belarus', 'Red Army', '1921 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('труппа 4-й стрелковой дивизии 1921',),
		'dedup_categories': ('1921 in Belarus',),
	},
	{
		'idx': 27,
		'filename': 'Belarusian actor Uladzimir Krylovic as Pauluk in Panski Hajduk at the Belarusian State Theatre (1924) - Museum of Theatre Culture.jpg',
		'description_en': 'Theatrical costume portrait inscribed "Бел. Дзярж. Тэатр / «Панскі гайдук» / Арт. Ул. Крыловіч ў ролі «Паўлюка»" depicting Belarusian actor Uładzimir Mironavič Kryłovič (1895-1937) in the title role of Paŭluk in N. Byvajeŭski\'s play "Panski hajduk" at the Belarusian State Theatre (1924; State Museum of the History of Theatrical and Musical Culture of Belarus).',
		'categories': ('Yanka Kupala National Academic Theatre', 'Theatre of Belarus', 'Actors from Belarus', '1924 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Крылович Панский гайдук 1924', 'Uladzimir Krylovic'),
		'dedup_categories': ('Theatre of Belarus', 'Actors from Belarus'),
	},
	{
		'idx': 40,
		'filename': 'Unidentified actress of the Belarusian State Traveling Theatre in wide-brimmed hat (1927) - Museum of Theatre Culture.jpg',
		'description_en': 'Autographed studio portrait of an unidentified actress of the Belarusian State Traveling Theatre wearing a wide-brimmed hat and fur-collared coat (1927; State Museum of the History of Theatrical and Musical Culture of Belarus).',
		'categories': ('Theatre of Belarus', 'Actresses from Belarus', '1927 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('артистка БДВТ 1927',),
		'dedup_categories': ('Theatre of Belarus',),
	},
	{
		'idx': 41,
		'filename': 'Belarusian State Traveling Theatre actor I. Dziadovic in stage costume with dagger in Minsk (1927) - Museum of Theatre Culture.jpg',
		'description_en': 'Theatrical stage portrait of Belarusian State Traveling Theatre (BDVT) actor I. Dziadovič kneeling in striped trousers and headscarf drawing a dagger in Minsk (1927; State Museum of the History of Theatrical and Musical Culture of Belarus).',
		'categories': ('Theatre of Belarus', 'Actors from Belarus', 'History of Minsk', '1927 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Дядович артист БДВТ 1927',),
		'dedup_categories': ('Theatre of Belarus',),
	},
	{
		'idx': 46,
		'filename': 'Belarusian writer and theatre director Janka Limanouski seated by the Black Sea in Yalta (1928) - Museum of Theatre Culture.jpg',
		'description_en': 'Full-length photograph of Belarusian writer and theatre director Janka Limanoŭski (1896-1989) in white summer jacket, peaked cap, and cane seated on rocks by the Black Sea with the coastal panorama of Yalta in the background (1928; State Museum of the History of Theatrical and Musical Culture of Belarus).',
		'categories': ('Theatre of Belarus', 'Writers from Belarus', 'History of Yalta', '1928 in Crimea'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Лимановский 1928 Ялта', 'Janka Limanouski'),
		'dedup_categories': ('Theatre of Belarus',),
	},
	{
		'idx': 47,
		'filename': 'Theatre director Janka Limanouski of BDT-2 inscribed portrait to Kanstancin Bylyc in Gomel (31 Dec 1928) - Museum of Theatre Culture.jpg',
		'description_en': 'Portrait of Belarusian theatre director Janka Limanoŭski (BDT-2) in striped white suit and bow tie, bearing his Belarusian autograph dedication to actor Kanstancin Bylyč dated 31 December 1928 in Gomel: "Слаўнаму К. Былічу на ўспамін аб Гомельшчыне 31/XII-28 г. Гомель. Я. Ліманоўскі" (1928; State Museum of the History of Theatrical and Musical Culture of Belarus).',
		'categories': ('Theatre of Belarus', 'Writers from Belarus', 'History of Gomel', '1928 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Лимановский 1928 Гомель', 'Янка Лимановский'),
		'dedup_categories': ('Theatre of Belarus',),
	},
	{
		'idx': 60,
		'filename': 'Ihnat Bujnicki (founder of Belarusian professional theatre) with his daughters in traditional Belarusian dress (c. 1910-1917, print 1930) - Museum of Theatre Culture.jpg',
		'description_en': 'Studio photograph of Ihnat Cierencievi\u010d Bujnicki (1861-1917), actor, director, and founder of the first professional Belarusian national theatre, seated beside his two daughters in traditional Belarusian folk costumes (original c. 1910-1917, museum catalog date 1930; State Museum of the History of Theatrical and Musical Culture of Belarus).',
		'categories': ('Ihnat Bujnicki', 'Theatre of Belarus', 'Traditional clothing of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Игнат Буйницкий с дочерьми', 'Ihnat Bujnicki'),
		'dedup_categories': ('Ihnat Bujnicki',),
	},
	{
		'idx': 61,
		'filename': 'Honored Artist of the BSSR Kanstancin Bylyc of the 3rd Belarusian State Theatre (1930) - Museum of Theatre Culture.jpg',
		'description_en': 'Portrait inscribed "Арт. Б.Д.Т. 3 К. Быліч" depicting Kanstancin Bylyč (1906-1944), Honored Artist of the BSSR and actor of the 3rd Belarusian State Theatre (BDT-3, 1930; State Museum of the History of Theatrical and Musical Culture of Belarus).',
		'categories': ('Theatre of Belarus', 'Actors from Belarus', '1930 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Былич К. БДТ 1930', 'Kanstancin Bylyc'),
		'dedup_categories': ('Theatre of Belarus', 'Actors from Belarus'),
	},
	# --- 4. Belarusian Writers, Artists & Literary Circles (1918-1930) ---
	{
		'idx': 9,
		'filename': 'Yanka Kupala oval studio portrait (1918) - Yanka Kupala Museum.jpg',
		'description_en': 'Oval monochrome studio portrait of Belarusian poet Yanka Kupala (1918; State Literary Museum of Yanka Kupala).',
		'categories': ('Yanka Kupala', '1918 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Yanka Kupala 1918', 'Янка Купала 1918'),
		'dedup_categories': ('Yanka Kupala',),
	},
	{
		'idx': 10,
		'filename': 'Yanka Kupala bust portrait in jacket and tie in Minsk (1919) - Yanka Kupala Museum.jpg',
		'description_en': 'Monochrome bust portrait of Belarusian poet Yanka Kupala photographed in Minsk (1919; State Literary Museum of Yanka Kupala).',
		'categories': ('Yanka Kupala', 'History of Minsk', '1919 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Yanka Kupala 1919', 'Янка Купала 1919 Минск'),
		'dedup_categories': ('Yanka Kupala',),
	},
	{
		'idx': 11,
		'filename': 'Yanka Kupala sepia studio portrait in Minsk (April 1919) - Yanka Kupala Museum.jpg',
		'description_en': 'Original sepia three-quarter studio portrait of Belarusian poet Yanka Kupala photographed in Minsk in April 1919 (State Literary Museum of Yanka Kupala).',
		'categories': ('Yanka Kupala', 'History of Minsk', '1919 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Янка Купала апрель 1919', 'Yanka Kupala 1919 sepia'),
		'dedup_categories': ('Yanka Kupala',),
	},
	{
		'idx': 12,
		'filename': 'Zofia Misiurska (nee Czartkowska) with daughters Zofia and Jadwiga (1910-1919) - Hrodna Historical Museum.jpg',
		'description_en': 'Studio portrait of Zofia Misiurska (née Czartkowska) with her two daughters Zofia and Jadwiga photographed in Congress Poland (1910-1919; Hrodna State Historical and Archaeological Museum).',
		'categories': ('People of Poland in the 1910s', 'History of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Мисюрская Зофия',),
		'dedup_categories': ('People of Poland in the 1910s',),
	},
	{
		'idx': 13,
		'filename': 'Hanna Kipryjanauna Valasovic (cousin of Maksim Bahdanovic) winter portrait (1901-1920) - Maksim Bahdanovic Museum.jpg',
		'description_en': 'Full-length studio winter portrait of Hanna Kipryjanaŭna Vałasovič (cousin of Belarusian poet Maksim Bahdanovič) wearing a dark winter coat, fur muff, and white feathered hat (1901-1920; Maksim Bahdanovič Literary Museum).',
		'categories': ('Maksim Bahdanovich', 'People of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Волосович Анна Богданович',),
		'dedup_categories': ('Maksim Bahdanovich',),
	},
	{
		'idx': 16,
		'filename': 'Nadzieja Zylunovic (wife of Ciska Hartny) with daughter Halina in Belarusian folk costume (1921) - Museum of Belarusian Literature.jpg',
		'description_en': 'Full-length portrait of Nadzieja Sciapanaŭna Žyłunovič (wife of Belarusian writer and statesman Ciška Hartny) standing beside their young daughter Halina dressed in a traditional Belarusian embroidered folk costume (1921; State Museum of the History of Belarusian Literature).',
		'categories': ('Ciška Hartny', 'Traditional clothing of Belarus', '1921 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Жена Тишки Гартного Галина 1921',),
		'dedup_categories': ('Ciška Hartny',),
	},
	{
		'idx': 17,
		'filename': 'Josif Uscinavic and Julija Ausiukievic studio portrait (1901-1921) - Minsk Regional Museum.jpg',
		'description_en': 'Studio portrait of Josif Uscinavič and Julija Aŭsiukievič (parents of Alena Aŭsiukievič, 1901-1921; Minsk Regional Local History Museum).',
		'categories': ('People of Belarus', '1921 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Авсюкевич 1921',),
		'dedup_categories': ('1921 in Belarus',),
	},
	{
		'idx': 18,
		'filename': 'Yakub Kolas seated at writing desk by window in Minsk (1921) - Yakub Kolas Museum.jpg',
		'description_en': 'Photograph of Belarusian poet Yakub Kolas seated at a desk beside a sunlit window in Minsk; print dedicated to Belarusian writer and scientist Michaił Hramyka (1921; State Literary-Memorial Museum of Yakub Kolas).',
		'categories': ('Yakub Kolas', 'History of Minsk', '1921 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Yakub Kolas 1921 desk', 'Якуб Колас 1921'),
		'dedup_categories': ('Yakub Kolas',),
	},
	{
		'idx': 19,
		'filename': 'Yakub Kolas three-quarter profile portrait by window (1921) - Yakub Kolas Museum.jpg',
		'description_en': 'Close-up three-quarter profile portrait of Belarusian poet Yakub Kolas seated beside a window (1921; State Literary-Memorial Museum of Yakub Kolas).',
		'categories': ('Yakub Kolas', '1921 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Yakub Kolas 1921', 'Якуб Колас портрет 1921'),
		'dedup_categories': ('Yakub Kolas',),
	},
	{
		'idx': 22,
		'filename': 'Yanka Kupala studio portrait in overcoat in Minsk (1922-1923) - Yanka Kupala Museum.jpg',
		'description_en': 'Original studio portrait of Belarusian poet Yanka Kupala wearing a heavy overcoat in Minsk (1922-1923; State Literary Museum of Yanka Kupala).',
		'categories': ('Yanka Kupala', 'History of Minsk', '1923 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Yanka Kupala 1922', 'Янка Купала 1923'),
		'dedup_categories': ('Yanka Kupala',),
	},
	{
		'idx': 23,
		'filename': 'Yanka Kupala frontispiece portrait by Lieu Daskievic from Vilnius edition of Slacham zyccia (1923) - Yanka Kupala Museum.jpg',
		'description_en': 'Book frontispiece portrait of Belarusian poet Yanka Kupala photographed by Belarusian photographer Lieŭ Daškievič (1882-1957), printed in the 1923 Vilnius edition of "Šlacham žyćcia" without copyright notice (Second Polish Republic, PD-Poland; State Literary Museum of Yanka Kupala).',
		'categories': ('Yanka Kupala', '1923 in Poland', 'History of Vilnius'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Янка Купала Дашкевич 1923', 'Yanka Kupala 1923'),
		'dedup_categories': ('Yanka Kupala',),
	},
	{
		'idx': 25,
		'filename': 'Yakub Kolas portrait dedicated to Inbelkult secretary Uladzimir Carzynski in Minsk (1924) - Yakub Kolas Museum.jpg',
		'description_en': 'Studio portrait of Belarusian poet Yakub Kolas resting his cheek on his hand, bearing a dedication inscription to Inbelkult secretary Uładzimir Čaržynski in Minsk (1924; State Literary-Memorial Museum of Yakub Kolas).',
		'categories': ('Yakub Kolas', 'History of Minsk', '1924 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Yakub Kolas 1924', 'Якуб Колас 1924'),
		'dedup_categories': ('Yakub Kolas',),
	},
	{
		'idx': 26,
		'filename': 'Yakub Kolas with wife Maryja Mickievic and sons Danila and Juryj in Minsk (1924) - Yakub Kolas Museum.jpg',
		'description_en': 'Family portrait photographed in Minsk showing Belarusian poet Yakub Kolas with his sons Daniła and Juryj and wife Maryja Dzmitryjeŭna Mickievič (1924; State Literary-Memorial Museum of Yakub Kolas).',
		'categories': ('Yakub Kolas', 'History of Minsk', '1924 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Якуб Колас с женой и сыновьями 1924', 'Yakub Kolas family 1924'),
		'dedup_categories': ('Yakub Kolas',),
	},
	{
		'idx': 29,
		'filename': 'Yanka Kupala sepia bust portrait in suit and striped tie (1925) - Yanka Kupala Museum.jpg',
		'description_en': 'Sepia bust portrait of Belarusian poet Yanka Kupala in dark jacket, white shirt, and striped tie (1925; State Literary Museum of Yanka Kupala).',
		'categories': ('Yanka Kupala', '1925 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Yanka Kupala 1925', 'Янка Купала 1925'),
		'dedup_categories': ('Yanka Kupala',),
	},
	{
		'idx': 31,
		'filename': 'Belarusian poet Ales Zvonak in peaked cap and pince-nez (1925) - Museum of Belarusian Literature.jpg',
		'description_en': 'Studio bust portrait of young Belarusian poet Aleś Zvonak (1907-1996) wearing pince-nez spectacles, leather-visored cap, and double-breasted coat (1925; State Museum of the History of Belarusian Literature).',
		'categories': ('Poets from Belarus', 'Writers from Belarus', '1925 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Звонак Алесь 1925', 'Ales Zvonak'),
		'dedup_categories': ('Poets from Belarus',),
	},
	{
		'idx': 37,
		'filename': 'Polack branch of Belarusian literary association Maladniak with Yanka Kupala, Kandrat Krapiva and Ales Dudar (1925-1926) - Minsk Regional Museum.jpg',
		'description_en': 'Winter group photograph of members of the Polack branch of the Belarusian literary association "Maładniak" seated on steps outside a building; front row includes N. Čarnuševič, P. Šukajła, Kandrat Krapiva, Aleś Dudar, and Yanka Kupala (1925-1926; Minsk Regional Local History Museum).',
		'categories': ('Maładniak', 'Yanka Kupala', 'Kandrat Krapiva', 'History of Polack', '1926 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Полоцкое отделение Маладняка', 'Maladniak Polack 1926'),
		'dedup_categories': ('Maładniak', 'Yanka Kupala'),
	},
	{
		'idx': 43,
		'filename': 'Belarusian writer Platon Halavac in embroidered shirt with wife Nina Fiodarauna in Minsk (1928) - Museum of Belarusian Literature.jpg',
		'description_en': 'Double portrait of Belarusian writer Płaton Hałavač (1903-1937) wearing a traditional white embroidered Belarusian shirt beside his wife Nina Fiodaraŭna in Minsk (1928; State Museum of the History of Belarusian Literature).',
		'categories': ('Platon Halavač', 'Writers from Belarus', 'History of Minsk', '1928 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Платон Головач 1928', 'Platon Halavach'),
		'dedup_categories': ('Platon Halavač',),
	},
	{
		'idx': 44,
		'filename': 'Belarusian artist Jazep Drazdovic autographed portrait photographed in Nowogrodek (9 Nov 1928) - Navahrudak Museum.jpg',
		'description_en': 'Studio bust portrait of Belarusian painter, ethnographer, and visionary artist Jazep Drazdovič (1888-1954), photographed at the W. Woźniak studio in Nowogródek (Second Polish Republic, no copyright notice, PD-Poland), signed by Drazdovič and inscribed on the reverse to Saša Valienciukievič on 9 November 1928 (Navahrudak Local History Museum).',
		'categories': ('Jazep Drazdovič', 'Navahrudak', '1928 in Poland', '1928 in Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Язеп Дроздович 1928', 'Jazep Drazdovic 1928'),
		'dedup_categories': ('Jazep Drazdovič',),
	},
	{
		'idx': 48,
		'filename': 'Belarusian writers Viktar Kazlouski, Maksim Luzanin and Siarhiej Darozny on rocks in Simeiz, Crimea (1929) - Museum of Belarusian Literature.jpg',
		'description_en': 'Full-length vacation photograph of Belarusian writers Viktar Kazłoŭski (left), Maksim Lužanin (center, in white panama hat), and Siarhiej Darožny (right) standing on coastal boulders in Simeiz, Crimea (1929; State Museum of the History of Belarusian Literature).',
		'categories': ('Writers from Belarus', 'Simeiz', '1929 in Crimea'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Симеиз Лужанин Дорожный 1929',),
		'dedup_categories': ('Writers from Belarus',),
	},
	{
		'idx': 50,
		'filename': 'Belarusian writers reading novel Viasnianka in editorial office of Cyrvonaja Zmiena with Uladzislau Halubok in Minsk (1929) - Museum of Belarusian Literature.jpg',
		'description_en': 'Photograph taken inside the Minsk editorial office of the newspaper "Čyrvonaja Zmiena" beneath a "ФОТО-ГАЗЭТА" wallboard during a reading of the novel "Viasnianka". Left to right: Mikałaj Nikanovič (reading manuscript), Symon Kunicki, Piatruś Broŭka (?), and theatre pioneer Uładzisłaŭ Hałubok (seated right in black hat, 1929; State Museum of the History of Belarusian Literature).',
		'categories': ('Uladzislaŭ Halubok', 'Writers from Belarus', 'History of Minsk', '1929 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Вяснянка Красная Смена 1929 Голубок', 'Uladzislau Halubok 1929'),
		'dedup_categories': ('Uladzislaŭ Halubok',),
	},
	{
		'idx': 51,
		'filename': 'Yanka Kupala and Yakub Kolas joint portrait in Minsk (1920-1929) - Yakub Kolas Museum.jpg',
		'description_en': 'Joint bust portrait of Belarusian national poets Yanka Kupala (left) and Yakub Kolas (right) photographed in Minsk (1920s; State Literary-Memorial Museum of Yakub Kolas).',
		'categories': ('Yanka Kupala', 'Yakub Kolas', 'History of Minsk'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Янка Купала Якуб Колас 1929', 'Yanka Kupala Yakub Kolas'),
		'dedup_categories': ('Yanka Kupala', 'Yakub Kolas'),
	},
	{
		'idx': 52,
		'filename': 'Hanna Jurjeuna Mickievic (mother of Yakub Kolas) portrait (1920-1929) - Yakub Kolas Museum.jpg',
		'description_en': 'Archival portrait of Hanna Jurjeŭna Mickievič (mother of Belarusian poet Yakub Kolas) standing with arms folded (cataloged 1920s; State Literary-Memorial Museum of Yakub Kolas).',
		'categories': ('Yakub Kolas', 'People of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Мицкевич Анна Юрьевна', 'mother of Yakub Kolas'),
		'dedup_categories': ('Yakub Kolas',),
	},
	{
		'idx': 56,
		'filename': 'Belarusian poet Zmicier Astapienka portrait dedicated to Siarhiej Darozny (21 Feb 1930) - Museum of Belarusian Literature.jpg',
		'description_en': 'Studio bust portrait of Belarusian poet and translator Źmicier Astapienka (1910-1944) bearing his Belarusian autograph dedication to fellow poet Siarhiej Darožny dated 21 February 1930 (State Museum of the History of Belarusian Literature).',
		'categories': ('Poets from Belarus', 'Writers from Belarus', '1930 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Астапенко Дмитрий 1930', 'Zmicier Astapienka'),
		'dedup_categories': ('Poets from Belarus',),
	},
	{
		'idx': 57,
		'filename': 'Belarusian State University students including Piatro Hlebka, Michas Zarecki, Zinaida Bandarenka and Maksim Luzanin (1928-1930) - Minsk Regional Museum.jpg',
		'description_en': 'Group photograph of Belarusian State University students mounted on card, including Belarusian writers Piatro Hlebka (second row, first from left), Michaś Zarecki (second row, third from left), Zinaida Bandarenka (third row, third from left), and Maksim Lužanin (third row, fourth from left) (1928-1930; Minsk Regional Local History Museum).',
		'categories': ('Belarusian State University', 'Writers from Belarus', '1930 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('студенты БГУ Глебка Зарецкий Лужанин',),
		'dedup_categories': ('Belarusian State University',),
	},
]


def main() -> None:
	'''Run Batch 77 validation, deduplication, Commons upload, and live audit.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	base = Path('downloads/batch77_belarus_1917_1930')
	meta_by_idx = {
		m['idx']: m
		for m in json.loads((base / 'candidates_meta.json').read_text(encoding='utf-8'))
	}
	receipts_path = Path('batch77_receipts.json')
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

		summary = f'Upload public domain 2D 1917-1930 historical photograph ({dims_tag}) from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
		print(f'BATCH 77 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
		f'BATCH 77 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, '
		f'redlinks={len(redlinks)} {redlinks}, '
		f'dedup_cache=(cats={len(dedup_cache.get("categories", {}))}, '
		f'info={len(dedup_cache.get("imageinfo", {}))}, '
		f'hashes={len(dedup_cache.get("dhashes", {}))})',
		flush=True,
	)


if __name__ == '__main__':
	main()
