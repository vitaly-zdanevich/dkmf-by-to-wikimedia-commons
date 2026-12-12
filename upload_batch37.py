'''Upload Batch 37: 53 visually verified Belarus stamps, WWII/BSSR official edicts, 18th-c. Znamenny manuscripts, pre-1931 prints/posters & Polotsk postcards.

Combines:
- 7 official Republic of Belarus postage stamps (1992-2012, PD-BY-exempt|type=stamps):
  1992 Cross of Saint Euphrosyne of Polotsk (first stamp of independent Belarus),
  1993 Kastus Kalinouski 130th Anniversary of January Uprising, 1993 Rahneda of
  Polotsk, 1996 Mikola Husouski, 1996 Cyril of Turov, 1996 First President 2500r,
  and 2012 150 Years of Belarusian Railway 5-stamp souvenir sheet
- 4 official WWII & BSSR state acts (PD-RU-exempt / PD-BY-exempt): 1944 Presidium
  of the Supreme Soviet Order of the Red Banner Charter (1595x1080), 31 Aug 1943
  Supreme Commander-in-Chief Belarusian-language Order to Gen. Rokossovsky, 1944
  Red Army Command German-language appeal to 45th & 707th divisions, and 1953 BSSR
  Belarusian-language State Act on Perpetual Land Tenure
- 9 pre-1906 flat 2D manuscripts: 1777 & 18th-c. Vetka illuminated Znamenny chant
  manuscripts (1080x720), 1790-1810 Gomel Irmosy, 1846-1847 Biser, 1801-1850
  Sbornik, 19th-c. Hebrew Torah scroll parchment fragment, and 1872-1900 Miory
  parish metric books
- 9 pre-1931 historical prints, lithographs & posters: 1050x1400 Tadeusz Kosciuszko
  portrait print, Wojciech Kossak (d. 1942) cavalry print, 1845 Leuchtenberg Gallery
  lithograph, Tenginsky Infantry Regiment uniforms, Prince Pyotr Bagration 1799
  portrait, WWI satirical lubok & 1916 Great World War news-sheet, 1918-1923 Lenin
  poster, and 1920 Children! educational poster
- 22 pre-1931 historic postcards: 4 rare 1916 Polotsk architectural views (Spaso-
  Euphrosyne Monastery, Herakliusz Lisowski Church, St. Nicholas Cathedral & Jesuit
  College), Adam Setkowicz (d. 1945) Lilla Weneda, Elizaveta Bem (d. 1914) Easter
  postcard mailed by Apollon Korinfsky (d. 1937), 1915 Krylov fable, 1928 Latvian
  Easter postcard, Polish New Year, WWI Red Cross nurse, and 1908-1917 holiday cards
- 2 official post-1930 currency items: 1944 Allied Military Authority 50 Mark
  banknote (PD-USGov) and 1952 USSR 25-ruble state loan bond (PD-RU-exempt)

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
	'Коссак В. Войцех': 1942,
	'Карынфскі Апалон Апалонавіч': 1937,
}


ITEMS: list[dict[str, Any]] = [
	# --- 1. Official Republic of Belarus Postage Stamps (7, PD-BY-exempt|type=stamps) ---
	{
		'slug': 'marka-pashtovaja-krizh-efrasnn-polackaji-h-st',
		'filename': 'Belarus 1992 first postage stamp Cross of Saint Euphrosyne of Polotsk 1 ruble - Krupki Museum.jpg',
		'author_wikitext': 'Belpochta (Republic of Belarus)',
		'date_wikitext': '1992-03-20',
		'description_en': 'First postage stamp of the independent Republic of Belarus (20 March 1992, 1.00 ruble), depicting the 12th-century Cross of Saint Euphrosyne of Polotsk. Collection of the Krupki Historical and Local Lore Museum.',
		'description_be': 'Першая паштовая марка незалежнай Рэспублікі Беларусь (20 сакавіка 1992, 1 рубель) з выявай Крыжа Ефрасінні Полацкай XII ст. Зборы Крупскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Первая почтовая марка независимой Республики Беларусь (20 марта 1992, 1 рубль) с изображением Креста Евфросинии Полоцкой XII в. Из собрания Крупского историко-краеведческого музея.',
		'categories': ('1992 stamps of Belarus', 'Cross of Saint Euphrosyne'),
		'official_exempt': True,
		'official_tag': 'PD-BY-exempt',
		'official_type': 'stamps',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'marka-pashtovaja-kastus-kalnosk-130-god-nacijanalna-vizvalenchaga-pastannja',
		'filename': 'Belarus 1993 postage stamp Kastus Kalinouski 130th Anniversary of January Uprising 50 rubles - Krupki Museum.jpg',
		'author_wikitext': 'Belpochta (Republic of Belarus)',
		'date_wikitext': '1993',
		'description_en': '1993 Republic of Belarus 50-ruble commemorative postage stamp honoring Kastuś Kalinoŭski and the 130th anniversary of the 1863–1864 National Liberation Uprising ("Кастусь Каліноўскі. 130 год нацыянальна-вызваленчага паўстання"). Collection of the Krupki Historical and Local Lore Museum.',
		'description_be': 'Паштовая марка Рэспублікі Беларусь 1993 года наміналам 50 рублёў «Кастусь Каліноўскі. 130 год нацыянальна-вызваленчага паўстання». Зборы Крупскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Почтовая марка Республики Беларусь 1993 года номиналом 50 рублей «Кастусь Калиновский. 130 лет национально-освободительного восстания». Из собрания Крупского историко-краеведческого музея.',
		'categories': ('1993 stamps of Belarus', 'Konstanty Kalinowski'),
		'official_exempt': True,
		'official_tag': 'PD-BY-exempt',
		'official_type': 'stamps',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'marka-pashtovaja-134',
		'filename': 'Belarus 1993 postage stamp Rahneda Princess of Polotsk 75 rubles - Krupki Museum.jpg',
		'author_wikitext': 'Belpochta (Republic of Belarus)',
		'date_wikitext': '1993',
		'description_en': '1993 Republic of Belarus 75-ruble commemorative postage stamp depicting Rahneda, Princess of Polotsk ("X стагоддзе. Рагнеда — князёўна Полацкая"). Collection of the Krupki Historical and Local Lore Museum.',
		'description_be': 'Паштовая марка Рэспублікі Беларусь 1993 года наміналам 75 рублёў «Рагнеда — князёўна Полацкая». Зборы Крупскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Почтовая марка Республики Беларусь 1993 года номиналом 75 рублей «Рогнеда — княжна Полоцкая». Из собрания Крупского историко-краеведческого музея.',
		'categories': ('1993 stamps of Belarus', 'Rahnieda of Polack'),
		'official_exempt': True,
		'official_tag': 'PD-BY-exempt',
		'official_type': 'stamps',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'marka-pashtovaja-mkola-gusosk',
		'filename': 'Belarus 1996 postage stamp Mikola Husouski 3000 rubles - Miadziel Museum.jpg',
		'author_wikitext': 'Belpochta (Republic of Belarus)',
		'date_wikitext': '1996',
		'description_en': '1996 Republic of Belarus 3,000-ruble commemorative postage stamp honoring Renaissance Latin poet Mikoła Husoŭski (Nicolaus Hussovianus, 1470–1533). Collection of the Miadziel Museum of People\'s Glory.',
		'description_be': 'Паштовая марка Рэспублікі Беларусь 1996 года наміналам 3000 рублёў «Мікола Гусоўскі (1470–1533)». Зборы Мядзельскага музея народнай славы.',
		'description_ru': 'Почтовая марка Республики Беларусь 1996 года номиналом 3000 рублей «Микола Гусовский (1470–1533)». Из собрания Мядельского музея народной славы.',
		'categories': ('1996 stamps of Belarus', 'Mikołaj Hussowczyk'),
		'official_exempt': True,
		'official_tag': 'PD-BY-exempt',
		'official_type': 'stamps',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'marka-pochtovaia-kiryla-turauski',
		'filename': 'Belarus 1996 postage stamp Cyril of Turov Kiryla Turauski 3000 rubles - Miadziel Museum.jpg',
		'author_wikitext': 'Belpochta (Republic of Belarus)',
		'date_wikitext': '1996',
		'description_en': '1996 Republic of Belarus 3,000-ruble commemorative postage stamp honoring Bishop Saint Cyril of Turov ("Кірыла Тураўскі, 1130–1182"). Collection of the Miadziel Museum of People\'s Glory.',
		'description_be': 'Паштовая марка Рэспублікі Беларусь 1996 года наміналам 3000 рублёў «Кірыла Тураўскі (1130–1182)». Зборы Мядзельскага музея народнай славы.',
		'description_ru': 'Почтовая марка Республики Беларусь 1996 года номиналом 3000 рублей «Кирилл Туровский (1130–1182)». Из собрания Мядельского музея народной славы.',
		'categories': ('1996 stamps of Belarus', 'Cyril of Turov'),
		'official_exempt': True,
		'official_tag': 'PD-BY-exempt',
		'official_type': 'stamps',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'marka-pashtovaja-28',
		'filename': 'Belarus 1996 postage stamp First President Alexander Lukashenko 2500 rubles - Krupki Museum.jpg',
		'author_wikitext': 'Belpochta (Republic of Belarus)',
		'date_wikitext': '1996',
		'description_en': '1996 Republic of Belarus 2,500-ruble postage stamp depicting the first President of the Republic of Belarus, Alexander Lukashenko. Collection of the Krupki Historical and Local Lore Museum.',
		'description_be': 'Паштовая марка Рэспублікі Беларусь 1996 года наміналам 2500 рублёў «Аляксандр Рыгоравіч Лукашэнка — Першы Прэзідэнт Рэспублікі Беларусь». Зборы Крупскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Почтовая марка Республики Беларусь 1996 года номиналом 2500 рублей с портретом первого президента Республики Беларусь А. Г. Лукашенко. Из собрания Крупского историко-краеведческого музея.',
		'categories': ('1996 stamps of Belarus', 'Alexander Lukashenko'),
		'official_exempt': True,
		'official_tag': 'PD-BY-exempt',
		'official_type': 'stamps',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'blok-pochtoviji-s-5-markami--150-gado-belaruskaji-chigunci',
		'filename': 'Belarus 2012 postage souvenir sheet 150 Years of Belarusian Railway - Baranavichy Railway Museum.jpg',
		'author_wikitext': 'Belpochta (Republic of Belarus)',
		'date_wikitext': '2012',
		'description_en': '2012 Republic of Belarus souvenir sheet of five postage stamps commemorating 150 Years of the Belarusian Railway ("150 гадоў Беларускай чыгунцы"). Collection of the Baranavichy Railway Museum.',
		'description_be': 'Паштовы блок з 5 марак Рэспублікі Беларусь 2012 года «150 гадоў Беларускай чыгунцы». Зборы Музея чыгункі ў г. Баранавічы.',
		'description_ru': 'Почтовый блок с 5 марками Республики Беларусь 2012 года «150 гадоў Беларускай чыгунцы». Из собрания Музея железной дороги в г. Барановичи.',
		'categories': ('2012 stamps of Belarus', 'Belarusian Railway'),
		'official_exempt': True,
		'official_tag': 'PD-BY-exempt',
		'official_type': 'stamps',
		'allow_post_cutoff': True,
	},
	# --- 2. Official Post-1930 WWII & BSSR State Acts (4) ---
	{
		'slug': 'gramota-prezidiuma-verkhovnogo-soveta-sssr',
		'filename': 'Presidium of the Supreme Soviet of the USSR official Red Banner award charter (8 June 1944) - Vitebsk Museum.jpg',
		'author_wikitext': 'Presidium of the Supreme Soviet of the USSR',
		'date_wikitext': '1944-06-08',
		'description_en': 'High-resolution (1595x1080) official 8 June 1944 charter of the Presidium of the Supreme Soviet of the USSR awarding the Red Banner to the 138th Infantry Regiment, signed by Mikhail Kalinin and Alexander Gorkin. Collection of the Vitebsk City Museum of Internationalist Warriors.',
		'description_be': 'Афіцыйная грамата Прэзідыума Вярхоўнага Савета СССР ад 8 чэрвеня 1944 года аб уручэнні Чырвонага Сцяга 138-му пяхотнаму палку. Зборы Віцебскага гарадскога музея воінаў-інтэрнацыяналістаў.',
		'description_ru': 'Официальная грамота Президиума Верховного Совета СССР от 8 июня 1944 года о вручении Красного Знамени 138-му пехотному полку (подписи М. И. Калинина и А. Ф. Горкина). Из собрания Витебского городского музея воинов-интернационалистов.',
		'categories': ('Orders of the Soviet Union', 'Belarus in World War II'),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'lstoka-zagad-vjarhonaga-galonakamandujuchaga-generalu-arm-rakasoskamu',
		'filename': 'Official Belarusian-language WWII Order of the Supreme Commander-in-Chief to General Rokossovsky leaflet (31 August 1943) - Lida Museum.jpg',
		'author_wikitext': 'Supreme Command of the USSR',
		'date_wikitext': '1943-08-31',
		'description_en': 'Official 31 August 1943 wartime Belarusian-language printed leaflet containing the Order of the Supreme Commander-in-Chief to Army General Konstantin Rokossovsky. Collection of the Lida Historical and Art Museum.',
		'description_be': 'Афіцыйная беларускамоўная ваенная лістоўка з Загадам Вярхоўнага Галоўнакамандуючага генералу арміі Ракасоўскаму ад 31 жніўня 1943 года. Зборы Лідскага гісторыка-мастацкага музея.',
		'description_ru': 'Официальная белорусскоязычная военная листовка с Приказом Верховного Главнокомандующего генералу армии К. К. Рокоссовскому от 31 августа 1943 года. Из собрания Лидского историко-художественного музея.',
		'categories': ('Konstantin Rokossovsky', 'Belarus in World War II'),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'listovka-s-obrashcheniem-komandovaniia-krasnoi-armii-k-nemetckim-soldatam-i-ofitceram-45-i-i-707-i-divizii',
		'filename': 'Red Army Command German-language wartime leaflet to 45th Infantry and 707th Security Divisions (1944) - Gomel Museum of Military Glory.jpg',
		'author_wikitext': 'Command of the Red Army (USSR)',
		'date_wikitext': '1944',
		'description_en': 'Official 1944 German-language wartime leaflet ("AN DIE SOLDATEN und OFFIZIERE der 45. I.D. und 707. Sich. Div.!") issued by Red Army Command during the liberation of Belarus. Collection of the Gomel Regional Museum of Military Glory.',
		'description_be': 'Афіцыйная нямецкамоўная лістоўка камандавання Чырвонай Арміі да салдат і афіцэраў 45-й і 707-й дывізій (1944). Зборы Гомельскага абласнога музея ваеннай славы.',
		'description_ru': 'Официальная немецкоязычная листовка командования Красной Армии к солдатам и офицерам 45-й пехотной и 707-й охранной дивизий (1944). Из собрания Гомельского областного музея военной славы.',
		'categories': ('Belarus in World War II',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'dzjarzhani-akt-na-vechnae-karistanne-zjamleji-kalgasam',
		'filename': 'BSSR Belarusian-language State Act on Perpetual Land Tenure by Kolkhozes (4 November 1953) - Dziatlava Museum.jpg',
		'author_wikitext': 'Government of the Byelorussian SSR',
		'date_wikitext': '1953-11-04',
		'description_en': 'Official 4 November 1953 Belarusian-language Byelorussian SSR State Act on Perpetual Land Tenure by Kolkhozes ("Дзяржаўны акт на вечнае карыстанне зямлёй калгасамі", No. 468846) bearing the BSSR state coat of arms. Collection of the Dziatlava State Historical and Local Lore Museum.',
		'description_be': 'Беларускамоўны Дзяржаўны акт БССР на вечнае карыстанне зямлёй калгасамі (4 лістапада 1953). Зборы Дзятлаўскага дзяржаўнага гісторыка-краязнаўчага музея.',
		'description_ru': 'Белорусскоязычный Государственный акт БССР на вечное пользование землёй колхозами (4 ноября 1953). Из собрания Дятловского государственного историко-краеведческого музея.',
		'categories': ('Byelorussian Soviet Socialist Republic', 'Documents of Belarus'),
		'official_exempt': True,
		'official_tag': 'PD-BY-exempt',
		'allow_post_cutoff': True,
	},
	# --- 3. Pre-1906 Illuminated Manuscripts, Torah Scroll Fragment & Metric Registers (9) ---
	{
		'slug': 'kniga-irmosi-3',
		'filename': 'Monk Fedinort - Illuminated Old Believer Znamenny chant Irmosy manuscript spread (1777) - Vetka Museum.jpg',
		'author_wikitext': 'Monk Fedinort (18th-century Old Believer scribe)',
		'date_wikitext': '1777',
		'description_en': 'High-resolution (1080x720) illuminated open spread of the 1777 Old Believer Znamenny chant Irmosy manuscript copied in Church Slavonic with hook notation, polychrome headpiece, and ornate floral initial by Monk Fedinort. Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Ілюмінаваная разгортка стараверскага рукапіснага зборніка «Ірмасы» 1777 года са знаменнай крюкавай натацыяй і каляровай застаўкай (пісец інок Федзінорт). Зборы Веткаўскага музея.',
		'description_ru': 'Иллюминированный разворот старообрядческой рукописной книги «Ирмосы» 1777 года с крюковой нотацией, заставкой и инициалом (писец инок Фединорт). Из собрания Ветковского музея.',
		'categories': ('Znamenny chant', 'Old Believers', '18th-century manuscripts'),
		'allow_anon': True,
	},
	{
		'slug': 'kniga-prazdniki-pevchie-3',
		'filename': 'Illuminated 18th-century Old Believer Znamenny chant Prazdniki Pevchie manuscript spread - Vetka Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|century|18}}',
		'description_en': 'High-resolution (1080x720) illuminated open spread of an 18th-century Old Believer Znamenny chant manuscript "Prazdniki Pevchie" ("Праздники певчие", 1701–1796) featuring vibrant floral medallion and hook notation. Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Ілюмінаваная разгортка стараверскага рукапісу XVIII ст. «Святы пеўчыя» са знаменнай натацыяй і каляровым арнаментам. Зборы Веткаўскага музея.',
		'description_ru': 'Иллюминированный разворот старообрядческой рукописи XVIII в. «Праздники певчие» с крюковой нотацией и цветным цветочным орнаментом. Из собрания Ветковского музея.',
		'categories': ('Znamenny chant', 'Old Believers', '18th-century manuscripts'),
	},
	{
		'slug': 'kniga-irmosi-4',
		'filename': 'Old Believer Znamenny chant Irmosy manuscript spread (1790-1810) - Gomel Palace and Park Ensemble.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1790|1810}}',
		'description_en': 'Open spread of an Old Believer liturgical Znamenny chant Irmosy manuscript (1790–1810) with red initial and hook notation. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Разгортка стараверскага рукапіснага зборніка «Ірмасы» са знаменнай крюкавай натацыяй (1790–1810). Зборы Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Разворот старообрядческой рукописной певчей книги «Ирмосы» на крюковых нотах (1790–1810). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Znamenny chant', 'Old Believers', '18th-century manuscripts'),
	},
	{
		'slug': 'kniga-sbornik-biser',
		'filename': 'Mikhail Slatin - Old Believer Church Slavonic manuscript anthology Biser spread (1846-1847) - Vetka Museum.jpg',
		'author_wikitext': 'Mikhail Slatin (19th-century Old Believer scribe)',
		'date_wikitext': '{{other date|between|1846|1847}}',
		'description_en': 'Open spread of the 1846–1847 Old Believer Church Slavonic manuscript anthology "Biser" ("Бисер") copied in fine semi-uncial script with rubricated headings by Mikhail Slatin. Collection of the F. R. Shklyarov Vetka Museum.',
		'description_be': 'Разгортка стараверскага рукапіснага зборніка «Бісер» (1846–1847, пісец Міхаіл Слацін). Зборы Веткаўскага музея.',
		'description_ru': 'Разворот старообрядческого рукописного сборника «Бисер» (1846–1847, писец Михаил Слатин). Из собрания Ветковского музея.',
		'categories': ('Old Believers', '19th-century manuscripts'),
		'allow_anon': True,
	},
	{
		'slug': 'kniga-sbornik',
		'filename': 'Old Believer Church Slavonic manuscript anthology Sbornik spread (1838-1840) - Vetka Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1801|1850}}',
		'description_en': 'Open spread of an 1838–1840 Old Believer Church Slavonic manuscript anthology ("Сборник") written in black and cinnabar semi-uncial with decorative headpiece. Collection of the F. R. Shklyarov Vetka Museum.',
		'description_be': 'Разгортка стараверскага рукапіснага зборніка (1838–1840). Зборы Веткаўскага музея.',
		'description_ru': 'Разворот старообрядческого рукописного сборника с заставкой (1838–1840). Из собрания Ветковского музея.',
		'categories': ('Old Believers', '19th-century manuscripts'),
	},
	{
		'slug': 'kniga-tora-fagment-svitka',
		'filename': '19th-century Hebrew Torah scroll parchment fragment from Belarus - Asipovichy Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century handwritten Hebrew Torah scroll parchment fragment preserved in Belarus. Collection of the Asipovichy District Historical and Local Lore Museum.',
		'description_be': 'Фрагмент пергаментнага скрутка Торы XIX ст. на іўрыце. Зборы Асіповіцкага раённага гісторыка-краязнаўчага музея.',
		'description_ru': 'Фрагмент рукописного пергаментного свитка Торы XIX в. на иврите. Из собрания Осиповичского районного историко-краеведческого музея.',
		'categories': ('Torah scrolls', '19th-century manuscripts'),
	},
	{
		'slug': 'o-rodivshihsja-brakosochetavshihsja-i-umershih-2',
		'filename': 'Leonpol Holy Trinity Church metric register spread (1872) - Miory Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1872',
		'description_en': 'Open spread of the 1872 parish metric register of births, marriages, and deaths of Holy Trinity Church in Leonpol (Lithuanian Consistory). Collection of the Miory Historical and Ethnographic Museum.',
		'description_be': 'Разгортка метрычнай кнігі Леанпольскай Свята-Троіцкай царквы за 1872 год. Зборы Міёрскага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Разворот метрической книги Леонпольской Свято-Троицкой церкви за 1872 год. Из собрания Миорского историко-этнографического музея.',
		'categories': ('Parish registers', 'Documents of Belarus', '19th-century manuscripts'),
	},
	{
		'slug': 'o-rodivshihsja-brakosochetavshihsja-umershih-1',
		'filename': 'Uzmyany Church metric register spread (1898) - Miory Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1898',
		'description_en': 'Open spread of the 1898 parish metric register of births, marriages, and deaths of Uzmyany Church in Miory region. Collection of the Miory Historical and Ethnographic Museum.',
		'description_be': 'Разгортка метрычнай кнігі Узмёнскай царквы за 1898 год. Зборы Міёрскага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Разворот метрической книги Узмёнской церкви за 1898 год. Из собрания Миорского историко-этнографического музея.',
		'categories': ('Parish registers', 'Documents of Belarus', '19th-century manuscripts'),
	},
	{
		'slug': 'o-rodivshihsja-brakosochetavshihsja-i-umershih-3',
		'filename': 'Leonpol Holy Trinity Church metric register spread (1900) - Miory Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1900',
		'description_en': 'Open spread of the 1900 parish metric register of births, marriages, and deaths of Holy Trinity Church in Leonpol. Collection of the Miory Historical and Ethnographic Museum.',
		'description_be': 'Разгортка метрычнай кнігі Леанпольскай Свята-Троіцкай царквы за 1900 год. Зборы Міёрскага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Разворот метрической книги Леонпольской Свято-Троицкой церкви за 1900 год. Из собрания Миорского историко-этнографического музея.',
		'categories': ('Parish registers', 'Documents of Belarus', '19th-century manuscripts'),
	},
	# --- 4. Pre-1931 Historical Prints, Engravings & Posters (9) ---
	{
		'slug': 'tadevush-kastciushka',
		'filename': 'Tadeusz Kosciuszko in peasant sukmana oval portrait print (1901-1925) - Slonim Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1901|1925}}',
		'description_en': 'High-resolution (1050x1400) early 20th-century oval portrait print of Tadeusz Kościuszko (1746–1817) in a Kraków peasant sukmana coat and cap. Collection of the I. I. Stabrouski Slonim District Museum of Local Lore.',
		'description_be': 'Авальны партрэтны графічны аркуш Тадэвуша Касцюшкі (1746–1817) у кракаўскай сукмане (1901–1925). Зборы Слонімскага раённага краязнаўчага музея імя І. І. Стаброўскага.',
		'description_ru': 'Овальный портретный графический лист Тадеуша Костюшко (1746–1817) в сукмане (1901–1925). Из собрания Слонимского районного краеведческого музея им. И. И. Стабровского.',
		'categories': ('Tadeusz Kościuszko',),
		'anon_country': 'EU',
	},
	{
		'slug': 'graficheskiji-list-der-kampf-um-die-lane',
		'filename': 'Wojciech Kossak - Der Kampf um die Fahne cavalry battle print (late 19th century) - Vaukavysk Bagration Museum.jpg',
		'author_wikitext': 'Wojciech Kossak (1856–1942)',
		'date_wikitext': '{{other date|between|1876|1900}}',
		'description_en': 'Late 19th-century print after Polish battle painter Wojciech Kossak (1856–1942) depicting a cavalry clash for the regimental standard ("Der Kampf um die Fahne"). Collection of the P. I. Bagration Vaukavysk Military History Museum.',
		'description_be': 'Графічны аркуш паводле Войцеха Косака (1856–1942) «Бой за сцяг» (канец XIX ст.). Зборы Ваўкавыскага ваенна-гістарычнага музея імя П. І. Баграціёна.',
		'description_ru': 'Графический лист по Войцеху Коссаку (1856–1942) «Бой за знамя» (конец XIX в.). Из собрания Волковысского военно-исторического музея им. П. И. Багратиона.',
		'categories': ('Wojciech Kossak',),
		'use_artwork': True,
	},
	{
		'slug': 'graficheskiji-list-herzoglich-leuchtenerg-iche-gemaldesammlung',
		'filename': 'Herzoglich Leuchtenbergsche Gemaldesammlung French cuirassiers lithograph (1845) - Vaukavysk Bagration Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1845',
		'description_en': '1845 lithograph from the Ducal Leuchtenberg Picture Gallery series ("Herzoglich Leuchtenbergsche Gemäldesammlung") depicting Napoleonic French cuirassiers riding across a battlefield. Collection of the P. I. Bagration Vaukavysk Military History Museum.',
		'description_be': 'Літаграфія 1845 года з серыі галерэі герцагаў Лейхтэнбергскіх з выявай французскіх кірасіраў. Зборы Ваўкавыскага ваенна-гістарычнага музея імя П. І. Баграціёна.',
		'description_ru': 'Литография 1845 года из серии картинной галереи герцогов Лейхтенбергских с изображением французских кирасир. Из собрания Волковысского военно-исторического музея им. П. И. Багратиона.',
		'categories': ('19th-century lithographs',),
		'use_artwork': True,
	},
	{
		'slug': 'graficheskiji-list-tenginskiji-pehotniji-polk-serzhant-furer-ober-oficeri',
		'filename': 'Tenginsky Infantry Regiment mid-18th-century uniforms color plate (early 20th century) - Vaukavysk Bagration Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1901|1917}}',
		'description_en': 'Early 20th-century Imperial Russian military uniform plate depicting a sergeant, quartermaster, and company officers of the Tenginsky Infantry Regiment in mid-18th-century dress. Collection of the P. I. Bagration Vaukavysk Military History Museum.',
		'description_be': 'Каляровая табліца мундзіраў Тэнгінскага пяхотнага палка сярэдзіны XVIII ст. (выданне пачатку XX ст.). Зборы Ваўкавыскага ваенна-гістарычнага музея імя П. І. Баграціёна.',
		'description_ru': 'Цветная иллюстрация мундиров Тенгинского пехотного полка середины XVIII в. (издание начала XX в.). Из собрания Волковысского военно-исторического музея им. П. И. Багратиона.',
		'categories': ('Uniforms of the Russian Empire',),
		'anon_country': 'RU',
	},
	{
		'slug': 'graficheskiji-list-general-maor-knjaz-bagration-komandujuzchji-ovangardom-v-armi-v-itali-v-shvejicari-1799',
		'filename': 'Major General Prince Pyotr Bagration 1799 Italian and Swiss Campaign portrait print (early 20th century) - Vaukavysk Bagration Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1901|1917}}',
		'description_en': 'Early 20th-century portrait print reproducing an engraving of Major General Prince Pyotr Bagration commanding the vanguard in the 1799 Italian and Swiss Campaign. Collection of the P. I. Bagration Vaukavysk Military History Museum.',
		'description_be': 'Партрэтны графічны аркуш «Генерал-маёр князь Баграціён, камандуючы авангардам у Італіі і Швейцарыі 1799». Зборы Ваўкавыскага ваенна-гістарычнага музея імя П. І. Баграціёна.',
		'description_ru': 'Портретный графический лист «Генералъ-Маіоръ Князь Багратионъ, командующій Авангардомъ въ Италіи и Швейцаріи 1799». Из собрания Волковысского военно-исторического музея им. П. И. Багратиона.',
		'categories': ('Pyotr Bagration',),
		'anon_country': 'RU',
	},
	{
		'slug': 'plakat-satirichni-perijada-pershaji-susvetnaji-vajini',
		'filename': 'Russian WWI two-panel satirical color lubok poster (1914-1917) - Minsk Regional Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1914|1917}}',
		'description_en': '1914–1917 Russian Empire World War I two-panel satirical color lubok poster depicting Russian soldiers and peasants mocking enemy forces. Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Двухсюжэтны каляровы сатырычны лубок перыяду Першай сусветнай вайны (1914–1917). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Двухсюжетный цветной сатирический плакат-лубок периода Первой мировой войны (1914–1917). Из собрания Минского областного краеведческого музея.',
		'categories': ('World War I posters of Russia',),
		'anon_country': 'RU',
	},
	{
		'slug': 'plakat-velikaja-vsemrnaja--vojina-v-kartinkah',
		'filename': 'The Great World War in Pictures Russian WWI illustrated broadsheet (1916) - Minsk Regional Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1916',
		'description_en': '1916 Russian Empire illustrated World War I news broadsheet "The Great World War in Pictures" ("Великая Всемірная война въ картинкахъ") featuring 13 photographic scenes from the front. Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Ілюстраваны плакат-выпуск 1916 года «Великая Всемірная война въ картинкахъ». Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Иллюстрированный лист 1916 года «Великая Всемірная война въ картинкахъ» с 13 военными фоторепродукциями. Из собрания Минского областного краеведческого музея.',
		'categories': ('World War I posters of Russia',),
		'anon_country': 'RU',
	},
	{
		'slug': 'plakat-vi-lenin-uljanov-predsedatel-sovnarkoma-i-sto',
		'filename': 'V. I. Lenin Chairman of Sovnarkom and STO early Soviet portrait poster (1918-1923) - Minsk Regional Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1918|1923}}',
		'description_en': 'Early Soviet 1918–1923 RSFSR portrait poster "V. I. (Lenin) Ulyanov. Chairman of the Council of People\'s Commissars and Council of Labor and Defense". Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Ранні савецкі плакат 1918–1923 гг. «В. І. (Ленін) Ульянаў. Старшыня Саўнаркома і СПА». Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Ранний советский плакат 1918–1923 гг. «В. И. (Ленин) Ульянов. Председатель Совнаркома и С.Т.О.». Из собрания Минского областного краеведческого музея.',
		'categories': ('Posters of the Soviet Union', 'Vladimir Lenin in art'),
		'anon_country': 'RU',
	},
	{
		'slug': 'plakat-deti',
		'filename': 'Children! RSFSR early Soviet color educational literacy poster (1920) - Minsk Regional Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1920',
		'description_en': '1920 RSFSR color educational poster "Children!" ("Дети!") contrasting the bright schoolhouse with the dark forest of ignorance and superstition. Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Каляровы асветніцкі плакат РСФСР 1920 года «Дети!». Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Цветной просветительский плакат РСФСР 1920 года «Дети!» о пользе школы и просвещения. Из собрания Минского областного краеведческого музея.',
		'categories': ('Posters of the Soviet Union',),
		'anon_country': 'RU',
	},
	# --- 5. Pre-1931 Historic Postcards (22) ---
	{
		'slug': 'pashtoka-polock-drevnjaja-cerkov-11-veka-spaso-evfrosinevskji-monastir',
		'filename': 'Polotsk Spaso-Euphrosyne Monastery ancient church religious procession postcard (1916) - Polotsk Museum-Reserve.jpg',
		'author_wikitext': 'A. S. Suvorin & Co. / Scherer, Nabholz & Co.',
		'date_wikitext': '1916',
		'description_en': '1916 historical postcard of the Spaso-Euphrosyne Monastery courtyard and 12th-century Transfiguration Church in Polotsk crowded with pilgrims during a religious procession ("Полоцкъ. Древняя церковь 11 века. Спасо-Евфросиніевскій монастырь"). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Паштоўка 1916 года «Полацк. Старажытная царква Спаса-Ефрасіннеўскага манастыра» з хрэсным ходам. Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Открытка 1916 года «Полоцкъ. Древняя церковь 11 века. Спасо-Евфросиніевскій монастырь» с крестным ходом. Из собрания Национального Полоцкого историко-культурного музея-запаведника.',
		'categories': ('Polotsk', 'Postcards of Belarus'),
		'anon_country': 'RU',
	},
	{
		'slug': 'pashtoka-polock---polock--14-drevnji-hram-vozdvizhenja-gospodnja-postroen-raklem-lisovskm',
		'filename': 'Polotsk ancient Church of the Exaltation of the Cross built by Herakliusz Lisowski postcard (1916) - Polotsk Museum-Reserve.jpg',
		'author_wikitext': 'A. S. Suvorin & Co. / Scherer, Nabholz & Co.',
		'date_wikitext': '1916',
		'description_en': '1916 historical postcard No. 14 of Polotsk showing the historic Church of the Exaltation of the Cross built by Archbishop Herakliusz Lisowski ("Полоцкъ — Polock. № 14. Древній храмъ Воздвиженія Господня, построенъ Іракліемъ Лисовскімъ"). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Паштоўка 1916 года «Полацк. Старажытны храм Узвіжання Гасподняга, пабудаваны Іракліем Лісоўскім». Зборы Нацыянальнага Полацкага музея-запаведніка.',
		'description_ru': 'Открытка 1916 года «Полоцкъ. № 14. Древній храмъ Воздвиженія Господня, построенъ Іракліемъ Лисовскімъ». Из собрания Национального Полоцкого музея-запаведника.',
		'categories': ('Polotsk', 'Postcards of Belarus'),
		'anon_country': 'RU',
	},
	{
		'slug': 'pashtoka-polock-vid-na-nikolaevskji-sobor-i-zamok-ezuitov-2',
		'filename': 'Polotsk panoramic view of Saint Nicholas Cathedral and Jesuit College postcard (1916) - Polotsk Museum-Reserve.jpg',
		'author_wikitext': 'A. S. Suvorin & Co. / Scherer, Nabholz & Co.',
		'date_wikitext': '1916',
		'description_en': '1916 historical panoramic postcard of Polotsk across the Western Dvina showing St. Nicholas Cathedral (former Jesuit Church) and the Jesuit College ("Полоцкъ. Видъ на Николаевскій соборъ и замокъ Іезуитовъ"). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Паштоўка 1916 года «Полацк. Від на Мікалаеўскі сабор і замак езуітаў». Зборы Нацыянальнага Полацкага музея-запаведніка.',
		'description_ru': 'Открытка 1916 года «Полоцкъ. Видъ на Николаевскій соборъ и замокъ Іезуитовъ». Из собрания Национального Полоцкого музея-запаведника.',
		'categories': ('Polotsk', 'Postcards of Belarus'),
		'anon_country': 'RU',
	},
	{
		'slug': 'kartka-pashtovaja-polock-spaso---efrosinevskji-monastir',
		'filename': 'Polotsk Spaso-Euphrosyne Monastery across Polota River postcard (1916) - Minsk Regional Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1916',
		'description_en': '1916 postcard view of the Spaso-Euphrosyne Monastery in Polotsk seen across the Polota River. Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Паштоўка 1916 года «Полацк. Спаса-Ефрасіннеўскі манастыр» з боку ракі Палаты. Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Открытка 1916 года «Полоцкъ. Спасо-Ефросиніевскій монастырь» со стороны реки Полоты. Из собрания Минского областного краеведческого музея.',
		'categories': ('Polotsk', 'Postcards of Belarus'),
		'anon_country': 'RU',
	},
	{
		'slug': 'pashtoka-ljustracija-da-paemi-juslavackaga--llla-weneda',
		'filename': 'Adam Setkowicz - Illustration to Juliusz Slowacki Lilla Weneda postcard (1911-1912) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Adam Setkowicz (1876–1945)',
		'date_wikitext': '{{other date|between|1911|1912}}',
		'description_en': '1911–1912 illustrated postcard by Polish painter Adam Setkowicz (1876–1945) depicting Roza Weneda playing the harp amidst serpents from Juliusz Słowacki\'s drama "Lilla Weneda". Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Ілюстраваная паштоўка Адама Сетковіча (1876–1945) да драмы Юльюша Славацкага «Lilla Weneda» (1911–1912). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Иллюстрированная открытка Адама Сетковича (1876–1945) к драме Юлиуша Словацкого «Lilla Weneda» (1911–1912). Из собрания Музея Максима Богдановича.',
		'categories': ('Adam Setkowicz', 'Lilla Weneda', 'Postcards of Poland'),
		'anon_country': 'EU',
	},
	{
		'slug': 'pashtoka-hristos-voskrese-24',
		'filename': 'Elizaveta Bem - Christ is Risen Easter postcard mailed by Apollon Korinfsky (1927) - Yanka Kupala Museum.jpg',
		'author_wikitext': 'Elizaveta Bem (1843–1914); inscription by Apollon Korinfsky (1868–1937)',
		'date_wikitext': '1927-05-01',
		'description_en': 'Illustrated "Christ is Risen!" ("Христосъ Воскресе!") Easter postcard after Elizaveta Bem (1843–1914), mailed with a handwritten Easter greeting by Russian poet Apollon Korinfsky (1868–1937) to Viktar Jasinski in 1927. Collection of the Yanka Kupala State Literary Museum.',
		'description_be': 'Велікодная паштоўка «Христосъ Воскресе!» паводле Лізаветы Бём (1843–1914), дасланая паэтам Апалонам Карынфскім (1868–1937) у 1927 годзе. Зборы Дзяржаўнага літаратурнага музея Янкі Купалы.',
		'description_ru': 'Пасхальная открытка «Христосъ Воскресе!» по рисунку Елизаветы Бём (1843–1914), отправленная поэтом Аполлоном Коринфским (1868–1937) в 1927 году. Из собрания Государственного литературного музея Янки Купалы.',
		'categories': ('Elizaveta Bem', 'Easter postcards', 'Postcards of the Russian Empire'),
	},
	{
		'slug': 'kartochka-pochtovaja-osel-i-soloveji-iz-basen-krilova-illjustrirovannaja',
		'filename': 'Ivan Krylov fable The Donkey and the Nightingale illustrated postcard (1915) - Baranavichy Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1915',
		'description_en': '1915 Imperial Russian illustrated postcard depicting Ivan Krylov\'s fable "The Donkey and the Nightingale" ("Оселъ и Соловей"). Collection of the Baranavichy Local History Museum.',
		'description_be': 'Ілюстраваная паштоўка 1915 года паводле байкі І. А. Крылова «Асёл і Салавей». Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Иллюстрированная почтовая карточка 1915 года к басне И. А. Крылова «Осёл и Соловей». Из собрания Барановичского краеведческого музея.',
		'categories': ('Ivan Krylov', 'Postcards of the Russian Empire'),
		'anon_country': 'RU',
	},
	{
		'slug': 'pashtoka-priecigus-lieldienas-svetkus',
		'filename': 'Latvian Easter photographic postcard Priecigus Lieldienas svetkus (1928) - Hrodna Museum of the History of Religion.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1928',
		'description_en': '1928 hand-tinted Latvian-language Easter postcard ("Priecīgus Lieldienas svētkus!") showing a family gathered around decorated Easter eggs. Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Латышскамоўная велікодная паштоўка 1928 года «Priecīgus Lieldienas svētkus!». Зборы Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Латышскоязычная пасхальная открытка 1928 года «Priecīgus Lieldienas svētkus!». Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Postcards of Latvia', 'Easter postcards'),
		'anon_country': 'EU',
	},
	{
		'slug': 'pashtoka-zpowinszowaniem-nowego-roku',
		'filename': 'Polish New Year greeting postcard Z powinszowaniem Nowego Roku with goldfinches (1914) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1914',
		'description_en': '1914 Polish-language New Year greeting postcard ("Z powinszowaniem Nowego Roku") depicting two goldfinches on snow-covered pine branches. Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Польскамоўная навагодняя паштоўка 1914 года «Z powinszowaniem Nowego Roku». Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Польскоязычная новогодняя открытка 1914 года «Z powinszowaniem Nowego Roku» с двумя щеглами. Из собрания Музея Максима Богдановича.',
		'categories': ('Postcards of Poland', 'New Year postcards'),
		'anon_country': 'EU',
	},
	{
		'slug': 'pashtoka-hristos-voskrese-5',
		'filename': 'Russian WWI Red Cross nurse and wounded soldier Easter postcard (1914-1917) - Hrodna Museum of the History of Religion.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1914|1917}}',
		'description_en': 'World War I Imperial Russian Easter postcard ("Христосъ Воскресе!") depicting a Red Cross nurse and a boy bringing painted red Easter eggs to a wounded soldier in hospital. Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Велікодная паштоўка часоў Першай сусветнай вайны з сястрой міласэрнасці каля параненага салдата (1914–1917). Зборы Гродзенскага музея гісторыі рэлігіі.',
		'description_ru': 'Пасхальная открытка времён Первой мировой войны с сестрой милосердия и мальчиком у постели раненого солдата (1914–1917). Из собрания Гродненского музея истории религии.',
		'categories': ('World War I postcards', 'Easter postcards', 'Postcards of the Russian Empire'),
		'anon_country': 'RU',
	},
	{
		'slug': 'pashtoka-176',
		'filename': 'Russian WWI soldier and woman Easter table verse postcard (1916) - Hrodna Museum of the History of Religion.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1916',
		'description_en': '1916 World War I Imperial Russian Easter postcard showing a soldier in uniform conversing with a woman beneath an Easter feast vignette and poem. Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Велікодная паштоўка 1916 года з салдатам і жанчынай. Зборы Гродзенскага музея гісторыі рэлігіі.',
		'description_ru': 'Пасхальная открытка 1916 года с солдатом, женщиной и праздничным столом. Из собрания Гродненского музея истории религии.',
		'categories': ('World War I postcards', 'Easter postcards', 'Postcards of the Russian Empire'),
		'anon_country': 'RU',
	},
	{
		'slug': 'pashtoka-hristos-voskrese-10',
		'filename': 'Russian Easter postcard peasant woman carrying kulich cakes before church (1913) - Hrodna Museum of the History of Religion.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1913',
		'description_en': '1913 Imperial Russian illustrated Easter postcard ("Христосъ Воскресе!") showing a woman carrying wrapped Easter bundles before an Orthodox church. Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Велікодная паштоўка 1913 года з жанчынай на фоне царквы. Зборы Гродзенскага музея гісторыі рэлігіі.',
		'description_ru': 'Пасхальная открытка 1913 года с женщиной, несущей покупки на фоне церкви. Из собрания Гродненского музея истории религии.',
		'categories': ('Easter postcards', 'Postcards of the Russian Empire'),
		'anon_country': 'RU',
	},
	{
		'slug': 'pashtoka-zanjatnaja-knizhka',
		'filename': 'Interesting Book girl reading at desk photographic postcard (1915) - Minsk Regional Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1915',
		'description_en': '1915 Imperial Russian photographic postcard "An Interesting Book" ("Занятная книжка") showing a young girl absorbed in reading at a desk. Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Фотапаштоўка 1915 года «Занятная книжка» з дзяўчынкай, якая чытае кнігу. Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Фотооткрытка 1915 года «Занятная книжка» с девочкой за чтением книги. Из собрания Минского областного краеведческого музея.',
		'categories': ('Postcards of the Russian Empire',),
		'anon_country': 'RU',
	},
	{
		'slug': 'pashtoka-osirotelija',
		'filename': 'Orphaned children at table artistic postcard (1908) - Minsk Regional Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1908',
		'description_en': '1908 Imperial Russian genre postcard "Orphaned" ("Осиротелыя") depicting children seated at a dimly lit table by a window. Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Мастацкая паштоўка 1908 года «Асірацелыя». Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Художественная открытка 1908 года «Осиротелыя». Из собрания Минского областного краеведческого музея.',
		'categories': ('Postcards of the Russian Empire',),
		'anon_country': 'RU',
	},
	{
		'slug': 'kartka-pashtovaja-s-rozhdestvom-hristovim',
		'filename': 'Russian Christmas postcard snow-covered windmill in winter (1916) - Minsk Regional Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1916',
		'description_en': '1916 Imperial Russian Christmas greeting postcard ("Съ Рождествомъ Христовымъ") depicting a windmill in a snowy winter landscape. Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Калядная паштоўка 1916 года «Съ Рождествомъ Христовымъ» з ветраком. Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Рождественская открытка 1916 года «Съ Рождествомъ Христовымъ» с мельницей в зимнем пейзаже. Из собрания Минского областного краеведческого музея.',
		'categories': ('Christmas postcards', 'Postcards of the Russian Empire'),
		'anon_country': 'RU',
	},
	{
		'slug': 'otkritka-pochtovaja-s-novim-godom',
		'filename': 'Russian New Year floral narcissus postcard from WWI field post (1915) - Baranavichy Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1915',
		'description_en': '1915 Imperial Russian floral New Year greeting postcard ("Съ новымъ годомъ!") bearing a World War I field postmark ("Изъ действующей арміи") on the reverse. Collection of the Baranavichy Local History Museum.',
		'description_be': 'Навагодняя паштоўка 1915 года «Съ новымъ годомъ!» з нарцысамі (з пячаткай дзеючай арміі). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Новогодняя открытка 1915 года «Съ новымъ годомъ!» с нарциссами (со штампом действующей армии). Из собрания Барановичского краеведческого музея.',
		'categories': ('New Year postcards', 'Postcards of the Russian Empire'),
		'anon_country': 'RU',
	},
	{
		'slug': 'pashtoka-s-rozhdestvom-hristovim-8',
		'filename': 'Russian Christmas postcard child blowing horn on pine branch swing (1908) - Minsk Regional Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1908',
		'description_en': '1908 Imperial Russian Christmas postcard ("Съ Рождествомъ Христовымъ") showing a boy in sailor suit blowing a horn on a swing suspended from a pine branch. Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Калядная паштоўка 1908 года з хлопчыкам на арэлях. Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Рождественская открытка 1908 года с мальчиком, трубящим в рожок на качелях. Из собрания Минского областного краеведческого музея.',
		'categories': ('Christmas postcards', 'Postcards of the Russian Empire'),
		'anon_country': 'RU',
	},
	{
		'slug': 'kartka-pashtovaja-s-novim-godom',
		'filename': 'Russian New Year postcard two girls in winter coats at open door (1908) - Minsk Regional Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1908',
		'description_en': '1908 Imperial Russian color New Year postcard ("Съ Новымъ Годомъ") showing two girls carrying a doll and bouquet in an open winter doorway. Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Навагодняя паштоўка 1908 года з дзвюма дзяўчынкамі ў расчыненых дзвярах. Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Новогодняя открытка 1908 года с двумя девочками в распахнутых дверях. Из собрания Минского областного краеведческого музея.',
		'categories': ('New Year postcards', 'Postcards of the Russian Empire'),
		'anon_country': 'RU',
	},
	{
		'slug': 'pashtoka-181',
		'filename': 'Belle Epoque French studio portrait postcard of young woman in winter muff (1911-1920) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1911|1920}}',
		'description_en': '1911–1920 French Belle Époque hand-tinted photographic postcard depicting a young woman wearing a bonnet and holding a winter muff. Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Французская фотапаштоўка 1911–1920 гг. з партрэтам дзяўчыны. Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Французская фотооткрытка 1911–1920 гг. с портретом девушки. Из собрания Музея Максима Богдановича.',
		'categories': ('Postcards of Belarus',),
		'anon_country': 'EU',
	},
	{
		'slug': 'kartochka-pochtovaja-s-novim-godom-4',
		'filename': 'Russian New Year fantasy photographic postcard couple atop globe (1914) - Klimavichy Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1914',
		'description_en': '1914 Imperial Russian fantasy photographic New Year postcard ("С Новымъ годомъ") showing a young couple celebrating atop a globe. Collection of the Klimavichy District Local History Museum.',
		'description_be': 'Навагодняя фотапаштоўка 1914 года з парай на зямным шары. Зборы Клімавіцкага раённага краязнаўчага музея.',
		'description_ru': 'Новогодняя фотооткрытка 1914 года с молодой парой на земном шаре. Из собрания Климовичского районного краеведческого музея.',
		'categories': ('New Year postcards', 'Postcards of the Russian Empire'),
		'anon_country': 'RU',
	},
	{
		'slug': 'kartochka-pochtovaja-s-rozhdestvom-hristovim-3',
		'filename': 'Russian Christmas family around holiday tree photographic postcard (1913) - Klimavichy Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1913',
		'description_en': '1913 Imperial Russian photographic Christmas postcard ("С Рождеством Христовымъ!") showing parents and children gathered around a gift-laden Christmas tree. Collection of the Klimavichy District Local History Museum.',
		'description_be': 'Калядная фотапаштоўка 1913 года з сям’ёй каля ёлкі. Зборы Клімавіцкага раённага краязнаўчага музея.',
		'description_ru': 'Рождественская фотооткрытка 1913 года с семьёй у ёлки с подарками. Из собрания Климовичского районного краеведческого музея.',
		'categories': ('Christmas postcards', 'Postcards of the Russian Empire'),
		'anon_country': 'RU',
	},
	{
		'slug': 'kartochka-pochtovaja-s-rozhdestvom-hristovim',
		'filename': 'Russian Christmas winter forest with deer postcard (1911) - Klimavichy Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1911',
		'description_en': '1911 Imperial Russian color Christmas postcard ("Съ Рождествомъ Христовымъ") depicting a deer standing beside snow-laden spruce trees. Collection of the Klimavichy District Local History Museum.',
		'description_be': 'Калядная паштоўка 1911 года з аленем у зімовым лесе. Зборы Клімавіцкага раённага краязнаўчага музея.',
		'description_ru': 'Рождественская открытка 1911 года с оленем в зимнем хвойном лесу. Из собрания Климовичского районного краеведческого музея.',
		'categories': ('Christmas postcards', 'Postcards of the Russian Empire'),
		'anon_country': 'RU',
	},
	# --- 6. Official Post-1930 Currency Items (2) ---
	{
		'slug': 'denezhniji-znak-50-mark',
		'filename': 'Allied Military Authority 50 Mark occupation banknote Serie 1944 - Kastsiukovichy Museum.jpg',
		'author_wikitext': 'Allied Military Authority (US Bureau of Engraving and Printing)',
		'date_wikitext': '1944',
		'description_en': 'Allied Military Authority 50 Mark occupation banknote ("Alliierte Militärbehörde, Fünfzig Mark, Serie 1944"). Collection of the Kastsiukovichy Local History Museum.',
		'description_be': 'Акупацыйная банкнота Саюзнага ваеннага камандавання 50 марак узору 1944 года. Зборы Касцюковіцкага краязнаўчага музея.',
		'description_ru': 'Оккупационная банкнота Союзного военного командования 50 марок образца 1944 года. Из собрания Костюковичского краеведческого музея.',
		'categories': ('Allied Military Currency',),
		'official_exempt': True,
		'official_tag': 'PD-USGov',
		'allow_post_cutoff': True,
	},
	{
		'slug': 'znak-denezhnyi-obligatciia-na-summu-25-dvadtcat-piat-rublei',
		'filename': 'USSR National Economy Development Loan 25 rubles state bond terms reverse (1952) - Klichau Museum.jpg',
		'author_wikitext': 'Ministry of Finance of the USSR',
		'date_wikitext': '1952',
		'description_en': 'Reverse terms and prize schedule of the 1952 USSR State Loan for Development of the National Economy 25-ruble bond. Collection of the Klichau Local History Museum.',
		'description_be': 'Адваротны бок з умовамі аблігацыі Дзяржаўнай пазыкі развіцця народнай гаспадаркі СССР 1952 года (25 рублёў). Зборы Клічаўскага краязнаўчага музея.',
		'description_ru': 'Оборотная сторона с условиями облигации Государственного займа развития народного хозяйства СССР 1952 года (25 рублей). Из собрания Кличевского краеведческого музея.',
		'categories': ('Bonds of the Soviet Union',),
		'official_exempt': True,
		'official_tag': 'PD-RU-exempt',
		'allow_post_cutoff': True,
	},
]


def main() -> None:
	'''Dry-run verify or upload Batch 37 (53 Belarus stamps, official edicts, manuscripts, prints & postcards).'''
	dry_run = '--dry-run' in sys.argv
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		commons_site.login()

	receipts_path = Path('batch37_receipts.json')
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
		raise RuntimeError(f'Invalid categories in Batch 37: {bad_cats}')

	base_dir = Path('downloads/batch37_maps_posters_stamps')
	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for idx, spec in enumerate(ITEMS, start=1):
		slug = spec['slug']
		fname = spec['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate filename in Batch 37: {fname}')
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
			use_artwork_template=bool(spec.get('use_artwork', False)),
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
		print(f'BATCH 37 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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

	print(f'BATCH 37 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)
	if bad or redlinks:
		raise SystemExit(1)


if __name__ == '__main__':
	main()
