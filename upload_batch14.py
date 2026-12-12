'''Upload curated, visually & legally verified Batch 14 (33 frameless 2D paintings & icons).

Covers frameless 18th-19th-century paintings and icons across five Belarusian museums
(all visually verified on contact sheets, SHA-1 checked against Commons):
- 10 works from the P. V. Maslenikov Mogilev Regional Art Museum, including Yehuda Pen's
  "Portrait of a Young Man" (1900) and the 18th-century Icon of Our Lady of Belynichi
- 1 icon from the Hrodna State Museum of the History of Religion (Intercession)
- 1 altarpiece painting from the National Historical Museum of Belarus (Agony in the Garden)
- 7 icons from the Zaslawye Historical and Cultural Museum-Reserve
- 14 Old Believer icons from the F. R. Shklyarov Vetka Museum of Old Believers and
  Belarusian Traditions.
'''

import hashlib
import json
import os
from pathlib import Path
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


ITEMS: list[dict[str, Any]] = [
	# --- A. P. V. Maslenikov Mogilev Regional Art Museum (10) ---
	{
		'slug': 'zhivopis-portret-molodogo-cheloveka',
		'filename': 'Yehuda Pen - Portrait of a Young Man (1900) - Mogilev Regional Art Museum.jpg',
		'author_wikitext': '{{Creator:Yury Pen}}',
		'author_death_years': {'Пэн Юдаль Мойшавіч': 1937},
		'date_wikitext': '1900',
		'description_en': 'Oil painting "Portrait of a Young Man" (1900) by Belarusian-Jewish painter Yehuda (Yudel) Pen (1854–1937). Collection of the P. V. Maslenikov Mogilev Regional Art Museum.',
		'description_be': 'Юдаль Пэн (1854–1937). «Партрэт маладога чалавека» (1900). Са збору Магілёўскага абласнога мастацкага музея імя П. В. Масленікава.',
		'description_ru': 'Юдель Пэн (1854–1937). «Портрет молодого человека» (1900). Из собрания Могилёвского областного художественного музея имени П. В. Масленикова.',
		'categories': ('Paintings by Yury Pen', 'Mogilev'),
	},
	{
		'slug': 'ikona-bogomater-belinichskaja-2',
		'filename': 'Icon of Our Lady of Belynichi (18th century) - Mogilev Regional Art Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|century|18}}',
		'description_en': '18th-century Belarusian icon of Our Lady of Belynichi (crowned Virgin Mary holding sceptre and crowned Christ Child with orb). Collection of the P. V. Maslenikov Mogilev Regional Art Museum.',
		'description_be': 'Абраз «Маці Божая Бялыніцкая» (XVIII ст.). Са збору Магілёўскага абласнога мастацкага музея імя П. В. Масленікава.',
		'description_ru': 'Икона «Богоматерь Белыничская» (XVIII в.). Из собрания Могилёвского областного художественного музея имени П. В. Масленикова.',
		'categories': ('Icons in Belarus', '18th-century icons', 'Icons of Virgin Mary', 'Bialyničy', 'Mogilev'),
	},
	{
		'slug': 'ikona-bogomater-smolenskaja-4',
		'filename': 'Icon of Our Lady of Smolensk (1850-1899) - Mogilev Regional Art Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|between|1850|1899}}',
		'description_en': 'Second half of the 19th-century Orthodox icon of Our Lady of Smolensk (Hodegetria). Collection of the P. V. Maslenikov Mogilev Regional Art Museum.',
		'description_be': 'Абраз «Маці Божая Смаленская» (1850–1899). Са збору Магілёўскага абласнога мастацкага музея імя П. В. Масленікава.',
		'description_ru': 'Икона «Богоматерь Смоленская» (1850–1899). Из собрания Могилёвского областного художественного музея имени П. В. Масленикова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Our Lady of Smolensk', 'Icons of Virgin Mary', 'Mogilev'),
	},
	{
		'slug': 'ikona-bogomater-kazanskaja-14',
		'filename': 'Icon of Our Lady of Kazan (1850-1899) - Mogilev Regional Art Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|between|1850|1899}}',
		'description_en': 'Second half of the 19th-century Orthodox icon of Our Lady of Kazan. Collection of the P. V. Maslenikov Mogilev Regional Art Museum.',
		'description_be': 'Абраз «Маці Божая Казанская» (1850–1899). Са збору Магілёўскага абласнога мастацкага музея імя П. В. Масленікава.',
		'description_ru': 'Икона «Богоматерь Казанская» (1850–1899). Из собрания Могилёвского областного художественного музея имени П. В. Масленикова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Our Lady of Kazan', 'Icons of Virgin Mary', 'Mogilev'),
	},
	{
		'slug': 'ikona-tajinaja-vecherja',
		'filename': 'Icon of the Last Supper (19th century) - Mogilev Regional Art Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|century|19}}',
		'description_en': 'Horizontal 19th-century iconostasis icon of the Last Supper. Collection of the P. V. Maslenikov Mogilev Regional Art Museum.',
		'description_be': 'Абраз «Тайная вячэра» (XIX ст.). Са збору Магілёўскага абласнога мастацкага музея імя П. В. Масленікава.',
		'description_ru': 'Икона «Тайная вечеря» (XIX в.). Из собрания Могилёвского областного художественного музея имени П. В. Масленикова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of the Last Supper', 'Mogilev'),
	},
	{
		'slug': 'ikona-bogomater-tihvinskaja-8',
		'filename': 'Icon of the Theotokos of Tikhvin (1850-1899) - Mogilev Regional Art Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|between|1850|1899}}',
		'description_en': 'Second half of the 19th-century Orthodox icon of the Theotokos of Tikhvin. Collection of the P. V. Maslenikov Mogilev Regional Art Museum.',
		'description_be': 'Абраз «Маці Божая Ціхвінская» (1850–1899). Са збору Магілёўскага абласнога мастацкага музея імя П. В. Масленікава.',
		'description_ru': 'Икона «Богоматерь Тихвинская» (1850–1899). Из собрания Могилёвского областного художественного музея имени П. В. Масленикова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Theotokos of Tikhvin', 'Icons of Virgin Mary', 'Mogilev'),
	},
	{
		'slug': 'ikona-bogomater-kazanskaja-11',
		'filename': 'Icon of Our Lady of Kazan with border saints (1850-1860) - Mogilev Regional Art Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|between|1850|1860}}',
		'description_en': 'Mid-19th-century Orthodox icon of Our Lady of Kazan with gilded halo and border saints (1850–1860). Collection of the P. V. Maslenikov Mogilev Regional Art Museum.',
		'description_be': 'Абраз «Маці Божая Казанская» са святымі на палях (1850–1860). Са збору Магілёўскага абласнога мастацкага музея імя П. В. Масленікава.',
		'description_ru': 'Икона «Богоматерь Казанская» со святыми на полях (1850–1860). Из собрания Могилёвского областного художественного музея имени П. В. Масленикова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Our Lady of Kazan', 'Icons of Virgin Mary', 'Mogilev'),
	},
	{
		'slug': 'ikona-svjatoji-nikolaji-23',
		'filename': 'Icon of Saint Nicholas in mitre (1855-1899) - Mogilev Regional Art Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|between|1855|1899}}',
		'description_en': 'Second half of the 19th-century Orthodox icon of Saint Nicholas the Wonderworker in bishop’s mitre holding an open Gospel book, flanked by Christ and the Theotokos. Collection of the P. V. Maslenikov Mogilev Regional Art Museum.',
		'description_be': 'Абраз «Святы Мікалай» у мітры з Евангеллем (1855–1899). Са збору Магілёўскага абласнога мастацкага музея імя П. В. Масленікава.',
		'description_ru': 'Икона «Святой Николай» в митре с Евангелием (1855–1899). Из собрания Могилёвского областного художественного музея имени П. В. Масленикова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Nicholas', 'Mogilev'),
	},
	{
		'slug': 'stvorka-skladnja-svjataja-muchenica-carica-aleksandra',
		'filename': 'Folding icon wing depicting Saint Martyr Empress Alexandra (19th century) - Mogilev Regional Art Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century painted wooden wing of a folding icon depicting Saint Martyr Empress Alexandra. Collection of the P. V. Maslenikov Mogilev Regional Art Museum.',
		'description_be': 'Створка складня «Святая пакутніца царыца Аляксандра» (XIX ст.). Са збору Магілёўскага абласнога мастацкага музея імя П. В. Масленікава.',
		'description_ru': 'Створка складня «Святая мученица царица Александра» (XIX в.). Из собрания Могилёвского областного художественного музея имени П. В. Масленикова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Orthodox icons', 'Mogilev'),
	},
	{
		'slug': 'ikona-arhangel-gavriil-3',
		'filename': 'Icon of Archangel Gabriel (1901) - Mogilev Regional Art Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '1901',
		'description_en': '1901 arched Orthodox deacon-door icon depicting Archangel Gabriel holding a lantern and mirror/orb. Collection of the P. V. Maslenikov Mogilev Regional Art Museum.',
		'description_be': 'Абраз «Архангел Гаўрыіл» (1901). Са збору Магілёўскага абласнога мастацкага музея імя П. В. Масленікава.',
		'description_ru': 'Икона «Архангел Гавриил» (1901). Из собрания Могилёвского областного художественного музея имени П. В. Масленикова.',
		'categories': ('Icons in Belarus', 'Archangel Gabriel in art', 'Orthodox icons', 'Mogilev'),
	},
	# --- B. Hrodna Museum of Religion & NHMB (2) ---
	{
		'slug': 'abraz-pakro-2',
		'filename': 'Icon of the Intercession of the Theotokos with royal saints (19th century) - Hrodna Museum of the History of Religion.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Belarusian folk icon of the Intercession of the Theotokos showing the Virgin holding the omophorion on clouds above two kneeling crowned saints (possibly Constantine and Helena). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Абраз «Пакроў» (XIX ст.): Маці Божая з амафорам на аблоках над двума ўкленчанымі святымі ў царскіх адзеннях. Са збору Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Икона «Покров» (XIX в.): Богоматерь с омофором на облаках над двумя коленопреклоненными святыми в царских одеяниях. Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Intercession of the Theotokos', 'Icons of Virgin Mary', 'Hrodna State Museum of the History of Religion'),
	},
	{
		'slug': 'karcna-altarnaja-hristos-u-gefsmanskm-sadze',
		'filename': 'Altarpiece painting Christ in the Garden of Gethsemane (19th century) - National Historical Museum of Belarus.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Belarusian altarpiece painting depicting Jesus Christ praying in the Garden of Gethsemane (Agony in the Garden). Collection of the National Historical Museum of the Republic of Belarus.',
		'description_be': 'Алтарная карціна «Хрыстос у Гефсіманскім садзе» (XIX ст.). З фондаў Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'description_ru': 'Алтарная картина «Христос в Гефсиманском саду» (XIX в.). Из фондов Национального исторического музея Республики Беларусь.',
		'categories': ('Icons in Belarus', '19th-century religious paintings', 'Agony in the Garden', 'National Historical Museum of Belarus'),
	},
	# --- C. Zaslawye Historical and Cultural Museum-Reserve (7) ---
	{
		'slug': 'ikona-sviatoi-nikolai-1',
		'filename': 'Folk icon of Saint Nicholas with floral medallions (1850-1900) - Zaslawye Museum-Reserve.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|between|1850|1900}}',
		'description_en': 'Belarusian folk icon of Saint Nicholas in mitre flanked by painted roses on an ochre ground (second half of the 19th century). Collection of the Zaslawye Historical and Cultural Museum-Reserve.',
		'description_be': 'Народны абраз «Святы Мікола» з кветкамі па баках (1850–1900). Са збору Гісторыка-культурнага музея-запаведніка «Заслаўе».',
		'description_ru': 'Народная икона «Святой Николай» с цветами по сторонам (1850–1900). Из собрания Историко-культурного музея-заповедника «Заславль».',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Nicholas', 'Zaslaŭje'),
	},
	{
		'slug': 'ikona-uvoskresenie-s-26-iu-prazdnikami',
		'filename': 'Icon of the Resurrection of Christ surrounded by 26 liturgical feasts (1880-1899) - Zaslawye Museum-Reserve.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|between|1880|1899}}',
		'description_en': 'Late 19th-century Orthodox icon of the Resurrection of Christ (Descent into Hell) surrounded by 26 border scenes of major liturgical feasts (1880–1899). Collection of the Zaslawye Historical and Cultural Museum-Reserve.',
		'description_be': 'Абраз «Уваскрэсенне з 26 святамі» (1880–1899). Са збору Гісторыка-культурнага музея-запаведніка «Заслаўе».',
		'description_ru': 'Икона «Воскресение с 26 праздниками» (1880–1899). Из собрания Историко-культурного музея-заповедника «Заславль».',
		'categories': ('Icons in Belarus', '19th-century icons', 'Resurrection of Christ in art', 'Orthodox icons', 'Zaslaŭje'),
	},
	{
		'slug': 'ikona-savaof-1',
		'filename': 'Icon of God the Father Sabaoth (1850-1899) - Zaslawye Museum-Reserve.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|between|1850|1899}}',
		'description_en': 'Second half of the 19th-century icon of God the Father (Lord Sabaoth) with triangular halo and cherubim. Collection of the Zaslawye Historical and Cultural Museum-Reserve.',
		'description_be': 'Абраз «Саваоф» (1850–1899). Са збору Гісторыка-культурнага музея-запаведніка «Заслаўе».',
		'description_ru': 'Икона «Саваоф» (1850–1899). Из собрания Историко-культурного музея-заповедника «Заславль».',
		'categories': ('Icons in Belarus', '19th-century icons', 'God the Father in art', 'Zaslaŭje'),
	},
	{
		'slug': 'ikona-sviatoi-matfei',
		'filename': 'Icon of Saint Matthew the Evangelist with floral arch (1850-1860) - Zaslawye Museum-Reserve.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|between|1850|1860}}',
		'description_en': 'Mid-19th-century Belarusian folk icon of Saint Matthew the Evangelist beneath decorative foliage ornament (1850–1860). Collection of the Zaslawye Historical and Cultural Museum-Reserve.',
		'description_be': 'Абраз «Святы Матфей» з раслінным арнаментам (1850–1860). Са збору Гісторыка-культурнага музея-запаведніка «Заслаўе».',
		'description_ru': 'Икона «Святой Матфей» с растительным орнаментом (1850–1860). Из собрания Историко-культурного музея-заповедника «Заславль».',
		'categories': ('Icons in Belarus', '19th-century icons', 'Orthodox icons', 'Zaslaŭje'),
	},
	{
		'slug': 'ikona-dva-velikomuchenika',
		'filename': 'Icon of Two Great Martyrs (1880-1890) - Zaslawye Museum-Reserve.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|between|1880|1890}}',
		'description_en': 'Late 19th-century Orthodox icon depicting two standing Great Martyrs beneath Christ in clouds (1880–1890). Collection of the Zaslawye Historical and Cultural Museum-Reserve.',
		'description_be': 'Абраз «Два вялікамучанікі» (1880–1890). Са збору Гісторыка-культурнага музея-запаведніка «Заслаўе».',
		'description_ru': 'Икона «Два великомученика» (1880–1890). Из собрания Историко-культурного музея-заповедника «Заславль».',
		'categories': ('Icons in Belarus', '19th-century icons', 'Orthodox icons', 'Zaslaŭje'),
	},
	{
		'slug': 'ikona-bozhia-mater-tikhvinskaia',
		'filename': 'Icon of the Theotokos of Tikhvin (1850-1899) - Zaslawye Museum-Reserve.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|between|1850|1899}}',
		'description_en': 'Second half of the 19th-century Orthodox icon of the Theotokos of Tikhvin. Collection of the Zaslawye Historical and Cultural Museum-Reserve.',
		'description_be': 'Абраз «Божая Маці Ціхвінская» (1850–1899). Са збору Гісторыка-культурнага музея-запаведніка «Заслаўе».',
		'description_ru': 'Икона «Божья Матерь Тихвинская» (1850–1899). Из собрания Историко-культурного музея-заповедника «Заславль».',
		'categories': ('Icons in Belarus', '19th-century icons', 'Theotokos of Tikhvin', 'Icons of Virgin Mary', 'Zaslaŭje'),
	},
	{
		'slug': 'ikona-sviatoi-nikolai-5',
		'filename': 'Icon of Saint Nicholas with open Gospel and border saints (1880-1899) - Zaslawye Museum-Reserve.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|between|1880|1899}}',
		'description_en': 'Late 19th-century Orthodox icon of Saint Nicholas holding an open Gospel book with Church Slavonic text and border saints (1880–1899). Collection of the Zaslawye Historical and Cultural Museum-Reserve.',
		'description_be': 'Абраз «Святы Мікалай» з адкрытым Евангеллем і святымі на палях (1880–1899). Са збору Гісторыка-культурнага музея-запаведніка «Заслаўе».',
		'description_ru': 'Икона «Святой Николай» с раскрытым Евангелием и святыми на полях (1880–1899). Из собрания Историко-культурного музея-заповедника «Заславль».',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Nicholas', 'Zaslaŭje'),
	},
	# --- D. Vetka Museum of Old Believers and Belarusian Traditions (14) ---
	{
		'slug': 'ikona-gospod-vsederzhitel-deisusniji-4',
		'filename': 'Deesis icon of Christ Pantocrator (19th century) - Vetka Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Old Believer Deesis icon of Christ Pantocrator blessing and holding an open Gospel book. Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Абраз «Гасподзь Усеўладны дэісусны» (XIX ст.). Са збору Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Икона «Господь Вседержитель деисусный» (XIX в.). Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Christ Pantocrator', 'Deesis', 'Old Believers', 'Vietka'),
	},
	{
		'slug': 'ikona-voskresenie-hristovo---soshestvie-vo-ad',
		'filename': 'Icon of the Resurrection of Christ and Descent into Hell (19th century) - Vetka Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Old Believer icon of the Resurrection of Christ and Descent into Hell (Harrowing of Hell). Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Абраз «Уваскрэсенне Хрыстова — Сыходжанне ў пекла» (XIX ст.). Са збору Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Икона «Воскресение Христово — Сошествие во ад» (XIX в.). Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Harrowing of Hell', 'Resurrection of Christ in art', 'Old Believers', 'Vietka'),
	},
	{
		'slug': 'ikona-bogomater-ognevidnaja-2',
		'filename': 'Icon of the Fiery Theotokos Ognevidnaya (1791-1810) - Vetka Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|between|1791|1810}}',
		'description_en': 'Turn-of-the-19th-century Old Believer icon of the Fiery-Faced Theotokos ("Bogomater Ognevidnaya", 1791–1810) in intense crimson and vermilion tones. Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Абраз «Маці Божая Агняпадобная» (1791–1810). Са збору Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Икона «Богоматерь Огневидная» (1791–1810). Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('Icons in Belarus', '18th-century icons', '19th-century icons', 'Icons of Virgin Mary', 'Old Believers', 'Vietka'),
	},
	{
		'slug': 'ikona-ustinian-muchenik',
		'filename': 'Folk icon of Martyr Justinian with painted roses (19th century) - Vetka Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Belarusian folk icon of Martyr Justinian in monastic habit holding an unfurled scroll, flanked by large stylized roses on an ochre background. Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Народны абраз «Усцініян пакутнік» з ружамі на вохрыстым фоне (XIX ст.). Са збору Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Народная икона «Устиниан мученик» с розами на охристом фоне (XIX в.). Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Orthodox icons', 'Old Believers', 'Vietka'),
	},
	{
		'slug': 'ikona-nikolaji-chudotvorec-7',
		'filename': 'Icon of Saint Nicholas the Wonderworker in mitre (19th century) - Vetka Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century icon of Saint Nicholas the Wonderworker in bishop’s mitre holding a closed Gospel book on gilded ground. Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Абраз «Мікалай Цудатворац» у мітры на залатым фоне (XIX ст.). Са збору Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Икона «Николай Чудотворец» в митре на золотом фоне (XIX в.). Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Nicholas', 'Old Believers', 'Vietka'),
	},
	{
		'slug': 'ikona-zheni-mironosici',
		'filename': 'Icon of the Myrrhbearers at the Empty Tomb (19th century) - Vetka Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Old Believer icon of the Myrrh-bearing Women meeting the Angel at the Empty Tomb of Christ. Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Абраз «Жонкі-міраносіцы» (XIX ст.). Са збору Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Икона «Жены-мироносицы» (XIX в.). Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Myrrhbearers', 'Orthodox icons', 'Old Believers', 'Vietka'),
	},
	{
		'slug': 'ikona-pokrov-presvjatoji-bogorodici',
		'filename': 'Icon of the Intercession of the Theotokos on gold ground (1881-1899) - Vetka Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|between|1881|1899}}',
		'description_en': 'Late 19th-century Old Believer icon of the Intercession of the Theotokos in rich red and gold tones (1881–1899). Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Абраз «Пакроў Прасвятой Багародзіцы» на залатым фоне (1881–1899). Са збору Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Икона «Покров Пресвятой Богородицы» на золотом фоне (1881–1899). Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Intercession of the Theotokos', 'Icons of Virgin Mary', 'Old Believers', 'Vietka'),
	},
	{
		'slug': 'ikona-nikolaji-chudotvorec-9',
		'filename': 'Icon of Saint Nicholas the Wonderworker on tooled gold ground (1850-1899) - Vetka Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|between|1850|1899}}',
		'description_en': 'Second half of the 19th-century Vetka school icon of Saint Nicholas the Wonderworker on chased gold ground with open Gospel and border saints. Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Абраз «Мікалай Цудатворац» веткаўскай школы на гравіраваным залатым фоне (1850–1899). Са збору Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Икона «Николай Чудотворец» ветковской школы на гравированном золотом фоне (1850–1899). Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Nicholas', 'Old Believers', 'Vietka'),
	},
	{
		'slug': 'ikona-bogomater-ovsepetaja',
		'filename': 'Icon of the Crowned Theotokos Ovsepetaya (19th century) - Vetka Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Vetka school icon of the Crowned Theotokos "Ovsepetaya" ("All-Praised Mother") holding the Christ Child. Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Абраз «Маці Божая Аўсяпетая» (XIX ст.). Са збору Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Икона «Богоматерь Овсепетая» (XIX в.). Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Old Believers', 'Vietka'),
	},
	{
		'slug': 'ikona-bogomater-troeruchica-7',
		'filename': 'Icon of the Three-handed Theotokos Trojerucica on gold ground (19th century) - Vetka Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Old Believer icon of the Three-handed Theotokos (Trojeručica) on gilded ground with border saints. Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Абраз «Маці Божая Траяручыца» на залатым фоне (XIX ст.). Са збору Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Икона «Богоматерь Троеручица» на золотом фоне (XIX в.). Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Old Believers', 'Vietka'),
	},
	{
		'slug': 'ikona-troe-svjatih-samon-guriji-i-aviv',
		'filename': 'Icon of Saints Samonas, Gurias, and Abibus (1800-1850) - Vetka Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|between|1800|1850}}',
		'description_en': 'First half of the 19th-century Old Believer icon depicting the Three Holy Martyrs of Edessa — Saints Samonas, Gurias, and Abibus — standing beneath Christ in clouds (1800–1850). Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Абраз «Трое святых: Саман, Гурый і Авіў» (1800–1850). Са збору Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Икона «Трое святых: Самон, Гурий и Авив» (1800–1850). Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Orthodox icons', 'Old Believers', 'Vietka'),
	},
	{
		'slug': 'ikona-bogomater-deisusnaja-2',
		'filename': 'Deesis icon of the Theotokos holding unfurled prayer scroll (18th century) - Vetka Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|century|18}}',
		'description_en': '18th-century Old Believer Deesis icon of the Theotokos turning in intercession and holding an unfurled Church Slavonic prayer scroll. Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Абраз «Маці Божая дэісусная» са скруткам малітвы (XVIII ст.). Са збору Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Икона «Богоматерь деисусная» со свитком молитвы (XVIII в.). Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('Icons in Belarus', '18th-century icons', 'Icons of Virgin Mary', 'Deesis', 'Old Believers', 'Vietka'),
	},
	{
		'slug': 'ikona-vvedenie-vo-hram-presvjatoji-bogorodici',
		'filename': 'Icon of the Presentation of the Theotokos into the Temple (19th century) - Vetka Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Old Believer icon of the Entry (Presentation) of the Most Holy Theotokos into the Temple, with Saints Joachim and Anna, young Mary, High Priest Zechariah, and maidens with candles. Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Абраз «Увядзенне ў храм Прасвятой Багародзіцы» (XIX ст.). Са збору Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Икона «Введение во храм Пресвятой Богородицы» (XIX в.). Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Old Believers', 'Vietka'),
	},
	{
		'slug': 'ikona-snjatie-so-kresta',
		'filename': 'Icon of the Descent from the Cross and Lamentation (18th century) - Vetka Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|century|18}}',
		'description_en': '18th-century Old Believer icon combining the Descent from the Cross (Deposition) and the Lamentation of Christ with border saints (1701–1796). Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Абраз «Зняцце з крыжа» і Аплакванне Хрыста (XVIII ст.). Са збору Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Икона «Снятие со креста» и Оплакивание Христа (XVIII в.). Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('Icons in Belarus', '18th-century icons', 'Descent from the Cross', 'Orthodox icons', 'Old Believers', 'Vietka'),
	},
]


