'''Embed high-resolution (>=800px) Batches 65-66 and dedup-surfaced Commons artifacts across 8 Wikipedia languages (Wave 14).

Strict quality gates enforced in code:
1. Every embedded file is verified live on Commons to exist AND have `max(width, height) >= 800` px.
2. Every embed uses universal `|thumb|` markup (never Latin `|mini|` on Cyrillic wikis).
3. Targets 45 low-image-count articles across `be`, `be-tarask`, `ru`, `pl`, `uk`, `en`, `de`, and `lt`,
   including articles illustrated with high-resolution existing Commons certificates surfaced by
   `commons_dedup.py` during Batch 66 (`1896x1280` and `611x855` px).

Supports `--dry-run` (checks live Commons dimensions + page anchors) and incremental receipts in
`wikipedia_wave14_receipts.json`.
'''

import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR


MIN_LONG_EDGE_PX = 800

TRIODION_FILE = 'Triodion (Triod Tsvetnaya) printed by Andronik Timofeyevich Nevezha in Moscow (1591) - Vetka Museum.jpg'
MORAWSKA_FILE = 'Zuzanna Morawska (A. z Dabrowy) — Wieczory jesienne front cover Krakow (1889) - Dziarzynava Museum.jpg'
SPASOWICZ_FILE = 'Wlodzimierz Spasowicz — Pisma table of contents page (1892) - Dziarzynava Museum.jpg'
SCHONBERG_FILE = 'Gustav von Schonberg — Polozhenie truda v promyshlennosti cover (1896) - Dziarzynava Museum.jpg'
LUKASZKIEWICZ_FILE = 'Julian Antoni Lukaszkiewicz — Przewodnik po Wloszech Art Nouveau cover (1897) - Dziarzynava Museum.jpg'
BARANAVICHY_BLUEPRINT_FILE = 'Baranavichy Magistrate Technical Department brick house architectural blueprint Senatorska 97 (1931) - Baranavichy Museum.jpg'
BARANAVICHY_PERMIT_FILE = 'Baranavichy Magistrate Technical Department building permit Nr. 17969 Senatorska 97 (1931) - Baranavichy Museum.jpg'
PATRIOTIC_WAR_BOOK_FILE = 'USSR Order of the Patriotic War Order Book full outer cover spread (1985) - Luban Museum.jpg'
MEDAL_60_AF_HD_FILE = '«60 лет Вооружённых Сил СССР».jpg'
MEDAL_70_AF_HD_FILE = 'Jubilee Medal 70 Years of the Armed Forces of the USSR certificate cover (1988) - Lyuban Museum.jpg'

