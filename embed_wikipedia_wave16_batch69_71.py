'''Embed high-resolution (>=800px) Batches 69 & 71 Commons photographs across 8 Wikipedia languages (Wave 16).

Strict quality gates enforced in code:
1. Every embedded file is verified live on Commons to exist AND have `max(width, height) >= 800` px.
2. Every embed uses universal `|thumb|` markup (never Latin `|mini|` on Cyrillic wikis).
3. Targets 87 low-image-count articles across `be`, `be-tarask`, `ru`, `pl`, `uk`, `en`, `de`, and `lt`,
   illustrating Čačersk & Museum (2408x1547), Dobruš Paper Mill (1080x810), Słuck County & Museum
   (1600x994), Polish Border Protection Corps near Ivianiec (832x528), Zeĺva & Vaŭkavysk Baptist
   congregations / Protestantism in Belarus (1700x1110 & 1700x1098), PKP railway liturgical ceremony
   in Hrodna by Dominik Aneryk (1920x1353), 1915 snow artillery trenches near Komarishki / Battle of
   Vilnius (1024x752), Klieck Belarusian Gymnasium (1314x1982), Dębniaki wooden cemetery chapel near
   Klieck (1624x1046), Horka Street in Pružany (800x600), 1925 Kojdanaŭ District Trade Union
   Conference (2483x1940), and 1922 2nd Border Division Political Department (3149x2458).

Supports `--dry-run` (checks live Commons dimensions + page anchors) and incremental receipts in
`wikipedia_wave16_receipts.json`.
'''

import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR


MIN_LONG_EDGE_PX = 800

CACERSK_FILE = 'Cacersk Zootechnical College 3rd graduating class and faculty (1922) - Cacersk Museum.jpg'
DOBRUS_FILE = 'Dobrus Paper Mill workers posing with iron gear wheel (1925) - Dobrus Museum.jpg'
SLUCK_FILE = 'Delegates of the 7th Sluck County Congress of Soviets beneath Belarusian banner (1920s) - Sluck Museum.jpg'
KOP_FILE = 'Polish Border Protection Corps (KOP) soldiers outside wooden barracks near Ivianiec (1929) - Ivianiec Museum of Traditional Culture.jpg'
ZELVA_CHAPEL_FILE = 'Zelva Baptist congregation inside chapel with bilingual Russian and Polish scripture banners (1930s) - Hrodna Museum of History of Religion.jpg'
ZELVA_WOODS_FILE = 'Zelva and Vaukavysk Baptist congregation group in pine woods (18 June 1933) - Hrodna Museum of History of Religion.jpg'
HRODNA_PKP_FILE = 'Catholic liturgical ceremony beside PKP railway wagon in Hrodna by Dominik Aneryk (1929) - Hrodna Museum of History of Religion.jpg'
TRENCHES_1915_FILE = 'Imperial Russian Army artillery trenches in snow near Komarishki (2 December 1915) - Viliejka Museum.jpg'
KLIECK_GYM_FILE = 'Staff and female students of Klieck Belarusian Gymnasium (1924-1931) - Klieck Museum.jpg'
DEBNIAKI_CHAPEL_FILE = 'Wooden cemetery chapel in Debniaki near Klieck (1930) - Klieck Museum.jpg'
PRUZANY_FILE = 'Horka Street in Pruzany (1939) - Pruzany Palace Museum.jpg'
KOJDANAU_FILE = 'Delegates of the 1st Trade Union Conference of Kojdanau District (1925) - Dziarzynsk Museum.jpg'
BORDER_1922_FILE = 'Political Department staff of the 2nd Border Division of the Western Front (July 1922) - Dziarzynsk Museum.jpg'


