'''Embed high-resolution (>=800px) Batches 57-60 and dedup-surfaced Commons artifacts across 8 Wikipedia languages (Wave 12).

Strict quality gates enforced in code:
1. Every embedded file is verified live on Commons to exist AND have `max(width, height) >= 800` px.
2. Every embed uses universal `|thumb|` markup (never Latin `|mini|` on Cyrillic wikis).
3. Targets 49 low-image-count articles across `be`, `be-tarask`, `ru`, `pl`, `uk`, `en`, `de`, and `lt`,
   including 4 articles illustrated with existing 2K-3.3K Commons files discovered by `commons_dedup.py`
   instead of re-uploading lower-resolution copies.

Supports `--dry-run` (checks live Commons dimensions + page anchors) and incremental receipts in
`wikipedia_wave12_receipts.json`.
'''

import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR


MIN_LONG_EDGE_PX = 800

EDITS: list[dict[str, Any]] = [
	# --- 1. Interwar 1.7K HD Pastavy Photo-Postcards by Wacław Białkowski (18 articles, 8 languages) ---
	{
		'lang': 'be',
		'title': 'Паставы',
		'anchor': '== Гісторыя ==',
		'files': [
			('Pastavy Market Square (Rynek w Postawach) photo-postcard by Waclaw Bialkowski (1930s) - Braslaw Museum.jpg', 'Рыначная плошча ў Паставах у 1930-я гады (фотапаштоўка Вацлава Бялкоўскага)'),
			('Pastavy Cloth Hall (Sukiennice w Postawach) photo-postcard by Waclaw Bialkowski (1930s) - Braslaw Museum.jpg', 'Гандлёвыя рады (суконныя рады) у Паставах у 1930-я гады'),
		],
		'summary': 'Дададзены гістарычныя фотапаштоўкі Пастаў 1930-х гадоў высокага разрознення (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Паставы',
		'anchor': '== Гісторыя ==',
		'files': [
			('Pastavy Market Square (Rynek w Postawach) photo-postcard by Waclaw Bialkowski (1930s) - Braslaw Museum.jpg', 'Рынкавы пляц у Паставах у 1930-я гады (фотапаштоўка Вацлава Бялкоўскага)'),
			('Pastavy Cloth Hall (Sukiennice w Postawach) photo-postcard by Waclaw Bialkowski (1930s) - Braslaw Museum.jpg', 'Гандлёвыя рады ў Паставах у 1930-я гады'),
		],
		'summary': 'Дададзены гістарычныя фотапаштоўкі Паставаў 1930-х гадоў (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Поставы',
		'anchor': '== История ==',
		'files': [
			('Pastavy Market Square (Rynek w Postawach) photo-postcard by Waclaw Bialkowski (1930s) - Braslaw Museum.jpg', 'Рыночная площадь в Поставах в 1930-е годы (фотооткрытка Вацлава Бялковского)'),
			('Pastavy Cloth Hall (Sukiennice w Postawach) photo-postcard by Waclaw Bialkowski (1930s) - Braslaw Museum.jpg', 'Торговые (суконные) ряды в Поставах в 1930-е годы'),
		],
		'summary': 'Добавлены исторические фотооткрытки Постав 1930-х годов высокого разрешения (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Постави',
		'anchor': '== Історія ==',
		'files': [
			('Pastavy Market Square (Rynek w Postawach) photo-postcard by Waclaw Bialkowski (1930s) - Braslaw Museum.jpg', 'Ринкова площа в Поставах у 1930-х роках (фотолистівка Вацлава Бялковського)'),
			('Pastavy Cloth Hall (Sukiennice w Postawach) photo-postcard by Waclaw Bialkowski (1930s) - Braslaw Museum.jpg', 'Торгові ряди в Поставах у 1930-х роках'),
		],
		'summary': 'Додано історичні фотолистівки Постав 1930-х років (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Pastavy',
		'anchor': '==History==',
		'files': [
			('Pastavy Market Square (Rynek w Postawach) photo-postcard by Waclaw Bialkowski (1930s) - Braslaw Museum.jpg', 'Market day on Pastavy Market Square in the 1930s (photo-postcard by Wacław Białkowski)'),
			('Pastavy Cloth Hall (Sukiennice w Postawach) photo-postcard by Waclaw Bialkowski (1930s) - Braslaw Museum.jpg', 'Historic Cloth Hall (trading rows) in Pastavy in the 1930s'),
		],
		'summary': 'Added high-resolution 1930s historical photo-postcards of Pastavy (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Pastawy',
		'anchor': '== Geschichte ==',
		'files': [
			('Pastavy Market Square (Rynek w Postawach) photo-postcard by Waclaw Bialkowski (1930s) - Braslaw Museum.jpg', 'Marktplatz von Pastawy in den 1930er Jahren (Fotopostkarte von Wacław Białkowski)'),
			('Pastavy Cloth Hall (Sukiennice w Postawach) photo-postcard by Waclaw Bialkowski (1930s) - Braslaw Museum.jpg', 'Historische Tuchhalle (Handelsreihen) in Pastawy in den 1930er Jahren'),
		],
		'summary': 'Historische Fotopostkarten von Pastawy aus den 1930er Jahren ergänzt (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Pastovys',
		'anchor': '== Istorija ==',
		'files': [
			('Pastavy Market Square (Rynek w Postawach) photo-postcard by Waclaw Bialkowski (1930s) - Braslaw Museum.jpg', 'Pastovių turgaus aikštė XX a. 4-ajame dešimtmetyje (Wacławo Białkowskio atvirukas)'),
			('Pastavy Cloth Hall (Sukiennice w Postawach) photo-postcard by Waclaw Bialkowski (1930s) - Braslaw Museum.jpg', 'Pastovių prekybos eilės XX a. 4-ajame dešimtmetyje'),
		],
		'summary': 'Pridėti istoriniai XX a. 4-ojo dešimtmečio Pastovių atvirukai (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Пастаўскі павет (1926—1940)',
		'anchor': '== Гісторыя ==',
		'files': [('Pastavy County Administration (Starostwo Powiatowe w Postawach) photo-postcard by Waclaw Bialkowski (1930s) - Braslaw Museum.jpg', 'Будынак Павятовага староства ў Паставах у 1930-я гады (фотапаштоўка Вацлава Бялкоўскага)')],
		'summary': 'Дададзена фотапаштоўка будынка Пастаўскага павятовага староства 1930-х гг. (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Powiat postawski',
		'anchor': '== Historia ==',
		'files': [('Pastavy County Administration (Starostwo Powiatowe w Postawach) photo-postcard by Waclaw Bialkowski (1930s) - Braslaw Museum.jpg', 'Budynek Starostwa Powiatowego w Postawach w latach 30. XX wieku (fotopocztówka Wacława Białkowskiego)')],
		'summary': 'Dodano przedwojenną fotopocztówkę Starostwa Powiatowego w Postawach (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Pastovių apskritis (1926–1940)',
		'anchor': '== Istorija ==',
		'files': [('Pastavy County Administration (Starostwo Powiatowe w Postawach) photo-postcard by Waclaw Bialkowski (1930s) - Braslaw Museum.jpg', 'Pastovių apskrities seniūnijos pastatas XX a. 4-ajame dešimtmetyje')],
		'summary': 'Pridėtas istorinis Pastovių apskrities seniūnijos atvirukas (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Пастаўскі раён',
		'anchor': '== Гісторыя ==',
		'files': [('Pastavy County Administration (Starostwo Powiatowe w Postawach) photo-postcard by Waclaw Bialkowski (1930s) - Braslaw Museum.jpg', 'Будынак Пастаўскага павятовага староства ў 1930-я гады')],
		'summary': 'Дададзена гістарычная фотапаштоўка Пастаў 1930-х гадоў (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Пастаўскі раён',
		'anchor': '== Гісторыя ==',
		'files': [('Pastavy County Administration (Starostwo Powiatowe w Postawach) photo-postcard by Waclaw Bialkowski (1930s) - Braslaw Museum.jpg', 'Будынак Пастаўскага павятовага староства ў 1930-я гады')],
		'summary': 'Дададзена гістарычная фотапаштоўка Паставаў 1930-х гадоў (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Поставский район',
		'anchor': '== История ==',
		'files': [('Pastavy County Administration (Starostwo Powiatowe w Postawach) photo-postcard by Waclaw Bialkowski (1930s) - Braslaw Museum.jpg', 'Здание Поставского поветового староства в 1930-е годы (фотооткрытка Вацлава Бялковского)')],
		'summary': 'Добавлена историческая фотооткрытка Постав 1930-х годов (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Rejon postawski',
		'anchor': '== Geografia ==',
		'files': [('Pastavy Market Square (Rynek w Postawach) photo-postcard by Waclaw Bialkowski (1930s) - Braslaw Museum.jpg', 'Rynek w Postawach w latach 30. XX wieku (fotopocztówka Wacława Białkowskiego)')],
		'summary': 'Dodano historyczną fotopocztówkę rynku w Postawach z lat 30. XX wieku (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Поставський район',
		'anchor': '== Географія ==',
		'files': [('Pastavy Market Square (Rynek w Postawach) photo-postcard by Waclaw Bialkowski (1930s) - Braslaw Museum.jpg', 'Ринкова площа в Поставах у 1930-х роках')],
		'summary': 'Додано історичну фотолистівку Постав 1930-х років (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Pastavy district',
		'anchor': '== Notable residents ==',
		'files': [('Pastavy Market Square (Rynek w Postawach) photo-postcard by Waclaw Bialkowski (1930s) - Braslaw Museum.jpg', 'Market square in Pastavy during the 1930s (photo-postcard by Wacław Białkowski)')],
		'summary': 'Added 1930s photo-postcard of Pastavy Market Square (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Rajon Pastawy',
		'anchor': '== Geographie ==',
		'files': [('Pastavy Market Square (Rynek w Postawach) photo-postcard by Waclaw Bialkowski (1930s) - Braslaw Museum.jpg', 'Marktplatz in Pastawy in den 1930er Jahren')],
		'summary': 'Historische Fotopostkarte von Pastawy ergänzt (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Pastovių rajonas',
		'anchor': '== Geografija ==',
		'files': [('Pastavy Market Square (Rynek w Postawach) photo-postcard by Waclaw Bialkowski (1930s) - Braslaw Museum.jpg', 'Pastovių turgaus aikštė XX a. 4-ajame dešimtmetyje')],
		'summary': 'Pridėtas istorinis Pastovių turgaus aikštės atvirukas (dkmf.by)',
	},

	# --- 2. Polotsk Pre-1917 >=800px Postcards (9 articles) ---
	{
		'lang': 'be',
		'title': 'Спаса-Ефрасіннеўскі манастыр',
		'anchor': '== Гісторыя ==',
		'files': [('Polotsk Spaso-Yevfrosiniyevsky Monastery gate bell tower sepia postcard (pre-1917) - Polotsk Museum-Reserve.jpg', 'Брама-званіца Спаса-Ефрасіннеўскага манастыра на паштоўцы пачатку XX стагоддзя (Полацкі музей-запаведнік)')],
		'summary': 'Дададзена дарэвалюцыйная паштоўка Спаса-Ефрасіннеўскага манастыра (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Полацкі Спаса-Эўфрасіньнеўскі манастыр',
		'anchor': '== Гісторыя ==',
		'files': [('Polotsk Spaso-Yevfrosiniyevsky Monastery gate bell tower sepia postcard (pre-1917) - Polotsk Museum-Reserve.jpg', 'Брама-званіца Спаса-Эўфрасіньнеўскага манастыра на паштоўцы пачатку XX стагодзьдзя')],
		'summary': 'Дададзена гістарычная паштоўка манастыра пачатку XX ст. (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Спасо-Евфросиниевский монастырь',
		'anchor': '== История ==',
		'files': [('Polotsk Spaso-Yevfrosiniyevsky Monastery gate bell tower sepia postcard (pre-1917) - Polotsk Museum-Reserve.jpg', 'Ворота-колокольня Спасо-Евфросиниевского монастыря на дореволюционной открытке (Полоцкий музей-заповедник)')],
		'summary': 'Добавлена дореволюционная открытка Спасо-Евфросиниевского монастыря (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Спасо-Єфросиніївський монастир',
		'anchor': '== Історія ==',
		'files': [('Polotsk Spaso-Yevfrosiniyevsky Monastery gate bell tower sepia postcard (pre-1917) - Polotsk Museum-Reserve.jpg', 'Брама-дзвіниця Спасо-Єфросиніївського монастиря на листівці початку XX століття')],
		'summary': 'Додано історичну листівку монастиря початку XX ст. (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Богаяўленскі сабор (Полацк)',
		'anchor': '== Гісторыя ==',
		'files': [('Polotsk aerial panorama looking east Livshits edition postcard (pre-1917) - Polotsk Museum-Reserve.jpg', 'Панарама ўсходняй часткі Полацка з Богаяўленскім саборам справа на паштоўцы пачатку XX ст. (выданне М. Ліўшыца)')],
		'summary': 'Дададзена панарамная паштоўка Полацка з Богаяўленскім саборам (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Сабор Божага Яўленьня (Полацак)',
		'anchor': '== Гісторыя ==',
		'files': [('Polotsk aerial panorama looking east Livshits edition postcard (pre-1917) - Polotsk Museum-Reserve.jpg', 'Панарама Полацку з Саборам Божага Яўленьня справа на паштоўцы пачатку XX ст.')],
		'summary': 'Дададзена гістарычная панарамная паштоўка Полацку (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Богоявленский собор (Полоцк)',
		'anchor': '== История ==',
		'files': [('Polotsk aerial panorama looking east Livshits edition postcard (pre-1917) - Polotsk Museum-Reserve.jpg', 'Панорама восточной части Полоцка с Богоявленским собором справа на дореволюционной открытке М. Лившица')],
		'summary': 'Добавлена дореволюционная панорамная открытка с Богоявленским собором (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Помнік героям Айчыннай вайны 1812 года (Полацк)',
		'anchor': '== Гісторыя стварэння ==',
		'files': [('Polotsk 1812 Monument and St. Nicholas Cathedral street postcard (pre-1917) - Polotsk Museum-Reserve.jpg', 'Помнік героям Айчыннай вайны 1812 года на фоне Мікалаеўскага сабора на паштоўцы пачатку XX ст.')],
		'summary': 'Дададзена гістарычная паштоўка помніка 1812 года ў Полацку (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Памятник героям Отечественной войны 1812 года (Полоцк)',
		'anchor': '== История создания ==',
		'files': [('Polotsk 1812 Monument and St. Nicholas Cathedral street postcard (pre-1917) - Polotsk Museum-Reserve.jpg', 'Памятник героям Отечественной войны 1812 года на фоне Николаевского собора на дореволюционной открытке')],
		'summary': 'Добавлена дореволюционная открытка памятника 1812 года в Полоцке (dkmf.by)',
	},

	# --- 3. 1 September 1939 Polish Army 9th District Hospital Power of Attorney (1500x1081) ---
	{
		'lang': 'pl',
		'title': '9 Szpital Okręgowy',
		'anchor': '== Historia szpitala ==',
		'files': [('Polish Army 9th District Hospital power of attorney Brzesc nad Bugiem 1 September 1939 for Pinsk - Baranavichy Museum.jpg', 'Upoważnienie mobilizacyjne Kadry Zapasowej 9 Szpitala Okręgowego wystawione w Brześciu nad Bugiem 1 września 1939 r. dla mjr. lek. dr. Andrzeja Wężyka na inspekcję pomieszczeń w Pińsku (Muzeum w Baranowiczach)')],
		'summary': 'Dodano oryginalne upoważnienie mobilizacyjne 9 Szpitala Okręgowego z 1 września 1939 r. (dkmf.by)',
	},

	# --- 4. 1944 Czechoslovak Republic 5 Korun Liberation Note (955x480) ---
	{
		'lang': 'en',
		'title': 'Czechoslovak koruna',
		'anchor': '==<span class="anchor" id="CSJ"></span>Second koruna==',
		'files': [('Czechoslovak Republic 5 korun 1944 liberation banknote reverse - Klichau Museum.jpg', 'Reverse of a 1944 Czechoslovak Republic 5 korun liberation voucher printed in the USSR for liberated Czechoslovakia (Klichaŭ Museum)')],
		'summary': 'Added 1944 Czechoslovak liberation 5 korun note reverse (dkmf.by)',
	},

	# --- 5. High-Res Official State Award Certificates (>=840px, 16 articles) ---
	{
		'lang': 'be',
		'title': 'Ордэн Францыска Скарыны',
		'anchor': '== Апісанне ==',
		'files': [('Republic of Belarus Order of Francysk Skaryna certificate cover (2008) - Minsk Regional Museum.jpg', 'Вокладка пасведчання да ордэна Францыска Скарыны ўзору 2008 года (Мінскі абласны краязнаўчы музей)')],
		'summary': 'Дададзена вокладка пасведчання да ордэна Францыска Скарыны (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Ордэн Францішка Скарыны',
		'anchor': '== Апісаньне ==',
		'files': [('Republic of Belarus Order of Francysk Skaryna certificate cover (2008) - Minsk Regional Museum.jpg', 'Вокладка пасьведчаньня да ордэна Францішка Скарыны (2008, Менскі абласны краязнаўчы музэй)')],
		'summary': 'Дададзена вокладка пасьведчаньня да ордэна Францішка Скарыны (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Орден Франциска Скорины',
		'anchor': '== Описание ==',
		'files': [('Republic of Belarus Order of Francysk Skaryna certificate cover (2008) - Minsk Regional Museum.jpg', 'Обложка удостоверения к ордену Франциска Скорины (2008, Минский областной краеведческий музей)')],
		'summary': 'Добавлена обложка удостоверения к ордену Франциска Скорины (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Order Franciszka Skaryny',
		'anchor': '== Historia ==',
		'files': [('Republic of Belarus Order of Francysk Skaryna certificate cover (2008) - Minsk Regional Museum.jpg', 'Okładka legitymacji Orderu Franciszka Skaryny z 2008 r. (Mińskie Obwodowe Muzeum Krajoznawcze)')],
		'summary': 'Dodano okładkę legitymacji Orderu Franciszka Skaryny (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Орден Франциска Скорини',
		'anchor': '== Опис ордена ==',
		'files': [('Republic of Belarus Order of Francysk Skaryna certificate cover (2008) - Minsk Regional Museum.jpg', 'Обкладинка посвідчення до ордена Франциска Скорини (2008)')],
		'summary': 'Додано обкладинку посвідчення до ордена Франциска Скорини (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Order of Francysk Skaryna',
		'anchor': '==Description==',
		'files': [('Republic of Belarus Order of Francysk Skaryna certificate cover (2008) - Minsk Regional Museum.jpg', 'Official certificate cover for the Order of Francysk Skaryna (2008, Minsk Regional Museum of Local Lore)')],
		'summary': 'Added 2008 Order of Francysk Skaryna official certificate cover (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Орден Трудового Красного Знамени',
		'anchor': '== История ==',
		'files': [('USSR Order of the Red Banner of Labour Order Book cover I No. 453119 (1976) - Minsk Regional Museum.jpg', 'Обложка орденской книжки к ордену Трудового Красного Знамени (1976, Минский областной краеведческий музей)')],
		'summary': 'Добавлена обложка орденской книжки 1976 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Order Czerwonego Sztandaru Pracy',
		'anchor': '== Statut orderu ==',
		'files': [('USSR Order of the Red Banner of Labour Order Book cover I No. 453119 (1976) - Minsk Regional Museum.jpg', 'Okładka książeczki orderowej Orderu Czerwonego Sztandaru Pracy z 1976 r.')],
		'summary': 'Dodano okładkę książeczki orderowej z 1976 r. (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Orden des Roten Banners der Arbeit',
		'anchor': '== Geschichte ==',
		'files': [('USSR Order of the Red Banner of Labour Order Book cover I No. 453119 (1976) - Minsk Regional Museum.jpg', 'Einband eines Ordensbuchs zum Orden des Roten Banners der Arbeit (1976)')],
		'summary': 'Ordensbuch-Einband von 1976 ergänzt (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Darbo raudonosios vėliavos ordinas',
		'anchor': '== Ordino aprašymas ==',
		'files': [('USSR Order of the Red Banner of Labour Order Book cover I No. 453119 (1976) - Minsk Regional Museum.jpg', 'Darbo raudonosios vėliavos ordino knygelės viršelis (1976 m.)')],
		'summary': 'Pridėtas 1976 m. ordino knygelės viršelis (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Medal „Za zdobycie Berlina”',
		'anchor': '== Zasady nadawania ==',
		'files': [('USSR Medal For the Capture of Berlin official certificate cover A No. 194369 (1945) - Lyuban Museum.jpg', 'Okładka legitymacji Medalu „Za zdobycie Berlina” z 1945 r. (Muzeum w Lubaniu)')],
		'summary': 'Dodano okładkę legitymacji medalu z 1945 r. (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Медаль «За взяття Берліна»',
		'anchor': '== Опис ==',
		'files': [('USSR Medal For the Capture of Berlin official certificate cover A No. 194369 (1945) - Lyuban Museum.jpg', 'Обкладинка посвідчення до медалі «За взяття Берліна» 1945 року')],
		'summary': 'Додано обкладинку посвідчення до медалі 1945 року (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Medal „Za zdobycie Królewca”',
		'anchor': '== Opis odznaki ==',
		'files': [('USSR Medal For the Capture of Konigsberg official certificate cover A No. 071784 (1945) - Lyuban Museum.jpg', 'Okładka legitymacji Medalu „Za zdobycie Królewca” z 1945 r.')],
		'summary': 'Dodano okładkę legitymacji medalu z 1945 r. (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Медаль «За взяття Кенігсберга»',
		'anchor': '== Опис ==',
		'files': [('USSR Medal For the Capture of Konigsberg official certificate cover A No. 071784 (1945) - Lyuban Museum.jpg', 'Обкладинка посвідчення до медалі «За взяття Кенігсберга» 1945 року')],
		'summary': 'Додано обкладинку посвідчення до медалі 1945 року (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Медаль «Ветэран працы»',
		'anchor': '== Апісанне медаля ==',
		'files': [('USSR Medal Veteran of Labour official red certificate cover (1979) - Lyuban Museum.jpg', 'Вокладка пасведчання да медаля «Ветэран працы» 1979 года (Любанскі музей народнай славы)')],
		'summary': 'Дададзена вокладка пасведчання да медаля «Ветэран працы» (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Медаль «Ветеран праці»',
		'anchor': '== Опис ==',
		'files': [('USSR Medal Veteran of Labour official red certificate cover (1979) - Lyuban Museum.jpg', 'Обкладинка посвідчення до медалі «Ветеран праці» 1979 року')],
		'summary': 'Додано обкладинку посвідчення до медалі «Ветеран праці» (dkmf.by)',
	},

	# --- 6. Existing 2K-3.3K High-Resolution Commons Files Surfaced by commons_dedup.py (4 articles) ---
	{
		'lang': 'be',
		'title': 'Здраўнёва',
		'anchor': '== Гісторыя ==',
		'files': [('Ilya Repin Moonlit night Zdravnyovo.jpg', 'Ілья Рэпін. «Месячная ноч. Здраўнёва» (1896, Нацыянальны мастацкі музей Рэспублікі Беларусь)')],
		'summary': 'Дададзена карціна Ільі Рэпіна «Месячная ноч. Здраўнёва» (1896) са збору НММ РБ',
	},
	{
		'lang': 'ru',
		'title': 'Здравнёво (музей-усадьба)',
		'anchor': '== История усадьбы ==',
		'files': [('Ilya Repin Moonlit night Zdravnyovo.jpg', 'И. Е. Репин. «Лунная ночь. Здравнёво» (1896, Национальный художественный музей Республики Беларусь)')],
		'summary': 'Добавлена картина И. Е. Репина «Лунная ночь. Здравнёво» (1896)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Юдэль Пэн',
		'anchor': '== Жыцьцяпіс ==',
		'files': [('Yudel Pen, Old Tailor, early 1910s.jpg', 'Юдэль Пэн. «Стары кравец» (пачатак 1910-х, Нацыянальны мастацкі музэй Рэспублікі Беларусь)')],
		'summary': 'Дададзена карціна Юдэля Пэна «Стары кравец» са збору НММ РБ',
	},
	{
		'lang': 'de',
		'title': 'Jehuda Pen',
		'anchor': '== Leben und Werk ==',
		'files': [('Yudel Pen, Old Tailor, early 1910s.jpg', 'Jehuda Pen: „Alter Schneider“ (frühe 1910er Jahre, Nationales Kunstmuseum der Republik Belarus)')],
		'summary': 'Gemälde „Alter Schneider“ von Jehuda Pen ergänzt',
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
	'''Dry-run resolution & anchor checks or execute live Wikipedia Wave 12 edits.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	all_files = [fn for edit in EDITS for fn, _ in edit['files']]
	dims = _verify_commons_resolutions(commons_site, all_files)
	print(f'Verified {len(dims)} unique Commons files (all >= {MIN_LONG_EDGE_PX}px long edge).', flush=True)

	receipts_path = Path('wikipedia_wave12_receipts.json')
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
			print(f'[{pos}/{total}] DRY-RUN OK: {lang}:{title} | {res_str} | add={len(to_add)}', flush=True)
			continue

		if not to_add:
			print(f'[{pos}/{total}] ALREADY PRESENT: {lang}:{title}', flush=True)
			receipts.append({'lang': lang, 'title': title, 'status': 'already_present', 'files': [fn for fn, _ in edit['files']]})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			continue

		block = '\n'.join(_format_thumb(lang, fn, cap) for fn, cap in to_add)
		page.text = text.replace(anchor, f'{anchor}\n{block}', 1)
		page.save(summary=edit['summary'], minor=False)
		receipts.append({'lang': lang, 'title': title, 'status': 'updated', 'files': [fn for fn, _ in to_add]})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{pos}/{total}] UPDATED: {lang}:{title}', flush=True)
		time.sleep(0.5)

	mode = 'DRY-RUN' if dry_run else 'LIVE'
	print(f'WIKIPEDIA WAVE 12 {mode} COMPLETE: {total}/{total}', flush=True)


if __name__ == '__main__':
	main()
