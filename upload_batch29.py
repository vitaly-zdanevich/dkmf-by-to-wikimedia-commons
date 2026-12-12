'''Upload Batch 29: 34 visually verified pre-1931 WWI posters, lubok, 1812, and city postcards.

Covers 12 Russian Imperial World War I propaganda/lubok posters (including Pyotr
Nesterov's aerial ramming and the Battle of Sarikamish), 11 WWI military and
satirical postcards (including Aleksey Radakov, d. 1942), 5 centenary postcards
of the 1812 campaign (including Elizaveta Bem, d. 1914, and Karl Fischer,
d. 1923), and 6 historic city postcards (Jan Bułhak's 1920 Vilnius St. Catherine
Church, Vilna Gate of Dawn, Lwów, Saint Petersburg, and Yaroslavl).

Every item was visually verified as a flat 2D scan on contact sheets, SHA-1
deduplicated against Wikimedia Commons, and verified public domain in both its
source jurisdiction and the United States (`PD-US-expired`).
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
	'Радакоў Аляксей Аляксандравіч': 1942,
	'Мастак Б.Э. Бэм Эліз': 1914,
	'Фишер К.': 1923,
	'Булгак Ян (Bulhak Jan)': 1950,
}


ITEMS: list[dict[str, Any]] = [
	# --- WWI Russian Imperial Posters (12) ---
	{
		'slug': 'plakat-gerojiskji-podvig-sht-kap-pnnesterova',
		'filename': 'Heroic Feat of Staff Captain Pyotr Nesterov aerial ramming WWI Russian poster (1914-1917) - Hrodna Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1914|1917}}',
		'description_en': 'World War I Russian Imperial color poster "Heroic Feat of Staff Captain P. N. Nesterov" commemorating Pyotr Nesterov\'s first aerial ramming in aviation history (Moscow, 1914–1917). Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Расійскі плакат часоў Першай сусветнай вайны «Геройскі подзвіг штабс-капітана П. М. Несцерава» (Масква, 1914–1917). Зборы Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Плакат времён Первой мировой войны «Геройскій подвигъ шт.-кап. П. Н. Нестерова» (Москва, 1914–1917). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('World War I posters of Russia', 'Pyotr Nesterov', 'Eastern Front theatre of World War I', 'Lubok'),
	},
	{
		'slug': 'plakat-vojina-rossi-s-turceji',
		'filename': 'War of Russia with Turkey Victory at Sarikamish WWI Russian poster (1915) - Hrodna Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1915',
		'description_en': 'World War I Russian Imperial lubok poster "War of Russia with Turkey — Victory at Sarikamish, Capture of a Turkish Corps" (Moscow, 1915). Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Расійскі лубочны плакат часоў Першай сусветнай вайны «Вайна Расіі з Турцыяй. Перамога пад Сарыкамышам» (Масква, 1915). Зборы Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Лубочный плакат Первой мировой войны «Война Россіи съ Турціей. Победа подъ Сарыкамышемъ» (Москва, 1915). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('World War I posters of Russia', 'Battle of Sarıkamış', 'Lubok'),
	},
	{
		'slug': 'plakat-satirichni',
		'filename': 'Russian WWI satirical propaganda poster against Kaiser Wilhelm II (1914) - Hrodna Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1914',
		'description_en': 'World War I Russian satirical color propaganda poster caricaturing Kaiser Wilhelm II and Austro-Hungarian forces (Moscow, 1914). Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Сатырычны расійскі плакат часоў Першай сусветнай вайны (Масква, 1914). Зборы Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Сатирический плакат Первой мировой войны (Москва, 1914). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('World War I posters of Russia', 'Lubok'),
	},
	{
		'slug': 'plakat-voennija-karikaturi',
		'filename': 'War Caricatures Let Me Help You WWI Russian satirical poster (1914-1915) - Hrodna Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1914|1915}}',
		'description_en': 'World War I Russian satirical poster "War Caricatures! Let me help you!" depicting European powers on a globe (Moscow, 1914–1915). Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Сатырычны расійскі плакат Першай сусветнай вайны «Ваенныя карыкатуры» (Масква, 1914–1915). Зборы Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Сатирический плакат Первой мировой войны «Военныя карикатуры!» (Москва, 1914–1915). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('World War I posters of Russia', 'Lubok'),
	},
	{
		'slug': 'plakat-znamenie-avgustovskoji-pobedi',
		'filename': 'Sign of the Augustow Victory WWI Russian lubok poster (1914-1915) - Baranavichy Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1914|1915}}',
		'description_en': 'World War I Russian Imperial lubok poster "Sign of the Augustów Victory" depicting an apparition of the Mother of God above Russian soldiers (1914–1915). Collection of the Baranavichy Museum of Local Lore.',
		'description_be': 'Расійскі плакат часоў Першай сусветнай вайны «Знаменне Аўгустоўскай перамогі» (1914–1915). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Плакат Первой мировой войны «Знамение Августовской победы» (1914–1915). Из собрания Барановичского краеведческого музея.',
		'categories': ('World War I posters of Russia', 'Eastern Front theatre of World War I', 'Lubok'),
	},
	{
		'slug': 'plakat-javljusja-emu-sam',
		'filename': 'I Will Appear to Him Myself WWI Russian patriotic poster (1914-1915) - Baranavichy Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1914|1915}}',
		'description_en': 'World War I Russian Imperial patriotic color poster "I Will Appear to Him Myself" depicting Christ comforting a wounded soldier (1914–1915). Collection of the Baranavichy Museum of Local Lore.',
		'description_be': 'Расійскі плакат часоў Першай сусветнай вайны «Явлюся яму Сам» (1914–1915). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Плакат Первой мировой войны «Явлюся ему Самъ» (1914–1915). Из собрания Барановичского краеведческого музея.',
		'categories': ('World War I posters of Russia', 'Lubok'),
	},
	{
		'slug': 'plakat-boji-pod-mariampolem',
		'filename': 'Battle of Mariampole WWI Russian lubok poster (1914) - Baranavichy Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1914',
		'description_en': 'World War I Russian Imperial lubok poster "Battle at Mariampole" depicting Russian and German infantry in street combat (1914). Collection of the Baranavichy Museum of Local Lore.',
		'description_be': 'Расійскі плакат часоў Першай сусветнай вайны «Бой пад Марыямпалем» (1914). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Плакат Первой мировой войны «Бой подъ Маріамполемъ» (1914). Из собрания Барановичского краеведческого музея.',
		'categories': ('World War I posters of Russia', 'Eastern Front theatre of World War I', 'Lubok'),
	},
	{
		'slug': 'plakat-javlenie-bozhiem-materi-na-neb-pered-srazhenim-russkomu-voinstvu-prednaznamenovavshee-o-pobd',
		'filename': 'Apparition of the Mother of God to the Russian Army before Battle WWI poster (1914) - Baranavichy Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1914',
		'description_en': 'World War I Russian Imperial lubok poster "Apparition of the Mother of God in the Sky before Battle to the Russian Host" (1914). Collection of the Baranavichy Museum of Local Lore.',
		'description_be': 'Расійскі плакат часоў Першай сусветнай вайны «З’яўленне Божай Маці на небе перад бітвай рускаму войску» (1914). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Плакат Первой мировой войны «Явленіе Божіей Матери на небѣ передъ сраженіемъ русскому воинству» (1914). Из собрания Барановичского краеведческого музея.',
		'categories': ('World War I posters of Russia', 'Lubok'),
	},
	{
		'slug': 'plakat-russkaja-armiija-v-pohod-u-kolodca',
		'filename': 'Russian Army on Campaign At the Well WWI poster (1915) - Baranavichy Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1915',
		'description_en': 'World War I Russian Imperial poster "Russian Army on Campaign. At the Well" depicting Russian infantrymen stopping for water (1915). Collection of the Baranavichy Museum of Local Lore.',
		'description_be': 'Расійскі плакат Першай сусветнай вайны «Руская армія ў паходзе. Ля калодзежа» (1915). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Плакат Первой мировой войны «Русская армія въ походѣ. У колодца» (1915). Из собрания Барановичского краеведческого музея.',
		'categories': ('World War I posters of Russia', 'Eastern Front theatre of World War I'),
	},
	{
		'slug': 'plakat-zahvat-kazakami-germanskogo-oboza',
		'filename': 'Capture of a German Supply Convoy by Cossacks WWI lubok poster (1914) - Baranavichy Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1914',
		'description_en': 'World War I Russian Imperial lubok poster "Capture of a German Supply Convoy by Cossacks" (1914). Collection of the Baranavichy Museum of Local Lore.',
		'description_be': 'Расійскі плакат Першай сусветнай вайны «Захоп казакамі нямецкага абозу» (1914). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Плакат Первой мировой войны «Захватъ казаками германскаго обоза» (1914). Из собрания Барановичского краеведческого музея.',
		'categories': ('World War I posters of Russia', 'Eastern Front theatre of World War I', 'Lubok'),
	},
	{
		'slug': 'plakat-velikaja-evropejiskaja-vojina-4',
		'filename': 'The Great European War cavalry battle WWI Russian lubok poster (1914) - Baranavichy Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1914',
		'description_en': 'World War I Russian Imperial lubok poster "The Great European War" depicting cavalry combat on the Eastern Front (1914). Collection of the Baranavichy Museum of Local Lore.',
		'description_be': 'Расійскі плакат Першай сусветнай вайны «Вялікая Еўрапейская вайна» (1914). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Плакат Первой мировой войны «Великая Европейская война» (1914). Из собрания Барановичского краеведческого музея.',
		'categories': ('World War I posters of Russia', 'Eastern Front theatre of World War I', 'Lubok'),
	},
	{
		'slug': 'plakat-provodi-na-vojinu-za-svjatoe-delo',
		'filename': 'Seeing Off to War for a Sacred Cause WWI Russian poster (1914) - Baranavichy Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1914',
		'description_en': 'World War I Russian Imperial poster "Seeing Off to War for a Sacred Cause" depicting families bidding farewell to soldiers boarding a troop train (1914). Collection of the Baranavichy Museum of Local Lore.',
		'description_be': 'Расійскі плакат Першай сусветнай вайны «Провады на вайну за святую справу» (1914). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Плакат Первой мировой войны «Проводы на войну за святое дѣло» (1914). Из собрания Барановичского краеведческого музея.',
		'categories': ('World War I posters of Russia', 'Lubok'),
	},
	# --- WWI Military & Satirical Postcards (11) ---
	{
		'slug': 'pashtoka-13',
		'filename': 'Aleksey Radakov - WWI satirical caricature postcard of Austro-German troops (1914-1915) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Aleksey Radakov (1877–1942)',
		'date_wikitext': '{{other date|between|1914|1915}}',
		'description_en': 'World War I satirical caricature postcard signed by Russian graphic artist Aleksey Aleksandrovich Radakov (1877–1942), published in Saint Petersburg (1914–1915). Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Сатырычная паштоўка Першай сусветнай вайны мастака Аляксея Радакова (1877–1942), Санкт-Пецярбург (1914–1915). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Сатирическая открытка Первой мировой войны художника Алексея Александровича Радакова (1877–1942), Санкт-Петербург (1914–1915). Из собрания Минского областного краеведческого музея.',
		'categories': ('Aleksey Radakov', 'World War I postcards'),
	},
	{
		'slug': 'pashtoka-po-utru-iz-lvova-vishli-zanochuem-v-przhemishl',
		'filename': 'Russian WWI lubok postcard Left Lviv in the Morning We Will Sleep in Przemysl (1914-1917) - Minsk Regional Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1914|1917}}',
		'description_en': 'World War I Russian lubok postcard "Left Lviv in the morning, we shall spend the night in Przemyśl" (1914–1917). Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Расійская лубочная паштоўка Першай сусветнай вайны пра паход са Львова на Перамышль (1914–1917). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Русская лубочная открытка Первой мировой войны «По утру изъ Львова вышли, заночуемъ въ Пржемышлѣ» (1914–1917). Из собрания Минского областного краеведческого музея.',
		'categories': ('World War I postcards', 'Eastern Front theatre of World War I', 'Lubok'),
	},
	{
		'slug': 'pashtoka-chistka-orudja',
		'filename': 'Russian Imperial artillery crew cleaning field gun No. 28 WWI postcard (1916) - Minsk Regional Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1916',
		'description_en': 'World War I Russian photographic postcard "No. 28. Cleaning the Gun" showing a Russian artillery crew swabbing a field cannon barrel (Moscow, 1916). Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Фотапаштоўка Першай сусветнай вайны «№ 28. Чыстка гарматы» (Масква, 1916). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Фотооткрытка Первой мировой войны «№ 28. Чистка орудія» (Москва, 1916). Из собрания Минского областного краеведческого музея.',
		'categories': ('World War I postcards', 'Eastern Front theatre of World War I'),
	},
	{
		'slug': 'pashtoka-turki-svshi-u-dimotiki-cheshut-s-goloda-zhivotiki',
		'filename': 'Russian WWI satirical lubok postcard Ottoman soldiers at Dimotika (1914-1917) - Minsk Regional Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1914|1917}}',
		'description_en': 'World War I Russian satirical lubok postcard mocking Ottoman forces at Didymoteicho (Dimotika), published in Moscow (1914–1917). Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Расійская сатырычная лубочная паштоўка Першай сусветнай вайны (Масква, 1914–1917). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Русская сатирическая лубочная открытка Первой мировой войны «Турки сѣвши у Димотики...» (Москва, 1914–1917). Из собрания Минского областного краеведческого музея.',
		'categories': ('World War I postcards', 'Lubok'),
	},
	{
		'slug': 'pashtoka-nmci-s-gorja-sv-v-berlin-razduvajut-cepelin',
		'filename': 'Russian WWI satirical lubok postcard Inflating a Zeppelin in Berlin (1914-1917) - Minsk Regional Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1914|1917}}',
		'description_en': 'World War I Russian satirical lubok postcard caricaturing a German soldier inflating a Zeppelin airship in Berlin (Moscow, 1914–1917). Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Расійская сатырычная лубочная паштоўка Першай сусветнай вайны пра Цэпелін у Берліне (Масква, 1914–1917). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Русская сатирическая лубочная открытка Первой мировой войны «Нѣмцы съ горя сѣвъ въ Берлинъ, раздуваютъ Цепелинъ» (Москва, 1914–1917). Из собрания Минского областного краеведческого музея.',
		'categories': ('World War I postcards', 'Lubok'),
	},
	{
		'slug': 'pashtoka-shel-avstrec-v-radzivili-da-popal-na-babi-vili',
		'filename': 'Russian WWI satirical lubok postcard Austrian soldier in Radziwillow (1914-1917) - Minsk Regional Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1914|1917}}',
		'description_en': 'World War I Russian satirical lubok postcard "An Austrian marched to Radziwiłłów and landed on a peasant woman\'s pitchfork" (Moscow, 1914–1917). Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Расійская сатырычная лубочная паштоўка Першай сусветнай вайны пра аўстрыйскага салдата ў Радзівілаве (Масква, 1914–1917). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Русская сатирическая лубочная открытка Первой мировой войны «Шелъ австріецъ въ Радзивилы, да попалъ на бабьи вилы» (Москва, 1914–1917). Из собрания Минского областного краеведческого музея.',
		'categories': ('World War I postcards', 'Eastern Front theatre of World War I', 'Lubok'),
	},
	{
		'slug': 'pashtoka-ah-kak-nmcam-pod-namjurom-dostalos-po-sheveljuram',
		'filename': 'Russian WWI satirical lubok postcard Siege of Namur caricature (1914-1917) - Minsk Regional Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1914|1917}}',
		'description_en': 'World War I Russian satirical lubok postcard referencing the Battle of Namur (Moscow, 1914–1917). Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Расійская сатырычная лубочная паштоўка Першай сусветнай вайны пра бітву пад Намюрам (Масква, 1914–1917). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Русская сатирическая лубочная открытка Первой мировой войны «Ахъ, какъ нѣмцамъ подъ Намюромъ...» (Москва, 1914–1917). Из собрания Минского областного краеведческого музея.',
		'categories': ('World War I postcards', 'Lubok'),
	},
	{
		'slug': 'pashtoka-vizzhali-mi-iz-kovni-uzh-ot-nmcev-pole-rovno',
		'filename': 'Russian WWI satirical lubok postcard Riding Out of Kaunas (1914-1917) - Minsk Regional Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1914|1917}}',
		'description_en': 'World War I Russian satirical lubok postcard depicting a Cossack rider leaving Kaunas ("Выезжали мы из Ковны", 1914–1917). Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Расійская сатырычная лубочная паштоўка Першай сусветнай вайны пра казака пад Коўнам (1914–1917). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Русская сатирическая лубочная открытка Первой мировой войны «Выѣзжали мы изъ Ковны» (1914–1917). Из собрания Минского областного краеведческого музея.',
		'categories': ('World War I postcards', 'Eastern Front theatre of World War I', 'Lubok'),
	},
	{
		'slug': 'kartochka-pochtovaja-71-phota-na-razvdk',
		'filename': 'Russian Imperial infantry on reconnaissance No. 71 WWI postcard (1916) - Klimavichy Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1916',
		'description_en': 'World War I Russian photographic postcard "No. 71. Infantry on Reconnaissance" showing Russian soldiers advancing across a snowy field (1916). Collection of the Klimavichy District Museum of Local Lore.',
		'description_be': 'Фотапаштоўка Першай сусветнай вайны «№ 71. Пяхота на разведцы» (1916). Зборы Клімавіцкага раённага краязнаўчага музея.',
		'description_ru': 'Фотооткрытка Первой мировой войны «№ 71. Пѣхота на развѣдкѣ» (1916). Из собрания Климовичского районного краеведческого музея.',
		'categories': ('World War I postcards', 'Eastern Front theatre of World War I'),
	},
	{
		'slug': 'kartochka-pochtovaja-9-phota-v-pohrd',
		'filename': 'Russian Imperial infantry on the march No. 9 WWI postcard (1917) - Klimavichy Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1917',
		'description_en': 'World War I Russian photographic postcard "No. 9. Infantry on the March" showing a column of Russian soldiers with rifles fixed (1917). Collection of the Klimavichy District Museum of Local Lore.',
		'description_be': 'Фотапаштоўка Першай сусветнай вайны «№ 9. Пяхота ў паходзе» (1917). Зборы Клімавіцкага раённага краязнаўчага музея.',
		'description_ru': 'Фотооткрытка Первой мировой войны «№ 9. Пѣхота въ походѣ» (1917). Из собрания Климовичского районного краеведческого музея.',
		'categories': ('World War I postcards', 'Eastern Front theatre of World War I'),
	},
	{
		'slug': 'pashtoka-hristos-voskrese-7',
		'filename': 'Russian WWI soldiers celebrating Easter in field tent postcard (1916) - Hrodna Museum of the History of Religion.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1916',
		'description_en': 'World War I Russian Easter postcard "Christ is Risen!" depicting two soldiers opening an Easter parcel inside a military field tent (1916). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Паштоўка Першай сусветнай вайны «Хрыстос Уваскрэс!» з выявай салдат у палявым намёце (1916). Зборы Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Открытка Первой мировой войны «Христосъ Воскресе!» с изображением солдат в полевой палатке (1916). Из собрания Гродненского государственного музея истории религии.',
		'categories': ('World War I postcards',),
	},
	# --- 1812 Patriotic War Centenary Postcards (5) ---
	{
		'slug': 'pashtoka-i-holodno-i-golodno-i-do-domu-daleko',
		'filename': 'Elizaveta Bem - 1812 Cold, Hungry, and Far from Home postcard (1912) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Elizaveta Bem (1843–1914)',
		'date_wikitext': '1912',
		'description_en': '1812 centenary postcard by Russian artist Elizaveta Bem (1843–1914), "Cold, hungry, and far from home!" depicting a freezing French soldier during Napoleon\'s retreat (1912). Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Юбілейная паштоўка да стагоддзя вайны 1812 года мастачкі Лізаветы Бэм (1843–1914) «І холадна, і голадна, і дадому далёка!» (1912). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Открытка к столетию Отечественной войны 1812 года художницы Елизаветы Бём (1843–1914) «И холодно, и голодно, и до дому далеко!» (1912). Из собрания Минского областного краеведческого музея.',
		'categories': ('Elizaveta Bem', 'French invasion of Russia'),
	},
	{
		'slug': 'otkrytka-kniaz-bagration',
		'filename': 'Prince Pyotr Bagration 1812 centenary portrait postcard by Karl Fischer (1912) - Barysaw Museum.jpg',
		'author_wikitext': 'Phototype by Karl Fischer (1859–1923) after George Dawe (1781–1829)',
		'date_wikitext': '1912',
		'description_en': '1812 centenary portrait postcard of General Prince Pyotr Ivanovich Bagration published by Moscow photographer Karl Fischer (1859–1923) after George Dawe (1912). Collection of the Barysaw United Museum.',
		'description_be': 'Юбілейная паштоўка 1912 года з партрэтам князя Пятра Баграціёна (фотатыпія К. Фішэра паводле Дж. Доу). Зборы Барысаўскага аб’яднанага музея.',
		'description_ru': 'Юбилейная открытка 1912 года «Князь Багратіонъ» (фототипия К. Фишера по портрету Дж. Доу). Из собрания Борисовского объединённого музея.',
		'categories': ('Pyotr Bagration', 'French invasion of Russia'),
	},
	{
		'slug': 'otkritka-kratne1812-g',
		'filename': 'Battle of Krasnoi 1812 centenary postcard (1909-1917) - Barysaw Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1909|1917}}',
		'description_en': '1812 centenary historical postcard depicting the Battle of Krasnoi in winter snow (1909–1917). Collection of the Barysaw United Museum.',
		'description_be': 'Гістарычная паштоўка да стагоддзя вайны 1812 года «Краснае. 1812 г.» (1909–1917). Зборы Барысаўскага аб’яднанага музея.',
		'description_ru': 'Историческая открытка к столетию войны 1812 года «Красное. 1812 г.» (1909–1917). Из собрания Борисовского объединённого музея.',
		'categories': ('Battle of Krasnoi', 'French invasion of Russia'),
	},
	{
		'slug': 'otkritka-kto-kogo-epizod-iz-vojini-1812-g',
		'filename': 'Who Wins Episode from the War of 1812 color postcard (1909-1917) - Barysaw Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1909|1917}}',
		'description_en': '1812 centenary color postcard "Who Wins? (Episode from the War of 1812)" depicting a cavalry clash (1909–1917). Collection of the Barysaw United Museum.',
		'description_be': 'Каляровая паштоўка «Хто каго? (Эпізод з вайны 1812 г.)» (1909–1917). Зборы Барысаўскага аб’яднанага музея.',
		'description_ru': 'Цветная открытка «Кто кого? (Эпизодъ изъ войны 1812 г.)» (1909–1917). Из собрания Борисовского объединённого музея.',
		'categories': ('French invasion of Russia',),
	},
	{
		'slug': 'otkritka-vozvrazchene-napoleona-iz-rossi-posl-razgroma-armi-vojina-1812-g',
		'filename': 'Napoleon Retreat from Russia after Defeat of the Grande Armee 1812 color postcard (1909-1917) - Barysaw Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1909|1917}}',
		'description_en': '1812 centenary color postcard "Return of Napoleon from Russia after the Defeat of his Army (War of 1812)" (1909–1917). Collection of the Barysaw United Museum.',
		'description_be': 'Каляровая паштоўка «Вяртанне Напалеона з Расіі пасля разгрому арміі (Вайна 1812 г.)» (1909–1917). Зборы Барысаўскага аб’яднанага музея.',
		'description_ru': 'Цветная открытка «Возвращеніе Наполеона изъ Россіи послѣ разгрома арміи (Война 1812 г.)» (1909–1917). Из собрания Борисовского объединённого музея.',
		'categories': ('French invasion of Russia',),
	},
	# --- Vilnius, Lviv, Saint Petersburg, Yaroslavl City Postcards (6) ---
	{
		'slug': 'pashtoka-jan-ulhak-fragment-kocs-sw-katarzyny-ii',
		'filename': 'Jan Bulhak - Vilnius Church of Saint Catherine side chapel postcard (1911-1920) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Jan Bułhak (1876–1950)',
		'date_wikitext': '{{other date|between|1911|1920}}',
		'description_en': 'Artistic photographic postcard by Polish–Belarusian pictorialist master Jan Bułhak (1876–1950), "Wilno. Fragment kościoła św. Katarzyny (II) / Chapelle latérale de l\'église Ste Catherine" (1911–1920). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Мастацкая фотапаштоўка Яна Булгака (1876–1950) «Вільня. Фрагмент касцёла Святой Кацярыны (II)» (1911–1920). Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Художественная фотооткрытка Яна Булгака (1876–1950) «Вильно. Фрагмент костёла Св. Екатерины (II)» (1911–1920). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Jan Bułhak', 'Church of St. Catherine in Vilnius', 'Postcards of Vilnius'),
	},
	{
		'slug': 'pashtoka-vilna-ostrija-vorota',
		'filename': 'Vilna - Gate of Dawn Ostra Brama postcard (22 April 1914) - Maksim Bahdanovich Museum.jpg',
		'anon_country': 'EU',
		'allow_anon': True,
		'author_wikitext': 'Published by D. Vizon (Vilna); photographer {{unknown|author}}',
		'date_wikitext': '1914-04-22',
		'description_en': 'Historic 1914 postcard "Vilna. Gate of Dawn" depicting Ostra Brama and Saint Teresa Church in Vilnius, published by D. Vizon. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Гістарычная паштоўка 1914 года «Вільня. Вострая брама» (выданне Д. Візона). Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Историческая открытка 1914 года «Вильна. Острыя ворота» (издание Д. Визона). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Gate of Dawn', 'Postcards of Vilnius'),
	},
	{
		'slug': 'pashtoka-lwow-waly-hetmaskie-leopol-oulevard-des-hetmans',
		'filename': 'Lviv - Waly Hetmanskie Boulevard des Hetmans postcard (1928) - Minsk Regional Museum.jpg',
		'anon_country': 'EU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1928',
		'description_en': 'Interwar Polish–French postcard "Lwów. Wały Hetmańskie / Léopol. Boulevard des Hetmans" showing Svobody Avenue and the Opera House in Lviv (1928). Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Міжваенная паштоўка «Lwów. Wały Hetmańskie» (1928). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Межвоенная открытка «Lwów. Wały Hetmańskie / Léopol. Boulevard des Hetmans» (1928). Из собрания Минского областного краеведческого музея.',
		'categories': ('Postcards of Lviv',),
	},
	{
		'slug': 'pashtoka-st-petersourg-eglise-reformees-peterburg-reformatskaja-cerkov',
		'filename': 'Saint Petersburg - German Reformed Church on the Moika Embankment postcard (1914) - Maksim Bahdanovich Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1914',
		'description_en': 'Historic 1914 postcard "St. Petersburg. Église réformée / Реформатская церковь" depicting the Reformed Church along the Moika River embankment. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Гістарычная паштоўка 1914 года «Санкт-Пецярбург. Рэфармацкая царква». Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Историческая открытка 1914 года «С.-Петербургъ. Реформатская церковь». Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Postcards of Saint Petersburg',),
	},
	{
		'slug': 'pashtoka-s-peterburg-st-peterourgnevskji-prospekt-perspective-de-nevsky',
		'filename': 'Saint Petersburg - Nevsky Prospekt tram and street life postcard (1911-1917) - Maksim Bahdanovich Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1911|1917}}',
		'description_en': 'Historic postcard "St. Petersburg. Nevsky Prospekt / Perspective de Nevsky" showing electric tramcars and pedestrians (1911–1917). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Гістарычная паштоўка «Санкт-Пецярбург. Неўскі праспект» (1911–1917). Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Историческая открытка «С.-Петербургъ. Невскій проспектъ» (1911–1917). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Postcards of Saint Petersburg',),
	},
	{
		'slug': 'pashtoka-jaroslavl-naberezhnaja-r-volgi-2',
		'filename': 'Yaroslavl - Volga River Embankment and rotunda pavilion postcard (1921-1930) - Maksim Bahdanovich Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1921|1930}}',
		'description_en': 'Historic 1920s postcard "Yaroslavl. Volga River Embankment" (a city closely associated with Maksim Bahdanovich\'s youth, 1921–1930). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Гістарычная паштоўка 1920-х гадоў «Яраслаўль. Набярэжная ракі Волгі» (звязана з жыццём Максіма Багдановіча). Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Историческая открытка 1920-х годов «Ярославль. Набережная р. Волги» (связана с биографией Максима Богдановича). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Postcards of Yaroslavl',),
	},
]


def main() -> None:
	'''Dry-run verify or upload all 34 Batch 29 posters and historic postcards and audit.'''
	dry_run = '--dry-run' in sys.argv
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	base_dir = Path('downloads/batch28_29_gp')
	receipts_path = Path('batch29_receipts.json')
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
		raise RuntimeError(f'Invalid categories in Batch 29: {bad_cats}')

	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for idx, spec in enumerate(ITEMS, start=1):
		slug = spec['slug']
		fname = spec['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate filename in Batch 29: {fname}')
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
			author_death_years=DEATH_YEARS,
			allow_anonymous_override=bool(spec.get('allow_anon', False)),
			anonymous_published_country=str(spec.get('anon_country', '')),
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
			print(f'[{idx}/{total}] DRY-RUN OK: {fname} | {decision.license_wikitext.splitlines()[0]}', flush=True)
			continue

		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{idx}/{total}] SKIP dup SHA-1 {slug}: {dups}', flush=True)
			receipts.append({'slug': slug, 'status': 'duplicate_sha1', 'existing': dups, 'sha1': sha1_hex})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding='utf-8')
			continue

		summary = f'Upload public domain pre-1931 historical poster/postcard from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
		print(f'BATCH 29 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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

	print(f'BATCH 29 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)
	if bad or redlinks:
		raise SystemExit(1)


if __name__ == '__main__':
	main()
