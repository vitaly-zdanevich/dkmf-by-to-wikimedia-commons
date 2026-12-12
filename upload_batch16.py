'''Upload curated, visually & legally verified Batch 16 (24 historical documents & 1905 Brest postcard).

Completes the pre-1906 flat 2D archival document pool on dkmf.by (1638-1905):
- 1793 Royal Charter signed by King Stanisław August Poniatowski in Hrodna,
  1861 Emancipation Manifesto of Emperor Alexander II, and 1797-1865 charters
  (Hudzevichy State Literary and Local Lore Museum)
- 1638 Brest Starostwo court extract, 1779 Brest Voivodeship protocol, and
  1780 copy of 1696 land deed (Museum of the History of Brest)
- 1700 Orsha Castle Court extract (Hrodna Historical Museum)
- 1654 Pinsk deed of gift (Museum of Belarusian Polesie)
- 1891-1895 telegram from Alexandre Saint-Yves d'Alveydre (1842-1909) to
  Princess Catherine Radziwiłł and 1900 Minsk Governorate Peasant Affairs journal
  (Nesvizh Museum-Reserve)
- 1900 high-resolution (1361x2128) Lida St. Michael Archangel Cathedral register,
  1897 Zabrezze church register, 1905 Uzda church buildings description,
  1860 Archbishop of Mogilev letter, 1866-1905 regional nobility/civil/passport
  certificates, and a 1905 postcard of Brest-Litovsk Central Railway Station.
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
	{
		'slug': 'gramata-4',
		'filename': 'Royal charter signed by King Stanislaw August Poniatowski in Hrodna (6 May 1793) - Hudzevichy Museum.jpg',
		'author_wikitext': 'Chancery of King Stanisław August Poniatowski',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1793-05-06',
		'description_en': 'Royal charter written in Hrodna on 6 May 1793 and bearing the signature and seal of King Stanisław August Poniatowski during the 1793 Grodno Sejm period. Collection of the Hudzevichy State Literary and Local Lore Museum.',
		'description_be': 'Каралеўская грамата Станіслава Аўгуста Панятоўскага, напісаная 6 мая 1793 года ў Гродне, з подпісам і пячаткай караля. Са збору Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Королевская грамота Станислава Августа Понятовского от 6 мая 1793 года (Гродно) с подписью и печатью короля. Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('Stanisław August Poniatowski', '1793 documents', 'Grand Duchy of Lithuania', 'Hrodna'),
	},
	{
		'slug': 'manfest-ab-admene-prigonnaga-ladu',
		'filename': 'Emancipation Manifesto of Emperor Alexander II abolishing serfdom sent to Hudzevichy Church (1861) - Hudzevichy Museum.jpg',
		'author_wikitext': 'Chancery of Emperor Alexander II of Russia',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1861',
		'description_en': 'Printed 1861 Emancipation Manifesto of Emperor Alexander II abolishing serfdom in the Russian Empire ("Божіею милостію Мы, Александръ Вторый..."), sent to the parish church of Hudzevichy. Collection of the Hudzevichy State Literary and Local Lore Museum.',
		'description_be': 'Друкаваны Маніфест імператара Аляксандра II аб адмене прыгоннага права, дасланы ў Гудзевіцкую царкву ў 1861 годзе. Са збору Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Печатный Манифест императора Александра II об отмене крепостного права, присланный в Гудевичскую церковь в 1861 году. Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('1861 documents', 'History of Belarus'),
	},
	{
		'slug': 'pismo-otkritoe-brest-litovsk-centralniji-vokzal',
		'filename': 'Brest-Litovsk Central Railway Station postcard (1901-1905) - Brest Regional Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1901|1905}}',
		'description_en': 'Early 1900s postcard depicting the historic Brest-Litovsk Central Railway Station ("Брестъ-Литовскъ. Центральный вокзалъ", 1901–1905). Collection of the Brest Regional Local Lore Museum.',
		'description_be': 'Паштовая картка «Брэст-Літоўск. Цэнтральны вакзал» (1901–1905). Са збору Брэсцкага абласнога краязнаўчага музея.',
		'description_ru': 'Открытое письмо «Брест-Литовск. Центральный вокзал» (1901–1905). Из собрания Брестского областного краеведческого музея.',
		'categories': ('Brest (Belarus)', 'Postcards of Belarus', '1905 postcards'),
	},
	{
		'slug': 'dokument-vypiska-iz-knigi-aktov-beresteiskogo-starostva',
		'filename': 'Extract from the court act books of the Brest Starostwo (1638) - Museum of the History of Brest.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1638',
		'description_en': '1638 Grand Duchy of Lithuania manuscript extract from the act books of the Brest Starostwo with papered seal. Collection of the Museum of the History of Brest.',
		'description_be': 'Выпіс з кнігі актаў Берасцейскага староства Вялікага Княства Літоўскага (1638). Са збору Музея гісторыі горада Брэста.',
		'description_ru': 'Выписка из книги актов Берестейского староства Великого княжества Литовского (1638). Из собрания Музея истории города Бреста.',
		'categories': ('1638 documents', '17th-century documents', 'Grand Duchy of Lithuania', 'Brest (Belarus)'),
	},
	{
		'slug': 'dokument-vipiska-iz-protokola-brestskogo-zemskogo-voevodstva',
		'filename': 'Extract from the Brest Land Court protocol on Borshchevo estate for Jan Ostaniewicz (18 August 1779) - Museum of the History of Brest.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1779-08-18',
		'description_en': 'Manuscript extract from the protocol of the Chancery of Brest Land Court (18 August 1779) concerning possession of the Borshchevo estate, issued to Jan Ostaniewicz. Collection of the Museum of the History of Brest.',
		'description_be': 'Выпіс з пратакола канцылярыі Брэсцкага земскага ваяводства аб валоданні маёнткам Баршчова, выдадзены Яну Астаневічу (18 жніўня 1779). Са збору Музея гісторыі горада Брэста.',
		'description_ru': 'Выписка из протокола канцелярии Брестского земского воеводства о владении имением Борщево, выданная Яну Останевичу (18 августа 1779). Из собрания Музея истории города Бреста.',
		'categories': ('1779 documents', '18th-century documents', 'Grand Duchy of Lithuania', 'Brest (Belarus)'),
	},
	{
		'slug': 'dokument-kopiia-1780-g-o-kuple-prodazhe-zemli-v-beresteiskom-voevodstve-1696g',
		'filename': '1780 certified copy of a 1696 land sale deed in Brest Voivodeship - Museum of the History of Brest.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1780',
		'description_en': '1780 manuscript certified copy of a 1696 deed of purchase and sale of land in Brest Voivodeship of the Grand Duchy of Lithuania. Collection of the Museum of the History of Brest.',
		'description_be': 'Рукапісная копія 1780 года дакумента 1696 года аб куплі-продажы зямлі ў Берасцейскім ваяводстве ВКЛ. Са збору Музея гісторыі горада Брэста.',
		'description_ru': 'Рукописная копия 1780 года документа 1696 года о купле-продаже земли в Берестейском воеводстве ВКЛ. Из собрания Музея истории города Бреста.',
		'categories': ('1780 documents', '18th-century documents', 'Grand Duchy of Lithuania', 'Brest (Belarus)'),
	},
	{
		'slug': 'z-knig-grodskikh-arshanskaga-paveta',
		'filename': 'Extract from Orsha County Castle Court books on complaint of Jan Franciszek Korwin Gosiewski (1700) - Hrodna Historical Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1700',
		'description_en': 'Polish-language manuscript extract (1700) from the castle court books of Orsha County recording a complaint by Hrodna podstoli Jan Franciszek Korwin Gosiewski against Marcjan Szentyło. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Выпіс з гродскіх кніг Аршанскага павета са скаргай гродзенскага падстолія Яна Францішка Корвін-Гансеўскага (1700). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Выписка из гродских книг Оршанского повета с жалобой гродненского подстолия Яна Франтишка Корвин-Гонсевского (1700). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('1700 documents', 'Grand Duchy of Lithuania', 'Orša', 'Hrodna'),
	},
	{
		'slug': 'akt-darenija-4',
		'filename': 'Deed of gift of land by Yemelyan Litvinovich-Vylazsky to his daughter Feodora (1654) - Pinsk Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1654',
		'description_en': '1654 Grand Duchy of Lithuania deed of gift transferring a land plot from Yemelyan Mironovich Litvinovich-Vylazsky to his daughter Feodora. Collection of the Museum of Belarusian Polesie (Pinsk).',
		'description_be': 'Акт дарэння зямельнага ўчастка Емяльянам Літвіновічам-Вылазскім дачцэ Феадоры (1654). Са збору Музея Беларускага Палесся (Пінск).',
		'description_ru': 'Акт дарения земельного участка Емельяном Литвиновичем-Вылазским дочери Феодоре (1654). Из собрания Музея Белорусского Полесья (Пинск).',
		'categories': ('1654 documents', '17th-century documents', 'Grand Duchy of Lithuania', 'Pinsk'),
	},
	{
		'slug': 'telegramma-kniagine-katerine-radzivill',
		'filename': 'Telegram from Marquis Alexandre Saint-Yves d Alveydre to Princess Catherine Radziwill (1891-1895) - Nesvizh Museum-Reserve.jpg',
		'author_wikitext': 'Alexandre Saint-Yves d’Alveydre (1842–1909)',
		'author_death_years': {'Аляксандр Сен - Іў, маркіз Альвейдр': 1909},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1891|1895}}',
		'description_en': 'Imperial Russian telegraph form (No. 40524, 1891–1895) addressed to Princess Catherine Radziwiłł ("Princesse Radziwill, 2 Kournietschny Pereoulok, Pbg") sent by Marquis Alexandre Saint-Yves d’Alveydre (1842–1909). Collection of the National Historical and Cultural Museum-Reserve "Nesvizh".',
		'description_be': 'Тэлеграма маркіза Аляксандра Сен-Іва д’Альвейдра княгіні Кацярыне Радзівіл (1891–1895). Са збору Нацыянальнага гісторыка-культурнага музея-запаведніка «Нясвіж».',
		'description_ru': 'Телеграмма маркиза Александра Сен-Ива д’Альвейдра княгине Екатерине Радзивилл (1891–1895). Из собрания Национального историко-культурного музея-заповедника «Несвиж».',
		'categories': ("Alexandre Saint-Yves d'Alveydre", 'Radziwiłł family', '1895 documents', 'Niasviž'),
	},
	{
		'slug': 'dakument-zhurnal-minskago-gubernskago-po-krestjanskim-dlam-prisutstvja-kopja',
		'filename': 'Journal of the Minsk Governorate Board for Peasant Affairs, copy (1900) - Nesvizh Museum-Reserve.jpg',
		'author_wikitext': 'Minsk Governorate Board for Peasant Affairs',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1900',
		'description_en': 'Handwritten certified copy of the Journal of the Minsk Governorate Board for Peasant Affairs (1900, Slutsk County matters). Collection of the National Historical and Cultural Museum-Reserve "Nesvizh".',
		'description_be': 'Копія журнала Мінскай губернскай прысутнасці па сялянскіх справах (1900). Са збору Нацыянальнага гісторыка-культурнага музея-запаведніка «Нясвіж».',
		'description_ru': 'Копия журнала Минского губернского по крестьянским делам присутствия (1900). Из собрания Национального историко-культурного музея-заповедника «Несвиж».',
		'categories': ('1900 documents', 'History of Belarus', 'Niasviž'),
	},
	{
		'slug': 'dakument-vedomost-o-cerkvi-mihailo---arhangelskoji-sobornoji-v-g-lida',
		'filename': 'Clerical register of St. Michael Archangel Cathedral in Lida (1900) - Lida Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1900',
		'description_en': 'First leaf of the 1900 clerical register ("Ведомость о церкви Михаило-Архангельской Соборной в г. Лида") documenting the parish and clergy of St. Michael the Archangel Cathedral in Lida. Collection of the Lida Historical and Art Museum.',
		'description_be': 'Кліравая ведамасць Міхайла-Архангельскага сабора ў г. Ліда за 1900 год. Са збору Лідскага гісторыка-мастацкага музея.',
		'description_ru': 'Клировая ведомость о Михаило-Архангельской соборной церкви в г. Лида за 1900 год. Из собрания Лидского историко-художественного музея.',
		'categories': ('1900 documents', 'Lida'),
	},
	{
		'slug': 'dakument-vedomost-o-cerkvi-sostojazcheji-v-sele-zabreze-oshmjanskago-uezda-vilejiskoji-guberni-volozhinskago-blagochinja-litovskoji-eparhii-za-1897-god',
		'filename': 'Clerical register of Zabrezze parish church, Ashmyany County, Valozhyn Deanery (1897) - Minsk Regional Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1897',
		'description_en': '1897 clerical register ("Ведомость о церкви") of the parish church in Zabrezze, Ashmyany County, Vilna Governorate, Valozhyn Deanery. Collection of the Minsk Regional Local Lore Museum.',
		'description_be': 'Ведамасць аб царкве ў сяле Забрэззе Ашмянскага павета Валожынскага благачыння за 1897 год. Са збору Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Ведомость о церкви в селе Забрезье Ошмянского уезда Воложинского благочиния за 1897 год. Из собрания Минского областного краеведческого музея.',
		'categories': ('1897 documents', 'Valožyn'),
	},
	{
		'slug': 'opisanie-novykh-postroek-pri-uzdenskoi-tcerkvi',
		'filename': 'Description of new clergy buildings at Saints Peter and Paul Church in Uzda (1905) - Uzda Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1905',
		'description_en': '1905 manuscript description of new clergy buildings erected in 1903–1904 at the Saints Peter and Paul Church in Uzda, Ihumen County, Minsk Diocese. Collection of the Uzda District Historical and Local Lore Museum.',
		'description_be': 'Апісанне новых пабудоў пры Уздзенскай Петрапаўлаўскай царкве Ігуменскага павета (1905). Са збору Уздзенскага раённага гісторыка-краязнаўчага музея.',
		'description_ru': 'Описание новых построек для причта Узденской Петропавловской церкви Игуменского уезда (1905). Из собрания Узденского районного историко-краеведческого музея.',
		'categories': ('1905 documents', 'Uzda'),
	},
	{
		'slug': 'lst-90',
		'filename': 'Letter of the Roman Catholic Archbishop of Mogilev to the vicar priest of Kastsyukovichy parish (1860) - Belarusian History of Religion Museum.jpg',
		'author_wikitext': 'Archdiocese of Mohilev Chancery',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1860',
		'description_en': 'Official 1860 letter from the Roman Catholic Archbishop and Metropolitan of Mogilev to the vicar priest of Kastsyukovichy parish church. Collection of the Belarusian State Museum of the History of Religion / Museum Fund of Belarus.',
		'description_be': 'Ліст Магілёўскага рымска-каталіцкага архібіскупа і мітрапаліта да вікарнага ксяндза Касцюковіцкага касцёла (1860).',
		'description_ru': 'Письмо Могилёвского римско-католического архиепископа и митрополита к викарному ксендзу Костюковичского приходского костёла (1860).',
		'categories': ('1860 documents', 'Kasciukovičy'),
	},
	{
		'slug': 'dagavor',
		'filename': 'Polish dowry contract of Krystyna Bialokoz for her daughter Katarzyna (1 July 1797) - Hudzevichy Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1797-07-01',
		'description_en': 'Polish manuscript dowry agreement dated 1 July 1797 by Krystyna Białokoz granting a dowry of 500 zlotys for her daughter Katarzyna. Collection of the Hudzevichy State Literary and Local Lore Museum.',
		'description_be': 'Дагавор Крысціны Белакоз аб пасагу ў 500 злотых за дачкой Кацярынай на польскай мове (1 ліпеня 1797). Са збору Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Договор Кристины Белокоз о приданом в 500 злотых за дочерью Екатериной на польском языке (1 июля 1797). Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('1797 documents', '18th-century documents', 'History of Belarus'),
	},
	{
		'slug': 'pasvedchanne-20',
		'filename': 'Certificate issued to Stanislaw Onufriyevich Eismont (18 December 1864) - Hudzevichy Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1864-12-18',
		'description_en': 'Official stamped manuscript certificate issued to Stanisław Onufriyevich Eismont on 18 December 1864. Collection of the Hudzevichy State Literary and Local Lore Museum.',
		'description_be': 'Пасведчанне, выдадзенае Станіславу Ануфрыевічу Эйсманту (18 снежня 1864). Са збору Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Свидетельство, выданное Станиславу Онуфриевичу Эйсмонту (18 декабря 1864). Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('1864 documents', 'History of Belarus'),
	},
	{
		'slug': 'pasvedchanne-95',
		'filename': 'Employment testimonial of assistant estate steward Stanislaw Eismont (17 April 1865) - Hudzevichy Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1865-04-17',
		'description_en': 'Polish manuscript employment certificate dated 17 April 1865 attesting that Stanisław Onufriyevich Eismont served as assistant estate steward from 15 September 1857 to 17 April 1865. Collection of the Hudzevichy State Literary and Local Lore Museum.',
		'description_be': 'Пасведчанне аб працы Станіслава Ануфрыевіча Эйсманта памочнікам эканома ў 1857–1865 гг. (17 красавіка 1865). Са збору Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Удостоверение о работе Станислава Онуфриевича Эйсмонта помощником эконома в 1857–1865 гг. (17 апреля 1865). Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('1865 documents', 'History of Belarus'),
	},
	{
		'slug': 'null-1-74',
		'filename': 'Nobility confirmation certificate for Stanislaw Hodycki-Cwirko (1866) - Lyuban Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1866',
		'description_en': '1866 official stamped certificate confirming the 2nd-class nobility status of Stanisław Dominikovich Hodycki-Ćwirko. Collection of the Lyuban Museum of People’s Glory.',
		'description_be': 'Пасведчанне аб пацвярджэнні дваранства Станіслава Дамінікавіча Гадыцкага-Цвіркі (1866). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Удостоверение о подтверждении в правах дворянства Станислава Доминиковича Годыцкого-Цвирко (1866). Из собрания Любанского музея народной славы.',
		'categories': ('1866 documents', 'Liubań'),
	},
	{
		'slug': 'vypiska-iz-krepostnoi-knigi-po-novogrudskomu-uezdu-minskogo-notarialnogo-arkhiva-za-1888-g-12-str-185-188-38',
		'filename': 'Notarial deed book extract for Novogrudok County issued to I. O. Zaidel (27 August 1888) - Baranavichy Museum.jpg',
		'author_wikitext': 'Minsk Notarial Archive',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1888-08-27',
		'description_en': 'Stamped extract from the Novogrudok County deed register of the Minsk Notarial Archive for 1888, issued to I. O. Zaidel on 27 August 1888. Collection of the Baranavichy Local Lore Museum.',
		'description_be': 'Выпіс з крэпасной кнігі Навагрудскага павета Мінскага натарыяльнага архіва, выдадзены І. В. Зайдэлю (27 жніўня 1888). Са збору Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Выписка из крепостной книги Новогрудского уезда Минского нотариального архива, выданная И. О. Зайделю (27 августа 1888). Из собрания Барановичского краеведческого музея.',
		'categories': ('1888 documents', 'Navahrudak', 'Baranavičy'),
	},
	{
		'slug': 'vvodnyi-list-o-vstuplenii-vo-vladenie-uchastkom-svoiashki-zaidelia-i-o',
		'filename': 'Induction writ into possession of Svoyashki estate in Novogrudok County for I. O. Zaidel (1889) - Baranavichy Museum.jpg',
		'author_wikitext': 'Minsk District Court',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1889',
		'description_en': 'Stamped official induction writ ("Вводный лист", 1889) placing I. O. Zaidel into legal possession of the Svoyashki land plot in Novogrudok County, Minsk Governorate. Collection of the Baranavichy Local Lore Museum.',
		'description_be': 'Уводны ліст аб уступленні І. В. Зайдэля ва ўладанне ўчасткам Сваяшкі Навагрудскага павета Мінскай губерні (1889). Са збору Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Вводный лист о вступлении И. О. Зайделя во владение участком Свояшки Новогрудского уезда Минской губернии (1889). Из собрания Барановичского краеведческого музея.',
		'categories': ('1889 documents', 'Navahrudak', 'Baranavičy'),
	},
	{
		'slug': 'udostoverenie-1',
		'filename': 'Senate Heraldry Department nobility certificate No. 2797 for Adam Zhdanovich (1898) - Kopyl Museum.jpg',
		'author_wikitext': 'Department of Heraldry of the Governing Senate',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '1898',
		'description_en': 'Printed and sealed nobility certificate No. 2797 issued by the Department of Heraldry of the Governing Senate in Saint Petersburg (1898) confirming the noble status of Adam Zhdanovich (b. 1879). Collection of the Kopyl District Local Lore Museum.',
		'description_be': 'Пасведчанне № 2797 Дэпартамента геральдыкі Урадавага Сената аб прызнанні дваранства Адама Ждановіча (1898). Са збору Капыльскага раённага краязнаўчага музея.',
		'description_ru': 'Свидетельство № 2797 Департамента герольдии Правительствующего Сената о признании дворянства Адама Ждановича (1898). Из собрания Копыльского районного краеведческого музея.',
		'categories': ('1898 documents', 'Kapyĺ'),
	},
	{
		'slug': 'zavezchanie-domashnee-duhovnoe',
		'filename': 'Private last will and testament attested by parish priest in Kruhlaye area (1888) - Kruhlaye Museum.jpg',
		'author_wikitext': 'Leon Semyonovich Grechikhin (1888)',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '1888',
		'description_en': 'Handwritten 1888 private spiritual will and testament ("Домашнее духовное завещание") of Leon Semyonovich Grechikhin, attested by the parish priest and church seal. Collection of the Kruhlaye District Historical and Local Lore Museum.',
		'description_be': 'Хатняе духоўнае завяшчанне Лявона Сямёнавіча Грачыхіна, заверанае святаром (1888). Са збору Круглянскага раённага гісторыка-краязнаўчага музея.',
		'description_ru': 'Домашнее духовное завещание Леона Семёновича Гречихина, заверенное приходским священником (1888). Из собрания Круглянского районного историко-краеведческого музея.',
		'categories': ('1888 documents', 'Kruhlaje, Kruhlaje District'),
	},
	{
		'slug': 'pashpart-5',
		'filename': 'Peasant internal passport of Nikolai Ivanovich Shakhrai from Bobr Volost, Syanno County (1903) - Krupki Museum.jpg',
		'author_wikitext': 'Bobr Volost Administration',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1903',
		'description_en': 'Imperial Russian internal peasant passport (1903, watermarked paper) issued to Nikolai Ivanovich Shakhrai of Bobr Volost, Syanno County, Mogilev Governorate. Collection of the Krupki Historical and Local Lore Museum.',
		'description_be': 'Пашпарт селяніна Мікалая Іванавіча Шахрая Бобрскай воласці Сенненскага павета Магілёўскай губерні (1903). Са збору Крупскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Паспорт крестьянина Николая Ивановича Шахрая Бобрской волости Сенненского уезда Могилёвской губернии (1903). Из собрания Крупского историко-краеведческого музея.',
		'categories': ('1903 documents', 'Krupki'),
	},
	{
		'slug': 'vipska-vipis-iz-metricheskoji-knigi-4',
		'filename': 'Birth metric extract from Mariinskaya Church in Nizhny Novgorod (1905) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Clergy of Mariinskaya Church, Nizhny Novgorod',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '1905',
		'description_en': 'Official stamped birth metric book extract for 1905 issued by the clergy of the Mariinskaya Church in Nizhny Novgorod (from the Bahdanovich family archive). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Выпіс з метрычнай кнігі аб народжаных за 1905 год Марыінскай царквы Ніжняга Ноўгарада з архіва Багдановічаў. Са збору Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Выпись из метрической книги о родившихся за 1905 год Мариинской церкви Нижнего Новгорода из архива Богдановичей. Из собрания Литературного музея Максима Богдановича.',
		'categories': ('1905 documents', 'Maksim Bahdanovich'),
	},
]


def main() -> None:
	'''Upload all 24 verified Batch 16 documents and 1905 Brest postcard to Commons.'''
	os.environ['PYWIKIBOT_DIR'] = DEFAULT_PYWIKIBOT_DIR
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	base_dir = Path('downloads/batch16')
	receipts_path = Path('batch16_receipts.json')
	receipts: list[dict[str, Any]] = json.loads(receipts_path.read_text(encoding='utf-8')) if receipts_path.exists() else []
	done_slugs = {r['slug'] for r in receipts if r.get('status') in ('uploaded', 'duplicate_sha1')}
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

		summary = f'Upload public domain historical document / postcard from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
				if any(k in low for k in ['error', 'incorrect', 'unknown (other)', 'problem', 'untagged', 'no license']):
					bad.append((t, ct))

	cat_list = sorted(all_cats)
	redlinks: list[str] = []
	for i in range(0, len(cat_list), 50):
		cres = commons_site.simple_request(action='query', titles='|'.join(cat_list[i:i + 50])).submit()
		for p in cres['query']['pages'].values():
			if 'missing' in p:
				redlinks.append(p['title'])

	print(f'BATCH 16 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
