'''Embed high-resolution (>=800px) Batches 61-64 and dedup-surfaced Commons artifacts across 8 Wikipedia languages (Wave 13).

Strict quality gates enforced in code:
1. Every embedded file is verified live on Commons to exist AND have `max(width, height) >= 800` px.
2. Every embed uses universal `|thumb|` markup (never Latin `|mini|` on Cyrillic wikis).
3. Targets 51 low-image-count articles across `be`, `be-tarask`, `ru`, `pl`, `uk`, `en`, `de`, and `lt`,
   including articles illustrated with the existing 768x1080 px 1933 Yearbook cover of the Belarusian
   Scientific Society surfaced by `commons_dedup.py`.

Supports `--dry-run` (checks live Commons dimensions + page anchors) and incremental receipts in
`wikipedia_wave13_receipts.json`.
'''

import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR


MIN_LONG_EDGE_PX = 800

ZNACHOR_FILE = 'Tadeusz Dolega-Mostowicz — Znachor Vol. 1 portrait and title page Poznan (1938) - Hlybokaje Museum.jpg'
KLETSK_GYM_FILE = 'Kletsk Belarusian Gymnasium students and teachers in Staryna forest (17 October 1930) - Kletsk Museum.jpg'
HADAVIK_BNT_FILE = 'Hadavik Belaruskaha Navukovaha tavarystva -ŭ Vilni- (1933) -libglebka-5-2-8-.jpg'
KRASNAJE_BOOKLET_FILE = 'Pan Jezus Jagiellonski czyli Krasnosielski w Krasnem Siole czyli Plebanji booklet Wilno (1939) - Minsk Regional Museum.jpg'
HLYBOKAJE_BULHAK_FILE = 'Hlybokaje Cathedral of the Nativity of the Blessed Virgin Mary reflected in lake postcard by Jan Bulhak (1930s) - Hrodna Museum of History of Religion.jpg'
ORZESZKOWA_STUDY_FILE = 'Eliza Orzeszkowa in her Hrodna study (early 1900s, 1929 print) - Hrodna Historical Museum.jpg'
KALOZHA_APSES_FILE = 'Hrodna Kalozha Church east apses framed by trees (1930s) - Hrodna Historical Museum.jpg'
BSHPD_CERT_FILE = 'Belarusian Headquarters of the Partisan Movement service certificate for A. V. Kunickin (1944) - Krupki Museum.jpg'
MEDAL_50_AF_FILE = 'USSR Medal 50 Years of Armed Forces certificate cover of S. P. Machunou (1968) - Liuban Museum.jpg'
BELARUS_ORNAMENT_FILE = 'Uzory bielaruskich pajasou traditional Belarusian woven belt postcard (Wilno, 1920-1939) - National Historical Museum of Belarus.jpg'

