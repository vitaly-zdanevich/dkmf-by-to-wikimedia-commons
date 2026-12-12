'''Upload curated, visually & legally verified Batch 10 (41 archival documents & charters).

Covers flat 2D archival scans (1600-1904) from Belarusian regional museums:
- 21 Grand Duchy of Lithuania charters, wills, deeds, and royal privileges
  (1600-1794) from the Museum of Belarusian Polesie in Pinsk, including the
  1788 charter signed by King Stanisław August Poniatowski
- 9 Bahdanovich family civil registry certificates (1892-1903) from the
  Maksim Bahdanovich Literary Museum
- 1663 Połubiński charter, 1877 autograph letter of Prince Antoni Wilhelm
  Radziwiłł, and 1898 autograph letter of German Empress Augusta Victoria
  (Nesvizh National Historical and Cultural Museum-Reserve)
- 1808 Grande Armée 5e Corps service roster (National Historical Museum)
- 7 regional civil, passport, and military records (Lida, Baranavichy,
  Nesvizh, and Kopyl museums).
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


ITEMS: list[dict[str, Any]] = [
	# --- A. Royal Charters, Aristocratic Letters & Military Roster (4) ---
	{
		'slug': 'gramota',
		'filename': 'Royal charter of King Stanislaw August Poniatowski appointing Zenon Wyslouch Stolnik of Brest (1788) - Pinsk Museum.jpg',
		'author_wikitext': 'Chancery of King Stanisław August Poniatowski',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1788',
		'description_en': 'Printed and handwritten royal charter (1788) signed by King Stanisław August Poniatowski ("Stanisław August Król") appointing Zenon Wysłouch, Sword-bearer of Brest Voivodeship, as Stolnik of Brest Voivodeship. Collection of the Museum of Belarusian Polesie (Pinsk).',
		'description_be': 'Каралеўская грамата Станіслава Аўгуста Панятоўскага (1788) з яго подпісам аб прызначэнні мечніка Берасцейскага ваяводства Зянона Выслаўха стольнікам Берасцейскага ваяводства. Са збору Музея Беларускага Палесся (Пінск).',
		'description_ru': 'Королевская грамота Станислава Августа Понятовского (1788) с его подписью о назначении мечника Берестейского воеводства Зенона Вислоуха стольником Берестейского воеводства. Из собрания Музея Белорусского Полесья (Пинск).',
		'categories': ('Stanisław August Poniatowski', '1788 documents', 'Grand Duchy of Lithuania', 'Pinsk'),
	},
	{
		'slug': 'lst-paezdchi',
		'filename': 'Grand Duchy of Lithuania legal charter by Krzysztof Polubinski (1663) - Nesvizh Museum-Reserve.jpg',
		'author_wikitext': 'Krzysztof Połubiński (1663)',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '1663',
		'description_en': 'Grand Duchy of Lithuania manuscript document ("Письмо поездчее", 1663) by Krzysztof Połubiński, written in Polish with Latin legal phrases on laid paper. Collection of the National Historical and Cultural Museum-Reserve "Nesvizh".',
		'description_be': 'Рукапісны дакумент ВКЛ «Ліст паездчы» Крыштафа Палубінскага (1663) на польскай мове з лацінскімі юрыдычнымі выразамі. Са збору Нацыянальнага гісторыка-культурнага музея-запаведніка «Нясвіж».',
		'description_ru': 'Рукописный документ ВКЛ «Письмо поездчее» Криштофа Полубинского (1663) на польском языке с латинскими юридическими выражениями. Из собрания Национального историко-культурного музея-заповедника «Несвиж».',
		'categories': ('1663 documents', '17th-century documents', 'Grand Duchy of Lithuania', 'Niasviž'),
	},
	{
		'slug': 'lst-knjazja-antonja-radzvla',
		'filename': 'French autograph letter signed by Prince Antoni Wilhelm Radziwill (1877) - Nesvizh Museum-Reserve.jpg',
		'author_wikitext': 'Prince Antoni Wilhelm Radziwiłł (1833–1904)',
		'author_death_years': {'Радзівіл Антоній': 1904},
		'allow_anonymous_override': False,
		'date_wikitext': '1877',
		'description_en': 'Autograph letter in French (1877, black ink on folded sheet, 20.2 × 25.7 cm) signed by Prince Antoni Wilhelm Radziwiłł ("Pce Antoine Radziwiłł"). Collection of the National Historical and Cultural Museum-Reserve "Nesvizh".',
		'description_be': 'Рукапісны ліст князя Антонія Вільгельма Радзівіла на французскай мове з аўтографам (1877, 20,2 × 25,7 см). Са збору Нацыянальнага гісторыка-культурнага музея-запаведніка «Нясвіж».',
		'description_ru': 'Рукописное письмо князя Антония Вильгельма Радзивилла на французском языке с автографом (1877, 20,2 × 25,7 см). Из собрания Национального историко-культурного музея-заповедника «Несвиж».',
		'categories': ('Antoni Wilhelm Radziwiłł', 'Radziwiłł family', '19th-century documents', 'Niasviž'),
	},
	{
		'slug': 'lst-mperatrici-agusti-vktori-pruskaji',
		'filename': 'French autograph letter signed by German Empress Augusta Victoria (1898) - Nesvizh Museum-Reserve.jpg',
		'author_wikitext': 'Empress Augusta Victoria (1858–1921)',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1898',
		'description_en': 'Autograph letter in French (1898, black ink on folded heavy paper, 24 × 25 cm) signed by German Empress and Queen of Prussia Augusta Victoria ("Auguste Victorie"). Collection of the National Historical and Cultural Museum-Reserve "Nesvizh".',
		'description_be': 'Рукапісны ліст германскай імператрыцы і каралевы Прусіі Аўгусты Вікторыі на французскай мове з аўтографам (1898, 24 × 25 см). Са збору Нацыянальнага гісторыка-культурнага музея-запаведніка «Нясвіж».',
		'description_ru': 'Рукописное письмо германской императрицы и королевы Пруссии Августы Виктории на французском языке с автографом (1898, 24 × 25 см). Из собрания Национального историко-культурного музея-заповедника «Несвиж».',
		'categories': ('Augusta Viktoria of Schleswig-Holstein', 'Radziwiłł family', '1890s documents', 'Niasviž'),
	},
	{
		'slug': 'dokument-spisok',
		'filename': 'Grande Armee 5th Corps military service roster with red wax seal (1808) - National Historical Museum of Belarus.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1808',
		'description_en': 'French military service roster ("Grande Armée, 5e Corps — Services...") dated 1808 with red wax seal and official signatures. Collection of the National Historical Museum of the Republic of Belarus.',
		'description_be': 'Французскі вайсковы фармулярны спіс 5-га корпуса Вялікай арміі Напалеона з чырвонай сургучнай пячаткай (1808). З фондаў Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'description_ru': 'Французский военный формулярный список 5-го корпуса Великой армии Наполеона с красной сургучной печатью (1808). Из фондов Национального исторического музея Республики Беларусь.',
		'categories': ('Grande Armée', '1808 documents', 'National Historical Museum of Belarus'),
	},
	# --- B. Museum of Belarusian Polesie (Pinsk) GDL Legal Charters 1600-1794 (20) ---
	{
		'slug': 'vedomost-ocenochnaja',
		'filename': 'Estate inventory and appraisal of deceased nobleman Holenski in Lutsk (1600) - Pinsk Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1600',
		'description_en': 'Estate inventory and appraisal (1600) of the belongings of deceased nobleman Holenski compiled by his executors in Lutsk. Collection of the Museum of Belarusian Polesie (Pinsk).',
		'description_be': 'Ацэначная ведамасць маёмасці памерлага шляхціца Галенскага, складзеная апекунамі ў Луцку (1600). Са збору Музея Беларускага Палесся (Пінск).',
		'description_ru': 'Оценочная ведомость имущества умершего пана Голенского, составленная опекунами в Луцке (1600). Из собрания Музея Белорусского Полесья (Пинск).',
		'categories': ('Pinsk', 'Grand Duchy of Lithuania', '17th-century documents'),
	},
	{
		'slug': 'soglashenie',
		'filename': 'Land exchange agreement in Hryukavichy, Pinsk County (1602) - Pinsk Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1602',
		'description_en': 'Agreement (1602) on the exchange of land plots near Hryukavichy (Grivkovichi) in Pinsk County between Stefan Andreevich and Dominik Pavlovich Bohatko. Collection of the Museum of Belarusian Polesie (Pinsk).',
		'description_be': 'Пагадненне аб абмене зямельнымі ўчасткамі каля в. Грыўкавічы Пінскага павета паміж Стэфанам і Дамінікам Багаткамі (1602). Са збору Музея Беларускага Палесся (Пінск).',
		'description_ru': 'Соглашение об обмене земельными участками в окрестностях д. Гривковичи Пинского повета между Стефаном и Домиником Богатко (1602). Из собрания Музея Белорусского Полесья (Пинск).',
		'categories': ('Pinsk', 'Grand Duchy of Lithuania', '17th-century documents'),
	},
	{
		'slug': 'povestka',
		'filename': 'Court summons to Samuel Orda on complaint of Pinsk nobleman Stanislaw Szyrma (1615) - Pinsk Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1615',
		'description_en': 'Grand Duchy of Lithuania court summons (1615) addressed to Samuel Pavlovich Orda following a complaint by Pinsk County nobleman Stanisław Szyrma. Collection of the Museum of Belarusian Polesie (Pinsk).',
		'description_be': 'Судовая позва на імя Самуэля Паўлавіча Орды паводле скаргі пінскага шляхціца Станіслава Шырмы (1615). Са збору Музея Беларускага Палесся (Пінск).',
		'description_ru': 'Судебная повестка на имя Самуэля Павловича Орды по заявлению шляхтича Пинского повета Станислава Ширмы (1615). Из собрания Музея Белорусского Полесья (Пинск).',
		'categories': ('Pinsk', 'Grand Duchy of Lithuania', '17th-century documents'),
	},
	{
		'slug': 'pismo-zhalobnoe',
		'filename': 'Petition of nobleman Pawel Szyrma from Pinsk County court books (1649) - Pinsk Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1649',
		'description_en': 'Extract from the Pinsk County court books (1649): complaint by nobleman Paweł Szyrma addressed to the Stolnik of Brest and Vice-Starosta of Pinsk. Collection of the Museum of Belarusian Polesie (Pinsk).',
		'description_be': 'Выпіс з актавых кніг Пінскага павета: скарга шляхціца Паўла Шырмы берасцейскаму стольніку і пінскаму падстарасце (1649). Са збору Музея Беларускага Палесся (Пінск).',
		'description_ru': 'Выпись из актовых книг Пинского повета: жалоба шляхтича Павла Ширмы брестскому стольнику и подстаросте пинскому (1649). Из собрания Музея Белорусского Полесья (Пинск).',
		'categories': ('Pinsk', 'Grand Duchy of Lithuania', '17th-century documents'),
	},
	{
		'slug': 'postanovlenie',
		'filename': 'Decree of the Pinsk City Council on property dispute (1665) - Pinsk Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1665',
		'description_en': 'Extract from the burgomaster and councilor books of the City of Pinsk (1665): city council ruling in the property dispute between Maryna Zholtovskaya and furrier Leon. Collection of the Museum of Belarusian Polesie (Pinsk).',
		'description_be': 'Выпіс з бургамістарскіх і ратманскіх кніг г. Пінска: пастанова гарадской рады па маёмаснай спрэчцы (1665). Са збору Музея Беларускага Палесся (Пінск).',
		'description_ru': 'Выпись из бургомистрских и ратманских книг г. Пинска: решение городского совета по имущественному спору (1665). Из собрания Музея Белорусского Полесья (Пинск).',
		'categories': ('Pinsk', 'Grand Duchy of Lithuania', '17th-century documents'),
	},
	{
		'slug': 'akt-darenija-5',
		'filename': 'Pinsk County court extract granting Khleby estate to scribe Hryhory Szyrma (1677) - Pinsk Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1677',
		'description_en': 'Extract from the Pinsk County court books (1677) recording the induction into possession of the Khleby estate by Pinsk land scribe Hryhory Kazimierz Szyrma. Collection of the Museum of Belarusian Polesie (Pinsk).',
		'description_be': 'Выпіс з актавых кніг Пінскага павета аб уводзе ва ўладанне маёнткам Хлябы пінскага земскага пісара Рыгора Казіміра Шырмы (1677). Са збору Музея Беларускага Палесся (Пінск).',
		'description_ru': 'Выпись из актовых книг Пинского повета о вводе во владение имением Хлебы пинского земского писаря Григория Казимира Ширмы (1677). Из собрания Музея Белорусского Полесья (Пинск).',
		'categories': ('Pinsk', 'Grand Duchy of Lithuania', '17th-century documents'),
	},
	{
		'slug': 'akt-darenija-7',
		'filename': 'Pinsk land court extract on Pina River estate possession of Marcjanna Ciechanowicz (1682) - Pinsk Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1682',
		'description_en': 'Extract from the Pinsk County land court books (1682) recording the induction of Marcjanna Ciechanowicz into possession of a manor on the bank of the Pina River in Pinsk. Collection of the Museum of Belarusian Polesie (Pinsk).',
		'description_be': 'Выпіс з земскіх судовых кніг Пінскага павета аб уводзе Марцыяны Цэхановіч ва ўладанне сядзібай на беразе р. Піны ў Пінску (1682). Са збору Музея Беларускага Палесся (Пінск).',
		'description_ru': 'Выпись из земских судебных книг Пинского повета о вводе Марцианны Цеханович во владение усадьбой на берегу р. Пины в Пинске (1682). Из собрания Музея Белорусского Полесья (Пинск).',
		'categories': ('Pinsk', 'Grand Duchy of Lithuania', '17th-century documents'),
	},
	{
		'slug': 'akt-kupli-prodazhi-2',
		'filename': 'Grand Duchy of Lithuania Chancery extract on estate sale by Aleksander Polubinski (1722) - Pinsk Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1722',
		'description_en': 'Extract (1722) from the books of the Chancery of the Grand Duchy of Lithuania recording the 1675 Slonim sale of the Perkovichi, Hotovichi, and Shimonovshchizna estates by Aleksander Połubiński. Collection of the Museum of Belarusian Polesie (Pinsk).',
		'description_be': 'Выпіс з кніг канцылярыі ВКЛ (1722) аб продажы Аляксандрам Палубінскім маёнткаў Перкавічы, Гатовічы і Шыманоўшчызна. Са збору Музея Беларускага Палесся (Пінск).',
		'description_ru': 'Выпись из книг канцелярии ВКЛ (1722) о продаже Александром Полубинским имений Перковичи, Готовичи и Шимоновщизна. Из собрания Музея Белорусского Полесья (Пинск).',
		'categories': ('Pinsk', 'Grand Duchy of Lithuania', '18th-century documents'),
	},
	{
		'slug': 'zavezchanie-2',
		'filename': 'Will of Fyodor Horehlad-Vylazsky in Pinsk County (1723) - Pinsk Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1723',
		'description_en': 'Testament (1723) bequeathing the movable and immovable property of Fyodor Horehlad-Vylazsky to his nephew Ostap Petrovich Vylazsky-Horehlad. Collection of the Museum of Belarusian Polesie (Pinsk).',
		'description_be': 'Завяшчанне Фёдара Гаўрылавіча Гарагляда-Вылазскага свайму пляменніку Астапу Пятровічу (1723). Са збору Музея Беларускага Палесся (Пінск).',
		'description_ru': 'Завещание Фёдора Гаврииловича Горегляда-Вылазского своему племяннику Остапу Петровичу (1723). Из собрания Музея Белорусского Полесья (Пинск).',
		'categories': ('Pinsk', 'Grand Duchy of Lithuania', '18th-century documents'),
	},
	{
		'slug': 'akt-kupli-prodazhi-8',
		'filename': 'Deed of sale of Korneevshchina estate in Tupchitsy by Stefan Kuradovsky (1730) - Pinsk Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1730',
		'description_en': 'Deed of sale (1730) by Stefan Janovich Kuradovsky conveying one-third of the Korneevshchina estate in Tupchitsy for 120 Polish silver zlotys. Collection of the Museum of Belarusian Polesie (Pinsk).',
		'description_be': 'Акт куплі-продажу Стэфанам Курадоўскім трэцяй часткі маёнтка Карнееўшчына ў Тупчыцах за 120 польскіх злотых срэбрам (1730). Са збору Музея Беларускага Палесся (Пінск).',
		'description_ru': 'Акт купли-продажи Стефаном Курадовским третьей части имения Корнеевщина в Тупчицах за 120 польских злотых серебром (1730). Из собрания Музея Белорусского Полесья (Пинск).',
		'categories': ('Pinsk', 'Grand Duchy of Lithuania', '18th-century documents'),
	},
	{
		'slug': 'akt-kupli-prodazhi-11',
		'filename': 'Pinsk County land book extract on sale by Jan Jawosz to Aleksander Horehlad-Vylazsky (1731) - Pinsk Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1731',
		'description_en': 'Extract from the Pinsk County land books (1731) of a 1725 deed of sale by Jan Jawosz and his wife Katarzyna née Kołb to Aleksander Horehlad-Vylazsky. Collection of the Museum of Belarusian Polesie (Pinsk).',
		'description_be': 'Выпіс з земскіх кніг Пінскага павета (1731) аб продажы Янам Явашам з жонкай Кацярынай маёмасці Аляксандру Гарагляду-Вылазскаму. Са збору Музея Беларускага Палесся (Пінск).',
		'description_ru': 'Выпись из земских книг Пинского повета (1731) о продаже Яном Явошем с женой Екатериной имущества Александру Горегляду-Вылазскому. Из собрания Музея Белорусского Полесья (Пинск).',
		'categories': ('Pinsk', 'Grand Duchy of Lithuania', '18th-century documents'),
	},
	{
		'slug': 'zavezchanie-4',
		'filename': 'Will of Stefan Kuradovsky written in Kuradovo, Pinsk County (1742) - Pinsk Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1742',
		'description_en': 'Spiritual testament (1742) of Stefan Andreevich Kuradovsky in favor of his wife and son Piotr, written in Kuradovo on watermarked paper. Collection of the Museum of Belarusian Polesie (Pinsk).',
		'description_be': 'Духоўнае завяшчанне Стэфана Андрэевіча Курадоўскага жонцы і сыну Пятру, напісанае ў Курадаве (1742). Са збору Музея Беларускага Палесся (Пінск).',
		'description_ru': 'Духовное завещание Стефана Андреевича Курадовского жене и сыну Петру, написанное в Курадове (1742). Из собрания Музея Белорусского Полесья (Пинск).',
		'categories': ('Pinsk', 'Grand Duchy of Lithuania', '18th-century documents'),
	},
	{
		'slug': 'akt-darenija',
		'filename': 'Pinsk castle court extract of gift of Kuradovo and Kupyatichi estates by Jan Kuradovsky (1755) - Pinsk Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1755',
		'description_en': 'Extract from the Pinsk County castle court books (1755) recording the gift of estates in Kuradovo and Kupyatichi by Jan Andreevich Kuradovsky to his wife Anastasia. Collection of the Museum of Belarusian Polesie (Pinsk).',
		'description_be': 'Выпіс з замкавых актавых кніг Пінскага павета аб дарэнні Янам Курадоўскім маёнткаў у Курадаве і Купяцічах жонцы Анастасіі (1755). Са збору Музея Беларускага Палесся (Пінск).',
		'description_ru': 'Выпись из замковых актовых книг Пинского повета о дарении Яном Курадовским имений в Курадове и Купятичах жене Анастасии (1755). Из собрания Музея Белорусского Полесья (Пинск).',
		'categories': ('Pinsk', 'Grand Duchy of Lithuania', '18th-century documents'),
	},
	{
		'slug': 'akt-darenija-2',
		'filename': 'Deed of gift by Anna Litvinovich-Vylazskaya in Pinsk County (1756) - Pinsk Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1756',
		'description_en': 'Deed of gift (1756) by Anna Nikolaevna Litvinovich-Vylazskaya conveying an estate in Pinsk County in the presence of witnesses Andrzej Horehlad-Vylazsky and Jan Litvinovich. Collection of the Museum of Belarusian Polesie (Pinsk).',
		'description_be': 'Акт дарэння Ганны Літвіновіч-Вылазскай у Пінскім павеце (1756). Са збору Музея Беларускага Палесся (Пінск).',
		'description_ru': 'Акт дарения Анны Литвинович-Вылазской в Пинском повете (1756). Из собрания Музея Белорусского Полесья (Пинск).',
		'categories': ('Pinsk', 'Grand Duchy of Lithuania', '18th-century documents'),
	},
	{
		'slug': 'objazatelstvo',
		'filename': 'Legal obligation of Michal and Zofia Szolomicki in Pinsk City Court (1759) - Pinsk Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1759',
		'description_en': 'Legal obligation (1759) of Michał Ivanovich Szołomicki and his wife Zofia née Bohatko to ratify a deed of sale before the Pinsk city court. Collection of the Museum of Belarusian Polesie (Pinsk).',
		'description_be': 'Абавязацельства Міхаіла і Соф’і Шаламіцкіх пацвердзіць у Пінскім гродскім судзе акт куплі-продажу (1759). Са збору Музея Беларускага Палесся (Пінск).',
		'description_ru': 'Обязательство Михаила и Софьи Шоломицких подтвердить в Пинском городском суде акт купли-продажи (1759). Из собрания Музея Белорусского Полесья (Пинск).',
		'categories': ('Pinsk', 'Grand Duchy of Lithuania', '18th-century documents'),
	},
	{
		'slug': 'raspiska-2',
		'filename': 'Land lease receipt between Parakhonsk and Vylazy to Horodishche Benedictines (1760) - Pinsk Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1760',
		'description_en': 'Receipt (1760) recording the temporary transfer of land plots between Parakhonsk and Vylazy by nobleman Benedykt Horehlad-Vylazsky to the Benedictine monks of Horodishche. Collection of the Museum of Belarusian Polesie (Pinsk).',
		'description_be': 'Распіска аб часовай перадачы зямельных участкаў паміж Парахонскам і Вылазамі шляхціцам Бенедыктам Гараглядам-Вылазскім гарадзішчанскім бенедыктынцам (1760). Са збору Музея Беларускага Палесся (Пінск).',
		'description_ru': 'Расписка о временной передаче земельных участков между Парахонском и Вылазами шляхтичем Бенедиктом Гореглядом-Вылазским городищенским бенедиктинцам (1760). Из собрания Музея Белорусского Полесья (Пинск).',
		'categories': ('Pinsk', 'Grand Duchy of Lithuania', '18th-century documents'),
	},
	{
		'slug': 'raspiska-4',
		'filename': 'Financial receipt of 400 zlotys by Samuel Olpinski in Vysokoye (1761) - Pinsk Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1761',
		'description_en': 'Receipt (1761) recording the transfer of 400 zlotys by landowner Samuel Olpiński of Vysokoye to his wife Barbara Olpińska née Snarska. Collection of the Museum of Belarusian Polesie (Pinsk).',
		'description_be': 'Распіска землеўладальніка Самуіла Альпінскага з ваколіц Высокага аб перадачы жонцы Барбары 400 злотых (1761). Са збору Музея Беларускага Палесся (Пінск).',
		'description_ru': 'Расписка землевладельца Самуила Ольпинского из окрестностей Высокого о передаче жене Варваре 400 злотых (1761). Из собрания Музея Белорусского Полесья (Пинск).',
		'categories': ('Pinsk', 'Grand Duchy of Lithuania', '18th-century documents'),
	},
	{
		'slug': 'zavezchanie',
		'filename': 'Dowry will of Odarka Bohatko of Hryukavichy, Pinsk County (1775) - Pinsk Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1775',
		'description_en': 'Spiritual testament (1775) of Odarka Bohatko from Hryukavichy, Pinsk County, bequeathing her dowry to her husband Marcin Bohatko. Collection of the Museum of Belarusian Polesie (Pinsk).',
		'description_be': 'Духоўнае завяшчанне Адаркі Багатка з в. Грыўкавічы Пінскага павета мужу Марціну Багатку (1775). Са збору Музея Беларускага Палесся (Пінск).',
		'description_ru': 'Духовное завещание Одарки Богатко из д. Гривковичи Пинского повета мужу Мартину Богатко (1775). Из собрания Музея Белорусского Полесья (Пинск).',
		'categories': ('Pinsk', 'Grand Duchy of Lithuania', '18th-century documents'),
	},
	{
		'slug': 'razreshenie',
		'filename': 'Marriage dispensation by Bishop Joachim Daszkiewicz-Horbacki of Pinsk (1794) - Pinsk Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1794',
		'description_en': 'Episcopal marriage dispensation (1794) granted by Uniate Bishop Joachim Daszkiewicz-Horbacki of Pinsk to widower Hryts Kokhniuk of Konchytsy village. Collection of the Museum of Belarusian Polesie (Pinsk).',
		'description_be': 'Дазвол пінскага епіскапа Іаахіма Дашковіча-Гарбацкага жыхару в. Кончыцы Грыцу Кахнюку на шлюб (1794). Са збору Музея Беларускага Палесся (Пінск).',
		'description_ru': 'Разрешение пинского епископа Иоахима Дашковича-Горбацкого жителю д. Кончицы Грицу Кохнюку на брак (1794). Из собрания Музея Белорусского Полесья (Пинск).',
		'categories': ('Pinsk', 'Grand Duchy of Lithuania', '18th-century documents'),
	},
	# --- C. Maksim Bahdanovich Family Archival Certificates 1892-1903 (9) ---
	{
		'slug': 'dakument-svidtelstvo',
		'filename': 'Baptismal certificate No. 29 of Vadzim Bahdanovich, elder brother of Maksim Bahdanovich (1892) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1892-06-25',
		'description_en': 'Original baptismal certificate No. 29 (25 June 1892) issued by the Minsk Spiritual Consistory for Vadzim Bahdanovich, elder brother of Belarusian poet Maksim Bahdanovich. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Метрыка хрышчэння № 29 Вадзіма Адамавіча Багдановіча, старэйшага брата Максіма Багдановіча, ад 25 чэрвеня 1892 года. З фондаў Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Метрика крещения № 29 Вадима Адамовича Богдановича, старшего брата Максима Богдановича, от 25 июня 1892 года. Из фондов Литературного музея Максима Богдановича.',
		'categories': ('Adam Bahdanovich', 'Maksim Bahdanovich', '1890s documents', 'Documents of the Russian Empire'),
	},
	{
		'slug': 'pasvedchanne-svidtelstvo',
		'filename': 'Notarized copy of birth certificate No. 65 of Vadzim Bahdanovich (1896) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1896-04-16',
		'description_en': 'Notarized copy of birth and baptismal certificate No. 65 of Vadzim Adamavich Bahdanovich, certified on 16 April 1896 by notary Ivan Vasilyevich Shakhnovich. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Натарыяльна завераная копія пасведчання № 65 аб нараджэнні і хрышчэнні Вадзіма Адамавіча Багдановіча ад 16 красавіка 1896 года. З фондаў Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Нотариально заверенная копия свидетельства № 65 о рождении и крещении Вадима Адамовича Богдановича от 16 апреля 1896 года. Из фондов Литературного музея Максима Богдановича.',
		'categories': ('Adam Bahdanovich', 'Maksim Bahdanovich', '1890s documents', 'Documents of the Russian Empire'),
	},
	{
		'slug': 'vipska-metricheskaja-vipiska-2',
		'filename': 'Death certificate extract for Maria Bahdanovich, mother of Maksim Bahdanovich (1899) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1899',
		'description_en': 'Metric register death extract (1899) issued by the Church of the Mother of God Joy of All Who Sorrow at the Nizhny Novgorod Provincial Zemstvo Hospital recording the death of Maria Bahdanovich, mother of Maksim Bahdanovich. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Метрычная выпіска Скарбяшчэнскай царквы Ніжагародскай губернскай земскай бальніцы аб смерці Марыі Апанасаўны Багдановіч, маці Максіма Багдановіча (1899). З фондаў Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Метрическая выписка Скорбященской церкви Нижегородской губернской земской больницы о смерти Марии Афанасьевны Богданович, матери Максима Богдановича (1899). Из фондов Литературного музея Максима Богдановича.',
		'categories': ('Adam Bahdanovich', 'Maksim Bahdanovich', '1890s documents', 'Documents of the Russian Empire'),
	},
	{
		'slug': 'pasvedchanne-svidtelstvo-2',
		'filename': 'Marriage certificate No. 122 of Adam Bahdanovich and Aleksandra Volzhina in Nizhny Novgorod (1899) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1899-02-09',
		'description_en': 'Marriage certificate No. 122 recording the marriage of Adam Bahdanovich and Aleksandra Pavlovna Volzhina on 9 February 1899 at the Three Hierarchs Church in Nizhny Novgorod. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Пасведчанне № 122 аб шлюбе Адама Ягоравіча Багдановіча і Аляксандры Паўлаўны Волжынай у Ніжагародскай Трохсвяціцельскай царкве ад 9 лютага 1899 года. З фондаў Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Свидетельство № 122 о браке Адама Егоровича Богдановича и Александры Павловны Волжиной в Нижегородской Трёхсвятительской церкви от 9 февраля 1899 года. Из фондов Литературного музея Максима Богдановича.',
		'categories': ('Adam Bahdanovich', '1890s documents', 'Documents of the Russian Empire'),
	},
	{
		'slug': 'pasvedchanne-svidtelstvo-3',
		'filename': 'Copy of marriage certificate of Adam Bahdanovich and Aleksandra Volzhina (13 August 1899) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1899-08-13',
		'description_en': 'Certified copy (13 August 1899) of the marriage certificate of Adam Bahdanovich and Aleksandra Pavlovna Volzhina at the Three Hierarchs Church in Nizhny Novgorod. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Копія пасведчання аб шлюбе Адама Багдановіча і Аляксандры Волжынай ад 13 жніўня 1899 года. З фондаў Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Копия свидетельства о браке Адама Богдановича и Александры Волжиной от 13 августа 1899 года. Из фондов Литературного музея Максима Богдановича.',
		'categories': ('Adam Bahdanovich', '1890s documents', 'Documents of the Russian Empire'),
	},
	{
		'slug': 'vipska-metricheskaja-vipiska',
		'filename': 'Birth and baptism metric extract for child of Adam Bahdanovich in Nizhny Novgorod (1900) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1900',
		'description_en': 'Metric register extract (1900) issued by the Three Hierarchs Church in Nizhny Novgorod recording the birth and baptism of a child of Collegiate Registrar Adam Bahdanovich. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Метрычная выпіска Ніжагародскай Трохсвяціцельскай царквы аб нараджэнні і хрышчэнні дзіцяці калежскага рэгістратара Адама Багдановіча (1900). З фондаў Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Метрическая выписка Нижегородской Трёхсвятительской церкви о рождении и крещении ребёнка коллежского регистратора Адама Богдановича (1900). Из фондов Литературного музея Максима Богдановича.',
		'categories': ('Adam Bahdanovich', '1900s documents', 'Documents of the Russian Empire'),
	},
	{
		'slug': 'vipska-vipis-iz-metricheskoji-knigi',
		'filename': 'Death metric extract from Koreiz Ascension Church, Yalta County (1902) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1902',
		'description_en': 'Death metric register extract for 1902 issued by the clergy of the Ascension Church in Koreiz, Yalta County, Taurida Governorate (Bahdanovich family archive). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Выпіска з метрычнай кнігі аб памерлых Карэізскай Ушэсцеўскай царквы Ялцінскага павета Таўрычаскай губерні (1902, архіў сям’і Багдановічаў). З фондаў Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Выписка из метрической книги об умерших Кореизской Вознесенской церкви Ялтинского уезда Таврической губернии (1902, архив семьи Богдановичей). Из фондов Литературного музея Максима Богдановича.',
		'categories': ('Adam Bahdanovich', '1900s documents', 'Documents of the Russian Empire'),
	},
	{
		'slug': 'vipska-vipiska-iz-metricheskih-knig',
		'filename': 'Handwritten copy of birth metric extract No. 598 of Nikolai Bahdanovich (1903) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Adam Bahdanovich (1862–1940)',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1903-12-10',
		'description_en': 'Handwritten copy by Adam Bahdanovich (10 December 1903) of birth metric extract No. 598 for his son Nikolai Adamavich Bahdanovich (Myakota), born 1 December 1903 in Nizhny Novgorod. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Рукапісная копія метрычнай выпіскі № 598 (рукой Адама Багдановіча, 10 снежня 1903) аб нараджэнні Мікалая Адамавіча Багдановіча (Мякоты). З фондаў Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Рукописная копия метрической выписки № 598 (рукой Адама Богдановича, 10 декабря 1903) о рождении Николая Адамовича Богдановича (Мякоты). Из фондов Литературного музея Максима Богдановича.',
		'categories': ('Adam Bahdanovich', '1900s documents', 'Documents of the Russian Empire'),
	},
	{
		'slug': 'vipska-vipiska-iz-metricheskih-knig-2',
		'filename': 'Birth metric extract No. 597 of Pavel Bahdanovich, Nizhny Novgorod (1903) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1903',
		'description_en': 'Birth metric extract No. 597 (1903) from the Mariinsky Maternity Institution in Nizhny Novgorod recording the birth of Pavel Adamavich Bahdanovich (Myakota). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Метрычная выпіска № 597 Марыінскай радзільнай установы Ніжняга Ноўгарада аб нараджэнні Паўла Адамавіча Багдановіча (Мякоты) (1903). З фондаў Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Метрическая выписка № 597 Мариинского родовспомогательного заведения Нижнего Новгорода о рождении Павла Адамовича Богдановича (Мякоты) (1903). Из фондов Литературного музея Максима Богдановича.',
		'categories': ('Adam Bahdanovich', '1900s documents', 'Documents of the Russian Empire'),
	},
	# --- D. Regional Belarusian Civil, Passport & Military Records 1895-1904 (8) ---
	{
		'slug': 'dakument-klirovaja-vedomost-cerkvi-172-go-pehotnogo-lidskogo-polka',
		'filename': 'Clerical register of the Holy Trinity Church of the 172nd Lida Infantry Regiment (1904) - Lida Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1904',
		'description_en': 'Title page of the 1904 clerical register (клировая ведомость) of the Holy Trinity Church of the 172nd Lida Infantry Regiment. Collection of the Lida Historical and Art Museum.',
		'description_be': 'Кліравая ведамасць Свята-Троіцкай царквы 172-га пяхотнага Лідскага палка (1904). З фондаў Лідскага гісторыка-мастацкага музея.',
		'description_ru': 'Клировая ведомость Свято-Троицкой церкви 172-го пехотного Лидского полка (1904). Из фондов Лидского историко-художественного музея.',
		'categories': ('Lida', '1900s documents', 'Documents of the Russian Empire'),
	},
	{
		'slug': 'posluzhnoi-spisok-sostavlennyi-4-marta-1897-g-s-biograficheskimi-dannymi-i-dannymi-o-voennoi-sluzhbe-venzhika-s-o-dlia-prediavleniia-v-gimnaziiu-ego-synu-venzhiku-a-s',
		'filename': 'Military service record of Staff Captain S. O. Venzhik (4 March 1897) - Baranavichy Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1897-03-04',
		'description_en': 'Copy of the military service record (Послужной список, 4 March 1897) of Staff Captain Stefan Osipovich Venzhik of the Syzran Reserve Battalion, issued for his son\'s gymnasium admission. Collection of the Baranavichy Museum of Local Lore.',
		'description_be': 'Паслужны спіс штабс-капітана С. В. Венжыка ад 4 сакавіка 1897 года. Са збору Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Послужной список штабс-капитана С. О. Венжика от 4 марта 1897 года. Из собрания Барановичского краеведческого музея.',
		'categories': ('Baranavičy', '1890s documents', 'Documents of the Russian Empire'),
	},
	{
		'slug': 'vypiska-iz-ukaza-o-nagrazhdenii-shtabs-kapitana-s-o-venzhika-serebriannoi-medaliu-v-pamiat-tcarstvovaniia-aleksandra-iii-ot-15-maia-1897-g',
		'filename': 'Imperial decree extract awarding Staff Captain S. O. Venzhik the Alexander III Silver Medal (15 May 1897) - Baranavichy Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1897-05-15',
		'description_en': 'Extract from the Imperial decree of 15 May 1897 awarding Staff Captain Stefan Osipovich Venzhik the Silver Medal in Memory of the Reign of Emperor Alexander III. Collection of the Baranavichy Museum of Local Lore.',
		'description_be': 'Выпіска з імператарскага ўказа ад 15 мая 1897 года аб узнагароджанні штабс-капітана С. В. Венжыка сярэбраным медалём у памяць царавання Аляксандра III. Са збору Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Выписка из императорского указа от 15 мая 1897 года о награждении штабс-капитана С. О. Венжика серебряной медалью в память царствования Александра III. Из собрания Барановичского краеведческого музея.',
		'categories': ('Baranavičy', '1890s documents', 'Documents of the Russian Empire'),
	},
	{
		'slug': 'pasvedchanne-njasvzhskaji-mjashchank-lr-shved',
		'filename': 'Police identity certificate No. 5393 of Nesvizh burgher Leia Shved (1899) - Nesvizh Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1899-01-02',
		'description_en': 'Police identity certificate No. 5393 issued on 2 January 1899 by the Vilna City Police Administration to Nesvizh burgher Leia Rubinovna Shved. Collection of the Nesvizh Historical and Local Lore Museum.',
		'description_be': 'Пасведчанне № 5393 Віленскага гарадскога паліцэйскага ўпраўлення на імя нясвіжскай мяшчанкі Леі Швед ад 2 студзеня 1899 года. Са збору Нясвіжскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Удостоверение № 5393 Виленского городского полицейского управления на имя несвижской мещанки Леи Рубиновны Швед от 2 января 1899 года. Из собрания Несвижского историко-краеведческого музея.',
		'categories': ('Niasviž', '1890s documents', 'Documents of the Russian Empire'),
	},
	{
		'slug': 'pashpart-gadavi-njasvzhskaga-meshchanna-shmg-gavjazenskaga',
		'filename': 'One-year passport of Nesvizh burgher Shmuel Haviazienski (1898) - Nesvizh Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1898',
		'description_en': 'One-year internal passport (1898) issued to Nesvizh burgher Shmuel Movsha Haviazienski on watermarked Imperial stamped paper. Collection of the Nesvizh Historical and Local Lore Museum.',
		'description_be': 'Гадавы пашпарт нясвіжскага мешчаніна Шмуэля Моўшы Гавязенскага (1898). Са збору Нясвіжскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Годовой паспорт несвижского мещанина Шмуэля Мовши Гавезенского (1898). Из собрания Несвижского историко-краеведческого музея.',
		'categories': ('Niasviž', 'Passports of the Russian Empire', '1890s documents'),
	},
	{
		'slug': 'knzhka-pashpartnaja',
		'filename': 'Five-year passport booklet No. 1295 of Ivan Tsvirko (1895) - Nesvizh Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1895',
		'description_en': 'Five-year Imperial passport booklet No. 1295 issued in 1895 to Ivan Antonovich Tsvirko. Collection of the Nesvizh Historical and Local Lore Museum.',
		'description_be': 'Пяцігадовая пашпартная кніжка № 1295 на імя Івана Антонавіча Цвіркі (1895). Са збору Нясвіжскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Пятилетняя паспортная книжка № 1295 на имя Ивана Антоновича Цвирко (1895). Из собрания Несвижского историко-краеведческого музея.',
		'categories': ('Niasviž', 'Passports of the Russian Empire', '1890s documents'),
	},
	{
		'slug': 'vypiska-iz-metricheskoi-knigi-o-kreshchenii-malviny-zhdanovich',
		'filename': 'Baptismal extract from Kopyl parish church for Malvina Zhdanovich (1896) - Kopyl Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1896',
		'description_en': 'Extract (1896) from the 1867 baptismal metric book of the Kopyl Roman Catholic parish church recording the birth and baptism of Malvina Zhdanovich. Collection of the Kopyl District Museum of Local Lore.',
		'description_be': 'Выпіска (1896) з метрычнай кнігі Капыльскага парафіяльнага касцёла за 1867 г. аб хрышчэнні Мальвіны Ждановіч. Са збору Капыльскага раённага краязнаўчага музея.',
		'description_ru': 'Выписка (1896) из метрической книги Копыльского приходского костёла за 1867 г. о крещении Мальвины Жданович. Из собрания Копыльского районного краеведческого музея.',
		'categories': ('Kapyĺ', '1890s documents', 'Documents of the Russian Empire'),
	},
	{
		'slug': 'vypiska-iz-metricheskoi-knigi-o-kreshchenii-adama-zhdanovicha',
		'filename': 'Baptismal extract from Kopyl parish church for Adam Zhdanovich (1896) - Kopyl Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1896',
		'description_en': 'Extract (1896) from the 1879 baptismal metric book of the Kopyl Roman Catholic parish church recording the birth and baptism of Adam Zhdanovich. Collection of the Kopyl District Museum of Local Lore.',
		'description_be': 'Выпіска (1896) з метрычнай кнігі Капыльскага парафіяльнага касцёла за 1879 г. аб хрышчэнні Адама Ждановіча. Са збору Капыльскага раённага краязнаўчага музея.',
		'description_ru': 'Выписка (1896) из метрической книги Копыльского приходского костёла за 1879 г. о крещении Адама Ждановича. Из собрания Копыльского районного краеведческого музея.',
		'categories': ('Kapyĺ', '1890s documents', 'Documents of the Russian Empire'),
	},
]


def main() -> None:
	'''Upload Batch 10 archival charters and records and run Commons audit.'''
	os.environ['PYWIKIBOT_DIR'] = DEFAULT_PYWIKIBOT_DIR
	import pywikibot

	pywikibot.config.put_throttle = 2.5
	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	receipts_path = Path('batch10_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists():
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_slugs = {r['slug'] for r in receipts if r.get('status') in ('uploaded', 'duplicate_sha1')}

	base_dir = Path('downloads/batch10')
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
			author_death_years=spec['author_death_years'],
			allow_anonymous_override=spec['allow_anonymous_override'],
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
			use_artwork_template=False,
		)

		summary = f'Upload public domain historical document from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
				if any(k in low for k in ['error', 'incorrect', 'unknown (other)', 'problem', 'invalid', 'untagged', 'no license']):
					bad.append((t, ct))

	cat_list = sorted(all_cats)
	redlinks: list[str] = []
	for i in range(0, len(cat_list), 50):
		cres = commons_site.simple_request(action='query', titles='|'.join(cat_list[i:i + 50])).submit()
		for p in cres['query']['pages'].values():
			if 'missing' in p:
				redlinks.append(p['title'])

	print(f'BATCH 10 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