EDITS: list[dict[str, Any]] = [
	# --- 1. 1591 Moscow Church Slavonic Triodion by Andronik Nevezha (800x533 px, 8 articles) ---
	{
		'lang': 'en',
		'title': 'Pentecostarion',
		'anchor': '== Content ==',
		'files': [(TRIODION_FILE, 'Open spread of a Church Slavonic Pentecostarion (\'\'Triod Tsvetnaya\'\') printed in Moscow in 1591 by Andronik Timofeyevich Nevezha (Vetka Museum)')],
		'summary': 'Added 1591 Moscow Church Slavonic Pentecostarion spread by Andronik Nevezha (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Pentekostarion',
		'anchor': '== Siehe auch ==',
		'position': 'before',
		'files': [(TRIODION_FILE, 'Aufgeschlagene Seiten eines kirchenslawischen Pentekostarions (\'\'Triod zwetnaja\'\'), gedruckt 1591 in Moskau von Andronik Newescha (Museum Wetka)')],
		'summary': 'Moskauer kirchenslawisches Pentekostarion von 1591 ergänzt (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Трыёдзь',
		'anchor': '== Літаратура ==',
		'position': 'before',
		'files': [(TRIODION_FILE, 'Разварот кнігі «Трыёдзь кветная», надрукаванай у Маскве ў 1591 годзе Андронікам Цімафеевічам Нявежам (Веткаўскі музей)')],
		'summary': 'Дададзены разварот «Трыёдзі кветнай» 1591 года выдання (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Триодь',
		'anchor': '== Триодь цветная ==',
		'files': [(TRIODION_FILE, 'Разворот «Триоди цветной», напечатанной в Москве в 1591 году Андроником Тимофеевичем Невежей (Ветковский музей)')],
		'summary': 'Добавлен разворот «Триоди цветной» 1591 года печати Андроника Невежи (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Тріодь',
		'anchor': '== Див. також ==',
		'position': 'before',
		'files': [(TRIODION_FILE, 'Розворот «Тріоді цвітної», надрукованої в Москві 1591 року Андроником Невежею (Вєтковський музей)')],
		'summary': 'Додано розворот «Тріоді цвітної» 1591 року (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Triodion',
		'anchor': '== See also ==',
		'position': 'before',
		'files': [(TRIODION_FILE, 'Open spread of a Church Slavonic Flowery Triodion (Pentecostarion) printed in Moscow in 1591 by Andronik Timofeyevich Nevezha (Vetka Museum)')],
		'summary': 'Added 1591 Moscow Church Slavonic Triodion spread (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Triodion',
		'anchor': '== Geschichte ==',
		'files': [(TRIODION_FILE, 'Doppelseite des kirchenslawischen Blumigen Triodions (\'\'Triod zwetnaja\'\'), gedruckt 1591 in Moskau von Andronik Newescha')],
		'summary': 'Doppelseite eines Moskauer Triodions von 1591 ergänzt (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Moscow Print Yard',
		'anchor': '==References==',
		'position': 'before',
		'files': [(TRIODION_FILE, 'Open spread of the 1591 Moscow Print Yard \'\'Triodion\'\' (\'\'Triod Tsvetnaya\'\') printed by Andronik Timofeyevich Nevezha (Vetka Museum)')],
		'summary': 'Added 1591 Moscow Print Yard Triodion printed by Andronik Nevezha (dkmf.by)',
	},

	# --- 2. 1889 Kraków Zuzanna Morawska "Wieczory jesienne", Gebethner i Spółka (838x1291 px, 4 articles) ---
	{
		'lang': 'pl',
		'title': 'Zuzanna Morawska',
		'anchor': '== Życiorys ==',
		'files': [(MORAWSKA_FILE, 'Okładka książki Zuzanny Morawskiej (pod pseudonimem A. z Dąbrowy) „Wieczory jesienne. Opowiadanie matki” (Kraków, G. Gebethner i Spółka, 1889)')],
		'summary': 'Dodano okładkę książki „Wieczory jesienne” z 1889 roku (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Гебетнер и Вольф (издательство)',
		'anchor': '== Примечания ==',
		'position': 'before',
		'files': [(MORAWSKA_FILE, 'Обложка книги Зузанны Моравской «Wieczory jesienne» (Краков, G. Gebethner i Spółka, 1889)')],
		'summary': 'Добавлена обложка краковского издания G. Gebethner i Spółka 1889 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Gebethner i Wolff',
		'anchor': '== Historia ==',
		'files': [(MORAWSKA_FILE, 'Okładka książki „Wieczory jesienne” Zuzanny Morawskiej wydanej nakładem krakowskiej filii G. Gebethner i Spółka (1889)')],
		'summary': 'Dodano okładkę krakowskiego wydania G. Gebethner i Spółka z 1889 roku (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Gebethner i Wolff',
		'anchor': '== Geschichte ==',
		'files': [(MORAWSKA_FILE, 'Buchdeckel der Krakauer Ausgabe „Wieczory jesienne“ von Zuzanna Morawska, erschienen bei G. Gebethner i Spółka (1889)')],
		'summary': 'Buchdeckel einer Krakauer Ausgabe von G. Gebethner i Spółka (1889) ergänzt (dkmf.by)',
	},

	# --- 3. 1892 Włodzimierz Spasowicz "Pisma" contents page (850x1267 px, 6 articles) ---
	{
		'lang': 'be',
		'title': 'Уладзімір Данілавіч Спасовіч',
		'anchor': '== Навуковыя працы і памяць ==',
		'files': [(SPASOWICZ_FILE, 'Змест аднаго з тамоў збору твораў «Pisma» Уладзіміра Спасовіча (1892, Музей-сядзіба «Дзяржынава»)')],
		'summary': 'Дададзена старонка зместу выдання «Pisma» Уладзіміра Спасовіча 1892 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Уладзімер Спасовіч',
		'anchor': '== Працы ==',
		'files': [(SPASOWICZ_FILE, 'Зьмест тома збору твораў «Pisma» Ўладзімера Спасовіча (1892, музэй-сядзіба «Дзяржынава»)')],
		'summary': 'Дададзеная старонка зьместу выданьня «Pisma» 1892 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Спасович, Владимир Данилович',
		'anchor': '== Публицистика и исследования ==',
		'files': [(SPASOWICZ_FILE, 'Оглавление тома собрания сочинений «Pisma» В. Д. Спасовича (1892, музей-усадьба «Дзержиново»)')],
		'summary': 'Добавлена страница оглавления издания «Pisma» В. Д. Спасовича 1892 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Włodzimierz Spasowicz',
		'anchor': '== Prace ==',
		'files': [(SPASOWICZ_FILE, 'Spis rzeczy jednego z tomów „Pism” Włodzimierza Spasowicza z 1892 roku (Muzeum w Dzierżynowie)')],
		'summary': 'Dodano spis rzeczy z wydania „Pism” Włodzimierza Spasowicza z 1892 roku (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Włodzimierz Spasowicz',
		'anchor': '==References==',
		'position': 'before',
		'files': [(SPASOWICZ_FILE, 'Table of contents page from an 1892 edition of Włodzimierz Spasowicz\'s \'\'Pisma\'\' (Collected Writings), Dziaržynava Estate-Museum')],
		'summary': 'Added table of contents page from 1892 edition of Spasowicz\'s Pisma (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Włodzimierz Spasowicz',
		'anchor': '== Weblinks ==',
		'position': 'before',
		'files': [(SPASOWICZ_FILE, 'Inhaltsverzeichnis eines Bandes der „Pisma“ von Włodzimierz Spasowicz (1892)')],
		'summary': 'Inhaltsverzeichnis der „Pisma“ (1892) ergänzt (dkmf.by)',
	},

	# --- 4. 1896 Gustav von Schönberg "Положеніе труда въ промышленности" cover (880x1239 px, 3 articles) ---
	{
		'lang': 'ru',
		'title': 'Шёнберг, Густав Фридрих фон',
		'anchor': '== Библиография ==',
		'files': [(SCHONBERG_FILE, 'Обложка русского издания труда Г. Шёнберга «Положение труда в промышленности» (серия «Библиотека для самообразования», т. V, 1896)')],
		'summary': 'Добавлена обложка русского издания книги Г. Шёнберга 1896 года (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Gustav von Schönberg',
		'anchor': '==Selected works==',
		'files': [(SCHONBERG_FILE, 'Front cover of the 1896 Russian edition of Gustav von Schönberg\'s treatise on industrial labor (\'\'Polozhenie truda v promyshlennosti\'\')')],
		'summary': 'Added cover of 1896 Russian edition of Schönberg\'s industrial labor treatise (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Gustav von Schönberg',
		'anchor': '== Werke (Auswahl) ==',
		'files': [(SCHONBERG_FILE, 'Einband der russischen Ausgabe von Gustav von Schönbergs Werk über die Lage der Industriearbeit (1896)')],
		'summary': 'Einband der russischen Ausgabe von 1896 ergänzt (dkmf.by)',
	},

	# --- 5. 1897 Julian Antoni Łukaszkiewicz "Przewodnik po Włoszech" Art Nouveau cover (858x1266 px, 1 article) ---
	{
		'lang': 'pl',
		'title': 'Julian Łukaszkiewicz',
		'anchor': '== Publikacje ==',
		'files': [(LUKASZKIEWICZ_FILE, 'Secesyjna okładka „Przewodnika po Włoszech” ks. Juliana Antoniego Łukaszkiewicza (1897)')],
		'summary': 'Dodano okładkę „Przewodnika po Włoszech” z 1897 roku (dkmf.by)',
	},

	# --- 6. 1931 Baranavičy Magistrate architectural blueprint (945x1500) & building permit (942x1500) (11 articles) ---
	{
		'lang': 'be-tarask',
		'title': 'Баранавіцкі краязнаўчы музэй',
		'anchor': '== Пасьляваенны пэрыяд ==',
		'position': 'before',
		'files': [(BARANAVICHY_BLUEPRINT_FILE, 'Праект будаўніцтва мураванага дома па вул. Сэнатарскай, 97 у Баранавічах (Тэхнічны аддзел магістрату, 1931; з фондаў Баранавіцкага краязнаўчага музэю)')],
		'summary': 'Дададзены архітэктурны праект 1931 году з фондаў Баранавіцкага краязнаўчага музэю (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Баранавіцкі павет (1919—1940)',
		'anchor': '== Літаратура ==',
		'position': 'before',
		'files': [
			(BARANAVICHY_BLUEPRINT_FILE, 'Праект будаўніцтва мураванага дома па вул. Сенатарскай, 97 у Баранавічах, складзены Тэхнічным аддзелам магістрата ў 1931 годзе'),
			(BARANAVICHY_PERMIT_FILE, 'Дазвол магістрата г. Баранавічы № 17969 на будаўніцтва дома (16 верасня 1931 года)'),
		],
		'summary': 'Дададзены праект і дазвол на будаўніцтва магістрата Баранавічаў 1931 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Баранавіцкі павет',
		'anchor': '== Гміны ==',
		'files': [(BARANAVICHY_BLUEPRINT_FILE, 'Праект будаўніцтва мураванага дома па вул. Сэнатарскай, 97 у Баранавічах (Тэхнічны аддзел магістрату, 1931)')],
		'summary': 'Дададзены архітэктурны праект Баранавіцкага магістрату 1931 году (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Powiat baranowicki',
		'anchor': '== Gminy i miasta ==',
		'files': [
			(BARANAVICHY_BLUEPRINT_FILE, 'Projekt budowy parterowego domu murowanego przy ul. Senatorskiej 97 w Baranowiczach (Wydział Techniczny Magistratu m. Baranowicz, 1931)'),
			(BARANAVICHY_PERMIT_FILE, 'Zezwolenie budowlane Magistratu m. Baranowicz Nr 17969 z 16 września 1931 roku'),
		],
		'summary': 'Dodano projekt i zezwolenie budowlane Magistratu m. Baranowicz z 1931 roku (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Барановицький повіт',
		'anchor': '==Адміністративний поділ повіту==',
		'files': [(BARANAVICHY_BLUEPRINT_FILE, 'Проєкт будівництва цегляного будинку на вул. Сенаторській, 97 у Барановичах (Технічний відділ магістрату, 1931)')],
		'summary': 'Додано архітектурний проєкт Барановицького магістрату 1931 року (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Baranovičių apskritis',
		'anchor': '== Istorija ==',
		'files': [(BARANAVICHY_BLUEPRINT_FILE, '1931 m. Baranovičių magistrato Technikos skyriaus parengtas mūrinio namo projektas Senatorskos g. 97')],
		'summary': 'Pridėtas 1931 m. Baranovičių magistrato architektūrinis projektas (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Новогрудское воеводство (II Речь Посполитая)',
		'anchor': '== Население ==',
		'files': [(BARANAVICHY_PERMIT_FILE, 'Разрешение на строительство № 17969, выданное Техническим отделом Магистрата г. Барановичи 16 сентября 1931 года')],
		'summary': 'Добавлено разрешение на строительство Барановичского магистрата 1931 года (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Woiwodschaft Nowogródek (1921–1939)',
		'anchor': '== Geschichte ==',
		'files': [(BARANAVICHY_BLUEPRINT_FILE, 'Bauplan eines gemauerten Wohnhauses in Baranowicze, erstellt von der Technischen Abteilung des Magistrats (1931)')],
		'summary': 'Historischer Bauplan des Magistrats Baranowicze von 1931 ergänzt (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Naugarduko vaivadija (1921–1939)',
		'anchor': '== Istorija ==',
		'files': [(BARANAVICHY_PERMIT_FILE, '1931 m. rugsėjo 16 d. Baranovičių magistrato Technikos skyriaus išduotas statybos leidimas Nr. 17969')],
		'summary': 'Pridėtas 1931 m. Baranovičių magistrato statybos leidimas (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Baranovičiai',
		'anchor': '== Istorija ==',
		'files': [(BARANAVICHY_BLUEPRINT_FILE, '1931 m. Baranovičių magistrato Technikos skyriaus parengtas mūrinio namo projektas Senatorskos g. 97')],
		'summary': 'Pridėtas 1931 m. Baranovičių magistrato namo projektas (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Vakarų Baltarusija',
		'anchor': '== Taip pat skaitykite ==',
		'position': 'before',
		'files': [(BARANAVICHY_PERMIT_FILE, '1931 m. rugsėjo 16 d. Baranovičių magistrato statybos leidimas (Antroji Lenkijos Respublika)')],
		'summary': 'Pridėtas tarpukario Baranovičių magistrato dokumentas (1931 m., dkmf.by)',
	},

	# --- 7. 1985 USSR Order of the Patriotic War Order Book full cover spread (800x560 px, 2 articles) ---
	{
		'lang': 'be',
		'title': 'Ордэн Айчыннай вайны',
		'anchor': '== [[Статут, апісанне|Статут]] ордэна ==',
		'files': [(PATRIOTIC_WAR_BOOK_FILE, 'Вокладка ордэнскай кніжкі ўзнагароджанага ордэнам Айчыннай вайны (1985, Любанскі музей народнай славы)')],
		'summary': 'Дададзена вокладка ордэнскай кніжкі ордэна Айчыннай вайны 1985 года (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Orden des Vaterländischen Krieges',
		'anchor': '== Vergabe ==',
		'files': [(PATRIOTIC_WAR_BOOK_FILE, 'Einband eines Ordensbuches zum Orden des Vaterländischen Krieges (1985, Museum Ljuban)')],
		'summary': 'Einband eines Ordensbuches von 1985 ergänzt (dkmf.by)',
	},

	# --- 8. Dedup-surfaced HD Commons certificate: 60 Years of Armed Forces of USSR (1896x1280 px, 4 articles) ---
	{
		'lang': 'pl',
		'title': 'Medal jubileuszowy „60 lat Sił Zbrojnych ZSRR”',
		'anchor': '== Opis odznaki ==',
		'files': [(MEDAL_60_AF_HD_FILE, 'Wnętrze legitymacji do Medalu jubileuszowego „60 lat Sił Zbrojnych ZSRR”')],
		'summary': 'Dodano zdjęcie legitymacji do medalu „60 lat Sił Zbrojnych ZSRR”',
	},
	{
		'lang': 'uk',
		'title': 'Медаль «60 років Збройних Сил СРСР»',
		'anchor': '== Нагородження медаллю ==',
		'files': [(MEDAL_60_AF_HD_FILE, 'Розворот посвідчення до ювілейної медалі «60 років Збройних Сил СРСР»')],
		'summary': 'Додано розворот посвідчення до медалі «60 років Збройних Сил СРСР»',
	},
	{
		'lang': 'en',
		'title': 'Jubilee Medal "60 Years of the Armed Forces of the USSR"',
		'anchor': '== Medal description ==',
		'files': [(MEDAL_60_AF_HD_FILE, 'Award certificate interior for the Jubilee Medal "60 Years of the Armed Forces of the USSR"')],
		'summary': 'Added award certificate interior for Jubilee Medal "60 Years of the Armed Forces of the USSR"',
	},
	{
		'lang': 'de',
		'title': 'Medaille „60 Jahre Streitkräfte der UdSSR“',
		'anchor': '== Literatur ==',
		'position': 'before',
		'files': [(MEDAL_60_AF_HD_FILE, 'Innenseiten der Verleihungsurkunde zur Medaille „60 Jahre Streitkräfte der UdSSR“')],
		'summary': 'Verleihungsurkunde zur Medaille ergänzt',
	},

	# --- 9. Dedup-surfaced HD Commons certificate: 70 Years of Armed Forces of USSR (611x855 px, 6 articles) ---
	{
		'lang': 'be',
		'title': 'Юбілейны медаль «70 гадоў Узброеных Сіл СССР»',
		'anchor': '== Апісанне медаля ==',
		'files': [(MEDAL_70_AF_HD_FILE, 'Вокладка пасведчання да юбілейнага медаля «70 гадоў Узброеных Сіл СССР» (1988, Любанскі музей народнай славы)')],
		'summary': 'Дададзена вокладка пасведчання да медаля «70 гадоў Узброеных Сіл СССР» (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Юбилейная медаль «70 лет Вооружённых Сил СССР»',
		'anchor': '== Описание медали ==',
		'files': [(MEDAL_70_AF_HD_FILE, 'Обложка удостоверения к юбилейной медали «70 лет Вооружённых Сил СССР» (1988, Любанский музей народной славы)')],
		'summary': 'Добавлена обложка удостоверения к медали «70 лет Вооружённых Сил СССР» (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Medal jubileuszowy „70 lat Sił Zbrojnych ZSRR”',
		'anchor': '== Opis odznaki ==',
		'files': [(MEDAL_70_AF_HD_FILE, 'Okładka legitymacji do Medalu jubileuszowego „70 lat Sił Zbrojnych ZSRR” (1988)')],
		'summary': 'Dodano okładkę legitymacji do medalu „70 lat Sił Zbrojnych ZSRR” (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Медаль «70 років Збройних Сил СРСР»',
		'anchor': '== Нагородження медаллю ==',
		'files': [(MEDAL_70_AF_HD_FILE, 'Обкладинка посвідчення до ювілейної медалі «70 років Збройних Сил СРСР» (1988)')],
		'summary': 'Додано обкладинку посвідчення до медалі «70 років Збройних Сил СРСР» (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Jubilee Medal "70 Years of the Armed Forces of the USSR"',
		'anchor': '== Medal Description ==',
		'files': [(MEDAL_70_AF_HD_FILE, 'Award certificate cover for the Jubilee Medal "70 Years of the Armed Forces of the USSR" (1988, Luban Museum)')],
		'summary': 'Added 1988 award certificate cover for Jubilee Medal "70 Years of the Armed Forces of the USSR" (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Medaille „70 Jahre Streitkräfte der UdSSR“',
		'anchor': '== Literatur ==',
		'position': 'before',
		'files': [(MEDAL_70_AF_HD_FILE, 'Deckblatt der Verleihungsurkunde zur Medaille „70 Jahre Streitkräfte der UdSSR“ (1988)')],
		'summary': 'Verleihungsurkunde von 1988 zur Medaille ergänzt (dkmf.by)',
	},
]