EDITS: list[dict[str, Any]] = [
	# --- 1. 1938 Tadeusz Dołęga-Mostowicz "Znachor" Vol. 1 spread (1604x1226 px, 10 articles) ---
	{
		'lang': 'ru',
		'title': 'Знахарь (роман)',
		'anchor': '== Издания ==',
		'files': [(ZNACHOR_FILE, 'Фронтиспис с портретом автора и титульный лист 1-го тома романа «Знахарь» (Познань, 1938, Глубокский историко-этнографический музей)')],
		'summary': 'Добавлен разворот познанского издания романа «Знахарь» 1938 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Znachor (powieść)',
		'anchor': '== Treść ==',
		'files': [(ZNACHOR_FILE, 'Frontyspis z portretem autora i strona tytułowa tomu I powieści „Znachor” (Poznań, 1938)')],
		'summary': 'Dodano rozkładówkę poznańskiego wydania powieści „Znachor” z 1938 r. (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Знахар (роман)',
		'anchor': '== Сюжет ==',
		'files': [(ZNACHOR_FILE, 'Фронтиспіс із портретом автора та титульна сторінка першого тому роману «Знахар» (Познань, 1938)')],
		'summary': 'Додано розворот познанського видання роману «Знахар» 1938 року (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Znachor (novel)',
		'anchor': '==Adaptations==',
		'position': 'before',
		'files': [(ZNACHOR_FILE, 'Frontispiece portrait with facsimile signature and title page of Volume I of \'\'Znachor\'\' (Poznań, 1938)')],
		'summary': 'Added 1938 Poznań edition frontispiece and title page of Znachor (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Тадэвуш Далэнга-Мастовіч',
		'anchor': '== Творчасць ==',
		'files': [(ZNACHOR_FILE, 'Партрэт аўтара і тытульны ліст 1-га тома рамана «Знахар» (Познань, 1938, Глыбоцкі гісторыка-этнаграфічны музей)')],
		'summary': 'Дададзены тытульны разварот выдання рамана «Знахар» 1938 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Тадэвуш Далэнга-Мастовіч',
		'anchor': '== Творчасьць ==',
		'files': [(ZNACHOR_FILE, 'Партрэт аўтара і тытульны аркуш 1-га тома раману «Знахар» (Познань, 1938)')],
		'summary': 'Дададзены тытульны разварот выданьня раману «Знахар» 1938 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Доленга-Мостович, Тадеуш',
		'anchor': '== Творчество ==',
		'files': [(ZNACHOR_FILE, 'Портрет автора и титульный лист познанского издания романа «Знахарь» (1938)')],
		'summary': 'Добавлен титульный разворот издания романа «Знахарь» 1938 года (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Тадеуш Доленга-Мостович',
		'anchor': '== Творчість ==',
		'files': [(ZNACHOR_FILE, 'Портрет автора і титульна сторінка першого тому роману «Знахар» (Познань, 1938)')],
		'summary': 'Додано титульний розворот видання роману «Знахар» 1938 року (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Tadeusz Dołęga-Mostowicz',
		'anchor': '==Novels==',
		'files': [(ZNACHOR_FILE, 'Portrait frontispiece and title page of the 1938 Poznań edition of \'\'Znachor\'\' (Hlybokaje Historical and Ethnographic Museum)')],
		'summary': 'Added 1938 edition spread of Znachor with author portrait (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Tadeusz Dołęga-Mostowicz',
		'anchor': '== Werke ==',
		'files': [(ZNACHOR_FILE, 'Porträtfrontispiz und Titelseite der Posener Ausgabe von „Znachor“ (1938)')],
		'summary': 'Titelseite und Autorenporträt der Ausgabe von „Znachor“ (1938) ergänzt (dkmf.by)',
	},

	# --- 2. 17 Oct 1930 Kletsk Belarusian Gymnasium group photograph (1916x1260 px, 3 articles) ---
	{
		'lang': 'be',
		'title': 'Клецкая беларуская гімназія',
		'anchor': '== Гісторыя ==',
		'files': [(KLETSK_GYM_FILE, 'Навучэнцы Клецкай беларускай гімназіі разам з выкладчыкамі ў лесе Старына (17 кастрычніка 1930 года, Музей гісторыі Клеччыны)')],
		'summary': 'Дададзены гістарычны фотаздымак Клецкай беларускай гімназіі 1930 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Беларуская гімназія ў Клецку',
		'anchor': '== Гісторыя ==',
		'files': [(KLETSK_GYM_FILE, 'Навучэнцы Клецкай беларускай гімназіі разам з выкладчыкамі ў лесе Старына (17 кастрычніка 1930 году)')],
		'summary': 'Дададзены гістарычны фотаздымак Клецкай беларускай гімназіі 1930 году (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Gimnazjum Białoruskie w Klecku',
		'anchor': '== Historia ==',
		'files': [(KLETSK_GYM_FILE, 'Uczniowie i nauczyciele Gimnazjum Białoruskiego w Klecku w lesie Staryna (17 października 1930)')],
		'summary': 'Dodano archiwalną fotografię uczniów i nauczycieli Gimnazjum Białoruskiego w Klecku z 1930 r. (dkmf.by)',
	},

	# --- 3. 1933 Yearbook of the Belarusian Scientific Society in Vilnius (768x1080 px dedup-surfaced, 3 articles) ---
	{
		'lang': 'be',
		'title': 'Беларускае навуковае таварыства (1918)',
		'anchor': '== Літаратура ==',
		'position': 'before',
		'files': [(HADAVIK_BNT_FILE, 'Вокладка першай кніжкі «Гадавіка Беларускага навуковага таварыства ў Вільні» (1933)')],
		'summary': 'Дададзена вокладка «Гадавіка Беларускага навуковага таварыства ў Вільні» (1933)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Беларускае навуковае таварыства (1918)',
		'anchor': '== Крыніцы ==',
		'position': 'before',
		'files': [(HADAVIK_BNT_FILE, 'Вокладка першай кніжкі «Гадавіка Беларускага навуковага таварыства ў Вільні» (1933)')],
		'summary': 'Дададзена вокладка «Гадавіка Беларускага навуковага таварыства ў Вільні» (1933)',
	},
	{
		'lang': 'uk',
		'title': 'Білоруське Наукове Товариство (БНТ)',
		'anchor': '== Історія ==',
		'files': [(HADAVIK_BNT_FILE, 'Обкладинка першого випуску «Щорічника Білоруського наукового товариства у Вільні» (1933)')],
		'summary': 'Додано обкладинку щорічника Білоруського наукового товариства (1933)',
	},

	# --- 4. 1939 Wilno booklet "Pan Jezus Jagielloński czyli Krasnosielski" (1500x1156 px, 6 articles) ---
	{
		'lang': 'be',
		'title': 'Краснае (Маладзечанскі раён)',
		'anchor': '== Гісторыя ==',
		'files': [(KRASNAJE_BOOKLET_FILE, 'Віленскі буклет 1939 года пра цудадзейны крыж XV стагоддзя ў Красным Сяле (Плябані)')],
		'summary': 'Дададзены віленскі буклет 1939 года пра краснасельскі крыж (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Краснае',
		'anchor': '== Гісторыя ==',
		'files': [(KRASNAJE_BOOKLET_FILE, 'Віленскі буклет 1939 году пра крыж XV стагодзьдзя ў Красным Сяле (Плябані)')],
		'summary': 'Дададзены віленскі буклет 1939 году пра краснасельскі крыж (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Красное (Молодечненский район)',
		'anchor': '== История ==',
		'files': [(KRASNAJE_BOOKLET_FILE, 'Виленский буклет 1939 года о распятии XV века в Красном Селе (Плебани)')],
		'summary': 'Добавлен виленский буклет 1939 года о красновском распятии XV века (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Kraśne',
		'anchor': '== Historia ==',
		'files': [(KRASNAJE_BOOKLET_FILE, 'Wileński druczek z 1939 r. poświęcony XV-wiecznemu krucyfiksowi „Pan Jezus Jagielloński czyli Krasnosielski” w Krasnem Siole (Plebanii)')],
		'summary': 'Dodano wileński druk z 1939 r. o krucyfiksie krasnosielskim (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Красне (Молодечненський район)',
		'anchor': '== Джерела ==',
		'position': 'before',
		'files': [(KRASNAJE_BOOKLET_FILE, 'Віленський буклет 1939 року про розп’яття XV століття в Красному Селі (Плебані)')],
		'summary': 'Додано віленський буклет 1939 року про красненське розп’яття (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Raudonoji (Maladečina)',
		'anchor': '== Istorija ==',
		'files': [(KRASNAJE_BOOKLET_FILE, '1939 m. Vilniaus brošiūra apie XV a. nukryžiuotąjį Krasnajėje (Plebanijoje)')],
		'summary': 'Pridėta 1939 m. Vilniaus brošiūra apie Krasnajės parapijos kryžių (dkmf.by)',
	},

	# --- 5. Jan Bułhak Hlybokaje Cathedral reflected in lake postcard (640x932 px, 11 articles) ---
	{
		'lang': 'be',
		'title': 'Свята-Раства-Багародзіцкая царква (Глыбокае)',
		'anchor': '== Гісторыя ==',
		'files': [(HLYBOKAJE_BULHAK_FILE, 'Паштоўка Яна Булгака «Carkva ŭ Hłybokim» (1930-я гады, Гродзенскі музей гісторыі рэлігіі)')],
		'summary': 'Дададзена міжваенная паштоўка Яна Булгака з відам сабора ў Глыбокім (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Касьцёл Унебаўзяцьця Найсьвяцейшай Панны Марыі і кляштар кармэлітаў (Глыбокае)',
		'anchor': '== Гісторыя ==',
		'files': [(HLYBOKAJE_BULHAK_FILE, 'Паштоўка Яна Булгака «Carkva ŭ Hłybokim» (1930-я гады)')],
		'summary': 'Дададзена паштоўка Яна Булгака 1930-х гадоў (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Собор Рождества Пресвятой Богородицы (Глубокое)',
		'anchor': '== История ==',
		'files': [(HLYBOKAJE_BULHAK_FILE, 'Открытка Яна Булгака «Carkva ŭ Hłybokim» (1930-е годы, Гродненский музей истории религии)')],
		'summary': 'Добавлена межвоенная фотооткрытка Яна Булгака с видом собора в Глубоком (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Sobór Narodzenia Bogurodzicy w Głębokiem',
		'anchor': '== Historia ==',
		'files': [(HLYBOKAJE_BULHAK_FILE, 'Pocztówka Jana Bułhaka „Carkva ŭ Hłybokim” z lat 30. XX wieku (Muzeum Historii Religii w Grodnie)')],
		'summary': 'Dodano przedwojenną pocztówkę Jana Bułhaka z widokiem świątyni w Głębokiem (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Собор Різдва Пресвятої Богородиці (Глибоке)',
		'anchor': '== Історія ==',
		'files': [(HLYBOKAJE_BULHAK_FILE, 'Листівка Яна Булгака «Carkva ŭ Hłybokim» (1930-ті роки)')],
		'summary': 'Додано міжвоєнну фотолистівку Яна Булгака з видом собору в Глибокому (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Cathedral of the Nativity of the Virgin, Hlybokaye',
		'anchor': '== History ==',
		'files': [(HLYBOKAJE_BULHAK_FILE, '1930s photo-postcard of the cathedral reflected in the lake by Jan Bułhak (Hrodna State Museum of the History of Religion)')],
		'summary': 'Added 1930s Jan Bułhak photo-postcard of the cathedral (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Hlybokaje',
		'anchor': '== Geschichte ==',
		'files': [(HLYBOKAJE_BULHAK_FILE, 'Kathedrale der Geburt der Jungfrau Maria in Hlybokaje auf einer Fotopostkarte von Jan Bułhak (1930er Jahre)')],
		'summary': 'Historische Fotopostkarte von Jan Bułhak (1930er Jahre) ergänzt (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Булгак, Ян',
		'anchor': '== Творчество ==',
		'files': [(HLYBOKAJE_BULHAK_FILE, 'Ян Булгак. Открытка «Carkva ŭ Hłybokim» (собор Рождества Богородицы в Глубоком, 1930-е годы)')],
		'summary': 'Добавлена фотооткрытка Яна Булгака 1930-х годов (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Ян Булгак',
		'anchor': '== Творчість ==',
		'files': [(HLYBOKAJE_BULHAK_FILE, 'Ян Булгак. Фотолистівка «Carkva ŭ Hłybokim» (собор у Глибокому, 1930-ті роки)')],
		'summary': 'Додано фотолистівку Яна Булгака 1930-х років (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Ян Булгак',
		'anchor': '== Творчы ўнёсак ==',
		'files': [(HLYBOKAJE_BULHAK_FILE, 'Ян Булгак. Паштоўка «Carkva ŭ Hłybokim» (1930-я гады)')],
		'summary': 'Дададзена фотапаштоўка Яна Булгака 1930-х гадоў (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Jan Bułhak',
		'anchor': '== Vilniaus kraštas nuotraukose ==',
		'files': [(HLYBOKAJE_BULHAK_FILE, 'Jano Bułhako 4-ojo dešimtmečio atvirukas su Gluboko bažnyčios atspindžiu ežere')],
		'summary': 'Pridėtas Jano Bułhako 4-ojo dešimtmečio atvirukas (dkmf.by)',
	},

	# --- 6. Eliza Orzeszkowa in her Hrodna study (960x685 px, 7 articles) ---
	{
		'lang': 'be',
		'title': 'Дом-музей Элізы Ажэшка',
		'anchor': '== Спасылкі ==',
		'position': 'before',
		'files': [(ORZESZKOWA_STUDY_FILE, 'Эліза Ажэшка ў сваім рабочым кабінеце ў Гродне (пачатак XX стагоддзя, Гродзенскі гісторыка-археалагічны музей)')],
		'summary': 'Дададзены гістарычны фотаздымак Элізы Ажэшкі ў гродзенскім кабінеце (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Дом-музэй Элізы Ажэшкі',
		'anchor': '== Вонкавыя спасылкі ==',
		'position': 'before',
		'files': [(ORZESZKOWA_STUDY_FILE, 'Эліза Ажэшка ў сваім працоўным кабінэце ў Горадні (пачатак XX стагодзьдзя)')],
		'summary': 'Дададзены гістарычны фотаздымак Элізы Ажэшкі ў кабінэце (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Дом-музей Элизы Ожешко',
		'anchor': '== История ==',
		'files': [(ORZESZKOWA_STUDY_FILE, 'Элиза Ожешко в своём гродненском кабинете (начало XX века, Гродненский историко-археологический музей)')],
		'summary': 'Добавлена историческая фотография Элизы Ожешко в гродненском кабинете (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Muzeum Elizy Orzeszkowej w Grodnie',
		'anchor': '== Historia ==',
		'files': [(ORZESZKOWA_STUDY_FILE, 'Eliza Orzeszkowa w swoim grodzieńskim gabinecie (początek XX wieku)')],
		'summary': 'Dodano archiwalną fotografię Elizy Orzeszkowej w jej grodzieńskim gabinecie (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Еліза Ожешко',
		'anchor': '== Біографія ==',
		'files': [(ORZESZKOWA_STUDY_FILE, 'Еліза Ожешко у своєму робочому кабінеті в Гродні (початок XX століття)')],
		'summary': 'Додано архівну фотографію Елізи Ожешко у гродненському кабінеті (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Эліза Ажэшка',
		'anchor': '== Літаратурная дзейнасьць ==',
		'files': [(ORZESZKOWA_STUDY_FILE, 'Эліза Ажэшка ў працоўным кабінэце ў Горадні (пачатак XX стагодзьдзя)')],
		'summary': 'Дададзены гістарычны фотаздымак Элізы Ажэшкі ў кабінэце (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Elzė Ožeškienė',
		'anchor': '== Biografija ==',
		'files': [(ORZESZKOWA_STUDY_FILE, 'Elzė Ožeškienė savo darbo kabinete Gardine (XX a. pradžia)')],
		'summary': 'Pridėta istorinė Elzės Ožeškienės nuotrauka jos kabinete Gardine (dkmf.by)',
	},

	# --- 7. Kalozha Church east apses framed by trees (640x882 px, 4 articles) ---
	{
		'lang': 'be-tarask',
		'title': 'Царква Сьвятых Барыса і Глеба (Горадня)',
		'anchor': '== Архітэктура ==',
		'files': [(KALOZHA_APSES_FILE, 'Усходнія апсыды Калоскай царквы ў 1930-я гады (Гарадзенскі гісторыка-археалягічны музэй)')],
		'summary': 'Дададзены міжваенны фотаздымак усходніх апсыдаў Калоскай царквы (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Cerkiew Świętych Borysa i Gleba w Grodnie',
		'anchor': '== Architektura ==',
		'files': [(KALOZHA_APSES_FILE, 'Wschodnie absydy cerkwi na Kołoży w latach 30. XX wieku (Muzeum Historyczno-Archeologiczne w Grodnie)')],
		'summary': 'Dodano przedwojenną fotografię absyd cerkwi na Kołoży (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Kalozha Church',
		'anchor': '==Architecture==',
		'files': [(KALOZHA_APSES_FILE, '1930s view of the 12th-century east apses of Kalozha Church (Hrodna State Historical and Archaeological Museum)')],
		'summary': 'Added 1930s photograph of Kalozha Church east apses (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Kirche der Heiligen Boris und Gleb (Hrodna)',
		'anchor': '== Architektur ==',
		'files': [(KALOZHA_APSES_FILE, 'Ostapsiden der Kaloscha-Kirche in den 1930er Jahren (Historisch-Archäologisches Museum Hrodna)')],
		'summary': 'Historische Aufnahme der Ostapsiden aus den 1930er Jahren ergänzt (dkmf.by)',
	},

	# --- 8. 1944 Belarusian Headquarters of the Partisan Movement certificate (800x573 px, 2 articles) ---
	{
		'lang': 'be',
		'title': 'Беларускі штаб партызанскага руху',
		'anchor': '== Дзейнасць ==',
		'files': [(BSHPD_CERT_FILE, 'Даведка Беларускага штаба партызанскага руху 1944 года (Крупскі гісторыка-краязнаўчы музей)')],
		'summary': 'Дададзена арыгінальная даведка БШПР 1944 года (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Белорусский штаб партизанского движения',
		'anchor': '== Деятельность ==',
		'files': [(BSHPD_CERT_FILE, 'Справка Белорусского штаба партизанского движения 1944 года (Крупский историко-краеведческий музей)')],
		'summary': 'Добавлена оригинальная справка БШПД 1944 года (dkmf.by)',
	},

	# --- 9. 1968 Jubilee Medal "50 Years of the Armed Forces of the USSR" cover (622x829 px, 4 articles) ---
	{
		'lang': 'be',
		'title': 'Юбілейны медаль «50 гадоў Узброеных Сіл СССР»',
		'anchor': '== Апісанне медалю ==',
		'files': [(MEDAL_50_AF_FILE, 'Вокладка пасведчання да юбілейнага медаля «50 гадоў Узброеных Сіл СССР» 1968 года (Любанскі музей народнай славы)')],
		'summary': 'Дададзена вокладка пасведчання да медаля 1968 года (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Юбилейная медаль «50 лет Вооружённых Сил СССР»',
		'anchor': '== Описание медали ==',
		'files': [(MEDAL_50_AF_FILE, 'Обложка удостоверения к юбилейной медали «50 лет Вооружённых Сил СССР» 1968 года (Любанский музей народной славы)')],
		'summary': 'Добавлена обложка удостоверения к медали 1968 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Medal jubileuszowy „50 lat Sił Zbrojnych ZSRR”',
		'anchor': '== Opis odznaki ==',
		'files': [(MEDAL_50_AF_FILE, 'Okładka legitymacji Medalu jubileuszowego „50 lat Sił Zbrojnych ZSRR” z 1968 r.')],
		'summary': 'Dodano okładkę legitymacji medalu z 1968 r. (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Medaille „50 Jahre Streitkräfte der UdSSR“',
		'anchor': '== Literatur ==',
		'position': 'before',
		'files': [(MEDAL_50_AF_FILE, 'Umschlag einer Verleihungsurkunde zur Medaille „50 Jahre Streitkräfte der UdSSR“ (1968)')],
		'summary': 'Urkundenumschlag von 1968 ergänzt (dkmf.by)',
	},

	# --- 10. Interwar Wilno Belarusian woven sash ornament postcard (960x653 px, 1 article) ---
	{
		'lang': 'be',
		'title': 'Беларускі арнамент',
		'anchor': '== Семантыка ў ткацтве і вышыўцы ==',
		'files': [(BELARUS_ORNAMENT_FILE, 'Міжваенная віленская паштоўка «Узоры беларускіх паясоў» (1920—1939, Нацыянальны гістарычны музей Рэспублікі Беларусь)')],
		'summary': 'Дададзена віленская паштоўка «Узоры беларускіх паясоў» (dkmf.by)',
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
	'''Dry-run resolution & anchor checks or execute live Wikipedia Wave 13 edits.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	all_files = [fn for edit in EDITS for fn, _ in edit['files']]
	dims = _verify_commons_resolutions(commons_site, all_files)
	print(f'Verified {len(dims)} unique Commons files (all >= {MIN_LONG_EDGE_PX}px long edge).', flush=True)

	receipts_path = Path('wikipedia_wave13_receipts.json')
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
	print(f'WIKIPEDIA WAVE 13 {mode} COMPLETE: {total}/{total}', flush=True)


if __name__ == '__main__':
	main()
