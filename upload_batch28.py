'''Upload Batch 28: 58 visually verified pre-1931 Belarusian historic postcards.

Covers rare 1906-1930 flat 2D postcards from `grafika-prikladnaja` depicting
Polotsk (17 views), Baranavichy (10 views), Minsk (8 views including the 1910
Red Church consecration and 1918 German occupation parades), Hrodna (6 views
including Kalozha Church), Vileyka (3 views), Vitebsk (2 views), Gomel,
Navahrudak, Hlybokaye, Maladzyechna, Lake Svitiaz, Moscow-Brest Railway, and
Belarusian literary/ethnographic postcards (Francišak Bahuševič, Janka Łučyna).

Every item was visually verified as a flat 2D scan on contact sheets, SHA-1
deduplicated against Wikimedia Commons, and verified public domain in both its
source country (`PD-Belarus`, `PD-Russia-expired`, or `PD-anon-70-EU`) and the
United States (`PD-US-expired`).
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
	# --- Polotsk (17 postcards) ---
	{
		'slug': 'pashtoka-polock---polock-20-reka-poseota-i-melnica-voncareva',
		'filename': 'Polotsk - Polota River and Vontsarev Mill postcard No. 20 (1915) - Polotsk Museum-Reserve.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1915',
		'description_en': 'Historic pre-revolutionary postcard "Polock No. 20. Polota River and Vontsarev Mill" (1915). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Гістарычная паштоўка «Полоцкъ — Polock. № 20. Рака Палата і млын Ванцарава» (1915). Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Историческая открытка «Полоцкъ — Polock. № 20. Река Полота и мельница Вонцарева» (1915). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Postcards of Polack', 'Polotsk'),
	},
	{
		'slug': 'pashtoka-polock-spaso-efrosinovskji-zhenskji-monastir-6',
		'filename': 'Polotsk - Saviour-Euphrosyne Convent hand-colored postcard (1914) - Polotsk Museum-Reserve.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1914',
		'description_en': 'Hand-colored historic postcard depicting the Convent of Saint Euphrosyne in Polotsk across the Polota River (1914). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Расфарбаваная гістарычная паштоўка з відам Спаса-Ефрасіннеўскага жаночага манастыра ў Полацку (1914). Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Раскрашенная историческая открытка «Полоцкъ. Спасо-Ефросиновскій женскій монастырь» (1914). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Postcards of Polack', 'Convent of Saint Euphrosyne in Polack', 'Polotsk'),
	},
	{
		'slug': 'pashtoka-polock---polock-3-spasskaja-ul-nikolaevskji-sobor',
		'filename': 'Polotsk - Spasskaya Street and Saint Nicholas Cathedral postcard No. 3 (1915) - Polotsk Museum-Reserve.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1915',
		'description_en': 'Historic postcard "Polock No. 3. Spasskaya Street and Saint Nicholas Cathedral" (1915). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Гістарычная паштоўка «Полоцкъ — Polock. № 3. Спаская вуліца, Мікалаеўскі сабор» (1915). Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Историческая открытка «Полоцкъ — Polock. № 3. Спасская ул. Николаевскій соборъ» (1915). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Postcards of Polack', 'Polotsk'),
	},
	{
		'slug': 'pashtoka-polock---polock--12-vitebskaja-ulica',
		'filename': 'Polotsk - Vitebskaya Street postcard No. 12 (1915) - Polotsk Museum-Reserve.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1915',
		'description_en': 'Historic postcard "Polock No. 12. Vitebskaya Street" showing cobblestone street and cathedral towers in the distance (1915). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Гістарычная паштоўка «Полоцкъ — Polock. № 12. Віцебская вуліца» (1915). Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Историческая открытка «Полоцкъ — Polock. № 12. Витебская улица» (1915). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Postcards of Polack', 'Polotsk'),
	},
	{
		'slug': 'pashtoka-polock-spaso-evfrosinevskji-monastir-9',
		'filename': 'Polotsk - Convent of Saint Euphrosyne view from across the river postcard (1916) - Polotsk Museum-Reserve.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1916',
		'description_en': 'Historic postcard depicting the Convent of Saint Euphrosyne in Polotsk seen across the tree-lined river bank (1916). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Гістарычная паштоўка «Полоцкъ. Спаса-Еўфрасіннеўскі манастыр» (1916). Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Историческая открытка «Полоцкъ. Спасо-Евфросиніевскій монастырь» (1916). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Postcards of Polack', 'Convent of Saint Euphrosyne in Polack', 'Polotsk'),
	},
	{
		'slug': 'pashtoka-polock-drevnjaja-cerkov-11-veka-spaso-evfrosinevskji-monastir-2',
		'filename': 'Polotsk - Church of the Transfiguration and Convent of Saint Euphrosyne religious procession postcard (1916) - Polotsk Museum-Reserve.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1916',
		'description_en': 'Historic postcard "Polotsk. Ancient Church of the Saviour-Euphrosyne Convent" showing crowds gathered in front of the 12th-century Church of the Transfiguration (1916). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Гістарычная паштоўка з відам старажытнай Спаса-Праабражэнскай царквы ў Спаса-Еўфрасіннеўскім манастыры ў Полацку (1916). Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Историческая открытка «Полоцкъ. Древняя церковь XI века. Спасо-Евфросиніевскій монастырь» (1916). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Postcards of Polack', 'Church of the Transfiguration in Polack', 'Convent of Saint Euphrosyne in Polack', 'Polotsk'),
	},
	{
		'slug': 'pashtoka-polock-oano-bogoslovskaja-cerkov-i-zapadnaja-dvina-3',
		'filename': 'Polotsk - Church of Saint John the Evangelist and Western Dvina River postcard (1916) - Polotsk Museum-Reserve.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1916',
		'description_en': 'Historic postcard "Polotsk. Church of Saint John the Evangelist and the Western Dvina River" (1916). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Гістарычная паштоўка «Полоцкъ. Іаана-Багаслоўская царква і Заходняя Дзвіна» (1916). Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Историческая открытка «Полоцкъ. Іоано-Богословская церковь и Западная Двина» (1916). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Postcards of Polack', 'Daugava', 'Polotsk'),
	},
	{
		'slug': 'pashtoka-polock-vid-na-nikolaevskji-sobor-i-zamok-ezuitov-4',
		'filename': 'Polotsk - View of Saint Nicholas Cathedral and Jesuit College across the Dvina postcard (1916) - Polotsk Museum-Reserve.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1916',
		'description_en': 'Historic postcard "Polotsk. View of Saint Nicholas Cathedral and the Jesuit College" across the Western Dvina (1916). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Гістарычная паштоўка «Полоцкъ. Від на Мікалаеўскі сабор і замак Езуітаў» (1916). Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Историческая открытка «Полоцкъ. Видъ на Николаевскій соборъ и замок Іезуитовъ» (1916). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Postcards of Polack', 'Jesuit College in Polack', 'Polotsk'),
	},
	{
		'slug': 'pashtoka-polock-zamok-ezuitov',
		'filename': 'Polotsk - Ruins of the Jesuit College postcard (1916) - Polotsk Museum-Reserve.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1916',
		'description_en': 'Historic postcard "Polotsk. Jesuit Castle (College)" depicting ruined wings of the Polotsk Jesuit College complex (1916). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Гістарычная паштоўка «Полоцкъ. Замак Езуітаў» (1916). Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Историческая открытка «Полоцкъ. Замокъ Іезуитовъ» (1916). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Postcards of Polack', 'Jesuit College in Polack', 'Polotsk'),
	},
	{
		'slug': 'pashtoka-polock-zapadnaja-dvina',
		'filename': 'Polotsk - Western Dvina River panorama postcard (1916) - Polotsk Museum-Reserve.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1916',
		'description_en': 'Historic postcard "Polotsk. Western Dvina River" showing boats along the river embankment (1916). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Гістарычная паштоўка «Полоцкъ. Заходняя Дзвіна» (1916). Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Историческая открытка «Полоцкъ. Западная Двина» (1916). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Postcards of Polack', 'Daugava', 'Polotsk'),
	},
	{
		'slug': 'pashtoka-polock-vid-na-r-zapadnuju-dvinu-i-sofjiskji-sobor',
		'filename': 'Polotsk - View of Western Dvina River and Saint Sophia Cathedral postcard (1916) - Polotsk Museum-Reserve.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1916',
		'description_en': 'Historic postcard "Polotsk. View of the Western Dvina River and Saint Sophia Cathedral" (1916). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Гістарычная паштоўка «Полоцкъ. Від на р. Заходнюю Дзвіну і Сафійскі сабор» (1916). Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Историческая открытка «Полоцкъ. Видъ на р. Западную Двину и Софійскій соборъ» (1916). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Postcards of Polack', 'Cathedral of Saint Sophia in Polack', 'Daugava', 'Polotsk'),
	},
	{
		'slug': 'pashtoka-polock---polock---10-svjatija-vorota-spaso-efrosinovskago-monastirja',
		'filename': 'Polotsk - Holy Gates of Saviour-Euphrosyne Convent postcard No. 10 (1916) - Polotsk Museum-Reserve.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1916',
		'description_en': 'Historic postcard "Polock No. 10. Holy Gates of the Saviour-Euphrosyne Convent" in winter (1916). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Гістарычная паштоўка «Полоцкъ — Polock № 10. Святая брама Спаса-Еўфрасіннеўскага манастыра» (1916). Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Историческая открытка «Полоцкъ — Polock № 10. Святыя ворота Спасо-Ефросиновскаго монастыря» (1916). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Postcards of Polack', 'Gate-Belfry of Convent of Saint Euphrosyne in Polack', 'Convent of Saint Euphrosyne in Polack', 'Polotsk'),
	},
	{
		'slug': 'pashtoka-polock---polock--4-nizhne-pokrovskaja-ulica',
		'filename': 'Polotsk - Nizhne-Pokrovskaya Street postcard No. 4 (1916) - Polotsk Museum-Reserve.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1916',
		'description_en': 'Historic postcard "Polock No. 4. Nizhne-Pokrovskaya Street" showing historic town architecture and street life (1916). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Гістарычная паштоўка «Полоцкъ — Polock. № 4. Ніжне-Пакроўская вуліца» (1916). Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Историческая открытка «Полоцкъ — Polock. № 4. Нижне-Покровская улица» (1916). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Postcards of Polack', 'Polotsk'),
	},
	{
		'slug': 'pashtoka-polock---polock--6-spaso-efrosinovskji-zhenskji-monastir',
		'filename': 'Polotsk - Saviour-Euphrosyne Convent winter panorama postcard No. 6 (1916) - Polotsk Museum-Reserve.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1916',
		'description_en': 'Historic monochrome postcard "Polock No. 6. Saviour-Euphrosyne Convent" across snow-covered river banks (1916). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Гістарычная паштоўка «Полоцкъ — Polock. № 6. Спаса-Ефрасіннеўскі жаночы манастыр» (1916). Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Историческая открытка «Полоцкъ — Polock. № 6. Спасо-Ефросиновскій женскій монастырь» (1916). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Postcards of Polack', 'Convent of Saint Euphrosyne in Polack', 'Polotsk'),
	},
	{
		'slug': 'pashtoka-polock-nikolaevskji-vokzal',
		'filename': 'Polotsk - Nikolaevsky Railway Station postcard (1906-1917) - Polotsk Museum-Reserve.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1906|1917}}',
		'description_en': 'Historic postcard "Polotsk. Nikolaevsky Railway Station" depicting the main facade and entrance archway (1906–1917). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Гістарычная паштоўка «Полоцкъ. Мікалаеўскі вакзал» (1906–1917). Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Историческая открытка «Полоцкъ. Николаевскій Вокзалъ» (1906–1917). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Postcards of Polack', 'Rail transport in Belarus', 'Polotsk'),
	},
	{
		'slug': 'pashtoka-polock-sofjiskji-sobor-2',
		'filename': 'Polotsk - Saint Sophia Cathedral facade postcard (1915-1917) - Polotsk Museum-Reserve.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1915|1917}}',
		'description_en': 'Historic postcard "Polotsk. Saint Sophia Cathedral" showing the Vilna Baroque facade and former Basilian monastery wing (1915–1917). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Гістарычная паштоўка «Полоцкъ. Сафійскі сабор» (1915–1917). Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Историческая открытка «Полоцкъ. Софійскій Соборъ» (1915–1917). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Postcards of Polack', 'Cathedral of Saint Sophia in Polack', 'Polotsk'),
	},
	{
		'slug': 'pashtoka-polock-razvalini-sofjiskago-sobora-5',
		'filename': 'Polotsk - Rear view of Saint Sophia Cathedral postcard No. 16 (1915) - Hrodna Museum of the History of Religion.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1915',
		'description_en': 'Historic postcard "Polock No. 16. Ruins of Saint Sophia Cathedral" printed in Moscow showing the apse side of the cathedral (1915). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Гістарычная паштоўка «Полоцкъ — Polock № 16. Разваліны Сафійскага сабора» (Масква, 1915). Зборы Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Историческая открытка «Полоцкъ — Polock № 16. Развалины Софійскаго собора» (Москва, 1915). Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Postcards of Polack', 'Cathedral of Saint Sophia in Polack', 'Polotsk'),
	},
	{
		'slug': 'pashtoka-polock-drevnji-hram-vozdvizhenja-kresta-gospodnja-postroen-raklem-lisovskim-2',
		'filename': 'Polotsk - Church of the Exaltation of the Holy Cross built by Herakliusz Lisowski postcard No. 14 (1915) - Hrodna Museum of the History of Religion.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1915',
		'description_en': 'Historic postcard "Polock No. 14. Ancient Church of the Exaltation of the Holy Cross, built by Herakliusz Lisowski" (Moscow, 1915). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Гістарычная паштоўка «Полоцкъ — Polock № 14. Старажытны храм Узвіжання Крыжа Гасподняга, пабудаваны Іракліем Лісоўскім» (Масква, 1915). Зборы Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Историческая открытка «Полоцкъ — Polock № 14. Древній храмъ Воздвиженія креста Господня, построенъ Іракліемъ Лисовскимъ» (Москва, 1915). Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Postcards of Polack', 'Church of the Exaltation of the Holy Cross in Polack', 'Polotsk'),
	},
	# --- Baranavichy & Railway (11 postcards) ---
	{
		'slug': 'otkritka-pochtovaja-stbaranovichi---polesskih-zheleznih-dorog',
		'filename': 'Baranavichy - Polesia Railways Station tracks postcard (1910-1917) - Baranavichy Museum.jpg',
		'anon_country': 'BY',
		'allow_anon': True,
		'author_wikitext': 'Published by M. Litvak (Baranavichy); photographer {{unknown|author}}',
		'date_wikitext': '{{other date|between|1910|1917}}',
		'description_en': 'Historic postcard "Baranavichy. Polesia Railways" showing rail yards and passenger carriages, published by M. Litvak (1910–1917). Collection of the Baranavichy Museum of Local Lore.',
		'description_be': 'Гістарычная паштоўка «Баранавічы. Палескія чыгункі» (выданне М. Літвака, 1910–1917). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Историческая открытка «Ст. Барановичи — Полесских железных дорог» (издание М. Литвака, 1910–1917). Из собрания Барановичского краеведческого музея.',
		'categories': ('Postcards of Belarus', 'Baranavičy', 'Rail transport in Belarus'),
	},
	{
		'slug': 'otkritka-baranovichi-pol-vokzal',
		'filename': 'Baranavichy - Polesia Railway Station main building postcard (1910-1917) - Baranavichy Museum.jpg',
		'anon_country': 'BY',
		'allow_anon': True,
		'author_wikitext': 'Published by M. Litvak (Baranavichy); photographer {{unknown|author}}',
		'date_wikitext': '{{other date|between|1910|1917}}',
		'description_en': 'Historic postcard "Baranavichy. Polesia Station" depicting horse-drawn carriages outside the brick railway station building (1910–1917). Collection of the Baranavichy Museum of Local Lore.',
		'description_be': 'Гістарычная паштоўка «Баранавічы. Палескі вакзал» (выданне М. Літвака, 1910–1917). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Историческая открытка «Барановичи. Полесскій вокзалъ» (издание М. Литвака, 1910–1917). Из собрания Барановичского краеведческого музея.',
		'categories': ('Postcards of Belarus', 'Baranavičy', 'Rail transport in Belarus'),
	},
	{
		'slug': 'fotootkritka-die-gesprengte-rucke-in-aranowitschi',
		'filename': 'Baranavichy - Destroyed WWI steel footbridge Die gesprengte Bruecke in Baranowitschi postcard (1916-1918) - Baranavichy Museum.jpg',
		'anon_country': 'EU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1916|1918}}',
		'description_en': 'World War I German photographic postcard "Die gesprengte Brücke in Baranowitschi" showing the blown-up iron railway footbridge in Baranavichy (1916–1918). Collection of the Baranavichy Museum of Local Lore.',
		'description_be': 'Нямецкая фотапаштоўка Першай сусветнай вайны «Die gesprengte Brücke in Baranowitschi» (падарваны пешаходны мост у Баранавічах, 1916–1918). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Немецкая фотооткрытка Первой мировой войны «Die gesprengte Brücke in Baranowitschi» (взорванный мост в Барановичах, 1916–1918). Из собрания Барановичского краеведческого музея.',
		'categories': ('Postcards of Belarus', 'Baranavičy', 'Belarus in World War I', 'World War I postcards'),
	},
	{
		'slug': 'otkritka-baranovichi',
		'filename': 'Baranavichy - Early street view postcard (1910-1912) - Baranavichy Museum.jpg',
		'anon_country': 'BY',
		'allow_anon': True,
		'author_wikitext': 'Published by P. M. Stationery Shop (Baranavichy); photographer {{unknown|author}}',
		'date_wikitext': '{{other date|between|1910|1912}}',
		'description_en': 'Historic postcard "Baranavichy" depicting a quiet tree-lined street and wooden houses in early 20th-century Baranavichy (1910–1912). Collection of the Baranavichy Museum of Local Lore.',
		'description_be': 'Гістарычная паштоўка «Баранавічы» з відам вуліцы горада (1910–1912). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Историческая открытка «Барановичи» (издание П. М. Писчебумажного магазина, 1910–1912). Из собрания Барановичского краеведческого музея.',
		'categories': ('Postcards of Belarus', 'Baranavičy'),
	},
	{
		'slug': 'otkritka-aranowiczeul-prez-g-narutowicza',
		'filename': 'Baranavichy - Prezydent Gabriel Narutowicz Street postcard (1921-1929) - Baranavichy Museum.jpg',
		'anon_country': 'EU',
		'allow_anon': True,
		'author_wikitext': 'Published by M. Litvak (Baranowicze); photographer {{unknown|author}}',
		'date_wikitext': '{{other date|between|1921|1929}}',
		'description_en': 'Interwar Polish-era postcard "Baranowicze. Ul. Prez. G. Narutowicza" showing street facades and horse-drawn cabs (1921–1929). Collection of the Baranavichy Museum of Local Lore.',
		'description_be': 'Міжваенная паштоўка «Baranowicze. Ul. Prez. G. Narutowicza» (1921–1929). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Межвоенная открытка «Baranowicze. Ul. Prez. G. Narutowicza» (издание М. Литвака, 1921–1929). Из собрания Барановичского краеведческого музея.',
		'categories': ('Postcards of Belarus', 'Baranavičy'),
	},
	{
		'slug': 'fotootkritka-aranowitschi-soldatenheim',
		'filename': 'Baranavichy - German WWI Soldatenheim postcard (1917) - Baranavichy Museum.jpg',
		'anon_country': 'EU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1917',
		'description_en': 'World War I German photographic postcard "Baranowitschi. Soldatenheim" depicting soldiers gathered outside the German soldiers club in occupied Baranavichy (1917). Collection of the Baranavichy Museum of Local Lore.',
		'description_be': 'Нямецкая фотапаштоўка Першай сусветнай вайны «Baranowitschi. Soldatenheim» (Баранавічы, 1917). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Немецкая фотооткрытка Первой мировой войны «Baranowitschi. Soldatenheim» (Барановичи, 1917). Из собрания Барановичского краеведческого музея.',
		'categories': ('Postcards of Belarus', 'Baranavičy', 'Belarus in World War I', 'World War I postcards'),
	},
	{
		'slug': 'moskovsko-brestskaja-zhel-doroga-serdechniji-privt-s-dorogi',
		'filename': 'Moscow-Brest Railway souvenir route map and station views postcard (1910-1912) - Baranavichy Museum.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1910|1912}}',
		'description_en': 'Multi-view souvenir postcard "Moscow–Brest Railway. Warm Greetings from the Road!" featuring route map from Moscow through Smolensk, Minsk, and Baranavichy to Brest (1910–1912). Collection of the Baranavichy Museum of Local Lore.',
		'description_be': 'Сувенірная паштоўка «Маскоўска-Брэсцкая чыгунка. Сардэчнае прывітанне з дарогі!» з картай маршруту і відамі станцый (1910–1912). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Сувенирная открытка «Московско-Брестская жел. дорога. Сердечный Привѣтъ съ дороги!» с картой линии и видами станций (1910–1912). Из собрания Барановичского краеведческого музея.',
		'categories': ('Postcards of Belarus', 'Rail transport in Belarus', 'Baranavičy'),
	},
	{
		'slug': 'uberrestn-vom-ehemaligen-russichen-hauptkuartier-in-baranowitschi',
		'filename': 'Baranavichy - Ruins of the former Russian Imperial Stavka Headquarters WWI postcard (1916) - Baranavichy Museum.jpg',
		'anon_country': 'EU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1916',
		'description_en': 'World War I photographic postcard "Überreste vom ehemaligen russischen Hauptquartier in Baranowitschi" showing burned brick chimneys of the former Russian Stavka headquarters in Baranavichy (1916). Collection of the Baranavichy Museum of Local Lore.',
		'description_be': 'Фотапаштоўка Першай сусветнай вайны «Рэшткі былой расійскай Стаўкі ў Баранавічах» (1916). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Фотооткрытка Первой мировой войны «Überreste vom ehemaligen russischen Hauptquartier in Baranowitschi» (руины бывшей Ставки в Барановичах, 1916). Из собрания Барановичского краеведческого музея.',
		'categories': ('Postcards of Belarus', 'Baranavičy', 'Belarus in World War I', 'World War I postcards'),
	},
	{
		'slug': 'friedhofs-kapelle-in-baranowitschi',
		'filename': 'Baranavichy - Wooden Cemetery Chapel Friedhofs Kapelle in Baranowitschi WWI postcard (1916) - Baranavichy Museum.jpg',
		'anon_country': 'EU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1916',
		'description_en': 'World War I German graphic postcard "Friedhofs Kapelle in Baranowitschi" depicting the wooden cemetery chapel in Baranavichy in winter (1916). Collection of the Baranavichy Museum of Local Lore.',
		'description_be': 'Мастацкая паштоўка Першай сусветнай вайны «Friedhofs Kapelle in Baranowitschi» (могілкавая капліца ў Баранавічах, 1916). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Художественная открытка Первой мировой войны «Friedhofs Kapelle in Baranowitschi» (кладбищенская часовня в Барановичах, 1916). Из собрания Барановичского краеведческого музея.',
		'categories': ('Postcards of Belarus', 'Baranavičy', 'Belarus in World War I', 'World War I postcards'),
	},
	{
		'slug': 'otkritka-baranovichi-vokzal-polessk-zh-d',
		'filename': 'Baranavichy - Polesia Railways Station platform view postcard (1914-1915) - Baranavichy Museum.jpg',
		'anon_country': 'BY',
		'allow_anon': True,
		'author_wikitext': 'Published by P. M. Stationery Shop (Baranavichy); photographer {{unknown|author}}',
		'date_wikitext': '{{other date|between|1914|1915}}',
		'description_en': 'Historic postcard "Baranavichy. Polesia Railways Station" showing the track-side facade and wooden canopies (1914–1915). Collection of the Baranavichy Museum of Local Lore.',
		'description_be': 'Гістарычная паштоўка «Баранавічы. Вакзал Палескіх чыгунак» (1914–1915). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Историческая открытка «Барановичи. Вокзалъ Полесск. ж. д.» (1914–1915). Из собрания Барановичского краеведческого музея.',
		'categories': ('Postcards of Belarus', 'Baranavičy', 'Rail transport in Belarus'),
	},
	{
		'slug': 'fotootkritka-ahnhof-von-aranowitschi',
		'filename': 'Baranavichy - Bahnhof von Baranowitschi WWI German photographic postcard (1916) - Baranavichy Museum.jpg',
		'anon_country': 'EU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1916',
		'description_en': 'World War I German photographic postcard "Bahnhof von Baranowitschi" showing the railway station and water tower during German occupation (1916). Collection of the Baranavichy Museum of Local Lore.',
		'description_be': 'Нямецкая фотапаштоўка Першай сусветнай вайны «Bahnhof von Baranowitschi» (вакзал у Баранавічах, 1916). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Немецкая фотооткрытка Первой мировой войны «Bahnhof von Baranowitschi» (вокзал в Барановичах, 1916). Из собрания Барановичского краеведческого музея.',
		'categories': ('Postcards of Belarus', 'Baranavičy', 'Rail transport in Belarus', 'Belarus in World War I', 'World War I postcards'),
	},
	# --- Minsk (8 postcards) ---
	{
		'slug': 'pashtoka-minsk-upravlene-lib---rom-zhd',
		'filename': 'Minsk - Administration Building of the Libau-Romny Railway postcard (1914-1917) - Minsk Regional Museum.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1914|1917}}',
		'description_en': 'Historic postcard "Minsk. Administration of the Libau–Romny Railway" (1914–1917). Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Гістарычная паштоўка «Мінск. Кіраўніцтва Лібава-Роменскай чыгункі» (1914–1917). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Историческая открытка «Минскъ. Управленіе Либ.-Ром. ж.д.» (1914–1917). Из собрания Минского областного краеведческого музея.',
		'categories': ('Postcards of Minsk', 'Minsk in the 1910s', 'Rail transport in Belarus'),
	},
	{
		'slug': 'pashtoka-mnsk-kafedralni-kascel',
		'filename': 'Minsk - Entry of German troops before Cathedral of the Blessed Virgin Mary WWI postcard (1918) - Maksim Bahdanovich Museum.jpg',
		'anon_country': 'EU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1918',
		'description_en': 'Historic 1918 German postcard "Einzug der deutschen Truppen in Minsk — Gouvernements-Gebäude — Katholische Kathedrale" showing German troops on Freedom Square in Minsk before the Archcathedral of the Blessed Virgin Mary. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Гістарычная нямецкая паштоўка 1918 года «Уваход нямецкіх войск у Мінск» на плошчы Свабоды перад архікафедральным касцёлам Найсвяцейшай Дзевы Марыі. Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Историческая немецкая открытка 1918 года «Einzug der deutschen Truppen in Minsk» (вход немецких войск в Минск перед кафедральным костёлом на площади Свободы). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Postcards of Minsk', 'Minsk in the 1910s', 'Archcathedral of Name of the Blessed Virgin Mary, Minsk', 'Svabody Square, Minsk', 'Belarus in World War I'),
	},
	{
		'slug': 'pashtoka-mensk-klnka-nervovih-hvarob',
		'filename': 'Minsk - Clinic of Nervous Diseases postcard (1918) - Maksim Bahdanovich Museum.jpg',
		'anon_country': 'EU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1918',
		'description_en': 'Historic 1918 postcard depicting the Clinic of Nervous Diseases in Minsk. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Гістарычная паштоўка 1918 года «Менск. Клініка нэрвовых хвароб». Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Историческая открытка 1918 года «Менск. Клиника нервных болезней». Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Postcards of Minsk', 'Minsk in the 1910s'),
	},
	{
		'slug': 'pashtoka-mensk-nzhn-rinak',
		'filename': 'Minsk - Lower Market Nizhni Rynak outdoor stalls postcard (1918) - Maksim Bahdanovich Museum.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1918',
		'description_en': 'Historic 1918 postcard depicting traders and shoppers at Minsk Lower Market (Nizhni Rynak). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Гістарычная паштоўка 1918 года «Менск. Ніжні рынак». Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Историческая открытка 1918 года «Минск. Нижний рынок». Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Postcards of Minsk', 'Minsk in the 1910s'),
	},
	{
		'slug': 'pashtoka-na-r-svslachi',
		'filename': 'Svislach River rural crossing in Minsk region postcard (1918) - Maksim Bahdanovich Museum.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1918',
		'description_en': 'Historic 1918 postcard "On the Svislach River" showing peasants along the shallow river bend near Minsk. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Гістарычная паштоўка 1918 года «На рацэ Свіслачы». Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Историческая открытка 1918 года «На р. Свислочи». Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Postcards of Belarus', 'Svislač River', 'Minsk in the 1910s'),
	},
	{
		'slug': 'pashtoka-minsk-parade-auf-dem-freiheitsplatz-vor-generalfeldmarschall-von-falkenhayn',
		'filename': 'Minsk - Parade on Freedom Square before General Erich von Falkenhayn postcard (1918) - Maksim Bahdanovich Museum.jpg',
		'anon_country': 'EU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1918',
		'description_en': 'Historic 1918 German postcard "Minsk, Parade auf dem Freiheitsplatz vor Generalfeldmarschall von Falkenhayn" depicting German military review on Freedom Square in Minsk. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Гістарычная нямецкая паштоўка 1918 года «Мінск. Парад на плошчы Свабоды перад генералам фон Фалькенгайнам». Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Историческая немецкая открытка 1918 года «Minsk, Parade auf dem Freiheitsplatz vor Generalfeldmarschall von Falkenhayn» (парад на площади Свободы в Минске). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Postcards of Minsk', 'Minsk in the 1910s', 'Svabody Square, Minsk', 'Belarus in World War I'),
	},
	{
		'slug': 'pashtoka-kosciol-w-minsku-guernialnym',
		'filename': 'Minsk - Consecration of Church of Saints Simon and Helena 21 November 1910 commemorative postcard - Hrodna Museum of the History of Religion.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1910-11-21',
		'description_en': 'Commemorative postcard "Pamiątka poświęcenia kościoła św. św. Symeona i Heleny w Mińsku d. 21 listopada 1910 roku" marking the consecration of the Red Church in Minsk (1910). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Памятная паштоўка да асвячэння касцёла Святых Сымона і Алены (Чырвонага касцёла) у Мінску 21 лістапада 1910 года. Зборы Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Памятная открытка к освящению костёла Святых Симеона и Елены (Красного костёла) в Минске 21 ноября 1910 года. Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Postcards of Minsk', 'Church of Saints Simon and Helena, Minsk', 'Minsk in the 1910s'),
	},
	{
		'slug': 'pashtoka-kosciol-w-minsku-guernialnym-2',
		'filename': 'Minsk - Church of Saints Simon and Helena Red Church color postcard (1914) - Hrodna Museum of the History of Religion.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1914',
		'description_en': 'Color architectural postcard depicting the Church of Saints Simon and Helena (Red Church) in Minsk (1914). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Каляровая архітэктурная паштоўка з відам касцёла Святых Сымона і Алены (Чырвонага касцёла) у Мінску (1914). Зборы Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Цветная открытка с видом костёла Святых Симеона и Елены (Красного костёла) в Минске (1914). Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Postcards of Minsk', 'Church of Saints Simon and Helena, Minsk', 'Minsk in the 1910s'),
	},
	# --- Hrodna (6 postcards) ---
	{
		'slug': 'pashtoka-grodno-3',
		'filename': 'Hrodna - Cathedral of the Intercession of the Theotokos WWI postcard (1915-1916) - Maksim Bahdanovich Museum.jpg',
		'anon_country': 'EU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1915|1916}}',
		'description_en': 'World War I German postcard "Grodno" depicting the Cathedral of the Intercession of the Theotokos in Hrodna (1915–1916). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Нямецкая паштоўка Першай сусветнай вайны «Grodno» з відам Свята-Пакроўскага кафедральнага сабора ў Гродне (1915–1916). Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Немецкая открытка Первой мировой войны «Grodno» с видом Свято-Покровского кафедрального собора в Гродно (1915–1916). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Postcards of Hrodna', 'Church of the Pokrov in Hrodna', 'Hrodna in the 1910s'),
	},
	{
		'slug': 'pashtoka-grodnoparadeplatz-und-russische-kirche-soor',
		'filename': 'Hrodna - Paradeplatz and Saint Sophia Cathedral Sobor postcard (1915-1918) - Maksim Bahdanovich Museum.jpg',
		'anon_country': 'EU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1915|1918}}',
		'description_en': 'World War I German postcard "Grodno. Paradeplatz und russische Kirche. Sobor" depicting the former Saint Sophia Cathedral (Fara Witolda) and central square in Hrodna (1915–1918). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Нямецкая паштоўка Першай сусветнай вайны «Grodno. Paradeplatz und russische Kirche. Sobor» з відам Сафійскага сабора (Фары Вітаўта) у Гродне (1915–1918). Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Немецкая открытка Первой мировой войны «Grodno. Paradeplatz und russische Kirche. Sobor» с видом Софийского собора (Фары Витовта) в Гродно (1915–1918). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Postcards of Hrodna', 'Hrodna in the 1910s', 'Hrodna'),
	},
	{
		'slug': 'pashtoka-grodno-kirche-4',
		'filename': 'Hrodna - Cathedral of Saint Francis Xavier hand-colored postcard (1919) - Maksim Bahdanovich Museum.jpg',
		'anon_country': 'EU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1919-06-26',
		'description_en': 'Hand-colored historic postcard "Grodno. Kirche" showing the Baroque facade of the Cathedral of Saint Francis Xavier in Hrodna (1919). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Расфарбаваная паштоўка 1919 года з відам Фарнага касцёла Святога Францішка Ксаверыя ў Гродне. Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Раскрашенная открытка 1919 года «Grodno. Kirche» с видом кафедрального костёла Святого Франциска Ксаверия в Гродно. Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Postcards of Hrodna', 'Church of Saint Francis Xavier, Hrodna', 'Hrodna in the 1910s'),
	},
	{
		'slug': 'pashtoka-grodno-kirche-2',
		'filename': 'Hrodna - Bernardine Church of the Finding of the Holy Cross WWI postcard (1914-1918) - Maksim Bahdanovich Museum.jpg',
		'anon_country': 'EU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1914|1918}}',
		'description_en': 'World War I postcard "Grodno — Kirche" depicting the Bernardine Church of the Finding of the Holy Cross in Hrodna (1914–1918). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Паштоўка Першай сусветнай вайны «Grodno — Kirche» з відам Бернардзінскага касцёла ў Гродне (1914–1918). Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Открытка Первой мировой войны «Grodno — Kirche» с видом Бернардинского костёла в Гродно (1914–1918). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Postcards of Hrodna', 'Hrodna in the 1910s', 'Hrodna'),
	},
	{
		'slug': 'pashtoka-grodno-deutsche-kirche',
		'filename': 'Hrodna - Evangelical Lutheran Church Grodno Deutsche Kirche postcard (1915) - Hrodna Museum of the History of Religion.jpg',
		'anon_country': 'EU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1915',
		'description_en': 'Historic 1915 German postcard "Grodno. Deutsche Kirche" depicting the Neo-Gothic Evangelical Lutheran Church of Saint John in Hrodna. Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Нямецкая паштоўка 1915 года «Grodno. Deutsche Kirche» з відам Лютэранскай кірхі Святога Яна ў Гродне. Зборы Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Немецкая открытка 1915 года «Grodno. Deutsche Kirche» с видом лютеранской кирхи Святого Иоанна в Гродно. Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Postcards of Hrodna', 'Lutheran church in Hrodna', 'Hrodna in the 1910s'),
	},
	{
		'slug': 'pashtoka-grodno-swiatynia-po-azyljanska-na-kolozy-xi-xii-wiek',
		'filename': 'Hrodna - Kalozha Church of Saints Boris and Gleb postcard (1927) - Hrodna Museum of the History of Religion.jpg',
		'anon_country': 'EU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1927',
		'description_en': 'Interwar Polish postcard "Grodno. Świątynia po-bazyljańska na Kołoży (XI–XII wiek)" showing the 12th-century Kalozha Church in Hrodna (1927). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Міжваенная паштоўка 1927 года з відам Барысаглебскай (Каложскай) царквы XII ст. у Гродне. Зборы Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Межвоенная открытка 1927 года с видом Борисоглебской (Коложской) церкви XII в. в Гродно. Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Postcards of Hrodna', 'Kaloža Church', 'Hrodna'),
	},
	# --- Vileyka (3 postcards) ---
	{
		'slug': 'otkrytka-vileika-vid-vileiskago-kostela',
		'filename': 'Vileyka - Church of the Exaltation of the Holy Cross postcard (1918) - Vileyka Museum.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1918',
		'description_en': 'Historic 1918 postcard "Vileyka. View of the Catholic Church" depicting the newly completed Neo-Gothic Church of the Exaltation of the Holy Cross in Vileyka. Collection of the Vileyka Museum of Local Lore.',
		'description_be': 'Гістарычная паштоўка 1918 года «Вілейка. Від Вілейскага касцёла Узвіжання Святога Крыжа». Зборы Вілейскага краязнаўчага музея.',
		'description_ru': 'Историческая открытка 1918 года «Вилейка. Видъ Вилейскаго костёла». Из собрания Вилейского краеведческого музея.',
		'categories': ('Postcards of Belarus', 'Viliejka'),
	},
	{
		'slug': 'otkrytka-gorod-vileika-vid-mariinskoi-tcerkvi',
		'filename': 'Vileyka - Church of Saint Mary of Egypt postcard (1918) - Vileyka Museum.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1918',
		'description_en': 'Historic 1918 postcard "Town of Vileyka. View of Saint Mary Church" depicting the Orthodox Church of Saint Mary of Egypt in Vileyka. Collection of the Vileyka Museum of Local Lore.',
		'description_be': 'Гістарычная паштоўка 1918 года «Горад Вілейка. Від Марыінскай царквы». Зборы Вілейскага краязнаўчага музея.',
		'description_ru': 'Историческая открытка 1918 года «Городъ Вилейка. Видъ Маріинской церкви». Из собрания Вилейского краеведческого музея.',
		'categories': ('Postcards of Belarus', 'Viliejka'),
	},
	{
		'slug': 'otkrytka-zhelznodorozhnaia-stantciia-vileika-9-sentiabria-1918-goda',
		'filename': 'Vileyka - Railway Station and water tower postcard (9 September 1918) - Vileyka Museum.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1918-09-09',
		'description_en': 'Historic postcard "Vileyka Railway Station, 9 September 1918" depicting the railway station building and water tower in Vileyka. Collection of the Vileyka Museum of Local Lore.',
		'description_be': 'Гістарычная паштоўка «Чыгуначная станцыя Вілейка. 9 верасня 1918 года». Зборы Вілейскага краязнаўчага музея.',
		'description_ru': 'Историческая открытка «Железнодорожная станція Вилейка. 9 сентября 1918 года». Из собрания Вилейского краеведческого музея.',
		'categories': ('Postcards of Belarus', 'Viliejka', 'Rail transport in Belarus'),
	},
	# --- Gomel, Vitebsk, Navahrudak, Hlybokaye, Maladzyechna, Svitiaz, Novy Dvor (8 postcards) ---
	{
		'slug': 'pochtovaja-kartochka-gomel-zamkovaja-i-vokzal',
		'filename': 'Gomel - Zamkovaya Street and Railway Station postcard (1917) - Gomel Palace and Park Ensemble.jpg',
		'image_url': 'https://cdn.dkmf.by/Catalog/780F1186-BE45-4421-8376-A82A52BA2350/856b22b6-5c0a-4940-9db3-395b3c037f18.JPG',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1917',
		'description_en': 'Historic pre-revolutionary postcard "Gomel. Zamkovaya Street and Railway Station" showing pedestrians and brick merchant buildings along Zamkovaya Street leading to Gomel station (1917). Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Гістарычная паштоўка «Гомель. Замкавая вуліца і Вакзал» (1917). Зборы Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Историческая открытка «Гомель. Замковая и Вокзалъ» (1917). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Postcards of Gomel', 'Gomel', 'Rail transport in Belarus'),
	},
	{
		'slug': 'kartka-pashtovaja-vitebsk---vitesk-17-obzchji-vid-na-gorod-ot-uspenskoji-gori',
		'filename': 'Vitebsk - General view of the city from Assumption Hill postcard No. 17 (1917) - Minsk Regional Museum.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1917',
		'description_en': 'Historic postcard "Vitebsk No. 17. General view of the city from Assumption Hill" (1917). Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Гістарычная паштоўка «Віцебск. № 17. Агульны від горада з Успенскай гары» (1917). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Историческая открытка «Витебскъ — Vitebsk. № 17. Общій видъ на городъ отъ Успенской горы» (1917). Из собрания Минского областного краеведческого музея.',
		'categories': ('Postcards of Viciebsk', 'Viciebsk'),
	},
	{
		'slug': 'pashtoka-235',
		'filename': 'Vitebsk - General view of the city and Western Dvina bridge postcard No. 18 (1917) - National Historical Museum of Belarus.jpg',
		'anon_country': 'RU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1917',
		'description_en': 'Historic postcard "Vitebsk No. 18. General view of the city" showing the steel arch bridge across the Western Dvina River (Moscow, 1917). Collection of the National Historical Museum of the Republic of Belarus.',
		'description_be': 'Гістарычная паштоўка «Віцебск. № 18. Агульны від горада» з відам моста праз Заходнюю Дзвіну (1917). Зборы Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'description_ru': 'Историческая открытка «Витебскъ — Vitebsk. № 18. Общій видъ города» с видом моста через Западную Двину (Москва, 1917). Из собрания Национального исторического музея Республики Беларусь.',
		'categories': ('Postcards of Viciebsk', 'Viciebsk', 'Daugava'),
	},
	{
		'slug': 'pashtoka-novogrudok-bazarnaja-plozchad',
		'filename': 'Navahrudak - Market Square Rynek postcard No. 4 (1916) - Maksim Bahdanovich Museum.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1916',
		'description_en': 'Historic bilingual Russian–Polish postcard "No. 4. Navahrudak. Market Square / Nowogródek. Rynek" (1916). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Гістарычная паштоўка «№ 4. Навагрудак. Базарная плошча / Nowogródek. Rynek» (1916). Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Историческая открытка «№ 4. Новогрудокъ. Базарная площадь / Nowogródek. Rynek» (1916). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Postcards of Belarus', 'Navahrudak'),
	},
	{
		'slug': 'pashtouka-tcarkounaia-ploshcha',
		'filename': 'Hlybokaye - Church Square reflected in lake hand-colored postcard (1908-1915) - Hlybokaye Museum.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1908|1915}}',
		'description_en': 'High-resolution hand-colored historic postcard "Church Square. Town of Hlybokaye" showing the Baroque twin-towered Nativity of the Virgin church reflected in Lake Kahalnaye (1908–1915). Collection of the Hlybokaye Historical and Ethnographic Museum.',
		'description_be': 'Расфарбаваная гістарычная паштоўка «Царкоўная плошча. Мястэчка Глыбокае» з адлюстраваннем храма ў возеры Кагальным (1908–1915). Зборы Глыбоцкага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Раскрашенная историческая открытка «Церковная площадь. Местечко Глубокое» (1908–1915). Из собрания Глубокского историко-этнографического музея.',
		'categories': ('Postcards of Belarus', 'Hlybokaje'),
	},
	{
		'slug': 'pashtouka-peasants-homes-in-molodetshno',
		'filename': 'Maladzyechna - Peasants homes in Molodetshno photographic postcard (1920-1929) - Minsk Regional Museum.jpg',
		'anon_country': 'EU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1920|1929}}',
		'description_en': 'High-resolution historic postcard "Peasants homes in Molodetshno" depicting traditional Belarusian wooden farmsteads in Maladzyechna (1920–1929). Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Гістарычная паштоўка «Сялянскія хаты ў Маладзечне» (1920–1929). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Историческая открытка «Peasants homes in Molodetshno» (крестьянские дома в Молодечно, 1920–1929). Из собрания Минского областного краеведческого музея.',
		'categories': ('Postcards of Belarus', 'Maladziečna'),
	},
	{
		'slug': 'pashtoka-vozera-svcjaz',
		'filename': 'Lake Svitiaz horses watering at shoreline postcard (1921-1930) - Maksim Bahdanovich Museum.jpg',
		'anon_country': 'EU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1921|1930}}',
		'description_en': 'Historic 1920s postcard depicting Lake Svitiaz in western Belarus with horses along the forest shoreline (1921–1930). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Гістарычная паштоўка 1920-х гадоў з відам возера Свіцязь (1921–1930). Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Историческая открытка 1920-х годов с видом озера Свитязь (1921–1930). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Postcards of Belarus', 'Historical images of Śviciaź Lake'),
	},
	{
		'slug': 'pashtoka-sauhoz-novi-dvor-ine-ache-dans-un-ien-nationalise',
		'filename': 'Savkhoz Novy Dvor BSSR hotbed vegetable frames postcard (1921-1930) - Maksim Bahdanovich Museum.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1921|1930}}',
		'description_en': 'Bilingual Belarusian–French Soviet postcard "Саўхоз «Новы двор» / Une bâche dans un bien nationalisé" depicting hotbed frames at Novy Dvor state farm in the BSSR (1921–1930). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Двухмоўная беларуска-французская паштоўка 1920-х гадоў «Саўхоз «Новы двор»» (парнікі ў БССР, 1921–1930). Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Двуязычная белорусско-французская открытка 1920-х годов «Саўхоз «Новы двор»» (парники в БССР, 1921–1930). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Postcards of Belarus', 'Minsk'),
	},
	# --- Belarusian Literary & Ethnographic Postcards (5) ---
	{
		'slug': 'pashtoka-belaruskaja-zhnjaja',
		'filename': 'Belarusian reaper holding wheat sheaf postcard (1918) - Maksim Bahdanovich Museum.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1918',
		'description_en': 'Historic 1918 Belarusian ethnographic postcard "Belarusian Reaper" depicting a young woman in traditional folk dress holding a sheaf of grain. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Гістарычная этнаграфічная паштоўка 1918 года «Беларуская жняя». Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Историческая этнографическая открытка 1918 года «Беларуская жняя». Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Postcards of Belarus',),
	},
	{
		'slug': 'pashtoka-pranciszek-ohuszewicz',
		'filename': 'Francisak Bahusevic Lacinka portrait postcard (1906) - Maksim Bahdanovich Museum.jpg',
		'anon_country': 'BY',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1906',
		'description_en': 'Rare 1906 Belarusian Lacinka portrait postcard of poet Francišak Bahuševič (1840–1900), founder of modern Belarusian literature. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Рэдкая беларуская паштоўка лацінкай 1906 года з партрэтам класіка беларускай літаратуры Францішка Багушэвіча. Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Редкая белорусская открытка латиницей 1906 года с портретом классика белорусской литературы Франтишка Богушевича. Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Postcards of Belarus', 'Francišak Bahuševič', 'Belarusian literature'),
	},
	{
		'slug': 'pashtoka-prancshek--bohushevich',
		'filename': 'Francisak Bahusevic Cyrillic portrait postcard (1921-1930) - Maksim Bahdanovich Museum.jpg',
		'anon_country': 'EU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1921|1930}}',
		'description_en': 'Interwar Belarusian Cyrillic portrait postcard of poet Francišak Bahuševič ("Пранцішэк Богушэвіч", 1921–1930). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Міжваенная беларуская паштоўка кірыліцай з партрэтам Францішка Багушэвіча (1921–1930). Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Межвоенная белорусская открытка с портретом Франтишка Богушевича (1921–1930). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Postcards of Belarus', 'Francišak Bahuševič', 'Belarusian literature'),
	},
	{
		'slug': 'pashtoka-janka-luchina--van-nesluhosk',
		'filename': 'Janka Lucyna portrait and poem Rodnaj staroncy postcard (1921-1930) - Maksim Bahdanovich Museum.jpg',
		'anon_country': 'EU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1921|1930}}',
		'description_en': 'Interwar Belarusian literary postcard featuring a portrait of poet Janka Łučyna (Ivan Niesłuchoŭski, 1851–1897) and his poem "Rodnaj staroncy" (1921–1930). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Міжваенная беларуская літаратурная паштоўка з партрэтам Янкі Лучыны (Івана Неслухоўскага) і вершам «Роднай старонцы» (1921–1930). Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Межвоенная белорусская литературная открытка с портретом Янки Лучины (Ивана Неслуховского) и стихотворением «Роднай старонцы» (1921–1930). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Postcards of Belarus', 'Janka Łučyna', 'Belarusian literature'),
	},
	{
		'slug': 'pashtoka-wiaskowaja-aa-s-tryuzkou',
		'filename': 'Belarusian peasant woman from Trybuzhki Slonim County ethnographic postcard (1921-1930) - Maksim Bahdanovich Museum.jpg',
		'anon_country': 'EU',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1921|1930}}',
		'description_en': 'Bilingual Lacinka–Cyrillic ethnographic postcard "Wiaskowaja baba z Trybužkoŭ (Hrodz. hub., Słonim. paw.)" depicting a peasant woman from Slonim County in winter dress (1921–1930). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Беларуская этнаграфічная паштоўка «Вясковая баба з Трыбужкоў (Гродз. губ., Слонім. пав.)» (1921–1930). Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Белорусская этнографическая открытка «Вясковая баба з Трыбужкоў (Гродненская губ., Слонимский уезд)» (1921–1930). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Postcards of Belarus',),
	},
]


def main() -> None:
	'''Dry-run verify or upload all 58 Batch 28 Belarusian historic postcards and audit.'''
	dry_run = '--dry-run' in sys.argv
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	base_dir = Path('downloads/batch28_29_gp')
	receipts_path = Path('batch28_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists() and not dry_run:
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_slugs = {r['slug'] for r in receipts if r.get('status') in ('uploaded', 'duplicate_sha1')}

	# Pre-verify all target categories exist and are not redirects.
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
		raise RuntimeError(f'Invalid categories in Batch 28: {bad_cats}')

	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for idx, spec in enumerate(ITEMS, start=1):
		slug = spec['slug']
		fname = spec['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate filename in Batch 28: {fname}')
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
			anonymous_published_country=spec['anon_country'],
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
			image_url=spec.get('image_url') or rec.image_urls[0],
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

		summary = f'Upload public domain pre-1931 Belarusian historic postcard from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
		print(f'BATCH 28 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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

	print(f'BATCH 28 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)
	if bad or redlinks:
		raise SystemExit(1)


if __name__ == '__main__':
	main()