def _format_thumb(lang: str, filename: str, caption: str) -> str:
	'''Format a localized thumbnail wikilink using universal `|thumb|` syntax.'''
	ns = {
		'be': 'Файл',
		'be-tarask': 'Файл',
		'ru': 'Файл',
		'uk': 'Файл',
		'pl': 'Plik',
		'de': 'Datei',
		'lt': 'Vaizdas',
		'en': 'File',
	}[lang]
	return f'[[{ns}:{filename}|thumb|{caption}]]'


def _verify_commons_resolutions(commons_site: Any, filenames: list[str]) -> dict[str, tuple[int, int]]:
	'''Verify every target file exists on Commons and has max(w, h) >= MIN_LONG_EDGE_PX.'''
	unique = sorted(set(filenames))
	dims: dict[str, tuple[int, int]] = {}
	for i in range(0, len(unique), 25):
		chunk = [f'File:{fn}' for fn in unique[i:i + 25]]
		res = commons_site.simple_request(
			action='query',
			titles='|'.join(chunk),
			prop='imageinfo',
			iiprop='size',
		).submit()
		for p in res['query']['pages'].values():
			title = p.get('title', '').removeprefix('File:')
			if 'missing' in p or not p.get('imageinfo'):
				raise RuntimeError(f'Commons file missing: File:{title}')
			ii = p['imageinfo'][0]
			w, h = int(ii['width']), int(ii['height'])
			if max(w, h) < MIN_LONG_EDGE_PX:
				raise RuntimeError(f'Refusing low-resolution embed: File:{title} ({w}x{h} < {MIN_LONG_EDGE_PX}px)')
			dims[title] = (w, h)
	return dims