EDITS: list[dict[str, Any]] = [
	# --- 1. Čačersk Zootechnical College (1922, 2408x1547 px, 9 articles) ---
	{
		'lang': 'be',
		'title': 'Чачэрскі раён',
		'anchor': '== Гісторыя ==',
		'files': [(CACERSK_FILE, 'Выпускнікі і выкладчыкі Чачэрскага заатэхнікума (3-і выпуск, 1922 год)')],
		'summary': 'Дададзены гістарычны фотаздымак Чачэрскага заатэхнікума 1922 года (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Чачэрскі гісторыка-этнаграфічны музей',
		'anchor': '== Калекцыя ==',
		'files': [(CACERSK_FILE, 'Выпускнікі Чачэрскага заатэхнікума 1922 года (з фондаў Чачэрскага гісторыка-этнаграфічнага музея)')],
		'summary': 'Дададзены архіўны фотаздымак 1922 года з фондаў музея (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Чачэрскі раён',
		'anchor': '== Насельніцтва ==',
		'position': 'before',
		'files': [(CACERSK_FILE, 'Выпускнікі і выкладчыкі Чачэрскага заатэхнікуму (1922 год)')],
		'summary': 'Дададзены гістарычны фотаздымак Чачэрскага заатэхнікуму 1922 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Чечерский район',
		'anchor': '== История ==',
		'files': [(CACERSK_FILE, 'Выпускники и преподаватели Чечерского зоотехникума (3-й выпуск, 1922 год)')],
		'summary': 'Добавлена историческая фотография Чечерского зоотехникума 1922 года (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Чечерский историко-этнографический музей',
		'anchor': '== Коллекция ==',
		'files': [(CACERSK_FILE, 'Выпускники Чечерского зоотехникума 1922 года (из собрания Чечерского историко-этнографического музея)')],
		'summary': 'Добавлена архивная фотография 1922 года из коллекции музея (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Czeczersk',
		'anchor': '== Ludzie urodzeni w Czeczersku ==',
		'position': 'before',
		'files': [(CACERSK_FILE, 'Absolwenci i wykładowcy Technikum Zootechnicznego w Czeczersku (1922)')],
		'summary': 'Dodano archiwalne zdjęcie z Czeczerska z 1922 roku (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Чечерськ',
		'anchor': '== Освіта та культура ==',
		'files': [(CACERSK_FILE, 'Випускники та викладачі Чечерського зоотехнікуму (1922 рік)')],
		'summary': 'Додано історичну фотографію Чечерського зоотехнікуму 1922 року (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Чечерський район',
		'anchor': '== Історія ==',
		'files': [(CACERSK_FILE, 'Випускники та викладачі Чечерського зоотехнікуму (1922 рік)')],
		'summary': 'Додано історичну фотографію Чечерського зоотехнікуму 1922 року (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Chachersk',
		'anchor': '==History==',
		'files': [(CACERSK_FILE, '3rd graduating class and faculty of the Čačersk Zootechnical College (1922)')],
		'summary': 'Added 1922 historical photograph of Chachersk Zootechnical College (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Čačerskas',
		'anchor': '== Istorija ==',
		'files': [(CACERSK_FILE, 'Čačersko zootechnikumo 3-iosios laidos absolventai ir dėstytojai (1922 m.)')],
		'summary': 'Pridėta 1922 m. istorinė Čačersko nuotrauka (dkmf.by)',
	},

	# --- 2. Dobruš Paper Mill (1925, 1080x810 px, 7 articles) ---
	{
		'lang': 'be',
		'title': 'Добрушская папяровая фабрыка',
		'anchor': '== Гісторыя ==',
		'files': [(DOBRUS_FILE, 'Рабочыя Добрушскай папяровай фабрыкі ў 1925 годзе (Добрушскі краязнаўчы музей)')],
		'summary': 'Дададзены гістарычны фотаздымак рабочых Добрушскай папяровай фабрыкі 1925 года (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Добруш',
		'anchor': '== Гісторыя ==',
		'files': [(DOBRUS_FILE, 'Рабочыя Добрушскай папяровай фабрыкі (1925 год)')],
		'summary': 'Дададзены гістарычны фотаздымак рабочых Добрушскай папяровай фабрыкі 1925 года (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Добрушская бумажная фабрика',
		'anchor': '== История ==',
		'files': [(DOBRUS_FILE, 'Рабочие Добрушской бумажной фабрики в 1925 году (Добрушский краеведческий музей)')],
		'summary': 'Добавлена историческая фотография рабочих Добрушской бумажной фабрики 1925 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Dobrusz',
		'anchor': '== Historia ==',
		'files': [(DOBRUS_FILE, 'Robotnicy fabryki papieru w Dobruszu (1925)')],
		'summary': 'Dodano archiwalne zdjęcie robotników fabryki papieru w Dobruszu z 1925 r. (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Dobrush',
		'anchor': '== Industry ==',
		'files': [(DOBRUS_FILE, 'Workers of the Dobruš Paper Mill in 1925 (Dobruš Regional Museum)')],
		'summary': 'Added 1925 historical photograph of Dobrush Paper Mill workers (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Dobrusch',
		'anchor': '== Geschichte ==',
		'files': [(DOBRUS_FILE, 'Arbeiter der Papierfabrik Dobrusch im Jahr 1925')],
		'summary': 'Historische Aufnahme der Papierfabrik Dobrusch von 1925 ergänzt (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Dobrušas',
		'anchor': '== Istorija ==',
		'files': [(DOBRUS_FILE, 'Dobrušo popieriaus fabriko darbininkai (1925 m.)')],
		'summary': 'Pridėta 1925 m. Dobrušo popieriaus fabriko darbininkų nuotrauka (dkmf.by)',
	},

	# --- 3. 7th Słuck County Congress of Soviets (1920s, 1600x994 px, 9 articles) ---
	{
		'lang': 'be',
		'title': 'Слуцкі павет',
		'anchor': '== Гісторыя ==',
		'files': [(SLUCK_FILE, 'Дэлегаты VII Слуцкага павятовага з’езда Саветаў каля будынка музея ў Слуцку (1920-я гады)')],
		'summary': 'Дададзены гістарычны фотаздымак дэлегатаў VII Слуцкага павятовага з’езда Саветаў (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Слуцкі краязнаўчы музей',
		'anchor': '== Будынак ==',
		'files': [(SLUCK_FILE, 'Дэлегаты VII Слуцкага павятовага з’езда Саветаў на ганку будынка музея ў Слуцку (1920-я гады)')],
		'summary': 'Дададзены гістарычны фотаздымак каля будынка Слуцкага музея 1920-х гадоў (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Слуцкі краязнаўчы музэй',
		'anchor': '== Гісторыя ==',
		'files': [(SLUCK_FILE, 'Дэлегаты VII Слуцкага павятовага зьезду Саветаў каля будынка музэю ў Слуцку (1920-я гады)')],
		'summary': 'Дададзены гістарычны фотаздымак 1920-х гадоў каля будынка музэю ў Слуцку (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Слуцкий уезд',
		'anchor': '== История ==',
		'files': [(SLUCK_FILE, 'Делегаты VII Слуцкого уездного съезда Советов у здания музея в Слуцке (1920-е годы)')],
		'summary': 'Добавлена историческая фотография делегатов VII Слуцкого уездного съезда Советов (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Слуцкий краеведческий музей',
		'anchor': '== История ==',
		'files': [(SLUCK_FILE, 'Делегаты VII Слуцкого уездного съезда Советов на ступенях здания музея в Слуцке (1920-е годы)')],
		'summary': 'Добавлена историческая фотография 1920-х годов у здания Слуцкого музея (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Powiat słucki',
		'anchor': '== Demografia ==',
		'position': 'before',
		'files': [(SLUCK_FILE, 'Delegaci VII Zjazdu Rad Powiatu Słuckiego przed budynkiem muzeum w Słucku (lata 20. XX wieku)')],
		'summary': 'Dodano archiwalne zdjęcie z powiatu słuckiego z lat 20. XX w. (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Слуцький повіт (Російська імперія)',
		'anchor': '== Історія ==',
		'files': [(SLUCK_FILE, 'Делегати VII Слуцького повітового з’їзду Рад біля будівлі музею в Слуцьку (1920-ті роки)')],
		'summary': 'Додано історичну фотографію 1920-х років зі Слуцького повіту (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Slutsky Uyezd',
		'anchor': '==Demographics==',
		'position': 'before',
		'files': [(SLUCK_FILE, 'Delegates of the 7th Słuck County Congress of Soviets on the steps of the museum building in Słuck (1920s)')],
		'summary': 'Added 1920s historical photograph from Slutsk County (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Slucko apskritis (1793–1924)',
		'anchor': '== Istorija ==',
		'files': [(SLUCK_FILE, 'VII Slucko apskrities tarybų suvažiavimo delegatai prie muziejaus pastato Slucke (XX a. 3-iasis dešimtmetis)')],
		'summary': 'Pridėta XX a. 3-iojo dešimtmečio Slucko apskrities nuotrauka (dkmf.by)',
	},

	# --- 4. Polish Border Protection Corps (KOP) near Ivianiec (1929, 832x528 px, 9 articles) ---
	{
		'lang': 'be-tarask',
		'title': 'Івянец',
		'anchor': '== Гісторыя ==',
		'files': [(KOP_FILE, 'Жаўнеры польскага Корпусу аховы памежжа каля казармаў пад Івянцом (1929 год)')],
		'summary': 'Дададзены гістарычны фотаздымак жаўнераў КАП каля Івянца 1929 году (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Корпус аховы памежжа',
		'anchor': '== Структура ==',
		'files': [(KOP_FILE, 'Жаўнеры Корпусу аховы памежжа каля драўляных казармаў пад Івянцом (1929 год)')],
		'summary': 'Дададзены фотаздымак жаўнераў Корпусу аховы памежжа 1929 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Ивенец',
		'anchor': '== История ==',
		'files': [(KOP_FILE, 'Военнослужащие польского Корпуса охраны пограничья у казарм под Ивенцом (1929 год)')],
		'summary': 'Добавлена фотография военнослужащих КОП под Ивенцом 1929 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Iwieniec',
		'anchor': '== Historia ==',
		'files': [(KOP_FILE, 'Żołnierze Korpusu Ochrony Pogranicza przed drewnianymi koszarami pod Iwieńcem (1929)')],
		'summary': 'Dodano archiwalne zdjęcie żołnierzy KOP pod Iwieńcem z 1929 r. (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Івенець',
		'anchor': "== Пам'ятки ==",
		'position': 'before',
		'files': [(KOP_FILE, 'Військовослужбовці польського Корпусу охорони прикордоння біля казарм під Івенцем (1929 рік)')],
		'summary': 'Додано історичну фотографію під Івенцем 1929 року (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Border Protection Corps',
		'anchor': '==History==',
		'files': [(KOP_FILE, 'Polish Border Protection Corps (KOP) soldiers outside wooden barracks near Ivianiec (1929)')],
		'summary': 'Added 1929 photograph of KOP soldiers near Ivianiec (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Grenzschutzkorps der polnischen Armee',
		'anchor': '== Befehlshaber ==',
		'position': 'before',
		'files': [(KOP_FILE, 'Soldaten des polnischen Grenzschutzkorps (KOP) vor Holzkasernen bei Iwjanez (1929)')],
		'summary': 'Historische Aufnahme von KOP-Soldaten bei Iwjanez (1929) ergänzt (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Iwjanez',
		'anchor': '== Persönlichkeiten ==',
		'position': 'before',
		'files': [(KOP_FILE, 'Soldaten des polnischen Grenzschutzkorps (KOP) vor Kasernen bei Iwjanez (1929)')],
		'summary': 'Historische Aufnahme bei Iwjanez (1929) ergänzt (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Ivenčius',
		'anchor': '== Istorija ==',
		'files': [(KOP_FILE, 'Lenkijos pasienio apsaugos korpuso (KOP) kariai prie kareivinių netoli Ivenčiaus (1929 m.)')],
		'summary': 'Pridėta 1929 m. KOP karių prie Ivenčiaus nuotrauka (dkmf.by)',
	},

	# --- 5. Zeĺva & Vaŭkavysk Baptist Congregations / Protestantism in Belarus (1700x1110 & 1700x1098 px, 13 articles) ---
	{
		'lang': 'be',
		'title': 'Зэльва',
		'anchor': '== Гісторыя ==',
		'files': [(ZELVA_CHAPEL_FILE, 'Зэльвенская суполка баптыстаў у малітоўным доме ў 1930-я гады (Гродзенскі дзяржаўны музей гісторыі рэлігіі)')],
		'summary': 'Дададзены гістарычны фотаздымак зэльвенскай суполкі баптыстаў 1930-х гадоў (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Зэльвенскі раён',
		'anchor': '== Гісторыя ==',
		'files': [(ZELVA_WOODS_FILE, 'Зэльвенская і ваўкавыская суполка баптыстаў (18 чэрвеня 1933 года)')],
		'summary': 'Дададзены міжваенны фотаздымак зэльвенскай суполкі баптыстаў 1933 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Пратэстанцтва ў Беларусі',
		'anchor': '== Мінуўшчына ==',
		'files': [(ZELVA_CHAPEL_FILE, 'Зэльвенская суполка баптыстаў у малітоўным доме ў 1930-я гады (Гарадзенскі музэй гісторыі рэлігіі)')],
		'summary': 'Дададзены міжваенны фотаздымак зэльвенскай суполкі баптыстаў 1930-х гадоў (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Зэльвенскі раён',
		'anchor': '== Насельніцтва ==',
		'files': [(ZELVA_WOODS_FILE, 'Зэльвенская і ваўкавыская суполка баптыстаў (18 чэрвеня 1933 году)')],
		'summary': 'Дададзены міжваенны фотаздымак зэльвенскай суполкі 1933 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Протестантизм в Беларуси',
		'anchor': '== История ==',
		'files': [(ZELVA_CHAPEL_FILE, 'Зельвенская община баптистов в молитвенном доме в 1930-е годы (Гродненский государственный музей истории религии)')],
		'summary': 'Добавлена межвоенная фотография зельвенской общины баптистов 1930-х годов (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Zelwa (Białoruś)',
		'anchor': '== Religia ==',
		'files': [(ZELVA_CHAPEL_FILE, 'Zbór baptystów w Zelwie w domu modlitwy z dwujęzycznymi napisami biblijnymi (lata 30. XX wieku)')],
		'summary': 'Dodano międzywojenne zdjęcie zboru baptystów w Zelwie z lat 30. XX w. (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Rejon zelwieński',
		'anchor': '== Ludność ==',
		'files': [(ZELVA_WOODS_FILE, 'Zbór baptystów z Zelwy i Wołkowyska (18 czerwca 1933)')],
		'summary': 'Dodano międzywojenne zdjęcie zboru baptystów z Zelwy i Wołkowyska z 1933 r. (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Wołkowysk',
		'anchor': '== Historia ==',
		'files': [(ZELVA_WOODS_FILE, 'Grupowe zdjęcie zboru baptystów z okolic Wołkowyska i Zelwy (18 czerwca 1933)')],
		'summary': 'Dodano archiwalne zdjęcie z 18 czerwca 1933 r. z okolic Wołkowyska (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Зельва',
		'anchor': '== Історія ==',
		'files': [(ZELVA_CHAPEL_FILE, 'Зельвенська громада баптистів у молитовному домі (1930-ті роки)')],
		'summary': 'Додано міжвоєнну фотографію зельвенської громади баптистів 1930-х років (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Релігія в Білорусі',
		'anchor': '== Християнство ==',
		'files': [(ZELVA_CHAPEL_FILE, 'Зельвенська громада баптистів у молитовному домі (1930-ті роки, Гродненський музей історії релігії)')],
		'summary': 'Додано історичну фотографію зельвенської громади баптистів 1930-х років (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Zelva',
		'anchor': '== History ==',
		'files': [(ZELVA_CHAPEL_FILE, 'Zeĺva Baptist congregation inside its chapel with bilingual scripture banners (1930s)')],
		'summary': 'Added 1930s historical photograph of the Zelva Baptist congregation (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Selwa',
		'anchor': '== Geschichte ==',
		'files': [(ZELVA_CHAPEL_FILE, 'Baptistengemeinde in Selwa in den 1930er Jahren (Staatliches Museum für Religionsgeschichte Hrodna)')],
		'summary': 'Historische Aufnahme der Baptistengemeinde Selwa aus den 1930er Jahren ergänzt (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Zelva',
		'anchor': '== Istorija ==',
		'files': [(ZELVA_CHAPEL_FILE, 'Zelvos baptistų bendruomenė maldos namuose (XX a. 4-asis dešimtmetis)')],
		'summary': 'Pridėta XX a. 4-ojo dešimtmečio Zelvos baptistų bendruomenės nuotrauka (dkmf.by)',
	},

	# --- 6. Catholic Ceremony beside PKP Boxcar in Hrodna (1929, 1920x1353 px, 5 articles) ---
	{
		'lang': 'be',
		'title': 'Польская чыгунка',
		'anchor': '== Гісторыя ==',
		'files': [(HRODNA_PKP_FILE, 'Урачыстае набажэнства каля вагона Польскіх дзяржаўных чыгунак (P.K.P. 134 605) у Гродне (1929 год, фота Дамініка Анерыка)')],
		'summary': 'Дададзены гістарычны фотаздымак каля вагона PKP у Гродне 1929 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Grodno (stacja kolejowa)',
		'anchor': '== Historia ==',
		'files': [(HRODNA_PKP_FILE, 'Uroczystość liturgiczna przy wagonie Polskich Kolei Państwowych (P.K.P. 134 605) w Grodnie (1929, fot. Dominik Aneryk)')],
		'summary': 'Dodano archiwalne zdjęcie z 1929 r. przy wagonie PKP w Grodnie autorstwa Dominika Aneryka (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Гродно (станція)',
		'anchor': '== Історія ==',
		'files': [(HRODNA_PKP_FILE, 'Богослужіння біля вагона Польських державних залізниць (P.K.P. 134 605) у Гродні (1929 рік, фото Домініка Анерика)')],
		'summary': 'Додано історичну фотографію 1929 року біля вагона PKP у Гродні (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Польські державні залізниці',
		'anchor': '== Група ПКП ==',
		'position': 'before',
		'files': [(HRODNA_PKP_FILE, 'Урочиста церемонія біля вагона Польських державних залізниць (P.K.P. 134 605) у Гродні (1929 рік)')],
		'summary': 'Додано архівну фотографію 1929 року з вагоном PKP у Гродні (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Gardino geležinkelio stotis',
		'anchor': '== Istorija ==',
		'files': [(HRODNA_PKP_FILE, 'Liturgijos apeigos prie Lenkijos valstybinių geležinkelių (P.K.P.) vagono Gardine (1929 m., fot. Dominikas Anerykas)')],
		'summary': 'Pridėta 1929 m. Gardino geležinkelio nuotrauka (dkmf.by)',
	},

	# --- 7. 1915 Snow Artillery Trenches near Komarishki / Sventsyansky Uyezd (1024x752 px, 6 articles) ---
	{
		'lang': 'be',
		'title': 'Свянцянскі прарыў',
		'anchor': '== Літаратура ==',
		'position': 'before',
		'files': [(TRENCHES_1915_FILE, 'У акопах артылерыйскіх пазіцый расійскай арміі каля вёскі Камарышкі Свянцянскага павета (2 снежня 1915 года, Вілейскі краязнаўчы музей)')],
		'summary': 'Дададзены франтавы фотаздымак са Свянцянскага павета ад 2 снежня 1915 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Віленская апэрацыя',
		'anchor': '== Хада бітвы ==',
		'files': [(TRENCHES_1915_FILE, 'У акопах артылерыйскіх пазыцыяў расейскага войска каля вёскі Камарышкі Сьвянцянскага павету (2 сьнежня 1915 году)')],
		'summary': 'Дададзены франтавы фотаздымак ад 2 сьнежня 1915 году са Сьвянцянскага павету (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Виленская операция',
		'anchor': '== Ход операции ==',
		'files': [(TRENCHES_1915_FILE, 'В окопах артиллерийских позиций Русской императорской армии у деревни Комаришки Свенцянского уезда (2 декабря 1915 года)')],
		'summary': 'Добавлена фронтовая фотография 2 декабря 1915 года из Свенцянского уезда (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Свенцянский уезд',
		'anchor': '== История ==',
		'files': [(TRENCHES_1915_FILE, 'В окопах артиллерийских позиций Русской императорской армии у деревни Комаришки Свенцянского уезда (2 декабря 1915 года)')],
		'summary': 'Добавлена фотография 2 декабря 1915 года из Свенцянского уезда (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Віленська операція',
		'anchor': '== Історія ==',
		'files': [(TRENCHES_1915_FILE, 'В окопах артилерійських позицій біля села Комаришки Свенцянського повіту (2 грудня 1915 року)')],
		'summary': 'Додано фронтову фотографію 2 грудня 1915 року зі Свенцянського повіту (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Schlacht bei Wilna',
		'anchor': '== Ablauf ==',
		'files': [(TRENCHES_1915_FILE, 'Schneebedeckte Artilleriestellung der Kaiserlich Russischen Armee bei Komarischki im Kreis Swenzjany (2. Dezember 1915)')],
		'summary': 'Zeitgenössische Frontaufnahme vom 2. Dezember 1915 ergänzt (dkmf.by)',
	},

	# --- 8. Klieck Belarusian Gymnasium & Dębniaki Wooden Chapel (1314x1982 & 1624x1046 px, 11 articles) ---
	{
		'lang': 'be',
		'title': 'Клецкая беларуская гімназія',
		'anchor': '== Гісторыя ==',
		'files': [(KLIECK_GYM_FILE, 'Супрацоўнікі і вучаніцы Клецкай беларускай гімназіі (1924—1931 гады, Музей гісторыі Клеччыны)')],
		'summary': 'Дададзены архіўны фотаздымак супрацоўнікаў і вучаніц Клецкай беларускай гімназіі (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Gimnazjum Białoruskie w Klecku',
		'anchor': '== Historia ==',
		'files': [(KLIECK_GYM_FILE, 'Pracownicy i uczennice Gimnazjum Białoruskiego w Klecku (1924–1931)')],
		'summary': 'Dodano archiwalne zdjęcie Gimnazjum Białoruskiego w Klecku z lat 1924–1931 (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Клецьк',
		'anchor': '== Історія ==',
		'files': [(KLIECK_GYM_FILE, 'Співробітники та учениці Клецької білоруської гімназії (1924—1931 роки)')],
		'summary': 'Додано архівну фотографію Клецької білоруської гімназії 1924—1931 років (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Kleckas',
		'anchor': '== Istorija ==',
		'files': [(KLIECK_GYM_FILE, 'Klecko baltarusių gimnazijos darbuotojai ir mokinės (1924–1931 m.)')],
		'summary': 'Pridėta 1924–1931 m. Klecko baltarusių gimnazijos nuotrauka (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Заастравечча',
		'anchor': '== Славутасці ==',
		'files': [(DEBNIAKI_CHAPEL_FILE, 'Драўляная могілкавая капліца на хутары Дубнякі Заастравецкай гміны (1930 год, Музей гісторыі Клеччыны)')],
		'summary': 'Дададзены фотаздымак 1930 года могілкавай капліцы ў Заастравецкай гміне (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Заастравечча',
		'anchor': '== Насельніцтва ==',
		'position': 'before',
		'files': [(DEBNIAKI_CHAPEL_FILE, 'Драўляная могілкавая капліца на хутары Дубнякі Заастравецкай гміны (1930 год)')],
		'summary': 'Дададзены фотаздымак 1930 году драўлянай капліцы ў Заастравецкай гміне (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Заостровечье',
		'anchor': '== История ==',
		'files': [(DEBNIAKI_CHAPEL_FILE, 'Деревянная кладбищенская часовня на хуторе Дубняки Заостровечской гмины (1930 год, Музей истории Клетчины)')],
		'summary': 'Добавлена фотография 1930 года деревянной часовни в Заостровечской гмине (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Клецкі раён',
		'anchor': '== Рэлігійнае жыццё ==',
		'files': [(DEBNIAKI_CHAPEL_FILE, 'Драўляная могілкавая капліца на хутары Дубнякі каля Клецка (1930 год)')],
		'summary': 'Дададзены міжваенны фотаздымак драўлянай капліцы ў Клецкім раёне 1930 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Клецкі раён',
		'anchor': '== Насельніцтва ==',
		'files': [(DEBNIAKI_CHAPEL_FILE, 'Драўляная могілкавая капліца на хутары Дубнякі каля Клецку (1930 год)')],
		'summary': 'Дададзены міжваенны фотаздымак драўлянай капліцы 1930 году (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Rejon klecki',
		'anchor': '== Historia ==',
		'files': [(DEBNIAKI_CHAPEL_FILE, 'Drewniana kaplica cmentarna w Dębniakach koło Klecka (1930)')],
		'summary': 'Dodano archiwalne zdjęcie kaplicy cmentarnej z 1930 r. koło Klecka (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Клецький район',
		'anchor': '== Адміністративний поділ ==',
		'position': 'before',
		'files': [(DEBNIAKI_CHAPEL_FILE, 'Дерев’яна цвинтарна каплиця на хуторі Дубняки біля Клецька (1930 рік)')],
		'summary': 'Додано фотографію 1930 року дерев’яної каплиці біля Клецька (dkmf.by)',
	},

	# --- 9. Pružany Horka Street (1939, 800x600 px, 5 articles) ---
	{
		'lang': 'be',
		'title': 'Пружаны',
		'anchor': '== Гісторыя ==',
		'files': [(PRUZANY_FILE, 'Вуліца Горка ў Пружанах вясной—летам 1939 года (Музей-сядзіба «Пружанскі палацык»)')],
		'summary': 'Дададзены гістарычны фотаздымак вуліцы Горка ў Пружанах 1939 года (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Пружани',
		'anchor': '== Історія ==',
		'files': [(PRUZANY_FILE, 'Вулиця Горка у Пружанах навесні—влітку 1939 року (Музей-садиба «Пружанський палацик»)')],
		'summary': 'Додано історичну фотографію вулиці Горка у Пружанах 1939 року (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Pruzhany',
		'anchor': '==History==',
		'files': [(PRUZANY_FILE, 'Horka Street in Pružany in spring-summer 1939 (Pružany Palace Estate Museum)')],
		'summary': 'Added 1939 historical street photograph of Pruzhany (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Pruschany',
		'anchor': '== Geschichte ==',
		'files': [(PRUZANY_FILE, 'Horka-Straße in Pruschany im Frühjahr/Sommer 1939')],
		'summary': 'Historische Straßenaufnahme von Pruschany aus dem Jahr 1939 ergänzt (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Pružanai',
		'anchor': '== Istorija ==',
		'files': [(PRUZANY_FILE, 'Horkos gatvė Pružanuose 1939 m. pavasarį–vasarą')],
		'summary': 'Pridėta 1939 m. Pružanų gatvės nuotrauka (dkmf.by)',
	},

	# --- 10. Kojdanaŭ / Dziaržynsk Trade Union Conference (1925, 2483x1940 px) & 2nd Border Division (1922, 3149x2458 px) (12 articles) ---
	{
		'lang': 'be',
		'title': 'Дзяржынск',
		'anchor': '== Гісторыя ==',
		'files': [(KOJDANAU_FILE, 'Дэлегаты 1-й канферэнцыі прафсаюзаў Койданаўскага раёна ў 1925 годзе (Дзяржынскі раённы гісторыка-краязнаўчы музей)')],
		'summary': 'Дададзены гістарычны фотаздымак Койданаўскага раёна 1925 года (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Дзяржынскі раён',
		'anchor': '== Гісторыя ==',
		'files': [(KOJDANAU_FILE, 'Дэлегаты 1-й канферэнцыі прафсаюзаў Койданаўскага раёна (1925 год)')],
		'summary': 'Дададзены гістарычны фотаздымак Койданаўскага раёна 1925 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Койданаўскі раён',
		'anchor': '== Насельніцтва ==',
		'files': [(KOJDANAU_FILE, 'Дэлегаты 1-й канфэрэнцыі прафсаюзаў Койданаўскага раёну ў 1925 годзе')],
		'summary': 'Дададзены гістарычны фотаздымак Койданаўскага раёну 1925 году (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Dzierżyńsk (Białoruś)',
		'anchor': '== Historia ==',
		'files': [(KOJDANAU_FILE, 'Delegaci I Konferencji Związków Zawodowych rejonu kojdanowskiego (1925)')],
		'summary': 'Dodano archiwalne zdjęcie z rejonu kojdanowskiego z 1925 r. (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Rejon dzierżyński (Białoruś)',
		'anchor': '== Podział administracyjny ==',
		'position': 'before',
		'files': [(KOJDANAU_FILE, 'Delegaci I Konferencji Związków Zawodowych rejonu kojdanowskiego (1925)')],
		'summary': 'Dodano archiwalne zdjęcie z rejonu kojdanowskiego z 1925 r. (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Дзержинськ (Білорусь)',
		'anchor': '== Історія ==',
		'files': [(KOJDANAU_FILE, 'Делегати 1-ї конференції профспілок Койданівського району (1925 рік)')],
		'summary': 'Додано історичну фотографію Койданівського району 1925 року (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Dzyarzhynsk',
		'anchor': '==History==',
		'files': [(KOJDANAU_FILE, 'Delegates of the 1st Trade Union Conference of Kojdanaŭ District (1925, Dziaržynsk Museum)')],
		'summary': 'Added 1925 historical photograph of Kojdanau (Dzyarzhynsk) District delegates (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Dsjarschynsk',
		'anchor': '== Geschichte ==',
		'files': [(KOJDANAU_FILE, 'Delegierte der 1. Gewerkschaftskonferenz des Rajons Kojdanawa im Jahr 1925')],
		'summary': 'Historische Aufnahme aus Kojdanawa (Dsjarschynsk) von 1925 ergänzt (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Dziaržynskas',
		'anchor': '== Istorija ==',
		'files': [(KOJDANAU_FILE, 'Koidanavo rajono 1-osios profesinių sąjungų konferencijos delegatai (1925 m.)')],
		'summary': 'Pridėta 1925 m. Koidanavo (Dziaržynsko) rajono nuotrauka (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Прикордонні війська КДБ СРСР',
		'anchor': '== Історія ==',
		'files': [(BORDER_1922_FILE, 'Співробітники політичного відділу 2-ї прикордонної дивізії Західного фронту (липень 1922 року, Дзержинський історико-краєзнавчий музей)')],
		'summary': 'Додано історичну фотографію прикордонників Західного фронту від липня 1922 року (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Grenztruppen der UdSSR',
		'anchor': '== Befehlshaber (Chefs) ==',
		'position': 'before',
		'files': [(BORDER_1922_FILE, 'Mitarbeiter der Politischen Abteilung der 2. Grenzdivision der Westfront (Juli 1922)')],
		'summary': 'Historische Aufnahme der 2. Grenzdivision vom Juli 1922 ergänzt (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'TSRS pasienio kariuomenė',
		'anchor': '== Istorija ==',
		'files': [(BORDER_1922_FILE, 'Vakarų fronto 2-osios pasienio divizijos politinio skyriaus darbuotojai (1922 m. liepa)')],
		'summary': 'Pridėta 1922 m. liepos mėn. 2-osios pasienio divizijos nuotrauka (dkmf.by)',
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
	'''Dry-run resolution & anchor checks or execute live Wikipedia Wave 16 edits.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	all_files = [fn for edit in EDITS for fn, _ in edit['files']]
	dims = _verify_commons_resolutions(commons_site, all_files)
	print(f'Verified {len(dims)} unique Commons files (all >= {MIN_LONG_EDGE_PX}px long edge).', flush=True)

	receipts_path = Path('wikipedia_wave16_receipts.json')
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
	print(f'WIKIPEDIA WAVE 16 {mode} COMPLETE: {total}/{total}', flush=True)


if __name__ == '__main__':
	main()
