'''Upload Batch 36: 64 visually verified 1931-1946 URAA-safe treasures, official Belarus/USSR/USGov banknotes, and pre-1931 official documents.

Combines:
- 8 URAA-safe 1931-1946 Belarusian wartime and interwar artifacts (d. <= 1945 or
  official BSSR edict): Andrey Kizhevatov 1940 Brest Fortress border-violation map,
  Konstantin Zaslonov 1941-1942 farewell letters, 1944 BSSR Council of People's
  Commissars appeal leaflet, Anton Luckievic 1932 Yanka Kupala monograph, Yanka
  Kupala 1944 wartime edition, Otton Hedemann 1935 Hlybokaye monograph, and Henryk
  Poddebski 1931 Lake Svitiaz photographic postcard
- 41 official post-1930 and pre-1931 banknotes and state loan bonds under
  Commons:Currency exemptions (`PD-BY-exempt`, `PD-RU-exempt`, `PD-UAGov-Money`,
  `PD-USGov`, `PD-Poland-exempt`): 1992-1999 Republic of Belarus banknotes (50r,
  500r, 1000r Pahonia; 5000r, 20000r, 500000r, 1000000r), 1931 BSSR Belarusian-
  language literacy bond, 1958 BSSR lottery ticket, 1937-1991 USSR banknotes
  (including 1700px 1938 3r/5r notes) and 1940-1982 state bonds (incl. 1944 WWII
  Tank War Loan), 1993 Russian Federation banknotes, 1944 Allied Military Currency
  (1/20/100 Mark), 1942 Ukraine 5 Karbowanez, 1929 Bank Polski 10 zlotys, and 1917
  Odessa City 10 rubles
- 15 pre-1931 official documents, including the 1929 Founding Charter of the Slonim
  Regional Museum (with painted Slonim coat of arms), 1930 Baranavichy street
  directory, 1919 Red Army 17th Division certificate, 1911-1916 Imperial Peasant
  Land Bank & Savings Bank documents, and 1907-1924 school/court certificates

Every item was visually verified as a flat 2D scan on contact sheets, SHA-1
deduplicated against Wikimedia Commons, and passed rights.evaluate_rights().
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
	'Кіжаватаў Андрэй Мітрафанавіч': 1941,
	'Заслонаў Канстанцін Сяргеевіч': 1942,
	'Навіна Антон': 1942,
	'Янка Купала': 1942,
	'Отан Гедэман': 1937,
	'Паддэнбскі Г.': 1945,
}


ITEMS: list[dict[str, Any]] = [
	# --- 1. 1931-1946 URAA-Safe Belarusian Wartime & Interwar Treasures (8) ---
	{
		'slug': 'karta-shema-shema-narushenija-granici-sssr-26-viii-40',
		'filename': 'Andrey Kizhevatov - Hand-drawn USSR border violation map at Brest Fortress 9th Outpost (26 August 1940) - Brest Fortress Memorial.jpg',
		'author_wikitext': 'Andrey Mitrofanovich Kizhevatov (1907–1941)',
		'date_wikitext': '1940-08-26',
		'description_en': 'Hand-drawn 26 August 1940 border-violation sketch map ("Схема нарушения границы СССР 26-VIII-40") signed by Lieutenant Andrey Kizhevatov (1907–1941), commander of the 9th Border Outpost and Hero of the Soviet Union who fell defending Brest Fortress in June 1941. Collection of the Brest Hero-Fortress Memorial Complex.',
		'description_be': 'Рукапісная карта-схема парушэння мяжы СССР 26 жніўня 1940 года, складзеная лейтэнантам Андрэем Кіжаватавым (1907–1941), Героем Савецкага Саюза, абаронцам Брэсцкай крэпасці. Зборы Мемарыяльнага комплексу «Брэсцкая крэпасць-герой».',
		'description_ru': 'Рукописная карта-схема нарушения границы СССР 26 августа 1940 года, составленная лейтенантом Андреем Кижеватовым (1907–1941), Героем Советского Союза, защитником Брестской крепости. Из собрания Мемориального комплекса «Брестская крепость-герой».',
		'categories': ('Andrey Kizhevatov', 'Brest Fortress', 'Belarus in World War II'),
	},
	{
		'slug': 'null-1-2-23',
		'filename': 'Konstantin Zaslonov - Wartime handwritten letter to his wife and daughters (1941) - Orsha Museum.jpg',
		'author_wikitext': 'Konstantin Sergeyevich Zaslonov (1910–1942)',
		'date_wikitext': '1941',
		'description_en': '1941 wartime autograph note by Hero of the Soviet Union and Belarusian partisan commander Konstantin Zaslonov (1910–1942) addressed to his wife R. A. Zaslonova and daughters ("Поцелуй моих девочек, пусть они знают, что их папа ушёл громить врага..."). Collection of the Orsha Museum Complex of History and Culture.',
		'description_be': 'Рукапісная запіска 1941 года партызанскага камандзіра, Героя Савецкага Саюза Канстанціна Заслонава (1910–1942) жонцы і дочкам. Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Рукописная записка 1941 года партизанского командира, Героя Советского Союза Константина Заслонова (1910–1942) жене и дочерям. Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Konstantin Zaslonov', 'Belarus in World War II'),
	},
	{
		'slug': 'k-zhene-zaslonovoji-r-a',
		'filename': 'Konstantin Zaslonov - Wartime handwritten letter to his wife R. A. Zaslonova (1942) - Orsha Museum.jpg',
		'author_wikitext': 'Konstantin Sergeyevich Zaslonov (1910–1942)',
		'date_wikitext': '1942',
		'description_en': '1942 wartime autograph letter written by Belarusian partisan commander Konstantin Zaslonov (1910–1942) to his wife R. A. Zaslonova shortly before his death in battle. Collection of the Orsha Museum Complex of History and Culture.',
		'description_be': 'Франтавы ліст 1942 года Канстанціна Заслонава (1910–1942) да жонкі Р. А. Заслонавай. Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Фронтовое письмо 1942 года Константина Заслонова (1910–1942) к жене Р. А. Заслоновой. Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Konstantin Zaslonov', 'Belarus in World War II'),
	},
	{
		'slug': 'lstoka-zvarot-k-naselnctvu-chasova-akupravanih-njameckm-zahopnkam-raena-soveckaji-belarus',
		'filename': 'Official BSSR Supreme Soviet and Council of Peoples Commissars wartime appeal leaflet to occupied Belarus (1944) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Council of People\'s Commissars of the Byelorussian SSR and Presidium of the Supreme Soviet of the BSSR',
		'date_wikitext': '1944',
		'description_en': 'Official 1944 wartime Belarusian-language appeal leaflet ("Зварот к насельніцтву часова акупіраваных нямецкімі захопнікамі раёнаў Савецкай Беларусі") issued by the Council of People\'s Commissars and Supreme Soviet Presidium of the Byelorussian SSR. Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Афіцыйная лістоўка 1944 года Саўнаркома БССР і Прэзідыума Вярхоўнага Савета БССР «Зварот к насельніцтву часова акупіраваных раёнаў Савецкай Беларусі». Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Официальная листовка 1944 года Совнаркома БССР и Президиума Верховного Совета БССР «Обращение к населению временно оккупированных районов Советской Беларуси». Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarus in World War II', 'Byelorussian Soviet Socialist Republic', '1944 in Belarus'),
		'official_exempt': True,
		'official_tag': 'PD-BY-exempt',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'knga-janka-kupala-jak-prarok-adradzhennja-2',
		'filename': 'Anton Luckievic (Anton Navina) - Janka Kupala jak prarok adradzennia cover (Wilno, 1932) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Anton Łuckievič / Anton Navina (1884–1942)',
		'date_wikitext': '1932',
		'description_en': 'Front cover of "Yanka Kupala as a Prophet of Revival" ("Янка Купала як прарок адраджэньня", Vilna, 1932) by Belarusian statesman and literary critic Anton Łuckievič (under the pen name Anton Navina, 1884–1942). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Вокладка кнігі Антона Луцкевіча (Ант. Навіны, 1884–1942) «Янка Купала як прарок адраджэньня» (Вільня, 1932). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Обложка книги Антона Луцкевича (Ант. Навины, 1884–1942) «Янка Купала как пророк возрождения» (Вильно, 1932). Из собрания Музея Максима Богдановича.',
		'categories': ('Anton Luckievič', 'Yanka Kupala', 'Belarusian-language books', '1932 books'),
	},
	{
		'slug': 'knga-vibranija-tvori-36',
		'filename': 'Yanka Kupala - Vybranyja tvory wartime edition cover (1944) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Yanka Kupala (1882–1942)',
		'date_wikitext': '1944',
		'description_en': 'Front cover of the 1944 wartime BSSR State Publishing House edition of Yanka Kupala\'s (1882–1942) Selected Works ("Выбраныя творы"). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Вокладка выдання 1944 года «Выбраных твораў» Янкі Купалы (Дзяржаўнае выдавецтва БССР). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Обложка издания 1944 года «Избранных произведений» Янки Купалы (Госиздат БССР). Из собрания Музея Максима Богдановича.',
		'categories': ('Yanka Kupala', 'Belarusian-language books', '1944 books'),
	},
	{
		'slug': 'kniga-glybokae',
		'filename': 'Otton Hedemann - Glebokie historical monograph open spread with monastery views (Wilno, 1935) - Hlybokaye Museum.jpg',
		'author_wikitext': 'Otton Hedemann (1887–1937)',
		'date_wikitext': '1935',
		'description_en': 'High-resolution open spread of historian Otton Hedemann\'s (1887–1937) historical monograph "Głębokie" (Vilna, 1935) depicting historical architectural views of Hlybokaye in Belarus. Collection of the Hlybokaye Historical and Ethnographic Museum.',
		'description_be': 'Разгортка гістарычнай манаграфіі Отана Гедэмана (1887–1937) «Głębokie» (Вільня, 1935) з архітэктурнымі відамі Глыбокага. Зборы Глыбоцкага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Разворот исторической монографии Оттона Гедемана (1887–1937) «Głębokie» (Вильно, 1935) с видами Глубокого. Из собрания Глубокского историко-этнографического музея.',
		'categories': ('Hlybokaje', '1935 books'),
	},
	{
		'slug': 'pashtoka-switez-2',
		'filename': 'Henryk Poddebski - Lake Svitiaz photographic postcard (1931) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Henryk Poddębski (1890–1945)',
		'date_wikitext': '1931',
		'description_en': '1931 photographic postcard of Lake Svitiaz ("Świteź", Belarus) by Polish landscape photographer Henryk Poddębski (1890–1945). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Фотапаштоўка возера Свіцязь (1931) польскага фотамастака Генрыка Паддэнбскага (1890–1945). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Фотооткрытка озера Свитязь (1931) польского фотохудожника Генрика Поддембского (1890–1945). Из собрания Музея Максима Богдановича.',
		'categories': ('Henryk Poddębski', 'Historical images of Śviciaź Lake', 'Postcards of Belarus'),
	},
	# --- 2. Official Belarus & BSSR Banknotes, Bonds & Lottery Ticket (10) ---
	{
		'slug': 'obligatciia-zaima-za-sploshnuiu-pismennost-bssr',
		'filename': 'BSSR Belarusian-language state loan bond For Universal Literacy (1931) - Cherven Museum.jpg',
		'author_wikitext': 'Government of the Byelorussian SSR',
		'date_wikitext': '1931',
		'description_en': '1931 Belarusian-language Byelorussian SSR state bond "For Universal Literacy of the BSSR" ("Аблігацыя пазыкі «За суцэльную пісьменнасць БССР»"). Collection of the Cherven District Local History Museum.',
		'description_be': 'Беларускамоўная аблігацыя пазыкі «За суцэльную пісьменнасць БССР» (1931). Зборы Чэрвеньскага раённага краязнаўчага музея.',
		'description_ru': 'Белорусскоязычная облигация займа «За сплошную грамотность БССР» (1931). Из собрания Червенского районного краеведческого музея.',
		'categories': ('Byelorussian Soviet Socialist Republic', 'Bonds of the Soviet Union'),
		'official_exempt': True,
		'official_tag': 'PD-BY-exempt',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'bilet-loterejiniji',
		'filename': 'BSSR Ministry of Finance bilingual 5 rubles cash-and-prize lottery ticket (1958) - Hantsavichy Museum.jpg',
		'author_wikitext': 'Ministry of Finance of the Byelorussian SSR',
		'date_wikitext': '1958',
		'description_en': '1958 bilingual Belarusian–Russian 5-ruble state cash-and-prize lottery ticket issued by the Ministry of Finance of the Byelorussian SSR. Collection of the Hantsavichy District Local History Museum.',
		'description_be': 'Двухмоўны латарэйны білет Міністэрства фінансаў БССР наміналам 5 рублёў (1958). Зборы Ганцавіцкага раённага краязнаўчага музея.',
		'description_ru': 'Двуязычный лотерейный билет Министерства финансов БССР номиналом 5 рублей (1958). Из собрания Ганцевичского районного краеведческого музея.',
		'categories': ('Byelorussian Soviet Socialist Republic',),
		'official_exempt': True,
		'official_tag': 'PD-BY-exempt',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'bilet-raschetnyi-piatcdzesiat-rubleu',
		'filename': 'Republic of Belarus 50 rubles banknote 1992 issue reverse with Pahonia - Orsha Museum.jpg',
		'author_wikitext': 'National Bank of the Republic of Belarus',
		'date_wikitext': '1992',
		'description_en': 'Reverse of the 1992 Republic of Belarus 50-ruble banknote ("Разліковы білет Нацыянальнага банка Беларусі, 50 рублёў") bearing the Pahonia state coat of arms. Collection of the Orsha Museum Complex of History and Culture.',
		'description_be': 'Адваротны бок банкноты Нацыянальнага банка Беларусі наміналам 50 рублёў (1992) з гербам Пагоня. Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Оборотная сторона расчётного билета Национального банка Беларуси номиналом 50 рублей (1992) с гербом Погоня. Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Banknotes of Belarus', 'Pahonia'),
		'official_exempt': True,
		'official_tag': 'PD-BY-exempt',
		'official_type': 'banknotes',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'bilet-raschetnyi-piatcsot-rubleu',
		'filename': 'Republic of Belarus 500 rubles banknote 1992 issue reverse with Pahonia - Orsha Museum.jpg',
		'author_wikitext': 'National Bank of the Republic of Belarus',
		'date_wikitext': '1992',
		'description_en': 'Reverse of the 1992 Republic of Belarus 500-ruble banknote bearing the Pahonia state coat of arms. Collection of the Orsha Museum Complex of History and Culture.',
		'description_be': 'Адваротны бок банкноты Нацыянальнага банка Беларусі наміналам 500 рублёў (1992) з гербам Пагоня. Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Оборотная сторона расчётного билета Национального банка Беларуси номиналом 500 рублей (1992) с гербом Погоня. Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Banknotes of Belarus', 'Pahonia'),
		'official_exempt': True,
		'official_tag': 'PD-BY-exempt',
		'official_type': 'banknotes',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'null-1-1-5',
		'filename': 'Republic of Belarus 1000 rubles banknote 1992 issue reverse with Pahonia - Orsha Museum.jpg',
		'author_wikitext': 'National Bank of the Republic of Belarus',
		'date_wikitext': '1992',
		'description_en': 'Reverse of the 1992 Republic of Belarus 1,000-ruble banknote bearing the Pahonia state coat of arms. Collection of the Orsha Museum Complex of History and Culture.',
		'description_be': 'Адваротны бок банкноты Нацыянальнага банка Беларусі наміналам 1000 рублёў (1992) з гербам Пагоня. Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Оборотная сторона расчётного билета Национального банка Беларуси номиналом 1000 рублей (1992) с гербом Погоня. Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Banknotes of Belarus', 'Pahonia'),
		'official_exempt': True,
		'official_tag': 'PD-BY-exempt',
		'official_type': 'banknotes',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'bilet-raschetnyi-20-tysiach-rublei',
		'filename': 'Republic of Belarus 20000 rubles banknote 1994 issue reverse with Pahonia - Orsha Museum.jpg',
		'author_wikitext': 'National Bank of the Republic of Belarus',
		'date_wikitext': '1994',
		'description_en': 'Reverse of the 1994 Republic of Belarus 20,000-ruble banknote bearing the Pahonia coat of arms. Collection of the Orsha Museum Complex of History and Culture.',
		'description_be': 'Адваротны бок банкноты 20 000 рублёў Рэспублікі Беларусь (1994) з гербам Пагоня. Зборы Музейнага комплексу Аршаншчыны.',
		'description_ru': 'Оборотная сторона банкноты 20 000 рублей Республики Беларусь (1994) с гербом Погоня. Из собрания Музейного комплекса Оршанщины.',
		'categories': ('Banknotes of Belarus', 'Pahonia'),
		'official_exempt': True,
		'official_tag': 'PD-BY-exempt',
		'official_type': 'banknotes',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'bilet-raschetnyi-piat-tysiach-rublei',
		'filename': 'Republic of Belarus 5000 rubles banknote 1998 issue reverse - Orsha Museum.jpg',
		'author_wikitext': 'National Bank of the Republic of Belarus',
		'date_wikitext': '1998',
		'description_en': 'Reverse of the 1998 Republic of Belarus 5,000-ruble banknote. Collection of the Orsha Museum Complex of History and Culture.',
		'description_be': 'Адваротны бок банкноты 5 000 рублёў Рэспублікі Беларусь (1998). Зборы Музейнага комплексу Аршаншчыны.',
		'description_ru': 'Оборотная сторона банкноты 5 000 рублей Республики Беларусь (1998). Из собрания Музейного комплекса Оршанщины.',
		'categories': ('Banknotes of Belarus',),
		'official_exempt': True,
		'official_tag': 'PD-BY-exempt',
		'official_type': 'banknotes',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'bilet-raschetnyi-500-tysiach-rublei',
		'filename': 'Republic of Belarus 500000 rubles banknote 1998 issue reverse - Orsha Museum.jpg',
		'author_wikitext': 'National Bank of the Republic of Belarus',
		'date_wikitext': '1998',
		'description_en': 'Reverse of the 1998 Republic of Belarus 500,000-ruble banknote depicting the sculptural pediment of the Palace of Culture of Trade Unions in Minsk. Collection of the Orsha Museum Complex of History and Culture.',
		'description_be': 'Адваротны бок банкноты 500 000 рублёў Рэспублікі Беларусь (1998). Зборы Музейнага комплексу Аршаншчыны.',
		'description_ru': 'Оборотная сторона банкноты 500 000 рублей Республики Беларусь (1998). Из собрания Музейного комплекса Оршанщины.',
		'categories': ('Banknotes of Belarus',),
		'official_exempt': True,
		'official_tag': 'PD-BY-exempt',
		'official_type': 'banknotes',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'bilet-razlikovy-1-milen-rubleu',
		'filename': 'Republic of Belarus 1000000 rubles banknote 1999 issue obverse National Art Museum - Orsha Museum.jpg',
		'author_wikitext': 'National Bank of the Republic of Belarus',
		'date_wikitext': '1999',
		'description_en': 'Obverse of the 1999 Republic of Belarus 1,000,000-ruble banknote depicting the National Art Museum of the Republic of Belarus in Minsk. Collection of the Orsha Museum Complex of History and Culture.',
		'description_be': 'Аверс банкноты 1 000 000 рублёў Рэспублікі Беларусь (1999) з выявай Нацыянальнага мастацкага музея Беларусі. Зборы Музейнага комплексу Аршаншчыны.',
		'description_ru': 'Лицевая сторона банкноты 1 000 000 рублей Республики Беларусь (1999) с изображением Национального художественного музея Беларуси. Из собрания Музейного комплекса Оршанщины.',
		'categories': ('Banknotes of Belarus',),
		'official_exempt': True,
		'official_tag': 'PD-BY-exempt',
		'official_type': 'banknotes',
		'allow_post_cutoff': True,
	},
	# --- 3. Official USSR, Russian Federation, Allied Military, Ukraine, Poland & Odessa Currency (28) ---
	{
		'slug': 'bilet-gosudarstvennogo-banka-sssr-1-chervonec',
		'filename': 'USSR 1 chervonets State Bank banknote (1937) - Vaukavysk Museum.jpg',
		'author_wikitext': 'State Bank of the USSR (designed by Ivan Dubasov et al.)',
		'date_wikitext': '1937',
		'description_en': '1937 Soviet Union 1-chervonets State Bank banknote ("Один червонец"). Collection of the P. I. Bagration Vaukavysk Military Historical Museum.',
		'description_be': 'Банкнота Дзяржаўнага банка СССР наміналам 1 чырвонец (1937). Зборы Ваўкавыскага ваенна-гістарычнага музея.',
		'description_ru': 'Билет Государственного банка СССР номиналом 1 червонец (1937). Из собрания Волковысского военно-исторического музея.',
		'categories': ('Banknotes of the Soviet Union, 1937',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'official_type': 'banknotes',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'bilet-gosudarstvennogo-banka-sssr-tri-chervontca-1',
		'filename': 'USSR 3 chervontsa State Bank banknote (1937) - Lyuban Museum.jpg',
		'author_wikitext': 'State Bank of the USSR (designed by Ivan Dubasov)',
		'date_wikitext': '1937',
		'description_en': '1937 Soviet Union 3-chervontsa State Bank banknote ("Три червонца"). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Банкнота Дзяржаўнага банка СССР наміналам 3 чырвонцы (1937). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Билет Государственного банка СССР номиналом 3 червонца (1937). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of the Soviet Union, 1937',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'official_type': 'banknotes',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'bilet-gosudarstvennogo-banka-sssr-piat-chervontcev',
		'filename': 'USSR 5 chervontsev State Bank banknote (1937) - Lyuban Museum.jpg',
		'author_wikitext': 'State Bank of the USSR (designed by Ivan Dubasov)',
		'date_wikitext': '1937',
		'description_en': '1937 Soviet Union 5-chervontsev State Bank banknote ("Пять червонцев"). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Банкнота Дзяржаўнага банка СССР наміналам 5 чырвонцаў (1937). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Билет Государственного банка СССР номиналом 5 червонцев (1937). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of the Soviet Union, 1937',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'official_type': 'banknotes',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'bilet-gosudarstvennogo-banka-sssr-desiat-chervontcev',
		'filename': 'USSR 10 chervontsev State Bank banknote (1937) - Lyuban Museum.jpg',
		'author_wikitext': 'State Bank of the USSR (designed by Ivan Dubasov)',
		'date_wikitext': '1937',
		'description_en': '1937 Soviet Union 10-chervontsev State Bank banknote ("Десять червонцев"). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Банкнота Дзяржаўнага банка СССР наміналам 10 чырвонцаў (1937). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Билет Государственного банка СССР номиналом 10 червонцев (1937). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of the Soviet Union, 1937',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'official_type': 'banknotes',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'znak-denezhnyi-gosudarstvennyi-kaznacheiskii-bilet-sssr-1-odin-rubl',
		'filename': 'USSR 1 ruble State Treasury Note miner portrait (1938) - Klichau Museum.jpg',
		'author_wikitext': 'State Bank of the USSR',
		'date_wikitext': '1938',
		'description_en': 'High-resolution 1938 Soviet Union 1-ruble State Treasury Note depicting a coal miner. Collection of the Klichau Local History Museum.',
		'description_be': 'Дзяржаўны казначэйскі білет СССР наміналам 1 рубель (1938). Зборы Клічаўскага краязнаўчага музея.',
		'description_ru': 'Государственный казначейский билет СССР номиналом 1 рубль (1938). Из собрания Кличевского краеведческого музея.',
		'categories': ('Banknotes of the Soviet Union, 1938',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'official_type': 'banknotes',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'kupiura-nominalom-3-rublia',
		'filename': 'USSR 3 rubles State Treasury Note Red Army soldiers (1938) - Gomel Museum of Military Glory.jpg',
		'author_wikitext': 'State Bank of the USSR',
		'date_wikitext': '1938',
		'description_en': 'High-resolution (1700x894) 1938 Soviet Union 3-ruble State Treasury Note depicting two Red Army soldiers. Collection of the Gomel Regional Museum of Military Glory.',
		'description_be': 'Дзяржаўны казначэйскі білет СССР наміналам 3 рублі (1938). Зборы Гомельскага абласнога музея ваеннай славы.',
		'description_ru': 'Государственный казначейский билет СССР номиналом 3 рубля (1938). Из собрания Гомельского областного музея военной славы.',
		'categories': ('Banknotes of the Soviet Union, 1938',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'official_type': 'banknotes',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'kupiura-nominalom-5-rublei',
		'filename': 'USSR 5 rubles State Treasury Note pilot portrait (1938) - Gomel Museum of Military Glory.jpg',
		'author_wikitext': 'State Bank of the USSR',
		'date_wikitext': '1938',
		'description_en': 'High-resolution (1700x843) 1938 Soviet Union 5-ruble State Treasury Note depicting a Soviet aviator and aircraft. Collection of the Gomel Regional Museum of Military Glory.',
		'description_be': 'Дзяржаўны казначэйскі білет СССР наміналам 5 рублёў (1938). Зборы Гомельскага абласнога музея ваеннай славы.',
		'description_ru': 'Государственный казначейский билет СССР номиналом 5 рублей (1938). Из собрания Гомельского областного музея военной славы.',
		'categories': ('Banknotes of the Soviet Union, 1938',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'official_type': 'banknotes',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'bilet-gosudarstvennogo-banka-sssr-desiat-rublei',
		'filename': 'USSR 10 rubles State Bank banknote (1947) - Orsha Museum.jpg',
		'author_wikitext': 'State Bank of the USSR',
		'date_wikitext': '1947',
		'description_en': '1947 Soviet Union 10-ruble monetary reform banknote. Collection of the Orsha Museum Complex of History and Culture.',
		'description_be': 'Банкнота Дзяржаўнага банка СССР наміналам 10 рублёў (1947). Зборы Музейнага комплексу Аршаншчыны.',
		'description_ru': 'Билет Государственного банка СССР номиналом 10 рублей (1947). Из собрания Музейного комплекса Оршанщины.',
		'categories': ('Banknotes of the Soviet Union, 1947',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'official_type': 'banknotes',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'bilet-gosudarstvennogo-banka-sssr-sto-rublei',
		'filename': 'USSR 100 rubles State Bank banknote (1947) - Orsha Museum.jpg',
		'author_wikitext': 'State Bank of the USSR',
		'date_wikitext': '1947',
		'description_en': '1947 Soviet Union 100-ruble monetary reform banknote. Collection of the Orsha Museum Complex of History and Culture.',
		'description_be': 'Банкнота Дзяржаўнага банка СССР наміналам 100 рублёў (1947). Зборы Музейнага комплексу Аршаншчыны.',
		'description_ru': 'Билет Государственного банка СССР номиналом 100 рублей (1947). Из собрания Музейного комплекса Оршанщины.',
		'categories': ('Banknotes of the Soviet Union, 1947',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'official_type': 'banknotes',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'bilet-gosudarstvennogo-banka-tri-rubl',
		'filename': 'USSR 3 rubles banknote 1961 issue reverse - Orsha Museum.jpg',
		'author_wikitext': 'State Bank of the USSR',
		'date_wikitext': '1961',
		'description_en': 'Reverse of the 1961 Soviet Union 3-ruble banknote. Collection of the Orsha Museum Complex of History and Culture.',
		'description_be': 'Адваротны бок банкноты СССР наміналам 3 рублі (1961). Зборы Музейнага комплексу Аршаншчыны.',
		'description_ru': 'Оборотная сторона банкноты СССР номиналом 3 рубля (1961). Из собрания Музейного комплекса Оршанщины.',
		'categories': ('Banknotes of the Soviet Union, 1961',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'official_type': 'banknotes',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'bilet-gosudarstvennogo-banka-piatdesiat-riblei',
		'filename': 'USSR 50 rubles banknote 1961 issue reverse - Orsha Museum.jpg',
		'author_wikitext': 'State Bank of the USSR',
		'date_wikitext': '1961',
		'description_en': 'Reverse of the 1961 Soviet Union 50-ruble banknote depicting the Kremlin Senate. Collection of the Orsha Museum Complex of History and Culture.',
		'description_be': 'Адваротны бок банкноты СССР наміналам 50 рублёў (1961). Зборы Музейнага комплексу Аршаншчыны.',
		'description_ru': 'Оборотная сторона банкноты СССР номиналом 50 рублей (1961). Из собрания Музейного комплекса Оршанщины.',
		'categories': ('Banknotes of the Soviet Union, 1961',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'official_type': 'banknotes',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'bilet-gosudarstvennogo-banka-odin-rubl',
		'filename': 'USSR 1 ruble banknote 1991 issue reverse - Orsha Museum.jpg',
		'author_wikitext': 'State Bank of the USSR',
		'date_wikitext': '1991',
		'description_en': 'Reverse of the 1991 Soviet Union 1-ruble State Treasury Note. Collection of the Orsha Museum Complex of History and Culture.',
		'description_be': 'Адваротны бок банкноты СССР наміналам 1 рубель (1991). Зборы Музейнага комплексу Аршаншчыны.',
		'description_ru': 'Оборотная сторона банкноты СССР номиналом 1 рубль (1991). Из собрания Музейного комплекса Оршанщины.',
		'categories': ('Banknotes of the Soviet Union, 1991',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'official_type': 'banknotes',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'bilet-gosudarstvennogo-banka-desiat-rublei',
		'filename': 'USSR 10 rubles banknote 1991 issue reverse - Orsha Museum.jpg',
		'author_wikitext': 'State Bank of the USSR',
		'date_wikitext': '1991',
		'description_en': 'Reverse of the 1991 Soviet Union 10-ruble State Bank banknote. Collection of the Orsha Museum Complex of History and Culture.',
		'description_be': 'Адваротны бок банкноты СССР наміналам 10 рублёў (1991). Зборы Музейнага комплексу Аршаншчыны.',
		'description_ru': 'Оборотная сторона банкноты СССР номиналом 10 рублей (1991). Из собрания Музейного комплекса Оршанщины.',
		'categories': ('Banknotes of the Soviet Union, 1991',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'official_type': 'banknotes',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'bilet-gosudarstvennogo-banka-piatdesiat-rublei-1',
		'filename': 'USSR 50 rubles banknote 1991 issue reverse - Orsha Museum.jpg',
		'author_wikitext': 'State Bank of the USSR',
		'date_wikitext': '1991',
		'description_en': 'Reverse of the 1991 Soviet Union 50-ruble banknote. Collection of the Orsha Museum Complex of History and Culture.',
		'description_be': 'Адваротны бок банкноты СССР наміналам 50 рублёў (1991). Зборы Музейнага комплексу Аршаншчыны.',
		'description_ru': 'Оборотная сторона банкноты СССР номиналом 50 рублей (1991). Из собрания Музейного комплекса Оршанщины.',
		'categories': ('Banknotes of the Soviet Union, 1991',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'official_type': 'banknotes',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'bilet-raschetnyi-100-rublei-1',
		'filename': 'USSR 100 rubles banknote 1991 issue reverse Vodovzvodnaya Tower - Orsha Museum.jpg',
		'author_wikitext': 'State Bank of the USSR',
		'date_wikitext': '1991',
		'description_en': 'Reverse of the 1991 Soviet Union 100-ruble banknote depicting the Vodovzvodnaya Tower of the Moscow Kremlin. Collection of the Orsha Museum Complex of History and Culture.',
		'description_be': 'Адваротны бок банкноты СССР наміналам 100 рублёў (1991). Зборы Музейнага комплексу Аршаншчыны.',
		'description_ru': 'Оборотная сторона банкноты СССР номиналом 100 рублей (1991). Из собрания Музейного комплекса Оршанщины.',
		'categories': ('Banknotes of the Soviet Union, 1991',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'official_type': 'banknotes',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'ablgacija-10-ruble',
		'filename': 'USSR Third Five-Year Plan 10 rubles state loan bond (1940) - Svislach Museum.jpg',
		'author_wikitext': 'People\'s Commissariat of Finance of the USSR',
		'date_wikitext': '1940',
		'description_en': '1940 Soviet Union 10-ruble State Loan Bond of the Third Five-Year Plan. Collection of the Svislach Historical and Local Lore Museum.',
		'description_be': 'Аблігацыя Дзяржаўнай пазыкі Трэцяй пяцігодкі СССР наміналам 10 рублёў (1940). Зборы Свіслацкага гісторыка-краязнаўчага музея.',
		'description_ru': 'Облигация Государственного займа Третьей пятилетки СССР номиналом 10 рублей (1940). Из собрания Свислочского историко-краеведческого музея.',
		'categories': ('Bonds of the Soviet Union',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'ablgacija-50-ruble',
		'filename': 'USSR Third Five-Year Plan 50 rubles state loan bond (1940) - Svislach Museum.jpg',
		'author_wikitext': 'People\'s Commissariat of Finance of the USSR',
		'date_wikitext': '1940',
		'description_en': '1940 Soviet Union 50-ruble State Loan Bond of the Third Five-Year Plan. Collection of the Svislach Historical and Local Lore Museum.',
		'description_be': 'Аблігацыя Дзяржаўнай пазыкі Трэцяй пяцігодкі СССР наміналам 50 рублёў (1940). Зборы Свіслацкага гісторыка-краязнаўчага музея.',
		'description_ru': 'Облигация Государственного займа Третьей пятилетки СССР номиналом 50 рублей (1940). Из собрания Свислочского историко-краеведческого музея.',
		'categories': ('Bonds of the Soviet Union',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'ablgacija-100-ruble',
		'filename': 'USSR Third State War Loan 100 rubles WWII tank attack bond (1944) - Svislach Museum.jpg',
		'author_wikitext': 'People\'s Commissariat of Finance of the USSR',
		'date_wikitext': '1944',
		'description_en': '1944 Soviet Union 100-ruble Third State War Loan Bond illustrating Red Army infantry and T-34 tanks advancing under a red banner. Collection of the Svislach Historical and Local Lore Museum.',
		'description_be': 'Аблігацыя Трэцяй Дзяржаўнай ваеннай пазыкі СССР наміналам 100 рублёў (1944). Зборы Свіслацкага гісторыка-краязнаўчага музея.',
		'description_ru': 'Облигация Третьего Государственного военного займа СССР номиналом 100 рублей (1944). Из собрания Свислочского историко-краеведческого музея.',
		'categories': ('Bonds of the Soviet Union',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'ablgacija-200-ruble',
		'filename': 'USSR Postwar Economic Reconstruction Loan 200 rubles state bond (1946) - Svislach Museum.jpg',
		'author_wikitext': 'Ministry of Finance of the USSR',
		'date_wikitext': '1946',
		'description_en': '1946 Soviet Union 200-ruble State Loan Bond for Reconstruction and Development of the National Economy. Collection of the Svislach Historical and Local Lore Museum.',
		'description_be': 'Аблігацыя Дзяржаўнай пазыкі аднаўлення і развіцця народнай гаспадаркі СССР наміналам 200 рублёў (1946). Зборы Свіслацкага музея.',
		'description_ru': 'Облигация Государственного займа восстановления и развития народного хозяйства СССР номиналом 200 рублей (1946). Из собрания Свислочского музея.',
		'categories': ('Bonds of the Soviet Union',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'obligacija-dvadcat-pjat-rubleji',
		'filename': 'USSR National Economy Development Loan 25 rubles state bond (1953) - Hantsavichy Museum.jpg',
		'author_wikitext': 'Ministry of Finance of the USSR',
		'date_wikitext': '1953',
		'description_en': '1953 Soviet Union 25-ruble State Loan Bond depicting hydroelectric power construction. Collection of the Hantsavichy District Local History Museum.',
		'description_be': 'Аблігацыя Дзяржаўнай пазыкі развіцця народнай гаспадаркі СССР наміналам 25 рублёў (1953). Зборы Ганцавіцкага музея.',
		'description_ru': 'Облигация Государственного займа развития народного хозяйства СССР номиналом 25 рублей (1953). Из собрания Ганцевичского музея.',
		'categories': ('Bonds of the Soviet Union',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'obligacija-dvadcat-pjat-rubleji-2',
		'filename': 'USSR National Economy Development Loan 25 rubles vertical state bond (1954) - Hantsavichy Museum.jpg',
		'author_wikitext': 'Ministry of Finance of the USSR',
		'date_wikitext': '1954',
		'description_en': '1954 Soviet Union 25-ruble vertical State Loan Bond. Collection of the Hantsavichy District Local History Museum.',
		'description_be': 'Аблігацыя Дзяржаўнай пазыкі СССР наміналам 25 рублёў (1954). Зборы Ганцавіцкага музея.',
		'description_ru': 'Облигация Государственного займа СССР номиналом 25 рублей (1954). Из собрания Ганцевичского музея.',
		'categories': ('Bonds of the Soviet Union',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'obligacija-desjat-rubleji-2',
		'filename': 'USSR National Economy Development Loan 10 rubles state bond (1955) - Hantsavichy Museum.jpg',
		'author_wikitext': 'Ministry of Finance of the USSR',
		'date_wikitext': '1955',
		'description_en': '1955 Soviet Union 10-ruble State Loan Bond. Collection of the Hantsavichy District Local History Museum.',
		'description_be': 'Аблігацыя Дзяржаўнай пазыкі СССР наміналам 10 рублёў (1955). Зборы Ганцавіцкага музея.',
		'description_ru': 'Облигация Государственного займа СССР номиналом 10 рублей (1955). Из собрания Ганцевичского музея.',
		'categories': ('Bonds of the Soviet Union',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'obligacija-pjatdesjat-rubleji-2',
		'filename': 'USSR National Economy Development Loan 50 rubles state bond (1956) - Hantsavichy Museum.jpg',
		'author_wikitext': 'Ministry of Finance of the USSR',
		'date_wikitext': '1956',
		'description_en': '1956 Soviet Union 50-ruble State Loan Bond. Collection of the Hantsavichy District Local History Museum.',
		'description_be': 'Аблігацыя Дзяржаўнай пазыкі СССР наміналам 50 рублёў (1956). Зборы Ганцавіцкага музея.',
		'description_ru': 'Облигация Государственного займа СССР номиналом 50 рублей (1956). Из собрания Ганцевичского музея.',
		'categories': ('Bonds of the Soviet Union',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'abligatcyia-na-summu-dvadtcat-piat-rublei',
		'filename': 'USSR 1982 State Internal Prize Loan 25 rubles bond - Orsha Museum.jpg',
		'author_wikitext': 'Ministry of Finance of the USSR',
		'date_wikitext': '1982',
		'description_en': '1982 Soviet Union 25-ruble State Internal Prize Loan Bond. Collection of the Orsha Museum Complex of History and Culture.',
		'description_be': 'Аблігацыя Дзяржаўнай унутранай выйгрышнай пазыкі СССР 1982 года наміналам 25 рублёў. Зборы Музейнага комплексу Аршаншчыны.',
		'description_ru': 'Облигация Государственного внутреннего выигрышного займа СССР 1982 года номиналом 25 рублей. Из собрания Музейного комплекса Оршанщины.',
		'categories': ('Bonds of the Soviet Union',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'bilet-denezhnyi-dvesti-rublei',
		'filename': 'Bank of Russia 200 rubles banknote 1993 issue reverse - Orsha Museum.jpg',
		'author_wikitext': 'Central Bank of the Russian Federation',
		'date_wikitext': '1993',
		'description_en': 'Reverse of the 1993 Russian Federation 200-ruble banknote depicting Trinity and Kutafya Towers of the Moscow Kremlin. Collection of the Orsha Museum Complex of History and Culture.',
		'description_be': 'Адваротны бок банкноты Банка Расіі наміналам 200 рублёў (1993). Зборы Музейнага комплексу Аршаншчыны.',
		'description_ru': 'Оборотная сторона билета Банка России номиналом 200 рублей (1993). Из собрания Музейного комплекса Оршанщины.',
		'categories': ('Banknotes of Russia',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'official_type': 'banknotes',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'null-1-1-1',
		'filename': 'Bank of Russia 1000 rubles banknote 1993 issue reverse - Orsha Museum.jpg',
		'author_wikitext': 'Central Bank of the Russian Federation',
		'date_wikitext': '1993',
		'description_en': 'Reverse of the 1993 Russian Federation 1,000-ruble banknote depicting St. Basil\'s Cathedral and Spasskaya Tower in Moscow. Collection of the Orsha Museum Complex of History and Culture.',
		'description_be': 'Адваротны бок банкноты Банка Расіі наміналам 1000 рублёў (1993). Зборы Музейнага комплексу Аршаншчыны.',
		'description_ru': 'Оборотная сторона билета Банка России номиналом 1000 рублей (1993). Из собрания Музейного комплекса Оршанщины.',
		'categories': ('Banknotes of Russia',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'official_type': 'banknotes',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'znak-denezhnyi-eine-mark',
		'filename': 'Allied Military Authority 1 Mark occupation banknote Serie 1944 - Lyuban Museum.jpg',
		'author_wikitext': 'Allied Military Government (Alliierte Militärbehörde)',
		'date_wikitext': '1944',
		'description_en': '1944 Allied Military Currency 1-Mark occupation banknote ("Alliierte Militärbehörde — Eine Mark, Serie 1944"). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Акупацыйная марка Саюзнай ваеннай адміністрацыі «Eine Mark» (1944). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Оккупационная марка Союзного военного командования «Eine Mark» (1944). Из собрания Любанского музея народной славы.',
		'categories': ('Allied Military Currency',),
		'official_exempt': True,
		'official_tag': 'PD-USGov',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'znak-denezhnyi-zwanzig-mark',
		'filename': 'Allied Military Authority 20 Mark occupation banknote Serie 1944 - Lyuban Museum.jpg',
		'author_wikitext': 'Allied Military Government (Alliierte Militärbehörde)',
		'date_wikitext': '1944',
		'description_en': '1944 Allied Military Currency 20-Mark occupation banknote ("Alliierte Militärbehörde — Zwanzig Mark, Serie 1944"). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Акупацыйная марка Саюзнай ваеннай адміністрацыі «Zwanzig Mark» (1944). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Оккупационная марка Союзного военного командования «Zwanzig Mark» (1944). Из собрания Любанского музея народной славы.',
		'categories': ('Allied Military Currency',),
		'official_exempt': True,
		'official_tag': 'PD-USGov',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'znak-denezhnyi-hundert-mark',
		'filename': 'Allied Military Authority 100 Mark occupation banknote Serie 1944 - Lyuban Museum.jpg',
		'author_wikitext': 'Allied Military Government (Alliierte Militärbehörde)',
		'date_wikitext': '1944',
		'description_en': '1944 Allied Military Currency 100-Mark occupation banknote ("Alliierte Militärbehörde — Hundert Mark, Serie 1944"). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Акупацыйная марка Саюзнай ваеннай адміністрацыі «Hundert Mark» (1944). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Оккупационная марка Союзного военного командования «Hundert Mark» (1944). Из собрания Любанского музея народной славы.',
		'categories': ('Allied Military Currency',),
		'official_exempt': True,
		'official_tag': 'PD-USGov',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'znak-denezhnyi-5-funf-karvowanez-zentralnotenank-ukraine-5-p-iat-karbovantciv-tcentralnii-emisiinii-bank-ukraina',
		'filename': 'Zentralnotenbank Ukraine 5 Karbowanez occupation banknote (Rovno, 10 March 1942) - Klichau Museum.jpg',
		'author_wikitext': 'Zentralnotenbank Ukraine (Rovno)',
		'date_wikitext': '1942-03-10',
		'description_en': '10 March 1942 5-Karbowanez wartime occupation banknote issued in Rovno by Zentralnotenbank Ukraine ("Fünf Karbowanez / П\'ять карбованців"). Collection of the Klichau Local History Museum.',
		'description_be': 'Акупацыйная банкнота Цэнтральнага эмісійнага банка Украіны наміналам 5 карбованцаў (Роўна, 1942). Зборы Клічаўскага краязнаўчага музея.',
		'description_ru': 'Оккупационная банкнота Центрального эмиссионного банка Украины номиналом 5 карбованцев (Ровно, 1942). Из собрания Кличевского краеведческого музея.',
		'categories': ('Banknotes of Ukraine',),
		'official_exempt': True,
		'official_tag': 'PD-UAGov-Money',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'kupiura-denezhnaia-desiat-zlotykh',
		'filename': 'Bank Polski 10 zlotys banknote (1929) - Miadziel Museum.jpg',
		'author_wikitext': 'Bank Polski; designer Zdzisław Eichler (1883–1949)',
		'date_wikitext': '1929',
		'description_en': '1929 Second Polish Republic Bank Polski 10-złoty banknote circulated in Western Belarus. Collection of the Miadziel Museum of People\'s Glory.',
		'description_be': 'Банкнота Банка Польскага наміналам 10 злотых (1929). Зборы Мядзельскага музея народнай славы.',
		'description_ru': 'Банкнота Банка Польского номиналом 10 злотых (1929). Из собрания Мядельского музея народной славы.',
		'categories': ('Banknotes of Poland',),
		'official_exempt': True,
		'official_tag': 'PD-Poland-exempt',
	},
	{
		'slug': 'bilet-razmennyi-g-odessy-desiat-rublei',
		'filename': 'City of Odessa 10 rubles Civil War emergency exchange note (1917) - Lyuban Museum.jpg',
		'author_wikitext': 'City of Odessa Municipal Self-Government',
		'date_wikitext': '1917',
		'description_en': '1917 City of Odessa 10-ruble emergency exchange banknote ("Билет разменный г. Одессы, 10 рублей"). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Разменны білет горада Адэсы наміналам 10 рублёў (1917). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Разменный билет города Одессы номиналом 10 рублей (1917). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of Ukraine', 'Odesa'),
		'official_exempt': True,
		'official_tag': 'PD-UA-exempt',
	},
	# --- 4. Pre-1931 Official Documents, Museum Charter & Municipal Records (15) ---
	{
		'slug': 'dakument-ab-adkricc-slonmskaga-krajaznachaga-muzeja',
		'filename': 'Founding Charter of the Slonim Regional Museum with painted Slonim coat of arms (1929) - Slonim Museum.jpg',
		'author_wikitext': 'Slonim District Committee / Józef Stabrowski',
		'date_wikitext': '1929',
		'description_en': 'Official 1929 founding act of the Slonim Regional Museum ("Herb Miasta Słonima"), embellished with the hand-painted Golden Lion coat of arms of Slonim. Collection of the I. I. Stabrouski Slonim District Museum of Local Lore.',
		'description_be': 'Афіцыйны акт аб адкрыцці Слонімскага краязнаўчага музея (1929) з выявай герба Слоніма. Зборы Слонімскага раённага краязнаўчага музея імя І. І. Стаброўскага.',
		'description_ru': 'Официальный акт об открытии Слонимского краеведческого музея (1929) с изображением герба Слонима. Из собрания Слонимского районного краеведческого музея им. И. И. Стабровского.',
		'categories': ('Slonim', 'Documents of Belarus'),
		'official_exempt': True,
		'official_tag': 'PD-Poland-exempt',
	},
	{
		'slug': 'dokument-spisok-ulitc-g-baranovichi-na-polskom-iazyke',
		'filename': 'Wykaz ulic m. Baranowicz official Baranavichy street directory cover (1930) - Baranavichy Museum.jpg',
		'author_wikitext': 'Baranavichy Municipal Administration',
		'date_wikitext': '1930',
		'description_en': 'High-resolution cover of the official 1930 municipal street directory of Baranavichy ("Wykaz ulic m. Baranowicz"). Collection of the Baranavichy Local History Museum.',
		'description_be': 'Вокладка афіцыйнага спісу вуліц горада Баранавічы «Wykaz ulic m. Baranowicz» (1930). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Обложка официального списка улиц города Барановичи «Wykaz ulic m. Baranowicz» (1930). Из собрания Барановичского краеведческого музея.',
		'categories': ('Baranavičy', 'Documents of Belarus'),
		'official_exempt': True,
		'official_tag': 'PD-Poland-exempt',
	},
	{
		'slug': 'dnevnik-zeidelia-frantishka-uchenika-iv-klassa-publichnoi-nachalnoi-shkoly-d-lesnaia-baranovichskogo-poveta-na-1925-1926-uchebnyi-god-na-polsk-iaz',
		'filename': 'Moj Dziennik na rok szkolny 1925-26 illustrated school diary cover (Baranavichy County, 1926) - Baranavichy Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1926',
		'description_en': 'Illustrated front cover of "Mój Dziennik na rok szkolny 1925/26" used by a pupil of the public elementary school in Lesnaya, Baranavichy County. Collection of the Baranavichy Local History Museum.',
		'description_be': 'Ілюстраваная вокладка школьнага дзённіка «Mój Dziennik na rok szkolny 1925/26» (Баранавіцкі павет). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Иллюстрированная обложка школьного дневника «Mój Dziennik na rok szkolny 1925/26» (Барановичский повет). Из собрания Барановичского краеведческого музея.',
		'categories': ('Baranavičy', 'Documents of Belarus'),
		'anon_country': 'EU',
	},
	{
		'slug': 'null-1-3-22',
		'filename': 'RSFSR Red Army 17th Infantry Division Artillery official certificate with seal (1919) - Lyuban Museum.jpg',
		'author_wikitext': 'Headquarters of the Artillery of the 17th Infantry Division, Red Army',
		'date_wikitext': '1919',
		'description_en': '1919 official certificate bearing official stamp and signatures issued by the Artillery Commander of the 17th Infantry Division of the RSFSR Red Army. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Афіцыйнае пасведчанне начальніка артылерыі 17-й стралковай дывізіі РСФСР з пячаткай (1919). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Официальное удостоверение начальника артиллерии 17-й стрелковой дивизии РСФСР с печатью (1919). Из собрания Любанского музея народной славы.',
		'categories': ('Documents of Belarus',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
	},
	{
		'slug': 'pismo-uvedomlenie',
		'filename': 'Imperial Ministry of Public Education St. Petersburg Governorate Directorate of Schools official notice (1914) - Lyuban Museum.jpg',
		'author_wikitext': 'Ministry of Public Education of the Russian Empire',
		'date_wikitext': '1914',
		'description_en': 'High-resolution (1517x1763) 1914 official notification from the Directorate of Public Schools of St. Petersburg Governorate, Ministry of Public Education. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Афіцыйнае паведамленне Дырэкцыі народных вучылішчаў Санкт-Пецярбургскай губерні Міністэрства народнай асветы (1914). Зборы Любанскага музея.',
		'description_ru': 'Официальное уведомление Дирекции народных училищ Санкт-Петербургской губернии Министерства народного просвещения (1914). Из собрания Любанского музея.',
		'categories': ('Documents of the Russian Empire',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
	},
	{
		'slug': 'svidetelstvo-ob-okonchanii-malogorodiatichskoi-tcerkovno-prikhodskoi-shkoly',
		'filename': 'Imperial Russian ornate parish school graduation certificate Malahorodzyatichy (1913) - Lyuban Museum.jpg',
		'author_wikitext': 'Minsk Diocesan School Council',
		'date_wikitext': '1913',
		'description_en': '1913 ornate Imperial Russian graduation certificate of the Malahorodzyatichy Church-Parish School in Minsk Governorate. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Пасведчанне аб заканчэнні Малагарадзяціцкай царкоўна-прыходскай школы (1913). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Свидетельство об окончании Малогородятичской церковно-приходской школы (1913). Из собрания Любанского музея народной славы.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus'),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
	},
	{
		'slug': 'attestat-anapasevicha-ivana-ivanovicha-ob-okonchanii-polnogo-kursa-v-nesvizhskom-vysshem-nachalnom-uchilishche',
		'filename': 'Nesvizh Higher Elementary School graduation certificate of Ivan Anapasevich (1917) - Kletsk Museum.jpg',
		'author_wikitext': 'Nesvizh Higher Elementary School',
		'date_wikitext': '1917',
		'description_en': '1917 official graduation diploma of Ivan Ivanovich Anapasevich from the Nesvizh Higher Elementary School. Collection of the Museum of the History of Kletsk Region.',
		'description_be': 'Атэстат аб заканчэнні Нясвіжскага вышэйшага пачатковага вучылішча (1917). Зборы Музея гісторыі Клеччыны.',
		'description_ru': 'Аттестат об окончании Несвижского высшего начального училища (1917). Из собрания Музея истории Клетчины.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus'),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
	},
	{
		'slug': 'svidtelstvo-o-rozhdenii',
		'filename': 'Imperial Russian official birth and school certificate (1907) - Kastsiukovichy Museum.jpg',
		'author_wikitext': 'Russian Empire Provincial Administration',
		'date_wikitext': '1907',
		'description_en': '1907 Imperial Russian official certificate bearing imperial coat of arms and seal. Collection of the Kastsiukovichy Local History Museum.',
		'description_be': 'Афіцыйнае пасведчанне Расійскай імперыі (1907). Зборы Касцюковіцкага краязнаўчага музея.',
		'description_ru': 'Официальное свидетельство Российской империи (1907). Из собрания Костюковичского краеведческого музея.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus'),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
	},
	{
		'slug': 'pismo-o-vydache-zaima-na-pokupku-zemli',
		'filename': 'Peasant Land Bank Minsk Branch official land purchase loan letter (1911) - Lyuban Museum.jpg',
		'author_wikitext': 'Peasant Land Bank, Minsk Branch (Ministry of Finance)',
		'date_wikitext': '1911',
		'description_en': '1911 official letter of the Minsk Branch of the Imperial Peasant Land Bank authorizing a peasant land-purchase loan. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Афіцыйны ліст Мінскага аддзялення Сялянскага пазямельнага банка аб выдачы пазыкі на куплю зямлі (1911). Зборы Любанскага музея.',
		'description_ru': 'Официальное письмо Минского отделения Крестьянского поземельного банка о выдаче ссуды на покупку земли (1911). Из собрания Любанского музея.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus'),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
	},
	{
		'slug': 'pismo-banka',
		'filename': 'Peasant Land Bank Minsk Branch official notification (1914) - Lyuban Museum.jpg',
		'author_wikitext': 'Peasant Land Bank, Minsk Branch (Ministry of Finance)',
		'date_wikitext': '1914',
		'description_en': '1914 official bank notification from the Minsk Branch of the Imperial Peasant Land Bank. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Афіцыйнае паведамленне Мінскага аддзялення Сялянскага пазямельнага банка (1914). Зборы Любанскага музея.',
		'description_ru': 'Официальное уведомление Минского отделения Крестьянского поземельного банка (1914). Из собрания Любанского музея.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus'),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
	},
	{
		'slug': 'kvtancija-2',
		'filename': 'Peasant Land Bank official receipt No. 655636 (1913) - Hudzievichy Museum.jpg',
		'author_wikitext': 'Peasant Land Bank of the Russian Empire',
		'date_wikitext': '1913',
		'description_en': '1913 official payment receipt No. 655636 of the Imperial Peasant Land Bank. Collection of the Hudzievichy State Literary and Local History Museum.',
		'description_be': 'Квітанцыя № 655636 Сялянскага пазямельнага банка (1913). Зборы Гудзевіцкага музея.',
		'description_ru': 'Квитанция № 655636 Крестьянского поземельного банка (1913). Из собрания Гудевичского музея.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus'),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
	},
	{
		'slug': 'proekt-prjamoji-assignovki-4341',
		'filename': 'Mogilev Governorate Treasury direct payment warrant draft No. 4341 (1913) - Kruhlaye Museum.jpg',
		'author_wikitext': 'Mogilev Provincial Treasury',
		'date_wikitext': '1913',
		'description_en': '1913 draft direct treasury payment warrant No. 4341 issued in Mogilev Governorate. Collection of the Kruhlaye District Historical and Local Lore Museum.',
		'description_be': 'Праект прамой асігноўкі № 4341 Магілёўскай губерні (1913). Зборы Круглянскага раённага гісторыка-краязнаўчага музея.',
		'description_ru': 'Проект прямой ассигновки № 4341 Могилёвской губернии (1913). Из собрания Круглянского районного историко-краеведческого музея.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus'),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
	},
	{
		'slug': 'knizhka-sberegatelnaia',
		'filename': 'Imperial State Savings Bank passbook interior with revenue stamps (1913) - Kapyl Museum.jpg',
		'author_wikitext': 'State Savings Banks of the Russian Empire',
		'date_wikitext': '1913',
		'description_en': 'Interior ledger spread of a 1913 Imperial Russian State Savings Bank passbook bearing cancelled revenue/savings stamps. Collection of the Kapyl District Local History Museum.',
		'description_be': 'Разгортка ашчаднай кніжкі Дзяржаўнай ашчаднай касы з маркамі (1913). Зборы Капыльскага раённага краязнаўчага музея.',
		'description_ru': 'Разворот сберегательной книжки Государственной сберегательной кассы с марками (1913). Из собрания Копыльского районного краеведческого музея.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus'),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
	},
	{
		'slug': 'reshenie-suda',
		'filename': 'Official court decision document (1918) - Kapyl Museum.jpg',
		'author_wikitext': 'Judicial authority',
		'date_wikitext': '1918',
		'description_en': '1918 official court decision document preserved in Kapyl District, Belarus. Collection of the Kapyl District Local History Museum.',
		'description_be': 'Афіцыйнае рашэнне суда (1918). Зборы Капыльскага раённага краязнаўчага музея.',
		'description_ru': 'Официальное решение суда (1918). Из собрания Копыльского районного краеведческого музея.',
		'categories': ('Documents of Belarus',),
		'official_exempt': True,
		'official_tag': 'PD-BY-exempt',
	},
	{
		'slug': 'pasvedchanne-29',
		'filename': 'BSSR Krupki seven-year school official certificate (15 July 1924) - Krupki Museum.jpg',
		'author_wikitext': 'Krupki Seven-Year School, Byelorussian SSR',
		'date_wikitext': '1924-07-15',
		'description_en': '15 July 1924 official school completion certificate issued by the Krupki seven-year school in the Byelorussian SSR. Collection of the Krupki Historical and Local Lore Museum.',
		'description_be': 'Афіцыйнае пасведчанне Крупскай сямігадовай школы БССР ад 15 ліпеня 1924 года. Зборы Крупскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Официальное удостоверение Крупской семилетней школы БССР от 15 июля 1924 года. Из собрания Крупского историко-краеведческого музея.',
		'categories': ('Byelorussian Soviet Socialist Republic', 'Documents of Belarus'),
		'official_exempt': True,
		'official_tag': 'PD-BY-exempt',
	},
]


def main() -> None:
	'''Dry-run verify or upload Batch 36 (64 1931-1946 URAA-safe gems, official currency, and pre-1931 documents).'''
	dry_run = '--dry-run' in sys.argv
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		commons_site.login()

	receipts_path = Path('batch36_receipts.json')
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
		raise RuntimeError(f'Invalid categories in Batch 36: {bad_cats}')

	base_dir = Path('downloads/batch36_mixed_gems')
	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for idx, spec in enumerate(ITEMS, start=1):
		slug = spec['slug']
		fname = spec['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate filename in Batch 36: {fname}')
		seen_filenames.add(fname)

		if not dry_run and slug in done_slugs:
			print(f'[{idx}/{total}] Already done: {slug}', flush=True)
			continue

		raw = json.loads((base_dir / f'{slug}.json').read_text(encoding='utf-8'))
		rec = parse_exhibit_json(raw)
		local_img = base_dir / f'{slug}.jpg'
		img_bytes = local_img.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()

		decision = evaluate_rights(
			rec,
			visual_2d_verified=True,
			author_death_years=DEATH_YEARS,
			allow_anonymous_override=bool(spec.get('allow_anon', False)),
			is_belarus_official_exempt=bool(spec.get('official_exempt', False)),
			official_exempt_tag=str(spec.get('official_tag', 'PD-BY-exempt')),
			official_exempt_type=str(spec.get('official_type', '')),
			allow_post_cutoff_exempt=bool(spec.get('allow_post_cutoff', False)),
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
			image_url=rec.image_urls[0],
			use_artwork_template=False,
		)

		if dry_run:
			tag = decision.license_wikitext.replace('\n', ' + ')
			print(f'[{idx}/{total}] DRY-RUN OK: {fname} | {tag}', flush=True)
			continue

		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{idx}/{total}] SKIP dup SHA-1 {slug}: {dups}', flush=True)
			receipts.append({'slug': slug, 'status': 'duplicate_sha1', 'existing': dups, 'sha1': sha1_hex})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			continue

		summary = f'Upload public domain museum artifact from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
		print(f'BATCH 36 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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

	print(f'BATCH 36 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)
	if bad or redlinks:
		raise SystemExit(1)


if __name__ == '__main__':
	main()
