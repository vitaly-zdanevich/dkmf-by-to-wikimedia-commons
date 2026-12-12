'''Upload curated, visually & legally verified Batch 24 (23 pre-1906 flat printed works & postcards).

Covers pre-1906 flat 2D printed ephemera, rare prints, periodicals, and historic postcards
across Belarusian museums: 1685 Lublin Jesuit imprint by Piotr Stanislaw Dunin (1635-1704),
1830 Dodatek do Kuryera Litewskiego, 1889 Belarusian Tatar calligraphic muhir, 1891 Minsk
Diocesan Gazette, 1904 Hrozava Jewish wedding invitation, 1890s Horki pharmacy label,
9 historic 1901-1904 postcards of Orsha, and a 1901-1905 postcard of Brest-Litovsk Central Station.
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


DEATH_YEARS: dict[str, int] = {
	'Дунін П.С. Пётр Станіслаў': 1704,
}

ITEMS: list[dict[str, Any]] = [
	{
		'slug': 'drukavanae-vidanne-imie-slawy-pelne-s-stanislaw-iskvp-krakowski-',
		'filename': 'Piotr Stanislaw Dunin - Imie Slawy Pelne dedication to Stanislaw Lipski (1685) - Hrodna Museum.jpg',
		'author_wikitext': 'Piotr Stanisław Dunin (1635–1704)',
		'date_wikitext': '1685',
		'description_en': 'Printed Latin/Polish dedicatory leaf to Stanisław Lipski, President of the Crown Tribunal, from Piotr Stanisław Dunin\'s panegyric "Imię sławy pełne... S. Stanisław biskup krakowski" printed at the Jesuit Press in Lublin (1685). Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Пётр Станіслаў Дунін (1635–1704). Друкаванае выданне «Imię sławy pełne... S. Stanisław biskup krakowski» (Люблін, 1685). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Пётр Станислав Дунин (1635–1704). Печатное издание «Imię sławy pełne... S. Stanisław biskup krakowski» (Люблин, 1685). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Hrodna',),
	},
	{
		'slug': 'dadatak-da-gazeti-dodatek-do-gazety-kuryera-litewskiego-nru-15',
		'filename': 'Dodatek do Gazety Kuryera Litewskiego No. 15, Minsk estate notice (1830) - Nesvizh Museum-Reserve.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1830',
		'description_en': 'Polish-language supplement "Dodatek do Gazety Kuryera Litewskiego Nru 15" (1830) containing a public notice from Minsk regarding estates of Princess Stefania Radziwiłł-Wittgenstein in Minsk Governorate. Collection of the National Historical and Cultural Museum-Reserve "Niasvizh".',
		'description_be': 'Дадатак да газеты «Dodatek do gazety Kuryera Litewskiego Nru 15» (1830) з аб’явай пра маёнткі ў Мінскай губерні. Са збору Нацыянальнага гісторыка-культурнага музея-запаведніка «Нясвіж».',
		'description_ru': 'Приложение к газете «Dodatek do gazety Kuryera Litewskiego Nru 15» (1830) с объявлением об имениях в Минской губернии. Из собрания Национального историко-культурного музея-заповедника «Несвиж».',
		'categories': ('Niasviž Castle Complex',),
	},
	{
		'slug': 'mugir',
		'filename': 'Belarusian Tatar Islamic calligraphic muhir print (1889) - Uzda Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1889',
		'description_en': '1889 printed Islamic calligraphic muhir (traditional Belarusian Tatar religious wall print with Quranic calligraphy and stylized mosque motif). Collection of the Uzda District Museum of Local Lore.',
		'description_be': 'Мугір — друкаваны беларуска-татарскі ісламскі каліграфічны абраз (1889). Са збору Уздзенскага раённага гісторыка-краязнаўчага музея.',
		'description_ru': 'Мугир — печатный белорусско-татарский исламский каллиграфический лист (1889). Из собрания Узденского районного историко-краеведческого музея.',
		'categories': ('Lipka Tatars', 'Islam in Belarus', 'Islamic calligraphy', 'Uzda'),
	},
	{
		'slug': 'zaprashenne-5',
		'filename': 'Printed Jewish wedding invitation of Fanny and Anatoly in Hrozava, Slutsk Uyezd (5 October 1904) - Nesvizh Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1904-10-05',
		'description_en': 'Printed wedding invitation issued by the Danilevich and Reinstein families for the marriage of Fanny and Anatoly in Hrozava (Grozovo), Slutsk Uyezd, on 5 October 1904 (9 Cheshvan 5665). Collection of the Nesvizh Museum of Local Lore.',
		'description_be': 'Друкаванае запрашэнне на вяселле Фані і Анатоля ў мястэчку Грозава Слуцкага павета (5 кастрычніка 1904 г.). Са збору Нясвіжскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Печатное приглашение на бракосочетание Фанни и Анатолия в местечке Грозово Слуцкого уезда (5 октября 1904 г.). Из собрания Несвижского историко-краеведческого музея.',
		'categories': ('Kapyĺ District', 'Sluck', 'Niasviž'),
	},
	{
		'slug': 'zhurnal-minskiia-eparkhialnyia-vedomosti',
		'filename': 'Minskiya Eparkhialnyya Vedomosti No. 20, Minsk Diocesan Gazette cover (15 September 1891) - Myadzyel Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1891-09-15',
		'description_en': 'Title cover of "Minskiya Eparkhialnyya Vedomosti" (Minsk Diocesan Gazette), No. 20, 15 September 1891. Collection of the Myadzyel Museum of People\'s Glory.',
		'description_be': 'Вокладка выдання «Мінскія епархіяльныя ведамасці» № 20 ад 15 верасня 1891 г. Са збору Мядзельскага музея народнай славы.',
		'description_ru': 'Обложка журнала «Минскія епархіальныя ведомости» № 20 от 15 сентября 1891 г. Из собрания Мядельского музея народной славы.',
		'categories': ('Miadziel',),
	},
	{
		'slug': 'zhurnal-imperatorskago-moskovskago-obshchestva-selskago-khoziaistva',
		'filename': 'Journal of Agriculture and Sheep Farming No. 5 cover (1848) - Dzyarzhynsk Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1848',
		'description_en': 'Front cover of "Journal of Agriculture and Sheep Farming" (No. 5, 1848), published by the Imperial Moscow Agricultural Society. Collection of the Dzyarzhynsk District Museum of Local Lore.',
		'description_be': 'Вокладка «Часопіса сельскай гаспадаркі і авечкагадоўлі» № 5 (1848). Са збору Дзяржынскага раённага гісторыка-краязнаўчага музея.',
		'description_ru': 'Обложка «Журнала сельского хозяйства и овцеводства» № 5 (1848). Из собрания Дзержинского районного историко-краеведческого музея.',
		'categories': ('Dziaržynsk',),
	},
	{
		'slug': 'signatura-4',
		'filename': 'Pharmacy prescription label of N. L. Poddvorny pharmacy in Horki, Mogilev Governorate (1890-1899) - Horki Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1890|1899}}',
		'description_en': 'Late 19th-century printed yellow pharmacy prescription label (signatura) from the pharmacy of N. L. Poddvorny in Horki (Gorki), Mogilev Governorate, bearing the Russian Imperial coat of arms. Collection of the Horki District Historical and Ethnographic Museum.',
		'description_be': 'Аптэчная сігнатура аптэкі Н. Л. Паддворнага ў г. Горкі Магілёўскай губерніі (1890–1899). Са збору Горацкага раённага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Аптечная сигнатура аптеки Н. Л. Поддворного в г. Горки Могилёвской губернии (1890–1899). Из собрания Горецкого районного историко-этнографического музея.',
		'categories': ('Horki',),
	},
	{
		'slug': 'notni-albom-le-al-moderne',
		'filename': 'Le bal moderne salon dance sheet music album cover, Zimmermann edition (1900) - Maksim Bahdanovich Museum Hrodna.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1900',
		'description_en': 'Illustrated cover of the salon dance sheet music album "Le bal moderne" published by J. H. Zimmermann (Saint Petersburg / Moscow / Leipzig, 1900). Collection of the Maksim Bahdanovich Museum in Hrodna.',
		'description_be': 'Вокладка нотнага альбома салонных танцаў «Le bal moderne» выдання Ю. Г. Цымермана (1900). Са збору Музея Максіма Багдановіча ў Гродне.',
		'description_ru': 'Обложка нотного альбома салонных танцев «Le bal moderne» издания Ю. Г. Циммермана (1900). Из собрания Музея Максима Богдановича в Гродно.',
		'categories': ('Hrodna',),
	},
	{
		'slug': 'chasops-chitalnja-narodnoji-shkoli',
		'filename': 'Chitalnya Narodnoy Shkoly magazine cover Kazhetsya (1899) - National Historical Museum of Belarus.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1899',
		'description_en': 'Cover of the Russian educational periodical "Chitalnya Narodnoy Shkoly" (People\'s School Reader), issue "Kazhetsya" (Saint Petersburg, 1899). Collection of the National Historical Museum of the Republic of Belarus.',
		'description_be': 'Вокладка часопіса «Чытальня народнай школы» (Санкт-Пецярбург, 1899). Са збору Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'description_ru': 'Обложка журнала «Читальня народной школы» («Кажется», Санкт-Петербург, 1899). Из собрания Национального исторического музея Республики Беларусь.',
		'categories': ('State Catalog of the Museum Fund of the Republic of Belarus',),
	},
	{
		'slug': 'zhurnal-voskresnyi-den',
		'filename': 'Voskresny Den illustrated magazine No. 42 front page (1904) - Uzda Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1904',
		'description_en': 'Front page of the illustrated Christian family magazine "Voskresny Den", No. 42 (1904). Collection of the Uzda District Museum of Local Lore.',
		'description_be': 'Першая старонка ілюстраванага часопіса «Воскресный день» № 42 (1904). Са збору Уздзенскага раённага гісторыка-краязнаўчага музея.',
		'description_ru': 'Первая страница иллюстрированного журнала «Воскресный день» № 42 (1904). Из собрания Узденского районного историко-краеведческого музея.',
		'categories': ('Uzda',),
	},
	{
		'slug': 'chasops-niva-13',
		'filename': 'Niva illustrated magazine No. 1 cover (1 January 1905) - National Historical Museum of Belarus.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1905-01-01',
		'description_en': 'Front cover of the illustrated Russian weekly magazine "Niva", No. 1, 1 January 1905. Collection of the National Historical Museum of the Republic of Belarus.',
		'description_be': 'Вокладка ілюстраванага часопіса «Ніва» № 1 ад 1 студзеня 1905 г. Са збору Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'description_ru': 'Обложка иллюстрированного журнала «Нива» № 1 от 1 января 1905 г. Из собрания Национального исторического музея Республики Беларусь.',
		'categories': ('Niva (magazine)',),
	},
	# --- Historic 1901-1904 postcards of Orsha (10) & vintage postcard (1) ---
	{
		'slug': 'otkrytka-g-orsha-dukhovnoe-uchilishche-i-most-na-rk-orshitc',
		'filename': 'Postcard Orsha, Theological School and bridge over the Arshytsa River (1901) - Orsha Museum Complex.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1901',
		'description_en': 'Early 20th-century postcard "Orsha. Theological School and Bridge over the Arshytsa River" (1901). Collection of the Museum Complex of History and Culture of Orsha Region.',
		'description_be': 'Паштоўка «Г. Орша. Духоўнае вучылішча і мост на рацэ Аршыцы» (1901). Са збору Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Открытка «Г. Орша. Духовное училище и мостъ на рѣкѣ Оршицѣ» (1901). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Orša', '20th-century postcards of Belarus'),
	},
	{
		'slug': 'otkrytka-orsha-vid-s-zadnprovia-na-gorod',
		'filename': 'Postcard Orsha, View of the town from Zadneprovye across the Dnieper (1901) - Orsha Museum Complex.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1901',
		'description_en': 'Early 20th-century postcard "Orsha — View of the Town from Zadneprovye" showing the Dnieper riverfront and churches (1901). Collection of the Museum Complex of History and Culture of Orsha Region.',
		'description_be': 'Паштоўка «Орша — від з Задняпроўя на горад» (1901). Са збору Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Открытка «Орша — Видъ съ Заднѣпровья на городъ» (1901). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Orša', '20th-century postcards of Belarus'),
	},
	{
		'slug': 'otkrytka-orsha-orcha-3-ploshchad-u-gorodskogo-sada',
		'filename': 'Postcard Orsha No. 3, Square by the City Garden (1904) - Orsha Museum Complex.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1904',
		'description_en': 'Historic postcard "Orsha — Orcha. No. 3. Square by the City Garden" (1904). Collection of the Museum Complex of History and Culture of Orsha Region.',
		'description_be': 'Паштоўка «Орша — Orcha. № 3. Плошча ля гарадскога сада» (1904). Са збору Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Открытка «Орша — Orcha. № 3. Площадь у городского сада» (1904). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Orša', '20th-century postcards of Belarus'),
	},
	{
		'slug': 'otkrytka-g-orsha-gorodskaia-uprava',
		'filename': 'Postcard Orsha, City Administration Building Gorodskaya Uprava (1901) - Orsha Museum Complex.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1901',
		'description_en': 'Historic postcard "Orsha. City Administration Building (Gorodskaya Uprava)" with fire watchtower (1901). Collection of the Museum Complex of History and Culture of Orsha Region.',
		'description_be': 'Паштоўка «г. Орша. Гарадская ўправа» (1901). Са збору Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Открытка «г. Орша. Городская управа» (1901). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Orša', '20th-century postcards of Belarus'),
	},
	{
		'slug': 'otkrytka-orsha-zhenskaia-gimnaziia',
		'filename': 'Postcard Orsha, Women Gymnasium (1901) - Orsha Museum Complex.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1901',
		'description_en': 'Historic postcard "No. 9. Orsha. Women\'s Gymnasium" (1901). Collection of the Museum Complex of History and Culture of Orsha Region.',
		'description_be': 'Паштоўка «№ 9. Орша. Жаночая гімназія» (1901). Са збору Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Открытка «№ 9. Орша. Женская гимназія» (1901). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Orša', '20th-century postcards of Belarus'),
	},
	{
		'slug': 'otkrytka-orsha-orcha-6-vid-goroda-s-dnpra',
		'filename': 'Postcard Orsha No. 6, View of the town from the Dnieper River (1904) - Orsha Museum Complex.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1904',
		'description_en': 'Historic postcard "Orsha — Orcha. No. 6. View of the Town from the Dnieper" (1904). Collection of the Museum Complex of History and Culture of Orsha Region.',
		'description_be': 'Паштоўка «Орша — Orcha. № 6. Від горада з Дняпра» (1904). Са збору Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Открытка «Орша — Orcha. № 6. Видъ города съ Днѣпра» (1904). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Orša', '20th-century postcards of Belarus'),
	},
	{
		'slug': 'otkrytka-orsha-parakhodnyia-pristani-ilinskaia-tcerkov-i-kostel',
		'filename': 'Postcard Orsha, Steamboat Piers, Saint Elijah Church and Catholic Church (1901) - Orsha Museum Complex.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1901',
		'description_en': 'Historic postcard "Orsha. Steamboat Piers, Church of Saint Elijah, and Catholic Church" on the Dnieper (1901). Collection of the Museum Complex of History and Culture of Orsha Region.',
		'description_be': 'Паштоўка «Орша. Параходныя прыстані, Ільінская царква і касцёл» (1901). Са збору Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Открытка «Орша. Пароходныя пристани, Ильинская Церковь и Костелъ» (1901). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Orša', '20th-century postcards of Belarus'),
	},
	{
		'slug': 'otkrytka-orsha-orcha-8-vozkal',
		'filename': 'Postcard Orsha No. 8, Railway Station (1904) - Orsha Museum Complex.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1904',
		'description_en': 'Historic postcard "Orsha — Orcha. No. 8. Railway Station" showing the station building and steam locomotive (1904). Collection of the Museum Complex of History and Culture of Orsha Region.',
		'description_be': 'Паштоўка «Орша — Orcha. № 8. Вакзал» (1904). Са збору Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Открытка «Орша — Orcha. № 8. Вокзалъ» (1904). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Orša', '20th-century postcards of Belarus'),
	},
	{
		'slug': 'otkrytka-orsha-orcha-5-vid-na-gorod',
		'filename': 'Postcard Orsha No. 5, Panoramic View of the Town and River Pier (1904) - Orsha Museum Complex.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1904',
		'description_en': 'Historic postcard "Orsha — Orcha. No. 5. View of the Town" showing river vessels and skyline (1904). Collection of the Museum Complex of History and Culture of Orsha Region.',
		'description_be': 'Паштоўка «Орша — Orcha. № 5. Від на горад» (1904). Са збору Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Открытка «Орша — Orcha. № 5. Видъ на городъ» (1904). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Orša', '20th-century postcards of Belarus'),
	},
	{
		'slug': 'null-1-2-6',
		'filename': 'Postcard River and wooden bridge near Orsha (1901) - Orsha Museum Complex.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1901',
		'description_en': 'Early 20th-century photographic postcard depicting a river and wooden bridge in Orsha region (1901). Collection of the Museum Complex of History and Culture of Orsha Region.',
		'description_be': 'Паштоўка з краявідам ракі і драўлянага моста (1901). Са збору Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Открытка с видом реки и деревянного моста (1901). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Orša', '20th-century postcards of Belarus'),
	},
	{
		'slug': 'null-1-3-1',
		'filename': 'Photographic postcard of father and child with two white rabbits (1901) - Orsha Museum Complex.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1901',
		'description_en': 'Early 20th-century sepia photographic postcard depicting a man and young child playing with two white rabbits (1901). Collection of the Museum Complex of History and Culture of Orsha Region.',
		'description_be': 'Фотапаштоўка: мужчына з дзіцем і двума белымі трусамі (1901). Са збору Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Фотооткрытка: мужчина с ребёнком и двумя белыми кроликами (1901). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Orša', '20th-century postcards of Belarus'),
	},
	{
		'slug': 'kartochka-pochtovaja-brest-litovsk-centralniji-vokzal',
		'filename': 'Tinted postcard Brest-Litovsk Central Railway Station (1901-1905) - Brest Hero-Fortress Memorial.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1901|1905}}',
		'description_en': 'Early 20th-century color-tinted postcard "Brest-Litovsk. Central Railway Station" (1901–1905). Collection of the Brest Hero-Fortress Memorial Complex.',
		'description_be': 'Паштовая картка «Брэст-Літоўск. Цэнтральны вакзал» (1901–1905). Са збору Мемарыяльнага комплексу «Брэсцкая крэпасць-герой».',
		'description_ru': 'Почтовая карточка «Брестъ-Литовскъ. Центральный вокзалъ» (1901–1905). Из собрания Мемориального комплекса «Брестская крепость-герой».',
		'categories': ('Brest (Belarus)', '20th-century postcards of Belarus'),
	},
]


def main() -> None:
	'''Upload all 23 curated Batch 24 pre-1906 printed items & postcards and audit.'''
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	base_dir = Path('downloads/batch24_pechatnie')
	receipts_path = Path('batch24_receipts.json')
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
			author_death_years=DEATH_YEARS,
			allow_anonymous_override=False,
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

		summary = f'Upload public domain pre-1906 print or postcard from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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

	print(f'BATCH 24 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
