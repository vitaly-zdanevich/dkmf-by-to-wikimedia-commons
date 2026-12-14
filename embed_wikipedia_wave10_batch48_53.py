'''Embed Batches 48-53 cultural artifacts across 8 Wikipedia languages (Wave 10).

Covers 80 articles across `be`, `be-tarask`, `ru`, `pl`, `uk`, `en`, `de`, and `lt`:
- 1616 Portrait of Grand Chancellor Lew Sapieha (NHM)
- Uladzimir Karatkevich 1954 Kyiv State University diploma
- Yakub Kolas 1949 Stalin Prize diploma
- Zair Azgur WWII leave certificate & People's Artist of BSSR cover
- Piatrus Brouka 1978 Honored Worker of Science of BSSR certificate
- Ales Bachyla 1938 teacher certificate, Mikhas Kalachynski 1949 mandate,
  Academician Mikhail Matsepura 1962 Lenin Prize diploma, Mikhas Lynkou 1929 portrait
- High-resolution pre-1918 & interwar Belarusian city postcards: Hlybokaye (2K House
  of Podnos), Polotsk, Druya, Orsha, Barysau & Studyanka 1812, Mogilev, Slutsk, Lida,
  Brest Fortress Garrison Church, Minsk Red Church (1909), Vitebsk, Baranavichy, Nesvizh.

Supports `--dry-run` anchor verification and idempotency via `wikipedia_wave10_receipts.json`.
'''

import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR


