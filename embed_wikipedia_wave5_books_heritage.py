'''Embed Batch 32-33 early printed books, manuscripts, Belarusian press, and Sovznak banknotes across 8 Wikipedia languages.

Covers 49 articles across `be` (18), `be-tarask` (10), `ru` (6), `pl` (5),
`en` (5), `uk` (2), `lt` (2), and `de` (1). Includes `--dry-run` anchor
verification and idempotency via `wikipedia_wave5_receipts.json`.
'''

import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR


EDITS: list[dict[str, Any]] = [
	# --- 1699 Mahiliou "Nebo Novoe" & Vashchanka Printing House (be, uk) ---
	{
		'lang': 'be',
		'title': 'Магілёўская брацкая друкарня',
		'anchor': '== Літаратура ==',
		'section_title': '',
		'files': [
			(
				'Ioanniky Galyatovsky - Nebo Novoe engraved title page by Vasil Vashchanka (Mogilev, Maksim Vashchanka press, 1699) - Maslennikov Art Museum.jpg',
				'Гравіраваны тытульны аркуш «Неба новага» Іанікія Галятоўскага (Магілёў, друкарня Максіма Вашчанкі, гравёр Васіль Вашчанка, 1699)',
			),
		],
		'summary': 'Дададзены тытульны аркуш магілёўскага выдання «Неба новае» 1699 года (Дзяржкаталог Музейнага фонду Беларусі)',
	},
	{
		'lang': 'be',
		'title': 'Максім Ярмалініч Вашчанка',
		'anchor': '== Творчасць і выдавецкая дзейнасць ==',
		'section_title': '',
		'files': [
			(
				'Ioanniky Galyatovsky - Nebo Novoe engraved title page by Vasil Vashchanka (Mogilev, Maksim Vashchanka press, 1699) - Maslennikov Art Museum.jpg',
				'Тытульны аркуш кнігі Іанікія Галятоўскага «Неба новае», выдадзенай Максімам Вашчанкам у Магілёве ў 1699 годзе',
			),
		],
		'summary': 'Дададзены тытульны аркуш «Неба новага» 1699 года з друкарні Максіма Вашчанкі (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Васіль Максімавіч Вашчанка',
		'anchor': '== Творчасць ==',
		'section_title': '',
		'files': [
			(
				'Ioanniky Galyatovsky - Nebo Novoe engraved title page by Vasil Vashchanka (Mogilev, Maksim Vashchanka press, 1699) - Maslennikov Art Museum.jpg',
				'Гравіраваны тытульны аркуш «Неба новага» (Магілёў, 1699) з подпісам Васіля Вашчанкі («Василей В:»)',
			),
		],
		'summary': 'Дададзены гравіраваны Васілём Вашчанкам тытульны аркуш «Неба новага» 1699 года (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Іанікій Галятоўскі',
		'anchor': '== Літаратурная творчасць ==',
		'section_title': '',
		'files': [
			(
				'Ioanniky Galyatovsky - Nebo Novoe engraved title page by Vasil Vashchanka (Mogilev, Maksim Vashchanka press, 1699) - Maslennikov Art Museum.jpg',
				'Магілёўскае выданне кнігі Іанікія Галятоўскага «Неба новае» (1699, Магілёўскі абласны мастацкі музей)',
			),
		],
		'summary': 'Дададзены тытульны аркуш магілёўскага выдання «Неба новага» 1699 года (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Йоаникій Ґалятовський',
		'anchor': '== Праці ==',
		'section_title': '',
		'files': [
			(
				'Ioanniky Galyatovsky - Nebo Novoe engraved title page by Vasil Vashchanka (Mogilev, Maksim Vashchanka press, 1699) - Maslennikov Art Museum.jpg',
				'Титульний аркуш могильовського видання «Неба нового» Йоаникія Ґалятовського (друкарня Максима Вощанки, 1699)',
			),
		],
		'summary': 'Додано гравірований титульний аркуш могильовського видання «Неба нового» 1699 року (dkmf.by)',
	},
	# --- 1648 & 1744 Statutes of the Grand Duchy of Lithuania (be, be-tarask, uk, pl, en, lt) ---
	{
		'lang': 'be',
		'title': 'Статут Вялікага Княства Літоўскага 1588',
		'anchor': '== Гісторыя выданняў і перакладаў ==',
		'section_title': '',
		'files': [
			(
				'Statute of the Grand Duchy of Lithuania 1648 third Polish-language edition title page - Slonim Museum.jpg',
				'Тытульны аркуш выдання Статута ВКЛ 1648 года на польскай мове (Слонімскі краязнаўчы музей)',
			),
			(
				'Statute of the Grand Duchy of Lithuania 1744 Vilna Academy Press Augustus III privilege and Pahonia coat of arms - Mogilev Regional Museum.jpg',
				'Разгортка віленскага выдання Статута ВКЛ 1744 года з гербам Рэчы Паспалітай і прывілеем Аўгуста III (Магілёўскі абласны краязнаўчы музей)',
			),
		],
		'summary': 'Дададзена галерэя старых выданняў Статута ВКЛ 1648 і 1744 гадоў з музеяў Беларусі (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Статут Вялікага Княства Літоўскага 1588 году',
		'anchor': '== Выданьні ==',
		'section_title': '',
		'files': [
			(
				'Statute of the Grand Duchy of Lithuania 1648 third Polish-language edition title page - Slonim Museum.jpg',
				'Тытульны аркуш выданьня Статуту ВКЛ 1648 году (Слонімскі краязнаўчы музэй)',
			),
			(
				'Statute of the Grand Duchy of Lithuania 1744 Vilna Academy Press Augustus III privilege and Pahonia coat of arms - Mogilev Regional Museum.jpg',
				'Разгортка віленскага выданьня Статуту ВКЛ 1744 году з Пагоняй і прывілеем Аўгуста III (Магілёўскі абласны краязнаўчы музэй)',
			),
		],
		'summary': 'Дададзена галерэя выданьняў Статуту ВКЛ 1648 і 1744 гадоў з музэяў Беларусі (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Литовські Статути',
		'anchor': '== Переклади ==',
		'section_title': '',
		'files': [
			(
				'Statute of the Grand Duchy of Lithuania 1744 Vilna Academy Press Augustus III privilege and Pahonia coat of arms - Mogilev Regional Museum.jpg',
				'Розворот віленського видання Литовського статуту 1744 року з гербом Речі Посполитої та привілеєм Августа III',
			),
		],
		'summary': 'Додано ілюстрацію віленського видання Литовського статуту 1744 року (Могильовський музей / dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Statuty litewskie',
		'anchor': '== III Statut W. Ks. Litewskiego, 1588 ==',
		'section_title': '',
		'files': [
			(
				'Statute of the Grand Duchy of Lithuania 1744 Vilna Academy Press Augustus III privilege and Pahonia coat of arms - Mogilev Regional Museum.jpg',
				'Wydanie wileńskie III Statutu Litewskiego z 1744 roku z herbem Rzeczypospolitej i przywilejem Augusta III (Muzeum Obwodowe w Mohylewie)',
			),
		],
		'summary': 'Dodano ilustrację wileńskiego wydania Statutu Litewskiego z 1744 r. (Muzeum w Mohylewie / dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Statutes of Lithuania',
		'anchor': '==Third Statute==',
		'section_title': '',
		'files': [
			(
				'Statute of the Grand Duchy of Lithuania 1744 Vilna Academy Press Augustus III privilege and Pahonia coat of arms - Mogilev Regional Museum.jpg',
				'1744 Vilna Academy Press edition of the Third Statute of Lithuania displaying the Polish–Lithuanian Commonwealth coat of arms and King Augustus III\'s printing privilege (Mogilev Regional Museum)',
			),
		],
		'summary': 'Add 1744 Vilna edition of the Third Statute of Lithuania from Mogilev Regional Museum (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Lietuvos Statutai',
		'anchor': '== Reikšmė teisinėje sistemoje ==',
		'section_title': '',
		'files': [
			(
				'Statute of the Grand Duchy of Lithuania 1744 Vilna Academy Press Augustus III privilege and Pahonia coat of arms - Mogilev Regional Museum.jpg',
				'1744 m. Vilniaus akademijos spaustuvės Lietuvos Statuto leidimo atvartas su Abiejų Tautų Respublikos herbu ir Augusto III privilegija',
			),
		],
		'summary': 'Pridėta 1744 m. Vilniaus Lietuvos Statuto leidimo iliustracija (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Слонімскі раённы краязнаўчы музей імя І. І. Стаброўскага',
		'anchor': '== Фонды ==',
		'section_title': '',
		'files': [
			(
				'Statute of the Grand Duchy of Lithuania 1648 third Polish-language edition title page - Slonim Museum.jpg',
				'Тытульны аркуш выдання Статута ВКЛ 1648 года са збораў Слонімскага музея',
			),
		],
		'summary': 'Дададзены старадрук Статута ВКЛ 1648 года са збораў музея (dkmf.by)',
	},
	# --- 1650 Kazimierz Siemienowicz "Artis Magnae Artilleriae" (be, be-tarask, pl, en, de, lt) ---
	{
		'lang': 'be',
		'title': 'Казімір Семяновіч',
		'anchor': '== Вялікае майстэрства артылерыі ==',
		'section_title': '',
		'files': [
			(
				'Kazimierz Siemienowicz - Artis Magnae Artilleriae engraved frontispiece (Amsterdam, 1650) - Mir Castle.jpg',
				'Гравіраваны франтыспіс першага выдання «Artis Magnae Artilleriae» (Амстэрдам, 1650) са збораў Мірскага замка',
			),
		],
		'summary': 'Дададзены франтыспіс першага выдання «Artis Magnae Artilleriae» 1650 года са збораў Мірскага замка (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Казімер Семяновіч',
		'anchor': '== Філязофскія погляды. Навуковая праца ==',
		'section_title': '',
		'files': [
			(
				'Kazimierz Siemienowicz - Artis Magnae Artilleriae engraved frontispiece (Amsterdam, 1650) - Mir Castle.jpg',
				'Гравіраваны франтысьпіс амстэрдамскага выданьня «Artis Magnae Artilleriae» (1650) са збораў Мірскага замку',
			),
		],
		'summary': 'Дададзены франтысьпіс «Artis Magnae Artilleriae» 1650 году са збораў Мірскага замку (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Kazimierz Siemienowicz',
		'anchor': '== Życiorys ==',
		'section_title': '',
		'files': [
			(
				'Kazimierz Siemienowicz - Artis Magnae Artilleriae engraved frontispiece (Amsterdam, 1650) - Mir Castle.jpg',
				'Frontyspis pierwszego wydania „Artis Magnae Artilleriae” (Amsterdam, 1650) ze zbiorów Zamku w Mirze',
			),
		],
		'summary': 'Dodano frontyspis pierwszego wydania Artis Magnae Artilleriae z 1650 r. (Zamek w Mirze / dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Kazimierz Siemienowicz',
		'anchor': "==''Artis Magnae Artilleriae''==",
		'section_title': '',
		'files': [
			(
				'Kazimierz Siemienowicz - Artis Magnae Artilleriae engraved frontispiece (Amsterdam, 1650) - Mir Castle.jpg',
				'Engraved frontispiece of the first Latin edition of \'\'Artis Magnae Artilleriae\'\' (Amsterdam, 1650) depicting rockets in flight (Mir Castle Complex Museum)',
			),
		],
		'summary': 'Add 1650 engraved frontispiece of Artis Magnae Artilleriae from Mir Castle Museum (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Casimir Simienowicz',
		'anchor': '== Artis Magnae Artilleriae ==',
		'section_title': '',
		'files': [
			(
				'Kazimierz Siemienowicz - Artis Magnae Artilleriae engraved frontispiece (Amsterdam, 1650) - Mir Castle.jpg',
				'Gestochenes Frontispiz der Erstausgabe von \'\'Artis Magnae Artilleriae\'\' (Amsterdam, 1650, Museum Schloss Mir)',
			),
		],
		'summary': 'Frontispiz der Erstausgabe von Artis Magnae Artilleriae (1650, Schloss Mir / dkmf.by) ergänzt',
	},
	{
		'lang': 'lt',
		'title': 'Kazimieras Semenavičius',
		'anchor': '== Didysis artilerijos menas ==',
		'section_title': '',
		'files': [
			(
				'Kazimierz Siemienowicz - Artis Magnae Artilleriae engraved frontispiece (Amsterdam, 1650) - Mir Castle.jpg',
				'1650 m. pirmojo „Artis Magnae Artilleriae“ leidimo frontispisas (Myriaus pilies muziejus)',
			),
		],
		'summary': 'Pridėtas 1650 m. „Artis Magnae Artilleriae“ frontispisas (dkmf.by)',
	},
	# --- 1753 Radziwill Sierotka "Jerosolymitana Peregrinatio" (be, be-tarask, pl, en) ---
	{
		'lang': 'be',
		'title': 'Мікалай Крыштаф Радзівіл Сіротка',
		'anchor': '== Творчасць ==',
		'section_title': '',
		'files': [
			(
				'Mikolaj Krzysztof Radziwill Sierotka - Jerosolymitana Peregrinatio engraved title page (Gyor, 1753) - Nesvizh Castle.jpg',
				'Гравіраваны тытульны аркуш лацінскага выдання «Іерусалімскай пілігрымкі» (Дзьёр, 1753) са збораў Нясвіжскага замка',
			),
		],
		'summary': 'Дададзены тытульны аркуш выдання «Jerosolymitana Peregrinatio» 1753 года (Нясвіжскі замак / dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Мікалай Крыштап Радзівіл «Сіротка»',
		'anchor': '== «Пэрэгрынацыя» ==',
		'section_title': '',
		'files': [
			(
				'Mikolaj Krzysztof Radziwill Sierotka - Jerosolymitana Peregrinatio engraved title page (Gyor, 1753) - Nesvizh Castle.jpg',
				'Гравіраваны тытульны аркуш выданьня «Jerosolymitana Peregrinatio» 1753 году са збораў Нясьвіскага замку',
			),
		],
		'summary': 'Дададзены тытульны аркуш выданьня «Jerosolymitana Peregrinatio» 1753 году (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Mikołaj Krzysztof Radziwiłł',
		'anchor': '== Twórczość ==',
		'section_title': '',
		'files': [
			(
				'Mikolaj Krzysztof Radziwill Sierotka - Jerosolymitana Peregrinatio engraved title page (Gyor, 1753) - Nesvizh Castle.jpg',
				'Miedziorytowa strona tytułowa łacińskiego wydania „Jerosolymitana Peregrinatio” (Győr, 1753, Zamek w Nieświeżu)',
			),
		],
		'summary': 'Dodano stronę tytułową wydania Jerosolymitana Peregrinatio z 1753 r. (Zamek w Nieświeżu / dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Mikołaj Krzysztof Radziwiłł the Orphan',
		'anchor': '==Biography==',
		'section_title': '',
		'files': [
			(
				'Mikolaj Krzysztof Radziwill Sierotka - Jerosolymitana Peregrinatio engraved title page (Gyor, 1753) - Nesvizh Castle.jpg',
				'Engraved Baroque title page of the 1753 Győr Latin edition of Radziwiłł\'s \'\'Jerosolymitana Peregrinatio\'\' (Nesvizh Castle collection)',
			),
		],
		'summary': 'Add 1753 engraved title page of Jerosolymitana Peregrinatio from Nesvizh Castle (dkmf.by)',
	},
	# --- 1929 Adam Stankievic "Rodnaja mowa u swiatyniach" (be, be-tarask, pl, en) ---
	{
		'lang': 'be',
		'title': 'Адам Станкевіч',
		'anchor': '== Творы ==',
		'section_title': '',
		'files': [
			(
				'Adam Stankievic - Rodnaja mowa u swiatyniach cover (Wilno, 1929) - Smarhon Museum.jpg',
				'Вокладка кнігі Адама Станкевіча «Rodnaja mowa ŭ światyniach» (Вільня, 1929, Смаргонскі музей)',
			),
		],
		'summary': 'Дададзена вокладка кнігі Адама Станкевіча 1929 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Адам Станкевіч',
		'anchor': '== Творы ==',
		'section_title': '',
		'files': [
			(
				'Adam Stankievic - Rodnaja mowa u swiatyniach cover (Wilno, 1929) - Smarhon Museum.jpg',
				'Вокладка выданьня Адама Станкевіча «Rodnaja mowa ŭ światyniach» (Вільня, 1929, Смаргонскі музэй)',
			),
		],
		'summary': 'Дададзена вокладка кнігі Адама Станкевіча 1929 году (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Adam Stankiewicz',
		'anchor': '== Życiorys ==',
		'section_title': '',
		'files': [
			(
				'Adam Stankievic - Rodnaja mowa u swiatyniach cover (Wilno, 1929) - Smarhon Museum.jpg',
				'Okładka książki ks. Adama Stankiewicza „Rodnaja mowa ŭ światyniach” (Wilno, 1929)',
			),
		],
		'summary': 'Dodano okładkę książki ks. Adama Stankiewicza z 1929 r. (Muzeum w Smorgoniach / dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Adam Stankievič',
		'anchor': '== References ==',
		'section_title': '',
		'files': [
			(
				'Adam Stankievic - Rodnaja mowa u swiatyniach cover (Wilno, 1929) - Smarhon Museum.jpg',
				'Cover of Adam Stankievič\'s Belarusian Latin-alphabet book \'\'Rodnaja mowa ŭ światyniach\'\' (Vilna, 1929, Smarhon Museum)',
			),
		],
		'summary': 'Add 1929 cover of Adam Stankievič book Rodnaja mowa u swiatyniach (dkmf.by)',
	},
	# --- 1927 Maladniak Literary Journal (be, be-tarask) ---
	{
		'lang': 'be',
		'title': 'Маладняк (часопіс)',
		'anchor': '== Літаратура ==',
		'section_title': '',
		'files': [
			(
				'Maladniak Belarusian literary journal No. 5 cover (Minsk, May 1927) - Yakub Kolas Museum.jpg',
				'Вокладка часопіса «Маладняк», сшытак пяты (Менск, май 1927; пад рэдакцыяй М. Чарота, М. Зарэцкага, Ал. Дудара)',
			),
		],
		'summary': 'Дададзена вокладка часопіса «Маладняк» за май 1927 года (Музей Якуба Коласа / dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Маладняк (часопіс)',
		'anchor': '== Вонкавыя спасылкі ==',
		'section_title': '',
		'files': [
			(
				'Maladniak Belarusian literary journal No. 5 cover (Minsk, May 1927) - Yakub Kolas Museum.jpg',
				'Вокладка часопісу «Маладняк», сшытак пяты (Менск, травень 1927, Музэй Якуба Коласа)',
			),
		],
		'summary': 'Дададзена вокладка часопісу «Маладняк» 1927 году (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Маладняк (літаратурнае аб’яднанне)',
		'anchor': '== Дзейнасць ==',
		'section_title': '',
		'files': [
			(
				'Maladniak Belarusian literary journal No. 5 cover (Minsk, May 1927) - Yakub Kolas Museum.jpg',
				'Вокладка часопіса «Маладняк» (Менск, май 1927)',
			),
		],
		'summary': 'Дададзена вокладка часопіса «Маладняк» за май 1927 года (dkmf.by)',
	},
	# --- 1896 "Taras on Parnassus" & Dovnar-Zapolsky (be, be-tarask, ru) ---
	{
		'lang': 'be',
		'title': 'Тарас на Парнасе',
		'anchor': '== Публікацыі ==',
		'section_title': '',
		'files': [
			(
				'Mitrofan Dovnar-Zapolsky - V. Dunin-Martsinkevich and his poem Taras on Parnassus cover (Vitebsk, 1896) - Minsk Regional Museum.jpg',
				'Вокладка даследавання Мітрафана Доўнара-Запольскага «В. Дунін-Марцінкевіч і яго паэма “Тарас на Парнасе”» (Віцебск, 1896)',
			),
		],
		'summary': 'Дададзена вокладка даследавання М. Доўнара-Запольскага 1896 года пра паэму «Тарас на Парнасе» (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Тарас на Парнасе',
		'anchor': '== Аўтарскае пытаньне ==',
		'section_title': '',
		'files': [
			(
				'Mitrofan Dovnar-Zapolsky - V. Dunin-Martsinkevich and his poem Taras on Parnassus cover (Vitebsk, 1896) - Minsk Regional Museum.jpg',
				'Вокладка дасьледаваньня Мітрафана Доўнар-Запольскага пра паэму «Тарас на Парнасе» (Віцебск, 1896)',
			),
		],
		'summary': 'Дададзена вокладка выданьня М. Доўнар-Запольскага 1896 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Тарас на Парнасе',
		'anchor': '== Поиск авторства ==',
		'section_title': '',
		'files': [
			(
				'Mitrofan Dovnar-Zapolsky - V. Dunin-Martsinkevich and his poem Taras on Parnassus cover (Vitebsk, 1896) - Minsk Regional Museum.jpg',
				'Обложка исследования М. В. Довнар-Запольского «В. Дунин-Марцинкевич и его поэма “Тарас на Парнасе”» (Витебск, 1896)',
			),
		],
		'summary': 'Добавлена обложка издания М. В. Довнар-Запольского 1896 года (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Мітрафан Віктаравіч Доўнар-Запольскі',
		'anchor': '== Навуковая дзейнасць ==',
		'section_title': '',
		'files': [
			(
				'Mitrofan Dovnar-Zapolsky - V. Dunin-Martsinkevich and his poem Taras on Parnassus cover (Vitebsk, 1896) - Minsk Regional Museum.jpg',
				'Вокладка працы М. Доўнара-Запольскага пра паэму «Тарас на Парнасе» (Віцебск, 1896)',
			),
		],
		'summary': 'Дададзена вокладка працы М. Доўнара-Запольскага 1896 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Мітрафан Доўнар-Запольскі',
		'anchor': '== Бібліяграфія ==',
		'section_title': '',
		'files': [
			(
				'Mitrofan Dovnar-Zapolsky - V. Dunin-Martsinkevich and his poem Taras on Parnassus cover (Vitebsk, 1896) - Minsk Regional Museum.jpg',
				'Вокладка працы Мітрафана Доўнар-Запольскага «В. Дунинъ-Марцинкевичъ и его поэма “Тарасъ на Парнасѣ”» (Віцебск, 1896)',
			),
		],
		'summary': 'Дададзена вокладка выданьня М. Доўнар-Запольскага 1896 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Довнар-Запольский, Митрофан Викторович',
		'anchor': '== Научная деятельность ==',
		'section_title': '',
		'files': [
			(
				'Mitrofan Dovnar-Zapolsky - V. Dunin-Martsinkevich and his poem Taras on Parnassus cover (Vitebsk, 1896) - Minsk Regional Museum.jpg',
				'Обложка витебского издания работы М. В. Довнар-Запольского «В. Дунин-Марцинкевич и его поэма “Тарас на Парнасе”» (1896)',
			),
		],
		'summary': 'Добавлена обложка витебского издания М. В. Довнар-Запольского 1896 года (dkmf.by)',
	},
	# --- Belarusian Historians & Ethnographers: Sapunov, Nikiforovsky, Orlovsky (be, be-tarask, ru) ---
	{
		'lang': 'be',
		'title': 'Аляксей Парфенавіч Сапуноў',
		'anchor': '== Навуковая дзейнасць ==',
		'section_title': '',
		'files': [
			(
				'Aleksey Sapunov - Historical Destinies of the Polotsk Diocese title page (Vitebsk, 1889) - Minsk Regional Museum.jpg',
				'Тытульны аркуш кнігі А. П. Сапунова «Гістарычныя лёсы Полацкай епархіі» (Віцебск, 1889)',
			),
			(
				'Aleksey Sapunov - Western Dvina River monograph title page with presentation inscription (Vitebsk, 1893) - Vitebsk Museum.jpg',
				'Тытульны аркуш з аўтографам манаграфіі «Рака Заходняя Дзвіна» (Віцебск, 1893)',
			),
		],
		'summary': 'Дададзена галерэя прыжыццёвых выданняў Аляксея Сапунова 1889 і 1893 гадоў (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Аляксей Сапуноў',
		'anchor': '== Бібліяграфія ==',
		'section_title': '',
		'files': [
			(
				'Aleksey Sapunov - Historical Destinies of the Polotsk Diocese title page (Vitebsk, 1889) - Minsk Regional Museum.jpg',
				'Тытульны аркуш выданьня А. Сапунова «Историческія судьбы Полоцкой епархіи» (Віцебск, 1889)',
			),
			(
				'Aleksey Sapunov - Western Dvina River monograph title page with presentation inscription (Vitebsk, 1893) - Vitebsk Museum.jpg',
				'Тытульны аркуш манаграфіі «Рѣка Западная Двина» з дароўным надпісам аўтара (Віцебск, 1893)',
			),
		],
		'summary': 'Дададзена галерэя прыжыцьцёвых выданьняў Аляксея Сапунова (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Сапунов, Алексей Парфёнович',
		'anchor': '== Труды ==',
		'section_title': '',
		'files': [
			(
				'Aleksey Sapunov - Historical Destinies of the Polotsk Diocese title page (Vitebsk, 1889) - Minsk Regional Museum.jpg',
				'Титульный лист монографии «Исторические судьбы Полоцкой епархии» (Витебск, 1889)',
			),
			(
				'Aleksey Sapunov - Western Dvina River monograph title page with presentation inscription (Vitebsk, 1893) - Vitebsk Museum.jpg',
				'Титульный лист монографии «Река Западная Двина» с дарственной надписью автора (Витебск, 1893)',
			),
		],
		'summary': 'Добавлена галерея прижизненных изданий А. П. Сапунова (1889, 1893, dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Мікалай Якаўлевіч Нікіфароўскі',
		'anchor': '== Асноўныя працы ==',
		'section_title': '',
		'files': [
			(
				'Nikolay Nikiforovsky - Sketches of Folk Life in Vitebsk Belarus title page (Vitebsk, 1895) - Vitebsk Museum.jpg',
				'Тытульны аркуш працы М. Я. Нікіфароўскага «Нарысы прастанароднага жыцця-быцця ў Віцебскай Беларусі» (Віцебск, 1895)',
			),
		],
		'summary': 'Дададзены тытульны аркуш віцебскага выдання М. Нікіфароўскага 1895 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Мікалай Нікіфароўскі',
		'anchor': '== Асноўныя працы ==',
		'section_title': '',
		'files': [
			(
				'Nikolay Nikiforovsky - Sketches of Folk Life in Vitebsk Belarus title page (Vitebsk, 1895) - Vitebsk Museum.jpg',
				'Тытульны аркуш працы Мікалая Нікіфароўскага «Очерки простонароднаго житья-бытья въ Витебской Бѣлоруссіи» (Віцебск, 1895)',
			),
		],
		'summary': 'Дададзены тытульны аркуш выданьня М. Нікіфароўскага 1895 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Никифоровский, Николай Яковлевич',
		'anchor': '== Основные работы Н.\xa0Я.\xa0Никифоровского ==',
		'section_title': '',
		'files': [
			(
				'Nikolay Nikiforovsky - Sketches of Folk Life in Vitebsk Belarus title page (Vitebsk, 1895) - Vitebsk Museum.jpg',
				'Титульный лист труда «Очерки простонародного житья-бытья в Витебской Белоруссии» (Витебск, 1895)',
			),
		],
		'summary': 'Добавлен титульный лист витебского издания Н. Я. Никифоровского 1895 года (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Яўстафій Філарэтавіч Арлоўскі',
		'anchor': '== Творы ==',
		'section_title': '',
		'files': [
			(
				'Yevstafy Orlovsky - Destinies of Orthodoxy in Hrodna Governorate 1794-1900 title page (Hrodna, 1903) - Hrodna Museum.jpg',
				'Тытульны аркуш манаграфіі Яўстафія Арлоўскага «Лёсы праваслаўя... у Гродзенскай губерні ў XIX ст.» (Гродна, 1903)',
			),
		],
		'summary': 'Дададзены тытульны аркуш гродзенскага выдання Я. Ф. Арлоўскага 1903 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Яўстафі Арлоўскі',
		'anchor': '== Крыніцы ==',
		'section_title': '',
		'files': [
			(
				'Yevstafy Orlovsky - Destinies of Orthodoxy in Hrodna Governorate 1794-1900 title page (Hrodna, 1903) - Hrodna Museum.jpg',
				'Тытульны аркуш манаграфіі Яўстафія Арлоўскага (Горадня, 1903, Гарадзенскі гісторыка-археалягічны музэй)',
			),
		],
		'summary': 'Дададзены тытульны аркуш гарадзенскага выданьня Яўстафія Арлоўскага 1903 году (dkmf.by)',
	},
	# --- Smarhon WWI Defense, Minsk Physicians Society, Pani Twardowska, Ambodik, Sovznak ---
	{
		'lang': 'be',
		'title': 'Абарона Смаргоні',
		'anchor': '== Пазіцыйная вайна ==',
		'section_title': '',
		'files': [
			(
				'Smarhon World War I barbed-wire trenches and ruined town skyline postcard (1915-1917) - Smarhon Museum.jpg',
				'Загароды з калючага дроту на пазіцыях пад Смаргонню (паштоўка 1915—1917 гг., Смаргонскі краязнаўчы музей)',
			),
		],
		'summary': 'Дададзена франтавая паштоўка Першай сусветнай вайны з пазіцыямі пад Смаргонню (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Оборона Сморгони',
		'anchor': '== Позиционная война ==',
		'section_title': '',
		'files': [
			(
				'Smarhon World War I barbed-wire trenches and ruined town skyline postcard (1915-1917) - Smarhon Museum.jpg',
				'Проволочные заграждения на позициях у разрушенной Сморгони (открытка 1915—1917 гг., Сморгонский музей)',
			),
		],
		'summary': 'Добавлена фронтовая открытка Первой мировой войны с позициями у Сморгони (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Мінскае таварыства ўрачоў',
		'anchor': '== Літаратура ==',
		'section_title': '',
		'files': [
			(
				'Proceedings of the Society of Minsk Physicians for 1898-99 cover (Minsk, 1900) - Museum of the History of Medicine of Belarus.jpg',
				'Вокладка выдання «Труды Общества Минскихъ врачей за 1898/99 годъ» (Мінск, 1900)',
			),
		],
		'summary': 'Дададзена вокладка «Прац Мінскага таварыства ўрачоў» 1900 года (Музей гісторыі медыцыны Беларусі / dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Pani Twardowska',
		'anchor': '== Odniesienia w kulturze ==',
		'section_title': '',
		'files': [
			(
				'Yanka Kupala - Manuscript translation of Adam Mickiewicz ballad Pani Twardowska - Yanka Kupala Museum.jpg',
				'Rękopis białoruskiego przekładu ballady „Pani Twardowska” autorstwa Janki Kupały (Państwowe Muzeum Literackie Janki Kupały w Mińsku)',
			),
		],
		'summary': 'Dodano rękopis białoruskiego przekładu „Pani Twardowskiej” autorstwa Janki Kupały (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Амбодик-Максимович, Нестор Максимович',
		'anchor': '== Научные труды ==',
		'section_title': '',
		'files': [
			(
				'Nestor Maksimovich-Ambodik - Vrachebnoe veshchestvoslovie hand-colored engraved frontispiece (1784) - Mogilev Regional Museum.jpg',
				'Раскрашенный вручную гравированный фронтиспис «Врачебного веществословия» Н. М. Максимовича-Амбодика (1784, Могилёвский областной краеведческий музей)',
			),
		],
		'summary': 'Добавлен раскрашенный фронтиспис издания «Врачебное веществословие» 1784 года (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Sovznak',
		'anchor': '==See also==',
		'section_title': '== Gallery ==',
		'files': [
			(
				'RSFSR 1000 rubles Sovznak currency note (1919) - Klichau Museum.jpg',
				'1919 RSFSR 1,000-ruble Sovznak note (Klichau Museum)',
			),
			(
				'RSFSR 5000 rubles Sovznak reverse multilingual motto (1919) - Svislach Museum.jpg',
				'Reverse of 1919 5,000-ruble Sovznak bearing the multilingual motto "Workers of the world, unite!" (Svislach Museum)',
			),
			(
				'RSFSR 25000 rubles Sovznak hyperinflation note (1921) - Lyuban Museum.jpg',
				'1921 25,000-ruble hyperinflation Sovznak note (Lyuban Museum)',
			),
		],
		'summary': 'Add gallery of original 1919-1921 RSFSR Sovznak banknotes from Belarusian museums (dkmf.by)',
	},
]


