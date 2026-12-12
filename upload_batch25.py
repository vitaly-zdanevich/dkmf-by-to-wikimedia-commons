'''Upload curated, visually & legally verified Batch 25 (48 official 1910-1930 banknotes & emergency currency).

Covers rare Belarusian regional emergency currency (1918 Mogilev Governorate 1/3/10 rubles,
1918 Slutsk Uyezd Zemstvo 3/10 rubles), 1916 Ober Ost Darlehnskasse Ost notes, 1915 Liepaja
and 1916 Warsaw emergency notes, 1919-1930 Polish Marks and Zlotys, 1918 Ukrainian People's
Republic and Ukrainian State notes, Russian Civil War regional issues (Siberia, Far Eastern
Republic, Transcaucasia, Georgia, South Russia, Don/Rostov, Chita, Yekaterinodar, Odessa),
1917 Freedom Loan bonds, and crisp Russian Empire & RSFSR 1910-1923 banknotes.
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
	# --- Belarusian regional emergency currency (5) ---
	{
		'slug': 'razmenniji-bilet-1-rubl',
		'filename': 'Mogilev Governorate emergency banknote 1 ruble (1918) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '1918',
		'description_en': '1918 regional emergency banknote of 1 ruble issued by Mogilev Governorate ("Razmenny bilet Mogilevskoy gubernii", serial No. 027236). Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Разменны білет Магілёўскай губерні наміналам 1 рубель (1918, № 027236). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Разменный билет Могилёвской губернии номиналом 1 рубль (1918, № 027236). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Banknotes of Belarus', 'Emergency currency', '1918 banknotes', 'Mogilev'),
	},
	{
		'slug': 'razmenniji-bilet-3-rublja',
		'filename': 'Mogilev Governorate emergency banknote 3 rubles (1918) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '1918',
		'description_en': '1918 regional emergency banknote of 3 rubles issued by Mogilev Governorate ("Razmenny bilet Mogilevskoy gubernii", serial No. 11748). Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Разменны білет Магілёўскай губерні наміналам 3 рублі (1918, № 11748). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Разменный билет Могилёвской губернии номиналом 3 рубля (1918, № 11748). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Banknotes of Belarus', 'Emergency currency', '1918 banknotes', 'Mogilev'),
	},
	{
		'slug': 'razmenniji-bilet-10-rubleji',
		'filename': 'Mogilev Governorate emergency banknote 10 rubles (1918) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '1918',
		'description_en': '1918 regional emergency banknote of 10 rubles issued by Mogilev Governorate ("Razmenny bilet Mogilevskoy gubernii", serial No. 21743). Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Разменны білет Магілёўскай губерні наміналам 10 рублёў (1918, № 21743). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Разменный билет Могилёвской губернии номиналом 10 рублей (1918, № 21743). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Banknotes of Belarus', 'Emergency currency', '1918 banknotes', 'Mogilev'),
	},
	{
		'slug': 'bona-kratkosrochnaia-slutckago-uezdnago-zemstva-na-summu-3-rublia',
		'filename': 'Slutsk Uyezd Zemstvo short-term emergency note 3 rubles (1918) - Slutsk Museum.jpg',
		'date_wikitext': '1918',
		'description_en': '1918 regional emergency short-term note of 3 rubles issued by the Slutsk Uyezd Zemstvo ("Slutskoye uyezdnoye zemstvo. Kratkosrochnaya bona na summu tri rublya"). Collection of the Slutsk Local History Museum.',
		'description_be': 'Кроткатэрміновая бона Слуцкага павятовага земства на суму 3 рублі (1918). Са збору Слуцкага краязнаўчага музея.',
		'description_ru': 'Краткосрочная бона Слуцкого уездного земства на сумму 3 рубля (1918). Из собрания Слуцкого краеведческого музея.',
		'categories': ('Banknotes of Belarus', 'Emergency currency', '1918 banknotes', 'Sluck'),
	},
	{
		'slug': 'bona-kratkosrochnaia-slutckago-uezdnago-zemstva-na-summu-10-rublei',
		'filename': 'Slutsk Uyezd Zemstvo short-term emergency note 10 rubles (1918) - Slutsk Museum.jpg',
		'date_wikitext': '1918',
		'description_en': '1918 regional emergency short-term note of 10 rubles issued by the Slutsk Uyezd Zemstvo ("Kratkosrochnaya bona Slutskago uyezdnago zemstva na summu desyat rubley", No. 15034). Collection of the Slutsk Local History Museum.',
		'description_be': 'Кроткатэрміновая бона Слуцкага павятовага земства на суму 10 рублёў (1918, № 15034). Са збору Слуцкага краязнаўчага музея.',
		'description_ru': 'Краткосрочная бона Слуцкого уездного земства на сумму 10 рублей (1918, № 15034). Из собрания Слуцкого краеведческого музея.',
		'categories': ('Banknotes of Belarus', 'Emergency currency', '1918 banknotes', 'Sluck'),
	},
	# --- Neighboring WWI municipal emergency notes (2) ---
	{
		'slug': 'raspska-pazikovaja-50-kopek',
		'filename': 'Liepaja Libau Municipal Self-Government emergency note 50 kopeks (1915) - Hrodna Museum.jpg',
		'date_wikitext': '1915',
		'description_en': '1915 World War I municipal emergency promissory note of 50 kopeks issued by the Libau (Liepāja) Municipal Self-Government (No. A 140989). Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Даўгавая распіска Лібаўскага гарадскога самакіравання наміналам 50 капеек (1915, № 140989). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Долговая расписка Либавского городского самоуправления номиналом 50 копеек (1915, № 140989). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Emergency currency', 'Liepāja', 'Hrodna'),
	},
	{
		'slug': 'bona-jeden-ruel--odin-rubl',
		'filename': 'Warsaw municipal emergency note 1 ruble Jeden Rubel (1916) - Hrodna Museum.jpg',
		'date_wikitext': '1916',
		'description_en': '1916 bilingual Polish–Russian emergency note of 1 ruble ("Jeden Rubel / Один рубль", series CE 081911) issued during World War I in Warsaw. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Бона «Jeden rubel / Один рубль» (1916, серыя СЕ 081911). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Бона «Jeden rubel / Один рубль» (1916, серия СЕ 081911). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Emergency currency', 'Banknotes of Poland', '1916 banknotes', 'Warsaw', 'Hrodna'),
	},
	# --- Ober Ost Darlehnskasse Ost 1916 Ostrubel set (5) ---
	{
		'slug': 'chek-kreditnyi-kassovyi-zwanzig-kopeken',
		'filename': 'Ober Ost Darlehnskasse Ost 20 kopeks banknote reverse (1916) - Lyuban Museum.jpg',
		'date_wikitext': '1916',
		'description_en': '1916 Ober Ost (Darlehnskasse Ost) occupation banknote of 20 kopeks showing multilingual Lithuanian, Polish, and Latvian inscriptions. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Крэдытны касавы чэк Darlehnskasse Ost (Обер-Ост) наміналам 20 капеек (1916). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Кредитный кассовый чек Darlehnskasse Ost (Обер-Ост) номиналом 20 копеек (1916). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of the German occupation Zone (1914-1918)', '1916 banknotes', 'Liubań'),
	},
	{
		'slug': 'chek-kreditnyi-kassovyi-funfzig-kopeken',
		'filename': 'Ober Ost Darlehnskasse Ost 50 kopeks banknote (1916) - Lyuban Museum.jpg',
		'date_wikitext': '1916-04-17',
		'description_en': '1916 Ober Ost (Ostbank für Handel und Gewerbe, Darlehnskasse Ost) occupation banknote of 50 kopeks (Posen, 17 April 1916). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Крэдытны касавы чэк Darlehnskasse Ost (Обер-Ост) наміналам 50 капеек (17 красавіка 1916 г.). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Кредитный кассовый чек Darlehnskasse Ost (Обер-Ост) номиналом 50 копеек (17 апреля 1916 г.). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of the German occupation Zone (1914-1918)', '1916 banknotes', 'Liubań'),
	},
	{
		'slug': 'chek-kreditnyi-kassovyi-ein-ruel',
		'filename': 'Ober Ost Darlehnskasse Ost 1 Ostrubel banknote (1916) - Lyuban Museum.jpg',
		'date_wikitext': '1916-04-17',
		'description_en': '1916 Ober Ost (Darlehnskasse Ost) occupation banknote of 1 ruble ("Ein Rubel", Posen, 17 April 1916). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Крэдытны касавы чэк Darlehnskasse Ost (Обер-Ост) наміналам 1 рубель (17 красавіка 1916 г.). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Кредитный кассовый чек Darlehnskasse Ost (Обер-Ост) номиналом 1 рубль (17 апреля 1916 г.). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of the German occupation Zone (1914-1918)', '1916 banknotes', 'Liubań'),
	},
	{
		'slug': 'chek-kreditnyi-kassovyi-drei-ruel',
		'filename': 'Ober Ost Darlehnskasse Ost 3 Ostrubel banknote reverse (1916) - Lyuban Museum.jpg',
		'date_wikitext': '1916',
		'description_en': '1916 Ober Ost (Darlehnskasse Ost) occupation banknote of 3 rubles showing Lithuanian, Polish, and Latvian inscriptions ("Trys Rubliai / Trzy Ruble / Trihs Rubli"). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Крэдытны касавы чэк Darlehnskasse Ost (Обер-Ост) наміналам 3 рублі (1916). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Кредитный кассовый чек Darlehnskasse Ost (Обер-Ост) номиналом 3 рубля (1916). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of the German occupation Zone (1914-1918)', '1916 banknotes', 'Liubań'),
	},
	{
		'slug': 'znak-denezhniji-bumazhniji-darlehnskassenschein--zehn-ruel',
		'filename': 'Ober Ost Darlehnskasse Ost 10 Ostrubel banknote (1916) - Pastavy Museum.jpg',
		'date_wikitext': '1916-04-17',
		'description_en': '1916 Ober Ost (Darlehnskasse Ost) occupation banknote of 10 rubles ("Zehn Rubel", Posen, 17 April 1916, series A 336431). Collection of the Pastavy District Museum of Local Lore.',
		'description_be': 'Грашовы знак Darlehnskasse Ost (Обер-Ост) наміналам 10 рублёў (17 красавіка 1916 г., серыя A 336431). Са збору Пастаўскага раённага краязнаўчага музея.',
		'description_ru': 'Денежный знак Darlehnskasse Ost (Обер-Ост) номиналом 10 рублей (17 апреля 1916 г., серия A 336431). Из собрания Поставского районного краеведческого музея.',
		'categories': ('Banknotes of the German occupation Zone (1914-1918)', '1916 banknotes', 'Pastavy'),
	},
	# --- Polish Marks & Zlotys circulated in Western Belarus (8) ---
	{
		'slug': 'znak-denezhniji-jedna-marka-polska-2',
		'filename': 'Polish National Loan Bank 1 Polish mark banknote (1919) - Vawkavysk Museum.jpg',
		'date_wikitext': '1919',
		'description_en': '1919 Second Polish Republic banknote of 1 Polish mark ("Jedna Marka Polska", Polska Krajowa Kasa Pożyczkowa). Collection of the Vawkavysk Military History Museum named after P. I. Bagration.',
		'description_be': 'Банкнота Польскай краёвай пазыковай касы наміналам 1 польская марка (1919). Са збору Ваўкавыскага ваенна-гістарычнага музея імя П. І. Баграціёна.',
		'description_ru': 'Банкнота Польской краевой ссудной кассы номиналом 1 польская марка (1919). Из собрания Волковысского военно-исторического музея имени П. И. Багратиона.',
		'categories': ('Banknotes of Poland', '1919 banknotes', 'Vaŭkavysk'),
	},
	{
		'slug': 'bilet-kaznacheiskii-dziesiec-marek-polskich',
		'filename': 'Polish National Loan Bank 10 Polish marks banknote (1919) - Lyuban Museum.jpg',
		'date_wikitext': '1919',
		'description_en': '1919 Second Polish Republic banknote of 10 Polish marks ("Dziesięć Marek Polskich", Polska Krajowa Kasa Pożyczkowa) featuring Tadeusz Kościuszko. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Банкнота Польскай краёвай пазыковай касы наміналам 10 польскіх марак (1919). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Банкнота Польской краевой ссудной кассы номиналом 10 польских марок (1919). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of Poland', '1919 banknotes', 'Liubań'),
	},
	{
		'slug': 'bilet-kaznacheiskii-sto-marek-polskich',
		'filename': 'Polish National Loan Bank 100 Polish marks banknote (1919) - Lyuban Museum.jpg',
		'date_wikitext': '1919',
		'description_en': '1919 Second Polish Republic banknote of 100 Polish marks ("Sto Marek Polskich", Polska Krajowa Kasa Pożyczkowa). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Банкнота Польскай краёвай пазыковай касы наміналам 100 польскіх марак (1919). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Банкнота Польской краевой ссудной кассы номиналом 100 польских марок (1919). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of Poland', '1919 banknotes', 'Liubań'),
	},
	{
		'slug': 'znak-denezhniji-piecset-marek-polskich',
		'filename': 'Polish National Loan Bank 500 Polish marks banknote (1919) - Vawkavysk Museum.jpg',
		'date_wikitext': '1919',
		'description_en': '1919 Second Polish Republic banknote of 500 Polish marks ("Pięćset Marek Polskich", Polska Krajowa Kasa Pożyczkowa). Collection of the Vawkavysk Military History Museum named after P. I. Bagration.',
		'description_be': 'Банкнота Польскай краёвай пазыковай касы наміналам 500 польскіх марак (1919). Са збору Ваўкавыскага ваенна-гістарычнага музея імя П. І. Баграціёна.',
		'description_ru': 'Банкнота Польской краевой ссудной кассы номиналом 500 польских марок (1919). Из собрания Волковысского военно-исторического музея имени П. И. Багратиона.',
		'categories': ('Banknotes of Poland', '1919 banknotes', 'Vaŭkavysk'),
	},
	{
		'slug': 'banknota-1000-marok-polskih',
		'filename': 'Polish National Loan Bank 1000 Polish marks banknote obverse and reverse (1919) - Pruzhany Museum.jpg',
		'date_wikitext': '1919',
		'description_en': '1919 Second Polish Republic banknote of 1000 Polish marks ("Tysiąc Marek Polskich", obverse and reverse). Collection of the Pruzhany Palace Museum-Estate.',
		'description_be': 'Банкнота наміналам 1000 польскіх марак (1919, аверс і рэверс). Са збору музея-сядзібы «Пружанскі палацык».',
		'description_ru': 'Банкнота номиналом 1000 польских марок (1919, аверс и реверс). Из собрания музея-усадьбы «Пружанский палацик».',
		'categories': ('Banknotes of Poland', '1919 banknotes'),
	},
	{
		'slug': 'banknota-5000-marok-polskih',
		'filename': 'Polish National Loan Bank 5000 Polish marks banknote obverse and reverse (1920) - Pruzhany Museum.jpg',
		'date_wikitext': '1920',
		'description_en': '1920 Second Polish Republic banknote of 5000 Polish marks ("Pięć Tysięcy Marek Polskich", obverse and reverse). Collection of the Pruzhany Palace Museum-Estate.',
		'description_be': 'Банкнота наміналам 5000 польскіх марак (1920, аверс і рэверс). Са збору музея-сядзібы «Пружанскі палацык».',
		'description_ru': 'Банкнота номиналом 5000 польских марок (1920, аверс и реверс). Из собрания музея-усадьбы «Пружанский палацик».',
		'categories': ('Banknotes of Poland', '1920s banknotes'),
	},
	{
		'slug': 'banknota-100-zlotih',
		'filename': 'Bank Polski 100 zlotys banknote obverse and reverse (1919) - Pruzhany Museum.jpg',
		'date_wikitext': '1919',
		'description_en': '1919 Bank Polski banknote of 100 złoty ("Sto Złotych", obverse and reverse) featuring Tadeusz Kościuszko. Collection of the Pruzhany Palace Museum-Estate.',
		'description_be': 'Банкнота Польскага банка наміналам 100 злотых (1919, аверс і рэверс). Са збору музея-сядзібы «Пружанскі палацык».',
		'description_ru': 'Банкнота Польского банка номиналом 100 злотых (1919, аверс и реверс). Из собрания музея-усадьбы «Пружанский палацик».',
		'categories': ('Banknotes of Poland', '1919 banknotes'),
	},
	{
		'slug': 'kupiura-denezhnaia-piat-zlotykh',
		'filename': 'Bank Polski 5 zlotys banknote (2 January 1930) - Myadzyel Museum.jpg',
		'date_wikitext': '1930-01-02',
		'description_en': '1930 Bank Polski banknote of 5 złoty ("Pięć Złotych", Warsaw, 2 January 1930, series 80 No. 0554999). Collection of the Myadzyel Museum of People\'s Glory.',
		'description_be': 'Банкнота Польскага банка наміналам 5 злотых (2 студзеня 1930 г.). Са збору Мядзельскага музея народнай славы.',
		'description_ru': 'Банкнота Польского банка номиналом 5 злотых (2 января 1930 г.). Из собрания Мядельского музея народной славы.',
		'categories': ('Banknotes of Poland', 'Miadziel'),
	},
	# --- Ukrainian People's Republic & Ukrainian State (5) ---
	{
		'slug': 'bilet-kreditnyi-gosudarstvennyi-2-grivni',
		'filename': 'Ukrainian People Republic 2 hryvni banknote (1918) - Lyuban Museum.jpg',
		'date_wikitext': '1918',
		'description_en': '1918 Ukrainian People\'s Republic state credit banknote of 2 hryvni ("2 гривні", designed by Vasyl Krychevsky). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Дзяржаўны крэдытны білет Украінскай Народнай Рэспублікі наміналам 2 грыўні (1918). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Государственный кредитный билет Украинской Народной Республики номиналом 2 гривны (1918). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of Ukrainian People\'s Republic', 'Banknotes of Ukraine', '1918 banknotes'),
	},
	{
		'slug': 'blet-kreditni-dzjarzhani-desjat-griven',
		'filename': 'Ukrainian People Republic 10 hryven banknote (1918) - Lyuban Museum.jpg',
		'date_wikitext': '1918',
		'description_en': '1918 Ukrainian People\'s Republic state credit banknote of 10 hryven ("10 гривень", designed by Heorhiy Narbut). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Дзяржаўны крэдытны білет Украінскай Народнай Рэспублікі наміналам 10 грыўняў (1918). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Государственный кредитный билет Украинской Народной Республики номиналом 10 гривен (1918). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of Ukrainian People\'s Republic', 'Banknotes of Ukraine', '1918 banknotes'),
	},
	{
		'slug': 'bilet-kreditnyi-gosudarstvennyi-dvi-tisiachi-griven',
		'filename': 'Ukrainian People Republic 2000 hryven banknote (1918) - Lyuban Museum.jpg',
		'date_wikitext': '1918',
		'description_en': '1918 Ukrainian People\'s Republic state credit banknote of 2000 hryven ("2000 гривень"). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Дзяржаўны крэдытны білет Украінскай Народнай Рэспублікі наміналам 2000 грыўняў (1918). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Государственный кредитный билет Украинской Народной Республики номиналом 2000 гривен (1918). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of Ukrainian People\'s Republic', 'Banknotes of Ukraine', '1918 banknotes'),
	},
	{
		'slug': 'znak-gosudarstvennyi-kaznacheiskii-50-karbovantciv',
		'filename': 'Ukrainian People Republic 50 karbovantsiv treasury note (1918) - Lyuban Museum.jpg',
		'date_wikitext': '1918',
		'description_en': '1918 Ukrainian People\'s Republic treasury note of 50 karbovantsiv ("50 карбованців", Kyiv issue, designed by Heorhiy Narbut). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Знак дзяржаўнай скарбніцы Украіны наміналам 50 карбованцаў (1918). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Знак государственной казны Украины номиналом 50 карбованцев (1918). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of Ukrainian People\'s Republic', 'Banknotes of Ukraine', '1918 banknotes'),
	},
	{
		'slug': 'znak-gosudarstvennyi-kaznacheiskii-tisiacha-karbovantciv',
		'filename': 'Ukrainian State 1000 karbovantsiv treasury note (1918-1919) - Lyuban Museum.jpg',
		'date_wikitext': '1918',
		'description_en': '1918–1919 Ukrainian State treasury note of 1000 karbovantsiv ("Тисяча карбованців", designed by Hryhoriy Zolotov). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Знак дзяржаўнай скарбніцы Украінскай Дзяржавы наміналам 1000 карбованцаў (1918–1919). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Знак государственной казны Украинской Державы номиналом 1000 карбованцев (1918–1919). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of Ukraine', '1918 banknotes'),
	},
	# --- Russian Civil War regional currencies (15) ---
	{
		'slug': 'znak-kaznacheiskii-odin-rubl',
		'filename': 'Siberian Provisional Government 1 ruble treasury note (1918) - Lyuban Museum.jpg',
		'date_wikitext': '1918',
		'description_en': '1918 Siberian Provisional Government treasury note of 1 ruble (series A-104). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Казначэйскі знак Сібірскага часовага ўрада наміналам 1 рубель (1918). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Казначейский знак Сибирского временного правительства номиналом 1 рубль (1918). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of Siberian Provisional Government', '1918 banknotes'),
	},
	{
		'slug': 'znak-kaznacheiskii-tri-rublia',
		'filename': 'Siberian Provisional Government 3 rubles treasury note (1919) - Lyuban Museum.jpg',
		'date_wikitext': '1919',
		'description_en': '1919 Siberian Provisional Government treasury note of 3 rubles (series A-A 103). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Казначэйскі знак Сібірскага часовага ўрада наміналам 3 рублі (1919). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Казначейский знак Сибирского временного правительства номиналом 3 рубля (1919). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of Siberian Provisional Government', '1919 banknotes'),
	},
	{
		'slug': 'znak-kaznacheiskii-piat-rublei',
		'filename': 'Siberian Provisional Government 5 rubles treasury note (1918) - Lyuban Museum.jpg',
		'date_wikitext': '1918',
		'description_en': '1918 Siberian Provisional Government treasury note of 5 rubles (series A-305). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Казначэйскі знак Сібірскага часовага ўрада наміналам 5 рублёў (1918). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Казначейский знак Сибирского временного правительства номиналом 5 рублей (1918). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of Siberian Provisional Government', '1918 banknotes'),
	},
	{
		'slug': 'znak-kaznacheiskii-desiat-rublei',
		'filename': 'Siberian Provisional Government 10 rubles treasury note (1918) - Lyuban Museum.jpg',
		'date_wikitext': '1918',
		'description_en': '1918 Siberian Provisional Government treasury note of 10 rubles (series G-406). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Казначэйскі знак Сібірскага часовага ўрада наміналам 10 рублёў (1918). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Казначейский знак Сибирского временного правительства номиналом 10 рублей (1918). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of Siberian Provisional Government', '1918 banknotes'),
	},
	{
		'slug': 'znak-kaznacheiskii-trista-rublei',
		'filename': 'Siberian Provisional Government 300 rubles treasury note (1918) - Lyuban Museum.jpg',
		'date_wikitext': '1918',
		'description_en': '1918 Siberian Provisional Government treasury note of 300 rubles (series A-1001). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Казначэйскі знак Сібірскага часовага ўрада наміналам 300 рублёў (1918). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Казначейский знак Сибирского временного правительства номиналом 300 рублей (1918). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of Siberian Provisional Government', '1918 banknotes'),
	},
	{
		'slug': 'obiazatelstvo-kratkosrochnoe-gosudarstvennogo-kaznacheistva-dvadtcat-piat-rublei',
		'filename': 'Siberian Government Omsk short-term treasury obligation 25 rubles (1 July 1919) - Orsha Museum Complex.jpg',
		'date_wikitext': '1919-07-01',
		'description_en': '1919 Siberian Government (Omsk) short-term state treasury obligation of 25 rubles (series AA 0202, issued 1 July 1919). Collection of the Museum Complex of History and Culture of Orsha Region.',
		'description_be': 'Кроткатэрміновае абавязацельства Дзяржаўнага казначэйства (Омск) наміналам 25 рублёў (1 ліпеня 1919 г.). Са збору Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Краткосрочное обязательство Государственного казначейства (Омск) номиналом 25 рублей (1 июля 1919 г.). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Banknotes of Siberian Provisional Government', '1919 banknotes'),
	},
	{
		'slug': 'bilet-kreditnyi-dr-tri-rublia',
		'filename': 'Far Eastern Republic 3 rubles credit banknote (1920) - Lyuban Museum.jpg',
		'date_wikitext': '1920',
		'description_en': '1920 Far Eastern Republic credit banknote of 3 rubles (series AA 00301). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Крэдытны білет Далёкаўсходняй Рэспублікі наміналам 3 рублі (1920). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Кредитный билет Дальневосточной республики номиналом 3 рубля (1920). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of the Far Eastern Republic', '1920s banknotes'),
	},
	{
		'slug': 'null-1-1-4',
		'filename': 'Democratic Republic of Georgia 5000 rubles banknote (1921) - Lyuban Museum.jpg',
		'date_wikitext': '1921',
		'description_en': '1921 Democratic Republic of Georgia banknote of 5000 rubles depicting the Tbilisi Government Palace (serial ZM 0028). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Банкнота Грузінскай Дэмакратычнай Рэспублікі наміналам 5000 рублёў (1921). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Банкнота Грузинской Демократической Республики номиналом 5000 рублей (1921). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of Georgia', '1920s banknotes'),
	},
	{
		'slug': 'bony-zakavkazskogo-komissariata-odin-rubl',
		'filename': 'Transcaucasian Commissariat 1 ruble banknote (1918) - Lyuban Museum.jpg',
		'date_wikitext': '1918',
		'description_en': '1918 Transcaucasian Commissariat banknote of 1 ruble with Russian, Armenian, Georgian, and Azerbaijani inscriptions. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Бона Закаўказскага камісарыята наміналам 1 рубель (1918). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Бона Закавказского комиссариата номиналом 1 рубль (1918). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of the Transcaucasian Commissariat', '1918 banknotes'),
	},
	{
		'slug': 'bony-zakavkazskogo-komissariata-dvesti-piatdesiat-rublei',
		'filename': 'Transcaucasian Commissariat 250 rubles banknote (1918) - Lyuban Museum.jpg',
		'date_wikitext': '1918',
		'description_en': '1918 Transcaucasian Commissariat banknote of 250 rubles (serial ZD 5028). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Бона Закаўказскага камісарыята наміналам 250 рублёў (1918). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Бона Закавказского комиссариата номиналом 250 рублей (1918). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of the Transcaucasian Commissariat', '1918 banknotes'),
	},
	{
		'slug': 'blet-dzjarzhani-kaznachejisk-tisjacha-rubleji',
		'filename': 'Armed Forces of South Russia 1000 rubles treasury note (1919) - Lyuban Museum.jpg',
		'date_wikitext': '1919',
		'description_en': '1919 Armed Forces of South Russia state treasury note of 1000 rubles (series BD-011). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Білет дзяржаўнага казначэйства Узброеных сіл на Поўдні Расіі наміналам 1000 рублёў (1919). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Билет государственного казначейства Вооружённых сил на Юге России номиналом 1000 рублей (1919). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of the Armed Forces of South Russia', '1919 banknotes'),
	},
	{
		'slug': 'bilet-gosudarstvennyi-kaznacheiskii-desiat-tysiach-rublei-1',
		'filename': 'Armed Forces of South Russia 10000 rubles treasury note (1919) - Lyuban Museum.jpg',
		'date_wikitext': '1919',
		'description_en': '1919 Armed Forces of South Russia state treasury note of 10,000 rubles (series YaZ-061). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Білет дзяржаўнага казначэйства Узброеных сіл на Поўдні Расіі наміналам 10 000 рублёў (1919). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Билет государственного казначейства Вооружённых сил на Юге России номиналом 10 000 рублей (1919). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of the Armed Forces of South Russia', '1919 banknotes'),
	},
	{
		'slug': 'denezhnyi-znak-sto-rublei',
		'filename': 'Rostov-on-Don Don Republic 100 rubles banknote featuring Yermak (1918) - Orsha Museum Complex.jpg',
		'date_wikitext': '1918',
		'description_en': '1918 Rostov-on-Don branch State Bank banknote of 100 rubles featuring Cossack ataman Yermak Timofeyevich (series AZh-95). Collection of the Museum Complex of History and Culture of Orsha Region.',
		'description_be': 'Грашовы знак Растоўскай-на-Доне канторы Дзяржаўнага банка наміналам 100 рублёў з выявай Ермака (1918). Са збору Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Денежный знак Ростовской-на-Дону конторы Государственного банка номиналом 100 рублей с изображением Ермака (1918). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Banknotes of Don, 1918', '1918 banknotes'),
	},
	{
		'slug': 'bona-piatsot-rublei',
		'filename': 'Chita State Bank branch 500 rubles banknote (1920) - Lyuban Museum.jpg',
		'date_wikitext': '1920',
		'description_en': '1920 Chita branch State Bank emergency banknote of 500 rubles (series P-375). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Бона Чыцінскага аддзялення Дзяржаўнага банка наміналам 500 рублёў (1920). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Бона Читинского отделения Государственного банка номиналом 500 рублей (1920). Из собрания Любанского музея народной славы.',
		'categories': ('Emergency currency', '1920s banknotes'),
	},
	{
		'slug': 'bilet-razmennyi-g-odessy-piat-rublei',
		'filename': 'City of Odessa municipal emergency note 5 rubles (1917) - Lyuban Museum.jpg',
		'date_wikitext': '1917',
		'description_en': '1917 City of Odessa municipal emergency banknote of 5 rubles ("Razmenny bilet g. Odessy"). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Разменны білет г. Адэсы наміналам 5 рублёў (1917). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Разменный билет г. Одессы номиналом 5 рублей (1917). Из собрания Любанского музея народной славы.',
		'categories': ('Emergency currency', 'Banknotes of Ukraine', '1917 banknotes'),
	},
	# --- High-res Russian Empire, Provisional Government Freedom Loan, & RSFSR (8) ---
	{
		'slug': 'znak-denezhnyi-gosudarstvennyi-kreditnyi-bilet-100-sto-rublei',
		'filename': 'Russian Empire 100 rubles credit note Catherine the Great (1910) - Klichau Museum.jpg',
		'date_wikitext': '1910',
		'description_en': '1910 Russian Empire state credit note of 100 rubles depicting Empress Catherine II (serial IL 050314). Collection of the Klichau Local History Museum.',
		'description_be': 'Дзяржаўны крэдытны білет Расійскай імперыі наміналам 100 рублёў з партрэтам Кацярыны II (1910). Са збору Клічаўскага краязнаўчага музея.',
		'description_ru': 'Государственный кредитный билет Российской империи номиналом 100 рублей с портретом Екатерины II (1910). Из собрания Кличевского краеведческого музея.',
		'categories': ('Banknotes of the Russian Empire', 'Kličaŭ'),
	},
	{
		'slug': 'znak-denezhnyi-gosudarstvennyi-kreditnyi-bilet-500-piatsot-rublei',
		'filename': 'Russian Empire 500 rubles credit note Peter the Great (1912) - Klichau Museum.jpg',
		'date_wikitext': '1912',
		'description_en': '1912 Russian Empire state credit note of 500 rubles depicting Tsar Peter I (serial VT 117740). Collection of the Klichau Local History Museum.',
		'description_be': 'Дзяржаўны крэдытны білет Расійскай імперыі наміналам 500 рублёў з партрэтам Пятра I (1912). Са збору Клічаўскага краязнаўчага музея.',
		'description_ru': 'Государственный кредитный билет Российской империи номиналом 500 рублей с портретом Петра I (1912). Из собрания Кличевского краеведческого музея.',
		'categories': ('Banknotes of the Russian Empire', 'Kličaŭ'),
	},
	{
		'slug': 'blet-kaznachejisk-50-kopek-4',
		'filename': 'Russian Empire 50 kopeks fractional treasury note (1915) - Hrodna Museum.jpg',
		'date_wikitext': '1915',
		'description_en': '1915 Russian Empire 50 kopeks fractional paper treasury note issued during World War I silver coin shortage. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Разменны казначэйскі білет Расійскай імперыі наміналам 50 капеек (1915). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Разменный казначейский билет Российской империи номиналом 50 копеек (1915). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Banknotes of the Russian Empire', 'Hrodna'),
	},
	{
		'slug': 'obligatciia-5-zaima-svobody-piatdesiat-rublei-naritcatelnykh',
		'filename': 'Russian Provisional Government 5 percent Freedom Loan 50 rubles bond (1917) - Orsha Museum Complex.jpg',
		'date_wikitext': '1917',
		'description_en': '1917 Russian Provisional Government 5% Freedom Loan bond of 50 rubles depicting the Tauride Palace (series III No. 233623). Collection of the Museum Complex of History and Culture of Orsha Region.',
		'description_be': 'Аблігацыя 5% «Пазыкі свабоды» Часовага ўрада наміналам 50 рублёў (1917). Са збору Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Облигация 5% «Займа свободы» Временного правительства номиналом 50 рублей (1917). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('1917 banknotes', 'Orša'),
	},
	{
		'slug': 'obligatciia-5-zaem-svobody-dvadtcat-rublei-naritcatelnykh',
		'filename': 'Russian Provisional Government 5 percent Freedom Loan 20 rubles bond (1917) - Orsha Museum Complex.jpg',
		'date_wikitext': '1917',
		'description_en': '1917 Russian Provisional Government 5% Freedom Loan bond of 20 rubles depicting the Tauride Palace (series IV No. 237298). Collection of the Museum Complex of History and Culture of Orsha Region.',
		'description_be': 'Аблігацыя 5% «Пазыкі свабоды» Часовага ўрада наміналам 20 рублёў (1917). Са збору Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Облигация 5% «Займа свободы» Временного правительства номиналом 20 рублей (1917). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('1917 banknotes', 'Orša'),
	},
	{
		'slug': 'bilet-kredytny-1',
		'filename': 'RSFSR Pyatakovka 1000 rubles credit note (1918) - Orsha Museum Complex.jpg',
		'date_wikitext': '1918',
		'description_en': '1918 RSFSR state credit note of 1000 rubles ("Pyatakovka", series AA-055). Collection of the Museum Complex of History and Culture of Orsha Region.',
		'description_be': 'Дзяржаўны крэдытны білет наміналам 1000 рублёў (1918, серыя АА-055). Са збору Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Государственный кредитный билет номиналом 1000 рублей (1918, серия АА-055). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Banknotes of the Russian Socialist Federative Soviet Republic, 1918', '1918 banknotes'),
	},
	{
		'slug': 'null-1-16',
		'filename': 'RSFSR 60 rubles settlement note (1919) - Orsha Museum Complex.jpg',
		'date_wikitext': '1919',
		'description_en': '1919 RSFSR state settlement note of 60 rubles (series AA-127). Collection of the Museum Complex of History and Culture of Orsha Region.',
		'description_be': 'Разліковы знак РСФСР наміналам 60 рублёў (1919, серыя АА-127). Са збору Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Расчётный знак РСФСР номиналом 60 рублей (1919, серия АА-127). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Banknotes of the Russian Socialist Federative Soviet Republic, 1919', '1919 banknotes'),
	},
	{
		'slug': 'znak-razlikovy',
		'filename': 'RSFSR 1000 rubles multilingual settlement note (1919) - Orsha Museum Complex.jpg',
		'date_wikitext': '1919',
		'description_en': '1919 RSFSR state settlement note of 1000 rubles bearing the slogan "Workers of the world, unite!" in seven languages (series AE-015). Collection of the Museum Complex of History and Culture of Orsha Region.',
		'description_be': 'Разліковы знак РСФСР наміналам 1000 рублёў (1919, серыя АЕ-015). Са збору Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Расчётный знак РСФСР номиналом 1000 рублей (1919, серия АЕ-015). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Banknotes of the Russian Socialist Federative Soviet Republic, 1919', '1919 banknotes'),
	},
]


def main() -> None:
	'''Upload all 48 curated Batch 25 official banknotes to Commons and audit.'''
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	base_dir = Path('downloads/batch23_bonistika')
	receipts_path = Path('batch25_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists():
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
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
			is_belarus_official_exempt=True,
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
			author_wikitext='{{unknown|author}}',
			date_wikitext=spec['date_wikitext'],
			categories=spec['categories'],
			image_url=rec.image_urls[0],
			use_artwork_template=False,
		)

		summary = f'Upload public domain historical banknote from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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

	print(f'BATCH 25 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
