'''Embed Batch 39-43 Belarusian icons, Zenon Lenski portrait, 1884 Brest Fortress plan, 1910-1913 Horki postcards, Kupala/Kolas editions, and historical archival documents across 8 Wikipedia languages.

Covers 43 articles across `be` (11), `be-tarask` (8), `ru` (11), `pl` (4), `uk` (3),
`en` (2), `de` (2), and `lt` (2). Includes `--dry-run` anchor verification and idempotency
via `wikipedia_wave8_receipts.json`.
'''

import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR


EDITS: list[dict[str, Any]] = [
	# --- 1. Zenon Lenski (Batch 39 portrait upgrade) ---
	{
		'lang': 'be',
		'title': 'Зянон Аляксандравіч Ленскі',
		'anchor': '== Творы ==',
		'section_title': '',
		'files': [
			(
				'Zenon Lenski - Portrait of Grandmother Scholastica Karkazovich nee Uniechowska (1880-1890) - National Historical Museum of Belarus.jpg',
				'Зянон Ленскі. «Партрэт бабулі Схаластыкі Карказовіч з роду Уніхоўскіх» (1880—1890, НГМ РБ)',
			),
		],
		'summary': 'Дададзены партрэт бабулі Схаластыкі Карказовіч пэндзля Зянона Ленскага (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Зянон Ленскі',
		'anchor': '== Творы ==',
		'section_title': '',
		'files': [
			(
				'Zenon Lenski - Portrait of Grandmother Scholastica Karkazovich nee Uniechowska (1880-1890) - National Historical Museum of Belarus.jpg',
				'Зянон Ленскі. «Партрэт бабулі Схаластыкі Карказовіч з роду Уніхоўскіх» (1880—1890)',
			),
		],
		'summary': 'Дададзены партрэт пэндзля Зянона Ленскага з Нацыянальнага гістарычнага музэю (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Zenon Łęski',
		'anchor': '== Twórczość ==',
		'section_title': '',
		'files': [
			(
				'Zenon Lenski - Portrait of Grandmother Scholastica Karkazovich nee Uniechowska (1880-1890) - National Historical Museum of Belarus.jpg',
				'Zenon Łęski, Portret babci Scholastyki Karkazowicz z domu Uniechowskiej (1880–1890, Narodowe Muzeum Historyczne Białorusi)',
			),
		],
		'summary': 'Dodano portret autorstwa Zenona Łęskiego ze zbiorów Narodowego Muzeum Historycznego Białorusi (dkmf.by)',
	},

	# --- 2. Three Martyrs of Vilnius (Batch 39 Polotsk icon) ---
	{
		'lang': 'be',
		'title': 'Віленскія пакутнікі',
		'anchor': '== Літаратура ==',
		'section_title': '',
		'files': [
			(
				'Icon of the Three Martyrs of Vilnius Anthony, John, and Eustathius (19th century) - Polotsk Museum-Reserve.jpg',
				'Абраз «Віленскія пакутнікі» (Антоній, Іаан і Еўстафій, XIX ст., Полацкі музей-запаведнік)',
			),
		],
		'summary': 'Дададзены абраз XIX ст. «Віленскія пакутнікі» з Полацкага музея-запаведніка (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Віленскія мучанікі',
		'anchor': '== Памяць ==',
		'section_title': '',
		'files': [
			(
				'Icon of the Three Martyrs of Vilnius Anthony, John, and Eustathius (19th century) - Polotsk Museum-Reserve.jpg',
				'Абраз «Віленскія пакутнікі» XIX стагодзьдзя са збораў Полацкага музэю-запаведніку',
			),
		],
		'summary': 'Дададзены абраз XIX ст. «Віленскія пакутнікі» (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Виленские мученики',
		'anchor': '== Житие ==',
		'section_title': '',
		'files': [
			(
				'Icon of the Three Martyrs of Vilnius Anthony, John, and Eustathius (19th century) - Polotsk Museum-Reserve.jpg',
				'Икона «Виленские мученики» (XIX век, Национальный Полоцкий историко-культурный музей-заповедник)',
			),
		],
		'summary': 'Добавлена икона XIX века «Виленские мученики» из Полоцкого музея-заповедника (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Męczennicy wileńscy',
		'anchor': '== Kult ==',
		'section_title': '',
		'files': [
			(
				'Icon of the Three Martyrs of Vilnius Anthony, John, and Eustathius (19th century) - Polotsk Museum-Reserve.jpg',
				'XIX-wieczna białoruska ikona Męczenników Wileńskich ze zbiorów Muzeum-Rezerwatu w Połocku',
			),
		],
		'summary': 'Dodano XIX-wieczną ikonę Męczenników Wileńskich z muzeum w Połocku (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Anthony, John, and Eustathius',
		'anchor': '== Veneration ==',
		'section_title': '',
		'files': [
			(
				'Icon of the Three Martyrs of Vilnius Anthony, John, and Eustathius (19th century) - Polotsk Museum-Reserve.jpg',
				'19th-century Belarusian icon of the Three Martyrs of Vilnius (National Polotsk Historical and Cultural Museum-Reserve)',
			),
		],
		'summary': 'Add 19th-century Belarusian icon of the Three Martyrs of Vilnius from Polotsk Museum-Reserve (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Vilniaus kankiniai',
		'anchor': '== Išnašos ==',
		'section_title': '',
		'files': [
			(
				'Icon of the Three Martyrs of Vilnius Anthony, John, and Eustathius (19th century) - Polotsk Museum-Reserve.jpg',
				'XIX a. baltarusiška Vilniaus kankinių ikona (Polocko istorijos ir kultūros muziejus-draustinis)',
			),
		],
		'summary': 'Pridėta XIX a. Vilniaus kankinių ikona iš Polocko muziejaus (dkmf.by)',
	},

	# --- 3. Brest Fortress 1884 General Plan (Batch 40, all 8 languages!) ---
	{
		'lang': 'be',
		'title': 'Брэсцкая крэпасць',
		'anchor': '== Умацаванні ==',
		'section_title': '',
		'files': [
			(
				'General Plan of Brest-Litovsk Fortress showing works completed in 1884 (1884) - Brest Fortress Memorial Complex.jpg',
				'Генеральны план Брэст-Літоўскай крэпасці з паказаннем выкананых работ у 1884 годзе',
			),
		],
		'summary': 'Дададзены генеральны план Брэст-Літоўскай крэпасці 1884 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Берасьцейская крэпасьць',
		'anchor': '== Архітэктура ==',
		'section_title': '',
		'files': [
			(
				'General Plan of Brest-Litovsk Fortress showing works completed in 1884 (1884) - Brest Fortress Memorial Complex.jpg',
				'Генэральны плян Берасьцейскай крэпасьці з паказаньнем выкананых працаў у 1884 годзе',
			),
		],
		'summary': 'Дададзены генэральны плян Берасьцейскай крэпасьці 1884 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Брестская крепость',
		'anchor': '== Строительство и устройство ==',
		'section_title': '',
		'files': [
			(
				'General Plan of Brest-Litovsk Fortress showing works completed in 1884 (1884) - Brest Fortress Memorial Complex.jpg',
				'Генеральный план Брест-Литовской крепости с показанием произведённых работ в 1884 году',
			),
		],
		'summary': 'Добавлен генеральный план Брест-Литовской крепости 1884 года (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Берестейська фортеця',
		'anchor': '== Будівництво ==',
		'section_title': '',
		'files': [
			(
				'General Plan of Brest-Litovsk Fortress showing works completed in 1884 (1884) - Brest Fortress Memorial Complex.jpg',
				'Генеральний план Берестейської фортеці із зазначенням робіт, виконаних у 1884 році',
			),
		],
		'summary': 'Додано генеральний план Берестейської фортеці 1884 року (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Twierdza Brzeska',
		'anchor': '== Historia ==',
		'section_title': '',
		'files': [
			(
				'General Plan of Brest-Litovsk Fortress showing works completed in 1884 (1884) - Brest Fortress Memorial Complex.jpg',
				'Plan generalny Twierdzy Brzeskiej z zaznaczeniem prac wykonanych w 1884 roku',
			),
		],
		'summary': 'Dodano plan generalny Twierdzy Brzeskiej z 1884 roku (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Brest Fortress',
		'anchor': '==Description==',
		'section_title': '',
		'files': [
			(
				'General Plan of Brest-Litovsk Fortress showing works completed in 1884 (1884) - Brest Fortress Memorial Complex.jpg',
				'General engineering plan of Brest-Litovsk Fortress showing fortification works completed in 1884',
			),
		],
		'summary': 'Add 1884 general engineering plan of Brest-Litovsk Fortress from Brest Fortress Memorial Complex (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Brester Festung',
		'anchor': '== Errichtung und Ausbau ==',
		'section_title': '',
		'files': [
			(
				'General Plan of Brest-Litovsk Fortress showing works completed in 1884 (1884) - Brest Fortress Memorial Complex.jpg',
				'Generalplan der Festung Brest-Litowsk mit den 1884 ausgeführten Befestigungsarbeiten',
			),
		],
		'summary': 'Generalplan der Festung Brest-Litowsk von 1884 ergänzt (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Bresto tvirtovė',
		'anchor': '== Tvirtovės objektai ==',
		'section_title': '',
		'files': [
			(
				'General Plan of Brest-Litovsk Fortress showing works completed in 1884 (1884) - Brest Fortress Memorial Complex.jpg',
				'1884 m. Bresto tvirtovės generalinis planas',
			),
		],
		'summary': 'Pridėtas 1884 m. Bresto tvirtovės generalinis planas (dkmf.by)',
	},

	# --- 4. Polotsk, Hrodna & Vetka Museums (Batch 39 icons, unillustrated articles!) ---
	{
		'lang': 'be',
		'title': 'Нацыянальны Полацкі гісторыка-культурны музей-запаведнік',
		'anchor': '== Гісторыя ==',
		'section_title': '',
		'files': [
			(
				'Icon of the Presentation of Jesus at the Temple (18th century) - Polotsk Museum-Reserve.jpg',
				'Абраз «Стрэчанне» XVIII ст. са збораў Полацкага музея-запаведніка',
			),
			(
				'Icon of the Ascension of Christ (1743) - Polotsk Museum-Reserve.jpg',
				'Абраз «Узнясенне Хрыстова» (1743) са збораў Полацкага музея-запаведніка',
			),
		],
		'summary': 'Дададзены беларускія абразы XVIII ст. са збораў Полацкага музея-запаведніка (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Национальный Полоцкий историко-культурный музей-заповедник',
		'anchor': '== Фонды ==',
		'section_title': '',
		'files': [
			(
				'Icon of the Presentation of Jesus at the Temple (18th century) - Polotsk Museum-Reserve.jpg',
				'Икона «Сретение» (XVIII век) из собрания Полоцкого музея-заповедника',
			),
			(
				'Icon of the Ascension of Christ (1743) - Polotsk Museum-Reserve.jpg',
				'Икона «Вознесение Христово» (1743) из собрания Полоцкого музея-заповедника',
			),
		],
		'summary': 'Добавлены иконы XVIII века из фондов Полоцкого музея-заповедника (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Гродзенскі дзяржаўны музей гісторыі рэлігіі',
		'anchor': '== Экспазіцыі. Дзейнасць музея ==',
		'section_title': '',
		'files': [
			(
				'Icon of Saint Thecla (17th-18th century) - Hrodna Museum of the History of Religion.jpg',
				'Абраз «Святая Тэкля» (XVII—XVIII стст.) са збораў музея',
			),
			(
				'Icon of Saint Joseph with the Child Jesus (19th century) - Hrodna Museum of the History of Religion.jpg',
				'Абраз «Святы Іосіф з Дзіцем» (XIX ст.) са збораў музея',
			),
		],
		'summary': 'Дададзены абразы XVII—XIX стст. са збораў Гродзенскага музея гісторыі рэлігіі (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Гродненский государственный музей истории религии',
		'anchor': '== Избранные памятники сакрального искусства из собрания ==',
		'section_title': '',
		'files': [
			(
				'Icon of Saint Thecla (17th-18th century) - Hrodna Museum of the History of Religion.jpg',
				'Икона «Святая Фекла» (XVII—XVIII вв.) из собрания музея',
			),
			(
				'Icon of Saint Joseph with the Child Jesus (19th century) - Hrodna Museum of the History of Religion.jpg',
				'Икона «Святой Иосиф с ребёнком» (XIX в.) из собрания музея',
			),
		],
		'summary': 'Добавлены иконы XVII—XIX вв. из собрания Гродненского музея истории религии (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Веткаўскі музей стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава',
		'anchor': '== Экспазіцыя ==',
		'section_title': '',
		'files': [
			(
				'Icon of Great Martyr Saint George with Scenes of His Life (1801-1850) - Vetka Museum.jpg',
				'Абраз «Вялікамучанік Георгій са сцэнамі жыцця» (1801—1850) са збораў Веткаўскага музея',
			),
		],
		'summary': 'Дададзены абраз XIX ст. са збораў Веткаўскага музея (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Ветковский музей старообрядчества и белорусских традиций имени Ф. Г. Шклярова',
		'anchor': '== Экспозиция ==',
		'section_title': '',
		'files': [
			(
				'Icon of Great Martyr Saint George with Scenes of His Life (1801-1850) - Vetka Museum.jpg',
				'Икона «Великомученик Георгий со сценами жития» (1801—1850) из собрания Ветковского музея',
			),
		],
		'summary': 'Добавлена икона XIX века из собрания Ветковского музея (dkmf.by)',
	},

	# --- 5. 172nd Lida Infantry Regiment & 1917 Freedom Loan (Batches 40 & 42) ---
	{
		'lang': 'ru',
		'title': 'Лидский 172-й пехотный полк',
		'anchor': '== История ==',
		'section_title': '',
		'files': [
			(
				'Clerical register title page of the 172nd Lida Infantry Regiment church (1910) - Lida Museum.jpg',
				'Титульный лист клировой ведомости церкви 172-го пехотного Лидского полка за 1910 год (Лидский историко-художественный музей)',
			),
		],
		'summary': 'Добавлен титульный лист клировой ведомости полковой церкви 1910 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': '172 Pułk Piechoty (Imperium Rosyjskie)',
		'anchor': '== Charakterystyka ==',
		'section_title': '',
		'files': [
			(
				'Clerical register title page of the 172nd Lida Infantry Regiment church (1910) - Lida Museum.jpg',
				'Karta tytułowa wykazu kleru cerkwi 172 Lidzkiego Pułku Piechoty z 1910 roku (Muzeum w Lidzie)',
			),
		],
		'summary': 'Dodano archiwalny dokument cerkwi 172 Lidzkiego Pułku Piechoty z 1910 roku (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Заём Свободы',
		'anchor': '== Облигации и купоны займа ==',
		'section_title': '',
		'files': [
			(
				'Russian Provisional Government 5 percent Freedom Loan 100 Rubles bond reverse (1917) - Orsha Museum.jpg',
				'Оборотная сторона облигации 5% Займа Свободы 1917 года номиналом 100 рублей (Музейный комплекс истории и культуры Оршанщины)',
			),
		],
		'summary': 'Добавлена облигация 5% Займа Свободы 1917 года (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Займ свободи',
		'anchor': '== Джерела та література ==',
		'section_title': '',
		'files': [
			(
				'Russian Provisional Government 5 percent Freedom Loan 100 Rubles bond reverse (1917) - Orsha Museum.jpg',
				'Зворотний бік облігації 5% Позики Свободи 1917 року номіналом 100 рублів',
			),
		],
		'summary': 'Додано облігацію Позики Свободи 1917 року (dkmf.by)',
	},

	# --- 6. Yanka Kupala & Yakub Kolas landmark books + Bielaruski kalendar (Batch 42) ---
	{
		'lang': 'be',
		'title': 'Жалейка (зборнік)',
		'anchor': '== Выданне ==',
		'section_title': '',
		'files': [
			(
				'Yanka Kupala - Zhaleika first poetry collection cover (St. Petersburg, 1908) - Yanka Kupala Museum.jpg',
				'Вокладка першага выдання зборніка «Жалейка» (Пецярбург, 1908, Музей Янкі Купалы)',
			),
		],
		'summary': 'Дададзена вокладка першага выдання зборніка «Жалейка» 1908 года (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Жалейка (сборник)',
		'anchor': '== Издание ==',
		'section_title': '',
		'files': [
			(
				'Yanka Kupala - Zhaleika first poetry collection cover (St. Petersburg, 1908) - Yanka Kupala Museum.jpg',
				'Обложка первого издания сборника «Жалейка» (Петербург, 1908, Музей Янки Купалы)',
			),
		],
		'summary': 'Добавлена обложка первого издания сборника «Жалейка» 1908 года (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Сымон-музыка',
		'anchor': '== Гісторыя ==',
		'section_title': '',
		'files': [
			(
				'Yakub Kolas - Symon Muzyka portrait cover edition (1928) - Minsk Regional Museum.jpg',
				'Вокладка выдання паэмы «Сымон-музыка» 1928 года з партрэтам Якуба Коласа',
			),
		],
		'summary': 'Дададзена вокладка выдання паэмы «Сымон-музыка» 1928 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Сымон-музыка',
		'anchor': '== Гісторыя ==',
		'section_title': '',
		'files': [
			(
				'Yakub Kolas - Symon Muzyka portrait cover edition (1928) - Minsk Regional Museum.jpg',
				'Вокладка выданьня паэмы «Сымон-музыка» 1928 году з партрэтам Якуба Коласа',
			),
		],
		'summary': 'Дададзена вокладка выданьня «Сымон-музыка» 1928 году (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'На ростанях',
		'anchor': '== Гісторыя напісання ==',
		'section_title': '',
		'files': [
			(
				'Yakub Kolas (Taras Husca) - U paleskaj hlusy first edition cover (Wilno, 1923) - Maksim Bahdanovich Museum.jpg',
				'Вокладка першага выдання аповесці «У палескай глушы» — першай часткі трылогіі (Вільня, 1923)',
			),
		],
		'summary': 'Дададзена вокладка першага выдання аповесці «У палескай глушы» 1923 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'На ростанях',
		'anchor': '== Гісторыя напісаньня ==',
		'section_title': '',
		'files': [
			(
				'Yakub Kolas (Taras Husca) - U paleskaj hlusy first edition cover (Wilno, 1923) - Maksim Bahdanovich Museum.jpg',
				'Вокладка першага выданьня аповесьці «У палескай глушы» (Вільня, 1923)',
			),
		],
		'summary': 'Дададзена вокладка першага выданьня «У палескай глушы» 1923 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'На ростанях (Якуб Колас)',
		'anchor': '== История написания ==',
		'section_title': '',
		'files': [
			(
				'Yakub Kolas (Taras Husca) - U paleskaj hlusy first edition cover (Wilno, 1923) - Maksim Bahdanovich Museum.jpg',
				'Обложка первого издания повести «В полесской глуши» (Вильна, 1923)',
			),
		],
		'summary': 'Добавлена обложка первого издания повести «В полесской глуши» 1923 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Беларускі каляндар',
		'anchor': '== Глядзіце таксама ==',
		'section_title': '',
		'files': [
			(
				'Bielaruski Kalendar na 1922 hod green ornamental cover (Wilno, 1921) - Minsk Regional Museum.jpg',
				'Вокладка «Беларускага календара на 1922 год» (Вільня, 1921)',
			),
		],
		'summary': 'Дададзена вокладка «Беларускага календара на 1922 год» (dkmf.by)',
	},

	# --- 7. Horki 1910-1913 high-resolution postcards (Batch 43, 8 languages!) ---
	{
		'lang': 'be',
		'title': 'Горкі',
		'anchor': '== Гісторыя ==',
		'section_title': '',
		'files': [
			(
				'Horki Orshanskaya Street Privet iz Gorok postcard (1913) - Horki Museum.jpg',
				'Аршанская вуліца ў Горках на паштоўцы 1913 года',
			),
			(
				'Horki Taksatsiya building postcard (1911) - Horki Museum.jpg',
				'Будынак Таксацыі ў Горках на паштоўцы 1911 года',
			),
		],
		'summary': 'Дададзены гістарычныя паштоўкі Горак 1911 і 1913 гадоў (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Горкі',
		'anchor': '== Гісторыя ==',
		'section_title': '',
		'files': [
			(
				'Horki Orshanskaya Street Privet iz Gorok postcard (1913) - Horki Museum.jpg',
				'Аршанская вуліца ў Горках на паштоўцы 1913 году',
			),
			(
				'Horki Zarechye panoramic view postcard (1910) - Horki Museum.jpg',
				'Зарэчча ў Горках на паштоўцы 1910 году',
			),
		],
		'summary': 'Дададзены гістарычныя паштоўкі Горак 1910 і 1913 гадоў (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Горки (город)',
		'anchor': '== История ==',
		'section_title': '',
		'files': [
			(
				'Horki Orshanskaya Street Privet iz Gorok postcard (1913) - Horki Museum.jpg',
				'Оршанская улица в Горках на почтовой открытке 1913 года',
			),
			(
				'Horki Taksatsiya building postcard (1911) - Horki Museum.jpg',
				'Здание Таксации в Горках на открытке 1911 года',
			),
		],
		'summary': 'Добавлены исторические почтовые открытки Горок 1911 и 1913 годов (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Горки',
		'anchor': '== Відомі особистості ==',
		'section_title': '',
		'files': [
			(
				'Horki Orshanskaya Street Privet iz Gorok postcard (1913) - Horki Museum.jpg',
				'Оршанська вулиця в Горках на поштовій листівці 1913 року',
			),
		],
		'summary': 'Додано історичну листівку Горок 1913 року (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Horki',
		'anchor': '== Demografia ==',
		'section_title': '',
		'files': [
			(
				'Horki Orshanskaya Street Privet iz Gorok postcard (1913) - Horki Museum.jpg',
				'Ulica Orszańska w Horkach na pocztówce z 1913 roku',
			),
		],
		'summary': 'Dodano historyczną pocztówkę Horek z 1913 roku (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Horki',
		'anchor': '==History==',
		'section_title': '',
		'files': [
			(
				'Horki Orshanskaya Street Privet iz Gorok postcard (1913) - Horki Museum.jpg',
				'Orshanskaya Street in Horki on a 1913 postcard (Horki District Historical and Ethnographic Museum)',
			),
		],
		'summary': 'Add 1913 historical postcard of Orshanskaya Street in Horki (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Horki',
		'anchor': '== Geschichte ==',
		'section_title': '',
		'files': [
			(
				'Horki Orshanskaya Street Privet iz Gorok postcard (1913) - Horki Museum.jpg',
				'Orschanskaja-Straße in Horki auf einer Postkarte von 1913',
			),
		],
		'summary': 'Historische Postkarte von Horki (1913) ergänzt (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Horkos',
		'anchor': '== Istorija ==',
		'section_title': '',
		'files': [
			(
				'Horki Orshanskaya Street Privet iz Gorok postcard (1913) - Horki Museum.jpg',
				'Oršos gatvė Horkose 1913 m. atviruke',
			),
		],
		'summary': 'Pridėtas istorinis 1913 m. Horkų atvirukas (dkmf.by)',
	},
]