def main() -> None:
	'''Dry-run resolution & anchor checks or execute live Wikipedia Wave 14 edits.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	all_files = [fn for edit in EDITS for fn, _ in edit['files']]
	dims = _verify_commons_resolutions(commons_site, all_files)
	print(f'Verified {len(dims)} unique Commons files (all >= {MIN_LONG_EDGE_PX}px long edge).', flush=True)

	receipts_path = Path('wikipedia_wave14_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists() and not dry_run:
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_keys = {(r['lang'], r['title']) for r in receipts}

	sites: dict[str, Any] = {}
	total = len(EDITS)
	for pos, edit in enumerate(EDITS, start=1):
		lang = edit['lang']
		title = edit['title']
		anchor = edit['anchor']
		position = edit.get('position', 'after')
		if not dry_run and (lang, title) in done_keys:
			print(f'[{pos}/{total}] Already done: {lang}:{title}', flush=True)
			continue

		if lang not in sites:
			s = pywikibot.Site(lang, 'wikipedia')
			if not dry_run:
				s.login()
			sites[lang] = s
		site = sites[lang]
		page = pywikibot.Page(site, title)
		if not page.exists():
			raise RuntimeError(f'Missing page: {lang}:{title}')
		text = page.text
		if anchor not in text:
			raise RuntimeError(f'Anchor not found on {lang}:{title}: {anchor!r}')

		to_add = [
			(fn, cap)
			for fn, cap in edit['files']
			if fn not in text and fn.replace(' ', '_') not in text
		]
		if dry_run:
			res_str = ', '.join(f'{dims[fn][0]}x{dims[fn][1]}' for fn, _ in edit['files'])
			print(f'[{pos}/{total}] DRY-RUN OK: {lang}:{title} | {res_str} | pos={position} | add={len(to_add)}', flush=True)
			continue

		if not to_add:
			print(f'[{pos}/{total}] ALREADY PRESENT: {lang}:{title}', flush=True)
			receipts.append({'lang': lang, 'title': title, 'status': 'already_present', 'files': [fn for fn, _ in edit['files']]})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			continue

		block = '\n'.join(_format_thumb(lang, fn, cap) for fn, cap in to_add)
		if position == 'before':
			page.text = text.replace(anchor, f'{block}\n\n{anchor}', 1)
		else:
			page.text = text.replace(anchor, f'{anchor}\n{block}', 1)
		page.save(summary=edit['summary'], minor=False)
		receipts.append({'lang': lang, 'title': title, 'status': 'updated', 'files': [fn for fn, _ in to_add]})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{pos}/{total}] UPDATED: {lang}:{title}', flush=True)
		time.sleep(0.5)

	mode = 'DRY-RUN' if dry_run else 'LIVE'
	print(f'WIKIPEDIA WAVE 14 {mode} COMPLETE: {total}/{total}', flush=True)


if __name__ == '__main__':
	main()