EDITS: list[dict[str, Any]] = [
	# --- 1. 1616 Portrait of Grand Chancellor Lew Sapieha (Batch 53, 7 langs) ---
	{
		'lang': 'be',
		'title': 'Леў Сапега',
		'anchor': '== Вобраз у мастацтве ==',
		'files': [('Portrait of Grand Chancellor Lew Sapieha aged 60 (1616) - National Historical Museum of Belarus.jpg', 'Партрэт канцлера Льва Сапегі ва ўзросце 60 гадоў (1616, Нацыянальны гістарычны музей Беларусі)')],
		'summary': 'Дададзены партрэт Льва Сапегі 1616 года са збору НГМ РБ (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Леў Сапега',
		'anchor': '== Біяграфія ==',
		'files': [('Portrait of Grand Chancellor Lew Sapieha aged 60 (1616) - National Historical Museum of Belarus.jpg', 'Партрэт Льва Сапегі ва ўзросьце 60 гадоў (1616, Нацыянальны гістарычны музэй Беларусі)')],
		'summary': 'Дададзены партрэт Льва Сапегі 1616 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Сапега, Лев Иванович',
		'anchor': '== Государственные посты ==',
		'files': [('Portrait of Grand Chancellor Lew Sapieha aged 60 (1616) - National Historical Museum of Belarus.jpg', 'Портрет канцлера Льва Сапеги в возрасте 60 лет (1616, Национальный исторический музей Республики Беларусь)')],
		'summary': 'Добавлен портрет Льва Сапеги 1616 года из собрания НИМ РБ (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Lew Sapieha',
		'anchor': '== Życiorys ==',
		'files': [('Portrait of Grand Chancellor Lew Sapieha aged 60 (1616) - National Historical Museum of Belarus.jpg', 'Portret kanclerza Lwa Sapiehy w wieku 60 lat (1616, Narodowe Muzeum Historyczne Białorusi)')],
		'summary': 'Dodano portret Lwa Sapiehy z 1616 roku (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Lew Sapieha',
		'anchor': '== Career and politics ==',
		'files': [('Portrait of Grand Chancellor Lew Sapieha aged 60 (1616) - National Historical Museum of Belarus.jpg', 'Portrait of Grand Chancellor Lew Sapieha at age 60 (1616, National Historical Museum of Belarus)')],
		'summary': 'Added 1616 portrait of Lew Sapieha from National Historical Museum of Belarus (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Lew Sapieha',
		'anchor': '== Leben ==',
		'files': [('Portrait of Grand Chancellor Lew Sapieha aged 60 (1616) - National Historical Museum of Belarus.jpg', 'Porträt von Großkanzler Lew Sapieha im Alter von 60 Jahren (1616, Nationales Historisches Museum von Belarus)')],
		'summary': 'Porträt von Lew Sapieha (1616) aus dkmf.by ergänzt',
	},
	{
		'lang': 'lt',
		'title': 'Leonas Sapiega',
		'anchor': '== Valstybinė veikla ==',
		'files': [('Portrait of Grand Chancellor Lew Sapieha aged 60 (1616) - National Historical Museum of Belarus.jpg', 'LDK kanclerio Leono Sapiegos portretas (1616 m., Baltarusijos nacionalinis istorijos muziejus)')],
		'summary': 'Pridėtas 1616 m. Leono Sapiegos portretas (dkmf.by)',
	},

	# --- 2. Belarusian Literary & Cultural Figures Official State Documents (Batches 48, 52, 53) ---
	{
		'lang': 'be-tarask',
		'title': 'Уладзімер Караткевіч',
		'anchor': '== Біяграфія ==',
		'files': [('Uladzimir Karatkevich Kyiv State University graduation diploma (30 June 1954) - Orsha Museum.jpg', 'Дыплём Кіеўскага дзяржаўнага ўнівэрсытэту Ўладзімера Караткевіча (30 чэрвеня 1954, Музэйны комплекс Аршаншчыны)')],
		'summary': 'Дададзены дыплём Кіеўскага ўнівэрсытэту Ўладзімера Караткевіча 1954 г. (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Короткевич, Владимир Семёнович',
		'anchor': '== Биография ==',
		'files': [('Uladzimir Karatkevich Kyiv State University graduation diploma (30 June 1954) - Orsha Museum.jpg', 'Диплом Киевского государственного университета Владимира Короткевича (30 июня 1954, Оршанский музей)')],
		'summary': 'Добавлен диплом Киевского государственного университета В. Короткевича 1954 г. (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Uładzimir Karatkiewicz',
		'anchor': '== Życiorys ==',
		'files': [('Uladzimir Karatkevich Kyiv State University graduation diploma (30 June 1954) - Orsha Museum.jpg', 'Dyplom ukończenia Uniwersytetu Kijowskiego przez Uładzimira Karatkiewicza (1954, Muzeum w Orszy)')],
		'summary': 'Dodano dyplom ukończenia Uniwersytetu Kijowskiego z 1954 r. (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Короткевич Володимир Семенович',
		'anchor': '== Біографія ==',
		'files': [('Uladzimir Karatkevich Kyiv State University graduation diploma (30 June 1954) - Orsha Museum.jpg', 'Диплом Київського державного університету ім. Т. Г. Шевченка Володимира Короткевича (30 червня 1954)')],
		'summary': 'Додано диплом Київського державного університету В. Короткевича 1954 р. (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Якуб Колас',
		'anchor': '== Узнагароды ==',
		'files': [('Yakub Kolas Stalin Prize Laureate Diploma cover (8 April 1949) - Yakub Kolas Museum.jpg', 'Вокладка дыплома лаўрэата Сталінскай прэміі Якуба Коласа (1949, Літаратурна-мемарыяльны музей Якуба Коласа)')],
		'summary': 'Дададзены дыплом лаўрэата Сталінскай прэміі Якуба Коласа 1949 г. (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Якуб Колас',
		'anchor': '== Творчасьць ==',
		'files': [('Yakub Kolas Stalin Prize Laureate Diploma cover (8 April 1949) - Yakub Kolas Museum.jpg', 'Вокладка дыплёму Сталінскай прэміі Якуба Коласа (1949)')],
		'summary': 'Дададзены дыплём Якуба Коласа 1949 г. (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Заір Ісакавіч Азгур',
		'anchor': '== Узнагароды ==',
		'files': [
			('Peoples Artist of the BSSR official certificate cover of Zair Azgur - Zair Azgur Museum.jpg', 'Пасведчанне Народнага мастака БССР Заіра Азгура (Мемарыяльны музей-майстэрня З. І. Азгура)'),
			('Red Army official WWII leave certificate for sculptor Zair Azgur (1941-1945) - Zair Azgur Museum.jpg', 'Ваеннае пасведчанне Заіра Азгура перыяду Другой сусветнай вайны'),
		],
		'summary': 'Дададзены афіцыйныя пасведчанні Заіра Азгура са збору музея-майстэрні (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Заір Азгур',
		'anchor': '== Узнагароды й ганаровыя званьні ==',
		'files': [('Peoples Artist of the BSSR official certificate cover of Zair Azgur - Zair Azgur Museum.jpg', 'Пасьведчаньне Народнага мастака БССР Заіра Азгура')],
		'summary': 'Дададзена пасьведчаньне Народнага мастака БССР Заіра Азгура (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Азгур, Заир Исаакович',
		'anchor': '== Награды и звания ==',
		'files': [('Peoples Artist of the BSSR official certificate cover of Zair Azgur - Zair Azgur Museum.jpg', 'Удостоверение Народного художника БССР Заира Азгура (Мемориальный музей-мастерская З. И. Азгура)')],
		'summary': 'Добавлено удостоверение Народного художника БССР Заира Азгура (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Пятрусь Броўка',
		'anchor': '== Узнагароды ==',
		'files': [('Honored Worker of Science of the BSSR official certificate for Piatrus Brouka (1978) - Piatrus Brouka Museum.jpg', 'Пасведчанне Заслужанага дзеяча навукі Беларускай ССР Петруся Броўкі (1978, Літаратурны музей Петруся Броўкі)')],
		'summary': 'Дададзена пасведчанне Заслужанага дзеяча навукі БССР Петруся Броўкі 1978 г. (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Пятрусь Броўка',
		'anchor': '== Узнагароды ==',
		'files': [('Honored Worker of Science of the BSSR official certificate for Piatrus Brouka (1978) - Piatrus Brouka Museum.jpg', 'Пасьведчаньне Заслужанага дзеяча навукі БССР Петруся Броўкі (1978)')],
		'summary': 'Дададзена пасьведчаньне Петруся Броўкі 1978 г. (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Бровка, Пётр Устинович',
		'anchor': '== Награды и премии ==',
		'files': [('Honored Worker of Science of the BSSR official certificate for Piatrus Brouka (1978) - Piatrus Brouka Museum.jpg', 'Удостоверение Заслуженного деятеля науки БССР Петруся Бровки (1978, Литературный музей Петруся Бровки)')],
		'summary': 'Добавлено удостоверение Заслуженного деятеля науки БССР П. Бровки 1978 г. (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Алесь Бачыла',
		'anchor': '== Біяграфія ==',
		'files': [('BSSR People Commissariat of Education elementary teacher certificate for poet Ales Bachyla (15 November 1938) - Pukhavichy Museum.jpg', 'Атэстат настаўніка пачатковай школы Алеся Бачылы (15 лістапада 1938, Пухавіцкі краязнаўчы музей)')],
		'summary': 'Дададзены атэстат настаўніка Алеся Бачылы 1938 г. (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Алесь Бачыла',
		'anchor': '== Біяграфія ==',
		'files': [('BSSR People Commissariat of Education elementary teacher certificate for poet Ales Bachyla (15 November 1938) - Pukhavichy Museum.jpg', 'Атэстат настаўніка пачатковай школы Алеся Бачылы (1938)')],
		'summary': 'Дададзены атэстат Алеся Бачылы 1938 г. (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Бачило, Алесь',
		'anchor': '== Биография ==',
		'files': [('BSSR People Commissariat of Education elementary teacher certificate for poet Ales Bachyla (15 November 1938) - Pukhavichy Museum.jpg', 'Аттестат учителя начальной школы Алеся Бачило (15 ноября 1938, Пуховичский краеведческий музей)')],
		'summary': 'Добавлен аттестат учителя Алеся Бачило 1938 г. (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Міхась Калачынскі',
		'anchor': '== Біяграфічныя звесткі ==',
		'files': [('2nd Congress of Soviet Writers of the BSSR delegate mandate for Mikhas Kalachynski (Minsk, June 1949) - Krupki Museum.jpg', 'Мандат дэлегата II з’езда пісьменнікаў БССР Міхася Калачынскага (Мінск, чэрвень 1949, Крупскі музей)')],
		'summary': 'Дададзены мандат дэлегата II з’езда пісьменнікаў БССР М. Калачынскага 1949 г. (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Міхась Калачынскі',
		'anchor': '== Жыцьцяпіс ==',
		'files': [('2nd Congress of Soviet Writers of the BSSR delegate mandate for Mikhas Kalachynski (Minsk, June 1949) - Krupki Museum.jpg', 'Мандат дэлегата II зьезду пісьменьнікаў БССР Міхася Калачынскага (1949)')],
		'summary': 'Дададзены мандат М. Калачынскага 1949 г. (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Мацепуро, Михаил Ефремович',
		'anchor': '== Награды и премии ==',
		'files': [('Lenin Prize Laureate Diploma of BSSR Academician Mikhail Matsepura (22 April 1962) - Mazyr Museum.jpg', 'Диплом лауреата Ленинской премии академика АН БССР М. Е. Мацепуро (22 апреля 1962, Мозырский музей)')],
		'summary': 'Добавлен диплом лауреата Ленинской премии М. Е. Мацепуро 1962 г. (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Гродна',
		'anchor': '== Гісторыя ==',
		'files': [
			('J. L. Szereszewski Tobacco Factory in Hrodna Rozkosz cigarette label (1910) - Hrodna Museum.jpg', 'Этыкетка гродзенскай тытунёвай фабрыкі І. Л. Шарашэўскага «Роскошъ / Rozkosz» (1910, Гродзенскі гісторыка-археалагічны музей)'),
			('Hrodna Kupetskaya Street Ulica Kupiecka pre-1917 postcard - National Historical Museum of Belarus.jpg', 'Купецкая вуліца ў Гродне на паштоўцы пачатку XX ст. (Нацыянальны гістарычны музей Беларусі)'),
		],
		'summary': 'Дададзены этыкетка тытунёвай фабрыкі І. Л. Шарашэўскага 1910 г. і паштоўка Гродна (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Горадня',
		'anchor': '== Гісторыя ==',
		'files': [
			('J. L. Szereszewski Tobacco Factory in Hrodna Papierosy Mocne Arystokratyczne label (1910) - Hrodna Museum.jpg', 'Этыкетка гарадзенскай тытунёвай фабрыкі І. Л. Шарашэўскага (1910, Гарадзенскі гісторыка-археалягічны музэй)'),
			('Hrodna Neman riverfront steamboat Nadbrzezna pre-1914 postcard (A. Fialko pub.) - Baranavichy Museum.jpg', 'Набярэжная Нёмана ў Горадні на паштоўцы пачатку XX ст.'),
		],
		'summary': 'Дададзены этыкетка фабрыкі Шарашэўскага 1910 г. і паштоўка Горадні (dkmf.by)',
	},

	# --- 3. Hlybokaye 2K House of Podnos Trading Row (Batch 51, 5 langs) ---
	{
		'lang': 'be',
		'title': 'Глыбокае',
		'anchor': '== Гісторыя ==',
		'files': [('Hlybokaye Trading Row and House of Podnos 2K historical postcard (1918) - Hlybokaye Museum.jpg', 'Гандлёвы рад і Дом Падноса ў Глыбокім (паштоўка 1918 г., Глыбоцкі гісторыка-этнаграфічны музей)')],
		'summary': 'Дададзена гістарычная паштоўка Глыбокага 1918 г. (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Глыбокае',
		'anchor': '== Гісторыя ==',
		'files': [('Hlybokaye Trading Row and House of Podnos 2K historical postcard (1918) - Hlybokaye Museum.jpg', 'Гандлёвы рад і Дом Падноса ў Глыбокім (паштоўка 1918 г.)')],
		'summary': 'Дададзена гістарычная паштоўка Глыбокага 1918 г. (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Глубокое (город)',
		'anchor': '== История ==',
		'files': [('Hlybokaye Trading Row and House of Podnos 2K historical postcard (1918) - Hlybokaye Museum.jpg', 'Торговый ряд и Дом Подноса в Глубоком (открытка 1918 г., Глубокский историко-этнографический музей)')],
		'summary': 'Добавлена историческая открытка Глубокого 1918 г. (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Глибоке (місто)',
		'anchor': '== Історія ==',
		'files': [('Hlybokaye Trading Row and House of Podnos 2K historical postcard (1918) - Hlybokaye Museum.jpg', 'Торговий ряд у Глибокому на листівці 1918 року')],
		'summary': 'Додано історичну листівку Глибокого 1918 року (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Hlybokaye',
		'anchor': '==History==',
		'files': [('Hlybokaye Trading Row and House of Podnos 2K historical postcard (1918) - Hlybokaye Museum.jpg', 'Trading Row and House of Podnos in Hlybokaye on a 1918 colorized postcard (Hlybokaye Museum)')],
		'summary': 'Added 1918 historical postcard of Hlybokaye Trading Row (dkmf.by)',
	},

	# --- 4. Polotsk High-Res Pre-1925 Postcards (Batch 51, 8 langs) ---
	{
		'lang': 'be',
		'title': 'Полацк',
		'anchor': '== Гісторыя ==',
		'files': [
			('Polotsk wide riverfront panorama postcard Polozk (1917) - Polotsk Museum-Reserve.jpg', 'Панарама Полацка і Сафійскага сабора з Заходняй Дзвіны (паштоўка 1917 г., Полацкі музей-запаведнік)'),
			('Polotsk Teachers Seminary historical postcard (1915) - Polotsk Museum-Reserve.jpg', 'Полацкая настаўніцкая семінарыя на паштоўцы 1915 г.'),
		],
		'summary': 'Дададзены гістарычныя паштоўкі Полацка 1915—1917 гг. (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Полацак',
		'anchor': '== Гісторыя ==',
		'files': [
			('Polotsk wide riverfront panorama postcard Polozk (1917) - Polotsk Museum-Reserve.jpg', 'Панарама Полацку і Сафійскага сабору з Дзьвіны (паштоўка 1917 г.)'),
			('Polotsk Teachers Seminary historical postcard (1915) - Polotsk Museum-Reserve.jpg', 'Полацкая настаўніцкая сэмінарыя на паштоўцы 1915 г.'),
		],
		'summary': 'Дададзены гістарычныя паштоўкі Полацку 1915—1917 гг. (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Полоцк',
		'anchor': '== История ==',
		'files': [('Polotsk wide riverfront panorama postcard Polozk (1917) - Polotsk Museum-Reserve.jpg', 'Панорама Полоцка и Софийского собора со стороны Западной Двины (открытка 1917 г., Полоцкий музей-заповедник)')],
		'summary': 'Добавлена историческая панорамная открытка Полоцка 1917 г. (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Połock',
		'anchor': '== Historia ==',
		'files': [('Polotsk wide riverfront panorama postcard Polozk (1917) - Polotsk Museum-Reserve.jpg', 'Panorama Połocka i Soboru Sofijskiego znad Dźwiny (pocztówka z 1917 r.)')],
		'summary': 'Dodano historyczną pocztówkę z panoramą Połocka z 1917 r. (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Полоцьк',
		'anchor': '== Історія ==',
		'files': [('Polotsk wide riverfront panorama postcard Polozk (1917) - Polotsk Museum-Reserve.jpg', 'Панорама Полоцька на листівці 1917 року')],
		'summary': 'Додано історичну листівку Полоцька 1917 року (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Polotsk',
		'anchor': '==History==',
		'files': [('Polotsk wide riverfront panorama postcard Polozk (1917) - Polotsk Museum-Reserve.jpg', '1917 postcard panorama of Polotsk and Saint Sophia Cathedral across the Western Dvina (Polotsk Museum-Reserve)')],
		'summary': 'Added 1917 panoramic postcard of Polotsk (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Polazk',
		'anchor': '== Geschichte ==',
		'files': [('Polotsk Dvina iron bridge WWI German postcard Blick auf Polozk (1918-1920) - Polotsk Museum-Reserve.jpg', 'Historische Ansichtskarte „Blick auf Polozk“ mit der Düna-Brücke (1918–1920)')],
		'summary': 'Historische Ansichtskarte von Polazk (1918–1920) aus dkmf.by ergänzt',
	},
	{
		'lang': 'lt',
		'title': 'Polockas',
		'anchor': '== Istorija ==',
		'files': [('Polotsk wide riverfront panorama postcard Polozk (1917) - Polotsk Museum-Reserve.jpg', '1917 m. Polocko panorama iš Dauguvos pusės')],
		'summary': 'Pridėtas 1917 m. Polocko atvirukas (dkmf.by)',
	},

	# --- 5. Druya 1909 Dominican Church Postcards (Batches 51 & 52, 6 langs) ---
	{
		'lang': 'be',
		'title': 'Друя',
		'anchor': '== Гісторыя ==',
		'files': [
			('Druya ruins of former Dominican Church pre-1910 postcard (1909) - Hrodna Museum of History of Religion.jpg', 'Руіны былога дамініканскага касцёла ў Друі (паштоўка 1909 г.)'),
			('Druya former Dominican Church baroque facade postcard (1909) - Hrodna Museum of History of Religion.jpg', 'Фасад дамініканскага касцёла ў Друі (паштоўка 1909 г.)'),
		],
		'summary': 'Дададзены гістарычныя паштоўкі Друі 1909 г. (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Друя',
		'anchor': '== Гісторыя ==',
		'files': [('Druya ruins of former Dominican Church pre-1910 postcard (1909) - Hrodna Museum of History of Religion.jpg', 'Руіны былога дамініканскага касьцёлу ў Друі (паштоўка 1909 г.)')],
		'summary': 'Дададзена паштоўка Друі 1909 г. (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Друя',
		'anchor': '== История ==',
		'files': [('Druya ruins of former Dominican Church pre-1910 postcard (1909) - Hrodna Museum of History of Religion.jpg', 'Руины бывшего доминиканского костёла в Друе (открытка 1909 г., Гродненский музей истории религии)')],
		'summary': 'Добавлена открытка Друи 1909 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Druja',
		'anchor': '== Historia ==',
		'files': [('Druya ruins of former Dominican Church pre-1910 postcard (1909) - Hrodna Museum of History of Religion.jpg', 'Ruiny kościoła podominikańskiego w Drui na pocztówce z 1909 r.')],
		'summary': 'Dodano pocztówkę z ruinami kościoła w Drui z 1909 r. (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Druya',
		'anchor': '==History==',
		'files': [('Druya ruins of former Dominican Church pre-1910 postcard (1909) - Hrodna Museum of History of Religion.jpg', '1909 postcard showing ruins of the former Dominican church in Druya')],
		'summary': 'Added 1909 postcard of Druya Dominican church ruins (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Druja',
		'anchor': '== Istorija ==',
		'files': [('Druya ruins of former Dominican Church pre-1910 postcard (1909) - Hrodna Museum of History of Religion.jpg', 'Buvusios dominikonų bažnyčios griuvėsiai Drujoje (1909 m. atvirukas)')],
		'summary': 'Pridėtas 1909 m. Drujos atvirukas (dkmf.by)',
	},

	# --- 6. Orsha, Barysau, Studyanka 1812, Mogilev, Slutsk, Lida, Brest Fortress, Minsk Red Church, Vitebsk, Baranavichy, Nesvizh ---
	{
		'lang': 'be',
		'title': 'Орша',
		'anchor': '== Гісторыя ==',
		'files': [
			('Orsha Moscow-Brest Railway Station pre-1917 postcard - Orsha Museum.jpg', 'Чыгуначны вакзал Маскоўска-Брэсцкай чыгункі ў Оршы (паштоўка пач. XX ст., Аршанскі музей)'),
			('Orsha Petersburgskaya Street and Fire Tower pre-1910 postcard - Orsha Museum.jpg', 'Пецярбургская вуліца і пажарная каланча ў Оршы (паштоўка 1910 г.)'),
		],
		'summary': 'Дададзены гістарычныя паштоўкі Оршы пачатку XX ст. (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Ворша',
		'anchor': '== Гісторыя ==',
		'files': [('Orsha Moscow-Brest Railway Station pre-1917 postcard - Orsha Museum.jpg', 'Чыгуначны вакзал у Воршы на паштоўцы пач. XX ст.')],
		'summary': 'Дададзена гістарычная паштоўка Воршы (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Орша',
		'anchor': '== История ==',
		'files': [('Orsha Moscow-Brest Railway Station pre-1917 postcard - Orsha Museum.jpg', 'Станция Орша Московско-Брестской железной дороги (открытка нач. XX в., Оршанский музей)')],
		'summary': 'Добавлена историческая открытка станции Орша начала XX в. (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Orsza',
		'anchor': '== Historia ==',
		'files': [('Orsha Moscow-Brest Railway Station pre-1917 postcard - Orsha Museum.jpg', 'Dworzec kolejowy w Orszy na pocztówce z początku XX wieku')],
		'summary': 'Dodano przedwojenną pocztówkę dworca kolejowego w Orszy (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Orsha',
		'anchor': '==History==',
		'files': [('Orsha Moscow-Brest Railway Station pre-1917 postcard - Orsha Museum.jpg', 'Orsha station on the Moscow-Brest Railway, pre-1917 postcard (Orsha Museum)')],
		'summary': 'Added pre-1917 postcard of Orsha Railway Station (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Orscha',
		'anchor': '== Geschichte ==',
		'files': [('Orsha Moscow-Brest Railway Station pre-1917 postcard - Orsha Museum.jpg', 'Bahnhof Orscha der Moskau-Brester Eisenbahn auf einer Postkarte vor 1917')],
		'summary': 'Historische Postkarte des Bahnhofs Orscha aus dkmf.by ergänzt',
	},
	{
		'lang': 'lt',
		'title': 'Orša',
		'anchor': '== Istorija ==',
		'files': [('Orsha Moscow-Brest Railway Station pre-1917 postcard - Orsha Museum.jpg', 'Oršos geležinkelio stotis XX a. pr. atviruke')],
		'summary': 'Pridėtas XX a. pr. Oršos geležinkelio stoties atvirukas (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Battle of Berezina',
		'anchor': '==The crossing and battles==',
		'files': [('Barysau Studyanka site of Napoleon 1812 Berezina crossing postcard (1915) - Barysau Museum.jpg', '1915 postcard showing the village of Studyanka near Barysau, site of Napoleon\'s 1812 crossing of the Berezina (Barysau United Museum)')],
		'summary': 'Added 1915 postcard of Studyanka crossing site from Barysau Museum (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Барысаў',
		'anchor': '== Гісторыя ==',
		'files': [
			('Barysau Cathedral Square market carts pre-1917 postcard - Barysau Museum.jpg', 'Саборная плошча ў Барысаве на паштоўцы пачатку XX ст. (Барысаўскі аб’яднаны музей)'),
			('Barysau Prison Castle pre-1917 historical postcard - Barysau Museum.jpg', 'Барысаўскі турэмны замак (паштоўка пачатку XX ст.)'),
		],
		'summary': 'Дададзены гістарычныя паштоўкі Барысава пачатку XX ст. (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Барысаў',
		'anchor': '== Гісторыя ==',
		'files': [('Barysau Cathedral Square market carts pre-1917 postcard - Barysau Museum.jpg', 'Саборная плошча ў Барысаве (паштоўка пачатку XX ст.)')],
		'summary': 'Дададзена гістарычная паштоўка Барысава (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Borysów',
		'anchor': '== Historia ==',
		'files': [('Barysau Cathedral Square market carts pre-1917 postcard - Barysau Museum.jpg', 'Plac Soborowy w Borysowie na pocztówce z początku XX wieku')],
		'summary': 'Dodano historyczną pocztówkę Borysowa z początku XX w. (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Barysaw',
		'anchor': '==History==',
		'files': [('Barysau Cathedral Square market carts pre-1917 postcard - Barysau Museum.jpg', 'Cathedral Square in Barysaw on a pre-1917 postcard (Barysau United Museum)')],
		'summary': 'Added pre-1917 postcard of Barysaw Cathedral Square (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Магілёў',
		'anchor': '== Гісторыя ==',
		'files': [
			('Mogilev St. Joseph Cathedral pre-1910 postcard - Mogilev History Museum.jpg', 'Кафедральны сабор Святога Іосіфа ў Магілёве (паштоўка 1910 г., Музей гісторыі Магілёва)'),
			('Mogilev Theater Square and St. Francis Xavier Church pre-1910 postcard - Mogilev History Museum.jpg', 'Тэатральная плошча ў Магілёве (паштоўка 1910 г.)'),
		],
		'summary': 'Дададзены гістарычныя паштоўкі Магілёва 1910 г. (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Магілёў',
		'anchor': '== Гісторыя ==',
		'files': [('Mogilev St. Joseph Cathedral pre-1910 postcard - Mogilev History Museum.jpg', 'Катэдральны сабор Сьвятога Язэпа ў Магілёве (паштоўка 1910 г.)')],
		'summary': 'Дададзена паштоўка Магілёва 1910 г. (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Могилёв',
		'anchor': '== История ==',
		'files': [('Mogilev St. Joseph Cathedral pre-1910 postcard - Mogilev History Museum.jpg', 'Иосифовский кафедральный собор в Могилёве (открытка 1910 г., Музей истории Могилёва)')],
		'summary': 'Добавлена открытка Иосифовского собора в Могилёве 1910 г. (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Mohylew',
		'anchor': '== Historia ==',
		'files': [('Mogilev Theater Square and St. Francis Xavier Church pre-1910 postcard - Mogilev History Museum.jpg', 'Plac Teatralny w Mohylewie na pocztówce z 1910 r.')],
		'summary': 'Dodano pocztówkę Mohylewa z 1910 r. (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Mogilev',
		'anchor': '== History ==',
		'files': [('Mogilev St. Joseph Cathedral pre-1910 postcard - Mogilev History Museum.jpg', 'St. Joseph Cathedral in Mogilev on a 1910 postcard (Mogilev History Museum)')],
		'summary': 'Added 1910 postcard of St. Joseph Cathedral in Mogilev (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Слуцк',
		'anchor': '== Гісторыя ==',
		'files': [
			('Slutsk Orthodox Theological School pre-1917 postcard - Slutsk Museum.jpg', 'Слуцкае духоўнае вучылішча (паштоўка пач. XX ст., Слуцкі краязнаўчы музей)'),
			('Slutsk Roman Catholic Church pre-1917 postcard - Slutsk Museum.jpg', 'Рыма-каталіцкі касцёл у Слуцку (паштоўка пач. XX ст.)'),
		],
		'summary': 'Дададзены гістарычныя паштоўкі Слуцка пачатку XX ст. (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Слуцак',
		'anchor': '== Гісторыя ==',
		'files': [('Slutsk Orthodox Theological School pre-1917 postcard - Slutsk Museum.jpg', 'Слуцкая духоўная вучэльня (паштоўка пач. XX ст.)')],
		'summary': 'Дададзена гістарычная паштоўка Слуцку (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Слуцк',
		'anchor': '== История ==',
		'files': [('Slutsk Orthodox Theological School pre-1917 postcard - Slutsk Museum.jpg', 'Слуцкое духовное училище на открытке начала XX в. (Слуцкий краеведческий музей)')],
		'summary': 'Добавлена историческая открытка Слуцка начала XX в. (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Słuck',
		'anchor': '== Historia ==',
		'files': [('Slutsk Roman Catholic Church pre-1917 postcard - Slutsk Museum.jpg', 'Kościół rzymskokatolicki w Słucku na pocztówce z początku XX wieku')],
		'summary': 'Dodano historyczną pocztówkę ze Słucka (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Slutsk',
		'anchor': '==History==',
		'files': [('Slutsk Orthodox Theological School pre-1917 postcard - Slutsk Museum.jpg', 'Slutsk Orthodox Theological School on a pre-1917 postcard (Slutsk Museum)')],
		'summary': 'Added pre-1917 postcard of Slutsk (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Ліда',
		'anchor': '== Гісторыя ==',
		'files': [('Lida three-view interwar Polish postcard Suwalska Street and Gediminas Castle (1930-1939) - Lida Museum.jpg', 'Віды Ліды і руін Лідскага замка на міжваеннай паштоўцы 1930-х гг. (Лідскі гісторыка-мастацкі музей)')],
		'summary': 'Дададзена міжваенная паштоўка Ліды 1930-х гг. (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Ліда',
		'anchor': '== Гісторыя ==',
		'files': [('Lida three-view interwar Polish postcard Suwalska Street and Gediminas Castle (1930-1939) - Lida Museum.jpg', 'Віды Ліды і Лідзкага замку на паштоўцы 1930-х гг.')],
		'summary': 'Дададзена міжваенная паштоўка Ліды (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Лида',
		'anchor': '== История ==',
		'files': [('Lida three-view interwar Polish postcard Suwalska Street and Gediminas Castle (1930-1939) - Lida Museum.jpg', 'Виды Лиды и руин Лидского замка на межвоенной открытке 1930-х гг. (Лидский музей)')],
		'summary': 'Добавлена межвоенная открытка Лиды 1930-х гг. (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Lida',
		'anchor': '== Historia ==',
		'files': [('Lida three-view interwar Polish postcard Suwalska Street and Gediminas Castle (1930-1939) - Lida Museum.jpg', 'Międzywojenna pocztówka z Lidy z widokiem ul. Suwalskiej i ruin Zamku Giedymina (lata 30. XX w.)')],
		'summary': 'Dodano międzywojenną pocztówkę Lidy (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Lyda',
		'anchor': '== Istorija ==',
		'files': [('Lida three-view interwar Polish postcard Suwalska Street and Gediminas Castle (1930-1939) - Lida Museum.jpg', 'Tarpukario Lydos atvirukas su Gedimino pilies griuvėsiais (XX a. 4-asis deš.)')],
		'summary': 'Pridėtas tarpukario Lydos atvirukas (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Брэсцкая крэпасць',
		'anchor': '== Гісторыя ==',
		'files': [('Brest Fortress Garrison Church interwar postcard Brzesc nad Bugiem (1930-1939) - Brest Fortress Memorial.jpg', 'Гарнізонны касцёл у Брэсцкай крэпасці на міжваеннай паштоўцы 1930-х гг. (Мемарыяльны комплекс «Брэсцкая крэпасць-герой»)')],
		'summary': 'Дададзена міжваенная паштоўка Брэсцкай крэпасці 1930-х гг. (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Берасьцейская крэпасьць',
		'anchor': '== Гісторыя ==',
		'files': [('Brest Fortress Garrison Church interwar postcard Brzesc nad Bugiem (1930-1939) - Brest Fortress Memorial.jpg', 'Гарнізонны касьцёл у Берасьцейскай крэпасьці (паштоўка 1930-х гг.)')],
		'summary': 'Дададзена міжваенная паштоўка Берасьцейскай крэпасьці (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Брестская крепость',
		'anchor': '== История ==',
		'files': [('Brest Fortress Garrison Church interwar postcard Brzesc nad Bugiem (1930-1939) - Brest Fortress Memorial.jpg', 'Гарнизонный костёл в Брестской крепости на открытке 1930-х гг. (Мемориальный комплекс «Брестская крепость-герой»)')],
		'summary': 'Добавлена межвоенная открытка Брестской крепости 1930-х гг. (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Brest Fortress',
		'anchor': '==History==',
		'files': [('Brest Fortress Garrison Church interwar postcard Brzesc nad Bugiem (1930-1939) - Brest Fortress Memorial.jpg', 'Interwar 1930s postcard of the Garrison Church in Brest Fortress (Brest Fortress Memorial Complex)')],
		'summary': 'Added 1930s postcard of Brest Fortress Garrison Church (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Касцёл Святога Сымона і Святой Алены',
		'anchor': '== Пачатак службы ў касцёле (1910) ==',
		'files': [('Minsk Church of Saints Simon and Helena Red Church colorized postcard (1909) - Hrodna Museum of History of Religion.jpg', 'Чырвоны касцёл у Мінску на каляровай паштоўцы 1909 года (Гродзенскі музей гісторыі рэлігіі)')],
		'summary': 'Дададзена каляровая паштоўка Чырвонага касцёла 1909 года (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Church of Saints Simon and Helena',
		'anchor': '== History ==',
		'files': [('Minsk Church of Saints Simon and Helena Red Church colorized postcard (1909) - Hrodna Museum of History of Religion.jpg', '1909 colorized postcard of the Church of Saints Simon and Helena ("Red Church") in Minsk')],
		'summary': 'Added 1909 colorized postcard of the Red Church in Minsk (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Віцебск',
		'anchor': '== Гісторыя ==',
		'files': [
			('Vitebsk Zamkovaya Street tramway colorized high-res postcard (1918) - Hrodna Museum of History of Religion.jpg', 'Замкавая вуліца і трамвай у Віцебску на каляровай паштоўцы 1918 г.'),
			('Vitebsk Vitsba Bridge and cathedrals high-res postcard (1909) - Hrodna Museum of History of Religion.jpg', 'Віцьбенскі мост і храмы Віцебска (паштоўка 1909 г.)'),
		],
		'summary': 'Дададзены гістарычныя паштоўкі Віцебска 1909—1918 гг. (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Віцебск',
		'anchor': '== Гісторыя ==',
		'files': [('Vitebsk Zamkovaya Street tramway colorized high-res postcard (1918) - Hrodna Museum of History of Religion.jpg', 'Замкавая вуліца ў Віцебску (каляровая паштоўка 1918 г.)')],
		'summary': 'Дададзена каляровая паштоўка Віцебску 1918 г. (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Vitebsk',
		'anchor': '==History==',
		'files': [('Vitebsk Zamkovaya Street tramway colorized high-res postcard (1918) - Hrodna Museum of History of Religion.jpg', '1918 hand-colorized postcard of Zamkovaya Street and electric tramway in Vitebsk')],
		'summary': 'Added 1918 colorized postcard of Zamkovaya Street in Vitebsk (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Wizebsk',
		'anchor': '== Geschichte ==',
		'files': [('Vitebsk German Evangelical Lutheran Church pre-1910 postcard - Vitebsk Regional Museum.jpg', 'Evangelisch-Lutherische Kirche in Wizebsk auf einer Postkarte um 1910')],
		'summary': 'Historische Postkarte der Evangelisch-Lutherischen Kirche in Wizebsk ergänzt (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Баранавічы',
		'anchor': '== Гісторыя ==',
		'files': [('Baranavichy Mariinskaya Street colorized pre-1910 postcard (M. Litvak pub.) - Baranavichy Museum.jpg', 'Марыінская вуліца ў Баранавічах на паштоўцы пачатку XX ст. (Баранавіцкі краязнаўчы музей)')],
		'summary': 'Дададзена гістарычная паштоўка Марыінскай вуліцы ў Баранавічах (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Баранавічы',
		'anchor': '== Гісторыя ==',
		'files': [('Baranavichy Mariinskaya Street colorized pre-1910 postcard (M. Litvak pub.) - Baranavichy Museum.jpg', 'Марыінская вуліца ў Баранавічах (паштоўка пач. XX ст.)')],
		'summary': 'Дададзена гістарычная паштоўка Баранавічаў (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Baranowicze',
		'anchor': '== Historia ==',
		'files': [('Baranavichy Mariinskaya Street colorized pre-1910 postcard (M. Litvak pub.) - Baranavichy Museum.jpg', 'Ulica Mariańska w Baranowiczach na pocztówce z około 1910 r.')],
		'summary': 'Dodano historyczną pocztówkę z Baranowicz z ok. 1910 r. (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Baranavichy',
		'anchor': '== History ==',
		'files': [('Baranavichy Mariinskaya Street colorized pre-1910 postcard (M. Litvak pub.) - Baranavichy Museum.jpg', 'Mariinskaya Street in Baranavichy on a colorized postcard circa 1910 (Baranavichy Museum)')],
		'summary': 'Added circa 1910 colorized postcard of Baranavichy (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Нясвіж',
		'anchor': '== Гісторыя ==',
		'files': [
			('Nesvizh Great Synagogue pre-1917 historical postcard (Aizenshtadt pub.) - Nesvizh Museum.jpg', 'Вялікая сінагога ў Нясвіжы на паштоўцы пач. XX ст. (Нясвіжскі гісторыка-краязнаўчы музей)'),
			('Nesvizh Prince Radziwill Chief Estate Administration pre-1917 postcard - Nesvizh Castle Museum.jpg', 'Галоўнае ўпраўленне маёнткамі князя Радзівіла ў Нясвіжы (паштоўка пач. XX ст.)'),
		],
		'summary': 'Дададзены гістарычныя паштоўкі Нясвіжа пачатку XX ст. (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Нясьвіж',
		'anchor': '== Гісторыя ==',
		'files': [('Nesvizh Great Synagogue pre-1917 historical postcard (Aizenshtadt pub.) - Nesvizh Museum.jpg', 'Вялікая сынагога ў Нясьвіжы на паштоўцы пач. XX ст.')],
		'summary': 'Дададзена паштоўка Вялікай сынагогі ў Нясьвіжы (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Nieśwież',
		'anchor': '== Historia ==',
		'files': [('Nesvizh Prince Radziwill Chief Estate Administration pre-1917 postcard - Nesvizh Castle Museum.jpg', 'Główny Zarząd Dóbr Księcia Radziwiłła w Nieświeżu na pocztówce z początku XX wieku')],
		'summary': 'Dodano historyczną pocztówkę z Nieświeża (dkmf.by)',
	},
]


