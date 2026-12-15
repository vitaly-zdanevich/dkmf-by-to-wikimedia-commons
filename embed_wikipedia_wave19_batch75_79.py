'''Embed high-resolution (>=800px) Batches 75-79 Commons uploads across 8 Wikipedia languages (Wave 19).

Strict quality gates enforced in code:
1. Every embedded file is verified live on Commons to exist AND have `max(width, height) >= 800` px.
2. Every embed uses universal `|thumb|` markup (never Latin `|mini|` on Cyrillic wikis).
3. Targets 104 low-image-count articles across `be`, `be-tarask`, `ru`, `pl`, `uk`, `en`, `de`, and `lt`,
   illustrating Kaghizman & Caucasus mountain aul (640x1039), Baltic Fleet cruisers Pallada (1066x682),
   Admiral Makarov (652x1079) and naval cutters (1079x677), 1925 Minsk Okrug Congress outside the
   Stsiapan Bulat Veterans Home (2847x2154), 1925 BSU Rabfak Belarusian Culture Circle (1080x676),
   1926 Inbelkult (800x554), 1927 Orla elementary school (1650x1056), Klicau District Young Pioneers
   (960x723), Belarusian theatre pioneers Uladzimir Krylovic (641x1020), Kanstancin Bylyc (643x1024),
   and Janka Limanouski (634x1024 / 1024x653), Vileysky Uyezd & Vileyka District (1149x1417, 1024x701,
   982x768), Kuraniec (682x1024), Kniahinin (1080x1584), Subacy (1080x1577), Ivianiec / Valozyn District
   (1232x800), 1926 Zdanovicy gathering with Alaksandar Cvikievic, Kolas & Kupala (720x960), Rudnia
   Nisimkavickaja / Cacersk District (1243x1749), Vialikija Haradziacicy (1473x1832), Tambov Governorate
   (1401x2093), and Jazep Drazdovic (524x800 existing Commons file surfaced by commons_dedup.py).

Supports `--dry-run` (checks live Commons dimensions + page anchors) and incremental receipts in
`wikipedia_wave19_receipts.json`.
'''

import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR


MIN_LONG_EDGE_PX = 800

KAGIZMAN_AUL = 'Mountain aul on the road to Kagizman with local residents, oxen and Imperial Russian soldier (1915) - Gomel Palace Museum.jpg'
PALLADA_SAILORS = 'Eight Imperial Russian Baltic Fleet sailors of armored cruiser Pallada in white summer uniforms (1910-1912) - Liuban Museum.jpg'
ADMIRAL_MAKAROV_SAILOR = 'Baltic Fleet sailor D. P. Rascenia of armored cruiser Admiral Makarov (1917) - Liuban Museum.jpg'
BALTIC_CUTTERS = 'Imperial Russian Baltic Fleet naval cutters packed with sailors at stone harbor quay (1910-1911) - Liuban Museum.jpg'
MINSK_OKRUG_1925 = '2nd Minsk Okrug Congress of Committees of Peasant Mutual Aid Societies outside Stsiapan Bulat Veterans Home (22 Dec 1925) - Dziarzynsk Museum.jpg'
BSU_RABFAK_1925 = 'Belarusian Culture Circle of the BSU Rabfak with Yakub Kolas in Minsk (1925) - Yakub Kolas Museum.jpg'
INBELKULT_1926 = 'Yanka Kupala and Yakub Kolas among members of the Institute of Belarusian Culture (Inbelkult) in Minsk (1926) - Yanka Kupala Museum.jpg'
ORLA_SCHOOL_1927 = 'Pupils and teachers of Public Elementary School in Orla, Lida County (26 June 1927) - Hrodna Museum of History of Religion.jpg'
KLICAU_PIONEERS = 'First Young Pioneers of Klicau District with bugle and drum (1920-1929) - Klicau Museum.jpg'
KRYLOVIC_1924 = 'Belarusian actor Uladzimir Krylovic as Pauluk in Panski Hajduk at the Belarusian State Theatre (1924) - Museum of Theatre Culture.jpg'
BYLYC_1930 = 'Honored Artist of the BSSR Kanstancin Bylyc of the 3rd Belarusian State Theatre (1930) - Museum of Theatre Culture.jpg'
LIMANOUSKI_PORTRAIT = 'Theatre director Janka Limanouski of BDT-2 inscribed portrait to Kanstancin Bylyc in Gomel (31 Dec 1928) - Museum of Theatre Culture.jpg'
LIMANOUSKI_YALTA = 'Belarusian writer and theatre director Janka Limanouski seated by the Black Sea in Yalta (1928) - Museum of Theatre Culture.jpg'
VILEJKA_PRIEST = 'Russian Orthodox priest Paviel Ilaryjonavic Sasnouski of Viliejka Uyezd (1910-1920) - Vileyka Museum.jpg'
VILEJKA_STANKIEVIC = 'Adolf (Adam) Stankievic family with cat on wooden porch in Liubca, Viliejka County (1937-1939) - Vileyka Museum.jpg'
VILEJKA_BERMAN = 'Halina Dzmitryjeuna Uscinovic with six female friends photographed by B. Berman in Viliejka (1937) - Vileyka Museum.jpg'
KURANIEC_PORTRAIT = 'Viera Ihnatyeuna Cabatar with two female friends holding bouquet in Kuraniec (1930-1939) - Vileyka Museum.jpg'
KNIAHININ_WEDDING = 'Wedding portrait of Anton and Nina Antonovicy from Kniahinin, Viliejka County (1930-1939) - Vileyka Museum.jpg'
SUBACY_WEDDING = 'Wedding portrait of Mikalaj and Juzefa Budzko from Subacy, Vaukavysk County (1934) - Vileyka Museum.jpg'
IVIANIEC_CAR = 'Polish Army officers, mounted rider and civilians with touring car outside wooden lodge in Ivianiec (1920-1939) - Ivianiec Museum.jpg'
ZDANOVICY_CVIKIEVIC = 'Yakub Kolas, Yanka Kupala, Alaksandar Cvikievic and family at thatched cottage in Zdanovicy (1926) - Yakub Kolas Museum.jpg'
RUDNIA_HULEVIC = 'Hulevic family in winter coats and sheepskin hat in Rudnia Nisimkavitskaja (1930) - Cacersk Museum.jpg'
HARADZIACICY_BRYLIOU = 'Family of military physician L. H. Bryliou from Vialikija Haradziacicy (1914) - Liuban Museum.jpg'
TAMBOV_BROTHERS = 'Brothers Pavel (Orthodox priest) and Joil Sasnouski (Imperial Russian officer) cabinet portrait (1908) - Vileyka Museum.jpg'
JAZEP_DRAZDOVIC = 'Jazep Drazdovic 1928.jpg'


