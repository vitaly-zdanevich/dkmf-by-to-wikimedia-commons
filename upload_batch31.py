'''Upload Batch 31: 39 visually verified pre-1931 official documents, passports, and land plans.

Covers Ober Ost WWI German-Belarusian and German-Polish passports (`Paß Pašpart`,
`Personal-Ausweis`, `Paß Paszport`, 1916-1918), Yanka Kupala's 1907 Imperial
Russian passport booklet and 1908/1914/1915 Imperial Press Affairs censorship
files on `Nasha Niva` and `Chatka`, February Revolution prison amnesty certificate
(3 March 1917), LitBel SSR 1919 trade union mandate, Gomel 1921 Hero of Labor
certificate, Brest Fortress Fort X WWI construction pass (1915), Second Polish
Republic `Dowód Osobisty` (1925) and fire insurance policy (1927), Belarusian
State Agriculture Academy gradebook (1929), 1906 Razvadova estate land plot plan,
church clergy inventories of Lida (1909, 1924), Imperial Russian passports,
savings passbooks, tobacco retail patent (1917), and Nizhny Novgorod Consistory
birth/death metric records of Maksim Bahdanovich's relatives (1908-1917).

Every item was visually verified as a flat 2D scan on contact sheets, SHA-1
deduplicated against Wikimedia Commons, and verified public domain as an official
document exempt in its source jurisdiction (`PD-BY-exempt`, `PD-RU-exempt`,
`PD-Poland-exempt`, `PD-GermanGov`) and expired in the United States
(`PD-US-expired`).
'''

