'''Embed high-resolution (>=800px) Batches 51-55 artifacts across 8 Wikipedia languages (Wave 11).

Strict quality gates enforced in code:
1. Every embedded file is verified live on Commons to exist AND have `max(width, height) >= 800` px.
2. Every embed uses universal `|thumb|` markup (never Latin `|mini|` on Cyrillic wikis).
3. Targets 63 low-image-count articles across `be`, `be-tarask`, `ru`, `pl`, `uk`, `en`, `de`, and `lt`.

Supports `--dry-run` (checks live Commons dimensions + page anchors) and incremental receipts in
`wikipedia_wave11_receipts.json`.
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
	# --- 1. 1558 Aldus Manutius Venice Orationes XII (1200x900) ---
	{
		'lang': 'en',
		'title': 'Aldine Press',
		'anchor': '==Publications==',
		'files': [('Girolamo Falletti - Orationes XII (Venice, Aldus Manutius, 1558) title page spread - Polotsk Museum-Reserve.jpg', 'Title page of Girolamo Falletti\'s "Orationes XII" printed by the Aldine Press in Venice (1558), showing the anchor-and-dolphin printer\'s mark (Polotsk National Historical and Cultural Museum-Reserve)')],
		'summary': 'Added 1558 Aldine Press title page spread from Polotsk Museum-Reserve (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Aldinen',
		'anchor': '== Geschichte ==',
		'files': [('Girolamo Falletti - Orationes XII (Venice, Aldus Manutius, 1558) title page spread - Polotsk Museum-Reserve.jpg', 'Titelblatt von Girolamo Fallettis „Orationes XII“ (Venedig, Offizin Aldus Manutius, 1558) mit Anker-und-Delphin-Druckermarke')],
		'summary': 'Titelblatt einer Aldine von 1558 (Orationes XII) ergänzt (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Дом Альда',
		'anchor': '== История издательства ==',
		'files': [('Girolamo Falletti - Orationes XII (Venice, Aldus Manutius, 1558) title page spread - Polotsk Museum-Reserve.jpg', 'Титульный лист издания Дома Альда «Orationes XII» Джироламо Фаллетти (Венеция, 1558, Полоцкий музей-заповедник)')],
		'summary': 'Добавлен титульный лист издания Дома Альда 1558 года (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Нацыянальны Полацкі гісторыка-культурны музей-запаведнік',
		'anchor': '== Гісторыя ==',
		'files': [('Girolamo Falletti - Orationes XII (Venice, Aldus Manutius, 1558) title page spread - Polotsk Museum-Reserve.jpg', 'Старадрук «Orationes XII» Джыралама Фалеці (Венецыя, друкарня Альдаў, 1558) са збору Полацкага музея-запаведніка')],
		'summary': 'Дададзены венецыянскі старадрук 1558 г. са збору музея (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Национальный Полоцкий историко-культурный музей-заповедник',
		'anchor': '== Фонды ==',
		'files': [('Girolamo Falletti - Orationes XII (Venice, Aldus Manutius, 1558) title page spread - Polotsk Museum-Reserve.jpg', 'Старопечатная книга «Orationes XII» Джироламо Фаллетти (Венеция, типография Альдов, 1558) из фондов музея-заповедника')],
		'summary': 'Добавлено старопечатное издание 1558 г. из фондов музея (dkmf.by)',
	},

	# --- 2. 1574 Ivan Fedorov Lviv Apostol (800x533) & 1609 Mineya (1920x1281) ---
	{
		'lang': 'be-tarask',
		'title': 'Іван Фёдараў',
		'anchor': '== Біяграфія ==',
		'files': [('Ivan Fedorov - Lviv Apostol (1574) Saint Luke woodcut and opening spread - Vetka Museum.jpg', 'Разварот львоўскага «Апостала» Івана Фёдарава (1574) з гравюрай апостала Лукі (Веткаўскі музэй)')],
		'summary': 'Дададзены разварот львоўскага «Апостала» 1574 г. (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Iwan Fedorowicz',
		'anchor': '== Życiorys ==',
		'files': [('Ivan Fedorov - Lviv Apostol (1574) Saint Luke woodcut and opening spread - Vetka Museum.jpg', 'Rozkładówka lwowskiego „Apostoła” Iwana Fedorowicza z 1574 r. z drzeworytem św. Łukasza (Muzeum w Wietce)')],
		'summary': 'Dodano rozkładówkę lwowskiego Apostoła z 1574 roku (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Ivan Fyodorov (printer)',
		'anchor': '==Publications==',
		'files': [('Ivan Fedorov - Lviv Apostol (1574) Saint Luke woodcut and opening spread - Vetka Museum.jpg', 'Opening spread of Ivan Fyodorov\'s 1574 Lviv Apostol showing the woodcut of Saint Luke (Vetka Museum of Old Believers and Belarusian Traditions)')],
		'summary': 'Added 1574 Lviv Apostol spread from Vetka Museum (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Iwan Fjodorow',
		'anchor': '== Leben ==',
		'files': [('Ivan Fedorov - Lviv Apostol (1574) Saint Luke woodcut and opening spread - Vetka Museum.jpg', 'Doppelseite aus Iwan Fjodorows Lemberger „Apostol“ (1574) mit Holzschnitt des Evangelisten Lukas')],
		'summary': 'Doppelseite des Lemberger Apostol (1574) ergänzt (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Веткаўскі музей стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава',
		'anchor': '== Экспазіцыя ==',
		'files': [
			('Ivan Fedorov - Lviv Apostol (1574) Saint Luke woodcut and opening spread - Vetka Museum.jpg', 'Львоўскі «Апостал» Івана Фёдарава 1574 года з калекцыі Веткаўскага музея'),
			('Nikita Fofanov - Mineya obshchaya (1609) open spread - Vetka Museum.jpg', '«Мінея агульная» друкара Мікіты Фафанава 1609 года з калекцыі музея'),
		],
		'summary': 'Дададзены старадрукі 1574 і 1609 гг. з экспазіцыі музея (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Ветковский музей старообрядчества и белорусских традиций имени Ф. Г. Шклярова',
		'anchor': '== Экспозиция ==',
		'files': [
			('Ivan Fedorov - Lviv Apostol (1574) Saint Luke woodcut and opening spread - Vetka Museum.jpg', 'Львовский «Апостол» Ивана Фёдорова (1574) в собрании Ветковского музея'),
			('Nikita Fofanov - Mineya obshchaya (1609) open spread - Vetka Museum.jpg', '«Минея общая» печатника Никиты Фофанова (1609) в собрании музея'),
		],
		'summary': 'Добавлены старопечатные книги 1574 и 1609 гг. из собрания музея (dkmf.by)',
	},

	# --- 3. 1591 Andronik Nevezha Triod tsvetnaya (800x533) ---
	{
		'lang': 'ru',
		'title': 'Невежа, Андроник Тимофеевич',
		'anchor': '== Биография ==',
		'files': [('Andronik Nevezha - Triod tsvetnaya (Moscow, 1591) decorated headpiece spread - Vetka Museum.jpg', 'Разворот московской «Триоди цветной» Андроника Невежи (1591, Ветковский музей)')],
		'summary': 'Добавлен разворот Триоди цветной 1591 года (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Невєжа Андроник Тимофійович',
		'anchor': '== Опис видань та праць ==',
		'files': [('Andronik Nevezha - Triod tsvetnaya (Moscow, 1591) decorated headpiece spread - Vetka Museum.jpg', 'Розворот московської «Тріоді цвітної» Андроника Невєжі (1591)')],
		'summary': 'Додано розворот Тріоді цвітної 1591 року (dkmf.by)',
	},

	# --- 4. 1926 Vatslaw Lastowski Historyia Bielaruskaj Knihi (1230x834) ---
	{
		'lang': 'be',
		'title': 'Гісторыя беларускай (крыўскай) кнігі',
		'anchor': '== Афармленне ==',
		'files': [('Vatslaw Lastowski - Historyia Bielaruskaj (Kryuskaj) Knihi (Kaunas, 1926) title spread - Hlybokaye Museum.jpg', 'Тытульны разварот выдання 1926 года (Коўна, са збору Глыбоцкага гісторыка-этнаграфічнага музея)')],
		'summary': 'Дададзены тытульны разварот выдання 1926 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Гісторыя беларускай (крыўскай) кнігі',
		'anchor': '== Афармленьне ==',
		'files': [('Vatslaw Lastowski - Historyia Bielaruskaj (Kryuskaj) Knihi (Kaunas, 1926) title spread - Hlybokaye Museum.jpg', 'Тытульны разварот выданьня 1926 году (Коўна, Глыбоцкі гісторыка-этнаграфічны музэй)')],
		'summary': 'Дададзены тытульны разварот выданьня 1926 году (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Вацлаў Ластоўскі',
		'anchor': '== У навуцы ==',
		'files': [('Vatslaw Lastowski - Historyia Bielaruskaj (Kryuskaj) Knihi (Kaunas, 1926) title spread - Hlybokaye Museum.jpg', 'Тытульны ліст «Гісторыі беларускай (крыўскай) кнігі» Вацлава Ластоўскага (Коўна, 1926)')],
		'summary': 'Дададзены тытульны ліст «Гісторыі беларускай кнігі» 1926 г. (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Вацлаў Ластоўскі',
		'anchor': '== У навуцы ==',
		'files': [('Vatslaw Lastowski - Historyia Bielaruskaj (Kryuskaj) Knihi (Kaunas, 1926) title spread - Hlybokaye Museum.jpg', 'Тытульны аркуш «Гісторыі беларускай (крыўскай) кнігі» (Коўна, 1926)')],
		'summary': 'Дададзены тытульны аркуш выданьня 1926 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Ластовский, Вацлав Устинович',
		'anchor': '== Научная деятельность ==',
		'files': [('Vatslaw Lastowski - Historyia Bielaruskaj (Kryuskaj) Knihi (Kaunas, 1926) title spread - Hlybokaye Museum.jpg', 'Титульный разворот «Истории белорусской (кривской) книги» В. Ластовского (Каунас, 1926, Глубокский музей)')],
		'summary': 'Добавлен титульный разворот издания 1926 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Wacłau Łastouski',
		'anchor': '== Twórczość ==',
		'files': [('Vatslaw Lastowski - Historyia Bielaruskaj (Kryuskaj) Knihi (Kaunas, 1926) title spread - Hlybokaye Museum.jpg', 'Strona tytułowa „Historii białoruskiej (krywskiej) książki” Wacława Łastouskiego (Kowno, 1926)')],
		'summary': 'Dodano stronę tytułową wydania z 1926 roku (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Ластовський Вацлав Устинович',
		'anchor': '== Життєпис ==',
		'files': [('Vatslaw Lastowski - Historyia Bielaruskaj (Kryuskaj) Knihi (Kaunas, 1926) title spread - Hlybokaye Museum.jpg', 'Титульна сторінка «Історії білоруської (кривської) книги» В. Ластовського (Каунас, 1926)')],
		'summary': 'Додано титульну сторінку видання 1926 року (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Vatslaw Lastowski',
		'anchor': '== Notable works ==',
		'files': [('Vatslaw Lastowski - Historyia Bielaruskaj (Kryuskaj) Knihi (Kaunas, 1926) title spread - Hlybokaye Museum.jpg', 'Title spread of Vatslaw Lastowski\'s "History of the Belarusian (Kryvian) Book" (Kaunas, 1926, Hlybokaye Museum)')],
		'summary': 'Added 1926 Kaunas title spread of History of the Belarusian Book (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Wazlau Justynawitsch Lastouski',
		'anchor': '== Leben ==',
		'files': [('Vatslaw Lastowski - Historyia Bielaruskaj (Kryuskaj) Knihi (Kaunas, 1926) title spread - Hlybokaye Museum.jpg', 'Titelseite der „Geschichte des belarussischen (krywitschen) Buches“ von Wazlau Lastouski (Kaunas, 1926)')],
		'summary': 'Titelseite der Ausgabe von 1926 ergänzt (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Vaclovas Lastauskis',
		'anchor': '== Bibliografija ==',
		'files': [('Vatslaw Lastowski - Historyia Bielaruskaj (Kryuskaj) Knihi (Kaunas, 1926) title spread - Hlybokaye Museum.jpg', 'Vaclovo Lastauskio knygos „Baltarusiškos (kriviškos) knygos istorija“ titulinis puslapis (Kaunas, 1926 m.)')],
		'summary': 'Pridėtas 1926 m. Kauno leidinio titulinis puslapis (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Глубокский историко-этнографический музей',
		'anchor': '== История ==',
		'files': [('Vatslaw Lastowski - Historyia Bielaruskaj (Kryuskaj) Knihi (Kaunas, 1926) title spread - Hlybokaye Museum.jpg', 'Издание «Истории белорусской (кривской) книги» В. Ластовского (Каунас, 1926) из собрания Глубокского музея')],
		'summary': 'Добавлено издание 1926 года из собрания музея (dkmf.by)',
	},

	# --- 5. 1917 Russian Synodal Bible (993x800) & 1902 Arabic Quran Iwye (960x720) ---
	{
		'lang': 'be',
		'title': 'Сінадальны пераклад',
		'anchor': '== Гісторыя стварэння ==',
		'files': [('Russian Synodal Bible 13th edition (1917) open spread - Mazyr Museum.jpg', 'Разварот 13-га выдання рускай Сінадальнай Бібліі (1917, Мазырскі аб’яднаны краязнаўчы музей)')],
		'summary': 'Дададзены разварот Сінадальнай Бібліі 1917 г. (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Синодальный перевод',
		'anchor': '== История перевода ==',
		'files': [('Russian Synodal Bible 13th edition (1917) open spread - Mazyr Museum.jpg', 'Разворот 13-го издания Библии в Синодальном переводе (1917, Мозырский краеведческий музей)')],
		'summary': 'Добавлен разворот 13-го издания Синодальной Библии 1917 г. (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Przekład synodalny',
		'anchor': '== Historia ==',
		'files': [('Russian Synodal Bible 13th edition (1917) open spread - Mazyr Museum.jpg', 'Rozkładówka 13. wydania rosyjskiej Biblii synodalnej z 1917 roku (Muzeum w Mozyrzu)')],
		'summary': 'Dodano rozkładówkę 13. wydania Biblii synodalnej z 1917 r. (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Russian Synodal Bible',
		'anchor': '==History==',
		'files': [('Russian Synodal Bible 13th edition (1917) open spread - Mazyr Museum.jpg', 'Open spread of the 1917 13th edition of the Russian Synodal Bible (Mazyr United Local Lore Museum)')],
		'summary': 'Added 1917 13th edition spread of the Russian Synodal Bible (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Беларускія татары',
		'anchor': '== Культура беларускіх татар ==',
		'files': [('Printed Arabic Quran (1902) open spread - Iwye Museum of National Cultures.jpg', 'Друкаваны Каран 1902 года на арабскай мове з калекцыі Іўеўскага музея нацыянальных культур')],
		'summary': 'Дададзены Каран 1902 г. з Іўеўскага музея нацыянальных культур (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Беларускія татары',
		'anchor': '== Гісторыя ==',
		'files': [('Printed Arabic Quran (1902) open spread - Iwye Museum of National Cultures.jpg', 'Друкаваны Каран 1902 году са збору Іўеўскага музэю нацыянальных культур')],
		'summary': 'Дададзены Каран 1902 г. з Іўеўскага музэю (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Lipka-Tataren',
		'anchor': '== Geschichte ==',
		'files': [('Printed Arabic Quran (1902) open spread - Iwye Museum of National Cultures.jpg', 'Gedruckter arabischer Koran von 1902 aus dem Museum der Nationalkulturen in Iuje')],
		'summary': 'Arabischen Koran von 1902 aus dem Museum Iuje ergänzt (dkmf.by)',
	},

	# --- 6. High-Res Official State Documents (Batch 55, 842px-1500px) ---
	{
		'lang': 'be',
		'title': 'Вярхоўны Савет БССР',
		'anchor': '== Гісторыя ==',
		'files': [('Supreme Soviet of the BSSR Deputy Free-Travel Pass No. 272 (1947) - Minsk Regional Museum.jpg', 'Пасведчанне № 272 да дэпутацкага білета Вярхоўнага Савета БССР (1947, Мінскі абласны краязнаўчы музей)')],
		'summary': 'Дададзена пасведчанне дэпутата Вярхоўнага Савета БССР 1947 г. (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Вярхоўны Савет Беларускай Савецкай Сацыялістычнай Рэспублікі',
		'anchor': '== Статус, склад і парадак фармаваньня ==',
		'files': [('Supreme Soviet of the BSSR Deputy Free-Travel Pass No. 272 (1947) - Minsk Regional Museum.jpg', 'Пасьведчаньне № 272 да дэпутацкага білету Вярхоўнага Савету БССР (1947)')],
		'summary': 'Дададзена пасьведчаньне дэпутата Вярхоўнага Савету БССР 1947 г. (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Верховный Совет Белорусской ССР',
		'anchor': '== История ==',
		'files': [('Supreme Soviet of the BSSR Deputy Free-Travel Pass No. 272 (1947) - Minsk Regional Museum.jpg', 'Удостоверение № 272 к депутатскому билету Верховного Совета БССР (1947, Минский областной краеведческий музей)')],
		'summary': 'Добавлено удостоверение к депутатскому билету ВС БССР 1947 г. (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Rada Najwyższa Białoruskiej Socjalistycznej Republiki Radzieckiej',
		'anchor': '== Historia ==',
		'files': [('Supreme Soviet of the BSSR Deputy Free-Travel Pass No. 272 (1947) - Minsk Regional Museum.jpg', 'Zaświadczenie nr 272 do legitymacji deputowanego Rady Najwyższej BSRR (1947)')],
		'summary': 'Dodano zaświadczenie deputowanego Rady Najwyższej BSRR z 1947 r. (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Госстрах СССР',
		'anchor': '== Деятельность Госстраха СССР ==',
		'files': [('Gosstrakh USSR BSSR mandatory agricultural insurance policy No. 18-20 (1947) - Baranavichy Museum.jpg', 'Страховое свидетельство Госстраха СССР по обязательному страхованию в БССР (1947, Барановичский краеведческий музей)')],
		'summary': 'Добавлено страховое свидетельство Госстраха СССР 1947 г. (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Держстрах СРСР',
		'anchor': '== Діяльність Держстраху СРСР ==',
		'files': [('Gosstrakh USSR BSSR mandatory agricultural insurance policy No. 18-20 (1947) - Baranavichy Museum.jpg', 'Страхове свідоцтво Держстраху СРСР 1947 року (Барановицький краєзнавчий музей)')],
		'summary': 'Додано страхове свідоцтво Держстраху СРСР 1947 р. (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Gosstrakh SSSR',
		'anchor': '==Operations==',
		'files': [('Gosstrakh USSR BSSR mandatory agricultural insurance policy No. 18-20 (1947) - Baranavichy Museum.jpg', '1947 Gosstrakh USSR mandatory agricultural property and livestock insurance certificate issued in the BSSR (Baranavichy Local Lore Museum)')],
		'summary': 'Added 1947 Gosstrakh USSR insurance policy from Baranavichy Museum (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Орденская книжка',
		'anchor': '== Временное удостоверение ==',
		'files': [('USSR Order Book cover for Order of the Patriotic War 1st Class (1985) - Lyuban Museum.jpg', 'Обложка орденской книжки награждённого орденом Отечественной войны I степени (1985, Любанский музей)')],
		'summary': 'Добавлена обложка орденской книжки СССР 1985 г. (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Заслуженный деятель культуры Республики Беларусь',
		'anchor': '== Порядок присвоения ==',
		'files': [('Presidium of the Supreme Soviet of the BSSR Honored Cultural Worker certificate No. 164 (25 November 1977) - Yelsk Museum.jpg', 'Удостоверение № 164 о присвоении почётного звания Заслуженного работника культуры БССР (1977, Ельский музей)')],
		'summary': 'Добавлено удостоверение Заслуженного работника культуры БССР 1977 г. (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Заслужений діяч культури Республіки Білорусь',
		'anchor': '== Порядок присвоєння ==',
		'files': [('Presidium of the Supreme Soviet of the BSSR Honored Cultural Worker certificate No. 164 (25 November 1977) - Yelsk Museum.jpg', 'Посвідчення Заслуженого працівника культури Білоруської РСР (1977)')],
		'summary': 'Додано посвідчення Заслуженого працівника культури БРСР 1977 р. (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Юбілейны медаль «30 гадоў Савецкай Арміі і Флоту»',
		'anchor': '== Апісанне медаля ==',
		'files': [('Jubilee Medal 30 Years of the Soviet Army and Navy official certificate (1948) - Lyuban Museum.jpg', 'Пасведчанне да юбілейнага медаля «30 гадоў Савецкай Арміі і Флоту» (1948, Любанскі музей народнай славы)')],
		'summary': 'Дададзена пасведчанне да медаля 1948 г. (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Юбилейная медаль «30 лет Советской Армии и Флота»',
		'anchor': '== Описание медали ==',
		'files': [('Jubilee Medal 30 Years of the Soviet Army and Navy official certificate (1948) - Lyuban Museum.jpg', 'Удостоверение к юбилейной медали «30 лет Советской Армии и Флота» (1948, Любанский музей)')],
		'summary': 'Добавлено удостоверение к медали 1948 г. (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Medal jubileuszowy „30 lat Armii Radzieckiej i Floty”',
		'anchor': '== Opis odznaki ==',
		'files': [('Jubilee Medal 30 Years of the Soviet Army and Navy official certificate (1948) - Lyuban Museum.jpg', 'Legitymacja medalu jubileuszowego „30 lat Armii Radzieckiej i Floty” z 1948 roku')],
		'summary': 'Dodano legitymację medalu z 1948 r. (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Юбілейны медаль «50 год Перамогі ў Вялікай Айчыннай вайне 1941—1945 гг.»',
		'anchor': '== Прадстаўленне да ўзнагароды і ўзнагароджванне ==',
		'files': [('Republic of Belarus Jubilee Medal 50 Years of Victory 1941-1945 certificate (1995) - Lyuban Museum.jpg', 'Беларускамоўнае пасведчанне да юбілейнага медаля «50 гадоў Перамогі ў Вялікай Айчыннай вайне 1941—1945 гг.» (1995, Любанскі музей)')],
		'summary': 'Дададзена беларускамоўнае пасведчанне да медаля 1995 г. (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Юбилейная медаль «50 лет Победы в Великой Отечественной войне 1941—1945 гг.»',
		'anchor': '== Описание медали ==',
		'files': [('Republic of Belarus Jubilee Medal 50 Years of Victory 1941-1945 certificate (1995) - Lyuban Museum.jpg', 'Удостоверение к медали «50 лет Победы в Великой Отечественной войне 1941—1945 гг.», выданное в Республике Беларусь (1995)')],
		'summary': 'Добавлено удостоверение к медали 1995 г. (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Юбілейны медаль «60 год вызвалення Рэспублікі Беларусь ад нямецка-фашысцкіх захопнікаў»',
		'anchor': '== Прадстаўленне да ўзнагароды і ўзнагароджванне ==',
		'files': [('Republic of Belarus Jubilee Medal 60 Years of Liberation of Belarus interior certificate (2004) - Lyuban Museum.jpg', 'Пасведчанне да юбілейнага медаля «60 год вызвалення Рэспублікі Беларусь ад нямецка-фашысцкіх захопнікаў» (2004, Любанскі музей)')],
		'summary': 'Дададзена пасведчанне да медаля 2004 г. (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Медаль «60 лет освобождения Республики Беларусь от немецко-фашистских захватчиков»',
		'anchor': '== Описание медали ==',
		'files': [('Republic of Belarus Jubilee Medal 60 Years of Liberation of Belarus interior certificate (2004) - Lyuban Museum.jpg', 'Удостоверение к юбилейной медали «60 лет освобождения Республики Беларусь» (2004, Любанский музей)')],
		'summary': 'Добавлено удостоверение к медали 2004 г. (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Юбілейны медаль «60 гадоў Узброеных Сіл СССР»',
		'anchor': '== Апісанне медаля ==',
		'files': [('Jubilee Medal 60 Years of the Armed Forces of the USSR interior certificate (1979) - Lyuban Museum.jpg', 'Пасведчанне да юбілейнага медаля «60 гадоў Узброеных Сіл СССР» (1979, Любанскі музей)')],
		'summary': 'Дададзена пасведчанне да медаля 1979 г. (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Юбилейная медаль «60 лет Вооружённых Сил СССР»',
		'anchor': '== Описание медали ==',
		'files': [('Jubilee Medal 60 Years of the Armed Forces of the USSR interior certificate (1979) - Lyuban Museum.jpg', 'Удостоверение к юбилейной медали «60 лет Вооружённых Сил СССР» (1979, Любанский музей)')],
		'summary': 'Добавлено удостоверение к медали 1979 г. (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Юбілейны медаль «Дваццаць гадоў Перамогі ў Вялікай Айчыннай вайне 1941—1945 гг.»',
		'anchor': '== Апісанне медалю ==',
		'files': [('Jubilee Medal Twenty Years of Victory 1941-1945 certificate cover (1967) - Lyuban Museum.jpg', 'Вокладка пасведчання да юбілейнага медаля «Дваццаць гадоў Перамогі ў Вялікай Айчыннай вайне 1941—1945 гг.» (1967)')],
		'summary': 'Дададзена вокладка пасведчання да медаля 1967 г. (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Medal jubileuszowy „Dwudziestolecia zwycięstwa w Wielkiej Wojnie Ojczyźnianej 1941–1945”',
		'anchor': '== Opis odznaki ==',
		'files': [('Jubilee Medal Twenty Years of Victory 1941-1945 certificate cover (1967) - Lyuban Museum.jpg', 'Okładka legitymacji medalu jubileuszowego „Dwudziestolecia zwycięstwa w Wielkiej Wojnie Ojczyźnianej 1941–1945” (1967)')],
		'summary': 'Dodano okładkę legitymacji medalu z 1967 r. (dkmf.by)',
	},

	# --- 7. High-Res Architectural Landmarks (Batches 51-52, 834px-960px) ---
	{
		'lang': 'be',
		'title': 'Спаса-Ефрасіннеўскі манастыр',
		'anchor': '== Гісторыя ==',
		'files': [('Polotsk St. Euphrosyne Monastery across Polota River high-res postcard (1909) - Hrodna Museum of History of Religion.jpg', 'Спаса-Ефрасіннеўскі манастыр у Полацку з боку ракі Палаты на паштоўцы 1909 г.')],
		'summary': 'Дададзена паштоўка 1909 г. (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Полацкі Спаса-Эўфрасіньнеўскі манастыр',
		'anchor': '== Гісторыя ==',
		'files': [('Polotsk St. Euphrosyne Monastery across Polota River high-res postcard (1909) - Hrodna Museum of History of Religion.jpg', 'Полацкі Спаса-Эўфрасіньнеўскі манастыр на паштоўцы 1909 году')],
		'summary': 'Дададзена паштоўка 1909 г. (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Спасо-Евфросиниевский монастырь',
		'anchor': '== История ==',
		'files': [('Polotsk St. Euphrosyne Monastery across Polota River high-res postcard (1909) - Hrodna Museum of History of Religion.jpg', 'Спасо-Евфросиниевский монастырь в Полоцке со стороны реки Полоты (открытка 1909 г.)')],
		'summary': 'Добавлена открытка 1909 года (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Спасо-Єфросиніївський монастир',
		'anchor': '== Історія ==',
		'files': [('Polotsk St. Euphrosyne Monastery across Polota River high-res postcard (1909) - Hrodna Museum of History of Religion.jpg', 'Спасо-Єфросиніївський монастир у Полоцьку на листівці 1909 року')],
		'summary': 'Додано листівку 1909 року (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Полацкі каледж',
		'anchor': '== Гісторыя ==',
		'files': [('Polotsk Teachers Seminary historical postcard (1915) - Polotsk Museum-Reserve.jpg', 'Будынак Полацкай настаўніцкай семінарыі на паштоўцы 1915 года (Полацкі музей-запаведнік)')],
		'summary': 'Дададзена паштоўка Полацкай настаўніцкай семінарыі 1915 г. (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Полоцкий колледж УО «ВГУ имени П. М. Машерова»',
		'anchor': '== История ==',
		'files': [('Polotsk Teachers Seminary historical postcard (1915) - Polotsk Museum-Reserve.jpg', 'Здание Полоцкой учительской семинарии на открытке 1915 года (Полоцкий музей-заповедник)')],
		'summary': 'Добавлена открытка 1915 года со зданием учительской семинарии (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Сафійскі сабор (Полацак)',
		'anchor': '== Гісторыя ==',
		'files': [('Polotsk Upper Castle and Saint Sophia Cathedral historical postcard (pre-1917) - Polotsk Museum-Reserve.jpg', 'Верхні замак і Сафійскі сабор у Полацку на паштоўцы пачатку XX стагодзьдзя')],
		'summary': 'Дададзена гістарычная паштоўка пачатку XX ст. (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Софийский собор (Полоцк)',
		'anchor': '== Восстановление и последующая история ==',
		'files': [('Polotsk Upper Castle and Saint Sophia Cathedral historical postcard (pre-1917) - Polotsk Museum-Reserve.jpg', 'Верхний замок и Софийский собор в Полоцке на открытке начала XX века (Полоцкий музей-заповедник)')],
		'summary': 'Добавлена историческая открытка начала XX века (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Sobór św. Zofii w Połocku',
		'anchor': '== Historia ==',
		'files': [('Polotsk Upper Castle and Saint Sophia Cathedral historical postcard (pre-1917) - Polotsk Museum-Reserve.jpg', 'Góra Zamkowa i sobór św. Zofii w Połocku na pocztówce z początku XX wieku')],
		'summary': 'Dodano historyczną pocztówkę z początku XX wieku (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Софійський собор (Полоцьк)',
		'anchor': '== Історія ==',
		'files': [('Polotsk Upper Castle and Saint Sophia Cathedral historical postcard (pre-1917) - Polotsk Museum-Reserve.jpg', 'Верхній замок і Софійський собор у Полоцьку на листівці початку XX століття')],
		'summary': 'Додано історичну листівку початку XX століття (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Saint Sophia Cathedral, Polotsk',
		'anchor': '== History ==',
		'files': [('Polotsk Upper Castle and Saint Sophia Cathedral historical postcard (pre-1917) - Polotsk Museum-Reserve.jpg', 'Early 20th-century postcard of Upper Castle hill and Saint Sophia Cathedral in Polotsk (Polotsk Museum-Reserve)')],
		'summary': 'Added early 20th-century postcard of Saint Sophia Cathedral (dkmf.by)',
	},
]


def _format_thumb(lang: str, fname: str, caption: str) -> str:
	'''Format universal |thumb| wikitext for the target Wikipedia language.'''
	prefix = {
		'be': 'Файл',
		'be-tarask': 'Файл',
		'ru': 'Файл',
		'uk': 'Файл',
		'pl': 'Plik',
		'de': 'Datei',
		'lt': 'Vaizdas',
		'en': 'File',
	}.get(lang, 'File')
	return f'[[{prefix}:{fname}|thumb|{caption}]]'


def _verify_commons_resolutions(commons_site: Any, filenames: list[str]) -> dict[str, tuple[int, int]]:
	'''Verify every file exists on Commons and meets MIN_LONG_EDGE_PX.'''
	unique = sorted(set(filenames))
	dims: dict[str, tuple[int, int]] = {}
	for i in range(0, len(unique), 40):
		chunk = [f'File:{fn}' for fn in unique[i:i + 40]]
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
	'''Dry-run resolution & anchor checks or execute live Wikipedia Wave 11 edits.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	all_files = [fn for edit in EDITS for fn, _ in edit['files']]
	dims = _verify_commons_resolutions(commons_site, all_files)
	print(f'Verified {len(dims)} unique Commons files (all >= {MIN_LONG_EDGE_PX}px long edge).', flush=True)

	receipts_path = Path('wikipedia_wave11_receipts.json')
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
	print(f'WIKIPEDIA WAVE 11 {mode} COMPLETE: {total}/{total}', flush=True)


if __name__ == '__main__':
	main()