EDITS: list[dict[str, Any]] = [
	# --- 1. Kaghizman Okrug, Kagizman & Caucasus Mountain Aul (640x1039 px, 10 articles) ---
	{
		'lang': 'en',
		'title': 'Kagizman okrug',
		'anchor': '== History ==',
		'files': [(KAGIZMAN_AUL, 'Stone mountain aul on the road to Kağızman with local residents, oxen, and an Imperial Russian soldier (1915 postcard, Gomel Palace Museum)')],
		'summary': 'Added 1915 postcard of a mountain aul on the road to Kagizman (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Кагызманский округ',
		'anchor': '== История ==',
		'files': [(KAGIZMAN_AUL, 'Каменный дом в горном ауле по дороге на Кагызман с местными жителями, волами и русским солдатом (открытка 1915 года)')],
		'summary': 'Добавлена почтовая карточка 1915 года «По дороге Кагызман» (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Kağızman',
		'anchor': '==Notable people==',
		'position': 'before',
		'files': [(KAGIZMAN_AUL, 'Mountain aul on the road to Kağızman with local inhabitants, oxen, and an Imperial Russian soldier during WWI (1915)')],
		'summary': 'Added 1915 historical photograph from the road to Kagizman (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Kağızman',
		'anchor': '== Geographie ==',
		'files': [(KAGIZMAN_AUL, 'Bergdorf (Aul) an der Straße nach Kağızman mit Einwohnern, Ochsen und einem russischen Soldaten (Postkarte, 1915)')],
		'summary': 'Historische Aufnahme von 1915 an der Straße nach Kağızman ergänzt (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Кагизман',
		'anchor': '== Історія ==',
		'files': [(KAGIZMAN_AUL, 'Гірський аул на дорозі до Кагизмана з місцевими жителями та волами (листівка 1915 року)')],
		'summary': 'Додано історичну листівку 1915 року з дороги на Кагизман (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Кагызман',
		'anchor': '== История ==',
		'files': [(KAGIZMAN_AUL, 'Горный аул по дороге на Кагызман в 1915 году (открытка из собрания Гомельского дворцово-паркового ансамбля)')],
		'summary': 'Добавлена историческая открытка 1915 года с дороги на Кагызман (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Auł',
		'anchor': '== Zobacz też ==',
		'position': 'before',
		'files': [(KAGIZMAN_AUL, 'Kamienny dom w górskim aule na drodze do Kağızmanu na Kaukazie (pocztówka z 1915 roku)')],
		'summary': 'Dodano historyczną pocztówkę z 1915 roku przedstawiającą kaukaski auł (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Aul',
		'anchor': '== Aul in Kaukasien ==',
		'files': [(KAGIZMAN_AUL, 'Steinhaus mit Flachdach in einem kaukasischen Berg-Aul an der Straße nach Kağızman (1915)')],
		'summary': 'Historische Aufnahme eines kaukasischen Berg-Auls (1915) ergänzt (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Aūlas',
		'anchor': '== Aūlai Kaukaze ir Šiaurės Kaukaze ==',
		'files': [(KAGIZMAN_AUL, 'Akmeninis namas Kaukazo kalnų aūle kelyje į Kagizmaną (1915 m. atvirukas)')],
		'summary': 'Pridėtas 1915 m. Kaukazo kalnų aūlo atvirukas (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Аул',
		'anchor': '== Примітки ==',
		'position': 'before',
		'files': [(KAGIZMAN_AUL, 'Кам’яний будинок у гірському аулі на Кавказі, дорога на Кагизман (1915)')],
		'summary': 'Додано архівну фотографію гірського аулу 1915 року (dkmf.by)',
	},
	# --- 2. Baltic Fleet Cruisers Pallada (1066x682), Admiral Makarov (652x1079) & Cutters (1079x677) (10 articles) ---
	{
		'lang': 'en',
		'title': 'Russian cruiser Pallada (1906)',
		'anchor': '==Service==',
		'files': [(PALLADA_SAILORS, 'Eight Baltic Fleet sailors of the armored cruiser Pallada in white summer uniforms (1910–1912, Liubań Museum)')],
		'summary': 'Added 1910-1912 group photograph of crewmen of cruiser Pallada (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Pallada (Schiff, 1911)',
		'anchor': '== Kriegseinsatz ==',
		'files': [(PALLADA_SAILORS, 'Acht Matrosen des Panzerkreuzers Pallada der Baltischen Flotte in weißer Sommeruniform (1910–1912)')],
		'summary': 'Historisches Gruppenfoto von Matrosen des Kreuzers Pallada (1910–1912) ergänzt (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Паллада (крейсер, 1907)',
		'anchor': '== Гибель ==',
		'files': [(PALLADA_SAILORS, 'Матросы броненосного крейсера «Паллада» в летней форме (1910—1912 годы, Любанский музей народной славы)')],
		'summary': 'Добавлена фотография 1910-1912 гг. матросов крейсера «Паллада» (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Russian cruiser Admiral Makarov',
		'anchor': '==Service==',
		'files': [(ADMIRAL_MAKAROV_SAILOR, 'Baltic Fleet sailor D. P. Raščenia wearing the cap tally of armored cruiser Admiral Makarov (1917, Liubań Museum)')],
		'summary': 'Added 1917 portrait of Admiral Makarov sailor D. P. Rascenia (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Адмирал Макаров (крейсер)',
		'anchor': '== Первая мировая война ==',
		'files': [(ADMIRAL_MAKAROV_SAILOR, 'Матрос броненосного крейсера «Адмирал Макаров» Д. П. Ращеня (1917 год, Любанский музей народной славы)')],
		'summary': 'Добавлен портрет 1917 года матроса крейсера «Адмирал Макаров» (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Адмірал Макаров (крейсер)',
		'anchor': '== Перша світова війна ==',
		'files': [(ADMIRAL_MAKAROV_SAILOR, 'Матрос броненосного крейсера «Адмірал Макаров» Д. П. Ращеня (1917)')],
		'summary': 'Додано портрет 1917 року матроса крейсера «Адмірал Макаров» (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Admiral Makarow (Schiff, 1908)',
		'anchor': '== Einsätze ==',
		'files': [(ADMIRAL_MAKAROV_SAILOR, 'Matrose D. P. Raschtschenja des Panzerkreuzers Admiral Makarow (1917)')],
		'summary': 'Porträt eines Matrosen der Admiral Makarow (1917) ergänzt (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Балтыйскі флот ВМФ Расіі',
		'anchor': '== Некаторыя караблі ==',
		'files': [(BALTIC_CUTTERS, 'Шлюпкі з матросамі Балтыйскага флоту ля каменнага прычала (1910—1911, з архіва матроса Д. П. Рашчэні)')],
		'summary': 'Дададзены архіўны фотаздымак матросаў Балтыйскага флоту 1910-1911 гг. (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Baltische Flotte',
		'anchor': '== Geschichte ==',
		'files': [(BALTIC_CUTTERS, 'Beiboote mit Matrosen der Kaiserlich Russischen Baltischen Flotte am Hafenquai (1910–1911)')],
		'summary': 'Historische Aufnahme der Baltischen Flotte (1910–1911) ergänzt (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Балтійський флот Росії',
		'anchor': '== Історія ==',
		'files': [(BALTIC_CUTTERS, 'Шлюпки з матросами Балтійського флоту біля кам’яного причалу (1910—1911)')],
		'summary': 'Додано архівну фотографію моряків Балтійського флоту 1910-1911 рр. (dkmf.by)',
	},
	# --- 3. 1925 Minsk Okrug Congress & Stsiapan Bulat Veterans Home (2847x2154 px, 8 articles) ---
	{
		'lang': 'be-tarask',
		'title': 'Менская акруга',
		'anchor': '== Гісторыя ==',
		'files': [(MINSK_OKRUG_1925, 'Дэлегаты 2-га Менскага акруговага зьезду камітэтаў сялянскіх таварыстваў узаемадапамогі (22 сьнежня 1925)')],
		'summary': 'Дададзены фотаздымак 2-га Менскага акруговага зьезду 1925 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Минский округ',
		'anchor': '== История ==',
		'files': [(MINSK_OKRUG_1925, 'Делегаты 2-го Минского окружного съезда комитетов крестьянских обществ взаимопомощи у Дома инвалидов имени Степана Булата (22 декабря 1925 года)')],
		'summary': 'Добавлена фотография 2-го Минского окружного съезда 1925 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Okręg miński (ZSRR)',
		'anchor': '== Charakterystyka ==',
		'files': [(MINSK_OKRUG_1925, 'Delegaci II Mińskiego Zjazdu Okręgowego Komitetów Chłopskich Towarzystw Wzajemnej Pomocy (22 grudnia 1925)')],
		'summary': 'Dodano zdjęcie z II Mińskiego Zjazdu Okręgowego z 1925 roku (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Мінська округа (БРСР)',
		'anchor': '== Історія ==',
		'files': [(MINSK_OKRUG_1925, 'Делегати 2-го Мінського окружного з’їзду комітетів селянських товариств взаємодопомоги (22 грудня 1925)')],
		'summary': 'Додано фотографію 2-го Мінського окружного з’їзду 1925 року (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Сцяпан Герасімавіч Булат',
		'anchor': '== Памяць ==',
		'files': [(MINSK_OKRUG_1925, 'Удзельнікі 2-га Мінскага акруговага з’езда каля Дома інвалідаў Грамадзянскай вайны імя Сцяпана Булата ў Мінску (22 снежня 1925)')],
		'summary': 'Дададзены фотаздымак 1925 г. каля Дома інвалідаў імя Сцяпана Булата (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Сьцяпан Булат',
		'anchor': '== Памяць ==',
		'files': [(MINSK_OKRUG_1925, 'Дэлегаты 2-га Менскага акруговага зьезду каля Дома інвалідаў Грамадзянскай вайны імя Сьцяпана Булата (22 сьнежня 1925)')],
		'summary': 'Дададзены фотаздымак 1925 г. каля Дома інвалідаў імя Сьцяпана Булата (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Булат, Степан Герасимович',
		'anchor': '== Память ==',
		'files': [(MINSK_OKRUG_1925, 'Участники 2-го Минского окружного съезда у здания Дома инвалидов Гражданской войны имени Степана Булата в Минске (22 декабря 1925 года)')],
		'summary': 'Добавлена фотография 1925 г. у Дома инвалидов имени Степана Булата (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Степан Булат',
		'anchor': '== Вшанування ==',
		'files': [(MINSK_OKRUG_1925, 'Учасники 2-го Мінського окружного з’їзду біля Дому інвалідів Громадянської війни імені Степана Булата в Мінську (22 грудня 1925)')],
		'summary': 'Додано фотографію 1925 року біля Дому інвалідів імені Степана Булата (dkmf.by)',
	},
	# --- 4. BSU Rabfak Belarusian Culture Circle (1080x676 px, 5 articles) & Inbelkult (800x554 px, 3 articles) ---
	{
		'lang': 'be',
		'title': 'Рабочы факультэт',
		'anchor': '== Крыніцы ==',
		'position': 'before',
		'files': [(BSU_RABFAK_1925, 'Гурток беларускай культуры рабфака БДУ з Якубам Коласам у Мінску (1925)')],
		'summary': 'Дададзены фотаздымак гуртка беларускай культуры рабфака БДУ 1925 г. (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Рабочий факультет',
		'anchor': '== Рабфаки после революции ==',
		'files': [(BSU_RABFAK_1925, 'Кружок белорусской культуры рабфака БГУ с Якубом Коласом в Минске (1925)')],
		'summary': 'Добавлена фотография кружка белорусской культуры рабфака БГУ 1925 г. (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'RabFak',
		'anchor': '== Weblinks ==',
		'position': 'before',
		'files': [(BSU_RABFAK_1925, 'Zirkel für belarussische Kultur der Arbeiterfakultät (Rabfak) der Belarussischen Staatsuniversität mit Jakub Kolas in Minsk (1925)')],
		'summary': 'Historische Aufnahme der Arbeiterfakultät der BSU in Minsk (1925) ergänzt (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Робітничий факультет',
		'anchor': '== Джерела та література ==',
		'position': 'before',
		'files': [(BSU_RABFAK_1925, 'Гурток білоруської культури робфаку БДУ з Якубом Коласом у Мінську (1925)')],
		'summary': 'Додано фотографію 1925 року робфаку БДУ в Мінську (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Rabfak',
		'anchor': '== References ==',
		'position': 'before',
		'files': [(BSU_RABFAK_1925, 'Belarusian Culture Circle of the Belarusian State University Rabfak with poet Yakub Kolas in Minsk (1925)')],
		'summary': 'Added 1925 photograph of the Belarusian State University Rabfak circle (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Институт белорусской культуры',
		'anchor': '== История ==',
		'files': [(INBELKULT_1926, 'Янка Купала и Якуб Колас среди членов Института белорусской культуры в Минске (1926)')],
		'summary': 'Добавлена фотография 1926 года членов Инбелкульта с Купалой и Коласом (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Instytut Kultury Białoruskiej',
		'anchor': '== Geneza ==',
		'files': [(INBELKULT_1926, 'Janka Kupała i Jakub Kołas wśród członków Instytutu Kultury Białoruskiej w Mińsku (1926)')],
		'summary': 'Dodano archiwalne zdjęcie członków Instytutu Kultury Białoruskiej z 1926 roku (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Інститут білоруської культури',
		'anchor': '== Історія ==',
		'files': [(INBELKULT_1926, 'Янка Купала і Якуб Колас серед членів Інституту білоруської культури в Мінську (1926)')],
		'summary': 'Додано фотографію 1926 року членів Інбілкульту в Мінську (dkmf.by)',
	},
	# --- 5. Orlia 1927 Elementary School (1650x1056 px, 4 articles) ---
	{
		'lang': 'pl',
		'title': 'Orla (obwód grodzieński)',
		'anchor': '== Historia ==',
		'files': [(ORLA_SCHOOL_1927, 'Uczniowie i nauczyciele Szkoły Powszechnej w Orli (powiat lidzki, 26 czerwca 1927)')],
		'summary': 'Dodano archiwalne zdjęcie szkoły powszechnej w Orli z 1927 roku (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Arlia',
		'anchor': '== Istorija ==',
		'files': [(ORLA_SCHOOL_1927, 'Arlios pradinės mokyklos mokiniai ir mokytojai (Lydos apskritis, 1927 m. birželio 26 d.)')],
		'summary': 'Pridėta 1927 m. Arlios pradinės mokyklos nuotrauka (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Орля (Гарадзенская вобласьць)',
		'anchor': '== Гісторыя ==',
		'files': [(ORLA_SCHOOL_1927, 'Вучні і настаўнікі пачатковай школы ў Орлі Лідзкага павету (26 чэрвеня 1927)')],
		'summary': 'Дададзены архіўны фотаздымак школы ў Орлі 1927 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Орля (Гродненская область)',
		'anchor': '== История ==',
		'files': [(ORLA_SCHOOL_1927, 'Ученики и учителя начальной школы в Орле Лидского повета (26 июня 1927 года)')],
		'summary': 'Добавлена фотография школы в Орле 1927 года (dkmf.by)',
	},
	# --- 6. Klicau District & Klichaw Pioneers (960x723 px, 8 articles) ---
	{
		'lang': 'be',
		'title': 'Клічаўскі раён',
		'anchor': '== Гісторыя ==',
		'files': [(KLICAU_PIONEERS, 'Першыя піянеры Клічаўскага раёна (1920-я гады, Клічаўскі краязнаўчы музей)')],
		'summary': 'Дададзены архіўны фотаздымак 1920-х гг. з Клічаўскага раёна (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Клічаўскі раён',
		'anchor': '== Насельніцтва ==',
		'files': [(KLICAU_PIONEERS, 'Першыя піянэры Клічаўскага раёну (1920-я гады, Клічаўскі краязнаўчы музэй)')],
		'summary': 'Дададзены архіўны фотаздымак 1920-х гг. з Клічаўскага раёну (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Кличевский район',
		'anchor': '== История ==',
		'files': [(KLICAU_PIONEERS, 'Первые пионеры Кличевского района (1920-е годы, Кличевский краеведческий музей)')],
		'summary': 'Добавлена архивная фотография 1920-х гг. из Кличевского района (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Кличевський район',
		'anchor': '== Відомі особистості ==',
		'position': 'before',
		'files': [(KLICAU_PIONEERS, 'Перші піонери Кличевського району (1920-ті роки, Кличевський краєзнавчий музей)')],
		'summary': 'Додано архівну фотографію 1920-х рр. з Кличевського району (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Klichaw district',
		'anchor': '== Notable residents ==',
		'position': 'before',
		'files': [(KLICAU_PIONEERS, 'First Young Pioneers of Klichaw District with bugle and drum (1920s, Klichaw Local History Museum)')],
		'summary': 'Added 1920s archival photograph from Klichaw District (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Kličavo rajonas',
		'anchor': '== Gyvenvietės ==',
		'position': 'before',
		'files': [(KLICAU_PIONEERS, 'Pirmieji Kličavo rajono pionieriai (XX a. 3-iasis dešimtmetis)')],
		'summary': 'Pridėta XX a. 3-iojo dešimtmečio Kličavo rajono archyvinė nuotrauka (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Клічаў',
		'anchor': '== Гісторыя ==',
		'files': [(KLICAU_PIONEERS, 'Першыя піянеры Клічаўскага раёна ў 1920-я гады')],
		'summary': 'Дададзены архіўны фотаздымак 1920-х гадоў з Клічава (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Kliczew',
		'anchor': '== Historia ==',
		'files': [(KLICAU_PIONEERS, 'Pierwsi pionierzy rejonu kliczewskiego (lata 20. XX wieku)')],
		'summary': 'Dodano archiwalne zdjęcie z lat 20. XX wieku z Kliczewa (dkmf.by)',
	},
	# --- 7. Belarusian Theatre Pioneers: Krylovic (641x1020), Bylyc (643x1024), Limanouski (634x1024 & 1024x653) (6 articles) ---
	{
		'lang': 'be-tarask',
		'title': 'Уладзімер Крыловіч',
		'anchor': '== Біяграфія ==',
		'files': [(KRYLOVIC_1924, 'Уладзімер Крыловіч у ролі Паўлюка ў спэктаклі «Панскі гайдук» Беларускага дзяржаўнага тэатру (1924)')],
		'summary': 'Дададзены сцэнічны партрэт Уладзімера Крыловіча 1924 году (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Уладзімір Мікалаевіч Крыловіч',
		'anchor': '== Біяграфія ==',
		'files': [(KRYLOVIC_1924, 'Уладзімір Крыловіч у ролі Паўлюка ў спектаклі «Панскі гайдук» (Беларускі дзяржаўны тэатр, 1924)')],
		'summary': 'Дададзены сцэнічны фотаздымак У. Крыловіча 1924 г. (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Крилович Володимир Миколайович',
		'anchor': '== Примітки ==',
		'position': 'before',
		'files': [(KRYLOVIC_1924, 'Володимир Крилович у ролі Павлюка у виставі «Панський гайдук» Білоруського державного театру (1924)')],
		'summary': 'Додано сценічний портрет В. Криловича 1924 року (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Кастусь Быліч',
		'anchor': '== Творчая дзейнасьць ==',
		'files': [(BYLYC_1930, 'Заслужаны артыст БССР Канстанцін Быліч — актор БДТ-3 (1930)')],
		'summary': 'Дададзены партрэт актора БДТ-3 Кастуся Быліча 1930 году (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Янка Ліманоўскі',
		'anchor': '== Біяграфія ==',
		'files': [
			(LIMANOUSKI_PORTRAIT, 'Янка Ліманоўскі з дароўным надпісам акцёру К. Былічу (Гомель, 31 снежня 1928)'),
			(LIMANOUSKI_YALTA, 'Янка Ліманоўскі на беразе Чорнага мора ў Ялце (1928)'),
		],
		'summary': 'Дададзены архіўныя фотаздымкі Янкі Ліманоўскага 1928 года (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Лимановский, Янка',
		'anchor': '== Биография ==',
		'files': [(LIMANOUSKI_PORTRAIT, 'Янка Лимановский с дарственной надписью К. Быличу (Гомель, 31 декабря 1928 года)')],
		'summary': 'Добавлен портрет Янки Лимановского 1928 года с автографом (dkmf.by)',
	},
	# --- 8. Vileysky Uyezd, Vileyka District & Vileyka (1149x1417, 1024x701, 982x768, 17 articles) ---
	{
		'lang': 'be',
		'title': 'Вілейскі павет (Расійская імперыя)',
		'anchor': '== Гісторыя ==',
		'files': [(VILEJKA_PRIEST, 'Праваслаўны святар Вілейскага павета Павел Іларыёнавіч Сасноўскі (1910—1920, Вілейскі краязнаўчы музей)')],
		'summary': 'Дададзены архіўны партрэт святара Вілейскага павета П. Сасноўскага (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Вялейскі павет (Віленская губэрня)',
		'anchor': '== Літаратура ==',
		'position': 'before',
		'files': [(VILEJKA_PRIEST, 'Праваслаўны сьвятар Вялейскага павету Павал Сасноўскі (1910—1920)')],
		'summary': 'Дададзены архіўны партрэт сьвятара Вялейскага павету (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Вилейский уезд',
		'anchor': '== История ==',
		'files': [(VILEJKA_PRIEST, 'Священник Вилейского уезда Павел Илларионович Сосновский (1910—1920, Вилейский краеведческий музей)')],
		'summary': 'Добавлен архивный портрет священника Вилейского уезда (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Вілейський повіт',
		'anchor': '== Населення ==',
		'files': [(VILEJKA_PRIEST, 'Православний священник Вілейського повіту Павло Сосновський (1910—1920)')],
		'summary': 'Додано архівний портрет священника Вілейського повіту (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Vileysky Uyezd',
		'anchor': '==History==',
		'files': [(VILEJKA_PRIEST, 'Orthodox priest Pavieł Sasnoŭski of Vileysky Uyezd, Vilna Governorate (1910–1920, Vileyka Local History Museum)')],
		'summary': 'Added 1910-1920 archival portrait from Vileysky Uyezd (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Vileikos apskritis (1793–1915)',
		'anchor': '== Istorija ==',
		'files': [(VILEJKA_PRIEST, 'Vileikos apskrities stačiatikių kunigas Pavelas Sasnovskis (1910–1920)')],
		'summary': 'Pridėtas XX a. pr. Vileikos apskrities kunigo portretas (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Вялейскі раён',
		'anchor': '== Насельніцтва ==',
		'files': [(VILEJKA_STANKIEVIC, 'Сям’я Адольфа Станкевіча на ганку свайго дому ў вёсцы Любча Вялейскага павету (1937—1939)')],
		'summary': 'Дададзены міжваенны фотаздымак сям’і Станкевічаў зь Вялейшчыны (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Rajon Wilejka',
		'anchor': '== Geschichte ==',
		'files': [(VILEJKA_STANKIEVIC, 'Familie Stankewitsch auf der Veranda ihres Holzhauses im Dorf Ljubtscha, Kreis Wilejka (1937–1939)')],
		'summary': 'Historische Familienaufnahme (1937–1939) aus dem Kreis Wilejka ergänzt (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Vileikos rajonas',
		'anchor': '== Gyventojai ==',
		'files': [(VILEJKA_STANKIEVIC, 'Stankevičių šeima prie savo medinio namo Liubčoje, Vileikos apskrityje (1937–1939)')],
		'summary': 'Pridėta tarpukario Vileikos krašto šeimos nuotrauka (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Вілейський район',
		'anchor': '== Адміністративний поділ ==',
		'files': [(VILEJKA_STANKIEVIC, 'Родина Станкевичів на ґанку свого дому в селі Любча Вілейського повіту (1937—1939)')],
		'summary': 'Додано міжвоєнну фотографію родини з Вілейщини (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Rejon wilejski',
		'anchor': '== Media ==',
		'position': 'before',
		'files': [(VILEJKA_STANKIEVIC, 'Rodzina Stankiewiczów na ganku drewnianego domu w Lubczy w powiecie wilejskim (1937–1939)')],
		'summary': 'Dodano międzywojenne zdjęcie z powiatu wilejskiego (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Wilejka',
		'anchor': '== Geschichte ==',
		'files': [(VILEJKA_BERMAN, 'Halina Uszinowitsch mit Freundinnen im Fotostudio von Berka Berman in Wilejka (1937)')],
		'summary': 'Zwischenkriegsaufnahme (1937) aus dem Fotostudio B. Berman in Wilejka ergänzt (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Vileika',
		'anchor': '== Istorija ==',
		'files': [(VILEJKA_BERMAN, 'Halina Ustinovič su draugėmis Berkos Bermano fotoateljė Vileikoje (1937)')],
		'summary': 'Pridėta 1937 m. tarpukario Vileikos nuotrauka (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Вілейка',
		'anchor': '== Історія ==',
		'files': [(VILEJKA_BERMAN, 'Галина Устинович із подругами у вілейському фотоательє Б. Бермана (1937)')],
		'summary': 'Додано міжвоєнну фотографію з Вілейки 1937 року (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Вялейка',
		'anchor': '== Гісторыя ==',
		'files': [(VILEJKA_BERMAN, 'Галіна Ўсьціновіч зь сяброўкамі ў вялейскім фотаатэлье Беркі Бермана (1937)')],
		'summary': 'Дададзены міжваенны вялейскі студыйны фотаздымак Б. Бермана 1937 г. (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Vileyka',
		'anchor': '==History==',
		'files': [(VILEJKA_BERMAN, 'Young women photographed at Berka Berman\'s studio in Vileyka, Second Polish Republic (1937, Vileyka Local History Museum)')],
		'summary': 'Added 1937 interwar Vileyka studio photograph by Berka Berman (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Wilejka (miasto)',
		'anchor': '== Historia ==',
		'files': [(VILEJKA_BERMAN, 'Halina Ustinowicz z przyjaciółkami w zakładzie fotograficznym Berki Bermana w Wilejce (1937)')],
		'summary': 'Dodano międzywojenne zdjęcie z zakładu B. Bermana w Wilejce z 1937 r. (dkmf.by)',
	},
	# --- 9. Kuraniec (682x1024), Kniahinin (1080x1584) & Subacy (1080x1577) (14 articles) ---
	{
		'lang': 'be-tarask',
		'title': 'Куранец',
		'anchor': '== Гісторыя ==',
		'files': [(KURANIEC_PORTRAIT, 'Вера Чабатар зь сяброўкамі ў Куранцы (1930-я гады, Вілейскі краязнаўчы музэй)')],
		'summary': 'Дададзены міжваенны фотаздымак з Куранца (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Kurzeniec',
		'anchor': '== Historia ==',
		'files': [(KURANIEC_PORTRAIT, 'Wiera Czabatar z przyjaciółkami w Kurzeńcu (lata 30. XX wieku)')],
		'summary': 'Dodano międzywojenne zdjęcie z Kurzeńca (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Kuranecas',
		'anchor': '== Istorija ==',
		'files': [(KURANIEC_PORTRAIT, 'Vera Čabatar su draugėmis Kuraneco miestelyje (XX a. 4-asis dešimtmetis)')],
		'summary': 'Pridėta tarpukario Kuraneco nuotrauka (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Куранец',
		'anchor': '== Гісторыя ==',
		'files': [(KURANIEC_PORTRAIT, 'Вера Ігнацьеўна Чабатар з сяброўкамі ў мястэчку Куранец (1930-я гады)')],
		'summary': 'Дададзены міжваенны фотаздымак з мястэчка Куранец (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Куранець',
		'anchor': '== Історія ==',
		'files': [(KURANIEC_PORTRAIT, 'Віра Чеботарь із подругами в містечку Куранець (1930-ті роки)')],
		'summary': 'Додано міжвоєнну фотографію з містечка Куранець (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Княгінін',
		'anchor': '== Гісторыя ==',
		'files': [(KNIAHININ_WEDDING, 'Вясельны партрэт Антона і Ніны Антоновічаў зь вёскі Княгінін (1930-я гады)')],
		'summary': 'Дададзены міжваенны вясельны фотаздымак з Княгініна (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Kniahinin (obwód miński)',
		'anchor': '== Historia ==',
		'files': [(KNIAHININ_WEDDING, 'Portret ślubny Antoniego i Niny Antonowiczów z Kniahinina w powiecie wilejskim (lata 30. XX wieku)')],
		'summary': 'Dodano międzywojenne zdjęcie ślubne z Kniahinina (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Kniahininas',
		'anchor': '== Istorija ==',
		'files': [(KNIAHININ_WEDDING, 'Antono ir Ninos Antonovičių vestuvių portretas iš Kniahinino (XX a. 4-asis dešimtmetis)')],
		'summary': 'Pridėta tarpukario Kniahinino vestuvių nuotrauka (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Knyahinin',
		'anchor': '==References==',
		'position': 'before',
		'files': [(KNIAHININ_WEDDING, 'Interwar wedding portrait of Anton and Nina Antonovičy from Kniahinin, Viliejka County (1930s, Vileyka Museum)')],
		'summary': 'Added 1930s wedding portrait from Knyahinin (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Княгинин (Мядельський район)',
		'anchor': '== Джерела ==',
		'position': 'before',
		'files': [(KNIAHININ_WEDDING, 'Весільний портрет Антона і Ніни Антоновичів із Княгинина (1930-ті роки)')],
		'summary': 'Додано міжвоєнний весільний портрет із Княгинина (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Субачы (Ваўкавыскі раён)',
		'anchor': '== Гісторыя ==',
		'files': [(SUBACY_WEDDING, 'Вясельны партрэт Мікалая і Юзэфы Будзько з вёскі Субачы Ваўкавыскага павета (1934)')],
		'summary': 'Дададзены вясельны фотаздымак 1934 г. з вёскі Субачы (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Субачы (Гарадзенская вобласьць)',
		'anchor': '== Гісторыя ==',
		'files': [(SUBACY_WEDDING, 'Вясельны партрэт Мікалая і Юзэфы Будзько зь вёскі Субачы Ваўкавыскага павету (1934)')],
		'summary': 'Дададзены вясельны фотаздымак 1934 году з Субачоў (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Субочи (Гродненская область)',
		'anchor': '== История ==',
		'files': [(SUBACY_WEDDING, 'Свадебный портрет Николая и Юзефы Будзько из деревни Субочи Волковысского повета (1934)')],
		'summary': 'Добавлена свадебная фотография 1934 года из деревни Субочи (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Subacze',
		'anchor': '== Przypisy ==',
		'position': 'before',
		'files': [(SUBACY_WEDDING, 'Portret ślubny Mikołaja i Józefy Budźków z Subaczy w powiecie wołkowyskim (1934)')],
		'summary': 'Dodano archiwalne zdjęcie ślubne z 1934 roku z Subaczy (dkmf.by)',
	},
	# --- 10. Valozyn District & Border Protection Corps (1232x800 px, 6 articles) ---
	{
		'lang': 'be-tarask',
		'title': 'Валожынскі раён',
		'anchor': '== Гісторыя ==',
		'files': [(IVIANIEC_CAR, 'Польскія вайскоўцы, вершнік і жыхары ля аўтамабіля ў Івянцы (міжваенны час, Івянецкі музэй традыцыйнай культуры)')],
		'summary': 'Дададзены міжваенны фотаздымак з Івянца (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Rajon Waloschyn',
		'anchor': '== Geschichte ==',
		'files': [(IVIANIEC_CAR, 'Polnische Offiziere, ein Reiter und Zivilisten mit Tourenwagen in Iwjanez (1920–1939)')],
		'summary': 'Zwischenkriegsaufnahme aus Iwjanez (Rajon Waloschyn) ergänzt (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Valažino rajonas',
		'anchor': '== Istorija ==',
		'files': [(IVIANIEC_CAR, 'Lenkijos karininkai, raitelis ir gyventojai prie automobilio Ivianece (1920–1939)')],
		'summary': 'Pridėta tarpukario Ivianeco nuotrauka (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Rejon wołożyński',
		'anchor': '== Położenie ==',
		'files': [(IVIANIEC_CAR, 'Oficerowie Wojska Polskiego, jeździec i cywile przy samochodzie w Iwieńcu (dwudziestolecie międzywojenne)')],
		'summary': 'Dodano międzywojenne zdjęcie z Iwieńca w rejonie wołożyńskim (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Воложинський район',
		'anchor': '== Географія ==',
		'files': [(IVIANIEC_CAR, 'Польські військові, вершник і цивільні біля автомобіля в Івенці (1920—1939)')],
		'summary': 'Додано міжвоєнну фотографію з Івенця (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Grenzschutzkorps der polnischen Armee',
		'anchor': '== Befehlshaber ==',
		'position': 'before',
		'files': [(IVIANIEC_CAR, 'Polnische Offiziere, Reiter und Zivilisten am KOP-Standort Iwjanez in den 1920er–1930er Jahren')],
		'summary': 'Historische Aufnahme aus dem KOP-Grenzort Iwjanez ergänzt (dkmf.by)',
	},
	# --- 11. Alaksandar Cvikievic & Zdanovicy 1926 (720x960 px, 8 articles) ---
	{
		'lang': 'be',
		'title': 'Аляксандр Іванавіч Цвікевіч',
		'anchor': '== Біяграфія ==',
		'files': [(ZDANOVICY_CVIKIEVIC, 'Аляксандр Цвікевіч (сядзіць першы злева) з Якубам Коласам, Янкам Купалам і роднымі ў Ждановічах пад Мінскам (1926)')],
		'summary': 'Дададзены фотаздымак 1926 г. А. Цвікевіча з Коласам і Купалам у Ждановічах (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Цвикевич, Александр Иванович',
		'anchor': '== Биография ==',
		'files': [(ZDANOVICY_CVIKIEVIC, 'Александр Цвикевич (сидит первый слева) с Якубом Коласом, Янкой Купалой и близкими в Ждановичах под Минском (1926)')],
		'summary': 'Добавлена фотография 1926 г. А. Цвикевича с Якубом Коласом и Янкой Купалой (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Alaksandr Cwikiewicz',
		'anchor': '== Życiorys ==',
		'files': [(ZDANOVICY_CVIKIEVIC, 'Alaksandr Cwikiewicz (siedzi pierwszy z lewej) z Jakubem Kołasem, Janką Kupałą i rodziną w Żdanowiczach pod Mińskiem (1926)')],
		'summary': 'Dodano zdjęcie A. Cwikiewicza z Kołasem i Kupałą z 1926 roku (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Цвікевич Олександр Іванович',
		'anchor': '== Біографія ==',
		'files': [(ZDANOVICY_CVIKIEVIC, 'Олександр Цвікевич (сидить перший ліворуч) із Якубом Коласом і Янкою Купалою в Ждановичах під Мінськом (1926)')],
		'summary': 'Додано фотографію 1926 року О. Цвікевича з Коласом і Купалою (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Zhdanovichy, Minsk district',
		'anchor': '==References==',
		'position': 'before',
		'files': [(ZDANOVICY_CVIKIEVIC, 'Belarusian poets Yakub Kolas and Yanka Kupala with statesman Alaksandar Ćvikievič and family at a thatched cottage in Ždanovičy (1926)')],
		'summary': 'Added 1926 photograph of Kolas, Kupala and Cvikievic in Zhdanovichy (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Ždanovičai',
		'anchor': '== Istorija ==',
		'files': [(ZDANOVICY_CVIKIEVIC, 'Jakubas Kolasas, Janka Kupala ir Aleksandras Cvikevičius Ždanovičiuose (1926)')],
		'summary': 'Pridėta 1926 m. Ždanovičių nuotrauka su J. Kolasu ir J. Kupala (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Żdanowicze (rejon miński)',
		'anchor': '== Przypisy ==',
		'position': 'before',
		'files': [(ZDANOVICY_CVIKIEVIC, 'Jakub Kołas, Janka Kupała i Alaksandr Cwikiewicz z rodziną na letnisku w Żdanowiczach (1926)')],
		'summary': 'Dodano archiwalne zdjęcie z 1926 roku ze Żdanowicz (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Ждановичи (Минский район)',
		'anchor': '== История ==',
		'files': [(ZDANOVICY_CVIKIEVIC, 'Якуб Колас, Янка Купала и Александр Цвикевич на летнем отдыхе в Ждановичах (1926)')],
		'summary': 'Добавлена фотография 1926 года Коласа и Купалы в Ждановичах (dkmf.by)',
	},
	# --- 12. Rudnia Nisimkavickaja / Cacersk (1243x1749), Vialikija Haradziacicy (1473x1832), Tambov (1401x2093), Drazdovic (524x800) (9 articles) ---
	{
		'lang': 'be',
		'title': 'Рудня Нісімкавіцкая',
		'anchor': '== Вядомыя ўраджэнцы і жыхары ==',
		'position': 'before',
		'files': [(RUDNIA_HULEVIC, 'Сям’я Гулевіч з вёскі Рудня Нісімкавіцкая ў зімовым адзенні (1930, Чачэрскі гісторыка-этнаграфічны музей)')],
		'summary': 'Дададзены архіўны фотаздымак 1930 г. з Рудні Нісімкавіцкай (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Рудня-Нисимковичская',
		'anchor': '== История ==',
		'files': [(RUDNIA_HULEVIC, 'Семья Гулевич из деревни Рудня-Нисимковичская (1930 год, Чечерский историко-этнографический музей)')],
		'summary': 'Добавлена фотография 1930 года семьи Гулевич из Рудни-Нисимковичской (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Chachersk district',
		'anchor': '==References==',
		'position': 'before',
		'files': [(RUDNIA_HULEVIC, 'Hulevič family of Rudnia Nisimkavičskaja in winter coats (1930, Chachersk Historical and Ethnographic Museum)')],
		'summary': 'Added 1930 archival family photograph from Chachersk District (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Čačersko rajonas',
		'anchor': '== Gyvenvietės ==',
		'position': 'before',
		'files': [(RUDNIA_HULEVIC, 'Hulevičių šeima iš Rudnia Nisimkavičskajos kaimo Čačersko rajone (1930)')],
		'summary': 'Pridėta 1930 m. Čačersko rajono archyvinė nuotrauka (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Вялікія Гарадзяцічы',
		'anchor': '== Насельніцтва ==',
		'files': [(HARADZIACICY_BRYLIOU, 'Сям’я ваеннага ўрача Л. Г. Брылёва — жыхара Вялікіх Гарадзяцічаў (1914, Любанскі музей народнай славы)')],
		'summary': 'Дададзены архіўны фотаздымак 1914 г. з Вялікіх Гарадзяцічаў (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Вялікія Гарадзяцічы',
		'anchor': '== Насельніцтва ==',
		'files': [(HARADZIACICY_BRYLIOU, 'Сям’я вайсковага лекара Л. Г. Брылёва зь Вялікіх Гарадзяцічаў (1914)')],
		'summary': 'Дададзены архіўны фотаздымак 1914 году зь Вялікіх Гарадзяцічаў (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Тамбовська губернія',
		'anchor': '== Історія ==',
		'files': [(TAMBOV_BROTHERS, 'Кабінетний портрет братів Павла (священника) та Іоїля (офіцера) Сосновських, Тамбовська губернія (1908)')],
		'summary': 'Додано архівний кабінетний портрет 1908 року з Тамбовської губернії (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Тамбоўская губерня',
		'anchor': '== Гісторыя ==',
		'files': [(TAMBOV_BROTHERS, 'Браты Павел і Іаіль Сасноўскія — кабінетны партрэт 1908 года з Тамбоўскай губерні (Вілейскі краязнаўчы музей)')],
		'summary': 'Дададзены архіўны кабінетны партрэт 1908 года з Тамбоўскай губерні (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Дроздович Йосип Нарцисович',
		'anchor': '== Біографія ==',
		'files': [(JAZEP_DRAZDOVIC, 'Язеп Дроздович у Новогрудку (1928)')],
		'summary': 'Додано портрет Язепа Дроздовича 1928 року з Вікісховища',
	},
]