def _file_prefix(lang: str) -> str:
	'''Return localized File namespace prefix for a Wikipedia language code.'''
	return {
		'be': 'Файл',
		'be-tarask': 'Файл',
		'ru': 'Файл',
		'uk': 'Файл',
		'pl': 'Plik',
		'de': 'Datei',
		'lt': 'Vaizdas',
		'en': 'File',
	}.get(lang, 'File')


def _format_block(lang: str, files: list[tuple[str, str]]) -> str:
	'''Format one thumb or a compact packed gallery for insertion.'''
	prefix = _file_prefix(lang)
	if len(files) == 1:
		fname, cap = files[0]
		return f'[[{prefix}:{fname}|thumb|{cap}]]\n'
	lines = ['<gallery mode="packed" heights="180">']
	for fname, cap in files:
		lines.append(f'{fname}|{cap}')
	lines.append('</gallery>\n')
	return '\n'.join(lines)


def main() -> None:
	'''Verify anchors (with --dry-run) or embed Batch 39-43 images across 8 Wikipedia languages.'''
	dry_run = '--dry-run' in sys.argv
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	sites: dict[str, Any] = {}
	receipts_path = Path('wikipedia_wave8_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists() and not dry_run:
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_keys = {(r['lang'], r['title']) for r in receipts if r.get('status') in ('updated', 'already_present')}

	before_anchors = {
		'== Крыніцы ==',
		'== Літаратура ==',
		'== Глядзіце таксама ==',
		'== Išnašos ==',
		'== Джерела та література ==',
		'== Відомі особистості ==',
		'== Demografia ==',
	}

	ok = 0
	for idx, spec in enumerate(EDITS, start=1):
		lang = spec['lang']
		title = spec['title']
		if not dry_run and (lang, title) in done_keys:
			print(f'[{idx}/{len(EDITS)}] Already done: {lang}:{title}', flush=True)
			ok += 1
			continue

		if lang not in sites:
			site = pywikibot.Site(lang, 'wikipedia')
			if not dry_run:
				site.login()
			sites[lang] = site
		site = sites[lang]
		page = pywikibot.Page(site, title)
		if not page.exists():
			raise RuntimeError(f'Missing page: {lang}:{title}')
		text = page.get()

		first_fn = spec['files'][0][0]
		if first_fn in text or first_fn.replace(' ', '_') in text:
			print(f'[{idx}/{len(EDITS)}] ALREADY PRESENT: {lang}:{title}', flush=True)
			if not dry_run:
				receipts.append({'lang': lang, 'title': title, 'status': 'already_present', 'files': [f[0] for f in spec['files']]})
				receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			ok += 1
			continue

		anchor = spec['anchor']
		if anchor not in text:
			raise RuntimeError(f'Anchor not found on {lang}:{title}: {anchor}')

		block = _format_block(lang, spec['files'])
		if spec['section_title']:
			insertion = f'{spec["section_title"]}\n{block}\n'
			new_text = text.replace(anchor, f'{insertion}{anchor}', 1)
		elif anchor in before_anchors:
			new_text = text.replace(anchor, f'{block}\n{anchor}', 1)
		else:
			new_text = text.replace(anchor, f'{anchor}\n{block}', 1)

		if dry_run:
			print(f'[{idx}/{len(EDITS)}] DRY-RUN OK: {lang}:{title} ({len(spec["files"])} files)', flush=True)
		else:
			page.text = new_text
			page.save(summary=spec['summary'])
			receipts.append({'lang': lang, 'title': title, 'status': 'updated', 'files': [f[0] for f in spec['files']]})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			print(f'[{idx}/{len(EDITS)}] UPDATED: {lang}:{title}', flush=True)
			time.sleep(0.5)
		ok += 1

	print(f'WIKIPEDIA WAVE 8 {"DRY-RUN" if dry_run else "LIVE"} COMPLETE: {ok}/{len(EDITS)}', flush=True)


if __name__ == '__main__':
	main()