def main() -> None:
	'''Upload all 33 verified Batch 14 paintings and icons to Commons and audit.'''
	os.environ['PYWIKIBOT_DIR'] = DEFAULT_PYWIKIBOT_DIR
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	base_dir = Path('downloads/batch14')
	receipts_path = Path('batch14_receipts.json')
	receipts: list[dict[str, Any]] = json.loads(receipts_path.read_text(encoding='utf-8')) if receipts_path.exists() else []
	done_slugs = {r['slug'] for r in receipts if r.get('status') in ('uploaded', 'duplicate_sha1')}
	total = len(ITEMS)

	for idx, spec in enumerate(ITEMS, start=1):
		slug = spec['slug']
		if slug in done_slugs:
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
			author_death_years=spec['author_death_years'],
			allow_anonymous_override=False,
			current_year=2026,
		)
		if not decision.eligible:
			raise RuntimeError(f'Legal check failed for {slug}: {decision.reason}')

		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{idx}/{total}] SKIP dup SHA-1 {slug}: {dups}', flush=True)
			receipts.append({'slug': slug, 'status': 'duplicate_sha1', 'existing': dups, 'sha1': sha1_hex})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding='utf-8')
			continue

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
			use_artwork_template=True,
		)

		summary = f'Upload public domain Belarusian museum painting/icon from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
		result = upload_to_commons(
			local_path=local_img,
			target_filename=spec['filename'],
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
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding='utf-8')
		print(f'[{idx}/{total}] UPLOADED {result["title"]}', flush=True)
		time.sleep(0.8)

	# Built-in Commons audit
	uploaded_titles = [r['commons_title'] for r in receipts if r.get('status') == 'uploaded']
	all_cats: set[str] = set()
	bad: list[tuple[str, str]] = []
	for i in range(0, len(uploaded_titles), 40):
		res = commons_site.simple_request(
			action='query',
			titles='|'.join(uploaded_titles[i:i + 40]),
			prop='categories',
			cllimit='max',
		).submit()
		for p in res['query']['pages'].values():
			t = p['title']
			for c in p.get('categories', []):
				ct = c['title']
				all_cats.add(ct)
				low = ct.lower()
				if any(k in low for k in ['error', 'incorrect', 'unknown (other)', 'problem', 'untagged', 'no license']):
					bad.append((t, ct))

	cat_list = sorted(all_cats)
	redlinks: list[str] = []
	for i in range(0, len(cat_list), 50):
		cres = commons_site.simple_request(action='query', titles='|'.join(cat_list[i:i + 50])).submit()
		for p in cres['query']['pages'].values():
			if 'missing' in p:
				redlinks.append(p['title'])

	print(f'BATCH 14 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