def _format_block(lang: str, files: list[tuple[str, str]]) -> str:
	'''Render a single thumbnail or packed gallery block in the target Wikipedia language.'''
	prefix = {
		'be': 'Файл',
		'be-tarask': 'Файл',
		'ru': 'Файл',
		'uk': 'Файл',
		'pl': 'Plik',
		'en': 'File',
		'de': 'Datei',
		'lt': 'Vaizdas',
	}[lang]
	if len(files) == 1:
		fname, cap = files[0]
		return f'[[{prefix}:{fname}|thumb|{cap}]]\n'
	lines = ['<gallery mode="packed" heights="180">']
	for fname, cap in files:
		lines.append(f'{fname}|{cap}')
	lines.append('</gallery>\n')
	return '\n'.join(lines)


def main() -> None:
	'''Verify anchors (with --dry-run) or embed Batch 32-33 images across 8 Wikipedia languages.'''
	dry_run = '--dry-run' in sys.argv
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	sites: dict[str, Any] = {}
	receipts_path = Path('wikipedia_wave5_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists() and not dry_run:
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_keys = {(r['lang'], r['title']) for r in receipts if r.get('status') in ('updated', 'already_present')}

	before_anchors = {
		'== Крыніцы ==',
		'== Літаратура ==',
		'== Вонкавыя спасылкі ==',
		'== References ==',
		'==See also==',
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

	print(f'WIKIPEDIA WAVE 5 {"DRY-RUN" if dry_run else "LIVE"} COMPLETE: {ok}/{len(EDITS)}', flush=True)


if __name__ == '__main__':
	main()