def verify_commons_dimensions(commons_site: Any, filenames: list[str]) -> dict[str, tuple[int, int]]:
	'''Query Commons imageinfo for all target files and assert long edge >= MIN_LONG_EDGE_PX.'''
	dims: dict[str, tuple[int, int]] = {}
	unique = sorted(set(filenames))
	for i in range(0, len(unique), 30):
		chunk = [f'File:{f}' for f in unique[i:i + 30]]
		res = commons_site.simple_request(
			action='query',
			titles='|'.join(chunk),
			prop='imageinfo',
			iiprop='size',
		).submit()
		for p in res['query']['pages'].values():
			if 'missing' in p:
				raise RuntimeError(f'Missing Commons file: {p["title"]}')
			ii = p['imageinfo'][0]
			w, h = int(ii['width']), int(ii['height'])
			if max(w, h) < MIN_LONG_EDGE_PX:
				raise RuntimeError(f'File below {MIN_LONG_EDGE_PX}px minimum: {p["title"]} ({w}x{h})')
			dims[p['title'].removeprefix('File:')] = (w, h)
	return dims


def main() -> None:
	'''Dry-run or apply Wave 19 high-resolution Wikipedia embeds across 8 languages.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	all_files = [f for e in EDITS for f, _ in e['files']]
	dims = verify_commons_dimensions(commons_site, all_files)
	print(f'Verified {len(dims)} distinct high-resolution Commons files (>= {MIN_LONG_EDGE_PX}px):', flush=True)
	for fn, (w, h) in sorted(dims.items()):
		print(f'  {w:4d}x{h:<4d} | {fn}', flush=True)

	receipts_path = Path('wikipedia_wave19_receipts.json')
	receipts: list[dict[str, Any]] = (
		json.loads(receipts_path.read_text(encoding='utf-8'))
		if receipts_path.exists() and not dry_run
		else []
	)
	done_keys = {(r['lang'], r['title']) for r in receipts if r.get('status') in ('embedded', 'already_present')}

	sites: dict[str, Any] = {}
	total = len(EDITS)
	for pos, edit in enumerate(EDITS, 1):
		lang = edit['lang']
		title = edit['title']
		anchor = edit['anchor']
		position = edit.get('position', 'after')
		key = (lang, title)

		if not dry_run and key in done_keys:
			print(f'[{pos}/{total}] Already done: {lang}:{title}', flush=True)
			continue

		if lang not in sites:
			sites[lang] = pywikibot.Site(lang, 'wikipedia')
		page = pywikibot.Page(sites[lang], title)
		if not page.exists():
			raise RuntimeError(f'Missing Wikipedia page: {lang}:{title}')
		if page.isRedirectPage():
			raise RuntimeError(f'Redirect Wikipedia page: {lang}:{title} -> {page.getRedirectTarget()}')
		text = page.text

		new_blocks = []
		already_all = True
		for fn, caption in edit['files']:
			if fn in text or fn.replace(' ', '_') in text:
				continue
			already_all = False
			new_blocks.append(f'[[File:{fn}|thumb|{caption}]]')

		if already_all:
			print(f'[{pos}/{total}] Already present: {lang}:{title}', flush=True)
			if not dry_run:
				receipts.append({'lang': lang, 'title': title, 'status': 'already_present'})
				receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			continue

		idx = text.find(anchor)
		if idx == -1:
			raise RuntimeError(f'Anchor {anchor!r} not found in {lang}:{title}')

		insert_str = '\n'.join(new_blocks)
		if position == 'before':
			new_text = text[:idx] + insert_str + '\n\n' + text[idx:]
		else:
			end_of_anchor = idx + len(anchor)
			new_text = text[:end_of_anchor] + '\n' + insert_str + text[end_of_anchor:]

		if dry_run:
			print(f'[{pos}/{total}] DRY-RUN OK: {lang}:{title} ({position} {anchor!r}) +{len(new_blocks)} img', flush=True)
			continue

		page.text = new_text
		page.save(summary=edit['summary'], minor=False)
		receipts.append({
			'lang': lang,
			'title': title,
			'anchor': anchor,
			'position': position,
			'files': [f for f, _ in edit['files']],
			'status': 'embedded',
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{pos}/{total}] EMBEDDED {lang}:{title} (+{len(new_blocks)})', flush=True)
		time.sleep(0.8)

	mode = 'DRY-RUN' if dry_run else 'LIVE'
	print(f'WIKIPEDIA WAVE 19 {mode} COMPLETE: {total}/{total} OK!', flush=True)


if __name__ == '__main__':
	main()
