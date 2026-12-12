'''Upload Batch 33: 70 visually verified 2D masterpieces, undated Belarusian treasures, and early printed books (1644-1929).

Combines:
- 1 high-resolution 1922 photographic tableau by Jan Bułhak (d. 1950)
- 2 undated National Art Museum of Belarus paintings by Stanislav Zhukovsky (d. 1944)
  and Apolinary Horawski (d. 1900)
- 1 undated manuscript translation of Adam Mickiewicz's "Pani Twardowska" by Yanka Kupala (d. 1942)
- 11 undated pre-1931 documents, Belarusian press/books (1927 Maladniak, 1929 Adam Stankievič),
  Ober Ost Personal-Ausweis, 1916 Russian Red Cross appeal, 1897 Voltaire edition, and pre-1918 postcards
- 55 flat 2D title pages, woodcuts, and engraved spreads from early printed books (1644-1905),
  including 1648 & 1744 Statutes of the Grand Duchy of Lithuania, 1650 Kazimierz Siemienowicz
  "Artis Magnae Artilleriae", 1699 Mahilioŭ "Nebo Novoe", 1753 Radziwiłł "Jerosolymitana Peregrinatio",
  1784 Maksimovich-Ambodik botanical frontispiece, 1796 Grodno printing, 1896 "Taras on Parnassus",
  and classic editions of Mickiewicz, Orzeszkowa, Syrokomla, Kraszewski, Sienkiewicz, Sapunov, and Nikiforovsky.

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
	'Булгак Ян (Bulhak Jan)': 1950,
	'Жукоўскі Станіслаў Юльянавіч': 1944,
	'Гараўскі Апалінарый Гілярыевіч': 1900,
	'Міцкевіч Адам Бернард': 1855,
	'Янка Купала': 1942,
	'Станкевіч Адам Вікенцьевіч': 1949,
	'Вальтэр (Франсуа-Мары Аруэ)': 1778,
	'Edmond Geffroy': 1895,
	'Гэйльперн М.': 1924,
	'Мілюкоў П.': 1943,
	'Риттер К.': 1859,
	'Радзівілл Мікалай Крыштаф': 1616,
	'Сыракомля У.[. Уладзіслаў [сапр.': 1862,
	'Крашэўскі Юзаф Ігнацы': 1887,
	'Дмитрий Ростовский': 1709,
	'Korzeniowskie Jozef': 1863,
	'Каржанеўскі Ёзаф': 1863,
	'Хвольсон О.': 1934,
	'Louis Jozef': 1898,
	'Limanowskie Boleslaw': 1935,
	'Сапуноў Аляксей Парфенавіч': 1924,
	'Арлоўскі Я.': 1913,
	'Каяловіч Міхаіл Восіпавіч': 1891,
	'Антинг Ф.': 1805,
	'Доўнар-Запольскі М.': 1934,
	'Сянкевіч Генрык': 1916,
	'Ажэшка Эліза': 1910,
	'Балуцкі Міхаіл': 1901,
	'Вільчынскі Альберт': 1900,
	'Нікіфароўскі Мікалай Якаўлевіч': 1910,
	'Максімовіч-Амбодзік Нестар Максімавіч': 1812,
}


ITEMS: list[dict[str, Any]] = [
	# --- 1. Master Photo, Undated Master Paintings & Literary Manuscript (4) ---
	{
		'src_dir': 'downloads/batch33_stamps_photos',
		'slug': 'fatagrafiia-xieza-prefekci-oraz-organizatorowie-i-profesorowie-kursu-katechetycznego',
		'filename': 'Jan Bulhak - Polish Catechetical Congress clergy and organizers tableau in Vilnius (2-4 August 1922) - Hrodna Museum of the History of Religion.jpg',
		'author_wikitext': 'Jan Bułhak (1876–1950)',
		'date_wikitext': '1922-08',
		'description_en': 'High-resolution 1922 photographic tableau by Jan Bułhak (1876–1950), "Xięża prefekci zebrani ze wszystkich krańców Rzeczypospolitej Polskiej oraz organizatorowie i profesorowie kursu katechetycznego w Wilnie 2–4 sierpnia 1922 r." Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Фотамантаж Яна Булгака (1876–1950) удзельнікаў і арганізатараў катэхетычнага курса ў Вільні (2–4 жніўня 1922). Зборы Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Фотомонтаж Яна Булгака (1876–1950) участников и организаторов катехетического курса в Вильно (2–4 августа 1922). Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Jan Bułhak', 'Vilnius in the 1920s'),
	},
	{
		'slug': 'zhivopis-pechalnoe-ozero-uniloe-ozero',
		'filename': 'Stanislav Zhukovsky - Sad Lake (Unyloe ozero) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Stanislav Zhukovsky (1873–1944)',
		'date_wikitext': '{{other date|between|1900|1930}}',
		'description_en': 'Landscape painting "Sad Lake (Dismal Lake)" by Belarusian–Polish–Russian painter Stanislav Zhukovsky (1873–1944). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Жывапісная праца Станіслава Жукоўскага (1873–1944) «Сумнае возера» («Панурае возера»). Зборы Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Картина Станислава Жуковского (1873–1944) «Печальное озеро» («Унылое озеро»). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Stanislav Zhukovskiy', '20th-century landscape paintings in the National Arts Museum of the Republic of Belarus'),
		'use_artwork': True,
	},
	{
		'slug': 'zhivopis-zarosshiji-prud-2',
		'filename': 'Apolinary Horawski - Overgrown Pond - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Apolinary Horawski (1833–1900)',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century landscape painting "Overgrown Pond" ("Заросший пруд") by Belarusian realist painter Apolinary Horawski (1833–1900). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Пейзаж Апалінарыя Гараўскага (1833–1900) «Зарослы стаў». Зборы Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Пейзаж Аполлинария Горавского (1833–1900) «Заросший пруд». Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Apollinary Goravsky', '19th-century landscape paintings in the National Arts Museum of the Republic of Belarus'),
		'use_artwork': True,
	},
	{
		'slug': 'rukaps-pan-tvardoskaja',
		'filename': 'Yanka Kupala - Manuscript translation of Adam Mickiewicz ballad Pani Twardowska - Yanka Kupala Museum.jpg',
		'author_wikitext': 'Yanka Kupala (1882–1942); after Adam Mickiewicz (1798–1855)',
		'date_wikitext': '{{other date|between|1905|1940}}',
		'description_en': 'Autograph draft manuscript of Yanka Kupala\'s (1882–1942) Belarusian translation of Adam Mickiewicz\'s (1798–1855) ballad "Pani Twardowska" ("Пані Твардоўская"), written in black ink. Collection of the Yanka Kupala State Literary Museum.',
		'description_be': 'Чарнавы аўтограф перакладу Янкам Купалам (1882–1942) балады Адама Міцкевіча (1798–1855) «Пані Твардоўская». Зборы Дзяржаўнага літаратурнага музея Янкі Купалы.',
		'description_ru': 'Черновой автограф перевода Янкой Купалой (1882–1942) баллады Адама Мицкевича (1798–1855) «Пани Твардовская». Из собрания Государственного литературного музея Янки Купалы.',
		'categories': ('Yanka Kupala', 'Adam Mickiewicz', 'Belarusian-language manuscripts'),
	},
	# --- 2. Undated Pre-1931 Belarusian Press, Books, Documents & Postcards (11) ---
	{
		'slug': 'dakument-personal-ausweis',
		'filename': 'Ober Ost Personal-Ausweis Nr. 85171 Ortskommandantur Woronowo (1916-1918) - Lida Museum.jpg',
		'author_wikitext': 'Ober Ost military administration (Ortskommandantur Woronowo)',
		'date_wikitext': '{{other date|between|1916|1918}}',
		'description_en': 'World War I Ober Ost German occupation identity card ("Personal-Ausweis Nr. 85171") issued by Ortskommandantur Woronowo (Voranava, Belarus), 1916–1918. Collection of the Lida Historical and Art Museum.',
		'description_be': 'Пасведчанне асобы Обер-Оста «Personal-Ausweis № 85171», выдадзенае камендатурай у Воранаве (1916–1918). Зборы Лідскага гісторыка-мастацкага музея.',
		'description_ru': 'Удостоверение личности Обер-Оста «Personal-Ausweis № 85171», выданное комендатурой в Вороново (1916–1918). Из собрания Лидского историко-художественного музея.',
		'categories': ('Ober Ost', 'Passports of Germany', 'Lida'),
		'inject_year': 1918,
		'official_exempt': True,
		'official_tag': 'PD-GermanGov',
	},
	{
		'slug': 'knga-rodnaja-mowa-u-swiatyniach',
		'filename': 'Adam Stankievic - Rodnaja mowa u swiatyniach cover (Wilno, 1929) - Smarhon Museum.jpg',
		'author_wikitext': 'Adam Stankievič (1892–1949)',
		'date_wikitext': '1929',
		'description_en': 'Cover of "Rodnaja mowa ŭ światyniach" (Native Language in Churches) by Belarusian Catholic priest and publicist Adam Stankievič (1892–1949), printed in Belarusian Latin alphabet (Łacinka) as an offprint from "Chryścijanskaja Dumka" in Vilna, 1929. Collection of the Smarhon Historical and Local Lore Museum.',
		'description_be': 'Вокладка кнігі ксяндза Адама Станкевіча (1892–1949) «Rodnaja mowa ŭ światyniach» (адбітка з «Chryścijanskaj Dumki», Вільня, 1929). Зборы Смаргонскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Обложка книги ксендза Адама Станкевича (1892–1949) «Rodnaja mowa ŭ światyniach» (оттиск из «Chryścijanskaj Dumki», Вильно, 1929). Из собрания Сморгонского историко-краеведческого музея.',
		'categories': ('Adam Stankievič', 'Belarusian-language books', 'Belarusian Latin alphabet', '1929 books'),
		'inject_year': 1929,
	},
	{
		'slug': 'chasops-maladnjak-8',
		'filename': 'Maladniak Belarusian literary journal No. 5 cover (Minsk, May 1927) - Yakub Kolas Museum.jpg',
		'author_wikitext': 'Central Bureau of the All-Belarusian Association of Poets and Writers "Maladniak" (eds. Mikhas Charot, Mikhas Zarecki, Ales Dudar)',
		'date_wikitext': '1927-05',
		'description_en': 'Cover of the Belarusian literary and socio-political monthly journal "Maladniak" (Маладняк), issue No. 5, May 1927, published in Minsk under the editorship of Mikhas Charot (1896–1937), Mikhas Zarecki (1901–1937), and Ales Dudar (1904–1937). Collection of the Yakub Kolas State Literary-Memorial Museum.',
		'description_be': 'Вокладка беларускага літаратурна-мастацкага часопіса «Маладняк», сшытак пяты (май 1927, Менск; пад рэдакцыяй М. Чарота, М. Зарэцкага, Ал. Дудара). Зборы Дзяржаўнага літаратурна-мемарыяльнага музея Якуба Коласа.',
		'description_ru': 'Обложка белорусского литературно-художественного журнала «Маладняк», тетрадь пятая (май 1927, Минск; под редакцией М. Чарота, М. Зарецкого, Ал. Дудара). Из собрания Государственного литературно-мемориального музея Якуба Коласа.',
		'categories': ('Magazines of Belarus', '1927 in Belarus', 'Minsk'),
		'inject_year': 1927,
		'clear_authors': True,
		'anon_country': 'BY',
	},
	{
		'slug': 'brashura-11',
		'filename': 'Russian Red Cross Society WWI donation appeal brochure No. 9204 (1916) - Smarhon Museum.jpg',
		'author_wikitext': 'Main Directorate of the Russian Red Cross Society',
		'date_wikitext': '1916',
		'description_en': 'World War I donation appeal brochure No. 9204 issued in 1916 by the Fundraising Department of the Main Directorate of the Russian Red Cross Society ("Главное управленіе Россійскаго Общества Краснаго Креста, Отдѣлъ по сбору пожертвованій"). Collection of the Smarhon Historical and Local Lore Museum.',
		'description_be': 'Брашура № 9204 Галоўнага ўпраўлення Расійскага таварыства Чырвонага Крыжа з заклікам да ахвяраванняў у 1916 годзе. Зборы Смаргонскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Брошюра № 9204 Главного управления Российского общества Красного Креста с воззванием к пожертвованиям в 1916 году. Из собрания Сморгонского историко-краеведческого музея.',
		'categories': ('Belarus in World War I', 'Smarhoń'),
		'inject_year': 1916,
		'anon_country': 'RU',
	},
	{
		'slug': 'kartka-pashtovaja-12',
		'filename': 'Smarhon World War I barbed-wire trenches and ruined town skyline postcard (1915-1917) - Smarhon Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1915|1917}}',
		'description_en': 'World War I Eastern Front photographic postcard inscribed "Smorgon.", depicting barbed-wire entanglements and trenches overlooking the bombarded town of Smarhon (1915–1917). Collection of the Smarhon Historical and Local Lore Museum.',
		'description_be': 'Паштоўка часоў Першай сусветнай вайны «Smorgon.» з выявай загарод з калючага дроту на фоне разбуранай Смаргоні (1915–1917). Зборы Смаргонскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Открытка времён Первой мировой войны «Smorgon.» с изображением проволочных заграждений на фоне разрушенной Сморгони (1915–1917). Из собрания Сморгонского историко-краеведческого музея.',
		'categories': ('Smarhoń', 'Belarus in World War I', 'Postcards of Belarus'),
		'inject_year': 1917,
		'anon_country': 'RU',
	},
	{
		'slug': 'kartka-pashtovaja-7',
		'filename': 'Kyiv Opera House pre-1917 Imperial Russian postcard - Smarhon Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1905|1917}}',
		'description_en': 'Pre-1917 Russian Empire photographic postcard showing the Kyiv City Theatre (now the National Opera of Ukraine). Collection of the Smarhon Historical and Local Lore Museum.',
		'description_be': 'Дарэвалюцыйная паштоўка з выявай Кіеўскага опернага тэатра (1905–1917). Зборы Смаргонскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Дореволюционная открытка Российской империи с изображением Киевского оперного театра (1905–1917). Из собрания Сморгонского историко-краеведческого музея.',
		'categories': ('National Opera of Ukraine', 'Postcards of Kyiv'),
		'inject_year': 1917,
		'anon_country': 'RU',
	},
	{
		'slug': 'pashtoka-nnovgorod-vnutrennji-vid-kremlja',
		'filename': 'Nizhny Novgorod Kremlin interior winter view Imperial postcard - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1900|1917}}',
		'description_en': 'Pre-1918 Russian Empire postcard "N. Novgorod. Interior view of the Kremlin" ("Н. Новгородъ. Внутренній видъ Кремля") from the memorial collection of Belarusian poet Maksim Bahdanovich (1891–1917). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Дарэвалюцыйная паштоўка «Н. Новгородъ. Внутренній видъ Кремля» з мемарыяльнага збору Максіма Багдановіча (1891–1917). Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Дореволюционная открытка «Н. Новгородъ. Внутренній видъ Кремля» из собрания Литературного музея Максима Богдановича.',
		'categories': ('Nizhny Novgorod Kremlin', 'Maksim Bahdanovich'),
		'inject_year': 1917,
		'anon_country': 'RU',
	},
	{
		'slug': 'pashtoka-aji-todor-lastochkino-gnezdo-krim',
		'filename': 'Swallows Nest Cape Ai-Todor Crimea Imperial postcard - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1912|1917}}',
		'description_en': 'Pre-1918 Russian Empire color postcard "Ai-Todor. Swallow\'s Nest. Crimea" ("Ай-Тодоръ. Ласточкино гнѣздо. Крымъ") from the collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Дарэвалюцыйная каляровая паштоўка «Ай-Тодоръ. Ласточкино гнѣздо. Крымъ». Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Дореволюционная цветная открытка «Ай-Тодоръ. Ласточкино гнѣздо. Крымъ». Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Swallow\'s Nest (Crimea)', 'Maksim Bahdanovich'),
		'inject_year': 1917,
		'anon_country': 'RU',
	},
	{
		'slug': 'pashtoka-alupka-dvorec',
		'filename': 'Alupka Vorontsov Palace Imperial postcard - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1900|1917}}',
		'description_en': 'Pre-1918 Russian Empire monochrome postcard "Alupka. Palace" ("Алупка. Дворецъ"), showing the Vorontsov Palace in Crimea. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Дарэвалюцыйная паштоўка «Алупка. Дворецъ» (Варанцоўскі палац у Крыме). Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Дореволюционная открытка «Алупка. Дворецъ» (Воронцовский дворец в Крыму). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Vorontsov Palace (Alupka)', 'Maksim Bahdanovich'),
		'inject_year': 1917,
		'anon_country': 'RU',
	},
	{
		'slug': 'pashtoka-alupka-dvorec-i-kiparisi',
		'filename': 'Alupka Vorontsov Palace and cypresses Imperial postcard - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1900|1917}}',
		'description_en': 'Pre-1918 Russian Empire postcard "Alupka. Palace and cypresses" ("Алупка. Дворецъ и кипарисы"). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Дарэвалюцыйная паштоўка «Алупка. Дворецъ и кипарисы». Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Дореволюционная открытка «Алупка. Дворецъ и кипарисы». Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Vorontsov Palace (Alupka)', 'Maksim Bahdanovich'),
		'inject_year': 1917,
		'anon_country': 'RU',
	},
	{
		'slug': 'knga-theatre-de-voltaire-2',
		'filename': 'Theatre de Voltaire hand-colored frontispiece by Edmond Geffroy and title page (Paris, Garnier Freres, 1897) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Voltaire (1694–1778); illustration by Edmond Geffroy (1804–1895)',
		'date_wikitext': '1897',
		'description_en': 'Hand-colored full-length portrait frontispiece of Voltaire (drawn by Edmond Geffroy, 1804–1895) and title page of "Théâtre de Voltaire" published by Garnier Frères in Paris (1897). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Каляровы партрэтны франтыспіс Вальтэра (мастак Эдмон Жэфуа, 1804–1895) і тытульны аркуш парыжскага выдання «Théâtre de Voltaire» (Garnier Frères, 1897). Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Раскрашенный портретный фронтиспис Вольтера (рисунок Эдмона Жеффруа, 1804–1895) и титульный лист парижского издания «Théâtre de Voltaire» (Garnier Frères, 1897). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Voltaire', '1897 books', 'Maksim Bahdanovich'),
		'inject_year': 1897,
		'extra_authors': ['Edmond Geffroy'],
	},
	# --- 3. 17th-18th Century Belarusian & European Early Printed Books (20) ---
	{
		'slug': 'knga-evangele-2',
		'filename': 'Church Slavonic Gospel woodcut of Evangelist and red headpiece (Grand Duchy of Lithuania, 1644) - Hrodna Museum of the History of Religion.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1644',
		'description_en': 'Open spread of a 1644 Church Slavonic printed Gospel from the Grand Duchy of Lithuania, featuring a full-page woodcut of an Evangelist and ornamental two-color headpiece and initial. Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Разгортка старадрукаванага Евангелля 1644 года (Вялікае Княства Літоўскае) з гравюрай евангеліста і арнаментальнай застаўкай. Зборы Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Разворот старопечатного Евангелия 1644 года (Великое княжество Литовское) с гравюрой евангелиста и орнаментальной заставкой. Из собрания Гродненского государственного музея истории религии.',
		'categories': ('1644 books', 'Grand Duchy of Lithuania', 'Church Slavonic-language books'),
	},
	{
		'slug': 'kniga-statut-vialikaga-kniastva-litouskaga',
		'filename': 'Statute of the Grand Duchy of Lithuania 1648 third Polish-language edition title page - Slonim Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1648',
		'description_en': 'Title page of the 1648 Polish-language edition of the Third Statute of the Grand Duchy of Lithuania ("Statut Wielkiego Xięstwa Litewskiego... Zygmunta Trzeciego... 1588... 1619... 1648"). Collection of the Slonim District Museum of Local Lore.',
		'description_be': 'Тытульны аркуш выдання 1648 года Статута Вялікага Княства Літоўскага на польскай мове. Зборы Слонімскага раённага краязнаўчага музея імя І. І. Стаброўскага.',
		'description_ru': 'Титульный лист издания 1648 года Статута Великого княжества Литовского на польском языке. Из собрания Слонимского районного краеведческого музея им. И. И. Стабровского.',
		'categories': ('Statutes of Lithuania', 'Grand Duchy of Lithuania', '1648 books'),
	},
	{
		'slug': 'kniga-artis-magne-artillerie',
		'filename': 'Kazimierz Siemienowicz - Artis Magnae Artilleriae engraved frontispiece (Amsterdam, 1650) - Mir Castle.jpg',
		'author_wikitext': 'Kazimierz Siemienowicz (c. 1600–c. 1651)',
		'date_wikitext': '1650',
		'description_en': 'Engraved architectural frontispiece showing early rocketry in flight from the first Latin edition of "Artis Magnae Artilleriae Pars Prima" by Grand Duchy of Lithuania military engineer Kazimierz Siemienowicz (Amsterdam: Joannes Janssonius, 1650). Collection of the Mir Castle Complex Museum.',
		'description_be': 'Гравіраваны франтыспіс першага выдання трактата Казіміра Семяновіча «Artis Magnae Artilleriae Pars Prima» (Амстэрдам, 1650). Зборы музея «Замкавы комплекс “Мір”».',
		'description_ru': 'Гравированный фронтиспис первого издания трактата Казимира Семеновича «Artis Magnae Artilleriae Pars Prima» (Амстердам, 1650). Из собрания музея «Замковый комплекс “Мир”».',
		'categories': ('Casimir Siemienowicz', 'Artis Magnae Artilleriae', '1650 books', 'Mir Castle Complex'),
	},
	{
		'slug': 'knga-icon-virtutis-in-asilica-honoris-d-joannis-stanislai-witwicki-episcopi-posnaniensis-a-collegio-varsaviensi-societatis-jesu-illustrissimo-mecaenati-suo-consecrata-',
		'filename': 'Icon virtutis in basilica honoris Joannis Stanislai Witwicki dedication page (Warsaw, 1688) - Hrodna Museum.jpg',
		'author_wikitext': 'Warsaw Jesuit College',
		'date_wikitext': '1688',
		'description_en': 'Latin dedicatory leaf with woodcut headpiece and ornamental initial from "Icon virtutis in basilica honoris D. Joannis Stanislai Witwicki Episcopi Posnaniensis" published by the Warsaw Jesuit College (1688). Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Старонка прысвячэння з лацінскага выдання Варшаўскага езуіцкага калегіума 1688 года. Зборы Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Страница посвящения из латинского издания Варшавского иезуитского коллегиума 1688 года. Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('1688 books', 'Polish-Lithuanian Commonwealth'),
	},
	{
		'slug': 'dioptra-ili-zercalo',
		'filename': 'Dioptra ili Zercalo Cyrillic woodcut and opening leaf (Grand Duchy of Lithuania, 1698) - Mogilev History Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1698',
		'description_en': 'High-resolution open spread of the 1698 Church Slavonic book "Dioptra, or Mirror" ("Диоптра или Зерцало", Grand Duchy of Lithuania), featuring an allegorical full-page woodcut and ornamental headpiece. Collection of the Museum of the History of Mogilev.',
		'description_be': 'Разгортка старадрукаванай кнігі «Дыяптра, або Зярцала» (1698, Вялікае Княства Літоўскае) з гравюрай і застаўкай. Зборы Музея гісторыі Магілёва.',
		'description_ru': 'Разворот старопечатной книги «Диоптра, или Зерцало» (1698, Великое княжество Литовское) с гравюрой и заставкой. Из собрания Музея истории Могилёва.',
		'categories': ('1698 books', 'Grand Duchy of Lithuania', 'Church Slavonic-language books', 'Printing in Belarus'),
	},
	{
		'slug': 'kniga-nebo-novoe',
		'filename': 'Ioanniky Galyatovsky - Nebo Novoe engraved title page by Vasil Vashchanka (Mogilev, Maksim Vashchanka press, 1699) - Maslennikov Art Museum.jpg',
		'author_wikitext': 'Ioanniky Galyatovsky (c. 1620–1688); engraving by Vasil Vashchanka',
		'date_wikitext': '1699',
		'description_en': 'Engraved title page (signed "Василей В:" by Vasil Vashchanka) of "Nebo Novoe" ("Небо новое з новыми звѣздами сотворенное") by Ioanniky Galyatovsky, printed in Mogilev (Mahilioŭ) at Maksim Vashchanka\'s printing house in 1699 — a landmark of 17th-century Belarusian book engraving. Collection of the P. V. Maslennikov Mogilev Regional Art Museum.',
		'description_be': 'Гравіраваны тытульны аркуш кнігі Іанікія Галятоўскага «Неба новае» (Магілёў, друкарня Максіма Вашчанкі, гравёр Васіль Вашчанка, 1699) — помнік беларускага старадрукавання. Зборы Магілёўскага абласнога мастацкага музея імя П. В. Масленікава.',
		'description_ru': 'Гравированный титульный лист книги Иоанникия Галятовского «Небо новое» (Могилёв, типография Максима Вощанки, гравёр Василий Вощанка, 1699) — памятник белорусского книгопечатания. Из собрания Могилёвского областного художественного музея им. П. В. Масленикова.',
		'categories': ('1699 books', 'Mogilev', 'Printing in Belarus', 'Church Slavonic-language books'),
	},
	{
		'slug': 'kniga-zhitija-svjatih-2',
		'filename': 'Dmitry Rostovsky - Zhitiya Svyatykh October leaf with woodcut headpiece (1702) - Vetka Museum.jpg',
		'author_wikitext': 'Demetrius of Rostov (1651–1709)',
		'date_wikitext': '1702',
		'description_en': 'Printed leaf with Baroque Cyrillic woodcut headpiece and ornamental initial from "Lives of the Saints" ("Жития святых", Feast of the Intercession of the Theotokos, October) by Demetrius of Rostov (1702). Collection of the Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Аркуш з кнігі Дзмітрыя Растоўскага «Жыціі святых» (1702) з гравіраванай застаўкай і ініцыялам. Зборы Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Лист из книги Димитрия Ростовского «Жития святых» (1702) с гравированной заставкой и инициалом. Из собрания Ветковского музея старообрядчества и белорусских традиций им. Ф. Р. Шклярова.',
		'categories': ('1702 books', 'Church Slavonic-language books'),
	},
	{
		'slug': 'knga-checc-mne',
		'filename': 'Chetyi-Minei Church Slavonic printed leaf (1704) - Navahrudak Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1704',
		'description_en': 'Printed Church Slavonic leaf from "Chetyi-Minei" (Menologion, 1704). Collection of the Navahrudak Historical and Local Lore Museum.',
		'description_be': 'Аркуш са старадрукаванай кнігі «Чэцці-Мінеі» (1704). Зборы Навагрудскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Лист из старопечатной книги «Четьи-Минеи» (1704). Из собрания Новогрудского историко-краеведческого музея.',
		'categories': ('1704 books', 'Church Slavonic-language books'),
	},
	{
		'slug': 'kniga-chasovnik-4',
		'filename': 'Chasovnik Church Slavonic two-color printed leaf with woodcut headpiece (1713) - Vetka Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1713',
		'description_en': 'Printed Church Slavonic leaf with black-and-red ornamental headpiece and vyaz lettering from a 1713 "Chasovnik" (Horologion). Collection of the Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Аркуш са старадрукаванага «Часоўніка» 1713 года з чырвона-чорным арнаментам і вяззю. Зборы Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Лист из старопечатного «Часовника» 1713 года с красно-чёрным орнаментом и вязью. Из собрания Ветковского музея старообрядчества и белорусских традиций им. Ф. Р. Шклярова.',
		'categories': ('1713 books', 'Church Slavonic-language books'),
	},
	{
		'slug': 'kniga-statut-wielkiego-xiestwa-litewskiego',
		'filename': 'Statute of the Grand Duchy of Lithuania 1744 Vilna Academy Press Augustus III privilege and Pahonia coat of arms - Mogilev Regional Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1744',
		'description_en': 'Open spread of the 1744 Vilna Academy Press edition of the Statute of the Grand Duchy of Lithuania ("Statut Wielkiego Xięstwa Litewskiego"), showing the engraved coat of arms of the Polish–Lithuanian Commonwealth (White Eagle and Pahonia) and King Augustus III\'s printing privilege. Collection of the E. R. Ramanau Mogilev Regional Museum of Local Lore.',
		'description_be': 'Разгортка віленскага выдання Статута Вялікага Княства Літоўскага 1744 года з гербам Рэчы Паспалітай (Арол і Пагоня) і прывілеем караля Аўгуста III. Зборы Магілёўскага абласнога краязнаўчага музея імя Е. Р. Раманава.',
		'description_ru': 'Разворот виленского издания Статута Великого княжества Литовского 1744 года с гербом Речи Посполитой (Орёл и Погоня) и привилеем короля Августа III. Из собрания Могилёвского областного краеведческого музея им. Е. Р. Романова.',
		'categories': ('Statutes of Lithuania', 'Grand Duchy of Lithuania', 'Polish-Lithuanian Commonwealth', '1744 books'),
	},
	{
		'slug': 'kniga-voenniji-ustav',
		'filename': 'Imperial Russian-German Military Regulations Voenny Ustav Kriegs-Reglement title page (1748) - Kobryn Suvorov Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1748',
		'description_en': 'Bilingual Russian–German title page and heraldic ex-libris of the 1748 Imperial Military Regulations ("Военной Уставъ съ Артикуломъ военнымъ / Kriegs-Reglement"). Collection of the A. V. Suvorov Kobryn Military Historical Museum.',
		'description_be': 'Тытульны аркуш двухмоўнага руска-нямецкага «Ваеннага статута» 1748 года з гербавым экслібрысам. Зборы Кобрынскага ваенна-гістарычнага музея імя А. В. Суворава.',
		'description_ru': 'Титульный лист двуязычного русско-немецкого «Военного устава» 1748 года с гербовым экслибрисом. Из собрания Кобринского военно-исторического музея им. А. В. Суворова.',
		'categories': ('1748 books', 'Alexander Suvorov'),
	},
	{
		'slug': 'kniga-1',
		'filename': 'Mikolaj Krzysztof Radziwill Sierotka - Jerosolymitana Peregrinatio engraved title page (Gyor, 1753) - Nesvizh Castle.jpg',
		'author_wikitext': 'Mikołaj Krzysztof Radziwiłł "the Orphan" (1549–1616)',
		'date_wikitext': '1753',
		'description_en': 'Engraved Baroque title page of the 1753 Győr (Jaurini) Latin edition of "Jerosolymitana Peregrinatio" by Prince Mikołaj Krzysztof Radziwiłł "Sierotka" (1549–1616), Duke of Olyka and Nesvizh, translated into Latin by Tomasz Treter. Collection of the National Historical and Cultural Museum-Reserve "Nesvizh".',
		'description_be': 'Гравіраваны тытульны аркуш лацінскага выдання 1753 года «Іерусалімскай пілігрымкі» Мікалая Крыштафа Радзівіла Сіроткі (1549–1616). Зборы Нацыянальнага гісторыка-культурнага музея-запаведніка «Нясвіж».',
		'description_ru': 'Гравированный титульный лист латинского издания 1753 года «Иерусалимского паломничества» Николая Криштофа Радзивилла Сиротки (1549–1616). Из собрания Национального историко-культурного музея-заповедника «Несвиж».',
		'categories': ('1753 books', 'House of Radziwiłł', 'Niasviž Castle Complex'),
	},
	{
		'slug': 'kniga-chasoslov',
		'filename': 'Chasoslov Church Slavonic printed leaf with woodcut headpiece (1772) - Vetka Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1772',
		'description_en': 'Printed Church Slavonic leaf with Baroque woodcut headpiece and red vyaz heading from a 1772 "Chasoslov" (Book of Hours). Collection of the Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Аркуш са старадрукаванага «Часаслова» 1772 года з гравіраванай застаўкай і кінаварнай вяззю. Зборы Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Лист из старопечатного «Часослова» 1772 года с гравированной заставкой и киноварной вязью. Из собрания Ветковского музея старообрядчества и белорусских традиций им. Ф. Р. Шклярова.',
		'categories': ('1772 books', 'Church Slavonic-language books'),
	},
	{
		'slug': 'knga-chasonk',
		'filename': 'Chasoslov Church Slavonic open spread with ornamental border and vyaz (1773) - Mogilev History Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1773',
		'description_en': 'High-resolution open spread of a 1773 Church Slavonic "Chasoslov" (Book of Hours) featuring an engraved ornamental border, headpiece, and two-color typography. Collection of the Museum of the History of Mogilev.',
		'description_be': 'Разгортка старадрукаванага «Часаслова» 1773 года з гравіраванай рамкай і застаўкай. Зборы Музея гісторыі Магілёва.',
		'description_ru': 'Разворот старопечатного «Часослова» 1773 года с гравированной рамкой и заставкой. Из собрания Музея истории Могилёва.',
		'categories': ('1773 books', 'Church Slavonic-language books', 'Mogilev'),
	},
	{
		'slug': 'kniga-psaltir-11',
		'filename': 'Psaltir Church Slavonic leaf with woodcut headpiece and initial (1780) - Vetka Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1780',
		'description_en': 'Printed Church Slavonic leaf with woodcut headpiece and ornamental initial from a 1780 "Psaltir" (Psalter). Collection of the Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Аркуш са старадрукаванага «Псалтыра» 1780 года з застаўкай і гравіраваным ініцыялам. Зборы Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Лист из старопечатной «Псалтири» 1780 года с заставкой и гравированным инициалом. Из собрания Ветковского музея старообрядчества и белорусских традиций им. Ф. Р. Шклярова.',
		'categories': ('1780 books', 'Church Slavonic-language books'),
	},
	{
		'slug': 'kniga-vrachebnoe-vezchestvoslovie',
		'filename': 'Nestor Maksimovich-Ambodik - Vrachebnoe veshchestvoslovie hand-colored engraved frontispiece (1784) - Mogilev Regional Museum.jpg',
		'author_wikitext': 'Nestor Maksimovich-Ambodik (1744–1812)',
		'date_wikitext': '1784',
		'description_en': 'Hand-colored double-page engraved allegorical and botanical frontispiece with medallion portrait of Empress Catherine II from "Medical Materia Medica" ("Врачебное веществословие", 1783–1784) by physician and botanist Nestor Maksimovich-Ambodik (1744–1812). Collection of the E. R. Ramanau Mogilev Regional Museum of Local Lore.',
		'description_be': 'Расфарбаваны ад рукі гравіраваны батанічна-алегарычны франтыспіс кнігі Нестара Максімовіча-Амбодзіка «Врачебное веществословие» (1783–1784). Зборы Магілёўскага абласнога краязнаўчага музея імя Е. Р. Раманава.',
		'description_ru': 'Раскрашенный вручную гравированный ботанико-аллегорический фронтиспис книги Нестора Максимовича-Амбодика «Врачебное веществословие» (1783–1784). Из собрания Могилёвского областного краеведческого музея им. Е. Р. Романова.',
		'categories': ('1784 books', 'Medicine in Belarus'),
	},
	{
		'slug': 'kniga-limonar',
		'filename': 'Limonar Church Slavonic printed page with ornamental headpiece and red lettering (1785) - Vetka Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1785',
		'description_en': 'Crisp two-color Church Slavonic opening leaf of "Limonar, or Spiritual Meadow" ("Лимонарь сирѣчь цвѣтникъ", 1785) with engraved headpiece and rubricated heading. Collection of the Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Пачатковы аркуш старадрукаванай кнігі «Ліманар, або Кветнік» (1785) з гравіраванай застаўкай і кінаварным загалоўкам. Зборы Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Начальный лист старопечатной книги «Лимонарь, сиречь цветник» (1785) с гравированной заставкой и киноварным заголовком. Из собрания Ветковского музея старообрядчества и белорусских традиций им. Ф. Р. Шклярова.',
		'categories': ('1785 books', 'Church Slavonic-language books'),
	},
	{
		'slug': 'kniga-prolog-2',
		'filename': 'Prolog Church Slavonic printed leaf with woodcut headpiece and red initial (1786) - Vetka Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1786',
		'description_en': 'Printed Church Slavonic leaf with floral woodcut headpiece and rubricated initial from a 1786 "Prolog" (Synaxarion). Collection of the Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Аркуш са старадрукаванага «Пралога» 1786 года з гравіраванай застаўкай і чырвоным ініцыялам. Зборы Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Лист из старопечатного «Пролога» 1786 года с гравированной заставкой и красным инициалом. Из собрания Ветковского музея старообрядчества и белорусских традиций им. Ф. Р. Шклярова.',
		'categories': ('1786 books', 'Church Slavonic-language books'),
	},
	{
		'slug': 'kniga-cvetnik',
		'filename': 'Tsvetnik Church Slavonic printed leaf with ornamental headpiece (1790) - Vetka Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1790',
		'description_en': 'Printed Church Slavonic leaf with Baroque woodcut headpiece from a 1790 "Tsvetnik" (Florilegium). Collection of the Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Аркуш са старадрукаванага «Кветніка» 1790 года з арнаментальнай застаўкай. Зборы Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Лист из старопечатного «Цветника» 1790 года с орнаментальной заставкой. Из собрания Ветковского музея старообрядчества и белорусских традиций им. Ф. Р. Шклярова.',
		'categories': ('1790 books', 'Church Slavonic-language books'),
	},
	{
		'slug': 'kniga-evangelie-uchitelnoe-2',
		'filename': 'Evangelie Uchitelnoe Church Slavonic printed leaf with engraved initial (1790) - Vetka Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1790',
		'description_en': 'Printed Church Slavonic leaf with woodcut headpiece and decorative initial from a 1790 "Evangelie Uchitelnoe" (Didactic Gospel). Collection of the Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Аркуш са старадрукаванага «Евангелля вучыцельнага» 1790 года з застаўкай і ініцыялам. Зборы Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Лист из старопечатного «Евангелия учительного» 1790 года с заставкой и инициалом. Из собрания Ветковского музея старообрядчества и белорусских традиций им. Ф. Р. Шклярова.',
		'categories': ('1790 books', 'Church Slavonic-language books'),
	},
	# --- 4. 1796-1905 Rare Belarusian, Polish & Russian Editions (35) ---
	{
		'slug': 'knga-blagochestivejishja-samoderzhavnejishja-velikja-gosudarini-imperatrici-ekaterini-vtorija-uchrezhdenja-dlja-upravlenja-gubernji-vserossjiskja-imperi-v-koih-stolici',
		'filename': 'Empress Catherine II Statutes for Provincial Administration printed in Grodno title page (1796) - Hrodna Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1796',
		'description_en': 'Title page of the bilingual Russian–Polish edition of Empress Catherine II\'s Statutes for the Administration of Governorates ("Учрежденія для управленія губерній Всероссійскія Имперіи"), printed in Grodno (Hrodna) in 1796 ("Въ Гроднѣ 1796 года"). Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Тытульны аркуш руска-польскага выдання «Устаноў для кіравання губернямі» Кацярыны II, надрукаванага ў Гродне ў 1796 годзе. Зборы Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Титульный лист русско-польского издания «Учреждений для управления губерний» Екатерины II, напечатанного в Гродно в 1796 году. Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('1796 books', 'Hrodna', 'Printing in Belarus'),
	},
	{
		'slug': 'kniga-versuch-einer-kriegs-geschichte-des-grafen-alexander-suworow-rymnikski',
		'filename': 'Johann Friedrich Anthing - Versuch einer Kriegs-Geschichte des Grafen Alexander Suworow Rymnikski frontispiece and title page (Gotha, 1795-1796) - Kobryn Suvorov Museum.jpg',
		'author_wikitext': 'Johann Friedrich Anthing (1753–1805)',
		'date_wikitext': '1795',
		'description_en': 'Engraved allegorical portrait frontispiece and title page of the lifetime biography of Field Marshal Alexander Suvorov, "Versuch einer Kriegs-Geschichte des Grafen Alexander Suworow Rymnikski" by his adjutant Johann Friedrich Anthing (Gotha, 1795). Collection of the A. V. Suvorov Kobryn Military Historical Museum.',
		'description_be': 'Гравіраваны франтыспіс і тытульны аркуш прыжыццёвай біяграфіі Аляксандра Суворава аўтарства Іагана Фрыдрыха Анцінга (Гота, 1795). Зборы Кобрынскага ваенна-гістарычнага музея імя А. В. Суворава.',
		'description_ru': 'Гравированный фронтиспис и титульный лист прижизненной биографии Александра Суворова авторства Иоганна Фридриха Антинга (Гота, 1795). Из собрания Кобринского военно-исторического музея им. А. В. Суворова.',
		'categories': ('1796 books', 'Alexander Suvorov'),
	},
	{
		'slug': 'kniga-histoire-des-campagnes-du-comte-alexandre-suvorow-rymnikski',
		'filename': 'Histoire des campagnes du comte Alexandre Suworow Rymnikski portrait frontispiece and title page (London, 1799) - Kobryn Suvorov Museum.jpg',
		'author_wikitext': 'Johann Friedrich Anthing (1753–1805)',
		'date_wikitext': '1799',
		'description_en': 'Engraved portrait frontispiece and French title page of "Histoire des campagnes du comte Alexandre Suworow Rymnikski" (London, 1799). Collection of the A. V. Suvorov Kobryn Military Historical Museum.',
		'description_be': 'Партрэтны франтыспіс і тытульны аркуш французскага выдання «Histoire des campagnes du comte Alexandre Suworow Rymnikski» (Лондан, 1799). Зборы Кобрынскага ваенна-гістарычнага музея імя А. В. Суворава.',
		'description_ru': 'Портретный фронтиспис и титульный лист французского издания «Histoire des campagnes du comte Alexandre Suworow Rymnikski» (Лондон, 1799). Из собрания Кобринского военно-исторического музея им. А. В. Суворова.',
		'categories': ('1799 books', 'Alexander Suvorov'),
	},
	{
		'slug': 'kniga-history-of-the-campaigns-of-count-alexander-suworov-rymnikski',
		'filename': 'Johann Friedrich Anthing - History of the Campaigns of Count Alexander Suworow Rymnikski portrait frontispiece and title page (London, 1799) - Kobryn Suvorov Museum.jpg',
		'author_wikitext': 'Johann Friedrich Anthing (1753–1805)',
		'date_wikitext': '1799',
		'description_en': 'Engraved medallion portrait frontispiece and English title page of "History of the Campaigns of Count Alexander Suworow Rymnikski" by Johann Friedrich Anthing (London, 1799). Collection of the A. V. Suvorov Kobryn Military Historical Museum.',
		'description_be': 'Партрэтны франтыспіс і тытульны аркуш англійскага выдання біяграфіі Аляксандра Суворава (Лондан, 1799). Зборы Кобрынскага ваенна-гістарычнага музея імя А. В. Суворава.',
		'description_ru': 'Портретный фронтиспис и титульный лист английского издания биографии Александра Суворова (Лондон, 1799). Из собрания Кобринского военно-исторического музея им. А. В. Суворова.',
		'categories': ('1799 books', 'Alexander Suvorov'),
	},
	{
		'slug': 'kniga-anekdoti-ili-dostopamjatnie-skazanija-o-ego-svetlosti-generale-feldmarshale-knjaze-mihaile-larionoviche-golenizcheve-kutuzove-smolenskom',
		'filename': 'Anecdotes of Field Marshal Prince Mikhail Kutuzov-Smolensky title page (St. Petersburg, 1814) - Kobryn Suvorov Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1814',
		'description_en': 'Title page of "Anecdotes, or Memorable Tales of His Serene Highness General Field Marshal Prince Mikhail Larionovich Golenishchev-Kutuzov-Smolensky" (St. Petersburg, 1814). Collection of the A. V. Suvorov Kobryn Military Historical Museum.',
		'description_be': 'Тытульны аркуш кнігі «Анекдоты, або памятныя паданні пра генерал-фельдмаршала князя М. І. Галянішчава-Кутузава-Смаленскага» (Санкт-Пецярбург, 1814). Зборы Кобрынскага ваенна-гістарычнага музея імя А. В. Суворава.',
		'description_ru': 'Титульный лист книги «Анекдоты, или достопамятные сказания о генерал-фельдмаршале князе М. И. Голенищеве-Кутузове-Смоленском» (Санкт-Петербург, 1814). Из собрания Кобринского военно-исторического музея им. А. В. Суворова.',
		'categories': ('1814 books', 'Mikhail Kutuzov'),
	},
	{
		'slug': 'kniga-sluzhbnik',
		'filename': 'Sluzhebnik Church Slavonic ornamental border title page (1834) - Uzda Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1834',
		'description_en': 'Engraved ornamental title page of an 1834 Church Slavonic "Sluzhebnik" (Liturgikon). Collection of the Uzda District Museum of Local Lore.',
		'description_be': 'Арнаментальны тытульны аркуш царкоўнаславянскага «Служэбніка» 1834 года. Зборы Уздзенскага раённага гісторыка-краязнаўчага музея.',
		'description_ru': 'Орнаментальный титульный лист церковнославянского «Служебника» 1834 года. Из собрания Узденского районного историко-краеведческого музея.',
		'categories': ('1834 books', 'Church Slavonic-language books'),
	},
	{
		'slug': 'knga-kurs-czwartoletni-1843-1844-literatury-slawianskiej-wykladanej-w-kollegium-francuzkiem',
		'filename': 'Adam Mickiewicz - Kurs czwartoletni Literatury slawianskiej w Kollegium Francuzkiem cover (Paris, 1845) - Navahrudak Mickiewicz Museum.jpg',
		'author_wikitext': 'Adam Mickiewicz (1798–1855)',
		'date_wikitext': '1845',
		'description_en': 'Lifetime Paris edition cover of Adam Mickiewicz\'s (1798–1855) fourth-year Collège de France lectures on Slavic literature, "Kurs czwartoletni (1843–1844) Literatury sławiańskiej wykładanej w Kollegium Francuzkiem" (Paris, 1845). Collection of the Adam Mickiewicz House-Museum in Navahrudak.',
		'description_be': 'Вокладка прыжыццёвага парыжскага выдання лекцый Адама Міцкевіча ў Калеж дэ Франс «Kurs czwartoletni (1843–1844) Literatury sławiańskiej» (Парыж, 1845). Зборы Дома-музея Адама Міцкевіча ў Навагрудку.',
		'description_ru': 'Обложка прижизненного парижского издания лекций Адама Мицкевича в Коллеж де Франс «Kurs czwartoletni (1843–1844) Literatury sławiańskiej» (Париж, 1845). Из собрания Дома-музея Адама Мицкевича в Новогрудке.',
		'categories': ('Adam Mickiewicz', '1845 books'),
	},
	{
		'slug': 'kniga-psaltyr',
		'filename': 'Psaltyr Church Slavonic leaf with floral headpiece and red initial (1851) - Uzda Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1851',
		'description_en': 'Two-color Church Slavonic opening leaf with engraved floral headpiece and ornamental red initial from an 1851 "Psaltyr" (Psalter). Collection of the Uzda District Museum of Local Lore.',
		'description_be': 'Аркуш царкоўнаславянскага «Псалтыра» 1851 года з гравіраванай расліннай застаўкай і кінаварным ініцыялам. Зборы Уздзенскага раённага гісторыка-краязнаўчага музея.',
		'description_ru': 'Лист церковнославянской «Псалтири» 1851 года с гравированной растительной заставкой и киноварным инициалом. Из собрания Узденского районного историко-краеведческого музея.',
		'categories': ('1851 books', 'Church Slavonic-language books'),
	},
	{
		'slug': 'knga-powiesci-i-opowiadania',
		'filename': 'Jozef Korzeniowski - Powiesci i opowiadania title page (Wilno, Jozef Zawadzki, 1855) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Józef Korzeniowski (1797–1863)',
		'date_wikitext': '1855',
		'description_en': 'Title page of "Powieści i opowiadania Józefa Korzeniowskiego", Series III, printed by Józef Zawadzki in Vilna (1855). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Тытульны аркуш кнігі Юзафа Кажанеўскага «Powieści i opowiadania» (Вільня, друкарня Юзафа Завадскага, 1855). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Титульный лист книги Юзефа Коженевского «Powieści i opowiadania» (Вильно, типография Юзефа Завадского, 1855). Из собрания Музея Максима Богдановича.',
		'categories': ('1855 books', 'Vilnius'),
	},
	{
		'slug': 'knga-pamietniki-jana-duklana-ochockiego',
		'filename': 'Jozef Ignacy Kraszewski - Pamietniki Jana Duklana Ochockiego Vol. 1 title page (Wilno, 1857) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Józef Ignacy Kraszewski (1812–1887)',
		'date_wikitext': '1857',
		'description_en': 'Title page of Volume 1 of "Pamiętniki Jana Duklana Ochockiego", transcribed and edited by Józef Ignacy Kraszewski (1812–1887), printed by Józef Zawadzki in Vilna (1857). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Тытульны аркуш першага тома «Успамінаў Яна Дуклана Ахоцкага» ў апрацоўцы Юзафа Ігнацыя Крашэўскага (Вільня, 1857). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Титульный лист первого тома «Воспоминаний Яна Дуклана Охоцкого» в редакции Юзефа Игнатия Крашевского (Вильно, 1857). Из собрания Музея Максима Богдановича.',
		'categories': ('Józef Ignacy Kraszewski', '1857 books', 'Vilnius'),
	},
	{
		'slug': 'pisma-adama-mickiewicza--proizvedenija-adama-mickevicha',
		'filename': 'Adam Mickiewicz - Pisma Vol. II engraved illustration and title page (Warsaw, 1858) - Museum of Belarusian Literature History.jpg',
		'author_wikitext': 'Adam Mickiewicz (1798–1855)',
		'date_wikitext': '1858',
		'description_en': 'Engraved frontispiece illustration and title page of Volume II of "Pisma Adama Mickiewicza" (Warsaw: S. H. Merzbach, 1858), containing "Konrad Wallenrod", "Grażyna", and "Dziady". Collection of the State Museum of the History of Belarusian Literature.',
		'description_be': 'Гравіраваная ілюстрацыя і тытульны аркуш другога тома «Pisma Adama Mickiewicza» (Варшава, 1858). Зборы Дзяржаўнага музея гісторыі беларускай літаратуры.',
		'description_ru': 'Гравированная иллюстрация и титульный лист второго тома «Pisma Adama Mickiewicza» (Варшава, 1858). Из собрания Государственного музея истории белорусской литературы.',
		'categories': ('Adam Mickiewicz', '1858 books'),
	},
	{
		'slug': 'liublinskaia-uniia-ili-posldnee-soedinenie-litovskago-kniazhestva-s-polskim-korolevstvom-na-liublinskom-seim-v-1569-godu',
		'filename': 'Mikhail Koyalovich - Union of Lublin 1569 monograph title page (1863) - Baranavichy Museum.jpg',
		'author_wikitext': 'Mikhail Koyalovich (1828–1891)',
		'date_wikitext': '1863',
		'description_en': 'High-resolution title page of historian Mikhail Koyalovich\'s (1828–1891) monograph "The Union of Lublin, or the Final Joining of the Grand Duchy of Lithuania with the Kingdom of Poland at the Sejm of Lublin in 1569" ("Люблинская унія...", 1863). Collection of the Baranavichy Local History Museum.',
		'description_be': 'Тытульны аркуш манаграфіі гісторыка Міхаіла Каяловіча (1828–1891) «Люблінская унія... на Люблінскім сойме ў 1569 годзе» (1863). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Титульный лист монографии историка Михаила Кояловича (1828–1891) «Люблинская уния... на Люблинском сейме в 1569 году» (1863). Из собрания Барановичского краеведческого музея.',
		'categories': ('Union of Lublin', 'Grand Duchy of Lithuania', '1863 books'),
	},
	{
		'slug': 'kniga-prawo-spadkowe',
		'filename': 'Jozef Louis - Prawo spadkowe title page (Warsaw, 1865) - Dzerzhinovo Museum.jpg',
		'author_wikitext': 'Józef Wawel-Louis (1832–1898)',
		'date_wikitext': '1865',
		'description_en': 'High-resolution title page of "Prawo spadkowe" (Inheritance Law) by Polish jurist and historian Józef Wawel-Louis (1832–1898), published in Warsaw in 1865. Collection of the Dzerzhinovo Museum-Estate.',
		'description_be': 'Тытульны аркуш юрыдычнай працы Юзафа Вавель-Луіса «Prawo spadkowe» (Варшава, 1865). Зборы Музея-сядзібы «Дзяржынава».',
		'description_ru': 'Титульный лист юридического труда Юзефа Вавель-Луиса «Prawo spadkowe» (Варшава, 1865). Из собрания Музея-усадьбы «Дзержиново».',
		'categories': ('1865 books',),
	},
	{
		'slug': 'knga-arheograficheskji-sbornik-dokumentov-otnosjazchihsja-k-istori-sverozapadnoji-rusi-izdavaemiji-pri-upravlenii-vilenskogo-uchebnogo-okruga--tom-4',
		'filename': 'Archeographical Collection of Documents on the History of Northwestern Rus Vol. 4 cover (Vilna, 1867) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Vilna Educational District Archeographical Commission',
		'date_wikitext': '1867',
		'description_en': 'Cover of Volume 4 of the "Archeographical Collection of Documents Relating to the History of Northwestern Rus" ("Археографическій сборникъ документовъ относящихся къ исторіи Сѣверо-Западной Руси", Vilna, 1867), publishing 1508–1612 charters. Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Вокладка чацвёртага тома «Археаграфічнага зборніка дакументаў, якія адносяцца да гісторыі Паўночна-Заходняй Русі» (Вільня, 1867). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Обложка четвёртого тома «Археографического сборника документов, относящихся к истории Северо-Западной Руси» (Вильна, 1867). Из собрания Минского областного краеведческого музея.',
		'categories': ('1867 books', 'Vilnius'),
	},
	{
		'slug': 'kniga-dziela-jozefa-korzenieowskiego',
		'filename': 'Jozef Korzeniowski - Dziela Vol. IV title page (Warsaw, 1871) - Dzerzhinovo Museum.jpg',
		'author_wikitext': 'Józef Korzeniowski (1797–1863)',
		'date_wikitext': '1871',
		'description_en': 'High-resolution title page of Volume IV of the complete works of Józef Korzeniowski ("Dzieła Józefa Korzeniowskiego", Warsaw: S. Lewental, 1871). Collection of the Dzerzhinovo Museum-Estate.',
		'description_be': 'Тытульны аркуш чацвёртага тома поўнага збору твораў Юзафа Кажанеўскага (Варшава, 1871). Зборы Музея-сядзібы «Дзяржынава».',
		'description_ru': 'Титульный лист четвёртого тома полного собрания сочинений Юзефа Коженевского (Варшава, 1871). Из собрания Музея-усадьбы «Дзержиново».',
		'categories': ('1871 books',),
	},
	{
		'slug': 'knga-poezye-ludwika-kondratowicza-wladyslawa-syrokomli-tom-8',
		'filename': 'Wladyslaw Syrokomla - Poezye Ludwika Kondratowicza Vol. VIII title page (Warsaw, 1872) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Władysław Syrokomla / Ludwik Kondratowicz (1823–1862)',
		'date_wikitext': '1872',
		'description_en': 'Title page of Volume VIII of the collected poetry of Belarusian–Polish poet Władysław Syrokomla ("Poezye Ludwika Kondratowicza", Warsaw, 1872). Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Тытульны аркуш восьмага тома паэзіі Уладзіслава Сыракомлі (Людвіка Кандратовіча, Варшава, 1872). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Титульный лист восьмого тома поэзии Владислава Сырокомли (Людвика Кондратовича, Варшава, 1872). Из собрания Минского областного краеведческого музея.',
		'categories': ('Władysław Syrokomla', '1872 books'),
	},
	{
		'slug': 'kniga-litovskie-eparhialnie-vedomosti',
		'filename': 'Litovskie Eparkhialnye Vedomosti No. 1 front page (Vilna, 15 January 1873) - Luninets Museum.jpg',
		'author_wikitext': 'Lithuanian Orthodox Diocese',
		'date_wikitext': '1873-01-15',
		'description_en': 'Front page of issue No. 1 (15 January 1873) of "Litovskie Eparkhialnye Vedomosti" ("Литовскія Епархіальныя Вѣдомости"), printed in Vilna. Collection of the Luninets District Local History Museum.',
		'description_be': 'Першая старонка № 1 (15 студзеня 1873) часопіса «Литовскія Епархіальныя Вѣдомости» (Вільня). Зборы Лунінецкага раённага краязнаўчага музея.',
		'description_ru': 'Первая страница № 1 (15 января 1873) издания «Литовские епархиальные ведомости» (Вильна). Из собрания Лунинецкого районного краеведческого музея.',
		'categories': ('1873 books', 'Vilnius'),
	},
	{
		'slug': 'kniga-iran',
		'filename': 'Carl Ritter - Iran Russian Geographical Society edition title page (St. Petersburg, 1874) - Dzerzhinovo Museum.jpg',
		'author_wikitext': 'Carl Ritter (1779–1859); translated by Nikolay Khanykov (1819–1878)',
		'date_wikitext': '1874',
		'description_en': 'High-resolution title page of the Imperial Russian Geographical Society edition of Carl Ritter\'s "Iran" ("Иранъ", Part I, translated and supplemented by N. V. Khanykov, St. Petersburg, 1874). Collection of the Dzerzhinovo Museum-Estate.',
		'description_be': 'Тытульны аркуш выдання Імператарскага рускага геаграфічнага таварыства «Іран» Карла Рытэра (Санкт-Пецярбург, 1874). Зборы Музея-сядзібы «Дзяржынава».',
		'description_ru': 'Титульный лист издания Императорского русского географического общества «Иран» Карла Риттера (Санкт-Петербург, 1874). Из собрания Музея-усадьбы «Дзержиново».',
		'categories': ('Carl Ritter', '1874 books'),
	},
	{
		'slug': 'knga-typy-i-orazki-krakowskie',
		'filename': 'Michal Balucki - Typy i obrazki krakowskie published by Eliza Orzeszkowa title page (Wilno, 1881) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Michał Bałucki (1837–1901)',
		'date_wikitext': '1881',
		'description_en': 'Title page of Michał Bałucki\'s (1837–1901) "Typy i obrazki krakowskie", published in Vilna in 1881 by Eliza Orzeszkowa\'s publishing house ("Wydawnictwa E. Orzeszkowej i S-ki"). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Тытульны аркуш кнігі Міхала Балуцкага «Typy i obrazki krakowskie», выдадзенай у Вільні ў 1881 годзе выдавецтвам Элізы Ажэшкі («Wydawnictwa E. Orzeszkowej i S-ki»). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Титульный лист книги Михала Балуцкого «Typy i obrazki krakowskie», изданной в Вильно в 1881 году издательством Элизы Ожешко («Wydawnictwa E. Orzeszkowej i S-ki»). Из собрания Музея Максима Богдановича.',
		'categories': ('Eliza Orzeszkowa', '1881 books', 'Vilnius'),
	},
	{
		'slug': 'katalog-predmetam-iskusstva-sostavljajuzchim-sobranie-knjazja-fedora-ivanovicha-paskevicha',
		'filename': 'Catalog of the Art Collection of Prince Fyodor Ivanovich Paskevich Gomel Palace cover (St. Petersburg, 1885) - Gomel Palace.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1885',
		'description_en': 'Cover of the "Catalog of Art Objects Comprising the Collection of Prince Fyodor Ivanovich Paskevich (1873–1885)" ("Каталогъ предметамъ искусства, составляющимъ собраніе князя Ѳедора Ивановича Паскевича", St. Petersburg, 1885), documenting the artworks of Gomel Palace. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Вокладка «Каталога прадметаў мастацтва збору князя Фёдара Іванавіча Паскевіча» (Санкт-Пецярбург, 1885), складзенага для Гомельскага палаца. Зборы Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Обложка «Каталога предметам искусства, составляющим собрание князя Фёдора Ивановича Паскевича» (Санкт-Петербург, 1885), описывающего коллекцию Гомельского дворца. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Fedor Ivanovich Paskevich', 'Gomel Palace complex', '1885 books'),
	},
	{
		'slug': 'knga-ogniem-i-mieczem',
		'filename': 'Henryk Sienkiewicz - Ogniem i mieczem Vol. 1 portrait frontispiece and title page (Warsaw, 1885) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Henryk Sienkiewicz (1846–1916)',
		'date_wikitext': '1885',
		'description_en': 'Engraved portrait frontispiece of Henryk Sienkiewicz (1846–1916) and title page of Volume I of the third revised edition of "Ogniem i mieczem" (With Fire and Sword; Warsaw: Gebethner i Wolff, 1885). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Партрэтны франтыспіс і тытульны аркуш першага тома рамана Генрыка Сянкевіча «Агнём і мячом» (Варшава, 1885). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Портретный фронтиспис и титульный лист первого тома романа Генрика Сенкевича «Огнём и мечом» (Варшава, 1885). Из собрания Музея Максима Богдановича.',
		'categories': ('Henryk Sienkiewicz', '1885 books'),
	},
	{
		'slug': 'kniga-ob-absoliutnykh-edinitcakh-v-osobennosti-magnitnykh-i-elektricheskikh',
		'filename': 'Orest Khvolson - On Absolute Magnetic and Electric Units title page (St. Petersburg, 1887) - Dzerzhinovo Museum.jpg',
		'author_wikitext': 'Orest Khvolson (1852–1934)',
		'date_wikitext': '1887',
		'description_en': 'High-resolution title page of Russian physicist Orest Khvolson\'s (1852–1934) treatise "On Absolute Units, Especially Magnetic and Electric" ("Объ абсолютныхъ единицахъ, въ особенности магнитныхъ и электрическихъ", St. Petersburg, 1887). Collection of the Dzerzhinovo Museum-Estate.',
		'description_be': 'Тытульны аркуш працы фізіка Арэста Хвольсана «Пра абсалютныя адзінкі, асабліва магнітныя і электрычныя» (Санкт-Пецярбург, 1887). Зборы Музея-сядзібы «Дзяржынава».',
		'description_ru': 'Титульный лист труда физика Ореста Хвольсона «Об абсолютных единицах, в особенности магнитных и электрических» (Санкт-Петербург, 1887). Из собрания Музея-усадьбы «Дзержиново».',
		'categories': ('Orest Khvolson', '1887 books'),
	},
	{
		'slug': 'knga-istoricheskja-sudbi-polockoji-eparhi-s-drevnjishih-vremen-do-polovini-xix-vka',
		'filename': 'Aleksey Sapunov - Historical Destinies of the Polotsk Diocese title page (Vitebsk, 1889) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Aleksey Sapunov (1851–1924)',
		'date_wikitext': '1889',
		'description_en': 'Title page of Belarusian historian Aleksey Sapunov\'s (1851–1924) monograph "Historical Destinies of the Polotsk Diocese from Ancient Times to the Mid-19th Century" ("Историческія судьбы Полоцкой епархіи", Vitebsk, 1889). Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Тытульны аркуш манаграфіі беларускага гісторыка Аляксея Сапунова «Гістарычныя лёсы Полацкай епархіі» (Віцебск, 1889). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Титульный лист монографии историка Алексея Сапунова «Исторические судьбы Полоцкой епархии» (Витебск, 1889). Из собрания Минского областного краеведческого музея.',
		'categories': ('Polotsk', 'Viciebsk', '1889 books'),
	},
	{
		'slug': 'kniga-historja-ruchu-spolecznego-w-xix-stuleciu',
		'filename': 'Boleslaw Limanowski - Historja ruchu spolecznego w XIX stuleciu title page (Lwow, 1890) - Dzerzhinovo Museum.jpg',
		'author_wikitext': 'Bolesław Limanowski (1835–1935)',
		'date_wikitext': '1890',
		'description_en': 'High-resolution title page of "Historja ruchu społecznego w XIX. stuleciu" (History of the Social Movement in the 19th Century) by Polish historian and statesman Bolesław Limanowski (1835–1935), published in Lwów in 1890. Collection of the Dzerzhinovo Museum-Estate.',
		'description_be': 'Тытульны аркуш працы Баляслава Ліманоўскага «Historja ruchu społecznego w XIX. stuleciu» (Львоў, 1890). Зборы Музея-сядзібы «Дзяржынава».',
		'description_ru': 'Титульный лист труда Болеслава Лимановского «Historja ruchu społecznego w XIX. stuleciu» (Львов, 1890). Из собрания Музея-усадьбы «Дзержиново».',
		'categories': ('Bolesław Limanowski', '1890 books'),
	},
	{
		'slug': 'kniga-vitebskaja-gubernija',
		'filename': 'Vitebsk Governorate Historical-Geographical and Statistical Survey Vol. 1 title page (Vitebsk, 1890) - Vitebsk Museum.jpg',
		'author_wikitext': 'Vitebsk Provincial Statistical Committee (ed. V. A. Sementovsky)',
		'date_wikitext': '1890',
		'description_en': 'Title page of "Vitebsk Governorate: Historical-Geographical and Statistical Survey", Issue 1 ("Витебская губернія: историко-географическій и статистическій обзоръ", Vitebsk Provincial Printing House, 1890). Collection of the Vitebsk Regional Local History Museum.',
		'description_be': 'Тытульны аркуш выдання «Віцебская губерня: гісторыка-геаграфічны і статыстычны агляд», выпуск 1 (Віцебск, 1890). Зборы Віцебскага абласнога краязнаўчага музея.',
		'description_ru': 'Титульный лист издания «Витебская губерния: историко-географический и статистический обзор», выпуск 1 (Витебск, 1890). Из собрания Витебского областного краеведческого музея.',
		'categories': ('Vitebsk Governorate', 'Viciebsk', '1890 books'),
	},
	{
		'slug': 'kniga-reka-zapadnaia-dvina',
		'filename': 'Aleksey Sapunov - Western Dvina River monograph title page with presentation inscription (Vitebsk, 1893) - Vitebsk Museum.jpg',
		'author_wikitext': 'Aleksey Sapunov (1851–1924)',
		'date_wikitext': '1893',
		'description_en': 'Title page with author\'s presentation inscription of Aleksey Sapunov\'s (1851–1924) landmark historical-geographical study "The Western Dvina River" ("Рѣка Западная Двина", Vitebsk, 1893). Collection of the Vitebsk Regional Local History Museum.',
		'description_be': 'Тытульны аркуш з дароўным надпісам гісторыка-геаграфічнай манаграфіі Аляксея Сапунова «Рака Заходняя Дзвіна» (Віцебск, 1893). Зборы Віцебскага абласнога краязнаўчага музея.',
		'description_ru': 'Титульный лист с дарственной надписью историко-географической монографии Алексея Сапунова «Река Западная Двина» (Витебск, 1893). Из собрания Витебского областного краеведческого музея.',
		'categories': ('Daugava', 'Viciebsk', '1893 books'),
	},
	{
		'slug': 'kniga-koran',
		'filename': 'Printed Arabic Quran ornamental opening page (1894) - Kapyl Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1894',
		'description_en': 'Ornamental opening page (Surah Al-Fatihah) of an 1894 printed Arabic Quran preserved in Belarus. Collection of the Kapyl District Local History Museum.',
		'description_be': 'Арнаментальная пачатковая старонка друкаванага арабскага Карана 1894 года. Зборы Капыльскага раённага краязнаўчага музея.',
		'description_ru': 'Орнаментальная начальная страница печатного арабского Корана 1894 года. Из собрания Копыльского районного краеведческого музея.',
		'categories': ('Al-Quran', '1894 books'),
	},
	{
		'slug': 'ocherki-prostonarodnogo-zhitja---bitja-v-vitebskoji--belorussii-i-opisanie-predmetov-obihodnosti',
		'filename': 'Nikolay Nikiforovsky - Sketches of Folk Life in Vitebsk Belarus title page (Vitebsk, 1895) - Vitebsk Museum.jpg',
		'author_wikitext': 'Nikolay Nikiforovsky (1845–1910)',
		'date_wikitext': '1895',
		'description_en': 'Title page of Belarusian ethnographer Nikolay Nikiforovsky\'s (1845–1910) classic study "Sketches of Folk Life in Vitebsk Belarus and Description of Everyday Objects" ("Очерки простонароднаго житья-бытья въ Витебской Бѣлоруссіи", Vitebsk, 1895). Collection of the Vitebsk Regional Local History Museum.',
		'description_be': 'Тытульны аркуш этнаграфічнай працы Мікалая Нікіфароўскага «Нарысы прастанароднага жыцця-быцця ў Віцебскай Беларусі» (Віцебск, 1895). Зборы Віцебскага абласнога краязнаўчага музея.',
		'description_ru': 'Титульный лист этнографического труда Николая Никифоровского «Очерки простонародного житья-бытья в Витебской Белоруссии» (Витебск, 1895). Из собрания Витебского областного краеведческого музея.',
		'categories': ('Vitebsk Governorate', 'Viciebsk', '1895 books'),
	},
	{
		'slug': 'knga-melancholicy',
		'filename': 'Eliza Orzeszkowa - Melancholicy Vol. 1 title page with Hrodna stamp (Warsaw, 1896) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Eliza Orzeszkowa (1841–1910)',
		'date_wikitext': '1896',
		'description_en': 'Title page of "Melancholicy" (Nowele, Vol. I) by Hrodna-based novelist Eliza Orzeszkowa (1841–1910), published in Warsaw in 1896, bearing an archival Hrodna provenance stamp. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Тытульны аркуш зборніка навел Элізы Ажэшкі «Melancholicy» (Варшава, 1896) са штампам гродзенскай бібліятэкі. Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Титульный лист сборника новелл Элизы Ожешко «Melancholicy» (Варшава, 1896) со штампом гродненской библиотеки. Из собрания Музея Максима Богдановича.',
		'categories': ('Eliza Orzeszkowa', 'Hrodna', '1896 books'),
	},
	{
		'slug': 'knga-v-dunin-marcinkevich-i-ego-poema-taras-na-parnas',
		'filename': 'Mitrofan Dovnar-Zapolsky - V. Dunin-Martsinkevich and his poem Taras on Parnassus cover (Vitebsk, 1896) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Mitrofan Dovnar-Zapolsky (1867–1934)',
		'date_wikitext': '1896',
		'description_en': 'Cover of Belarusian historian Mitrofan Dovnar-Zapolsky\'s (1867–1934) pioneering literary study "V. Dunin-Martsinkevich and His Poem \'Taras on Parnassus\'" ("В. Дунинъ-Марцинкевичъ и его поэма «Тарасъ на Парнасѣ»", Vitebsk Provincial Printing House, 1896). Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Вокладка літаратуразнаўчага даследавання Мітрафана Доўнара-Запольскага «В. Дунін-Марцінкевіч і яго паэма “Тарас на Парнасе”» (Віцебск, 1896). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Обложка литературоведческого исследования Митрофана Довнар-Запольского «В. Дунин-Марцинкевич и его поэма “Тарас на Парнасе”» (Витебск, 1896). Из собрания Минского областного краеведческого музея.',
		'categories': ('Vintsent Dunin-Martsinkyevich', 'Viciebsk', '1896 books', 'Printing in Belarus'),
	},
	{
		'slug': 'trudi-obzchestva-minskih-vracheji-za-189899-god',
		'filename': 'Proceedings of the Society of Minsk Physicians for 1898-99 cover (Minsk, 1900) - Museum of the History of Medicine of Belarus.jpg',
		'author_wikitext': 'Society of Minsk Physicians',
		'date_wikitext': '1900',
		'description_en': 'Cover of "Proceedings of the Society of Minsk Physicians for 1898/99" ("Труды Общества Минскихъ врачей за 1898/99 годъ", Minsk Provincial Printing House, 1900). Collection of the Museum of the History of Medicine of Belarus.',
		'description_be': 'Вокладка выдання «Працы Таварыства мінскіх урачоў за 1898/99 год» (Мінск, 1900). Зборы Музея гісторыі медыцыны Беларусі.',
		'description_ru': 'Обложка издания «Труды Общества минских врачей за 1898/99 год» (Минск, 1900). Из собрания Музея истории медицины Беларуси.',
		'categories': ('Medicine in Belarus', 'Minsk', '1900 books'),
	},
	{
		'slug': 'kniga-litovskie-eparhialnie-vedomosti-4',
		'filename': 'Litovskie Eparkhialnye Vedomosti 1902 annual volume title page (Vilna, 1902) - Luninets Museum.jpg',
		'author_wikitext': 'Lithuanian Orthodox Diocese',
		'date_wikitext': '1902',
		'description_en': 'Title page of the 1902 annual volume of "Litovskie Eparkhialnye Vedomosti" ("Литовскія Епархіальныя Вѣдомости", Year 40, edited by Archpriest Ioann Kotovich, Vilna, 1902). Collection of the Luninets District Local History Museum.',
		'description_be': 'Тытульны аркуш гадавога камплекта «Литовскія Епархіальныя Вѣдомости» за 1902 год (Вільня, 1902). Зборы Лунінецкага раённага краязнаўчага музея.',
		'description_ru': 'Титульный лист годового комплекта «Литовские епархиальные ведомости» за 1902 год (Вильна, 1902). Из собрания Лунинецкого районного краеведческого музея.',
		'categories': ('1902 books', 'Vilnius'),
	},
	{
		'slug': 'knga-sudbi-pravoslavja-v-svjazi-s-istoreju-latinstva-i-uni-v-grodnenskoji-guberni-v-hh-stoleti-1794---1900',
		'filename': 'Yevstafy Orlovsky - Destinies of Orthodoxy in Hrodna Governorate 1794-1900 title page (Hrodna, 1903) - Hrodna Museum.jpg',
		'author_wikitext': 'Yevstafy Orlovsky (1863–1913)',
		'date_wikitext': '1903',
		'description_en': 'Title page of Hrodna historian Yevstafy Orlovsky\'s (1863–1913) monograph "Destinies of Orthodoxy in Connection with the History of Latinism and Union in Hrodna Governorate in the 19th Century (1794–1900)" ("Судьбы православія... въ Гродненской губерніи", Hrodna, 1903). Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Тытульны аркуш манаграфіі гродзенскага гісторыка Яўстафія Арлоўскага «Лёсы праваслаўя ў Гродзенскай губерні ў XIX стагоддзі (1794–1900)» (Гродна, 1903). Зборы Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Титульный лист монографии гродненского историка Евстафия Орловского «Судьбы православия в Гродненской губернии в XIX столетии (1794–1900)» (Гродно, 1903). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Grodno Governorate', 'Hrodna', '1903 books'),
	},
	{
		'slug': 'knga-kazk-2',
		'filename': 'Kazki Belarusian folk tales edited by A. K. cover (St. Petersburg, 1904) - Hudzievichy Museum.jpg',
		'author_wikitext': 'A. K. (pseudonymous editor)',
		'date_wikitext': '1904',
		'description_en': 'Cover of the rare pre-revolutionary Belarusian-language folk tale booklet "Kazki" ("Казкі. Выдаў А. К.", St. Petersburg, 1904). Collection of the Hudzievichy State Literary and Local History Museum.',
		'description_be': 'Вокладка дарэвалюцыйнага беларускамоўнага выдання «Казкі. Выдаў А. К.» (Пецярбург, 1904). Зборы Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Обложка дореволюционного белорусскоязычного издания «Казкі. Выдаў А. К.» (Петербург, 1904). Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('Belarusian-language books', '1904 books'),
	},
	{
		'slug': 'knga-ocherki-po-istorii-russkoji-kulturi-2',
		'filename': 'Pavel Milyukov - Outlines of the History of Russian Culture title page (1905) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Pavel Milyukov (1859–1943)',
		'date_wikitext': '1905',
		'description_en': 'Title page of historian Pavel Milyukov\'s (1859–1943) "Outlines of the History of Russian Culture" ("Очерки по исторіи русской культуры", Part I, 1905). Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Тытульны аркуш працы гісторыка Паўла Мілюкова «Нарысы па гісторыі рускай культуры», частка 1 (1905). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Титульный лист труда историка Павла Милюкова «Очерки по истории русской культуры», часть 1 (1905). Из собрания Минского областного краеведческого музея.',
		'categories': ('Pavel Milyukov', '1905 books'),
	},
]


def main() -> None:
	'''Dry-run verify or upload Batch 33 (70 masterpieces, undated treasures, and early printed books).'''
	dry_run = '--dry-run' in sys.argv
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		commons_site.login()

	receipts_path = Path('batch33_receipts.json')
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
		raise RuntimeError(f'Invalid categories in Batch 33: {bad_cats}')

	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for idx, spec in enumerate(ITEMS, start=1):
		slug = spec['slug']
		fname = spec['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate filename in Batch 33: {fname}')
		seen_filenames.add(fname)

		if not dry_run and slug in done_slugs:
			print(f'[{idx}/{total}] Already done: {slug}', flush=True)
			continue

		src_dir = Path(spec.get('src_dir') or 'downloads/batch33_extra')
		raw = json.loads((src_dir / f'{slug}.json').read_text(encoding='utf-8'))
		raw = dict(raw)
		if spec.get('inject_year'):
			yr = int(spec['inject_year'])
			raw['CreatingTimes'] = [{'StartYear': yr, 'EndYear': yr, 'PeriodString': str(yr)}]
		if spec.get('clear_authors'):
			raw['Authors'] = []
		if spec.get('extra_authors'):
			raw['Authors'] = list(raw.get('Authors') or []) + list(spec['extra_authors'])
		rec = parse_exhibit_json(raw)

		local_img = src_dir / f'{slug}.jpg'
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

		summary = f'Upload public domain 2D museum artifact from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
		print(f'BATCH 33 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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

	print(f'BATCH 33 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)
	if bad or redlinks:
		raise SystemExit(1)


if __name__ == '__main__':
	main()
