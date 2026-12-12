'''Upload curated, visually & legally verified Batch 27 (27 iconic 1906-1930 Belarusian literary first editions & press).

Preserves historic flat 2D covers, title pages, and prints of foundational Belarusian
literature and periodicals (1906-1930): Yanka Kupala, Yakub Kolas, Maksim Bahdanovich
(1913 & 1927 Vianok), Ciotka (Alaiza Pashkevich), Maksim Harecki, Vaclau Lastouski
(Kryvic), Aliaksandr Ulasau (Sacha), Adam Stankievic, Ludomir Michal Rogowski,
Somir Yukhnin's high-res Slutsk motorcar postcard (1600x1200), 1916 Ober Ost
Grodnoer Zeitung official gazette, and 1920s BSSR railway ration card.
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
	'Юхнін Самір Львовіч': 1941,
	'Рагоўскі Л.М. Л. М.': 1954,
	'Янка Купала': 1942,
	'Ластоўскі Вацлаў Юстынавіч': 1938,
	'Якуб Колас': 1956,
	'Якуб Колас (Міцкевіч Канстанцін Міхайлавіч)': 1956,
	'Уласаў Аляксандр/рэдактар-выдавец': 1941,
	'Станкевіч Адам Вікенцьевіч': 1949,
	'Цётка': 1916,
	'Цётка (.А. (Пашкевіч Алаіза)': 1916,
	'Гарэцкі М.І. Максім Іванавіч': 1938,
	'Багдановіч Максім Адамавіч': 1917,
	'Пэн Юдаль Мойшавіч': 1937,
}

ITEMS: list[dict[str, Any]] = [
	# --- Yehuda Pen 1932 URAA-safe Self-Portrait (1) ---
	{
		'slug': 'zhivopis-zavtrak-avtoportret',
		'filename': 'Yury Pen - Breakfast, Self-Portrait (1932) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Yury Pen}}',
		'date_wikitext': '1932',
		'use_artwork': True,
		'description_en': 'Yehuda (Yury) Pen (1854–1937), "Breakfast. Self-Portrait" (1932), depicting the artist eating boiled potatoes and black bread in his Vitebsk studio surrounded by his portraits. Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Юдаль (Юрый) Мойшавіч Пэн (1854–1937). «Сняданак. Аўтапартрэт» (1932). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Юдель (Юрий) Моисеевич Пэн (1854–1937). «Завтрак. Автопортрет» (1932). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Paintings by Yury Pen', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	# --- Slutsk historic postcard by Somir Yukhnin (1870-1941) ---
	{
		'slug': 'sluck-avtomobilnoe-dvizhenie',
		'filename': 'Somir Yukhnin - Slutsk Motorcar Traffic postcard (1920s) - Slutsk Museum.jpg',
		'author_wikitext': 'Somir Lvovich Yukhnin (1870–1941)',
		'date_wikitext': '{{other date|decade|1920}}',
		'description_en': 'Historic bilingual Russian–Polish photographic postcard "20. Slutsk. Motorcar Traffic / Słuck. Tor automobilowy" by Slutsk photographer Somir Lvovich Yukhnin (1870–1941), depicting early passenger buses and drivers in Slutsk. Collection of the Slutsk Local History Museum.',
		'description_be': 'Самір Львовіч Юхнін (1870–1941). Фотапаштоўка «Слуцк. Аўтамабільны рух» (1920-я гг.). Са збору Слуцкага краязнаўчага музея.',
		'description_ru': 'Сомир Львович Юхнин (1870–1941). Фотооткрытка «Слуцкъ. Автомобильное движеніе» (1920-е гг.). Из собрания Слуцкого краеведческого музея.',
		'categories': ('Sluck', '20th-century postcards of Belarus', '1920s photographs of Belarus'),
	},
	# --- Belarusian press, national hymn sheet, and official prints (8) ---
	{
		'slug': 'buklet-a-hto-tam-dze',
		'filename': 'Yanka Kupala and Ludomir Michal Rogowski - A chto tam idzie Nasha Niva sheet music cover (1910) - Maksim Bahdanovich Museum Hrodna.jpg',
		'author_wikitext': '{{Creator:Janka Kupala}} (lyrics); Ludomir Michał Rogowski (1881–1954, music)',
		'date_wikitext': '1910',
		'description_en': 'Front cover of the 1910 "Nasha Niva" edition No. 15 of the Belarusian patriotic song "A chto tam idzie?" (Who Goes There?), lyrics by Yanka Kupala (1882–1942) and music by Ludomir Michał Rogowski (1881–1954), printed in Wilno by M. Kuchta press. Collection of the Maksim Bahdanovich Museum in Hrodna.',
		'description_be': 'Вокладка выдання «Нашай Нівы» № 15 «А хто там ідзе?» (словы Янкі Купалы, музыка Л. М. Рагоўскага, Вільня, 1910). Са збору Музея Максіма Багдановіча ў Гродне.',
		'description_ru': 'Обложка издания «Нашей Нивы» № 15 «А хто там ідзе?» (слова Янки Купалы, музыка Л. М. Роговского, Вильна, 1910). Из собрания Музея Максима Богдановича в Гродно.',
		'categories': ('Yanka Kupala', 'Belarusian literature', 'Hrodna'),
	},
	{
		'slug': 'chasops-krivch-3',
		'filename': 'Kryvic Belarusian literary journal No. 1(7) edited by Vaclau Lastouski (Jan-Mar 1924) - Maksim Bahdanovich Museum Hrodna.jpg',
		'author_wikitext': 'Vacłaŭ Łastoŭski (1883–1938, editor)',
		'date_wikitext': '1924',
		'description_en': 'Front cover of the Belarusian literary, cultural, and public affairs monthly "Kryvič" No. 1 (7), January–March 1924, edited by Vacłaŭ Łastoŭski (1883–1938) in Kaunas. Collection of the Maksim Bahdanovich Museum in Hrodna.',
		'description_be': 'Вокладка беларускага часопіса «Крывіч» № 1 (7) за студзень–сакавік 1924 г. пад рэдакцыяй Вацлава Ластоўскага. Са збору Музея Максіма Багдановіча ў Гродне.',
		'description_ru': 'Обложка белорусского журнала «Крывіч» № 1 (7) за январь–март 1924 г. под редакцией Вацлава Ластовского. Из собрания Музея Максима Богдановича в Гродно.',
		'categories': ('Kryvič', 'Belarusian literature', 'Hrodna'),
	},
	{
		'slug': 'chasops-polimja-16',
		'filename': 'Polymia Belarusian literary journal No. 7 cover (1925) - Yakub Kolas Museum.jpg',
		'author_wikitext': 'Yakub Kolas (1882–1956) and editorial board',
		'date_wikitext': '1925',
		'description_en': 'Front cover of the Belarusian literary, political, economic, and historical journal "Połymia" No. 7 (Minsk, 1925). Collection of the Yakub Kolas State Literary-Memorial Museum.',
		'description_be': 'Вокладка часопіса «Полымя» № 7 (Менск, 1925). Са збору Дзяржаўнага літаратурна-мемарыяльнага музея Якуба Коласа.',
		'description_ru': 'Обложка журнала «Полымя» № 7 (Минск, 1925). Из собрания Государственного литературно-мемориального музея Якуба Коласа.',
		'categories': ('Połymia', 'Yakub Kolas', 'Belarusian literature'),
	},
	{
		'slug': 'chasops-saha',
		'filename': 'Sacha first Belarusian agricultural monthly edited by Aliaksandr Ulasau (September 1913) - Maksim Bahdanovich Museum Hrodna.jpg',
		'author_wikitext': 'Aliaksandr Ułasaŭ (1874–1941, editor-publisher)',
		'date_wikitext': '1913-09',
		'description_en': 'Issue No. 16 of "Sacha" (September 1913, Wilno), the first Belarusian-language agricultural monthly magazine edited and published by Aliaksandr Ułasaŭ (1874–1941). Collection of the Maksim Bahdanovich Museum in Hrodna.',
		'description_be': 'Першы беларускі сельскагаспадарчы месячнік «Саха» № 16 (Вільня, верасень 1913 г., рэдактар-выдавец Аляксандр Уласаў). Са збору Музея Максіма Багдановіча ў Гродне.',
		'description_ru': 'Первый белорусский сельскохозяйственный ежемесячник «Саха» № 16 (Вильна, сентябрь 1913 г., редактор-издатель Александр Власов). Из собрания Музея Максима Богдановича в Гродно.',
		'categories': ('Belarusian literature', 'Hrodna'),
	},
	{
		'slug': 'brashura-vtat-vjalk--belarusi',
		'filename': 'Adam Stankievic - Vitaut Vialiki i Bielarusy 500th anniversary booklet cover (Wilno, 1930) - Yakub Kolas Museum.jpg',
		'author_wikitext': 'Adam Stankievič (1892–1949)',
		'date_wikitext': '1930',
		'description_en': 'Front cover of Adam Stankievič\'s historical booklet "Vitaŭt Vialiki i Biełarusy" (Vytautas the Great and Belarusians), published by the Belarusian National Committee in Wilno in 1930 for the 500th anniversary of Grand Duke Vytautas. Collection of the Yakub Kolas State Literary-Memorial Museum.',
		'description_be': 'Адам Станкевіч (1892–1949). Вокладка брашуры «Вітаўт Вялікі і Беларусы» (Вільня, 1930). Са збору Дзяржаўнага літаратурна-мемарыяльнага музея Якуба Коласа.',
		'description_ru': 'Адам Станкевич (1892–1949). Обложка брошюры «Витовт Великий и белорусы» (Вильна, 1930). Из собрания Государственного литературно-мемориального музея Якуба Коласа.',
		'categories': ('Adam Stankievič', 'Belarusian-language books'),
	},
	{
		'slug': 'brashura-pastanovi-plenuma-babrujiskaga-akrugkoma-kpbb--asobnija-pastanovi-ak-kpbb',
		'filename': 'Official resolutions of the Babruysk Okrug Committee Plenum (1929) - Hudzievichy Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1929',
		'official_exempt': True,
		'description_en': '1929 Belarusian-language printed official resolutions of the Babruysk Okrug Committee Plenum (15–17 August 1929). Collection of the Hudzievichy State Literary and Local History Museum.',
		'description_be': '«Пастановы Пленума Бабруйскага Акругкома КП(б)Б ад 15–17 жніўня 1929 г.» (Бабруйск, 1929). Са збору Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': '«Постановления Пленума Бобруйского окружкома КП(б)Б от 15–17 августа 1929 г.» (Бобруйск, 1929). Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('Belarusian-language books', 'Babrujsk', 'Hudzievičy'),
	},
	{
		'slug': 'gazeta-amtliche-eilage-der-grodnoer-zeitung-3',
		'filename': 'Amtliche Beilage der Grodnoer Zeitung No. 4 German administration ordinances (18 October 1916) - Hrodna Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1916-10-18',
		'official_exempt': True,
		'description_en': 'Official World War I administrative gazette "Amtliche Beilage der Grodnoer Zeitung. Verordnungen der Deutschen Verwaltung Grodno", No. 4, 18 October 1916. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Афіцыйны дадатак «Amtliche Beilage der Grodnoer Zeitung» № 4 з пастановамі нямецкай адміністрацыі Гродна (18 кастрычніка 1916 г.). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Официальное приложение «Amtliche Beilage der Grodnoer Zeitung» № 4 с постановлениями немецкой администрации Гродно (18 октября 1916 г.). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', '1916 in Belarus', 'Hrodna'),
	},
	{
		'slug': 'kartochka-zheleznodorozhnaja-trudovaja-hlebnaja-dlja-rabochego-ili-sluzhazchego',
		'filename': 'BSSR Soviet railway worker bread ration card (1920s) - Mogilev Regional Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|decade|1920}}',
		'official_exempt': True,
		'description_en': '1920s official Soviet railway worker\'s labor bread ration card with detachable daily coupons ("Zheleznodorozhnaya trudovaya khlebnaya kartochka"). Collection of the Mogilev Regional Museum of Local Lore named after E. R. Romanov.',
		'description_be': 'Чыгуначная працоўная хлебная картка для рабочага або служачага (1920-я гг.). Са збору Магілёўскага абласнога краязнаўчага музея імя Е. Р. Раманава.',
		'description_ru': 'Железнодорожная трудовая хлебная карточка для рабочего или служащего (1920-е гг.). Из собрания Могилёвского областного краеведческого музея имени Е. Р. Романова.',
		'categories': ('Documents of Belarus', 'Mogilev'),
	},
	# --- Iconic first-edition covers of Belarusian literary classics (18) ---
	{
		'slug': 'knga-vjanok-13',
		'filename': 'Maksim Bahdanovich - Vianok first edition front cover (Wilno, 1913) - Minsk Regional Museum.jpg',
		'author_wikitext': '{{Creator:Maksim Bahdanovič}}',
		'date_wikitext': '1913',
		'description_en': 'Front cover of the legendary 1913 first edition of Maksim Bahdanovich\'s poetry collection "Vianok" (Wreath), printed in Wilno at M. Kuchta\'s printing house. Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Максім Багдановіч (1891–1917). Вокладка першага прыжыццёвага выдання зборніка вершаў «Вянок» (Вільня, 1913). Са збору Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Максим Богданович (1891–1917). Обложка первого прижизненного издания сборника стихов «Вянок» (Вильна, 1913). Из собрания Минского областного краеведческого музея.',
		'categories': ('Maksim Bahdanovich', 'Belarusian-language books', 'Maladziečna'),
	},
	{
		'slug': 'knga-vjanok-8',
		'filename': 'Maksim Bahdanovich - Vianok second edition cover designed by Jazep Horyd (Wilno, 1927) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': '{{Creator:Maksim Bahdanovič}} (text); Jazep Horyd (1896–1939, cover design)',
		'date_wikitext': '1927',
		'description_en': 'Front cover of the 1927 Wilno second edition of Maksim Bahdanovich\'s "Vianok" (published by B. Kleckin) featuring the iconic cornflower wreath design by Belarusian graphic artist Jazep Horyd (1896–1939). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Максім Багдановіч. Вокладка другога віленскага выдання зборніка «Вянок» (выдавецтва Б. Клецкіна, 1927, мастак вокладкі Язэп Горыд, 1896–1939). Са збору Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Максим Богданович. Обложка второго виленского издания сборника «Вянок» (издательство Б. Клецкина, 1927, художник Язеп Горид, 1896–1939). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Maksim Bahdanovich', 'Maksim Bahdanovich Museum, Minsk', 'Belarusian-language books'),
	},
	{
		'slug': 'knga-huslar-6',
		'filename': 'Yanka Kupala - Huslar first edition Lacinka cover (Saint Petersburg, 1910) - Yanka Kupala Museum.jpg',
		'author_wikitext': '{{Creator:Janka Kupala}}',
		'date_wikitext': '1910',
		'description_en': 'Front cover of the 1910 first edition of Yanka Kupala\'s poetry collection "Huślar" (Gusli Player), published in Belarusian Latin script (Łacinka) in Saint Petersburg by A. Hrynievič. Collection of the Yanka Kupala State Literary Museum.',
		'description_be': 'Янка Купала. Вокладка першага выдання зборніка вершаў «Huślar» (Пецярбург, выдавецтва А. Грыневіча, 1910). Са збору Дзяржаўнага літаратурнага музея Янкі Купалы.',
		'description_ru': 'Янка Купала. Обложка первого издания сборника стихов «Huślar» (Петербург, издательство А. Гриневича, 1910). Из собрания Государственного литературного музея Янки Купалы.',
		'categories': ('Yanka Kupala', 'Belarusian-language books'),
	},
	{
		'slug': 'knga-son-na-kurgane-4',
		'filename': 'Yanka Kupala - Son na kurhanie first edition cover (Saint Petersburg, 1912-1913) - Yanka Kupala Museum.jpg',
		'author_wikitext': '{{Creator:Janka Kupala}}',
		'date_wikitext': '1913',
		'description_en': 'Front cover of the first book edition of Yanka Kupala\'s dramatic poem "Son na kurhanie" (Dream on a Barrow), published in Saint Petersburg by "Zahlanie sonca i ŭ naša vakonca" (1912/1913). Collection of the Yanka Kupala State Literary Museum.',
		'description_be': 'Янка Купала. Вокладка першага выдання драматычнай паэмы «Сон на кургане» (Пецярбург, 1912/1913). Са збору Дзяржаўнага літаратурнага музея Янкі Купалы.',
		'description_ru': 'Янка Купала. Обложка первого издания драматической поэмы «Сон на кургане» (Петербург, 1912/1913). Из собрания Государственного литературного музея Янки Купалы.',
		'categories': ('Yanka Kupala', 'Belarusian-language books'),
	},
	{
		'slug': 'knga-palnka-19',
		'filename': 'Yanka Kupala - Paulinka first edition title page (Saint Petersburg, 1913) - Yanka Kupala Museum.jpg',
		'author_wikitext': '{{Creator:Janka Kupala}}',
		'date_wikitext': '1913',
		'description_en': 'Title page of the 1913 first edition of Yanka Kupala\'s famous Belarusian comedy "Paŭlinka" (Saint Petersburg, "Zahlanie sonca i ŭ naša vakonca"). Collection of the Yanka Kupala State Literary Museum.',
		'description_be': 'Янка Купала. Тытульны аркуш першага выдання камедыі «Паўлінка» (Пецярбург, 1913). Са збору Дзяржаўнага літаратурнага музея Янкі Купалы.',
		'description_ru': 'Янка Купала. Титульный лист первого издания комедии «Павлинка» (Петербург, 1913). Из собрания Государственного литературного музея Янки Купалы.',
		'categories': ('Yanka Kupala', 'Belarusian-language books'),
	},
	{
		'slug': 'knga-shljaham-zhiccja-7',
		'filename': 'Yanka Kupala - Slacham zyccia first edition cover (Saint Petersburg, 1913) - Yanka Kupala Museum.jpg',
		'author_wikitext': '{{Creator:Janka Kupala}}',
		'date_wikitext': '1913',
		'description_en': 'Front cover of the 1913 first edition of Yanka Kupala\'s poetry collection "Šlacham žyćcia" (Along the Path of Life, Saint Petersburg). Collection of the Yanka Kupala State Literary Museum.',
		'description_be': 'Янка Купала. Вокладка першага выдання зборніка вершаў «Шляхам жыцьця» (Пецярбург, 1913). Са збору Дзяржаўнага літаратурнага музея Янкі Купалы.',
		'description_ru': 'Янка Купала. Обложка первого издания сборника стихов «Шляхам жыцьця» (Петербург, 1913). Из собрания Государственного литературного музея Янки Купалы.',
		'categories': ('Yanka Kupala', 'Belarusian-language books'),
	},
	{
		'slug': 'knga-raskdanae-gnjazdo-11',
		'filename': 'Yanka Kupala - Raskidanaje hniazdo first edition cover (Wilno, 1919) - Minsk Regional Museum.jpg',
		'author_wikitext': '{{Creator:Janka Kupala}}',
		'date_wikitext': '1919',
		'description_en': 'Front cover of the 1919 first book edition of Yanka Kupala\'s five-act drama "Raskidanaje hniazdo" (The Scattered Nest), published in Wilno. Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Янка Купала. Вокладка першага асобнага выдання драмы «Раскіданае гняздо» (Вільня, 1919). Са збору Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Янка Купала. Обложка первого отдельного издания драмы «Разорённое гнездо» (Вильна, 1919). Из собрания Минского областного краеведческого музея.',
		'categories': ('Yanka Kupala', 'Belarusian-language books', 'Maladziečna'),
	},
	{
		'slug': 'knga-spadchina-2',
		'filename': 'Yanka Kupala - Spadchyna first edition cover (Minsk, 1922) - Yanka Kupala Museum.jpg',
		'author_wikitext': '{{Creator:Janka Kupala}}',
		'date_wikitext': '1922',
		'description_en': 'Front cover of the 1922 first edition of Yanka Kupala\'s landmark poetry collection "Spadčyna" (Heritage), published in Minsk by the Belarusian Cooperative Publishing Society "Adradžeńnie". Collection of the Yanka Kupala State Literary Museum.',
		'description_be': 'Янка Купала. Вокладка першага выдання зборніка «Спадчына» (Менск, «Адраджэньне», 1922). Са збору Дзяржаўнага літаратурнага музея Янкі Купалы.',
		'description_ru': 'Янка Купала. Обложка первого издания сборника «Спадчына» (Минск, «Адраджэньне», 1922). Из собрания Государственного литературного музея Янки Купалы.',
		'categories': ('Yanka Kupala', 'Belarusian-language books'),
	},
	{
		'slug': 'kniga-pershae-chytanne-dlia-dzetak-belarusau',
		'filename': 'Ciotka Alaiza Pashkevich - Piersaje cytannie dla dzietak bielarusau first edition cover (Saint Petersburg, 1906) - Uzda Museum.jpg',
		'author_wikitext': 'Ciotka (Ałaiza Paškievič, 1876–1916)',
		'date_wikitext': '1906',
		'description_en': 'Front cover of the historic 1906 first Belarusian elementary school reader "Pieršaje čytańnie dla dzietak biełarusaŭ" written by Ciotka (Ałaiza Paškievič, 1876–1916) and published in Saint Petersburg by "Zahlanie sonca i ŭ naša vakonca". Collection of the Uzda District Museum of Local Lore.',
		'description_be': 'Цётка (Алаіза Пашкевіч, 1876–1916). Вокладка першага беларускага падручніка «Першае чытанне для дзетак беларусаў» (Пецярбург, 1906). Са збору Уздзенскага раённага гісторыка-краязнаўчага музея.',
		'description_ru': 'Тётка (Алоиза Пашкевич, 1876–1916). Обложка первого белорусского букваря «Першае чытанне для дзетак беларусаў» (Петербург, 1906). Из собрания Узденского районного историко-краеведческого музея.',
		'categories': ('Belarusian-language books', 'Belarusian literature', 'Uzda'),
	},
	{
		'slug': 'knga-skrypka-ielaruskaja',
		'filename': 'Ciotka Alaiza Pashkevich - Skrypka Bielaruskaja cover (Wilno, 1918) - Hudzievichy Museum.jpg',
		'author_wikitext': 'Ciotka (Ałaiza Paškievič, 1876–1916)',
		'date_wikitext': '1918',
		'description_en': 'Front cover of the 1918 Wilno Belarusian Latin-script edition of "Skrypka Biełaruskaja" (The Belarusian Violin) by Ciotka (Ałaiza Paškievič, 1876–1916), published by Vacłaŭ Łastoŭski. Collection of the Hudzievichy State Literary and Local History Museum.',
		'description_be': 'Цётка (Алаіза Пашкевіч). Вокладка зборніка «Skrypka Biełaruskaja» (Вільня, 1918). Са збору Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Тётка (Алоиза Пашкевич). Обложка сборника «Skrypka Biełaruskaja» (Вильна, 1918). Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('Belarusian-language books', 'Belarusian literature', 'Hudzievičy'),
	},
	{
		'slug': 'knga-atrak',
		'filename': 'Yakub Kolas - Batrak and Jak Jurka zahabacieu Lacinka first edition cover (Saint Petersburg, 1913) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Yakub Kolas (1882–1956)',
		'date_wikitext': '1913',
		'description_en': 'Front cover of the 1913 Saint Petersburg Belarusian Latin-script edition of Yakub Kolas\'s stories "Batrak. Jak Jurka zahabacieŭ". Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Якуб Колас. Вокладка выдання «Batrak. Jak Jurka zahabacieŭ» лацінкай (Пецярбург, 1913). Са збору Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Якуб Колас. Обложка издания «Batrak. Jak Jurka zahabacieŭ» латиницей (Петербург, 1913). Из собрания Минского областного краеведческого музея.',
		'categories': ('Yakub Kolas', 'Belarusian-language books', 'Maladziečna'),
	},
	{
		'slug': 'knga-apavedannja-3',
		'filename': 'Yakub Kolas Taras Husca - Apaviadannia first edition cover (Wilno, 1912) - Hudzievichy Museum.jpg',
		'author_wikitext': 'Yakub Kolas (1882–1956)',
		'date_wikitext': '1912',
		'description_en': 'Front cover of the 1912 first collection of prose stories "Apaviadańnia" by Yakub Kolas (under his pseudonym Taras Hušča), published in Wilno. Collection of the Hudzievichy State Literary and Local History Museum.',
		'description_be': 'Якуб Колас (Тарас Гушча). Вокладка першага зборніка прозы «Апавяданьня» (Вільня, 1912). Са збору Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Якуб Колас (Тарас Гуща). Обложка первого сборника прозы «Апавяданьня» (Вильна, 1912). Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('Yakub Kolas', 'Belarusian-language books', 'Hudzievičy'),
	},
	{
		'slug': 'knga-nemano-dar',
		'filename': 'Yakub Kolas Taras Husca - Niomanau dar first edition cover (Saint Petersburg, 1913) - Hudzievichy Museum.jpg',
		'author_wikitext': 'Yakub Kolas (1882–1956)',
		'date_wikitext': '1913',
		'description_en': 'Front cover of the 1913 Saint Petersburg first edition of Yakub Kolas\'s (Taras Hušča\'s) "Niomanaŭ dar" (Gift of the Neman). Collection of the Hudzievichy State Literary and Local History Museum.',
		'description_be': 'Якуб Колас (Тарас Гушча). Вокладка першага выдання «Нёманаў дар» (Пецярбург, 1913). Са збору Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Якуб Колас (Тарас Гуща). Обложка первого издания «Нёманаў дар» (Петербург, 1913). Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('Yakub Kolas', 'Belarusian-language books', 'Hudzievičy'),
	},
	{
		'slug': 'knga-u-paleskaji-glushi',
		'filename': 'Yakub Kolas - U paleskaj hlusy first edition cover (Wilno, 1923) - Hudzievichy Museum.jpg',
		'author_wikitext': 'Yakub Kolas (1882–1956)',
		'date_wikitext': '1923',
		'description_en': 'Front cover of the 1923 Wilno first edition of Yakub Kolas\'s novel "U paleskaj hłušy" (In the Polesian Backwoods), published by B. Kleckin. Collection of the Hudzievichy State Literary and Local History Museum.',
		'description_be': 'Якуб Колас. Вокладка першага выдання аповесці «У палескай глушы» (Вільня, выдавецтва Б. Клецкіна, 1923). Са збору Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Якуб Колас. Обложка первого издания повести «У палескай глушы» (Вильна, издательство Б. Клецкина, 1923). Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('Yakub Kolas', 'Belarusian-language books', 'Hudzievičy'),
	},
	{
		'slug': 'knga-novaja-zjamlja-4',
		'filename': 'Yakub Kolas - Novaja ziamla first edition cover designed by Paviel Hutkouski (Minsk, 1923) - Yakub Kolas Museum.jpg',
		'author_wikitext': 'Yakub Kolas (1882–1956, text); Pavieł Hutkoŭski (1893–1962, cover design)',
		'date_wikitext': '1923',
		'description_en': 'Front cover of the landmark 1923 first edition of Yakub Kolas\'s national epic poem "Novaja ziamla" (The New Land, Minsk, "Savieckaja Biełaruś"), with cover lettering and ornament by Belarusian graphic artist Pavieł Hutkoŭski (1893–1962). Collection of the Yakub Kolas State Literary-Memorial Museum.',
		'description_be': 'Якуб Колас. Вокладка першага выдання паэмы «Новая зямля» (Менск, 1923, мастак вокладкі Павел Гуткоўскі, 1893–1962). Са збору Дзяржаўнага літаратурна-мемарыяльнага музея Якуба Коласа.',
		'description_ru': 'Якуб Колас. Обложка первого издания поэмы «Новая зямля» (Минск, 1923, художник Павел Гутковский, 1893–1962). Из собрания Государственного литературно-мемориального музея Якуба Коласа.',
		'categories': ('Yakub Kolas', 'Belarusian-language books'),
	},
	{
		'slug': 'knga-zbor-tvora-t1-4',
		'filename': 'Yakub Kolas - Collected Works Vol. 1 Issue 2 cover (Minsk, 1928) - Yakub Kolas Museum.jpg',
		'author_wikitext': 'Yakub Kolas (1882–1956)',
		'date_wikitext': '1928',
		'description_en': 'Front cover of Yakub Kolas\'s Collected Works, Volume I, Issue 2 (Minsk, Belarusian State Publishing House, 1928). Collection of the Yakub Kolas State Literary-Memorial Museum.',
		'description_be': 'Якуб Колас. Вокладка «Збору твораў», том I, выпуск другі (Менск, Беларускае дзяржаўнае выдавецтва, 1928). Са збору Дзяржаўнага літаратурна-мемарыяльнага музея Якуба Коласа.',
		'description_ru': 'Якуб Колас. Обложка «Собрания сочинений», том I, выпуск второй (Минск, Белорусское государственное издательство, 1928). Из собрания Государственного литературно-мемориального музея Якуба Коласа.',
		'categories': ('Yakub Kolas', 'Belarusian-language books'),
	},
	{
		'slug': 'knga-run-3',
		'filename': 'Maksim Harecki - Run first edition title page (Wilno, 1914) - Maksim Bahdanovich Museum Hrodna.jpg',
		'author_wikitext': 'Maksim Harecki (1893–1938)',
		'date_wikitext': '1914',
		'description_en': 'Title page of the 1914 first book edition of Maksim Harecki\'s collection "Ruń" (Young Shoots), published in Wilno by the Belarusian Publishing Society (M. Kuchta press). Collection of the Maksim Bahdanovich Museum in Hrodna.',
		'description_be': 'Максім Гарэцкі (1893–1938). Тытульны аркуш першага зборніка «Рунь» (Вільня, 1914). Са збору Музея Максіма Багдановіча ў Гродне.',
		'description_ru': 'Максим Горецкий (1893–1938). Титульный лист первого сборника «Рунь» (Вильна, 1914). Из собрания Музея Максима Богдановича в Гродно.',
		'categories': ('Maksim Harecki', 'Belarusian-language books', 'Hrodna'),
	},
	{
		'slug': 'knga-doktar-francshak-skarina---pershi-drukar-belarusk-1525---1925',
		'filename': 'Adam Stankievic - Doctor Francysk Skaryna First Belarusian Printer 1525-1925 cover (Wilno, 1925) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Adam Stankievič (1892–1949)',
		'date_wikitext': '1925',
		'description_en': 'Front cover of Adam Stankievič\'s 400th-anniversary monograph "Doktar Francišak Skaryna — pieršy drukar biełaruski (1525–1925)", published by the Belarusian Scientific Society in Wilno (1925) framed by a reproduction of Skaryna\'s 16th-century Renaissance woodcut border. Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Адам Станкевіч (1892–1949). Вокладка кнігі «Доктар Францішак Скарына — першы друкар беларускі (1525–1925)» (Вільня, 1925). Са збору Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Адам Станкевич (1892–1949). Обложка книги «Доктор Франциск Скорина — первый белорусский печатник (1525–1925)» (Вильна, 1925). Из собрания Минского областного краеведческого музея.',
		'categories': ('Adam Stankievič', 'Francysk Skaryna', 'Belarusian-language books', 'Maladziečna'),
	},
	{
		'slug': 'knga-francis-ahusewich',
		'filename': 'Adam Stankievic - Francis Bahusevic 30th anniversary monograph cover (Wilno, 1930) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Adam Stankievič (1892–1949)',
		'date_wikitext': '1930',
		'description_en': 'Front cover of Adam Stankievič\'s Belarusian Latin-script monograph "Franciš Bahuševič. Jaho žyćcio i tvorčaść" (Wilno, Belarusian Institute of Economy and Culture, 1930) marking the 30th anniversary of the poet\'s death. Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Адам Станкевіч (1892–1949). Вокладка кнігі «Franciš Bahuševič. Jaho žyćcio i tvorčaść» (Вільня, 1930). Са збору Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Адам Станкевич (1892–1949). Обложка книги «Franciš Bahuševič. Jaho žyćcio i tvorčaść» (Вильна, 1930). Из собрания Минского областного краеведческого музея.',
		'categories': ('Adam Stankievič', 'Francišak Bahuševič', 'Belarusian-language books', 'Maladziečna'),
	},
]


def main() -> None:
	'''Upload all 28 curated Batch 27 Belarusian literary & press gems and audit.'''
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	base_dir = Path('downloads/batch27_belarus_press')
	receipts_path = Path('batch27_receipts.json')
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
			is_belarus_official_exempt=bool(spec.get('official_exempt', False)),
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
			use_artwork_template=spec.get('use_artwork', False),
		)

		summary = f'Upload public domain Belarusian literary/historical print from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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

	print(f'BATCH 27 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
