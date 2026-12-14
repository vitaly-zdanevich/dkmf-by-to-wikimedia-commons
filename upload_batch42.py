'''Upload Batch 42: 45 visually verified Belarusian literary classics, periodicals, 1917 revolutionary postcard, unique Imperial/RSFSR banknotes, and WWII Red Army orders.

Combines:
- 11 landmark early Belarusian literary editions (1908-1928): Yanka Kupala debut
  collection Zhaleika (1908) and Advechnaja piesnia (1910); Yakub Kolas Druhoje
  cytannie (1909), Piesni-zalby (1910), Toustaje palena (1913), Rodnyja zjavy (1914),
  U paleskaj hlusy (1923), Kazki zyccia (1927), Niomnau dar (1928), Symon Muzyka
  portrait cover (1928); and the 1928 West Belarusian anthology Run Viesnachodu
- 6 periodical issues placed directly into their dedicated Wikidata-linked Commons
  categories: Bielaruski Kalendar na 1922 hod (Category:Biełaruski kalendar),
  Golos Minuvshego 1912 (Category:Golos Minuvshego), and 4 distinct 1915 covers of
  Priroda i Lyudi (Category:Nature and People)
- 2 historical prints/postcards: Wojciech Kossak (1856-1942) Oath of Tadeusz
  Kosciuszko plate (1928 album) and 10 March 1917 February Revolution postcard
- 21 unique Imperial Russian, Russian Provisional Government, and RSFSR banknotes
  (1905-1923, including 1915 1/2/50 kopeks, 1917 5r/20r/40r/250r, 1917 5% Freedom
  Loan 100r bond, 1918 Pyatakovka 5r, 1921 25,000r, 1922 25r, 1923 500r)
- 5 official 1944-1945 Red Army NKO USSR Supreme Commander citations (Vyborg,
  Smolensk/Roslavl, Cluj/Szeged, Yelnya) and 25 August 1945 artillery combat order
  under PD-RU-exempt

Every item was visually inspected on contact sheets, checked for cover illustrator
death years (excluding copyrighted post-1973 illustrators), SHA-1 deduplicated, and
verified against canonical Wikimedia Commons categories.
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


DEATH_YEARS: dict[str, int] = {
	'Янка Купала': 1942,
	'Якуб Колас': 1956,
	'Тарас Гушча (Міцкевіч Канстанцін Міхайлавіч)': 1956,
	'Зарыньш (.Р. (Заррыньш) Рыхард': 1939,
	'Wojciech Kossak': 1942,
}


ITEMS: list[dict[str, Any]] = [
	# --- 1. Landmark Belarusian Literary Classics, Periodicals & Prints (19) ---
	{
		'fname': '001_knga-belarusk-kalendar-na-1922-god_fa3390a6-8311-40f0-b3ac-e331493bca23',
		'filename': 'Bielaruski Kalendar na 1922 hod green ornamental cover (Wilno, 1921) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Belarusian Publishing Society (Wilno)',
		'date_wikitext': '1921',
		'description_en': 'Front cover of the annual Belarusian almanac "Беларускі каляндар на 1922 г." published by the Belarusian Publishing Society in Wilno (1921). Collection of the Minsk Regional Local Lore Museum.',
		'description_be': 'Вокладка выдання «Беларускі каляндар на 1922 г.» Беларускага выдавецкага таварыства (Вільня, 1921). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Обложка издания «Беларускі каляндар на 1922 г.» Белорусского издательского общества (Вильна, 1921). Из собрания Минского областного краеведческого музея.',
		'categories': ('Biełaruski kalendar', 'Belarusian-language books'),
		'allow_anon': True,
		'anon_country': 'BY',
	},
	{
		'fname': '058_knga-zhalejika-21_f3da0ad1-1aa2-46b5-9e97-2185cc85bb2f',
		'filename': 'Yanka Kupala - Zhaleika first poetry collection cover (St. Petersburg, 1908) - Yanka Kupala Museum.jpg',
		'author_wikitext': '{{Creator:Yanka Kupala}}',
		'date_wikitext': '1908',
		'description_en': 'Front cover of "Жалейка" ("The Pipe", St. Petersburg, 1908), the landmark debut poetry collection by Belarusian national poet Yanka Kupala (1882-1942). Collection of the Yanka Kupala State Literary Museum.',
		'description_be': 'Вокладка першага паэтычнага зборніка Янкі Купалы «Жалейка» (Пецярбург, 1908). Зборы Дзяржаўнага літаратурнага музея Янкі Купалы.',
		'description_ru': 'Обложка первого поэтического сборника Янки Купалы «Жалейка» (Петербург, 1908). Из собрания Государственного литературного музея Янки Купалы.',
		'categories': ('Yanka Kupala', 'Belarusian-language books', '1908 books'),
	},
	{
		'fname': '057_knga-advechnaja-pesnja-11_50fd0772-5cc5-41ab-a2a5-6a70e48fdbd3',
		'filename': 'Yanka Kupala - Advechnaja piesnia first edition cover (St. Petersburg, 1910) - Yanka Kupala Museum.jpg',
		'author_wikitext': '{{Creator:Yanka Kupala}}',
		'date_wikitext': '1910',
		'description_en': 'Front cover of the dramatic poem "Адвечная песьня" ("The Eternal Song") by Yanka Kupala (1882-1942), published by A. Hrynievich in St. Petersburg (1910). Collection of the Yanka Kupala State Literary Museum.',
		'description_be': 'Вокладка першага выдання драматычнай паэмы Янкі Купалы «Адвечная песьня» (Пецярбург, выданне А. Грыневіча, 1910). Зборы Дзяржаўнага літаратурнага музея Янкі Купалы.',
		'description_ru': 'Обложка первого издания драматической поэмы Янки Купалы «Адвечная песьня» (Петербург, издание А. Гриневича, 1910). Из собрания Государственного литературного музея Янки Купалы.',
		'categories': ('Yanka Kupala', 'Belarusian-language books', '1910 books'),
	},
	{
		'fname': '051_knga-drugoe-chitanne-dlja-dzjaceji-belarusa-3_2d136ab0-666f-4a85-82f4-db031c5028dc',
		'filename': 'Yakub Kolas - Druhoje cytannie dla dziaciej bielarusau cover (St. Petersburg, 1909) - Yakub Kolas Museum.jpg',
		'author_wikitext': '{{Creator:Yakub Kolas}}',
		'date_wikitext': '1909',
		'description_en': 'Front cover of "Другое чытанне для дзяцей беларусаў" ("Second Reader for Belarusian Children", St. Petersburg, 1909, Zahlienie Sontsa i u Nasha Akontsa Press) by Yakub Kolas (1882-1956), edited by L. Seuruk. Collection of the Yakub Kolas State Literary-Memorial Museum.',
		'description_be': 'Вокладка кнігі Якуба Коласа «Другое чытанне для дзяцей беларусаў» (Пецярбург, «Загляне сонца і ў наша аконца», 1909). Зборы Дзяржаўнага літаратурна-мемарыяльнага музея Якуба Коласа.',
		'description_ru': 'Обложка книги Якуба Коласа «Другое чытанне для дзяцей беларусаў» (Петербург, 1909). Из собрания Государственного литературно-мемориального музея Якуба Коласа.',
		'categories': ('Yakub Kolas', 'Belarusian-language books', '1909 books'),
	},
	{
		'fname': '053_knga-pesn-zhalbi-3_ff55877e-a14f-411d-b07d-aaad2aed150b',
		'filename': 'Yakub Kolas - Piesni-zalby first poetry collection cover (Wilno, 1910) - Yakub Kolas Museum.jpg',
		'author_wikitext': '{{Creator:Yakub Kolas}}',
		'date_wikitext': '1910',
		'description_en': 'Front cover of "Песьні-жальбы" ("Songs of Sorrow", Wilno, Nasha Niva Press, 1910), the debut poetry collection by Belarusian national poet Yakub Kolas (1882-1956), published while the author was imprisoned in Minsk. Collection of the Yakub Kolas State Literary-Memorial Museum.',
		'description_be': 'Вокладка першага паэтычнага зборніка Якуба Коласа «Песьні-жальбы» (Вільня, 1910). Зборы Дзяржаўнага літаратурна-мемарыяльнага музея Якуба Коласа.',
		'description_ru': 'Обложка первого поэтического сборника Якуба Коласа «Песьні-жальбы» (Вильна, 1910). Из собрания Государственного литературно-мемориального музея Якуба Коласа.',
		'categories': ('Yakub Kolas', 'Belarusian-language books', '1910 books'),
	},
	{
		'fname': '041_knga-tostae-palena-2_63404c60-86be-40f5-bd0e-d4a27c631078',
		'filename': 'Yakub Kolas (Taras Husca) - Toustaje palena cover (1913) - Hudzievichy Museum.jpg',
		'author_wikitext': '{{Creator:Yakub Kolas}}',
		'date_wikitext': '1913',
		'description_en': 'Front cover of the story "Тоўстае палена" ("The Thick Log", 1913) by Yakub Kolas writing as Taras Hushcha (1882-1956). Collection of the Hudzievichy State Literary and Local Lore Museum.',
		'description_be': 'Вокладка кнігі Якуба Коласа (Тараса Гушчы) «Тоўстае палена» (1913). Зборы Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Обложка книги Якуба Коласа (Тараса Гущи) «Тоўстае палена» (1913). Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('Yakub Kolas', 'Belarusian-language books', '1913 books'),
	},
	{
		'fname': '008_knga-rodnija-zjavi_57d4ead6-33a9-43e2-aee3-b5effa0048eb',
		'filename': 'Yakub Kolas - Rodnyja zjavy printed page with poem Dumki u darozi (1914) - Minsk Regional Museum.jpg',
		'author_wikitext': '{{Creator:Yakub Kolas}}',
		'date_wikitext': '1914',
		'description_en': 'Printed page featuring the poem "Думкі ў дарозі" from "Родныя з\'явы" ("Native Phenomena", 1914) by Yakub Kolas (1882-1956). Collection of the Minsk Regional Local Lore Museum.',
		'description_be': 'Старонка з вершам «Думкі ў дарозі» з кнігі Якуба Коласа «Родныя з\'явы» (1914). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Страница со стихотворением «Думкі ў дарозі» из книги Якуба Коласа «Родныя з\'явы» (1914). Из собрания Минского областного краеведческого музея.',
		'categories': ('Yakub Kolas', 'Belarusian-language books', '1914 books'),
	},
	{
		'fname': '003_knga-u-paleskaji-glushi-2_f2f3004c-e70e-4ad9-ac95-e39cbdbd9130',
		'filename': 'Yakub Kolas (Taras Husca) - U paleskaj hlusy first edition cover (Wilno, 1923) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': '{{Creator:Yakub Kolas}}',
		'date_wikitext': '1923',
		'description_en': 'Front cover of the first edition of "У палескай глушы" ("In the Polesian Backwoods", Wilno, B. Kleckin Belarusian Publishing House, 1923) by Yakub Kolas writing as Taras Hushcha (1882-1956). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Вокладка першага выдання аповесці Якуба Коласа (Тараса Гушчы) «У палескай глушы» (Вільня, 1923). Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Обложка первого издания повести Якуба Коласа (Тараса Гущи) «У палескай глушы» (Вильна, 1923). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Yakub Kolas', 'Belarusian-language books', '1923 books'),
	},
	{
		'fname': '050_knga-kazk-zhiccja-1907-1921_42f08d90-a421-4179-95f6-feac9e2e1c58',
		'filename': 'Yakub Kolas (Taras Husca) - Kazki zyccia 1907-1921 cover (Wilno, 1927) - Yakub Kolas Museum.jpg',
		'author_wikitext': '{{Creator:Yakub Kolas}}',
		'date_wikitext': '1927',
		'description_en': 'Front cover of "Казкі жыцьця. 1907-1921" ("Tales of Life", Wilno, B. Kleckin Publishing House, 1927) by Yakub Kolas writing as Taras Hushcha (1882-1956). Collection of the Yakub Kolas State Literary-Memorial Museum.',
		'description_be': 'Вокладка зборніка Якуба Коласа (Тараса Гушчы) «Казкі жыцьця. 1907—1921» (Вільня, 1927). Зборы Дзяржаўнага літаратурна-мемарыяльнага музея Якуба Коласа.',
		'description_ru': 'Обложка сборника Якуба Коласа (Тараса Гущи) «Казкі жыцьця. 1907—1921» (Вильна, 1927). Из собрания Государственного литературно-мемориального музея Якуба Коласа.',
		'categories': ('Yakub Kolas', 'Belarusian-language books', '1927 books'),
	},
	{
		'fname': '007_knga-nemna-dar--nshija-raskazi-2_8a8fb3bd-b316-4785-90ed-a96fff803fbc',
		'filename': 'Yakub Kolas (Taras Husca) - Niomnau dar i insyja raskazy cover (Wilno, 1928) - Minsk Regional Museum.jpg',
		'author_wikitext': '{{Creator:Yakub Kolas}}',
		'date_wikitext': '1928',
		'description_en': 'Front cover of "Нёмнаў дар і іншыя расказы" ("The Gift of the Neman and Other Stories", Wilno, B. Kleckin Publishing House, 1928) by Yakub Kolas writing as Taras Hushcha (1882-1956). Collection of the Minsk Regional Local Lore Museum.',
		'description_be': 'Вокладка зборніка апавяданняў Якуба Коласа (Тараса Гушчы) «Нёмнаў дар і іншыя расказы» (Вільня, 1928). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Обложка сборника рассказов Якуба Коласа (Тараса Гущи) «Нёмнаў дар і іншыя расказы» (Вильна, 1928). Из собрания Минского областного краеведческого музея.',
		'categories': ('Yakub Kolas', 'Belarusian-language books', '1928 books'),
	},
	{
		'fname': '029_knga-simon-muzika_0d0ffefd-ab00-4db8-a21d-ffffc0a79e76',
		'filename': 'Yakub Kolas - Symon Muzyka portrait cover edition (1928) - Minsk Regional Museum.jpg',
		'author_wikitext': '{{Creator:Yakub Kolas}}',
		'date_wikitext': '1928',
		'description_en': 'Front cover of the 1928 edition of the epic poem "Сымон Музыка" ("Symon the Musician") by Yakub Kolas (1882-1956), featuring a printed portrait of the poet. Collection of the Minsk Regional Local Lore Museum.',
		'description_be': 'Вокладка выдання паэмы Якуба Коласа «Сымон Музыка» з партрэтам аўтара (1928). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Обложка издания поэмы Якуба Коласа «Сымон Музыка» с портретом автора (1928). Из собрания Минского областного краеведческого музея.',
		'categories': ('Yakub Kolas', 'Belarusian-language books', '1928 books'),
	},
	{
		'fname': '042_knga-run-vesnahodu-zbornk-tvora-paeta--psmennka-zahodnj_e33c37cb-f320-4cd8-b7a0-c1eac7e92183',
		'filename': 'Run Viesnachodu West Belarusian literary anthology cover (Wilno, 1928) - Hudzievichy Museum.jpg',
		'author_wikitext': 'Belarusian Publishing Society (Wilno)',
		'date_wikitext': '1928',
		'description_en': 'Typographic front cover of "Рунь веснаходу" ("Sprouts of Spring"), an anthology of West Belarusian poets and writers published by the Belarusian Publishing Society in Wilno (1928). Collection of the Hudzievichy State Literary and Local Lore Museum.',
		'description_be': 'Вокладка літаратурнага альманаха «Рунь веснаходу. Зборнік твораў паэтаў і пісьменьнікаў Заходняй Беларусі» (Вільня, 1928). Зборы Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Обложка литературного сборника поэтов и писателей Западной Беларуси «Рунь веснаходу» (Вильна, 1928). Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('Belarusian-language books', '1928 books'),
		'anon_country': 'BY',
	},
	{
		'fname': '035_chasops-golos-minuvshago-4_3f7fe393-3479-4718-91af-4443ad7b7a7b',
		'filename': 'Golos Minuvshego historical journal printed page (1912) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1912',
		'description_en': 'Printed page from the Russian historical and literary journal "Голосъ Минувшаго" ("Voice of the Past", 1912). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Старонка гісторыка-літаратурнага часопіса «Голос минувшего» (1912). Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Страница историко-литературного журнала «Голос минувшего» (1912). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Golos Minuvshego',),
		'anon_country': 'RU',
	},
	{
		'fname': '017_null-1-2-39_56dcb691-e6aa-43cd-9f4e-f2f955e660d0',
		'filename': 'Priroda i Lyudi Russian popular science magazine No. 12 cover (St. Petersburg, 1915) - National Historical Museum of Belarus.jpg',
		'author_wikitext': 'P. P. Soikin Publishing House',
		'date_wikitext': '1915',
		'description_en': 'Front cover of the Russian illustrated popular science magazine "Природа и Люди" ("Nature and People"), Issue No. 12 (Petrograd, P. P. Soikin, 1915). Collection of the National Historical Museum of the Republic of Belarus.',
		'description_be': 'Вокладка часопіса «Природа и люди» № 12 (Петраград, 1915). Зборы Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'description_ru': 'Обложка журнала «Природа и люди» № 12 (Петроград, 1915). Из собрания Национального исторического музея Республики Беларусь.',
		'categories': ('Nature and People',),
		'anon_country': 'RU',
	},
	{
		'fname': '018_zhurnal-priroda-i-liudi-1-1_388723dd-e430-41e4-a605-45217f8c236a',
		'filename': 'Priroda i Lyudi Russian popular science magazine No. 21 cover (Petrograd, 1915) - National Historical Museum of Belarus.jpg',
		'author_wikitext': 'P. P. Soikin Publishing House',
		'date_wikitext': '1915',
		'description_en': 'Front cover of the Russian illustrated popular science magazine "Природа и Люди" ("Nature and People"), Issue No. 21 (Petrograd, P. P. Soikin, 1915). Collection of the National Historical Museum of the Republic of Belarus.',
		'description_be': 'Вокладка часопіса «Природа и люди» № 21 (Петраград, 1915). Зборы Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'description_ru': 'Обложка журнала «Природа и люди» № 21 (Петроград, 1915). Из собрания Национального исторического музея Республики Беларусь.',
		'categories': ('Nature and People',),
		'anon_country': 'RU',
	},
	{
		'fname': '019_zhurnal-priroda-i-liudi-4_3be8a8db-e72c-4b8d-b9a4-60f6a05a2713',
		'filename': 'Priroda i Lyudi Russian popular science magazine No. 31 cover (Petrograd, 1915) - National Historical Museum of Belarus.jpg',
		'author_wikitext': 'P. P. Soikin Publishing House',
		'date_wikitext': '1915',
		'description_en': 'Front cover of the Russian illustrated popular science magazine "Природа и Люди" ("Nature and People"), Issue No. 31 (Petrograd, P. P. Soikin, 1915). Collection of the National Historical Museum of the Republic of Belarus.',
		'description_be': 'Вокладка часопіса «Природа и люди» № 31 (Петраград, 1915). Зборы Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'description_ru': 'Обложка журнала «Природа и люди» № 31 (Петроград, 1915). Из собрания Национального исторического музея Республики Беларусь.',
		'categories': ('Nature and People',),
		'anon_country': 'RU',
	},
	{
		'fname': '020_null-1-4-12_9a63e13c-d464-414b-91f1-d18d67a313b8',
		'filename': 'Priroda i Lyudi Russian popular science magazine No. 36 cover (Petrograd, 1915) - National Historical Museum of Belarus.jpg',
		'author_wikitext': 'P. P. Soikin Publishing House',
		'date_wikitext': '1915',
		'description_en': 'Front cover of the Russian illustrated popular science magazine "Природа и Люди" ("Nature and People"), Issue No. 36 (Petrograd, P. P. Soikin, 1915). Collection of the National Historical Museum of the Republic of Belarus.',
		'description_be': 'Вокладка часопіса «Природа и люди» № 36 (Петраград, 1915). Зборы Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'description_ru': 'Обложка журнала «Природа и люди» № 36 (Петроград, 1915). Из собрания Национального исторического музея Республики Беларусь.',
		'categories': ('Nature and People',),
		'anon_country': 'RU',
	},
	{
		'fname': '012_knga-4_3fe42996-e491-493f-b731-e0fd2e0c42ee',
		'filename': 'Wojciech Kossak - Przysiega Tadeusza Kosciuszki na Rynku Krakowskim historical album plate (1928) - Minsk Regional Museum.jpg',
		'author_wikitext': '{{Creator:Wojciech Kossak}}',
		'date_wikitext': '1928',
		'description_en': 'Printed monochrome plate after Polish historical painter Wojciech Kossak (1856-1942), titled "Przysięga Tadeusza Kościuszki na Rynku Krakowskim 24/III. 1794 r." ("Oath of Tadeusz Kosciuszko on the Krakow Main Square"), from a 1928 Polish historical reproduction album. Collection of the Minsk Regional Local Lore Museum.',
		'description_be': 'Рэпрадукцыя карціны Войцеха Косака (1856—1942) «Прысяга Тадэвуша Касцюшкі на Кракаўскім рынку 24 сакавіка 1794 г.» з гістарычнага альбома (1928). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Репродукция картины Войцеха Коссака (1856—1942) «Присяга Тадеуша Костюшко на Краковском рынке 24 марта 1794 г.» из исторического альбома (1928). Из собрания Минского областного краеведческого музея.',
		'categories': ('Wojciech Kossak', 'Kościuszko Uprising'),
		'author_override': 'Wojciech Kossak',
	},
	{
		'fname': '060_otkritka-torzhestvo-revoljucii-bratstvo-10-marta-1917g_f399ec43-ece1-4a93-8588-1b72a0639925',
		'filename': 'February Revolution 1917 postcard Torzhestvo Revolyutsii Bratstvo 10 March 1917 (1917) - Baranavichy Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1917',
		'description_en': 'Illustrated Russian February Revolution postcard titled "Торжество Революции! Братство! 10 марта 1917 г." showing soldiers beneath a red banner. Collection of the Baranavichy Local Lore Museum.',
		'description_be': 'Паштоўка Лютаўскай рэвалюцыі «Торжество Революции! Братство! 10 марта 1917 г.». Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Открытка Февральской революции «Торжество Революции! Братство! 10 марта 1917 г.». Из собрания Барановичского краеведческого музея.',
		'categories': ('February Revolution (Russia)', 'Russian Revolution of 1917', 'Postcards of Russia'),
		'anon_country': 'RU',
	},

	# --- 2. Unique Imperial Russian, Provisional Govt & RSFSR Banknotes & Bond (21) ---
	{
		'fname': '069_bilet-kreditnyi-gosudarstvennyi-tri-rublia-5_b277d8d1-2640-47ca-bb49-03e0e25f9991',
		'filename': 'Russian Empire 3 Rubles State Credit Note of 1905 pattern obverse (1914-1917) - Lyuban Museum.jpg',
		'author_wikitext': 'State Bank of the Russian Empire',
		'date_wikitext': '{{other date|between|1914|1917}}',
		'description_en': 'Imperial Russian 3 Rubles State Credit Note (1905 pattern, Shipov issue 1914-1917) obverse. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Дзяржаўны крэдытны білет Расійскай імперыі «Тры рублі» ўзору 1905 г. (1914—1917). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Государственный кредитный билет Российской империи «Три рубля» образца 1905 г. (1914—1917). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of the Russian Empire, 1905', 'Banknotes of the Russian Empire'),
		'exempt_tag': 'PD-RU-exempt',
		'exempt_type': 'banknotes',
	},
	{
		'fname': '065_bilet-kreditnyi-gosudarstvennyi-piat-rublei-1_69317cd7-af79-43ac-a750-84ff4c20da6d',
		'filename': 'Russian Empire 5 Rubles State Credit Note of 1909 pattern obverse (1914-1917) - Lyuban Museum.jpg',
		'author_wikitext': 'State Bank of the Russian Empire',
		'date_wikitext': '{{other date|between|1914|1917}}',
		'description_en': 'Imperial Russian 5 Rubles State Credit Note (1909 pattern, Shipov issue 1914-1917) obverse. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Дзяржаўны крэдытны білет Расійскай імперыі «Пяць рублёў» узору 1909 г., аверс (1914—1917). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Государственный кредитный билет Российской империи «Пять рублей» образца 1909 г., аверс (1914—1917). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of the Russian Empire, 1909', 'Banknotes of the Russian Empire'),
		'exempt_tag': 'PD-RU-exempt',
		'exempt_type': 'banknotes',
	},
	{
		'fname': '124_znak-denezhnyi-gosudarstvennyi-kreditnyi-bilet-5-piat-r_64f0590e-2bcc-4264-8984-9401253c0c2f',
		'filename': 'Russian Empire 5 Rubles State Credit Note of 1909 pattern reverse (1909) - Klichau Museum.jpg',
		'author_wikitext': 'State Bank of the Russian Empire',
		'date_wikitext': '1909',
		'description_en': 'Imperial Russian 5 Rubles State Credit Note (1909 pattern) reverse showing crowned double-headed eagle and imperial monogram. Collection of the Klichau Local Lore Museum.',
		'description_be': 'Дзяржаўны крэдытны білет Расійскай імперыі «Пяць рублёў» узору 1909 г., рэверс. Зборы Клічаўскага краязнаўчага музея.',
		'description_ru': 'Государственный кредитный билет Российской империи «Пять рублей» образца 1909 г., реверс. Из собрания Кличевского краеведческого музея.',
		'categories': ('Banknotes of the Russian Empire, 1909', 'Banknotes of the Russian Empire'),
		'exempt_tag': 'PD-RU-exempt',
		'exempt_type': 'banknotes',
	},
	{
		'fname': '121_banknot-10-rubleji_13e40968-c514-4bcc-886d-9ab424da6b55',
		'filename': 'Russian Empire 10 Rubles State Credit Note of 1909 pattern obverse (1909) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'State Bank of the Russian Empire',
		'date_wikitext': '1909',
		'description_en': 'Imperial Russian 10 Rubles State Credit Note (1909 pattern) obverse. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Дзяржаўны крэдытны білет Расійскай імперыі «Дзесяць рублёў» узору 1909 г. Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Государственный кредитный билет Российской империи «Десять рублей» образца 1909 г. Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Banknotes of the Russian Empire, 1909', 'Banknotes of the Russian Empire'),
		'exempt_tag': 'PD-RU-exempt',
		'exempt_type': 'banknotes',
	},
	{
		'fname': '090_bilet-kreditnyi-gosudarstvennyi-dvadtcat-piat-rublei-1_e7c721ad-5e98-46a2-9522-6ceb79578daa',
		'filename': 'Russian Empire 25 Rubles State Credit Note of 1909 pattern obverse (1910-1914) - Lyuban Museum.jpg',
		'author_wikitext': 'State Bank of the Russian Empire',
		'date_wikitext': '{{other date|between|1910|1914}}',
		'description_en': 'Imperial Russian 25 Rubles State Credit Note (1909 pattern, Konshin issue 1910-1914) obverse. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Дзяржаўны крэдытны білет Расійскай імперыі «Дваццаць пяць рублёў» узору 1909 г., аверс (1910—1914). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Государственный кредитный билет Российской империи «Двадцать пять рублей» образца 1909 г., аверс (1910—1914). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of the Russian Empire, 1909', 'Banknotes of the Russian Empire'),
		'exempt_tag': 'PD-RU-exempt',
		'exempt_type': 'banknotes',
	},
	{
		'fname': '080_bilet-kreditnyi-gosudarstvennyi-dvadtcat-piat-rublei-1-_b00f1f46-02f3-4894-a09d-4fa1b4fadc66',
		'filename': 'Russian Empire 25 Rubles State Credit Note of 1909 pattern reverse with Alexander III portrait (1917-1919) - Lyuban Museum.jpg',
		'author_wikitext': 'State Bank of the Russian Empire',
		'date_wikitext': '{{other date|between|1917|1919}}',
		'description_en': 'Imperial Russian 25 Rubles State Credit Note (1909 pattern) reverse featuring portrait of Emperor Alexander III. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Дзяржаўны крэдытны білет Расійскай імперыі «Дваццаць пяць рублёў» узору 1909 г. з партрэтам Аляксандра III, рэверс. Зборы Любанскага музея народнай славы.',
		'description_ru': 'Государственный кредитный билет Российской империи «Двадцать пять рублей» образца 1909 г. с портретом Александра III, реверс. Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of the Russian Empire, 1909', 'Banknotes of the Russian Empire'),
		'exempt_tag': 'PD-RU-exempt',
		'exempt_type': 'banknotes',
	},
	{
		'fname': '085_null-1-2-7_d3938115-07c9-42a9-9080-48485079d5dd',
		'filename': 'Russian Empire 100 Rubles State Credit Note of 1910 pattern obverse (1917) - Lyuban Museum.jpg',
		'author_wikitext': 'Rihards Zariņš (1869–1939); State Bank of the Russian Empire',
		'date_wikitext': '1917',
		'description_en': 'Imperial Russian 100 Rubles State Credit Note (1910 pattern, designed by Rihards Zarins, Shipov issue 1917) obverse. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Дзяржаўны крэдытны білет Расійскай імперыі «Сто рублёў» узору 1910 г. (1917). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Государственный кредитный билет Российской империи «Сто рублей» образца 1910 г. (1917). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of the Russian Empire, 1910', 'Banknotes of the Russian Empire'),
		'exempt_tag': 'PD-RU-exempt',
		'exempt_type': 'banknotes',
	},
	{
		'fname': '116_znak-denezhnyi-odna-kopeika_74a8a2b4-b5e1-453b-a440-3da0399f6afb',
		'filename': 'Russian Empire 1 Kopek wartime treasury currency note (1915) - Orsha Museum.jpg',
		'author_wikitext': 'Ministry of Finance of the Russian Empire',
		'date_wikitext': '1915',
		'description_en': 'World War I Russian Empire 1 Kopek paper treasury currency note issued in 1915 to replace copper coinage. Collection of the Museum Complex of History and Culture of Orsha Region.',
		'description_be': 'Грашовы знак Расійскай імперыі «Адна капейка» (1915). Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Денежный знак Российской империи «Одна копейка» (1915). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Banknotes of the Russian Empire, 1915', 'Banknotes of the Russian Empire'),
		'exempt_tag': 'PD-RU-exempt',
		'exempt_type': 'banknotes',
	},
	{
		'fname': '119_znak-denezhnyi-dve-kopeiki_0fa1b6b0-65c2-44f6-ab13-d0c75df14ba9',
		'filename': 'Russian Empire 2 Kopeks wartime treasury currency note (1915) - Orsha Museum.jpg',
		'author_wikitext': 'Ministry of Finance of the Russian Empire',
		'date_wikitext': '1915',
		'description_en': 'World War I Russian Empire 2 Kopeks paper treasury currency note ("Имеют хождение наравне с медной монетой", 1915). Collection of the Museum Complex of History and Culture of Orsha Region.',
		'description_be': 'Грашовы знак Расійскай імперыі «Дзве капейкі» (1915). Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Денежный знак Российской империи «Две копейки» (1915). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Banknotes of the Russian Empire, 1915', 'Banknotes of the Russian Empire'),
		'exempt_tag': 'PD-RU-exempt',
		'exempt_type': 'banknotes',
	},
	{
		'fname': '115_bilet-denezhnyi-50-kopeek_0f6e164b-4fe9-421b-ab63-d6b6bcbbbe75',
		'filename': 'Russian Empire 50 Kopeks wartime treasury currency note (1915) - Orsha Museum.jpg',
		'author_wikitext': 'Ministry of Finance of the Russian Empire',
		'date_wikitext': '1915',
		'description_en': 'World War I Russian Empire 50 Kopeks paper treasury currency note issued in 1915 to replace silver coinage. Collection of the Museum Complex of History and Culture of Orsha Region.',
		'description_be': 'Грашовы білет Расійскай імперыі «50 капеек» (1915). Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Денежный билет Российской империи «50 копеек» (1915). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Banknotes of the Russian Empire, 1915', 'Banknotes of the Russian Empire'),
		'exempt_tag': 'PD-RU-exempt',
		'exempt_type': 'banknotes',
	},
	{
		'fname': '082_null-1-3-6-1_96d7cb11-d961-4a25-a619-5cf386ed98f9',
		'filename': 'Russian Provisional Government 5 Rubles State Credit Note obverse series UA-071 (1917) - Lyuban Museum.jpg',
		'author_wikitext': 'State Bank of Russia (Provisional Government)',
		'date_wikitext': '1917',
		'description_en': 'Russian Provisional Government 5 Rubles State Credit Note (1917, series UA-071) obverse. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Дзяржаўны крэдытны білет Часовага ўрада «Пяць рублёў», серыя УА-071 (1917). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Государственный кредитный билет Временного правительства «Пять рублей», серия УА-071 (1917). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of Russia, 1917',),
		'exempt_tag': 'PD-RU-exempt',
		'exempt_type': 'banknotes',
	},
	{
		'fname': '125_pjat-rubleji_88baf95d-ab19-40b1-8c90-e4347201d8f1',
		'filename': 'Russian Provisional Government 5 Rubles State Credit Note reverse (1917) - Lyuban Museum.jpg',
		'author_wikitext': 'State Bank of Russia (Provisional Government)',
		'date_wikitext': '1917',
		'description_en': 'High-resolution reverse of a 1917 5 Rubles State Credit Note with uncrowned Russian double-headed eagle emblem. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Адваротны бок дзяржаўнага крэдытнага білета «Пяць рублёў» (1917). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Оборотная сторона государственного кредитного билета «Пять рублей» (1917). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of Russia, 1917',),
		'exempt_tag': 'PD-RU-exempt',
		'exempt_type': 'banknotes',
	},
	{
		'fname': '109_znak-kaznacheiskii-dvadtcat-rublei-3_83d920e1-4c5a-4bec-b836-b4657bca0afc',
		'filename': 'Russian Provisional Government 20 Rubles Kerenka treasury note (1917) - Lyuban Museum.jpg',
		'author_wikitext': 'Russian Provisional Government',
		'date_wikitext': '1917',
		'description_en': 'Russian Provisional Government 20 Rubles treasury note ("Керенка", 1917). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Казначэйскі знак Часовага ўрада «Дваццаць рублёў» («керанка», 1917). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Казначейский знак Временного правительства «Двадцать рублей» («керенка», 1917). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of Russia, 1917',),
		'exempt_tag': 'PD-RU-exempt',
		'exempt_type': 'banknotes',
	},
	{
		'fname': '114_znak-kaznacheiskii-sorok-rublei-2_490b3592-c1a8-4ce6-abba-88ec89534ead',
		'filename': 'Russian Provisional Government 40 Rubles Kerenka treasury note (1917) - Orsha Museum.jpg',
		'author_wikitext': 'Russian Provisional Government',
		'date_wikitext': '1917',
		'description_en': 'Russian Provisional Government 40 Rubles treasury note ("Керенка", 1917). Collection of the Museum Complex of History and Culture of Orsha Region.',
		'description_be': 'Казначэйскі знак Часовага ўрада «Сорак рублёў» («керанка», 1917). Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Казначейский знак Временного правительства «Сорок рублей» («керенка», 1917). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Banknotes of Russia, 1917',),
		'exempt_tag': 'PD-RU-exempt',
		'exempt_type': 'banknotes',
	},
	{
		'fname': '105_bilet-kreditnyi-gosudarstvennyi-dvesti-piatdesiat-ruble_6b0def55-181e-4d57-b568-e262a6ef68d2',
		'filename': 'Russian Provisional Government 250 Rubles State Credit Note obverse (1917) - Orsha Museum.jpg',
		'author_wikitext': 'State Bank of Russia (Provisional Government)',
		'date_wikitext': '1917',
		'description_en': 'Russian Provisional Government 250 Rubles State Credit Note obverse (1917, series AB-246). Collection of the Museum Complex of History and Culture of Orsha Region.',
		'description_be': 'Дзяржаўны крэдытны білет Часовага ўрада «Дзвесце пяцьдзясят рублёў», аверс (1917). Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Государственный кредитный билет Временного правительства «Двести пятьдесят рублей», аверс (1917). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Banknotes of Russia, 1917',),
		'exempt_tag': 'PD-RU-exempt',
		'exempt_type': 'banknotes',
	},
	{
		'fname': '123_znak-denezhnyi-gosudarstvennyi-kreditnyi-bilet-250-dvst_d5520f29-e45f-4808-a27b-230d38bb2289',
		'filename': 'Russian Provisional Government 250 Rubles State Credit Note reverse (1917) - Klichau Museum.jpg',
		'author_wikitext': 'State Bank of Russia (Provisional Government)',
		'date_wikitext': '1917',
		'description_en': 'Russian Provisional Government 250 Rubles State Credit Note reverse featuring the uncrowned double-headed eagle over a decorative geometric ornament (1917). Collection of the Klichau Local Lore Museum.',
		'description_be': 'Дзяржаўны крэдытны білет Часовага ўрада «Дзвесце пяцьдзясят рублёў», рэверс (1917). Зборы Клічаўскага краязнаўчага музея.',
		'description_ru': 'Государственный кредитный билет Временного правительства «Двести пятьдесят рублей», реверс (1917). Из собрания Кличевского краеведческого музея.',
		'categories': ('Banknotes of Russia, 1917',),
		'exempt_tag': 'PD-RU-exempt',
		'exempt_type': 'banknotes',
	},
	{
		'fname': '113_obligatciia-5-zaima-svobody-sto-rublei-naritcatelnykh_e2951e23-3159-478d-a292-d328e2b1330f',
		'filename': 'Russian Provisional Government 5 percent Freedom Loan 100 Rubles bond reverse (1917) - Orsha Museum.jpg',
		'author_wikitext': 'Russian Provisional Government',
		'date_wikitext': '1917',
		'description_en': 'Official reverse text of a 1917 Russian Provisional Government 5% Freedom Loan ("Заемъ Свободы 1917") 100 Rubles bond. Collection of the Museum Complex of History and Culture of Orsha Region.',
		'description_be': 'Аблігацыя 5% «Пазыкі Свабоды» Часовага ўрада на 100 рублёў (1917). Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Облигация 5% «Займа Свободы» Временного правительства на 100 рублей (1917). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Bonds of Russia', 'Russian Revolution of 1917'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '078_bilet-kreditnyi-gosudarstvennyi-piat-rublei-1_5e2fc5a7-8b59-42ce-820f-f2f914857da4',
		'filename': 'RSFSR 5 Rubles State Credit Note Pyatakovka obverse (1918) - Lyuban Museum.jpg',
		'author_wikitext': 'People\'s Bank of the RSFSR',
		'date_wikitext': '1918',
		'description_en': 'Early Soviet RSFSR 5 Rubles State Credit Note ("Пятаковка", 1918, signed by Georgy Pyatakov) obverse. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Дзяржаўны крэдытны білет РСФСР «Пяць рублёў» («пятакоўка», 1918). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Государственный кредитный билет РСФСР «Пять рублей» («пятаковка», 1918). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of Russia, 1918', 'Banknotes of the Russian Socialist Federative Soviet Republic'),
		'exempt_tag': 'PD-RU-exempt',
		'exempt_type': 'banknotes',
	},
	{
		'fname': '118_znak-raschetnyi-dvadtcat-piat-tysiach-rublei_3f9b5a68-05c1-4a03-8b74-f40cadc7183f',
		'filename': 'RSFSR 25000 Rubles settlement note obverse (1921) - Orsha Museum.jpg',
		'author_wikitext': 'People\'s Commissariat of Finance of the RSFSR',
		'date_wikitext': '1921',
		'description_en': 'RSFSR 25,000 Rubles hyperinflation settlement note ("Расчётный знак РСФСР двадцать пять тысяч рублей", 1921) obverse. Collection of the Museum Complex of History and Culture of Orsha Region.',
		'description_be': 'Разліковы знак РСФСР «Дваццаць пяць тысяч рублёў» (1921). Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Расчётный знак РСФСР «Двадцать пять тысяч рублей» (1921). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Banknotes of the Russian Socialist Federative Soviet Republic, 1921', 'Banknotes of the Russian Socialist Federative Soviet Republic'),
		'exempt_tag': 'PD-RU-exempt',
		'exempt_type': 'banknotes',
	},
	{
		'fname': '107_znak-denezhnyi-gosudarstvennyi-dvdtcat-piat-rublei-1-1_78d6b90c-b8fc-43d8-8ab3-3f976b319e89',
		'filename': 'RSFSR 25 Rubles State Currency Note obverse (1922) - Lyuban Museum.jpg',
		'author_wikitext': 'People\'s Commissariat of Finance of the RSFSR',
		'date_wikitext': '1922',
		'description_en': 'RSFSR 25 Rubles State Currency Note (1922 redenomination issue) obverse. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Дзяржаўны грашовы знак РСФСР «Дваццаць пяць рублёў» (1922). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Государственный денежный знак РСФСР «Двадцать пять рублей» (1922). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of the Russian Socialist Federative Soviet Republic, 1922', 'Banknotes of the Russian Socialist Federative Soviet Republic'),
		'exempt_tag': 'PD-RU-exempt',
		'exempt_type': 'banknotes',
	},
	{
		'fname': '089_znak-denezhnyi-gosudarstvennyi-piatsot-rublei_da3f4a0a-6079-414c-b2d6-cc7e0d4ad7ac',
		'filename': 'RSFSR 500 Rubles State Currency Note obverse (1923) - Lyuban Museum.jpg',
		'author_wikitext': 'People\'s Commissariat of Finance of the RSFSR',
		'date_wikitext': '1923',
		'description_en': '1923 500 Rubles State Currency Note ("Государственный денежный знак пятьсот рублей", 1923) obverse. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Дзяржаўны грашовы знак «Пяцьсот рублёў» (1923). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Государственный денежный знак «Пятьсот рублей» (1923). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of the Soviet Union, 1923', 'Banknotes of the Russian Socialist Federative Soviet Republic'),
		'exempt_tag': 'PD-RU-exempt',
		'exempt_type': 'banknotes',
	},

	# --- 3. Official 1944-1945 Red Army NKO USSR Citations & Combat Order (5) ---
	{
		'fname': '131_spravka-ob-obiavlenii-blagodarnosti_9cd8397b-ec42-43f6-be76-5f503af3f1c7',
		'filename': 'Red Army NKO USSR Supreme Commander citation certificate for liberation of Yelnya (11 October 1944) - Lyuban Museum.jpg',
		'author_wikitext': 'People\'s Commissariat of Defense of the USSR (NKO SSSR)',
		'date_wikitext': '1944-10-11',
		'description_en': 'Official World War II Red Army NKO USSR certificate issued on 11 October 1944 to Captain Mark Fedorovich Krepski recording the Supreme Commander-in-Chief commendation (Order of 31 August 1943) for the liberation of Yelnya. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Афіцыйная даведка НКА СССР аб абвяшчэнні падзякі капітану М. Ф. Крэпскаму за вызваленне Ельні (11 кастрычніка 1944). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Официальная справка НКО СССР об объявлении благодарности капитану М. Ф. Крепскому за освобождение Ельни (11 октября 1944). Из собрания Любанского музея народной славы.',
		'categories': ('Documents associated with World War II', 'Documents of the Soviet Union', 'Red Army'),
		'exempt_tag': 'PD-RU-exempt',
		'post_cutoff': True,
	},
	{
		'fname': '127_spravka-ob-obiavlenii-blagodarnosti-1-1_600c00d3-764f-4bf0-b754-73004bd84c8b',
		'filename': 'Red Army NKO USSR Supreme Commander citation certificate for breakthrough of Mannerheim Line and Vyborg (14 October 1944) - Lyuban Museum.jpg',
		'author_wikitext': 'People\'s Commissariat of Defense of the USSR (NKO SSSR)',
		'date_wikitext': '1944-10-14',
		'description_en': 'Official World War II Red Army NKO USSR certificate issued on 14 October 1944 to Captain Mark Fedorovich Krepski recording the Supreme Commander-in-Chief commendation (Order of 21 June 1944) for breaking through the Mannerheim Line and capturing Vyborg. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Афіцыйная даведка НКА СССР аб абвяшчэнні падзякі капітану М. Ф. Крэпскаму за прарыў лініі Манергейма і авалоданне Выбаргам (14 кастрычніка 1944). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Официальная справка НКО СССР об объявлении благодарности капитану М. Ф. Крепскому за прорыв линии Маннергейма и овладение Выборгом (14 октября 1944). Из собрания Любанского музея народной славы.',
		'categories': ('Documents associated with World War II', 'Documents of the Soviet Union', 'Red Army'),
		'exempt_tag': 'PD-RU-exempt',
		'post_cutoff': True,
	},
	{
		'fname': '130_null-1_c1f0054b-1586-4893-aae6-a3b288acc5bc',
		'filename': 'Red Army NKO USSR Supreme Commander citation certificate for Cluj and Szeged (17 October 1944) - Lyuban Museum.jpg',
		'author_wikitext': 'People\'s Commissariat of Defense of the USSR (NKO SSSR)',
		'date_wikitext': '1944-10-17',
		'description_en': 'Official World War II Red Army NKO USSR certificate issued on 17 October 1944 to Captain Mark Krepski recording the Supreme Commander-in-Chief commendation (Order of 11 October 1944) for the capture of Cluj and Szeged. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Афіцыйная даведка НКА СССР аб абвяшчэнні падзякі капітану М. Крэпскаму за баі за Клуж і Сегед (17 кастрычніка 1944). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Официальная справка НКО СССР об объявлении благодарности капитану М. Крепскому за бои за Клуж и Сегед (17 октября 1944). Из собрания Любанского музея народной славы.',
		'categories': ('Documents associated with World War II', 'Documents of the Soviet Union', 'Red Army'),
		'exempt_tag': 'PD-RU-exempt',
		'post_cutoff': True,
	},
	{
		'fname': '128_dakument-asabsti-spravka-ob-objavlenii-blagodarnosti-3_f5894b93-7fe3-4833-8003-a5d27c3817a2',
		'filename': 'Red Army NKO USSR Supreme Commander citation certificate for liberation of Smolensk and Roslavl (22 October 1944) - Lyuban Museum.jpg',
		'author_wikitext': 'People\'s Commissariat of Defense of the USSR (NKO SSSR)',
		'date_wikitext': '1944-10-22',
		'description_en': 'Official World War II Red Army NKO USSR certificate issued on 22 October 1944 to Captain Mark Fedorovich Krepski recording the Supreme Commander-in-Chief commendation (Order of 25 September 1943) for the liberation of Smolensk and Roslavl. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Афіцыйная даведка НКА СССР аб абвяшчэнні падзякі капітану М. Ф. Крэпскаму за вызваленне Смаленска і Рослаўля (22 кастрычніка 1944). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Официальная справка НКО СССР об объявлении благодарности капитану М. Ф. Крепскому за освобождение Смоленска и Рославля (22 октября 1944). Из собрания Любанского музея народной славы.',
		'categories': ('Documents associated with World War II', 'Documents of the Soviet Union', 'Red Army'),
		'exempt_tag': 'PD-RU-exempt',
		'post_cutoff': True,
	},
	{
		'fname': '129_boevoi-prikaz-komandira-1-15-aap-otdannyi-ustno-iuzhnee_2f053153-c4e5-41da-9363-7cb361e290df',
		'filename': 'Red Army Combat Order of Commander of 1-15 Artillery Regiment south of Novaya Petrovka (25 August 1945) - Lyuban Museum.jpg',
		'author_wikitext': 'Red Army (1/15 Artillery Regiment)',
		'date_wikitext': '1945-08-25',
		'description_en': 'Official World War II Red Army manuscript combat order ("Боевой приказ командира 1/15 аап") issued orally south of Novaya Petrovka on 25 August 1945 during the Soviet-Japanese War. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Баявы загад камандзіра 1/15 артылерыйскага палка Чырвонай Арміі (25 жніўня 1945). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Боевой приказ командира 1/15 артиллерийского полка Красной Армии, отданный южнее Новой Петровки (25 августа 1945). Из собрания Любанского музея народной славы.',
		'categories': ('Documents associated with World War II', 'Documents of the Soviet Union', 'Red Army'),
		'exempt_tag': 'PD-RU-exempt',
		'post_cutoff': True,
	},
]


def main() -> None:
	'''Dry-run verify or upload Batch 42 (45 Belarusian classics, press, banknotes, and WWII Red Army orders).'''
	dry_run = '--dry-run' in sys.argv
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		commons_site.login()

	receipts_path = Path('batch42_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists() and not dry_run:
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_keys = {r.get('fname') or r.get('slug') for r in receipts if r.get('status') in ('uploaded', 'duplicate_sha1')}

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
		raise RuntimeError(f'Invalid categories in Batch 42: {bad_cats}')

	base_dir = Path('downloads/batch42_press_books_bonistika_wwii')
	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for idx, spec in enumerate(ITEMS, start=1):
		key = spec['fname']
		fname = spec['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate filename in Batch 42: {fname}')
		seen_filenames.add(fname)

		if not dry_run and key in done_keys:
			print(f'[{idx}/{total}] Already done: {key}', flush=True)
			continue

		raw = json.loads((base_dir / f'{key}.json').read_text(encoding='utf-8'))
		if spec.get('author_override') and not raw.get('Authors'):
			raw = {**raw, 'Authors': [spec['author_override']]}
		rec = parse_exhibit_json(raw)
		local_img = base_dir / f'{key}.jpg'
		img_bytes = local_img.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()

		exempt_tag = spec.get('exempt_tag', '')
		decision = evaluate_rights(
			rec,
			visual_2d_verified=True,
			author_death_years=DEATH_YEARS,
			allow_anonymous_override=bool(spec.get('allow_anon', False)),
			is_belarus_official_exempt=bool(exempt_tag),
			official_exempt_tag=exempt_tag or 'PD-BY-exempt',
			official_exempt_type=spec.get('exempt_type', ''),
			allow_post_cutoff_exempt=bool(spec.get('post_cutoff', False)),
			anonymous_published_country=spec.get('anon_country', ''),
			current_year=2026,
		)
		if not decision.eligible:
			raise RuntimeError(f'Legal check failed for {key}: {decision.reason}')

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
			tag = decision.license_wikitext.replace('\n', ' + ')
			print(f'[{idx}/{total}] DRY-RUN OK: {fname} | {tag}', flush=True)
			continue

		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{idx}/{total}] SKIP dup SHA-1 {key}: {dups}', flush=True)
			receipts.append({'slug': rec.slug, 'fname': key, 'status': 'duplicate_sha1', 'existing': dups, 'sha1': sha1_hex})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			continue

		summary = f'Upload public domain 2D museum book/press/banknote/WWII order from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
		result = upload_to_commons(
			local_path=local_img,
			target_filename=fname,
			wikitext=wikitext,
			summary=summary,
		)
		if result['sha1'].lower() != sha1_hex.lower() or result['size'] != len(img_bytes):
			raise RuntimeError(f'Post-upload verification mismatch for {key}: {result}')

		receipts.append({
			'slug': rec.slug,
			'fname': key,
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
		print(f'BATCH 42 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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

	print(f'BATCH 42 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)
	if bad or redlinks:
		raise SystemExit(1)


if __name__ == '__main__':
	main()
