'''Upload curated, visually & legally verified Batch 23 (36 photographs by Salavei, Dashkievich, Jodkowski).

Includes 30 extraordinary World War I Eastern Front photographs by Belarusian photographer
Roman Salavei (1887-1943, 85th Vyborg Infantry Regiment, Lake Naroch / Pastavy / Mikulishki
sector, 1914-1918), 5 artistic photographs by Belarusian pioneer photographer Leu Dashkievich
(1882-1957, 1912-1929), and 1 historic 1926 view of Hrodna New Castle by Jozef Jodkowski
(1890-1950).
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
	'Ядкоўскі Юзаф': 1950,
	'Дашкевіч Леў Урбанавіч': 1957,
	'Салавей Раман Якаўлевіч': 1943,
}

ITEMS: list[dict[str, Any]] = [
	# --- Jozef Jodkowski (1) ---
	{
		'slug': 'fotazdimak-novi-zamak-u-grodne',
		'filename': 'Jozef Jodkowski - New Castle in Hrodna from across the Neman (1926) - Hrodna Museum.jpg',
		'author_wikitext': 'Józef Jodkowski (1890–1950)',
		'date_wikitext': '1926',
		'description_en': 'Photograph of the New Castle in Hrodna and landslide on the Neman River bank taken by historian and museum founder Józef Jodkowski (1890–1950) in 1926. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Юзаф Ядкоўскі (1890–1950). Фотаздымак «Новы замак у Гродне» (1926). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Юзеф Ядковский (1890–1950). Фотография «Новый замок в Гродно» (1926). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Józef Jodkowski', 'Hrodna New Castle', '1920s photographs of Belarus'),
	},
	# --- Leu Dashkievich (5) ---
	{
		'slug': 'fatagrafja-216',
		'filename': 'Leu Dashkievich - Portrait of wife Zinaida Anufriyevna (1912-1913) - National Historical Museum of Belarus.jpg',
		'author_wikitext': 'Leŭ Daškievič (1882–1957)',
		'date_wikitext': '{{other date|between|1912|1913}}',
		'description_en': 'Pictorialist portrait of Zinaida Anufriyevna by pioneer Belarusian photographer Leŭ Daškievič (1882–1957), 1912–1913. Collection of the National Historical Museum of the Republic of Belarus.',
		'description_be': 'Леў Урбанавіч Дашкевіч (1882–1957). Партрэт жонкі Зінаіды Ануфрыеўны (1912–1913). Са збору Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'description_ru': 'Лев Урбанович Дашкевич (1882–1957). Портрет жены Зинаиды Ануфриевны (1912–1913). Из собрания Национального исторического музея Республики Беларусь.',
		'categories': ('Leŭ Daškievič', 'Photographs of Belarus'),
	},
	{
		'slug': 'fatagrafja-644',
		'filename': 'Leu Dashkievich - In Lewandowski artisanal nickel-plating workshop (1920-1929) - National Historical Museum of Belarus.jpg',
		'author_wikitext': 'Leŭ Daškievič (1882–1957)',
		'date_wikitext': '{{other date|between|1920|1929}}',
		'description_en': 'Documentary photograph "In the Artisanal Nickel-Plating Workshop of Lewandowski" by Belarusian photographer Leŭ Daškievič (1882–1957), 1920s. Collection of the National Historical Museum of the Republic of Belarus.',
		'description_be': 'Леў Урбанавіч Дашкевіч (1882–1957). «У кустарнай нікеліровачнай майстэрні Левандоўскага» (1920-я гг.). Са збору Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'description_ru': 'Лев Урбанович Дашкевич (1882–1957). «В кустарной никелировочной мастерской Левандовского» (1920-е гг.). Из собрания Национального исторического музея Республики Беларусь.',
		'categories': ('Leŭ Daškievič', '1920s photographs of Belarus', 'Minsk in the 1920s'),
	},
	{
		'slug': 'fatagrafja-na-paspartu-4',
		'filename': 'Leu Dashkievich - At the Dacha near Minsk (1920-1929) - National Historical Museum of Belarus.jpg',
		'author_wikitext': 'Leŭ Daškievič (1882–1957)',
		'date_wikitext': '{{other date|between|1920|1929}}',
		'description_en': 'Artistic landscape photograph "At the Dacha near Minsk" mounted on passepartout by Leŭ Daškievič (1882–1957), 1920s. Collection of the National Historical Museum of the Republic of Belarus.',
		'description_be': 'Леў Урбанавіч Дашкевіч (1882–1957). «На дачы пад Мінскам» (1920-я гг.). Са збору Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'description_ru': 'Лев Урбанович Дашкевич (1882–1957). «На даче под Минском» (1920-е гг.). Из собрания Национального исторического музея Республики Беларусь.',
		'categories': ('Leŭ Daškievič', '1920s photographs of Belarus', 'Minsk in the 1920s'),
	},
	{
		'slug': 'fatagrafja-na-paspartu-8',
		'filename': 'Leu Dashkievich - Winter Forest near Minsk (1925-1927) - National Historical Museum of Belarus.jpg',
		'author_wikitext': 'Leŭ Daškievič (1882–1957)',
		'date_wikitext': '{{other date|between|1925|1927}}',
		'description_en': 'Artistic photograph "Winter Forest near Minsk" mounted on passepartout by Leŭ Daškievič (1882–1957), 1925–1927. Collection of the National Historical Museum of the Republic of Belarus.',
		'description_be': 'Леў Урбанавіч Дашкевіч (1882–1957). «Зімовы лес пад Мінскам» (1925–1927). Са збору Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'description_ru': 'Лев Урбанович Дашкевич (1882–1957). «Зимний лес под Минском» (1925–1927). Из собрания Национального исторического музея Республики Беларусь.',
		'categories': ('Leŭ Daškievič', '1920s photographs of Belarus', 'Minsk in the 1920s'),
	},
	{
		'slug': 'fatagrafja-na-paspartu-7',
		'filename': 'Leu Dashkievich - Profintern Park in Winter, Minsk (1920-1929) - National Historical Museum of Belarus.jpg',
		'author_wikitext': 'Leŭ Daškievič (1882–1957)',
		'date_wikitext': '{{other date|between|1920|1929}}',
		'description_en': 'Toned artistic photograph "Profintern Garden in Winter" (Gorky Park, Minsk) mounted on passepartout by Leŭ Daškievič (1882–1957), 1920s. Collection of the National Historical Museum of the Republic of Belarus.',
		'description_be': 'Леў Урбанавіч Дашкевіч (1882–1957). «Сад “Прафінтэрн” зімой» (1920-я гг.). Са збору Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'description_ru': 'Лев Урбанович Дашкевич (1882–1957). «Сад “Профинтерн” зимой» (1920-е гг.). Из собрания Национального исторического музея Республики Беларусь.',
		'categories': ('Leŭ Daškievič', '1920s photographs of Belarus', 'Minsk in the 1920s'),
	},
	# --- Roman Salavei WWI Eastern Front photographs (30) ---
	{
		'slug': 'fatagrafja-u-m-pastavi-prabona--hlebapekarn',
		'filename': 'Roman Salavei - Artillery shell hole in bakery wall in Pastavy (1916-1917) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1916|1917}}',
		'description_en': 'World War I photograph "In the town of Pastavy. Shell hole in the bakery" by Belarusian photographer Roman Salavei (1887–1943, 85th Vyborg Infantry Regiment), 1916–1917. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «У м. Паставы. Прабоіна ў хлебапякарні» (1916–1917). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «В м. Поставы. Пробоина въ хлебопекарне» (1916–1917). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', 'Lake Naroch Offensive', 'Pastavy', '1916 in Belarus', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-u-akope-za-psmom',
		'filename': 'Roman Salavei - Writing a letter in the trench (1916-1917) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1916|1917}}',
		'description_en': 'World War I photograph "In the Trench Writing a Letter" showing Russian soldiers of the 85th Vyborg Infantry Regiment by Roman Salavei (1887–1943), 1916–1917. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «У акопе за пісьмом» (1916–1917). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «Въ окопе за письмом» (1916–1917). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', '1916 in Belarus', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-sutichka-kavalerija',
		'filename': 'Roman Salavei - Soldiers mock cavalry jousting skirmish (1916-1917) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1916|1917}}',
		'description_en': 'World War I photograph "Skirmish Cavalry" showing Russian soldiers playing mock jousting on each other\'s shoulders by Roman Salavei (1887–1943), 1916–1917. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «Сутычка “Кавалерыя”» (1916–1917). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «Схватка “Кавалерия”» (1916–1917). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', '1916 in Belarus', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-gulnja-kavalerija',
		'filename': 'Roman Salavei - Soldiers game Cavalry (1916-1917) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1916|1917}}',
		'description_en': 'World War I photograph "Game Cavalry" showing Russian soldiers holding padded jousting poles by Roman Salavei (1887–1943), 1916–1917. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «Гульня “Кавалерыя”» (1916–1917). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «Игра “Кавалерия”» (1916–1917). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', '1916 in Belarus', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-gulnja-boji-mjashkom',
		'filename': 'Roman Salavei - Soldiers sack-fighting game on a log (1916-1917) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1916|1917}}',
		'description_en': 'World War I photograph "Game: Sack Fight" depicting two soldiers fighting with sacks astride a log by Roman Salavei (1887–1943), 1916–1917. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «Гульня “Бой мяшком”» (1916–1917). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «Игра “Бой мешкомъ”» (1916–1917). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', '1916 in Belarus', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-afceri-adpachivajuc',
		'filename': 'Roman Salavei - Officers Ryabinin, Vamelkin, and Miller resting, 5 March (1916-1917) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1916|1917}}',
		'description_en': 'World War I photograph "Ryabinin, Vamelkin, Miller. 5 March. Officers resting" with a medic behind them by Roman Salavei (1887–1943), 1916–1917. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «Рабінін, Вамелкін, Мюлер. 5 сакавіка. Афіцэры адпачываюць» (1916–1917). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «Рябининъ, Вамелкинъ, Мюллеръ. 5 марта. Офицеры отдыхаютъ» (1916–1917). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', 'Lake Naroch Offensive', '1916 in Belarus', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-prikurvajuc--akopah',
		'filename': 'Roman Salavei - Soldiers lighting cigarettes in the trench (1916-1917) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1916|1917}}',
		'description_en': 'World War I photograph "Lighting up in the Trench" by Roman Salavei (1887–1943), 1916–1917. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «Прыкурваюць у акопах» (1916–1917). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «Закуриваютъ в окопе» (1916–1917). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', '1916 in Belarus', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-z-vijavaji-saldata--akope',
		'filename': 'Roman Salavei - Soldier writing in trench on Ksendzovskoye Lake near Pastavy (1916-1917) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1916|1917}}',
		'description_en': 'World War I photograph "Near the town of Pastavy. In a trench on the shore of Ksendzovskoye Lake" by Roman Salavei (1887–1943), 1916–1917. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «Ля м. Паставы. У акопе на беразе Ксяндзоўскага возера» (1916–1917). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «у м. Поставы. В окопе на берегу Ксендзовскаго озера» (1916–1917). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', 'Lake Naroch Offensive', 'Pastavy', '1916 in Belarus', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-zabtija',
		'filename': 'Roman Salavei - Fallen soldiers in snow-covered forest (1916-1917) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1916|1917}}',
		'description_en': 'World War I documentary photograph "The Fallen" showing dead soldiers lying in a snow-covered pine forest during the Lake Naroch fighting, taken by Roman Salavei (1887–1943), 1916–1917. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «Забітыя» (1916–1917). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «Убитые» (1916–1917). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', 'Lake Naroch Offensive', '1916 in Belarus', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-paranenija',
		'filename': 'Roman Salavei - Evacuating wounded soldiers on stretchers through winter forest (1916-1917) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1916|1917}}',
		'description_en': 'World War I photograph "The Wounded" showing stretcher-bearers evacuating a wounded soldier along a snowy forest road by Roman Salavei (1887–1943), 1916–1917. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «Параненыя» (1916–1917). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «Раненые» (1916–1917). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', 'Lake Naroch Offensive', '1916 in Belarus', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-u-akope--vmkulshk',
		'filename': 'Roman Salavei - Soldiers in fortified trench near Mikulishki (1916-1917) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1916|1917}}',
		'description_en': 'World War I photograph "In the Trench near Mikulishki village" showing soldiers beneath log breastworks with firing embrasures by Roman Salavei (1887–1943), 1916–1917. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «У акопе ля в. Мікулішкі» (1916–1917). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «В окопе у д. Микулишекъ» (1916–1917). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', '1916 in Belarus', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-peradavaja-zastava--vmkulshk',
		'filename': 'Roman Salavei - Forward outpost near Mikulishki (1916-1917) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1916|1917}}',
		'description_en': 'World War I photograph "Forward Outpost near Mikulishki village" showing Russian soldiers resting against a timber firing wall by Roman Salavei (1887–1943), 1916–1917. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «Перадавая застава ля в. Мікулішкі» (1916–1917). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «Передовая застава у д. Микулишекъ» (1916–1917). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', '1916 in Belarus', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-z-vijavaji-saldata-z-telefonam',
		'filename': 'Roman Salavei - Field telephone relay station in snow, 6 March (1916-1917) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1916|1917}}',
		'description_en': 'World War I photograph "6 March, Intermediate Field Telephone Station" showing a signalman lying on tarpaulin in the snow by Roman Salavei (1887–1943), 1916–1917. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «6 сакавіка прамежкавая станцыя тэлефона» (1916–1917). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «6 марта промежуточная станция телефона» (1916–1917). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', 'Lake Naroch Offensive', '1916 in Belarus', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-z-vijavaji-lancuga-saldat-na-snjagu',
		'filename': 'Roman Salavei - Infantry company deployed in skirmish line in snow (1916-1917) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1916|1917}}',
		'description_en': 'World War I photograph "Company in Skirmish Line during Training" showing Russian infantrymen prone in the snow by Roman Salavei (1887–1943), 1916–1917. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «Рота ў ланцугу на вучэнні» (1916–1917). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «Рота въ цепи на учении» (1916–1917). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', '1916 in Belarus', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-z-vijavaji-grupi-saldat-duchih-pa-lese',
		'filename': 'Roman Salavei - 11th Company moving up for attack in snowy forest (1916-1917) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1916|1917}}',
		'description_en': 'World War I photograph "11th Company Moving Up to the Attack" in a snowy pine forest by Roman Salavei (1887–1943), 1916–1917. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «11 рота падцягваецца да атакі» (1916–1917). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «11 рота подтягивается к атаке» (1916–1917). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', 'Lake Naroch Offensive', '1916 in Belarus', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-z-vijavaji-zjamljank-z-akencam',
		'filename': 'Roman Salavei - Battalion commanders dugout with samovar in forest near Mikulishki (1916-1917) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1916|1917}}',
		'description_en': 'World War I photograph "Forest near Mikulishki. Dugout of Battalion Commanders" with a samovar on a wooden bench outside by Roman Salavei (1887–1943), 1916–1917. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «Лес ля Мікулішак. Зямлянка батальённых камандзіраў» (1916–1917). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «Лесъ у Микулишекъ. Землянка батальонн. командировъ» (1916–1917). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', '1916 in Belarus', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-z-vijavaji-zjamljank--lese',
		'filename': 'Roman Salavei - Regimental headquarters dugout in forest near Mikulishki (1916-1917) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1916|1917}}',
		'description_en': 'World War I photograph "In the Forest at Mikulishki. Regimental Headquarters Dugout" with sentry standing guard by Roman Salavei (1887–1943), 1916–1917. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «У лесе ў Мікулішках. Зямлянка штаба палка» (1916–1917). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «Въ лесу в Микулишекъ. Землянка штаба полка» (1916–1917). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', '1916 in Belarus', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-moja-banja',
		'filename': 'Roman Salavei - My Bath, photographer washing in a trench (1914-1918) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1914|1918}}',
		'description_en': 'World War I photograph "My Bath" depicting photographer Roman Salavei washing outdoors in a trench (1914–1918). Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «Мая лазня» (1914–1918). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «Моя баня» (1914–1918). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-saldati-perad-budinkam-vajiskovaji-lazn',
		'filename': 'Roman Salavei - Soldiers outside military bathhouse (1914-1918) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1914|1918}}',
		'description_en': 'World War I photograph "Soldiers in Front of a Military Bathhouse" by Roman Salavei (1887–1943), 1914–1918. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «Салдаты перад будынкам вайсковай лазні» (1914–1918). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «Солдаты перед зданием военной бани» (1914–1918). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-saldat-plue-doshk',
		'filename': 'Roman Salavei - Soldiers pit-sawing timber boards (1914-1918) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1914|1918}}',
		'description_en': 'World War I photograph "Soldier Sawing Boards" showing soldiers pit-sawing a heavy beam for trench fortifications by Roman Salavei (1887–1943), 1914–1918. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «Салдат пілуе дошкі» (1914–1918). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «Солдат пилит доски» (1914–1918). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-knuti-njameck-vajiskovi-rishtunak',
		'filename': 'Roman Salavei - Abandoned German military equipment (1914-1918) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1914|1918}}',
		'description_en': 'World War I photograph "Abandoned German Military Equipment" by Roman Salavei (1887–1943), 1914–1918. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «Кінуты нямецкі вайсковы рыштунак» (1914–1918). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «Брошенное немецкое военное снаряжение» (1914–1918). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-razburani-maentak',
		'filename': 'Roman Salavei - Destroyed manor palace after artillery fire (1914-1918) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1914|1918}}',
		'description_en': 'World War I photograph "Destroyed Estate" showing a shelled noble palace and tower in ruins by Roman Salavei (1887–1943), 1914–1918. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «Разбураны маёнтак» (1914–1918). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «Разрушенное имение» (1914–1918). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-saldati--chakann-kancerta',
		'filename': 'Roman Salavei - Soldiers awaiting an open-air concert (1914-1918) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1914|1918}}',
		'description_en': 'World War I photograph "Soldiers Waiting for a Concert" showing a crowd of soldiers gathered before an outdoor stage and gymnast on a trapeze by Roman Salavei (1887–1943), 1914–1918. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «Салдаты ў чаканні канцэрта» (1914–1918). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «Солдаты в ожидании концерта» (1914–1918). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-soloveji-roman-jakovlevich',
		'filename': 'Portrait of Belarusian WWI photographer Roman Salavei in uniform (1914-1918) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1914|1918}}',
		'description_en': 'World War I portrait postcard of Belarusian teacher, public activist, and frontline photographer Roman Yakovlevich Salavei (1887–1943) in Russian Imperial Army uniform inside a log dugout (1914–1918). Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Фотапартрэт беларускага настаўніка і франтавога фатографа Рамана Якаўлевіча Салаўя (1887–1943) у часы Першай сусветнай вайны (1914–1918). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Фотопортрет белорусского учителя и фронтового фотографа Романа Яковлевича Соловья (1887–1943) периода Первой мировой войны (1914–1918). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', 'Photographs of Belarus', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-vhod-na-avstrijiskoe-vaennoe-kladbizche',
		'filename': 'Roman Salavei - Entrance to an Austro-Hungarian military cemetery (1914-1918) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1914|1918}}',
		'description_en': 'World War I photograph "Entrance to an Austrian Military Cemetery" showing an ornate wooden entrance gate and memorial chapel by Roman Salavei (1887–1943), 1914–1918. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «Уваход на аўстрыйскія ваенныя могілкі» (1914–1918). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «Вход на австрийское солдатское кладбище» (1914–1918). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', 'Cemeteries of World War I', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-les-posle-boja',
		'filename': 'Roman Salavei - Forest shattered by artillery fire after battle (1914-1918) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1914|1918}}',
		'description_en': 'World War I photograph "Forest After Battle" showing splintered tree trunks devastated by artillery bombardment by Roman Salavei (1887–1943), 1914–1918. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «Лес пасля бою» (1914–1918). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «Лес после боя» (1914–1918). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-eshalon',
		'filename': 'Roman Salavei - Military troop train echelon (1914-1918) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1914|1918}}',
		'description_en': 'World War I photograph "Military Echelon" showing soldiers and civilians beside boxcars of a troop train by Roman Salavei (1887–1943), 1914–1918. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «Эшалон» (1914–1918). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «Эшелон» (1914–1918). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-jugo-zapadniji-front',
		'filename': 'Roman Salavei - Southwestern Front barbed wire seen through trench loophole (1914-1918) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1914|1918}}',
		'description_en': 'World War I photograph "Southwestern Front" showing enemy barbed-wire entanglements viewed through a trench observation loophole by Roman Salavei (1887–1943), 1914–1918. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «Паўднёва-Заходні фронт» (1914–1918). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «Юго-западный фронт» (1914–1918). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-dvukolka-na-kotoroji-vozilos-fotoimuzchestvo-85-pehotnogo-viborgskogo-polka',
		'filename': 'Roman Salavei - Photographic equipment cart of the 85th Vyborg Infantry Regiment (1914-1918) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1914|1918}}',
		'description_en': 'World War I photograph "Two-wheeled Cart Carrying the Photographic Equipment of the 85th Vyborg Infantry Regiment" by Roman Salavei (1887–1943), 1914–1918. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «Двуколка, на якой вазілася фотамаёмасць 85-га пяхотнага Выбаргскага палка» (1914–1918). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «Двуколка, на которой возилось фотоимущество 85 пехотного Выборгского полка» (1914–1918). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', 'Hrodna'),
	},
	{
		'slug': 'fatagrafja-blindazh',
		'filename': 'Roman Salavei - Sandbag-reinforced field dugout blindage (1914-1918) - Hrodna Museum.jpg',
		'author_wikitext': 'Roman Yakovlevich Salavei (1887–1943)',
		'date_wikitext': '{{other date|between|1914|1918}}',
		'description_en': 'World War I photograph "Blindage" showing a sandbag-fortified field bunker by Roman Salavei (1887–1943), 1914–1918. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Раман Якаўлевіч Салавей (1887–1943). Фотаздымак «Бліндаж» (1914–1918). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Роман Яковлевич Соловей (1887–1943). Фотография «Блиндаж» (1914–1918). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Eastern Front theatre of World War I', 'Hrodna'),
	},
]


def main() -> None:
	'''Upload all 36 curated Batch 23 master photographs to Commons and audit.'''
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	base_dir = Path('downloads/batch25_foto')
	receipts_path = Path('batch23_receipts.json')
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

		summary = f'Upload public domain historical photograph from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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

	print(f'BATCH 23 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