def _format_thumb(lang: str, fname: str, caption: str) -> str:
	'''Format a localized thumbnail image markup line for the given Wikipedia language.'''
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
	thumb = 'mini' if lang in ('de', 'uk', 'ru', 'be', 'be-tarask') else 'thumb'
	if lang == 'pl':
		thumb = 'mały'
	elif lang == 'lt':
		thumb = 'thumb'
	return f'[[{prefix}:{fname}|{thumb}|{caption}]]'


def main() -> None:
	'''Dry-run anchor check or execute live Wikipedia Wave 10 edits.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	receipts_path = Path('wikipedia_wave10_receipts.json')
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
			print(f'[{pos}/{total}] DRY-RUN OK: {lang}:{title} | anchor={anchor} | add={len(to_add)}', flush=True)
			continue

		if not to_add:
			print(f'[{pos}/{total}] ALREADY PRESENT: {lang}:{title}', flush=True)
			receipts.append({'lang': lang, 'title': title, 'status': 'already_present', 'files': [fn for fn, _ in edit['files']]})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			continue

		block = '\n'.join(_format_thumb(lang, fn, cap) for fn, cap in to_add)
		new_text = text.replace(anchor, f'{anchor}\n{block}', 1)
		page.text = new_text
		page.save(summary=edit['summary'], minor=False)
		receipts.append({'lang': lang, 'title': title, 'status': 'updated', 'files': [fn for fn, _ in to_add]})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{pos}/{total}] UPDATED: {lang}:{title}', flush=True)
		time.sleep(0.5)

	mode = 'DRY-RUN' if dry_run else 'LIVE'
	print(f'WIKIPEDIA WAVE 10 {mode} COMPLETE: {total}/{total}', flush=True)


if __name__ == '__main__':
	main()
