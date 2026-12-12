'''Upload Batch 30: 48 visually verified pre-1931 Belarusian press, journals, brochures, and postcards.

Covers historic pre-1931 newspapers (`Nasza Niwa` 1906/1907/1911, `Biełaruskaja
krynica` 1930, `Беларуская справа` 1926, `Народная справа` 1926, `Сялянская ніва`
1927, `Змаганьне` 1924, `Gazeta Nieświeska` 1922-1923, `Русскій вѣстникъ` 1917),
journals (`Родныя гоні` 1927 with cover by Jazep Horyd d. 1939, `Саха` 1913/1929,
`Маланка` 1928, `Студэнцкая думка` 1926, `Великая война в образах и картинах`
1916, `Голосъ минувшаго` 1913, `Голосъ церкви` 1914, `Весь миръ` 1913,
`Земледельческая газета` 1916, `Tygodnik Illustrowany` 1925, `Огонёк` 1927,
`Торфяное дело` 1928, `Известия ЦК ВКП(б)` 1929), brochures (`Statut Towarzystwa
Szkoły Białoruskiej` 1926, Alexander Blok's `Дванаццаць` 1926, `Missae defunctorum`
1841 Vilna, Singer sewing machine ad 1917, 1917 Mogilev Zemstvo crop bulletin),
and rare postcards (1901 Mogilev Governorate Map, 1901 Orsha City Council, 1906
Slutsk Cathedral, 1912 Brest-Litovsk peasant women, 1916 Nesvizh Town Hall, 1916
heavy gun, 1917 Lida Castle).

Every item was visually verified as a flat 2D scan on contact sheets, SHA-1
deduplicated against Wikimedia Commons, and verified public domain in both its
source country and the United States.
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
	build_commons_wikitext,
	check_commons_sha1,
	upload_to_commons,
)
from dkmf_client import parse_exhibit_json
from rights import evaluate_rights


DEATH_YEARS: dict[str, int] = {
	'Jazep Horyd': 1939,
	'Блок А.А. Аляксандр Аляксандравіч': 1921,
}


ITEMS: list[dict[str, Any]] = [
	# --- Historic Postcards & Pre-1906 Prints (7) ---
	{
		'slug': 'knga-missae-defunctorum-missali-romano-ordinario-et-canone',
		'filename': 'Missae defunctorum printed in Vilna title page (1841) - Nesvizh Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1841',
		'description_en': 'Title page of the Latin Catholic liturgical edition "Missae in agenda defunctorum tantum deservientes ex Missali Romano" printed in Vilna (1841). Collection of the Nesvizh Local History Museum.',
		'description_be': 'Тытульны аркуш лацінскага літургічнага выдання «Missae defunctorum» (Вільня, 1841). Зборы Нясвіжскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Титульный лист латинского литургического издания «Missae defunctorum» (Вильна, 1841). Из собрания Несвижского историко-краеведческого музея.',
		'categories': ('1841 books', 'Vilnius', 'Niasviž'),
	},
	{
		'slug': 'otkrytka-karta-mogilevskoi-gubernii',
		'filename': 'Map of Mogilev Governorate with coat of arms and uyezd statistics postcard (1901) - Orsha Museum.jpg',
		'local_img': 'otkrytka-karta-mogilevskoi-gubernii_front.jpg',
		'image_url': 'https://cdn.dkmf.by/Catalog/6563AECC-B15F-4DAC-8F23-B2C90794EF7D/b09e7923-1ddb-4c11-b65f-d62a228d5110.JPG',
		'author_wikitext': 'Compiled by A. E. Ryabchenko (published Saint Petersburg, 1901)',
		'date_wikitext': '1901',
		'description_en': 'Color cartographic postcard "Mogilev Governorate" showing all 11 uyezds, coat of arms, railways, towns, and population statistics (1901). Collection of the Museum Complex of History and Culture of Orshanshchyna.',
		'description_be': 'Каляровая картаграфічная паштоўка «Магілёўская губерня» з гербам, межамі паветаў і статыстыкай насельніцтва (1901). Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Цветная картографическая открытка «Могилевская губернія» с гербом, уездами и статистикой населения (1901). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Maps of Mahilioŭ Governorate', 'Mahilioŭ Governorate', 'Old maps of Belarus', 'Postcards of Belarus'),
	},
	{
		'slug': 'otkrytka-orsha-gorodskaia-uprava',
		'filename': 'Orsha - City Council Building Gorodskaya Uprava postcard (1901) - Orsha Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1901',
		'description_en': 'Historic 1901 postcard "Orsha. City Council Building" depicting the municipal administration building with fire watchtower in Orsha. Collection of the Museum Complex of History and Culture of Orshanshchyna.',
		'description_be': 'Гістарычная паштоўка 1901 года «Орша. Гарадская ўправа». Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Историческая открытка 1901 года «Орша. Городская управа». Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Postcards of Belarus', 'Orša'),
	},
	{
		'slug': 'fotootkrytka-sobor-g-slutck',
		'filename': 'Slutsk - Saint Nicholas Cathedral postcard No. 5 (1906) - Slutsk Museum.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1906',
		'description_en': 'Historic 1906 photographic postcard "No. 5. Slutsk. Cathedral" depicting the Orthodox Saint Nicholas Cathedral in Slutsk. Collection of the Slutsk Local History Museum.',
		'description_be': 'Гістарычная фотапаштоўка 1906 года «№ 5. Слуцк. Сабор» з відам Свята-Мікалаеўскага сабора ў Слуцку. Зборы Слуцкага краязнаўчага музея.',
		'description_ru': 'Историческая фотооткрытка 1906 года «№ 5. Слуцкъ. Соборъ» с видом Свято-Николаевского собора в Слуцке. Из собрания Слуцкого краеведческого музея.',
		'categories': ('Postcards of Belarus', 'Sluck'),
	},
	{
		'slug': 'krestjanki-brest-litovskago-uezda',
		'filename': 'Peasant women of Brest-Litovsk Uyezd in traditional folk costume postcard (1912) - State Museum of Belarusian Literature.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1912',
		'description_en': 'Historic 1912 ethnographic photographic postcard "Peasant Women of Brest-Litovsk Uyezd" depicting nine women in traditional Belarusian Polesian embroidered dress and headscarves. Collection of the State Museum of the History of Belarusian Literature.',
		'description_be': 'Гістарычная этнаграфічная фотапаштоўка 1912 года «Сялянкі Брэст-Літоўскага павета» ў традыцыйных народных строях. Зборы Дзяржаўнага музея гісторыі беларускай літаратуры.',
		'description_ru': 'Историческая этнографическая фотооткрытка 1912 года «Крестьянки Брестъ-Литовскаго уѣзда». Из собрания Государственного музея истории белорусской литературы.',
		'categories': ('Postcards of Belarus', 'Brest Region'),
	},
	{
		'slug': 'pashtoka-gorodskaja-ratusha-v-g-nesvizhratusza-i-uprawa-miejska',
		'filename': 'Nesvizh - Town Hall and Market Arcade postcard (1916) - Nesvizh Museum-Reserve.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1916',
		'description_en': 'Historic 1916 bilingual Russian–Polish postcard "Town Hall in Nesvizh / Ratusza i uprawa Miejska" depicting Nesvizh Town Hall and market rows. Collection of the National Historical and Cultural Museum-Reserve "Nesvizh".',
		'description_be': 'Гістарычная паштоўка 1916 года «Гарадская ратуша ў г. Нясвіжы / Ratusza i uprawa Miejska». Зборы Нацыянальнага гісторыка-культурнага музея-запаведніка «Нясвіж».',
		'description_ru': 'Историческая открытка 1916 года «Городская ратуша въ г. Несвижѣ / Ratusza i uprawa Miejska». Из собрания Национального историко-культурного музея-заповедника «Несвиж».',
		'categories': ('Postcards of Belarus', 'Town hall in Niasviž', 'Niasviž'),
	},
	{
		'slug': 'pashtoka-razvalini-zamka-knjazja-gedimina',
		'filename': 'Lida Castle ruins Schloss Koenig Gedimin hand-colored WWI postcard (1915-1917) - Lida Museum.jpg',
		'anon_country': 'EU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1915|1917}}',
		'description_en': 'Hand-colored World War I German–Russian postcard "LIDA. Schloss-König Gedimin / ЛИДА. Развалины замка князя Гедимина" depicting Lida Castle (1915–1917). Collection of the Lida Historical and Art Museum.',
		'description_be': 'Расфарбаваная паштоўка 1915–1917 гадоў «Ліда. Руіны замка князя Гедыміна». Зборы Лідскага гісторыка-мастацкага музея.',
		'description_ru': 'Раскрашенная открытка 1915–1917 годов «LIDA. Schloss-König Gedimin / Лида. Развалины замка князя Гедимина». Из собрания Лидского историко-художественного музея.',
		'categories': ('Postcards of Belarus', 'Lida Castle', 'Lida'),
	},
	{
		'slug': 'otkrytka-tiazhelaia-dalnoboinaia-pushka-na-pozitcii',
		'filename': 'Russian WWI heavy long-range field artillery gun in forest position postcard (1914-1916) - Klieck Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1914|1916}}',
		'description_en': 'World War I Russian photographic postcard "Heavy long-range artillery gun in position" showing Russian artillerymen beside a camouflaged siege gun in a pine forest (1914–1916). Collection of the Museum of History of Klieck Region.',
		'description_be': 'Фотапаштоўка Першай сусветнай вайны «Цяжкая дальнабойная гармата на пазіцыі» (1914–1916). Зборы Музея гісторыі Клеччыны.',
		'description_ru': 'Фотооткрытка Первой мировой войны «Тяжёлая дальнобойная пушка на позиции» (1914–1916). Из собрания Музея истории Клетчины.',
		'categories': ('World War I postcards', 'Russia in World War I'),
	},
	# --- Founding Belarusian Newspapers (17) ---
	{
		'slug': 'gazeta-nasza-niwa-157',
		'filename': 'Nasza Niwa Belarusian Lacinka newspaper No. 2 front page (17 November 1906) - Yakub Kolas Museum.jpg',
		'anon_country': 'BY',
		'author_wikitext': 'Published by Nasza Niwa editorial board (Vilna)',
		'date_wikitext': '1906-11-17',
		'description_en': 'Front page of the second issue of "Nasza Niwa" (No. 2, 17 November 1906, Lacinka edition), the landmark weekly newspaper of the Belarusian national revival published in Vilna. Collection of the State Literary-Memorial Museum of Yakub Kolas.',
		'description_be': 'Першая старонка другога нумара газеты «Nasza Niwa» (№ 2, 17 лістапада 1906, лацінка), Вільня. Зборы Дзяржаўнага літаратурна-мемарыяльнага музея Якуба Коласа.',
		'description_ru': 'Первая страница второго номера газеты «Nasza Niwa» (№ 2, 17 ноября 1906, латиница), Вильна. Из собрания Государственного литературно-мемориального музея Якуба Коласа.',
		'categories': ('Nasha Niva', 'Belarusian-language newspapers', 'Newspapers of Belarus'),
	},
	{
		'slug': 'gazeta-nasza-niwa-120',
		'filename': 'Nasza Niwa Belarusian Lacinka newspaper No. 13 front page (1907) - Yanka Kupala Museum.jpg',
		'anon_country': 'BY',
		'author_wikitext': 'Published by Nasza Niwa editorial board (Vilna)',
		'date_wikitext': '1907',
		'description_en': 'Front page of "Nasza Niwa" No. 13 (1907, Lacinka edition) featuring the Belarusian poem "Kascy" ("Mowers"), published in Vilna. Collection of the State Literary Museum of Yanka Kupala.',
		'description_be': 'Першая старонка газеты «Nasza Niwa» № 13 (1907, лацінка) з вершам «Kascy», Вільня. Зборы Дзяржаўнага літаратурнага музея Янкі Купалы.',
		'description_ru': 'Первая страница газеты «Nasza Niwa» № 13 (1907, латиница), Вильна. Из собрания Государственного литературного музея Янки Купалы.',
		'categories': ('Nasha Niva', 'Belarusian-language newspapers', 'Newspapers of Belarus'),
	},
	{
		'slug': 'gazeta-nasha-nva-88',
		'filename': 'Nasha Niva Belarusian Lacinka newspaper Nos. 51-52 front page (December 1911) - Maksim Bahdanovich Museum.jpg',
		'anon_country': 'BY',
		'author_wikitext': 'Published by Nasha Niva editorial board (Vilna)',
		'date_wikitext': '1911-12',
		'description_en': 'Front page of "Naša Niwa" Nos. 51–52 (December 1911, Lacinka edition), Vilna. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Першая старонка газеты «Naša Niwa» № 51–52 (снежань 1911, лацінка), Вільня. Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Первая страница газеты «Naša Niwa» № 51–52 (декабрь 1911, латиница), Вильна. Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Nasha Niva', 'Belarusian-language newspapers', 'Newspapers of Belarus'),
	},
	{
		'slug': 'gazeta-zmaganne-5-26-ad-13-studzenja-1924-g',
		'filename': 'Zmahannie West Belarusian newspaper No. 5(26) front page (13 January 1924) - Minsk Regional Museum.jpg',
		'anon_country': 'EU',
		'allow_anon': True,
		'author_wikitext': 'Published in Wilno (1924)',
		'date_wikitext': '1924-01-13',
		'description_en': 'Front page of the West Belarusian socio-political newspaper "Zmahannie" No. 5 (26), 13 January 1924, published in Wilno. Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Першая старонка заходнебеларускай газеты «Змаганьне» № 5 (26) ад 13 студзеня 1924 года, Вільня. Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Первая страница западнобелорусской газеты «Змаганьне» № 5 (26) от 13 января 1924 года, Вильна. Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language newspapers', 'Newspapers of Belarus'),
	},
	{
		'slug': 'gazeta-belaruskaja-sprava-8-ad-15-maja-1926-g',
		'filename': 'Bielaruskaja Sprava Hramada newspaper No. 8 front page (15 May 1926) - Minsk Regional Museum.jpg',
		'anon_country': 'EU',
		'allow_anon': True,
		'author_wikitext': 'Belarusian Peasants and Workers Union (Hramada), Wilno',
		'date_wikitext': '1926-05-15',
		'description_en': 'Front page of "Biełaruskaja sprava" No. 8 (15 May 1926), organ of the Belarusian Peasants\' and Workers\' Union (Hramada), featuring headline on Józef Piłsudski\'s May Coup ("Дыктатура Маршалка Пілсудскага"). Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Першая старонка газеты «Беларуская справа» № 8 ад 15 мая 1926 года (орган БСРГ, Вільня) з артыкулам пра Майскі пераварот. Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Первая страница газеты «Беларуская справа» № 8 от 15 мая 1926 года (орган БСРГ, Вильна). Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language newspapers', 'Newspapers of Belarus'),
	},
	{
		'slug': 'gazeta-belaruskaja-sprava-10-ad-22-maja-1926-g',
		'filename': 'Bielaruskaja Sprava Hramada newspaper No. 10 front page (22 May 1926) - Minsk Regional Museum.jpg',
		'anon_country': 'EU',
		'allow_anon': True,
		'author_wikitext': 'Belarusian Peasants and Workers Union (Hramada), Wilno',
		'date_wikitext': '1926-05-22',
		'description_en': 'Front page of "Biełaruskaja sprava" No. 10 (22 May 1926), organ of the Belarusian Peasants\' and Workers\' Union (Hramada), published in Wilno. Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Першая старонка газеты «Беларуская справа» № 10 ад 22 мая 1926 года (Вільня). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Первая страница газеты «Беларуская справа» № 10 от 22 мая 1926 года (Вильна). Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language newspapers', 'Newspapers of Belarus'),
	},
	{
		'slug': 'gazeta-belaruskaja-sprava-12-ad-29-maja-1926-g',
		'filename': 'Bielaruskaja Sprava Hramada newspaper No. 12 front page (29 May 1926) - Minsk Regional Museum.jpg',
		'anon_country': 'EU',
		'allow_anon': True,
		'author_wikitext': 'Belarusian Peasants and Workers Union (Hramada), Wilno',
		'date_wikitext': '1926-05-29',
		'description_en': 'Front page of "Biełaruskaja sprava" No. 12 (29 May 1926), organ of the Belarusian Peasants\' and Workers\' Union (Hramada), published in Wilno. Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Першая старонка газеты «Беларуская справа» № 12 ад 29 мая 1926 года (Вільня). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Первая страница газеты «Беларуская справа» № 12 от 29 мая 1926 года (Вильна). Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language newspapers', 'Newspapers of Belarus'),
	},
	{
		'slug': 'gazeta-belaruskaja-sprava-27-ad-25-lpenja-1926-g',
		'filename': 'Bielaruskaja Sprava Hramada newspaper No. 27 front page (25 July 1926) - Minsk Regional Museum.jpg',
		'anon_country': 'EU',
		'allow_anon': True,
		'author_wikitext': 'Belarusian Peasants and Workers Union (Hramada), Wilno',
		'date_wikitext': '1926-07-25',
		'description_en': 'Front page of "Biełaruskaja sprava" No. 27 (25 July 1926), organ of the Belarusian Peasants\' and Workers\' Union (Hramada), published in Wilno. Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Першая старонка газеты «Беларуская справа» № 27 ад 25 ліпеня 1926 года (Вільня). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Первая страница газеты «Беларуская справа» № 27 от 25 июля 1926 года (Вильна). Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language newspapers', 'Newspapers of Belarus'),
	},
	{
		'slug': 'gazeta-narodnaja-sprava-1-ad-19-chervenja-1926-g',
		'filename': 'Narodnaja Sprava West Belarusian newspaper No. 1 front page (19 June 1926) - Minsk Regional Museum.jpg',
		'anon_country': 'EU',
		'allow_anon': True,
		'author_wikitext': 'Belarusian Peasants and Workers Union (Hramada), Wilno',
		'date_wikitext': '1926-06-19',
		'description_en': 'Front page of the inaugural issue of "Narodnaja sprava" No. 1 (19 June 1926), successor newspaper of the Belarusian Peasants\' and Workers\' Union (Hramada) in Wilno. Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Першая старонка першага нумара газеты «Народная справа» № 1 ад 19 чэрвеня 1926 года (Вільня). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Первая страница первого номера газеты «Народная справа» № 1 от 19 июня 1926 года (Вильна). Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language newspapers', 'Newspapers of Belarus'),
	},
	{
		'slug': 'gazeta-narodnaja-sprava-3-ad-7-lpenja-1926-g',
		'filename': 'Narodnaja Sprava West Belarusian newspaper No. 3 front page (7 July 1926) - Minsk Regional Museum.jpg',
		'anon_country': 'EU',
		'allow_anon': True,
		'author_wikitext': 'Belarusian Peasants and Workers Union (Hramada), Wilno',
		'date_wikitext': '1926-07-07',
		'description_en': 'Front page of "Narodnaja sprava" No. 3 (7 July 1926), West Belarusian newspaper published in Wilno. Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Першая старонка газеты «Народная справа» № 3 ад 7 ліпеня 1926 года (Вільня). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Первая страница газеты «Народная справа» № 3 от 7 июля 1926 года (Вильна). Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language newspapers', 'Newspapers of Belarus'),
	},
	{
		'slug': 'gazeta-narodnaja-sprava-4-ad-4-zhnnja-1926-g',
		'filename': 'Narodnaja Sprava West Belarusian newspaper No. 4 front page (4 August 1926) - Minsk Regional Museum.jpg',
		'anon_country': 'EU',
		'allow_anon': True,
		'author_wikitext': 'Belarusian Peasants and Workers Union (Hramada), Wilno',
		'date_wikitext': '1926-08-04',
		'description_en': 'Front page of "Narodnaja sprava" No. 4 (4 August 1926), West Belarusian newspaper published in Wilno. Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Першая старонка газеты «Народная справа» № 4 ад 4 жніўня 1926 года (Вільня). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Первая страница газеты «Народная справа» № 4 от 4 августа 1926 года (Вильна). Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language newspapers', 'Newspapers of Belarus'),
	},
	{
		'slug': 'gazeta-sjaljanskaja-nva',
		'filename': 'Sialianskaja Niva Belarusian Peasant Union newspaper masthead (21 September 1927) - Biaroza Museum.jpg',
		'anon_country': 'EU',
		'author_wikitext': 'Belarusian Peasant Union, Wilno',
		'date_wikitext': '1927-09-21',
		'description_en': 'Upper front page and masthead of "Sialianskaja niva" No. 94 (145), 21 September 1927, organ of the Belarusian Peasant Union published in Wilno. Collection of the Biaroza Historical and Local Lore Museum.',
		'description_be': 'Загаловачная частка газеты «Сялянская ніва» № 94 (145) ад 21 верасня 1927 года (орган Беларускага сялянскага саюза, Вільня). Зборы Бярозаўскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Заглавная часть газеты «Сялянская ніва» № 94 (145) от 21 сентября 1927 года (орган Белорусского крестьянского союза, Вильна). Из собрания Берёзовского историко-краеведческого музея.',
		'categories': ('Belarusian-language newspapers', 'Newspapers of Belarus'),
	},
	{
		'slug': 'gazeta-sjaljanskaja-nva-2',
		'filename': 'Sialianskaja Niva Belarusian Peasant Union newspaper No. 23(74) masthead (9 September 1927) - Maksim Bahdanovich Museum.jpg',
		'anon_country': 'EU',
		'author_wikitext': 'Belarusian Peasant Union, Wilno',
		'date_wikitext': '1927-09-09',
		'description_en': 'Upper front page and masthead of "Sialianskaja niva" No. 23 (74), 9 September 1927, organ of the Belarusian Peasant Union published in Wilno. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Загаловачная частка газеты «Сялянская ніва» № 23 (74) ад 9 верасня 1927 года (Вільня). Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Заглавная часть газеты «Сялянская ніва» № 23 (74) от 9 сентября 1927 года (Вильна). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Belarusian-language newspapers', 'Newspapers of Belarus'),
	},
	{
		'slug': 'gazeta-ielaruskaja-krynica-7-ad-17-ljutaga-1930-g',
		'filename': 'Bielaruskaja Krynica newspaper No. 7 with Konfiskata censorship notice (17 February 1930) - Minsk Regional Museum.jpg',
		'anon_country': 'EU',
		'allow_anon': True,
		'author_wikitext': 'Belarusian Christian Democracy, Wilno',
		'date_wikitext': '1930-02-17',
		'description_en': 'Front page of "Biełaruskaja krynica" No. 7 (17 February 1930, Lacinka edition) bearing a blank censored column stamped "KANFISKATA Biel. Krynicy", published by Belarusian Christian Democracy in Wilno. Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Першая старонка газеты «Biełaruskaja krynica» № 7 ад 17 лютага 1930 года (лацінка, Вільня) са слядамі цэнзурнай канфіскацыі. Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Первая страница газеты «Biełaruskaja krynica» № 7 от 17 февраля 1930 года (латиница, Вильна) с пометкой о цензурной конфискации. Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language newspapers', 'Newspapers of Belarus'),
	},
	{
		'slug': 'gazeta-ielaruskaja-krynica-19-ad-31-maja-1930-g',
		'filename': 'Bielaruskaja Krynica newspaper No. 19 front page (31 May 1930) - Minsk Regional Museum.jpg',
		'anon_country': 'EU',
		'allow_anon': True,
		'author_wikitext': 'Belarusian Christian Democracy, Wilno',
		'date_wikitext': '1930-05-31',
		'description_en': 'Front page of "Biełaruskaja krynica" No. 19 (31 May 1930, Lacinka edition), organ of Belarusian Christian Democracy in Wilno. Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Першая старонка газеты «Biełaruskaja krynica» № 19 ад 31 мая 1930 года (лацінка, Вільня). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Первая страница газеты «Biełaruskaja krynica» № 19 от 31 мая 1930 года (латиница, Вильна). Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language newspapers', 'Newspapers of Belarus'),
	},
	{
		'slug': 'gazeta-gazeta-nieswieska',
		'filename': 'Gazeta Nieswieska newspaper front page (6 May 1922) - Nesvizh Museum-Reserve.jpg',
		'anon_country': 'EU',
		'author_wikitext': 'Published in Nieśwież (1922)',
		'date_wikitext': '1922-05-06',
		'description_en': 'Front page of the local interwar Polish newspaper "Gazeta Nieświeska" dated 6 May 1922, published in Nesvizh. Collection of the National Historical and Cultural Museum-Reserve "Nesvizh".',
		'description_be': 'Першая старонка мясцовай міжваеннай газеты «Gazeta Nieświeska» ад 6 мая 1922 года (Нясвіж). Зборы Нацыянальнага гісторыка-культурнага музея-запаведніка «Нясвіж».',
		'description_ru': 'Первая страница местной межвоенной газеты «Gazeta Nieświeska» от 6 мая 1922 года (Несвиж). Из собрания Национального историко-культурного музея-заповедника «Несвиж».',
		'categories': ('Newspapers of Belarus', 'Newspapers of Poland', 'Niasviž'),
	},
	{
		'slug': 'null-1-54-1',
		'filename': 'Gazeta Nieswieska newspaper front page (28 April 1923) - Nesvizh Museum-Reserve.jpg',
		'anon_country': 'EU',
		'author_wikitext': 'Published in Nieśwież (1923)',
		'date_wikitext': '1923-04-28',
		'description_en': 'Front page of "Gazeta Nieświeska" dated 28 April 1923 featuring an appeal to inhabitants of the eastern borderlands ("Odezwa do obywateli Kresów Wschodnich"), published in Nesvizh. Collection of the National Historical and Cultural Museum-Reserve "Nesvizh".',
		'description_be': 'Першая старонка газеты «Gazeta Nieświeska» ад 28 красавіка 1923 года (Нясвіж). Зборы Нацыянальнага гісторыка-культурнага музея-запаведніка «Нясвіж».',
		'description_ru': 'Первая страница газеты «Gazeta Nieświeska» от 28 апреля 1923 года (Несвиж). Из собрания Национального историко-культурного музея-заповедника «Несвиж».',
		'categories': ('Newspapers of Belarus', 'Newspapers of Poland', 'Niasviž'),
	},
	{
		'slug': 'null-1-27-2',
		'filename': 'Gazeta Nieswieska newspaper front page (12 May 1923) - Nesvizh Museum-Reserve.jpg',
		'anon_country': 'EU',
		'author_wikitext': 'Published in Nieśwież (1923)',
		'date_wikitext': '1923-05-12',
		'description_en': 'Front page of "Gazeta Nieświeska" No. 23 dated 12 May 1923, published in Nesvizh. Collection of the National Historical and Cultural Museum-Reserve "Nesvizh".',
		'description_be': 'Першая старонка газеты «Gazeta Nieświeska» № 23 ад 12 мая 1923 года (Нясвіж). Зборы Нацыянальнага гісторыка-культурнага музея-запаведніка «Нясвіж».',
		'description_ru': 'Первая страница газеты «Gazeta Nieświeska» № 23 от 12 мая 1923 года (Несвиж). Из собрания Национального историко-культурного музея-заповедника «Несвиж».',
		'categories': ('Newspapers of Belarus', 'Newspapers of Poland', 'Niasviž'),
	},
	{
		'slug': 'gazeta-russkii-vstnik-14',
		'filename': 'Russky Vestnik German-occupation WWI Russian-language newspaper No. 14 (1917) - Vileyka Museum.jpg',
		'anon_country': 'EU',
		'author_wikitext': 'German WWI Eastern Front press administration',
		'date_wikitext': '1917',
		'description_en': 'Front page of the illustrated World War I German-published Russian-language newspaper "Russky Vestnik" No. 14 (1917). Collection of the Vileyka Museum of Local Lore.',
		'description_be': 'Першая старонка ілюстраванай газеты «Русскій вѣстникъ» № 14 часоў Першай сусветнай вайны (1917). Зборы Вілейскага краязнаўчага музея.',
		'description_ru': 'Первая страница иллюстрированной газеты «Русскій вѣстникъ» № 14 времён Первой мировой войны (1917). Из собрания Вилейского краеведческого музея.',
		'categories': ('Newspapers of Russia', 'Russia in World War I'),
	},
	# --- Belarusian Literary, Satirical & Agricultural Journals & Brochures (9) ---
	{
		'slug': 'chasops-rodnija-gon',
		'filename': 'Rodnyja Honi Belarusian journal No. 2 color cover by Jazep Horyd (Wilno, 1927) - Hudzievichy Museum.jpg',
		'inject_author': 'Jazep Horyd',
		'author_wikitext': 'Cover design by Jazep Horyd (1896–1939)',
		'date_wikitext': '1927',
		'description_en': 'Color modernist front cover of the West Belarusian literary and cultural monthly "Rodnyja honi" Issue 2 (Wilno, 1927), designed by graphic artist Jazep Horyd (1896–1939). Collection of the Hudzievichy State Literary and Local Lore Museum.',
		'description_be': 'Каляровая мадэрнісцкая вокладка часопіса «Родныя гоні» (кніжка 2, Вільня, 1927), мастак Язэп Горыд (1896–1939). Зборы Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Цветная обложка западнобелорусского журнала «Родныя гоні» (книжка 2, Вильна, 1927), художник Язеп Горид (1896–1939). Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('Jazep Horyd', 'Belarusian-language magazines', 'Belarusian literature'),
	},
	{
		'slug': 'chasops-rodnija-gon-knzhka-',
		'filename': 'Rodnyja Honi Belarusian literary journal Issue II title page (Wilno, 1927) - Minsk Regional Museum.jpg',
		'anon_country': 'EU',
		'allow_anon': True,
		'author_wikitext': 'Belarusian School Society (TBS), Wilno',
		'date_wikitext': '1927',
		'description_en': 'Title page of "Rodnyja honi" Issue II (Wilno, 1927), literary and cultural monthly of Western Belarus published by the Belarusian School Society. Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Тытульная старонка часопіса «Родныя гоні» (кніжка ІІ, Вільня, 1927). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Титульная страница журнала «Родныя гоні» (книжка II, Вильна, 1927). Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language magazines', 'Belarusian literature'),
	},
	{
		'slug': 'chasops-saha-knzhka-1',
		'filename': 'Sacha Belarusian agricultural monthly Issue 16 front cover (1913) - Minsk Regional Museum.jpg',
		'anon_country': 'BY',
		'author_wikitext': 'Published by Sacha editorial board (Minsk/Vilna)',
		'date_wikitext': '1913',
		'description_en': 'Front cover of "Sacha" Issue 16 (1913), the first Belarusian-language agricultural monthly. Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Вокладка часопіса «Саха» № 16 (1913) — першага беларускага сельскагаспадарчага месячніка. Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Обложка журнала «Саха» № 16 (1913) — первого белорусского сельскохозяйственного ежемесячника. Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language magazines',),
	},
	{
		'slug': 'chasops-saha-knzhka-4',
		'filename': 'Sacha Belarusian agricultural monthly No. 4(16) front cover (May 1929) - Minsk Regional Museum.jpg',
		'anon_country': 'EU',
		'author_wikitext': 'Published in Wilno (1929)',
		'date_wikitext': '1929-05',
		'description_en': 'Front cover of "Sacha" Year III, No. 4 (16), May 1929, Belarusian agricultural monthly revived in Wilno. Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Вокладка часопіса «Саха» № 4 (16) за май 1929 года (Вільня). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Обложка журнала «Саха» № 4 (16) за май 1929 года (Вильна). Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language magazines',),
	},
	{
		'slug': 'chasops-malanka-2',
		'filename': 'Malanka West Belarusian satirical magazine cover (Wilno, 1928) - Minsk Regional Museum.jpg',
		'anon_country': 'EU',
		'allow_anon': True,
		'author_wikitext': 'Published in Wilno (1928)',
		'date_wikitext': '1928',
		'description_en': 'Typographic front cover of "Malanka" (1928), the West Belarusian journal of humor, jokes, and satire published in Wilno. Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Вокладка заходнебеларускага часопіса гумару, жартаў і сатыры «Маланка» (Вільня, 1928). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Обложка западнобелорусского сатирического журнала «Маланка» (Вильна, 1928). Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language magazines', 'Belarusian literature'),
	},
	{
		'slug': 'chasops-studenckaja-dumka-17',
		'filename': 'Studenckaja Dumka Belarusian Student Union journal No. 1(7) spread (Wilno, 1926) - Minsk Regional Museum.jpg',
		'anon_country': 'EU',
		'allow_anon': True,
		'author_wikitext': 'Belarusian Student Union (Wilno)',
		'date_wikitext': '1926',
		'description_en': 'Opening spread of "Studenckaja dumka" No. 1 (7), 1926, journal of the Belarusian Student Union published in Wilno. Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Разварот часопіса Беларускага студэнцкага саюза «Студэнцкая думка» № 1 (7) за 1926 год (Вільня). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Разворот журнала Белорусского студенческого союза «Студэнцкая думка» № 1 (7) за 1926 год (Вильна). Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language magazines', 'Belarusian literature'),
	},
	{
		'slug': 'brashura-statut-towarzystwa-szkoly-ialoruskiej',
		'filename': 'Statut Towarzystwa Szkoly Bialoruskiej Belarusian School Society statute cover (Wilno, 1926) - Hudzievichy Museum.jpg',
		'anon_country': 'EU',
		'author_wikitext': 'Belarusian School Society (Towarzystwo Szkoły Białoruskiej), Wilno',
		'date_wikitext': '1926',
		'description_en': 'Front cover of the official bilingual charter "Statut Towarzystwa Szkoły Białoruskiej" (Statute of the Belarusian School Society, Wilno, 1926). Collection of the Hudzievichy State Literary and Local Lore Museum.',
		'description_be': 'Вокладка Статута Таварыства беларускай школы («Statut Towarzystwa Szkoły Białoruskiej», Вільня, 1926). Зборы Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Обложка Устава Товарищества белорусской школы («Statut Towarzystwa Szkoły Białoruskiej», Вильна, 1926). Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('Belarusian literature', 'Vilnius'),
	},
	{
		'slug': 'brashura-dvanaccac',
		'filename': 'Alexander Blok - Dvanaccac Belarusian edition front cover (Wilno, 1926) - Hudzievichy Museum.jpg',
		'author_wikitext': 'Alexander Blok (1880–1921); published by B. Kleckin (Wilno, 1926)',
		'date_wikitext': '1926',
		'description_en': 'Typographic front cover of the 1926 Wilno Belarusian edition of Alexander Blok\'s poem "The Twelve" ("Дванаццаць", published by B. Kleckin). Collection of the Hudzievichy State Literary and Local Lore Museum.',
		'description_be': 'Вокладка беларускага выдання паэмы Аляксандра Блока «Дванаццаць» (выдавецтва Б. Клецкіна, Вільня, 1926). Зборы Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Обложка белорусского издания поэмы Александра Блока «Дванаццаць» (издательство Б. Клецкина, Вильна, 1926). Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('Alexander Blok', 'Belarusian-language books', 'Belarusian literature'),
	},
	{
		'slug': 'broshjura-vidi-na-urozhaji-jarovih-hlebov-v-mogilevskoji-guberni-po-svedenjam-na-20-avgusta-1917-goda',
		'filename': 'Mogilev Governorate Zemstvo Spring Grain Harvest Outlook statistical bulletin No. 6 (20 August 1917) - Mogilev Regional Museum.jpg',
		'official_exempt': True,
		'official_tag': 'PD-BY-exempt',
		'author_wikitext': 'Statistical Department of the Mogilev Governorate Zemstvo',
		'date_wikitext': '1917-08-20',
		'description_en': 'Official statistical bulletin No. 6 of the Mogilev Governorate Zemstvo "Outlook for Spring Grain Crops in Mogilev Governorate as of 20 August 1917". Collection of the Mogilev Regional Museum of Local Lore.',
		'description_be': 'Афіцыйны статыстычны бюлетэнь № 6 Магілёўскага губернскага земства «Віды на ўраджай яравых хлябоў у Магілёўскай губерні на 20 жніўня 1917 года». Зборы Магілёўскага абласнога краязнаўчага музея.',
		'description_ru': 'Официальный статистический бюллетень № 6 Могилёвского губернского земства «Виды на урожай яровыхъ хлѣбовъ въ Могилевской губерніи по свѣдѣніямъ на 20 августа 1917 года». Из собрания Могилёвского областного краеведческого музея.',
		'categories': ('Mahilioŭ Governorate', 'Mogilev'),
	},
	# --- Historic Russian, Polish & Soviet Periodicals & Brochures (14) ---
	{
		'slug': 'chasops-velikaja-vojina-v-obrazah-i-kartinah-vipusk-v',
		'filename': 'The Great War in Images and Pictures Issue V cover (Moscow, 1916) - Smarhon Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': 'Published by D. Ya. Makovsky / A. I. Mamontov Printing House (Moscow)',
		'date_wikitext': '1916',
		'description_en': 'Illustrated cover of the World War I Moscow periodical "The Great War in Images and Pictures" Issue V (1916). Collection of the Smarhon Historical and Local Lore Museum.',
		'description_be': 'Ілюстраваная вокладка часопіса «Великая война въ образахъ и картинахъ», выпуск V (Масква, 1916). Зборы Смаргонскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Иллюстрированная обложка издания «Великая война въ образахъ и картинахъ», выпуск V (Москва, 1916). Из собрания Сморгонского историко-краеведческого музея.',
		'categories': ('Magazines of Russia', 'Russia in World War I'),
	},
	{
		'slug': 'chasops-velikaja-vojina-v-obrazah-i-kartinah-vipusk-xii',
		'filename': 'The Great War in Images and Pictures Issue XII cover (Moscow, 1916) - Smarhon Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': 'Published by D. Ya. Makovsky / A. I. Mamontov Printing House (Moscow)',
		'date_wikitext': '1916',
		'description_en': 'Illustrated cover of the World War I Moscow periodical "The Great War in Images and Pictures" Issue XII (1916). Collection of the Smarhon Historical and Local Lore Museum.',
		'description_be': 'Ілюстраваная вокладка часопіса «Великая война въ образахъ и картинахъ», выпуск XII (Масква, 1916). Зборы Смаргонскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Иллюстрированная обложка издания «Великая война въ образахъ и картинахъ», выпуск XII (Москва, 1916). Из собрания Сморгонского историко-краеведческого музея.',
		'categories': ('Magazines of Russia', 'Russia in World War I'),
	},
	{
		'slug': 'pamjatka',
		'filename': 'Imperial Russian WWI Empress Alexandra Feodorovna souvenir booklet cover (1916) - Smarhon Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1916',
		'description_en': 'Ornate 1916 Russian Imperial souvenir booklet cover bearing the double-headed eagle and inscription "From Her Imperial Majesty Empress Alexandra Feodorovna" distributed to frontline soldiers during World War I. Collection of the Smarhon Historical and Local Lore Museum.',
		'description_be': 'Вокладка франтавой памяткі 1916 года «Ад Яе Імператарскай Вялікасці Гаспадарыні Імператрыцы Аляксандры Фёдараўны». Зборы Смаргонскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Обложка фронтовой памятки 1916 года «Отъ Ея Императорскаго Величества Государыни Императрицы Александры Ѳеодоровны». Из собрания Сморгонского историко-краеведческого музея.',
		'categories': ('Russia in World War I',),
	},
	{
		'slug': 'prospekt-reklamniji-nastojazchja-shvejinija-mashini-zinger',
		'filename': 'Singer Sewing Machines Russian Empire color advertising leaflet (1910-1917) - Baranavichy Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': 'Singer Manufacturing Company (Kompaniya Zinger)',
		'date_wikitext': '{{other date|between|1910|1917}}',
		'description_en': 'Pre-revolutionary Russian color advertising prospectus "Genuine Singer Sewing Machines — Kompaniya Zinger" (1910–1917). Collection of the Baranavichy Museum of Local Lore.',
		'description_be': 'Дарэвалюцыйны каляровы рэкламны праспект «Сапраўдныя швейныя машыны Зінгер» (1910–1917). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Дореволюционный цветной рекламный проспект «Настоящія швейныя машины Зингеръ» (1910–1917). Из собрания Барановичского краеведческого музея.',
		'categories': ('Singer Corporation',),
	},
	{
		'slug': 'chasops-golos-minuvshago-3',
		'filename': 'Golos Minuvshego historical journal No. 1 front cover (January 1913) - Maksim Bahdanovich Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': 'Published in Moscow (1913)',
		'date_wikitext': '1913-01',
		'description_en': 'Front cover of the inaugural issue of Russian historical and literary monthly "Golos Minuvshego" No. 1 (January 1913). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Вокладка першага нумара гісторыка-літаратурнага часопіса «Голосъ минувшаго» (студзень 1913). Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Обложка первого номера историко-литературного журнала «Голосъ минувшаго» (январь 1913). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Magazines of Russia',),
	},
	{
		'slug': 'zhurnal-ves-mir',
		'filename': 'Ves Mir illustrated weekly magazine No. 34 cover (August 1913) - Kruhlaye Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': 'Published in Saint Petersburg (1913)',
		'date_wikitext': '1913-08',
		'description_en': 'Front cover of the illustrated Russian weekly magazine "Ves Mir" No. 34 (August 1913). Collection of the Kruhlaye District Historical and Local Lore Museum.',
		'description_be': 'Вокладка ілюстраванага тыднёвіка «Весь миръ» № 34 (жнівень 1913). Зборы Круглянскага раённага гісторыка-краязнаўчага музея.',
		'description_ru': 'Обложка иллюстрированного еженедельника «Весь миръ» № 34 (август 1913). Из собрания Круглянского районного историко-краеведческого музея.',
		'categories': ('Magazines of Russia',),
	},
	{
		'slug': 'zhurnal-golos-tcerkvi',
		'filename': 'Golos Tserkvi Orthodox monthly journal No. 6 cover (June 1914) - Klichau Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': 'Published by Chudov Monastery (Moscow, 1914)',
		'date_wikitext': '1914-06',
		'description_en': 'Front cover of the Russian Orthodox journal "Golos Tserkvi" No. 6 (June 1914), published by Chudov Monastery in Moscow. Collection of the Klichau Museum of Local Lore.',
		'description_be': 'Вокладка часопіса «Голосъ церкви» № 6 (чэрвень 1914). Зборы Клічаўскага краязнаўчага музея.',
		'description_ru': 'Обложка журнала «Голосъ церкви» № 6 (июнь 1914, издание Чудова монастыря). Из собрания Кличевского краеведческого музея.',
		'categories': ('Magazines of Russia',),
	},
	{
		'slug': 'zhurnal-zemledlcheskaia-gazeta',
		'filename': 'Zemledelcheskaya Gazeta Russian agricultural weekly No. 34 cover (20 August 1916) - Dzyarzhynsk Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': 'Ministry of Agriculture (Petrograd, 1916)',
		'date_wikitext': '1916-08-20',
		'description_en': 'Front cover of "Zemledelcheskaya Gazeta" No. 34 (20 August 1916), Russian agricultural weekly. Collection of the Dzyarzhynsk District Museum of History and Local Lore.',
		'description_be': 'Вокладка часопіса «Земледѣльческая газета» № 34 ад 20 жніўня 1916 года. Зборы Дзяржынскага раённага гісторыка-краязнаўчага музея.',
		'description_ru': 'Обложка журнала «Земледѣльческая газета» № 34 от 20 августа 1916 года. Из собрания Дзержинского районного историко-краеведческого музея.',
		'categories': ('Magazines of Russia', 'Newspapers of Russia'),
	},
	{
		'slug': 'chasops-tygodnik-ilustrowany',
		'filename': 'Tygodnik Illustrowany Polish weekly magazine cover (11 April 1925) - Maksim Bahdanovich Museum.jpg',
		'anon_country': 'EU',
		'author_wikitext': 'Published by Gebethner i Wolff (Warsaw, 1925)',
		'date_wikitext': '1925-04-11',
		'description_en': 'Front cover of the Warsaw cultural weekly "Tygodnik Illustrowany" dated 11 April 1925. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Вокладка варшаўскага тыднёвіка «Tygodnik Illustrowany» ад 11 красавіка 1925 года. Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Обложка варшавского еженедельника «Tygodnik Illustrowany» от 11 апреля 1925 года. Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Tygodnik Illustrowany',),
	},
	{
		'slug': 'zhurnal-ogonek-1',
		'filename': 'Ogoniok Soviet illustrated weekly magazine cover (1927) - Dzyarzhynsk Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': 'Published in Moscow (1927)',
		'date_wikitext': '1927',
		'description_en': 'Front cover of the Soviet illustrated weekly magazine "Ogoniok" (1927). Collection of the Dzyarzhynsk District Museum of History and Local Lore.',
		'description_be': 'Вокладка ілюстраванага часопіса «Огонёк» (1927). Зборы Дзяржынскага раённага гісторыка-краязнаўчага музея.',
		'description_ru': 'Обложка иллюстрированного еженедельника «Огонёк» (1927). Из собрания Дзержинского районного историко-краеведческого музея.',
		'categories': ('Ogoniok', 'Magazines of Russia'),
	},
	{
		'slug': 'zhurnal-torfianoe-delo-1',
		'filename': 'Torfyanoye Delo Soviet Peat Institute journal No. 9 cover (Moscow, 1928) - Dzyarzhynsk Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': 'Scientific Research Institute of Peat (Moscow, 1928)',
		'date_wikitext': '1928',
		'description_en': 'Front cover of the Soviet technical journal "Torfyanoye Delo" No. 9 (Moscow, 1928), published by the Scientific Research Institute of Peat. Collection of the Dzyarzhynsk District Museum of History and Local Lore.',
		'description_be': 'Вокладка тэхнічнага часопіса «Торфяное дело» № 9 (Масква, 1928). Зборы Дзяржынскага раённага гісторыка-краязнаўчага музея.',
		'description_ru': 'Обложка научно-технического журнала «Торфяное дело» № 9 (Москва, 1928). Из собрания Дзержинского районного историко-краеведческого музея.',
		'categories': ('Magazines of Russia',),
	},
	{
		'slug': 'zhurnal-partii-b',
		'filename': 'Izvestiya Central Committee of the AUCP(b) journal No. 7(266) cover (20 March 1929) - Dzyarzhynsk Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': 'Central Committee of the All-Union Communist Party (Bolsheviks), Moscow',
		'date_wikitext': '1929-03-20',
		'description_en': 'Front cover of "Izvestiya Tsentralnogo Komiteta VKP(b)" No. 7 (266), 20 March 1929 (Moscow). Collection of the Dzyarzhynsk District Museum of History and Local Lore.',
		'description_be': 'Вокладка часопіса «Известия ЦК ВКП(б)» № 7 (266) ад 20 сакавіка 1929 года (Масква). Зборы Дзяржынскага раённага гісторыка-краязнаўчага музея.',
		'description_ru': 'Обложка журнала «Известия ЦК ВКП(б)» № 7 (266) от 20 марта 1929 года (Москва). Из собрания Дзержинского районного историко-краеведческого музея.',
		'categories': ('Magazines of Russia',),
	},
]


def main() -> None:
	'''Dry-run verify or upload all 48 Batch 30 press, journal, brochure, and postcard files.'''
	dry_run = '--dry-run' in sys.argv
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		commons_site.login()

	base_dir = Path('downloads/batch30_press')
	receipts_path = Path('batch30_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists() and not dry_run:
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_slugs = {r['slug'] for r in receipts if r.get('status') in ('uploaded', 'duplicate_sha1')}

	all_cats = sorted({f'Category:{c}' for spec in ITEMS for c in spec['categories']})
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
		raise RuntimeError(f'Invalid categories in Batch 30: {bad_cats}')

	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for idx, spec in enumerate(ITEMS, start=1):
		slug = spec['slug']
		fname = spec['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate filename in Batch 30: {fname}')
		seen_filenames.add(fname)

		if not dry_run and slug in done_slugs:
			print(f'[{idx}/{total}] Already done: {slug}', flush=True)
			continue

		raw = json.loads((base_dir / f'{slug}.json').read_text(encoding='utf-8'))
		if spec.get('inject_author'):
			raw = dict(raw)
			raw['Authors'] = [spec['inject_author']]
		rec = parse_exhibit_json(raw)
		local_img = base_dir / (spec.get('local_img') or f'{slug}.jpg')
		img_bytes = local_img.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()

		decision = evaluate_rights(
			rec,
			visual_2d_verified=True,
			author_death_years=DEATH_YEARS,
			allow_anonymous_override=bool(spec.get('allow_anon', False)),
			is_belarus_official_exempt=bool(spec.get('official_exempt', False)),
			official_exempt_tag=str(spec.get('official_tag', 'PD-BY-exempt')),
			anonymous_published_country=str(spec.get('anon_country', '')),
			current_year=2026,
		)
		if not decision.eligible:
			raise RuntimeError(f'Legal check failed for {slug}: {decision.reason}')

		wikitext = build_commons_wikitext(
			rec,
			decision,
			description_en=spec['description_en'],
			description_be=spec['description_be'],
			description_ru=spec['description_ru'],
			author_wikitext=spec['author_wikitext'],
			date_wikitext=spec['date_wikitext'],
			categories=spec['categories'],
			image_url=spec.get('image_url') or rec.image_urls[0],
			use_artwork_template=False,
		)

		if dry_run:
			print(f'[{idx}/{total}] DRY-RUN OK: {fname} | {decision.license_wikitext.splitlines()[0]}', flush=True)
			continue

		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{idx}/{total}] SKIP dup SHA-1 {slug}: {dups}', flush=True)
			receipts.append({'slug': slug, 'status': 'duplicate_sha1', 'existing': dups, 'sha1': sha1_hex})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding='utf-8')
			continue

		summary = f'Upload public domain pre-1931 historical press/postcard from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
		result = upload_to_commons(
			local_path=local_img,
			target_filename=fname,
			wikitext=wikitext,
			summary=summary,
		)
		if result['sha1'].lower() != sha1_hex.lower() or result['size'] != len(img_bytes):
			raise RuntimeError(f'Post-upload verification mismatch for {slug}: {result}')

		receipts.append({
			'slug': slug,
			'status': 'uploaded',
			'commons_title': result['title'],
			'commons_url': result['url'],
			'sha1': sha1_hex,
			'bytes': len(img_bytes),
			'license': decision.license_wikitext,
			'source_url': rec.detail_url,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{idx}/{total}] UPLOADED {result["title"]}', flush=True)
		time.sleep(0.5)

	if dry_run:
		print(f'BATCH 30 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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

	print(f'BATCH 30 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)
	if bad or redlinks:
		raise SystemExit(1)


if __name__ == '__main__':
	main()