import hashlib
import json
import os
from pathlib import Path
import sys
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
	# --- Ober Ost WWI Passports (6) ---
	{
		'slug': 'dakument-paspart-2',
		'filename': 'Ober Ost German-Belarusian Lacinka passport cover Pass Paspart (Lida, 23 June 1916) - Lida Museum.jpg',
		'official_tag': 'PD-GermanGov',
		'author_wikitext': 'Ober Ost German military administration (1916)',
		'date_wikitext': '1916-06-23',
		'description_en': 'Official World War I Ober Ost bilingual German–Belarusian (Lacinka) passport cover "Paß / Pašpart" bearing the German Imperial eagle (Lida, 23 June 1916). Collection of the Lida Historical and Art Museum.',
		'description_be': 'Афіцыйная вокладка нямецка-беларускага (лацінкай) пашпарта Обер-Оста «Paß / Pašpart» (Ліда, 23 чэрвеня 1916). Зборы Лідскага гісторыка-мастацкага музея.',
		'description_ru': 'Официальная обложка немецко-белорусского паспорта Обер-Оста «Paß / Pašpart» (Лида, 23 июня 1916). Из собрания Лидского историко-художественного музея.',
		'categories': ('Ober Ost', 'Belarus in World War I', 'Documents of Belarus', 'Lida'),
	},
	{
		'slug': 'dakument-personalausweis-2',
		'filename': 'Ober Ost Ortskommandantur Personal-Ausweis cover No. 91659 (Lida, 1917) - Lida Museum.jpg',
		'official_tag': 'PD-GermanGov',
		'author_wikitext': 'Ober Ost Ortskommandantur (1917)',
		'date_wikitext': '1917',
		'description_en': 'Official World War I Ober Ost Ortskommandantur identity pass "Personal-Ausweis" No. 91659 (Lida, 1917). Collection of the Lida Historical and Art Museum.',
		'description_be': 'Афіцыйнае пасведчанне асобы Обер-Оста «Personal-Ausweis» № 91659 (Ліда, 1917). Зборы Лідскага гісторыка-мастацкага музея.',
		'description_ru': 'Официальное удостоверение личности Обер-Оста «Personal-Ausweis» № 91659 (Лида, 1917). Из собрания Лидского историко-художественного музея.',
		'categories': ('Ober Ost', 'Belarus in World War I', 'Documents of Belarus', 'Lida'),
	},
	{
		'slug': 'dakument-personal-ausweis-2',
		'filename': 'Ober Ost Personal-Ausweis interior with portrait photo and thumbprint (Iuye, 2 May 1917) - Iuye Museum.jpg',
		'official_tag': 'PD-GermanGov',
		'author_wikitext': 'Ober Ost German military administration (1917)',
		'date_wikitext': '1917-05-02',
		'description_en': 'Interior spread of an official World War I Ober Ost identity pass ("Personal-Ausweis") issued on 2 May 1917 with portrait photograph, signature, and thumbprint. Collection of the Iuye Museum of National Cultures.',
		'description_be': 'Разварот афіцыйнага пасведчання Обер-Оста «Personal-Ausweis» ад 2 мая 1917 года з фотаздымкам і адбіткам пальца. Зборы Іўеўскага музея нацыянальных культур.',
		'description_ru': 'Разворот официального удостоверения Обер-Оста «Personal-Ausweis» от 2 мая 1917 года с фотографией и отпечатком пальца. Из собрания Ивьевского музея национальных культур.',
		'categories': ('Ober Ost', 'Belarus in World War I', 'Documents of Belarus', 'Iŭje'),
	},
	{
		'slug': 'dakument-personal-ausweis-3',
		'filename': 'Ober Ost Personal-Ausweis interior with thumbprint and registration stamp (Iuye, 19 February 1917) - Iuye Museum.jpg',
		'official_tag': 'PD-GermanGov',
		'author_wikitext': 'Ober Ost German military administration (1917)',
		'date_wikitext': '1917-02-19',
		'description_en': 'Interior spread of an official World War I Ober Ost identity pass ("Personal-Ausweis") dated 19 February 1917 bearing German administration stamp and thumbprint. Collection of the Iuye Museum of National Cultures.',
		'description_be': 'Разварот пасведчання Обер-Оста «Personal-Ausweis» ад 19 лютага 1917 года. Зборы Іўеўскага музея нацыянальных культур.',
		'description_ru': 'Разворот удостоверения Обер-Оста «Personal-Ausweis» от 19 февраля 1917 года. Из собрания Ивьевского музея национальных культур.',
		'categories': ('Ober Ost', 'Belarus in World War I', 'Documents of Belarus', 'Iŭje'),
	},
	{
		'slug': 'pasport-2',
		'filename': 'Ober Ost Personal-Ausweis passport spread with female portrait and thumbprint (Pastavy, 1914-1918) - Pastavy Museum.jpg',
		'official_tag': 'PD-GermanGov',
		'author_wikitext': 'Ober Ost German military administration (1914–1918)',
		'date_wikitext': '{{other date|between|1914|1918}}',
		'description_en': 'Interior spread of an official World War I Ober Ost passport showing "Photographie des Paßinhabers" and violet "Fingerabdruck des Paßinhabers" (Pastavy, 1914–1918). Collection of the Pastavy District Museum of Local Lore.',
		'description_be': 'Разварот пашпарта Обер-Оста часоў Першай сусветнай вайны з фотаздымкам і адбіткам пальца (1914–1918). Зборы Пастаўскага раённага краязнаўчага музея.',
		'description_ru': 'Разворот паспорта Обер-Оста времён Первой мировой войны с фотографией и отпечатком пальца (1914–1918). Из собрания Поставского районного краеведческого музея.',
		'categories': ('Ober Ost', 'Belarus in World War I', 'Documents of Belarus', 'Pastavy'),
	},
	{
		'slug': 'paszport',
		'filename': 'Ober Ost German-Polish passport cover Pass Paszport (Hrodna, 1917) - Hrodna Museum of the History of Religion.jpg',
		'official_tag': 'PD-GermanGov',
		'author_wikitext': 'Ober Ost German military administration (1917)',
		'date_wikitext': '1917',
		'description_en': 'Official World War I Ober Ost bilingual German–Polish passport cover "Paß / Paszport" bearing the German Imperial eagle (1917). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Афіцыйная вокладка нямецка-польскага пашпарта Обер-Оста «Paß / Paszport» (1917). Зборы Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Официальная обложка немецко-польского паспорта Обер-Оста «Paß / Paszport» (1917). Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Ober Ost', 'Belarus in World War I', 'Documents of Belarus', 'Hrodna'),
	},
	# --- Yanka Kupala Passport & Imperial Press Censorship Files (4) ---
	{
		'slug': 'dakument-pashpartnaja-knzhka',
		'filename': 'Yanka Kupala Ivan Lutsevich Imperial Russian passport booklet (15 September 1907) - Yanka Kupala Museum.jpg',
		'official_tag': 'PD-RU-exempt',
		'author_wikitext': 'Minsk Governorate / Vileyka Uyezd administration (1907)',
		'date_wikitext': '1907-09-15',
		'description_en': 'Official Imperial Russian indefinite passport booklet ("Бессрочная паспортная книжка") issued on 15 September 1907 to Belarusian national poet Yanka Kupala (Ivan Daminikavich Lutsevich). Collection of the State Literary Museum of Yanka Kupala.',
		'description_be': 'Афіцыйная бестэрміновая пашпартная кніжка, выдадзеная 15 верасня 1907 года Івану Дамінікавічу Луцэвічу (Янку Купалу). Зборы Дзяржаўнага літаратурнага музея Янкі Купалы.',
		'description_ru': 'Официальная бессрочная паспортная книжка, выданная 15 сентября 1907 года Ивану Доминиковичу Луцевичу (Янке Купале). Из собрания Государственного литературного музея Янки Купалы.',
		'categories': ('Yanka Kupala', 'Passports of the Russian Empire', 'Documents of Belarus'),
	},
	{
		'slug': 'dakument-fotakopja-dlo--otdlenja-kanceljari-glavnago-upravlenja-po-dlam-pechati',
		'filename': 'Imperial Chief Administration for Press Affairs censorship case file on Nasha Niva (5 November 1908) - Yanka Kupala Museum.jpg',
		'official_tag': 'PD-RU-exempt',
		'author_wikitext': 'Chief Administration for Press Affairs of the Russian Empire (1908)',
		'date_wikitext': '1908-11-05',
		'description_en': 'Official archival case folder cover of the 1st Division of the Chancellery of the Chief Administration for Press Affairs (No. 225, 5 November 1908) regarding censorship proceedings against the Belarusian newspaper "Nasha Niva". Collection of the State Literary Museum of Yanka Kupala.',
		'description_be': 'Вокладка афіцыйнай цэнзурнай справы І аддзялення канцылярыі Галоўнага ўпраўлення па справах друку (5 лістапада 1908) па газеце «Наша Ніва». Зборы Дзяржаўнага літаратурнага музея Янкі Купалы.',
		'description_ru': 'Обложка официального цензурного дела I отделения канцелярии Главного управления по делам печати (5 ноября 1908) по газете «Наша Ніва». Из собрания Государственного литературного музея Янки Купалы.',
		'categories': ('Yanka Kupala', 'Nasha Niva', 'Documents of the Russian Empire', 'Documents of Belarus'),
	},
	{
		'slug': 'dakument-v-glavnoe-upravlenie-po-delam-pechati-2',
		'filename': 'Official Imperial Press Affairs censorship report on Belarusian society Chatka and Nasha Niva (22 April 1914) - Yanka Kupala Museum.jpg',
		'official_tag': 'PD-RU-exempt',
		'author_wikitext': 'Chief Administration for Press Affairs / Vilna Governor (1914)',
		'date_wikitext': '1914-04-22',
		'description_en': 'Official Imperial Russian administrative report dated 22 April 1914 submitted to the Chief Administration for Press Affairs concerning the Belarusian cultural society "Chatka" and newspaper "Nasha Niva". Collection of the State Literary Museum of Yanka Kupala.',
		'description_be': 'Афіцыйнае данясенне ў Галоўнае ўпраўленне па справах друку ад 22 красавіка 1914 года пра беларускае таварыства «Хатка» і газету «Наша Ніва». Зборы Дзяржаўнага літаратурнага музея Янкі Купалы.',
		'description_ru': 'Официальное донесение в Главное управление по делам печати от 22 апреля 1914 года о белорусском обществе «Хатка» и газете «Наша Ніва». Из собрания Государственного литературного музея Янки Купалы.',
		'categories': ('Yanka Kupala', 'Nasha Niva', 'Documents of the Russian Empire', 'Documents of Belarus'),
	},
	{
		'slug': 'dakument-v-glavnoe-upravlenie-po-delam-pechati-3',
		'filename': 'Official Imperial Press Affairs censorship report on Nasha Niva issue No. 1 (16 January 1915) - Yanka Kupala Museum.jpg',
		'official_tag': 'PD-RU-exempt',
		'author_wikitext': 'Vilna Committee for Press Affairs (1915)',
		'date_wikitext': '1915-01-16',
		'description_en': 'Official report dated 16 January 1915 from the Vilna Committee for Press Affairs to the Chief Administration for Press Affairs reporting censorship action against "Nasha Niva" No. 1 of 1915. Collection of the State Literary Museum of Yanka Kupala.',
		'description_be': 'Афіцыйнае паведамленне Віленскага камітэта па справах друку ў Галоўнае ўпраўленне па справах друку ад 16 студзеня 1915 года па справе газеты «Наша Ніва». Зборы Дзяржаўнага літаратурнага музея Янкі Купалы.',
		'description_ru': 'Официальное сообщение Виленского комитета по делам печати в Главное управление по делам печати от 16 января 1915 года по газете «Наша Ніва». Из собрания Государственного литературного музея Янки Купалы.',
		'categories': ('Yanka Kupala', 'Nasha Niva', 'Documents of the Russian Empire', 'Documents of Belarus'),
	},
	# --- Revolutionary, Military, Early Soviet & Polish State Documents (9) ---
	{
		'slug': 'null-1-1-3',
		'filename': 'February Revolution prison amnesty release certificate issued in Yaroslavl (3 March 1917) - Lyuban Museum.jpg',
		'official_tag': 'PD-RU-exempt',
		'author_wikitext': 'Yaroslavl Provincial Convict Prison Administration (3 March 1917)',
		'date_wikitext': '1917-03-03',
		'description_en': 'Official prison release certificate dated 3 March 1917 issued by the Yaroslavl Provincial Prison to Belarusian political prisoner Iosif Godnitsky pursuant to the February Revolution amnesty telegram of the Provisional Government Minister of Justice. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Афіцыйнае пасведчанне аб вызваленні палітвязня Іосіфа Годніцкага ад 3 сакавіка 1917 года паводле тэлеграмы міністра юстыцыі Часовага ўрада. Зборы Любанскага музея народнай славы.',
		'description_ru': 'Официальное удостоверение об освобождении политзаключённого Иосифа Годницкого от 3 марта 1917 года согласно телеграмме Министра юстиции Временного правительства. Из собрания Любанского музея народной славы.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus', 'Liubań'),
	},
	{
		'slug': 'dokument-spravka-ob-osvobozhdenii-ot-raboti',
		'filename': 'Brest Fortress Fort X WWI fortification construction work certificate (13 April 1915) - Brest Fortress Museum.jpg',
		'official_tag': 'PD-RU-exempt',
		'author_wikitext': 'Brest-Litovsk Fortress Fort X Military Engineering Administration (1915)',
		'date_wikitext': '1915-04-13',
		'description_en': 'Official World War I fortification work certificate No. 134 issued at Fort X of Brest-Litovsk Fortress on 13 April 1915 with military engineer stamp. Collection of the Memorial Complex "Brest Hero-Fortress".',
		'description_be': 'Афіцыйная даведка № 134 форта X Брэст-Літоўскай крэпасці ад 13 красавіка 1915 года. Зборы Мемарыяльнага комплексу «Брэсцкая крэпасць-герой».',
		'description_ru': 'Официальная справка № 134 форта X Брест-Литовской крепости от 13 апреля 1915 года. Из собрания Мемориального комплекса «Брестская крепость-герой».',
		'categories': ('Brest Fortress', 'Belarus in World War I', 'Documents of the Russian Empire'),
	},
	{
		'slug': 'pasvedchanne-5',
		'filename': 'All-Russian Union of Towns WWI medical aid certificate with Red Cross seal (22 December 1915) - Smarhon Museum.jpg',
		'official_tag': 'PD-RU-exempt',
		'author_wikitext': 'Petrograd Committee of the All-Russian Union of Towns (1915)',
		'date_wikitext': '1915-12-22',
		'description_en': 'Official World War I certificate No. 1196 issued by the Petrograd Committee of the All-Russian Union of Towns for Assistance to Sick and Wounded Soldiers (22 December 1915) bearing Red Cross stamp. Collection of the Smarhon Historical and Local Lore Museum.',
		'description_be': 'Афіцыйнае пасведчанне Усерасійскага саюза гарадоў дапамогі хворым і параненым воінам з пячаткай Чырвонага Крыжа (22 снежня 1915). Зборы Смаргонскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Официальное удостоверение Всероссийского союза городов помощи больным и раненым воинам с печатью Красного Креста (22 декабря 1915). Из собрания Сморгонского историко-краеведческого музея.',
		'categories': ('Belarus in World War I', 'Documents of the Russian Empire', 'Smarhoń'),
	},
	{
		'slug': 'pasvedchanne-103',
		'filename': 'LitBel SSR trade union food requisitioning mandate No. 20 (Minsk, 25 March 1919) - Dzyarzhynsk Museum.jpg',
		'official_tag': 'PD-BY-exempt',
		'author_wikitext': 'Minsk Governorate Food Trade Union Committee, LitBel SSR (1919)',
		'date_wikitext': '1919-03-25',
		'description_en': 'Official LitBel SSR mandate No. 20 dated 25 March 1919 issued in Minsk assigning a delegate to Koydanava (Dzyarzhynsk) and Rakaw for food procurement organization. Collection of the Dzyarzhynsk District Museum of History and Local Lore.',
		'description_be': 'Афіцыйнае пасведчанне № 20 часоў ЛітБел ССР ад 25 сакавіка 1919 года аб камандзіраванні ў Койданава і Ракаў. Зборы Дзяржынскага раённага гісторыка-краязнаўчага музея.',
		'description_ru': 'Официальное удостоверение № 20 периода ЛитБел ССР от 25 марта 1919 года о командировании в Койданово и Раков. Из собрания Дзержинского районного историко-краеведческого музея.',
		'categories': ('Documents of Belarus',),
	},
	{
		'slug': 'dokument-attestat-geroju-truda',
		'filename': 'Gomel Governorate Council of Trade Unions Hero of Labor certificate (1921) - Dobrush Museum.jpg',
		'official_tag': 'PD-BY-exempt',
		'author_wikitext': 'Presidium of the Gomel Governorate Council of Trade Unions (1921)',
		'date_wikitext': '1921',
		'description_en': 'Official 1921 RSFSR/Belarusian diploma "Attestat Geroyu Truda" (Hero of Labor Certificate) issued by the Presidium of the Gomel Governorate Council of Trade Unions. Collection of the Dobrush District Museum of Local Lore.',
		'description_be': 'Афіцыйны «Атэстат Герою працы», выдадзены Прэзідыумам Гомельскага губернскага савета прафсаюзаў (1921). Зборы Добрушскага раённага краязнаўчага музея.',
		'description_ru': 'Официальный «Аттестат Герою труда», выданный Президиумом Гомельского губернского совета профсоюзов (1921). Из собрания Добрушского районного краеведческого музея.',
		'categories': ('Documents of Belarus', 'Dobruš'),
	},
	{
		'slug': 'knizhka-zachetnaja',
		'filename': 'Belarusian State Agriculture Academy student gradebook Zalikovaja knizhka (Horki, 1920-1929) - Horki Museum.jpg',
		'official_tag': 'PD-BY-exempt',
		'author_wikitext': 'Belarusian State Agriculture Academy (Horki, BSSR)',
		'date_wikitext': '{{other date|between|1920|1929}}',
		'description_en': 'Official Belarusian-language student gradebook ("Заліковая кніжка") of the Belarusian State Agriculture Academy in Horki (1920s, BSSR). Collection of the Horki District Historical and Ethnographic Museum.',
		'description_be': 'Афіцыйная беларускамоўная «Заліковая кніжка» студэнта Беларускай дзяржаўнай акадэміі сельскай гаспадаркі ў Горках (1920-я гг.). Зборы Горацкага раённага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Официальная белорусскоязычная зачётная книжка студента Белорусской государственной академии сельского хозяйства в Горках (1920-е гг.). Из собрания Горецкого районного историко-этнографического музея.',
		'categories': ('Belarusian State Agriculture Academy', 'Documents of Belarus', 'Horki'),
	},
	{
		'slug': 'dowod-osoisty-seria-a-150466-nowicki-jan',
		'filename': 'Second Polish Republic national identity card cover Dowod Osobisty (1925) - Klieck Museum.jpg',
		'official_tag': 'PD-Poland-exempt',
		'author_wikitext': 'Second Polish Republic (1925)',
		'date_wikitext': '1925',
		'description_en': 'Official interwar Second Polish Republic national identity booklet cover "Dowód Osobisty — Rzeczpospolita Polska" bearing the Polish White Eagle (1925). Collection of the Museum of History of Klieck Region.',
		'description_be': 'Афіцыйная вокладка польскага пасведчання асобы «Dowód Osobisty» Другой Рэчы Паспалітай (1925). Зборы Музея гісторыі Клеччыны.',
		'description_ru': 'Официальная обложка удостоверения личности «Dowód Osobisty» Второй Речи Посполитой (1925). Из собрания Музея истории Клетчины.',
		'categories': ('Identity documents of Poland', 'Documents of Belarus', 'Klieck'),
	},
	{
		'slug': 'dokument-dowod-uezpieczeniowy-2',
		'filename': 'Polska Dyrekcja Ubezpieczen Wzajemnych fire insurance certificate with site plan (Baranavichy, 1927) - Baranavichy Museum.jpg',
		'official_tag': 'PD-Poland-exempt',
		'author_wikitext': 'Polska Dyrekcja Ubezpieczeń Wzajemnych (1927)',
		'date_wikitext': '1927',
		'description_en': 'Official interwar Polish public fire insurance certificate ("Dowód ubezpieczeniowy") issued by Polska Dyrekcja Ubezpieczeń Wzajemnych in Baranavichy with hand-drawn property plan (1927). Collection of the Baranavichy Museum of Local Lore.',
		'description_be': 'Афіцыйнае страхавое пасведчанне «Dowód ubezpieczeniowy» з планам забудовы (Баранавічы, 1927). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Официальное страховое свидетельство «Dowód ubezpieczeniowy» с планом участка (Барановичи, 1927). Из собрания Барановичского краеведческого музея.',
		'categories': ('Documents of Belarus', 'Baranavičy'),
	},
	{
		'slug': 'posluzhnoi-spisok-kapitana-voennogo-vracha-venzhika-a-s-sostavlennyi-12-iiunia-1918-g',
		'filename': 'Military service record Wojenna Ksiega Ewidencyjna of military physician Captain A. S. Venzhik (12 June 1918) - Baranavichy Museum.jpg',
		'official_tag': 'PD-Poland-exempt',
		'author_wikitext': 'Military medical registry (12 June 1918)',
		'date_wikitext': '1918-06-12',
		'description_en': 'Official 1918 Polish military registration record ("Wojenna Księga Ewidencyjna") for military physician Captain A. S. Venzhik (12 June 1918). Collection of the Baranavichy Museum of Local Lore.',
		'description_be': 'Афіцыйны паслужны спіс ваеннага ўрача капітана А. С. Венжыка (12 чэрвеня 1918). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Официальный послужной список капитана, военного врача А. С. Венжика (12 июня 1918). Из собрания Барановичского краеведческого музея.',
		'categories': ('Documents of Belarus', 'Baranavičy'),
	},
	# --- Land Plans, Notarial Acts, Imperial Passports, Savings Passbooks, Patents & Church Records (20) ---
	{
		'slug': 'plan-uchastka-zemli-v-m-rozvadovo-prinadlezhashchego-grafu-ivanu-aleksandrovichu-rozvadovskomu-i-prodannyi-im-meshchaninu-n-l-iankovskomu-v-kolichestve-600-00-kv-sazh',
		'filename': 'Official land plot plan of Rozvadovo estate sold by Count Ivan Rozvadovsky (Baranavichy, 21 March 1906) - Baranavichy Museum.jpg',
		'official_tag': 'PD-BY-exempt',
		'author_wikitext': 'Official notarial land survey, Novogrudok Uyezd (21 March 1906)',
		'date_wikitext': '1906-03-21',
		'description_en': 'Official cadastral land plot plan of Rozvadovo (now part of Baranavichy) measuring 600 sq. sazhens sold by Count Ivan Aleksandrovich Rozvadovsky to burgher N. L. Yankovsky (21 March 1906). Collection of the Baranavichy Museum of Local Lore.',
		'description_be': 'Афіцыйны план зямельнага ўчастка ў мястэчку Развадова (Баранавічы), прададзенага графам Іванам Развадоўскім (21 сакавіка 1906). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Официальный план участка земли в м. Розвадово (Барановичи), проданного графом И. А. Розвадовским мещанину Н. Л. Янковскому (21 марта 1906). Из собрания Барановичского краеведческого музея.',
		'categories': ('Old maps of Belarus', 'Documents of Belarus', 'Baranavičy'),
	},
	{
		'slug': 'vypiska-iz-krepostnoi-knigi-minskogo-notarialnogo-arkhiva-po-novogrudskomu-uezdu-za-1907-god-12-chast-1',
		'filename': 'Minsk Notarial Archive deed extract for Novogrudok Uyezd on Imperial stamped paper (8 August 1907) - Baranavichy Museum.jpg',
		'official_tag': 'PD-RU-exempt',
		'author_wikitext': 'Minsk Notarial Archive (8 August 1907)',
		'date_wikitext': '1907-08-08',
		'description_en': 'Official stamped deed extract ("Актовая бумага") from the Minsk Notarial Archive for Novogrudok Uyezd (8 August 1907). Collection of the Baranavichy Museum of Local Lore.',
		'description_be': 'Афіцыйная выпіска з крэпасной кнігі Мінскага натарыяльнага архіва па Навагрудскім павеце (8 жніўня 1907). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Официальная выписка из крепостной книги Минского нотариального архива по Новогрудскому уезду (8 августа 1907). Из собрания Барановичского краеведческого музея.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus', 'Baranavičy'),
	},
	{
		'slug': 'akt-ab-prodazhi-zjaml',
		'filename': 'Imperial Russian stamped land sale deed Aktovaya bumaga (Nesvizh, 1912) - Nesvizh Museum-Reserve.jpg',
		'official_tag': 'PD-RU-exempt',
		'allow_anon': True,
		'author_wikitext': 'Imperial Russian Notarial Registry (1912)',
		'date_wikitext': '1912',
		'description_en': 'Official 1912 Imperial Russian land sale deed printed on embossed stamped notarial paper ("Актовая бумага"). Collection of the National Historical and Cultural Museum-Reserve "Nesvizh".',
		'description_be': 'Афіцыйны акт аб продажы зямлі на гербавай актавай паперы (1912). Зборы Нацыянальнага гісторыка-культурнага музея-запаведніка «Нясвіж».',
		'description_ru': 'Официальный акт о продаже земли на гербовой актовой бумаге (1912). Из собрания Национального историко-культурного музея-заповедника «Несвиж».',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus', 'Niasviž'),
	},
	{
		'slug': 'veksel-dolgovoi',
		'filename': 'Imperial Russian ornate stamped promissory note Veksel (Lyuban, 1 January 1911) - Lyuban Museum.jpg',
		'official_tag': 'PD-RU-exempt',
		'allow_anon': True,
		'author_wikitext': 'Vialikaharadziacicy Volost elder / Imperial Russian Treasury stamp (1911)',
		'date_wikitext': '1911-01-01',
		'description_en': 'Official Imperial Russian revenue-stamped promissory note ("Вексель", 1 January 1911) with color coat-of-arms border. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Афіцыйны гербавы даўгавы вэксаль Расійскай імперыі (1 студзеня 1911). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Официальный гербовый долговой вексель Российской империи (1 января 1911). Из собрания Любанского музея народной славы.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus', 'Liubań'),
	},
	{
		'slug': 'dakument-patent-2',
		'filename': 'Imperial Russian official tobacco retail license Patent (1917) - Hudzievichy Museum.jpg',
		'official_tag': 'PD-RU-exempt',
		'author_wikitext': 'Ministry of Finance of the Russian Empire (1917)',
		'date_wikitext': '1917',
		'description_en': 'Official 1917 Imperial Russian excise trade license ("Патентъ на продажу табачныхъ издѣлій", fee 1 ruble 50 kopeks). Collection of the Hudzievichy State Literary and Local Lore Museum.',
		'description_be': 'Афіцыйны дзяржаўны патэнт на продаж тытунёвых вырабаў цаной 1 рубель 50 капеек (1917). Зборы Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Официальный государственный патент на продажу табачных изделий (цена 1 руб. 50 коп., 1917). Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus'),
	},
	{
		'slug': 'svidetelstvo-ob-okonchanii-zabolotskogo-narodnogo-uchilishcha-1',
		'filename': 'Zabalaccie Public School Bobruisk Uyezd graduation certificate (April 1907) - Lyuban Museum.jpg',
		'official_tag': 'PD-RU-exempt',
		'author_wikitext': 'Ministry of Public Education of the Russian Empire (April 1907)',
		'date_wikitext': '1907-04',
		'description_en': 'Official April 1907 graduation certificate issued by Zabalaccie Public School, Bobruisk Uyezd, Minsk Governorate. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Афіцыйнае пасведчанне аб заканчэнні Забалацкага народнага вучылішча Бабруйскага павета (красавік 1907). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Официальное свидетельство об окончании Заболотского народного училища Бобруйского уезда (апрель 1907). Из собрания Любанского музея народной славы.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus', 'Liubań'),
	},
	{
		'slug': 'pasportnaia-knizhka',
		'filename': 'Imperial Russian passport booklet of Minsk Governorate peasant (29 March 1913) - Lyuban Museum.jpg',
		'official_tag': 'PD-RU-exempt',
		'author_wikitext': 'Zabalaccie Volost Administration, Minsk Governorate (1913)',
		'date_wikitext': '1913-03-29',
		'description_en': 'Official Imperial Russian passport booklet issued on 29 March 1913 by Zabalaccie Volost, Bobruisk Uyezd, Minsk Governorate, printing the Imperial Ukase of 5 October 1906. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Афіцыйная пашпартная кніжка селяніна Мінскай губерні, выдадзеная 29 сакавіка 1913 года. Зборы Любанскага музея народнай славы.',
		'description_ru': 'Официальная паспортная книжка крестьянина Минской губернии, выданная 29 марта 1913 года. Из собрания Любанского музея народной славы.',
		'categories': ('Passports of the Russian Empire', 'Documents of Belarus', 'Liubań'),
	},
	{
		'slug': 'knizhka-pasportnaia',
		'filename': 'Imperial Russian passport booklet cover (Kapyl, 1915) - Kapyl Museum.jpg',
		'official_tag': 'PD-RU-exempt',
		'author_wikitext': 'Imperial Russian Ministry of Internal Affairs (1915)',
		'date_wikitext': '1915',
		'description_en': 'Official 1915 Imperial Russian passport booklet ("Паспортная книжка"). Collection of the Kapyl District Museum of Local Lore.',
		'description_be': 'Афіцыйная пашпартная кніжка Расійскай імперыі (1915). Зборы Капыльскага раённага краязнаўчага музея.',
		'description_ru': 'Официальная паспортная книжка Российской империи (1915). Из собрания Копыльского районного краеведческого музея.',
		'categories': ('Passports of the Russian Empire', 'Documents of Belarus', 'Kapyĺ'),
	},
	{
		'slug': 'null-1-1-2',
		'filename': 'Imperial Russian passport interior spread for Slutsk Uyezd resident (1915) - Kapyl Museum.jpg',
		'official_tag': 'PD-RU-exempt',
		'author_wikitext': 'Kapyl Town Administration, Slutsk Uyezd (1915)',
		'date_wikitext': '1915',
		'description_en': 'Interior spread of an official 1915 Imperial Russian passport issued in Slutsk Uyezd, Minsk Governorate. Collection of the Kapyl District Museum of Local Lore.',
		'description_be': 'Разварот афіцыйнага пашпарта жыхара Слуцкага павета Мінскай губерні (1915). Зборы Капыльскага раённага краязнаўчага музея.',
		'description_ru': 'Разворот официального паспорта жителя Слуцкого уезда Минской губернии (1915). Из собрания Копыльского районного краеведческого музея.',
		'categories': ('Passports of the Russian Empire', 'Documents of Belarus', 'Kapyĺ'),
	},
	{
		'slug': 'knizhka-pasportnaia-15756-novitckoi-nadezhdy-platonovny',
		'filename': 'Imperial Russian five-year passport booklet No. 15756 issued by Minsk Ecclesiastical Consistory (1916) - Klieck Museum.jpg',
		'official_tag': 'PD-RU-exempt',
		'author_wikitext': 'Minsk Ecclesiastical Consistory (1916)',
		'date_wikitext': '1916',
		'description_en': 'Official five-year Imperial Russian passport booklet No. 15756 issued by the Minsk Ecclesiastical Consistory to Nadezhda Platonovna Novitskaya (1916). Collection of the Museum of History of Klieck Region.',
		'description_be': 'Афіцыйная пяцігадовая пашпартная кніжка № 15756, выдадзеная Мінскай духоўнай кансісторыяй (1916). Зборы Музея гісторыі Клеччыны.',
		'description_ru': 'Официальная пятилетняя паспортная книжка № 15756, выданная Минской духовной консисторией Н. П. Новицкой (1916). Из собрания Музея истории Клетчины.',
		'categories': ('Passports of the Russian Empire', 'Documents of Belarus', 'Klieck'),
	},
	{
		'slug': 'dakument-kopiia-pasportnaia-knizhka-bezsrochnaia',
		'filename': 'Official copy of indefinite Imperial Russian passport booklet (1917) - Minsk Regional Museum.jpg',
		'official_tag': 'PD-RU-exempt',
		'author_wikitext': 'Imperial Russian local administration (1917)',
		'date_wikitext': '1917',
		'description_en': 'Official 1917 certified transcript of an indefinite Imperial Russian passport booklet ("Копия. Паспортная книжка бессрочная"). Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Афіцыйная копія бестэрміновай пашпартнай кніжкі (1917). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Официальная копия бессрочной паспортной книжки (1917). Из собрания Минского областного краеведческого музея.',
		'categories': ('Passports of the Russian Empire', 'Documents of Belarus'),
	},
	{
		'slug': 'knizhka-pochtovo-telegrafnoi-gosudarstvennoi-sberegatelnoi-kassy',
		'filename': 'Imperial Russian Postal-Telegraph State Savings Bank passbook cover (1916) - Lyuban Museum.jpg',
		'official_tag': 'PD-RU-exempt',
		'author_wikitext': 'Imperial Russian State Savings Banks (1916)',
		'date_wikitext': '1916',
		'description_en': 'Official Imperial Russian Postal-Telegraph State Savings Bank passbook cover ("Почтово-телеграфная государственная сберегательная касса", 1916). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Вокладка ашчаднай кніжкі паштова-тэлеграфнай дзяржаўнай ашчаднай касы Расійскай імперыі (1916). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Обложка книжки почтово-телеграфной государственной сберегательной кассы Российской империи (1916). Из собрания Любанского музея народной славы.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus', 'Liubań'),
	},
	{
		'slug': 'knizhka-sberegatelnaja-pochtovo---telegrafnaja-gosudarstvennaja-sberegatelnaja-kassa-2',
		'filename': 'Imperial Russian Postal-Telegraph State Savings Bank passbook cover No. 2748 (Babruysk, 1916) - Babruysk Museum.jpg',
		'official_tag': 'PD-RU-exempt',
		'allow_anon': True,
		'author_wikitext': 'Imperial Russian State Savings Banks (1916)',
		'date_wikitext': '1916',
		'description_en': 'Official Imperial Russian Postal-Telegraph State Savings Bank passbook No. 2748 issued in Minsk Governorate (1916). Collection of the Babruysk Museum of Local Lore.',
		'description_be': 'Ашчадная кніжка № 2748 паштова-тэлеграфнай дзяржаўнай ашчаднай касы (1916). Зборы Бабруйскага краязнаўчага музея.',
		'description_ru': 'Сберегательная книжка № 2748 почтово-телеграфной государственной сберегательной кассы (1916). Из собрания Бобруйского краеведческого музея.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus', 'Babrujsk'),
	},
	{
		'slug': 'dakument-vedomost-o-cerkvi-mihailo---arhangelskoji-sobornoji-v-gor-lida',
		'filename': 'Official clerical inventory of Archangel Michael Cathedral in Lida Vedomost o tserkvi (1909) - Lida Museum.jpg',
		'official_tag': 'PD-RU-exempt',
		'author_wikitext': 'Lithuanian Orthodox Eparchy / Archangel Michael Cathedral in Lida (1909)',
		'date_wikitext': '1909',
		'description_en': 'Official 1909 ecclesiastical inventory register ("Ведомость о церкви Михаило-Архангельской Соборной в гор. Лида") documenting the history and construction of Lida Cathedral. Collection of the Lida Historical and Art Museum.',
		'description_be': 'Афіцыйная кліравая ведамасць Міхайла-Архангельскага сабора ў г. Лідзе (1909). Зборы Лідскага гісторыка-мастацкага музея.',
		'description_ru': 'Официальная клировая ведомость Михаило-Архангельского собора в г. Лиде (1909). Из собрания Лидского историко-художественного музея.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus', 'Lida'),
	},
	{
		'slug': 'dakument-vedomost-o-cerkvi',
		'filename': 'Official clerical inventory of Archangel Michael Cathedral in Lida (1924) - Lida Museum.jpg',
		'official_tag': 'PD-Poland-exempt',
		'author_wikitext': 'Archangel Michael Cathedral in Lida (1924)',
		'date_wikitext': '1924',
		'description_en': 'Official 1924 clerical inventory ("Ведомость о церкви") of the Archangel Michael Cathedral in Lida recording its 1797–1825 architectural history and 1842 fire. Collection of the Lida Historical and Art Museum.',
		'description_be': 'Афіцыйная кліравая ведамасць Міхайла-Архангельскага сабора ў Лідзе за 1924 год. Зборы Лідскага гісторыка-мастацкага музея.',
		'description_ru': 'Официальная клировая ведомость Михаило-Архангельского собора в Лиде за 1924 год. Из собрания Лидского историко-художественного музея.',
		'categories': ('Documents of Belarus', 'Lida'),
	},
	{
		'slug': 'dakument-metrika',
		'filename': 'Official death register extract from parish metric book for Maksim Bahdanovich family archive (1908) - Maksim Bahdanovich Museum.jpg',
		'official_tag': 'PD-RU-exempt',
		'author_wikitext': 'Russian Orthodox Parish Consistory (1908)',
		'date_wikitext': '1908',
		'description_en': 'Official 1908 metric book death register extract ("Выпись изъ метрической книги, часть третья, об умершихъ") from the Maksim Bahdanovich family archive. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Афіцыйная выпіска з метрычнай кнігі аб памерлых за 1908 год з сямейнага архіва Максіма Багдановіча. Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Официальная выпись из метрической книги об умерших за 1908 год из семейного архива Максима Богдановича. Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Maksim Bahdanovich', 'Documents of the Russian Empire', 'Birth certificates of Russia'),
	},
	{
		'slug': 'pasvedchanne-metricheskoe-svidtelstvo',
		'filename': 'Nizhny Novgorod Consistory birth certificate of Maksim Bahdanovich cousin No. 131 (13 October 1914) - Maksim Bahdanovich Museum.jpg',
		'official_tag': 'PD-RU-exempt',
		'author_wikitext': 'Nizhny Novgorod Ecclesiastical Consistory (13 October 1914)',
		'date_wikitext': '1914-10-13',
		'description_en': 'Official metric birth certificate issued by the Nizhny Novgorod Ecclesiastical Consistory on 13 October 1914 (entry No. 131) for a cousin of Belarusian poet Maksim Bahdanovich. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Афіцыйнае метрычнае пасведчанне Ніжагародскай духоўнай кансісторыі ад 13 кастрычніка 1914 года сваяка Максіма Багдановіча. Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Официальное метрическое свидетельство Нижегородской духовной консистории от 13 октября 1914 года из семейного архива Максима Богдановича. Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Maksim Bahdanovich', 'Documents of the Russian Empire', 'Birth certificates of Russia'),
	},
	{
		'slug': 'pasvedchanne-metricheskoe-svidtelstvo-2',
		'filename': 'Nizhny Novgorod Consistory birth certificate of Maksim Bahdanovich cousin No. 466 (13 October 1914) - Maksim Bahdanovich Museum.jpg',
		'official_tag': 'PD-RU-exempt',
		'author_wikitext': 'Nizhny Novgorod Ecclesiastical Consistory (13 October 1914)',
		'date_wikitext': '1914-10-13',
		'description_en': 'Official metric birth certificate issued by the Nizhny Novgorod Ecclesiastical Consistory on 13 October 1914 (entry No. 466, born 1901) from the Maksim Bahdanovich family archive. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Афіцыйнае метрычнае пасведчанне Ніжагародскай духоўнай кансісторыі ад 13 кастрычніка 1914 года (запіс № 466) з сямейнага архіва Максіма Багдановіча. Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Официальное метрическое свидетельство Нижегородской духовной консистории от 13 октября 1914 года (запись № 466) из семейного архива Максима Богдановича. Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Maksim Bahdanovich', 'Documents of the Russian Empire', 'Birth certificates of Russia'),
	},
	{
		'slug': 'pasvedchanne-metricheskoe-svidtelstvo-3',
		'filename': 'Nizhny Novgorod Consistory birth certificate of Maksim Bahdanovich cousin No. 558 (13 October 1914) - Maksim Bahdanovich Museum.jpg',
		'official_tag': 'PD-RU-exempt',
		'author_wikitext': 'Nizhny Novgorod Ecclesiastical Consistory (13 October 1914)',
		'date_wikitext': '1914-10-13',
		'description_en': 'Official metric birth certificate issued by the Nizhny Novgorod Ecclesiastical Consistory on 13 October 1914 (entry No. 558, born 1900) from the Maksim Bahdanovich family archive. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Афіцыйнае метрычнае пасведчанне Ніжагародскай духоўнай кансісторыі ад 13 кастрычніка 1914 года (запіс № 558) з сямейнага архіва Максіма Багдановіча. Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Официальное метрическое свидетельство Нижегородской духовной консистории от 13 октября 1914 года (запись № 558) из семейного архива Максима Богдановича. Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Maksim Bahdanovich', 'Documents of the Russian Empire', 'Birth certificates of Russia'),
	},
	{
		'slug': 'vipska-vipis-iz-metricheskoji-knigi-3',
		'filename': 'Official parish death register extract for Maksim Bahdanovich family archive (29 January 1917) - Maksim Bahdanovich Museum.jpg',
		'official_tag': 'PD-RU-exempt',
		'author_wikitext': 'Russian Orthodox Parish Consistory (29 January 1917)',
		'date_wikitext': '1917-01-29',
		'description_en': 'Official metric book death register extract dated 29 January 1917 from the Maksim Bahdanovich family archive. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Афіцыйная выпіска з метрычнай кнігі аб памерлых ад 29 студзеня 1917 года з архіва Максіма Багдановіча. Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Официальная выпись из метрической книги об умерших от 29 января 1917 года из архива Максима Богдановича. Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Maksim Bahdanovich', 'Documents of the Russian Empire', 'Birth certificates of Russia'),
	},
]


