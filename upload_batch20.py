'''Upload curated, visually & legally verified Batch 20 (52 pre-1906 regional artworks & icons).

Covers 16th-19th-century masterpieces and frameless icons from 14 Belarusian museums:
Brest Regional Homeland Museum (6), Hrodna State Historical and Archaeological Museum (4),
Slonim Regional Museum (1), Hudzievichy Museum (2), Zhodzina Museum (2),
Belarusian State Museum of Folk Architecture and Rural Lifestyle (4),
Nesvizh Museum-Reserve (4), Kapyl Museum (4), Ivyanets Museum (4),
Chachersk Museum (7), Kalinkavichy Museum (4), Babruysk Museum (5),
Klichau Museum (4), and Orsha Museum Complex (1).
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


DEATH_YEARS: dict[str, int] = {
	'Байкоў Фёдар Ільіч': 1890,
}

ITEMS: list[dict[str, Any]] = [
	# --- Historic paintings & coffin portrait (3) ---
	{
		'slug': 'zhivaps-epzod-pastannja-1831-goda',
		'filename': 'Episode of the November Uprising of 1831 (1840-1860) - Hrodna Historical and Archaeological Museum.jpg',
		'date_wikitext': '{{other date|between|1840|1860}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': 'Mid-19th-century historical battle painting depicting an episode of the November Uprising of 1830–1831 at the edge of a forest between Polish insurgents and Russian imperial forces (1840–1860). Listed Belarusian historical and cultural heritage item (category III, code 423Ж000023). Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Жывапіс «Эпізод паўстання 1831 года» (1840–1860). Гісторыка-культурная каштоўнасць катэгорыі III (шыфр 423Ж000023). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Живопись «Эпизод восстания 1831 года» (1840–1860). Историко-культурная ценность категории III (шифр 423Ж000023). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Paintings in Belarus', '19th-century paintings in Belarus', 'November Uprising', 'Hrodna'),
	},
	{
		'slug': 'zhivaps-grupa-ulana-chaso-mkalaja-',
		'filename': 'Fyodor Baykov - Group of Uhlans of the Era of Nicholas I (1850-1890) - Hrodna Historical and Archaeological Museum.jpg',
		'date_wikitext': '{{other date|between|1850|1890}}',
		'author_wikitext': 'Fyodor Ilyich Baykov (1818–1890)',
		'description_en': 'Military genre painting "Group of Uhlans of the Era of Nicholas I" by Russian battle painter Fyodor Ilyich Baykov (1818–1890), depicting mounted uhlans at a frontier outpost on a sunny day. Listed Belarusian historical and cultural heritage item (category III, code 423Ж00024). Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Фёдар Ільіч Байкоў (1818–1890). Жывапіс «Група уланаў часоў Мікалая I» (другая палова XIX ст.). Гісторыка-культурная каштоўнасць катэгорыі III (шыфр 423Ж00024). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Фёдор Ильич Байков (1818–1890). Живопись «Группа улан времён Николая I» (вторая половина XIX в.). Историко-культурная ценность категории III (шифр 423Ж00024). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Paintings in Belarus', '19th-century paintings in Belarus', 'Fyodor Baykov', 'Lancers', 'Hrodna'),
	},
	{
		'slug': 'medalen-pakhavalny-aliaksandra-patceia',
		'filename': 'Coffin portrait medallion of Aleksander Pociej (1750-1800) - Slonim Regional Museum.jpg',
		'date_wikitext': '{{other date|between|1750|1800}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': 'Second half of the 18th-century oval funeral portrait medallion (coffin portrait) of Grand Duchy of Lithuania nobleman Aleksander Pociej (Aliaksandr Patsiei), painted in oil on metal. Collection of the Slonim Regional Museum of Local Lore named after I. I. Stabrauski.',
		'description_be': 'Медальён пахавальны Аляксандра Пацея (другая палова XVIII ст.), алей на метале. Са збору Слонімскага раённага краязнаўчага музея імя І. І. Стаброўскага.',
		'description_ru': 'Медальон похоронный Александра Поцея (вторая половина XVIII в.), масло на металле. Из собрания Слонимского районного краеведческого музея имени И. И. Стабровского.',
		'categories': ('Paintings in Belarus', 'Coffin portraits', 'Slonim'),
	},
	# --- Hudzievichy State Literary and Local History Museum (2) ---
	{
		'slug': 'abraz-neopalimaja-kupina',
		'filename': 'Icon of the Burning Bush (1541-1570) - Hudzievichy Museum.jpg',
		'date_wikitext': '{{other date|between|1541|1570}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': 'Mid-16th-century icon of the Theotokos of the Burning Bush (1541–1570). Collection of the Hudzievichy State Literary and Local History Museum.',
		'description_be': 'Абраз «Неапалімая Купіна» (1541–1570). Са збору Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Икона «Неопалимая Купина» (1541–1570). Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('Icons in Belarus', '16th-century icons', 'Neopalimaya Kupina icons', 'Icons of Virgin Mary', 'Hudzievičy'),
	},
	{
		'slug': 'ikona-skorbiashchaia-presviataia-bogoroditca',
		'filename': 'Icon of the Sorrowing Most Holy Theotokos (1675-1699) - Hudzievichy Museum.jpg',
		'date_wikitext': '{{other date|between|1675|1699}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': 'Late 17th-century Orthodox icon of the Sorrowing Most Holy Theotokos (Joy of All Who Sorrow, 1675–1699). Collection of the Hudzievichy State Literary and Local History Museum.',
		'description_be': 'Абраз «Журботная Найсвяцейшая Багародзіца» (1675–1699). Са збору Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Икона «Скорбящая Пресвятая Богородица» (1675–1699). Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('Icons in Belarus', '17th-century icons', 'Joy of All Who Sorrow', 'Icons of Virgin Mary', 'Hudzievičy'),
	},
	# --- Brest Regional Homeland Museum (6) ---
	{
		'slug': 'ikona-preobrazhenie-8',
		'filename': 'Icon of the Transfiguration of Christ, Galicia-Volhynia school (1550-1600) - Brest Regional Museum.jpg',
		'date_wikitext': '{{other date|between|1550|1600}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': 'Second half of the 16th-century Orthodox icon of the Transfiguration of Christ attributed to the Galicia–Volhynia icon-painting school (1550–1600). Collection of the Brest Regional Homeland Museum.',
		'description_be': 'Абраз «Праабражэнне» галіцка-валынскай школы (1550–1600). Са збору Брэсцкага абласнога краязнаўчага музея.',
		'description_ru': 'Икона «Преображение» галицко-волынской школы (1550–1600). Из собрания Брестского областного краеведческого музея.',
		'categories': ('Icons in Belarus', '16th-century icons', 'Orthodox icons', 'Brest Regional Homeland Museum', 'Brest (Belarus)'),
	},
	{
		'slug': 'ikona-preobrazhenie-4',
		'filename': 'Icon of the Transfiguration of Christ (1701-1750) - Brest Regional Museum.jpg',
		'date_wikitext': '{{other date|between|1701|1750}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': 'First half of the 18th-century Orthodox icon of the Transfiguration of Christ on Mount Tabor (1701–1750). Collection of the Brest Regional Homeland Museum.',
		'description_be': 'Абраз «Праабражэнне» (1701–1750). Са збору Брэсцкага абласнога краязнаўчага музея.',
		'description_ru': 'Икона «Преображение» (1701–1750). Из собрания Брестского областного краеведческого музея.',
		'categories': ('Icons in Belarus', '18th-century icons', 'Orthodox icons', 'Brest Regional Homeland Museum', 'Brest (Belarus)'),
	},
	{
		'slug': 'ikona-chistaja-dusha',
		'filename': 'Allegorical icon Pure Soul (1790-1810) - Brest Regional Museum.jpg',
		'date_wikitext': '{{other date|between|1790|1810}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': 'Turn of the 19th-century allegorical Orthodox icon "Pure Soul" (1790–1810). Collection of the Brest Regional Homeland Museum.',
		'description_be': 'Абраз «Чыстая душа» (1790–1810). Са збору Брэсцкага абласнога краязнаўчага музея.',
		'description_ru': 'Икона «Чистая душа» (1790–1810). Из собрания Брестского областного краеведческого музея.',
		'categories': ('Icons in Belarus', '18th-century icons', 'Orthodox icons', 'Brest Regional Homeland Museum', 'Brest (Belarus)'),
	},
	{
		'slug': 'ikona-bogomater-umjagchenie-zlih-serdec-2',
		'filename': 'Icon of the Theotokos Softener of Evil Hearts (19th century) - Brest Regional Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': '19th-century Orthodox icon of the Theotokos "Softener of Evil Hearts" (Seven-Arrow icon) with border saints. Collection of the Brest Regional Homeland Museum.',
		'description_be': 'Абраз «Маці Божая Памякчэнне злых сэрцаў» (XIX ст.). Са збору Брэсцкага абласнога краязнаўчага музея.',
		'description_ru': 'Икона «Богоматерь Умягчение злых сердец» (XIX в.). Из собрания Брестского областного краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Brest Regional Homeland Museum', 'Brest (Belarus)'),
	},
	{
		'slug': 'ikona-useknovennaja-glava-ioanna-predtechi',
		'filename': 'Icon of the Beheaded Head of Saint John the Baptist (19th century) - Brest Regional Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': '19th-century Orthodox icon of the Beheaded Head of Saint John the Baptist on a charger with margin saints. Collection of the Brest Regional Homeland Museum.',
		'description_be': 'Абраз «Усекнавеная глава Іаана Прадцечы» (XIX ст.). Са збору Брэсцкага абласнога краязнаўчага музея.',
		'description_ru': 'Икона «Усекновенная глава Иоанна Предтечи» (XIX в.). Из собрания Брестского областного краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of John the Baptist', 'Brest Regional Homeland Museum', 'Brest (Belarus)'),
	},
	{
		'slug': 'ikona-svjatoji-velikomuchenik-panteleimon-4',
		'filename': 'Icon of Saint Great Martyr Panteleimon (1890-1899) - Brest Regional Museum.jpg',
		'date_wikitext': '{{other date|between|1890|1899}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': 'Late 19th-century Orthodox icon of Saint Great Martyr Panteleimon holding his medicine box and spoon (1890–1899). Collection of the Brest Regional Homeland Museum.',
		'description_be': 'Абраз «Святы велікамучанік Панцеляймон» (1890–1899). Са збору Брэсцкага абласнога краязнаўчага музея.',
		'description_ru': 'Икона «Святой великомученик Пантелеимон» (1890–1899). Из собрания Брестского областного краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Pantaleon', 'Brest Regional Homeland Museum', 'Brest (Belarus)'),
	},
	# --- Hrodna State Historical and Archaeological Museum icons (2) ---
	{
		'slug': 'abraz-spas-nerukatvorni-7',
		'filename': 'Icon of Christ Not Made by Hands Mandylion (17th century) - Hrodna Historical and Archaeological Museum.jpg',
		'date_wikitext': '{{other date|century|17}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': '17th-century Orthodox icon of Christ Not Made by Hands (Mandylion) painted on a wooden panel with recessed kovcheg. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Абраз «Спас Нерукатворны» (XVII ст.). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Икона «Спас Нерукотворный» (XVII в.). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Icons in Belarus', '17th-century icons', 'Mandylion', 'Hrodna'),
	},
	{
		'slug': 'abraz-semchastkavaja-2',
		'filename': 'Seven-part Orthodox icon with Saint George and Selected Saints (1801) - Hrodna Historical and Archaeological Museum.jpg',
		'date_wikitext': '1801',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': 'Seven-part Orthodox icon depicting the Theotokos, Saint Nicholas, Saint George, and selected saints in three registers (1801). Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Абраз семічасткавы (1801). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Икона семичастная (1801). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Orthodox icons', 'Hrodna'),
	},
	# --- Zhodzina Local History Museum (2) ---
	{
		'slug': 'obraz-voskresenie-gospoda-nashego-iisusa-hrista',
		'filename': 'Icon of the Resurrection of Our Lord Jesus Christ (19th century) - Zhodzina Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': '19th-century Orthodox icon of the Resurrection of Our Lord Jesus Christ and Descent into Hell with saints ascending toward heaven. Collection of the Zhodzina Local History Museum.',
		'description_be': 'Абраз «Уваскрасенне Госпада Нашага Ісуса Хрыста» (XIX ст.). Са збору Жодзінскага краязнаўчага музея.',
		'description_ru': 'Икона «Воскресение Господа Нашего Иисуса Христа» (XIX в.). Из собрания Жодинского краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Resurrection of Christ', 'Žodzina'),
	},
	{
		'slug': 'fedorovskaja-presvjataja-bogorodica',
		'filename': 'Icon of the Feodorovskaya Most Holy Theotokos (1890-1899) - Zhodzina Museum.jpg',
		'date_wikitext': '{{other date|between|1890|1899}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': 'Late 19th-century Orthodox icon of the Feodorovskaya Most Holy Theotokos (1890–1899). Collection of the Zhodzina Local History Museum.',
		'description_be': 'Абраз «Фёдараўская Прасвятая Багародзіца» (1890–1899). Са збору Жодзінскага краязнаўчага музея.',
		'description_ru': 'Икона «Фёдоровская Пресвятая Богородица» (1890–1899). Из собрания Жодинского краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Feodorovskaya', 'Icons of Virgin Mary', 'Žodzina'),
	},
	# --- Belarusian State Museum of Folk Architecture and Rural Lifestyle (4) ---
	{
		'slug': 'abraz-bog-ajicec-2',
		'filename': 'Belarusian icon of God the Father Sabaoth (1850-1899) - Belarusian State Museum of Folk Architecture and Rural Lifestyle.jpg',
		'date_wikitext': '{{other date|between|1850|1899}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': 'Second half of the 19th-century Belarusian icon of God the Father Sabaoth surrounded by cherubs (1850–1899). Collection of the Belarusian State Museum of Folk Architecture and Rural Lifestyle.',
		'description_be': 'Абраз «Бог Айцец» (1850–1899). Са збору Беларускага дзяржаўнага музея народнай архітэктуры і побыту.',
		'description_ru': 'Икона «Бог Отец» (1850–1899). Из собрания Белорусского государственного музея народной архитектуры и быта.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of God the Father', 'State museum of folk architecture and life, Belarus'),
	},
	{
		'slug': 'abraz-karanavanne-dzevi-mari-2',
		'filename': 'Belarusian icon of the Coronation of the Virgin Mary (1850-1899) - Belarusian State Museum of Folk Architecture and Rural Lifestyle.jpg',
		'date_wikitext': '{{other date|between|1850|1899}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': 'Second half of the 19th-century Belarusian Baroque-influenced icon of the Coronation of the Virgin Mary by the Holy Trinity (1850–1899). Collection of the Belarusian State Museum of Folk Architecture and Rural Lifestyle.',
		'description_be': 'Абраз «Каранаванне Дзевы Марыі» (1850–1899). Са збору Беларускага дзяржаўнага музея народнай архітэктуры і побыту.',
		'description_ru': 'Икона «Коронация Девы Марии» (1850–1899). Из собрания Белорусского государственного музея народной архитектуры и быта.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Coronation of Mary', 'State museum of folk architecture and life, Belarus'),
	},
	{
		'slug': 'abraz-bozhaja-mac-z-dzcem-susam--aanam-hrisccelem',
		'filename': 'Icon of the Virgin Mary with Christ Child and Saint John the Baptist (1850-1899) - Belarusian State Museum of Folk Architecture and Rural Lifestyle.jpg',
		'date_wikitext': '{{other date|between|1850|1899}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': 'Second half of the 19th-century Belarusian painting-icon of the Virgin Mary with the Christ Child and infant Saint John the Baptist (1850–1899). Collection of the Belarusian State Museum of Folk Architecture and Rural Lifestyle.',
		'description_be': 'Абраз «Божая Маці з дзіцем Ісусам і Іаанам Хрысціцелем» (1850–1899). Са збору Беларускага дзяржаўнага музея народнай архітэктуры і побыту.',
		'description_ru': 'Икона «Богоматерь с младенцем Иисусом и Иоанном Крестителем» (1850–1899). Из собрания Белорусского государственного музея народной архитектуры и быта.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'State museum of folk architecture and life, Belarus'),
	},
	{
		'slug': 'abraz-bozhaja-mac-trohruchica-2',
		'filename': 'Folk icon of the Three-handed Theotokos with painted roses (1850-1899) - Belarusian State Museum of Folk Architecture and Rural Lifestyle.jpg',
		'date_wikitext': '{{other date|between|1850|1899}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': 'Second half of the 19th-century Belarusian folk icon of the Three-handed Theotokos (Trojerucica) decorated with painted roses (1850–1899). Collection of the Belarusian State Museum of Folk Architecture and Rural Lifestyle.',
		'description_be': 'Абраз «Божая Маці «Трохручыца» (1850–1899). Са збору Беларускага дзяржаўнага музея народнай архітэктуры і побыту.',
		'description_ru': 'Икона «Богоматерь «Троеручица» (1850–1899). Из собрания Белорусского государственного музея народной архитектуры и быта.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Tricherusa', 'Icons of Virgin Mary', 'State museum of folk architecture and life, Belarus'),
	},
	# --- Nesvizh Museum-Reserve (4) ---
	{
		'slug': 'abraz-bogomater-vseh-skorbjazchih-radost',
		'filename': 'Icon of the Theotokos Joy of All Who Sorrow (1890-1901) - Nesvizh Museum-Reserve.jpg',
		'date_wikitext': '{{other date|between|1890|1901}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': 'Late 19th-century Orthodox icon of the Theotokos "Joy of All Who Sorrow" (1890–1901). Collection of the National Historical and Cultural Museum-Reserve "Niasvizh".',
		'description_be': 'Абраз «Маці Божая Усіх Смуткуючых Радасць» (1890–1901). Са збору Нацыянальнага гісторыка-культурнага музея-запаведніка «Нясвіж».',
		'description_ru': 'Икона «Богоматерь Всех Скорбящих Радость» (1890–1901). Из собрания Национального историко-культурного музея-заповедника «Несвиж».',
		'categories': ('Icons in Belarus', '19th-century icons', 'Joy of All Who Sorrow', 'Icons of Virgin Mary', 'Niasviž Castle Complex'),
	},
	{
		'slug': 'abraz-vsederzhitel',
		'filename': 'Icon of Christ Pantocrator with open Gospel (1888-1899) - Nesvizh Museum-Reserve.jpg',
		'date_wikitext': '{{other date|between|1888|1899}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': 'Late 19th-century Orthodox icon of Christ Pantocrator holding an open Gospel on a gilded ground (1888–1899). Collection of the National Historical and Cultural Museum-Reserve "Niasvizh".',
		'description_be': 'Абраз «Уседзяржыцель» (1888–1899). Са збору Нацыянальнага гісторыка-культурнага музея-запаведніка «Нясвіж».',
		'description_ru': 'Икона «Вседержитель» (1888–1899). Из собрания Национального историко-культурного музея-заповедника «Несвиж».',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Christ Pantocrator', 'Niasviž Castle Complex'),
	},
	{
		'slug': 'abraz-spas-vsederzhitel',
		'filename': 'Icon of Christ Pantocrator holding globus cruciger with cherubs (1901) - Nesvizh Museum-Reserve.jpg',
		'date_wikitext': '1901',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': 'Early 20th-century Belarusian icon of Christ Pantocrator holding the globus cruciger flanked by winged cherubs in the upper corners (1901). Collection of the National Historical and Cultural Museum-Reserve "Niasvizh".',
		'description_be': 'Абраз «Спас Уседзяржыцель» (1901). Са збору Нацыянальнага гісторыка-культурнага музея-запаведніка «Нясвіж».',
		'description_ru': 'Икона «Спас Вседержитель» (1901). Из собрания Национального историко-культурного музея-заповедника «Несвиж».',
		'categories': ('Icons in Belarus', '20th-century icons', 'Icons of Christ Pantocrator', 'Niasviž Castle Complex'),
	},
	{
		'slug': 'abraz-bogomater-tihvinskaja-3',
		'filename': 'Icon of the Tikhvin Mother of God (1888-1899) - Nesvizh Museum-Reserve.jpg',
		'date_wikitext': '{{other date|between|1888|1899}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': 'Late 19th-century Orthodox icon of the Tikhvin Mother of God on a gilded background (1888–1899). Collection of the National Historical and Cultural Museum-Reserve "Niasvizh".',
		'description_be': 'Абраз «Маці Божая Ціхвінская» (1888–1899). Са збору Нацыянальнага гісторыка-культурнага музея-запаведніка «Нясвіж».',
		'description_ru': 'Икона «Богоматерь Тихвинская» (1888–1899). Из собрания Национального историко-культурного музея-заповедника «Несвиж».',
		'categories': ('Icons in Belarus', '19th-century icons', 'Theotokos of Tikhvin', 'Icons of Virgin Mary', 'Niasviž Castle Complex'),
	},
	# --- Kapyl Regional Museum (4, 18th-century gems) ---
	{
		'slug': 'ikona-chudo-georgiia-o-zmei',
		'filename': 'Icon of the Miracle of Saint George and the Dragon (1701-1820) - Kapyl Museum.jpg',
		'date_wikitext': '{{other date|between|1701|1820}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': '18th to early 19th-century Orthodox icon of the Miracle of Saint George and the Dragon (1701–1820). Collection of the Kapyl Regional Museum of Local Lore.',
		'description_be': 'Абраз «Цуд Георгія аб змеі» (1701–1820). Са збору Капыльскага раённага краязнаўчага музея.',
		'description_ru': 'Икона «Чудо Георгия о змие» (1701–1820). Из собрания Копыльского районного краеведческого музея.',
		'categories': ('Icons in Belarus', '18th-century icons', 'Icons of Saint George', 'Kapyĺ'),
	},
	{
		'slug': 'ikona-neopalimaia-kupina-1',
		'filename': 'Icon of the Burning Bush (18th century) - Kapyl Museum.jpg',
		'date_wikitext': '{{other date|century|18}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': '18th-century Orthodox icon of the Theotokos of the Burning Bush (Neopalimaya Kupina). Collection of the Kapyl Regional Museum of Local Lore.',
		'description_be': 'Абраз «Неапалімая купіна» (XVIII ст.). Са збору Капыльскага раённага краязнаўчага музея.',
		'description_ru': 'Икона «Неопалимая Купина» (XVIII в.). Из собрания Копыльского районного краеведческого музея.',
		'categories': ('Icons in Belarus', '18th-century icons', 'Neopalimaya Kupina icons', 'Icons of Virgin Mary', 'Kapyĺ'),
	},
	{
		'slug': 'ikona-vsekh-skorbiashchikh-radost',
		'filename': 'Icon of the Theotokos Joy of All Who Sorrow (1780-1799) - Kapyl Museum.jpg',
		'date_wikitext': '{{other date|between|1780|1799}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': 'Late 18th-century Orthodox icon of the Theotokos "Joy of All Who Sorrow" (1780–1799). Collection of the Kapyl Regional Museum of Local Lore.',
		'description_be': 'Абраз «Усіх Смуткуючых Радасць» (1780–1799). Са збору Капыльскага раённага краязнаўчага музея.',
		'description_ru': 'Икона «Всех Скорбящих Радость» (1780–1799). Из собрания Копыльского районного краеведческого музея.',
		'categories': ('Icons in Belarus', '18th-century icons', 'Joy of All Who Sorrow', 'Icons of Virgin Mary', 'Kapyĺ'),
	},
	{
		'slug': 'ikona-arkhangel-mikhail-1',
		'filename': 'Icon of Archangel Michael (18th century) - Kapyl Museum.jpg',
		'date_wikitext': '{{other date|century|18}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': '18th-century Orthodox icon of Archangel Michael standing full-length holding a sword. Collection of the Kapyl Regional Museum of Local Lore.',
		'description_be': 'Абраз «Архангел Міхаіл» (XVIII ст.). Са збору Капыльскага раённага краязнаўчага музея.',
		'description_ru': 'Икона «Архангел Михаил» (XVIII в.). Из собрания Копыльского районного краеведческого музея.',
		'categories': ('Icons in Belarus', '18th-century icons', 'Icons of Saint Michael', 'Kapyĺ'),
	},
	# --- Ivyanets Museum of Traditional Culture (4) ---
	{
		'slug': 'ikona-bogomater-smolenskaia',
		'filename': 'Icon of Our Lady of Smolensk Hodegetria (1880-1899) - Ivyanets Museum.jpg',
		'date_wikitext': '{{other date|between|1880|1899}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': 'Late 19th-century Orthodox icon of Our Lady of Smolensk (Hodegetria, 1880–1899). Collection of the Ivyanets Museum of Traditional Culture.',
		'description_be': 'Абраз «Маці Божая Смаленская» (1880–1899). Са збору Івянецкага музея традыцыйнай культуры.',
		'description_ru': 'Икона «Богоматерь Смоленская» (1880–1899). Из собрания Ивенецкого музея традиционной культуры.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Our Lady of Smolensk', 'Icons of Virgin Mary', 'Ivianiec'),
	},
	{
		'slug': 'ikona-bozhia-mater-s-rebenkom',
		'filename': 'Icon of the Mother of God with Child (1880-1899) - Ivyanets Museum.jpg',
		'date_wikitext': '{{other date|between|1880|1899}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': 'Late 19th-century Orthodox icon of the Mother of God embracing the Christ Child (Eleusa type, 1880–1899). Collection of the Ivyanets Museum of Traditional Culture.',
		'description_be': 'Абраз «Божая Маці з дзіцем» (1880–1899). Са збору Івянецкага музея традыцыйнай культуры.',
		'description_ru': 'Икона «Божья Матерь с ребёнком» (1880–1899). Из собрания Ивенецкого музея традиционной культуры.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Ivianiec'),
	},
	{
		'slug': 'ikona-mater-bozhiia-kazanskaia',
		'filename': 'Icon of Our Lady of Kazan crowned (1880-1899) - Ivyanets Museum.jpg',
		'date_wikitext': '{{other date|between|1880|1899}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': 'Late 19th-century Orthodox icon of Our Lady of Kazan depicted crowned (1880–1899). Collection of the Ivyanets Museum of Traditional Culture.',
		'description_be': 'Абраз «Маці Боская Казанская» (1880–1899). Са збору Івянецкага музея традыцыйнай культуры.',
		'description_ru': 'Икона «Матерь Божия Казанская» (1880–1899). Из собрания Ивенецкого музея традиционной культуры.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Our Lady of Kazan', 'Icons of Virgin Mary', 'Ivianiec'),
	},
	{
		'slug': 'ikona-nikolai-mozhaiskii-1',
		'filename': 'Icon of Saint Nicholas of Mozhaysk (1880-1899) - Ivyanets Museum.jpg',
		'date_wikitext': '{{other date|between|1880|1899}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': 'Late 19th-century Orthodox icon of Saint Nicholas of Mozhaysk holding a sword and model church (1880–1899). Collection of the Ivyanets Museum of Traditional Culture.',
		'description_be': 'Абраз «Мікола Мажайскі» (1880–1899). Са збору Івянецкага музея традыцыйнай культуры.',
		'description_ru': 'Икона «Николай Можайский» (1880–1899). Из собрания Ивенецкого музея традиционной культуры.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Saint Nicholas of Mozhaysk', 'Icons of Saint Nicholas', 'Ivianiec'),
	},
	# --- Chachersk Historical and Ethnographic Museum (7) ---
	{
		'slug': 'ikona-arhangel-mihail-',
		'filename': 'Icon of Archangel Michael crowned with sword (19th century) - Chachersk Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': '19th-century Belarusian icon of Archangel Michael wearing a crown and holding a raised sword. Collection of the Chachersk Historical and Ethnographic Museum.',
		'description_be': 'Абраз «Архангел Міхаіл» (XIX ст.). Са збору Чачэрскага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Икона «Архангел Михаил» (XIX в.). Из собрания Чечерского историко-этнографического музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Michael', 'Čačersk'),
	},
	{
		'slug': 'ikona-pokrov-bogorodici',
		'filename': 'Icon of the Intercession of the Theotokos Pokrov (19th century) - Chachersk Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': '19th-century Orthodox icon of the Intercession of the Theotokos (Pokrov). Collection of the Chachersk Historical and Ethnographic Museum.',
		'description_be': 'Абраз «Пакроў Багародзіцы» (XIX ст.). Са збору Чачэрскага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Икона «Покров Богородицы» (XIX в.). Из собрания Чечерского историко-этнографического музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Intercession of the Theotokos', 'Icons of Virgin Mary', 'Čačersk'),
	},
	{
		'slug': 'uspenie-bogorodici',
		'filename': 'Icon of the Dormition of the Theotokos (19th century) - Chachersk Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': '19th-century Orthodox icon of the Dormition of the Theotokos surrounded by the Apostles. Collection of the Chachersk Historical and Ethnographic Museum.',
		'description_be': 'Абраз «Успенне Багародзіцы» (XIX ст.). Са збору Чачэрскага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Икона «Успение Богородицы» (XIX в.). Из собрания Чечерского историко-этнографического музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Čačersk'),
	},
	{
		'slug': 'bogomater-troeruchica',
		'filename': 'Icon of the Three-handed Theotokos (19th century) - Chachersk Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': '19th-century Orthodox icon of the Three-handed Theotokos (Trojerucica). Collection of the Chachersk Historical and Ethnographic Museum.',
		'description_be': 'Абраз «Маці Божая Траеручыца» (XIX ст.). Са збору Чачэрскага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Икона «Богоматерь Троеручица» (XIX в.). Из собрания Чечерского историко-этнографического музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Tricherusa', 'Icons of Virgin Mary', 'Čačersk'),
	},
	{
		'slug': 'ikona-svjatoji-vasiliji',
		'filename': 'Icon of Saint Basil the Great (19th century) - Chachersk Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': '19th-century Orthodox icon of Saint Basil the Great in episcopal vestments and mitre. Collection of the Chachersk Historical and Ethnographic Museum.',
		'description_be': 'Абраз «Святы Васіль» (XIX ст.). Са збору Чачэрскага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Икона «Святой Василий» (XIX в.). Из собрания Чечерского историко-этнографического музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Basil of Caesarea', 'Orthodox icons', 'Čačersk'),
	},
	{
		'slug': 'ikona-nikolaji-chudotvorec-5',
		'filename': 'Icon of Saint Nicholas the Wonderworker in mitre (19th century) - Chachersk Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': '19th-century Orthodox icon of Saint Nicholas the Wonderworker wearing a mitre and holding a jeweled Gospel, flanked by Christ and the Theotokos in clouds. Collection of the Chachersk Historical and Ethnographic Museum.',
		'description_be': 'Абраз «Мікалай Цудатворац» (XIX ст.). Са збору Чачэрскага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Икона «Николай Чудотворец» (XIX в.). Из собрания Чечерского историко-этнографического музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Nicholas', 'Čačersk'),
	},
	{
		'slug': 'ikona-rozhdestvo-hristovo-2',
		'filename': 'Icon of the Nativity of Christ (19th century) - Chachersk Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': '19th-century folk icon of the Nativity of Christ with the Virgin Mary, Saint Joseph, and the Adoration of the Shepherds under the Star of Bethlehem. Collection of the Chachersk Historical and Ethnographic Museum.',
		'description_be': 'Абраз «Нараджэнне Хрыстова» (XIX ст.). Са збору Чачэрскага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Икона «Рождество Христово» (XIX в.). Из собрания Чечерского историко-этнографического музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Orthodox icons', 'Čačersk'),
	},
	# --- Kalinkavichy Local History Museum (4) ---
	{
		'slug': 'ikona-7',
		'filename': 'Icon of the Theotokos Joy of All Who Sorrow with gilded borders (19th century) - Kalinkavichy Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': '19th-century Orthodox icon of the Theotokos "Joy of All Who Sorrow" with ornamental gilded borders. Collection of the Kalinkavichy Local History Museum.',
		'description_be': 'Абраз «Маці Божая Усіх Смуткуючых Радасць» (XIX ст.). Са збору Калінкавіцкага краязнаўчага музея.',
		'description_ru': 'Икона «Богоматерь Всех Скорбящих Радость» (XIX в.). Из собрания Калинковичского краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Joy of All Who Sorrow', 'Icons of Virgin Mary', 'Kalinkavičy'),
	},
	{
		'slug': 'ikona-bogorodica-troeruchica',
		'filename': 'Folk icon of the Three-handed Theotokos with floral borders (19th century) - Kalinkavichy Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': '19th-century Belarusian folk icon of the Three-handed Theotokos (Trojerucica) decorated with painted red and pink flowers. Collection of the Kalinkavichy Local History Museum.',
		'description_be': 'Абраз «Багародзіца Траеручыца» (XIX ст.). Са збору Калінкавіцкага краязнаўчага музея.',
		'description_ru': 'Икона «Богородица Троеручица» (XIX в.). Из собрания Калинковичского краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Tricherusa', 'Icons of Virgin Mary', 'Kalinkavičy'),
	},
	{
		'slug': 'ikona-pokrov-19',
		'filename': 'Icon of the Intercession of the Theotokos Pokrov (19th century) - Kalinkavichy Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': '19th-century Orthodox icon of the Intercession of the Theotokos (Pokrov). Collection of the Kalinkavichy Local History Museum.',
		'description_be': 'Абраз «Пакроў» (XIX ст.). Са збору Калінкавіцкага краязнаўчага музея.',
		'description_ru': 'Икона «Покров» (XIX в.). Из собрания Калинковичского краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Intercession of the Theotokos', 'Icons of Virgin Mary', 'Kalinkavičy'),
	},
	{
		'slug': 'ikona-voskresenie-s-12-ju-prazdnikami',
		'filename': 'Icon of the Resurrection of Christ with Twelve Great Feasts (19th century) - Kalinkavichy Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': '19th-century Orthodox icon of the Resurrection and Descent into Hell surrounded by the Twelve Great Feasts on gold leaf. Collection of the Kalinkavichy Local History Museum.',
		'description_be': 'Абраз «Уваскрасенне з 12-ю святамі» (XIX ст.). Са збору Калінкавіцкага краязнаўчага музея.',
		'description_ru': 'Икона «Воскресение с 12-ю праздниками» (XIX в.). Из собрания Калинковичского краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Resurrection of Christ', 'Kalinkavičy'),
	},
	# --- Babruysk Local History Museum (5) ---
	{
		'slug': 'ikona-pokrov-presvjatoji-bogorodici-12',
		'filename': 'Icon of the Intercession of the Most Holy Theotokos (19th century) - Babruysk Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': '19th-century Orthodox icon of the Intercession of the Most Holy Theotokos (Pokrov). Collection of the Babruysk Local History Museum.',
		'description_be': 'Абраз «Пакроў Прасвятой Багародзіцы» (XIX ст.). Са збору Бабруйскага краязнаўчага музея.',
		'description_ru': 'Икона «Покров Пресвятой Богородицы» (XIX в.). Из собрания Бобруйского краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Intercession of the Theotokos', 'Icons of Virgin Mary', 'Babrujsk'),
	},
	{
		'slug': 'ikona-spas-vsederzhitel-13',
		'filename': 'Icon of Christ Pantocrator with open Gospel (19th century) - Babruysk Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': '19th-century Orthodox icon of Christ Pantocrator blessing and holding an open Gospel. Collection of the Babruysk Local History Museum.',
		'description_be': 'Абраз «Спас Уседзяржыцель» (XIX ст.). Са збору Бабруйскага краязнаўчага музея.',
		'description_ru': 'Икона «Спас Вседержитель» (XIX в.). Из собрания Бобруйского краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Christ Pantocrator', 'Babrujsk'),
	},
	{
		'slug': 'ikona-svjatoji-nikolaji-chudotvorec-9',
		'filename': 'Icon of Saint Nicholas the Wonderworker (1801-1850) - Babruysk Museum.jpg',
		'date_wikitext': '{{other date|between|1801|1850}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': 'First half of the 19th-century Orthodox icon of Saint Nicholas the Wonderworker flanked by Christ and the Theotokos (1801–1850). Collection of the Babruysk Local History Museum.',
		'description_be': 'Абраз «Святы Мікалай Цудатворац» (1801–1850). Са збору Бабруйскага краязнаўчага музея.',
		'description_ru': 'Икона «Святой Николай Чудотворец» (1801–1850). Из собрания Бобруйского краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Nicholas', 'Babrujsk'),
	},
	{
		'slug': 'ikona-vosresenie-hristovo',
		'filename': 'Icon of the Resurrection of Christ with Twelve Great Feasts (1790-1812) - Babruysk Museum.jpg',
		'date_wikitext': '{{other date|between|1790|1812}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': 'Turn of the 19th-century Orthodox icon of the Resurrection of Christ and Descent into Hell surrounded by the Twelve Great Feasts (1790–1812). Collection of the Babruysk Local History Museum.',
		'description_be': 'Абраз «Уваскрасенне Хрыстова» (1790–1812). Са збору Бабруйскага краязнаўчага музея.',
		'description_ru': 'Икона «Воскресение Христово» (1790–1812). Из собрания Бобруйского краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Resurrection of Christ', 'Babrujsk'),
	},
	{
		'slug': 'ikona-voskresenie-s-dvenadcatju-prazdnikami-2',
		'filename': 'Icon of the Resurrection with Twelve Great Feasts on blue border (1890-1899) - Babruysk Museum.jpg',
		'date_wikitext': '{{other date|between|1890|1899}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': 'Late 19th-century Orthodox icon of the Resurrection of Christ surrounded by the Twelve Great Feasts framed by a blue border (1890–1899). Collection of the Babruysk Local History Museum.',
		'description_be': 'Абраз «Уваскрасенне з дванаццаццю святамі» (1890–1899). Са збору Бабруйскага краязнаўчага музея.',
		'description_ru': 'Икона «Воскресение с двенадцатью праздниками» (1890–1899). Из собрания Бобруйского краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Resurrection of Christ', 'Babrujsk'),
	},
	# --- Klichau Local History Museum (4) ---
	{
		'slug': 'ikona-kovchezhnaia-bogomater-nechaiannaia-radost',
		'filename': 'Icon of the Theotokos Unexpected Joy (19th century) - Klichau Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': '19th-century recessed-panel (kovcheg) Orthodox icon of the Theotokos "Unexpected Joy" with border saints. Collection of the Klichau Local History Museum.',
		'description_be': 'Абраз каўчэжны «Маці Божая Неспадзяваная Радасць» (XIX ст.). Са збору Клічаўскага краязнаўчага музея.',
		'description_ru': 'Икона ковчежная «Богоматерь Нечаянная Радость» (XIX в.). Из собрания Кличевского краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Unexpected joy (icon)', 'Icons of Virgin Mary', 'Kličaŭ'),
	},
	{
		'slug': 'ikona-sviatoi-prorok-ilia',
		'filename': 'Icon of Saint Prophet Elijah in the wilderness (19th century) - Klichau Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': '19th-century Orthodox icon of Saint Prophet Elijah in the wilderness with his Fiery Ascension in the upper right. Collection of the Klichau Local History Museum.',
		'description_be': 'Абраз «Святы прарок Ілля» (XIX ст.). Са збору Клічаўскага краязнаўчага музея.',
		'description_ru': 'Икона «Святой пророк Илья» (XIX в.). Из собрания Кличевского краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Elijah in icons', 'Kličaŭ'),
	},
	{
		'slug': 'kona-spas-vsederzhitel-3',
		'filename': 'Icon of Christ Pantocrator on dark ground (19th century) - Klichau Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': '19th-century Orthodox icon of Christ Pantocrator blessing and holding an open Gospel. Collection of the Klichau Local History Museum.',
		'description_be': 'Абраз «Спас Уседзяржыцель» (XIX ст.). Са збору Клічаўскага краязнаўчага музея.',
		'description_ru': 'Икона «Спас Вседержитель» (XIX в.). Из собрания Кличевского краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Christ Pantocrator', 'Kličaŭ'),
	},
	{
		'slug': 'kona-vozdvizhenie-kresta-gospodnja',
		'filename': 'Icon of the Exaltation of the Holy Cross (19th century) - Klichau Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': '19th-century Orthodox icon of the Exaltation of the Holy Cross with Saints Constantine and Helena. Collection of the Klichau Local History Museum.',
		'description_be': 'Абраз «Узвіжанне Крыжа Гасподняга» (XIX ст.). Са збору Клічаўскага краязнаўчага музея.',
		'description_ru': 'Икона «Воздвижение Креста Господня» (XIX в.). Из собрания Кличевского краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Feast of the Cross', 'Kličaŭ'),
	},
	# --- Orsha Museum Complex (1) ---
	{
		'slug': 'null-1-1-16',
		'filename': 'Icon of Our Lady of Kazan (1880-1901) - Orsha Museum Complex.jpg',
		'date_wikitext': '{{other date|between|1880|1901}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': 'Late 19th-century Orthodox icon of Our Lady of Kazan painted on a wooden board (1880–1901). Collection of the Museum Complex of History and Culture of Orsha Region.',
		'description_be': 'Абраз «Маці Боская Казанская» (1880–1901). Са збору Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Икона «Матерь Божия Казанская» (1880–1901). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Our Lady of Kazan', 'Icons of Virgin Mary', 'Orša'),
	},
]


def main() -> None:
	'''Upload all 52 curated Batch 20 items to Wikimedia Commons and audit.'''
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	base_dir = Path('downloads/batch20_all')
	receipts_path = Path('batch20_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists():
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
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
			author_death_years=DEATH_YEARS,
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

		summary = f'Upload public domain Belarusian museum artwork from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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

	print(f'BATCH 20 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