def main() -> None:
	'''Dry-run verify or upload all 39 Batch 31 pre-1931 official documents and passports.'''
	dry_run = '--dry-run' in sys.argv
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		commons_site.login()

	base_dir = Path('downloads/batch31_docs')
	receipts_path = Path('batch31_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists() and not dry_run:
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_slugs = {r['slug'] for r in receipts if r.get('status') in ('uploaded', 'duplicate_sha1')}

	all_cats = sorted({f'Category:{c}' for spec in ITEMS for c in spec['categories']})
	bad_cats: list[tuple[str, str]] = []
	for i in range(0, len(all_cats), 40):
		res = commons_site.simple_request(
			action='query',
			titles='|'.join(all_cats[i:i + 40]),
			prop='info|templates',
			tltemplates='Template:Category redirect',
			tllimit='max',
		).submit()
		for p in res['query']['pages'].values():
			if 'missing' in p:
				bad_cats.append(('MISSING', p['title']))
			elif p.get('templates') or 'redirect' in p:
				bad_cats.append(('REDIR', p['title']))
	if bad_cats:
		raise RuntimeError(f'Invalid categories in Batch 31: {bad_cats}')

	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for idx, spec in enumerate(ITEMS, start=1):
		slug = spec['slug']
		fname = spec['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate filename in Batch 31: {fname}')
		seen_filenames.add(fname)

		if not dry_run and slug in done_slugs:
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
			allow_anonymous_override=bool(spec.get('allow_anon', False)),
			is_belarus_official_exempt=True,
			official_exempt_tag=spec['official_tag'],
			current_year=2026,
		)
		if not decision.eligible:
			raise RuntimeError(f'Legal check failed for {slug}: {decision.reason}')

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

		if dry_run:
			print(f'[{idx}/{total}] DRY-RUN OK: {fname} | {decision.license_wikitext.splitlines()[1]}', flush=True)
			continue

		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{idx}/{total}] SKIP dup SHA-1 {slug}: {dups}', flush=True)
			receipts.append({'slug': slug, 'status': 'duplicate_sha1', 'existing': dups, 'sha1': sha1_hex})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding='utf-8')
			continue

		summary = f'Upload public domain pre-1931 official historical document from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
		result = upload_to_commons(
			local_path=local_img,
			target_filename=fname,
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
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{idx}/{total}] UPLOADED {result["title"]}', flush=True)
		time.sleep(0.5)

	if dry_run:
		print(f'BATCH 31 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
		return

	uploaded_titles = [r['commons_title'] for r in receipts if r.get('status') == 'uploaded']
	all_used_cats: set[str] = set()
	bad: list[tuple[str, str]] = []
	for i in range(0, len(uploaded_titles), 20):
		params: dict[str, str] = {
			'action': 'query',
			'titles': '|'.join(uploaded_titles[i:i + 20]),
			'prop': 'categories',
			'cllimit': 'max',
		}
		while True:
			res = commons_site.simple_request(**params).submit()
			for p in res['query']['pages'].values():
				t = p['title']
				for c in p.get('categories', []):
					ct = c['title']
					all_used_cats.add(ct)
					low = ct.lower()
					if any(k in low for k in ('error', 'incorrect', 'unknown (other)', 'problem', 'untagged', 'no license', 'deletion')):
						bad.append((t, ct))
			if 'continue' not in res:
				break
			params.update(res['continue'])

	cat_list = sorted(all_used_cats)
	redlinks: list[str] = []
	for i in range(0, len(cat_list), 40):
		cres = commons_site.simple_request(action='query', titles='|'.join(cat_list[i:i + 40])).submit()
		for p in cres['query']['pages'].values():
			if 'missing' in p:
				redlinks.append(p['title'])

	print(f'BATCH 31 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)
	if bad or redlinks:
		raise SystemExit(1)


if __name__ == '__main__':
	main()
