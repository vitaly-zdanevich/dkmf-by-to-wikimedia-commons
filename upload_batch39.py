'''Upload Batch 39: 18 visually verified, frame-cropped 2D Belarusian regional icons and 19th-century portrait painting.

Combines 18 pre-1901 flat 2D museum paintings and icons from five Belarusian museums:
- National Polotsk Historical and Cultural Museum-Reserve (11 icons, 1743-1900, including
  1743 Ascension of Christ, 1750 St. Nicholas, 1796 Presentation of Jesus at the Temple,
  1796 St. Anne/Mary/Child Jesus, 1796 St. Anthony of Padua, 1863 St. Alexander Nevsky,
  1900 Three Martyrs of Vilnius: Anthony, John, and Eustathius)
- Hrodna State Museum of the History of Religion (2 icons: 17th-18th c. St. Thecla and
  19th-c. St. Joseph with the Child Jesus)
- National Historical Museum of the Republic of Belarus (3 works: Zenon Lenski's 1880s
  portrait of grandmother Scholastica Karkazovich nee Uniechowska - a major resolution
  upgrade over Commons' 150x186 thumbnail, 1868 New Testament Trinity donated by
  Vasiliy Volotkovich, and a 19th-c. Uniate-tradition St. Nicholas with IHS monogram)
- F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions (1801-1850
  Great Martyr George with scenes of his life)
- Gomel Palace and Park Ensemble (19th-c. Synaxis of the Archangel Michael from Mikulichy,
  Brahin District)

Each image was visually inspected at full size and cleanly cropped inside any outer 3D frame
or studio backdrop so that only the flat 2D painted artwork remains under PD-Art. Every item
was checked against existing Wikimedia Commons files (skipping artworks where higher-res
Commons versions already exist) and verified public domain in both Belarus and the US.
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
	'Ленскі Зянон Аляксандравіч': 1927,
}


ITEMS: list[dict[str, Any]] = [
	{
		'slug': 'ikona-vmch-georgiji--so-scenami-zhitija',
		'filename': 'Icon of Great Martyr Saint George with Scenes of His Life (1801-1850) - Vetka Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1801|1850}}',
		'description_en': 'Belarusian icon of the Great Martyr Saint George standing in armor with scenes of his martyrdom (wheel torture on the left, beheading on the right), 1801-1850. Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions. Cropped from the catalog photograph to remove the outer studio margin.',
		'description_be': 'Абраз «Вялікамучанік Георгій са сцэнамі жыцця» (1801—1850). Зборы Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Икона «Великомученик Георгий со сценами жития» (1801—1850). Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('Icons of Belarus', '19th-century icons', 'Icons of Saint George', 'Vietka museum'),
		'use_artwork': True,
	},
	{
		'slug': 'ikona-sobor-arhistratiga-mihaila-3',
		'filename': 'Icon of the Synaxis of the Archangel Michael from Mikulichy, Brahin District (19th century) - Gomel Palace and Park Ensemble.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Belarusian icon of the Synaxis of the Archangel Michael, originally from the church in Mikulichy and later Ryzhkou, Brahin District (acquired 1988). Collection of the Gomel Palace and Park Ensemble. Cropped from the catalog photograph to remove the outer picture frame.',
		'description_be': 'Абраз «Сабор Архістратыга Міхаіла» (XIX ст.), паходзіць з царквы ў Мікулічах Брагінскага раёна. Зборы Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Собор Архистратига Михаила» (XIX в.), происходит из церкви в Микуличах Брагинского района. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons of Belarus', '19th-century icons', 'Icons of Saint Michael', 'Gomel Palace and Park Ensemble (museum)'),
		'use_artwork': True,
	},
	{
		'slug': 'abraz-svjati-mkalaji-cudatvorca-15',
		'filename': 'Icon of Saint Nicholas the Wonderworker (19th century) - Polotsk Museum-Reserve.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Belarusian painted icon of Saint Nicholas the Wonderworker blessing with his right hand. Collection of the National Polotsk Historical and Cultural Museum-Reserve. Cropped from the catalog photograph to remove the outer studio margin.',
		'description_be': 'Абраз «Святы Мікалай Цудатворца» (XIX ст.). Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Икона «Святой Николай Чудотворец» (XIX в.). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Icons of Belarus', '19th-century icons', 'Icons of Saint Nicholas', 'Polack National Historical and Cultural Museum-Reserve'),
		'use_artwork': True,
	},
	{
		'slug': 'abraz-svjatija-gannamarija--dzcja-sus',
		'filename': 'Icon of Saints Anne, Mary, and the Child Jesus (18th century) - Polotsk Museum-Reserve.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1701|1796}}',
		'description_en': '18th-century Belarusian baroque icon depicting Saint Anne with the Child Jesus holding a wreath of roses on her lap and the kneeling Virgin Mary (1701-1796). Collection of the National Polotsk Historical and Cultural Museum-Reserve. Cropped from the catalog photograph to remove the outer frame and studio margin.',
		'description_be': 'Абраз «Святыя Ганна, Марыя і дзіця Ісус» (XVIII ст., 1701—1796). Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Икона «Святые Анна, Мария и дитя Иисус» (XVIII в., 1701—1796). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Icons of Belarus', '18th-century icons', 'Madonna and Child with Saint Anne', 'Polack National Historical and Cultural Museum-Reserve'),
		'use_artwork': True,
	},
	{
		'slug': 'abraz-uvaskresenne-hristova-6',
		'filename': 'Icon of the Resurrection of Christ (1851-1899) - Polotsk Museum-Reserve.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1851|1899}}',
		'description_en': 'Second-half 19th-century Belarusian icon of the Resurrection of Christ (1851-1899). Collection of the National Polotsk Historical and Cultural Museum-Reserve. Cropped from the catalog photograph to remove the outer frame and studio margin.',
		'description_be': 'Абраз «Уваскрэсенне Хрыстова» (1851—1899). Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Икона «Воскресение Христово» (1851—1899). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Icons of Belarus', '19th-century icons', 'Icons of Resurrection of Christ', 'Polack National Historical and Cultural Museum-Reserve'),
		'use_artwork': True,
	},
	{
		'slug': 'abraz-mac-bozhaja-chvnskaja-mac-bozhaja-feadoraskaja-cuda-georgja-ab-zme-sabor-arhangela-mhala',
		'filename': 'Four-part icon of the Tikhvin and Feodorovskaya Theotokos, Saint George, and Synaxis of Archangel Michael (19th century) - Polotsk Museum-Reserve.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century four-part painted wooden panel icon depicting the Tikhvin and Feodorovskaya icons of the Theotokos (top), Saint George slaying the dragon (bottom left), and the Synaxis of Archangel Michael (bottom right). Collection of the National Polotsk Historical and Cultural Museum-Reserve. Cropped to remove the outer studio margin.',
		'description_be': 'Чатырохчасткавы абраз «Маці Божая Ціхвінская, Маці Божая Феадораўская, Цуда Георгія аб змеі, Сабор архангела Міхаіла» (XIX ст.). Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Четырёхчастная икона «Богоматерь Тихвинская, Богоматерь Феодоровская, Чудо Георгия о змие, Собор архангела Михаила» (XIX в.). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Icons of Belarus', '19th-century icons', 'Theotokos of Tikhvin', 'Icons of Saint George', 'Icons of Saint Michael', 'Polack National Historical and Cultural Museum-Reserve'),
		'use_artwork': True,
	},
	{
		'slug': 'abraz-svjatiji-velikji-knjaz-aleksandr-nevskji',
		'filename': 'Icon of Saint Grand Prince Alexander Nevsky (1863) - Polotsk Museum-Reserve.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1863',
		'description_en': 'Belarusian icon of Saint Grand Prince Alexander Nevsky wearing armor, an ermine-lined crimson mantle, and a crown (1863). Collection of the National Polotsk Historical and Cultural Museum-Reserve. Cropped from the catalog photograph to remove the outer frame and studio margin.',
		'description_be': 'Абраз «Святы Вялікі Князь Аляксандр Неўскі» (1863). Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Икона «Святой Великий Князь Александр Невский» (1863). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Icons of Belarus', '19th-century icons', 'Icons of Alexandr Nevsky', 'Polack National Historical and Cultural Museum-Reserve'),
		'use_artwork': True,
	},
	{
		'slug': 'null-1-2',
		'filename': 'Icon of the Presentation of Jesus at the Temple (18th century) - Polotsk Museum-Reserve.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1701|1796}}',
		'description_en': '18th-century Belarusian folk baroque multi-figure icon of the Presentation of Jesus at the Temple (1701-1796), depicting Saint Simeon holding the Child Jesus, the Virgin Mary, a maiden with sacrificial doves, and kneeling Prophetess Anna. Collection of the National Polotsk Historical and Cultural Museum-Reserve. Cropped from the catalog photograph to remove the outer frame and studio margin.',
		'description_be': 'Абраз «Стрэчанне» (XVIII ст., 1701—1796). Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Икона «Сретение» (XVIII в., 1701—1796). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Icons of Belarus', '18th-century icons', 'Presentation of Jesus Christ at the Temple', 'Polack National Historical and Cultural Museum-Reserve'),
		'use_artwork': True,
	},
	{
		'slug': 'voznesenie-hristovo',
		'filename': 'Icon of the Ascension of Christ (1743) - Polotsk Museum-Reserve.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1743',
		'description_en': 'Dated 1743 Belarusian two-tier icon of the Ascension of Christ, showing Christ ascending on clouds flanked by angels above the Virgin Mary and the Twelve Apostles. Collection of the National Polotsk Historical and Cultural Museum-Reserve. Cropped from the catalog photograph to remove the outer frame and studio margin.',
		'description_be': 'Абраз «Узнясенне Хрыстова» (1743). Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Икона «Вознесение Христово» (1743). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Icons of Belarus', '18th-century icons', 'Icons of the Ascension of Christ', 'Polack National Historical and Cultural Museum-Reserve'),
		'use_artwork': True,
	},
	{
		'slug': 'nikolaji-chudotvorec',
		'filename': 'Icon of Saint Nicholas the Wonderworker (1701-1750) - Polotsk Museum-Reserve.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1701|1750}}',
		'description_en': 'First-half 18th-century Belarusian full-length icon of Saint Nicholas the Wonderworker wearing a red phelonion and omophorion, holding the Gospel book (1701-1750). Collection of the National Polotsk Historical and Cultural Museum-Reserve. Cropped from the catalog photograph to remove the outer frame and studio margin.',
		'description_be': 'Абраз «Мікола Цудатворца» (1701—1750). Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Икона «Николай Чудотворец» (1701—1750). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Icons of Belarus', '18th-century icons', 'Icons of Saint Nicholas', 'Polack National Historical and Cultural Museum-Reserve'),
		'use_artwork': True,
	},
	{
		'slug': 'vilenskie-mucheniki',
		'filename': 'Icon of the Three Martyrs of Vilnius Anthony, John, and Eustathius (19th century) - Polotsk Museum-Reserve.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Belarusian icon of the Three Orthodox Martyrs of Vilnius — Saints Anthony, John, and Eustathius — standing beneath an oak tree holding crosses, with a dagger and chains at their feet. Collection of the National Polotsk Historical and Cultural Museum-Reserve. Cropped from the catalog photograph to remove the outer frame and studio margin.',
		'description_be': 'Абраз «Віленскія пакутнікі» (Антоній, Іаан і Еўстафій, XIX ст.). Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Икона «Виленские мученики» (Антоний, Иоанн и Евстафий, XIX в.). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Icons of Belarus', '19th-century icons', 'Anthony, John, and Eustathius', 'Polack National Historical and Cultural Museum-Reserve'),
		'use_artwork': True,
	},
	{
		'slug': 'svjatoji-antoniji-paduanskiji-s-rebenkom-iisusom',
		'filename': 'Icon of Saint Anthony of Padua with the Child Jesus (18th century) - Polotsk Museum-Reserve.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1701|1796}}',
		'description_en': '18th-century Belarusian icon of Saint Anthony of Padua in a Franciscan habit holding a blooming lily and a book bearing the Child Jesus (1701-1796). Collection of the National Polotsk Historical and Cultural Museum-Reserve. Cropped from the catalog photograph to remove the outer frame and studio margin.',
		'description_be': 'Абраз «Святы Антоній Падуанскі з дзіцём Ісусам» (XVIII ст., 1701—1796). Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Икона «Святой Антоний Падуанский с ребёнком Иисусом» (XVIII в., 1701—1796). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Icons of Belarus', '18th-century icons', 'Saint Anthony of Padua', 'Polack National Historical and Cultural Museum-Reserve'),
		'use_artwork': True,
	},
	{
		'slug': 'iisus-hristos-1',
		'filename': 'Icon of Jesus Christ Standing (19th century) - Polotsk Museum-Reserve.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Belarusian full-length icon of Jesus Christ giving a blessing. Collection of the National Polotsk Historical and Cultural Museum-Reserve. Cropped from the catalog photograph to remove the outer frame and studio margin.',
		'description_be': 'Абраз «Ісус Хрыстос» (XIX ст.). Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Икона «Иисус Христос» (XIX в.). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Icons of Belarus', '19th-century icons', 'Icons of Jesus Christ', 'Polack National Historical and Cultural Museum-Reserve'),
		'use_artwork': True,
	},
	{
		'slug': 'abraz-sviaty-iosif-z-dzitcem',
		'filename': 'Icon of Saint Joseph with the Child Jesus (19th century) - Hrodna Museum of the History of Religion.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Belarusian icon of Saint Joseph the Betrothed holding the hand of the young Child Jesus. Collection of the Hrodna State Museum of the History of Religion. Cropped from the catalog photograph to remove the outer picture frame.',
		'description_be': 'Абраз «Святы Іосіф з Дзіцем» (XIX ст.). Зборы Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Икона «Святой Иосиф с ребёнком» (XIX в.). Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Icons of Belarus', '19th-century icons', 'Saint Joseph and Jesus Christ as a child', 'Hrodna State Museum of the History of Religion'),
		'use_artwork': True,
	},
	{
		'slug': 'abraz-svjataja-teklja',
		'filename': 'Icon of Saint Thecla (17th-18th century) - Hrodna Museum of the History of Religion.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1601|1799}}',
		'description_en': '17th-18th century Belarusian baroque full-length icon of Saint Thecla holding a martyr palm branch with lions and wild beasts at her feet. Collection of the Hrodna State Museum of the History of Religion. Cropped from the catalog photograph to remove the outer picture frame.',
		'description_be': 'Абраз «Святая Тэкля» (XVII—XVIII стст.). Зборы Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Икона «Святая Фекла» (XVII—XVIII вв.). Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Icons of Belarus', '18th-century icons', 'Saint Thecla in art', 'Hrodna State Museum of the History of Religion'),
		'use_artwork': True,
	},
	{
		'slug': 'zhivaps-partret-babul-shalastik-karkazovch-z-rodu-unhoskh',
		'filename': 'Zenon Lenski - Portrait of Grandmother Scholastica Karkazovich nee Uniechowska (1880-1890) - National Historical Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Zenon Łęski}}',
		'date_wikitext': '{{other date|between|1880|1890}}',
		'description_en': 'Oil portrait by Belarusian-Polish painter Zenon Lenski (1864-1927) depicting his grandmother Scholastica Karkazovich nee Uniechowska with family coats of arms at upper right (1880-1890). Collection of the National Historical Museum of the Republic of Belarus. Cropped from the catalog photograph to remove the outer gilded frame.',
		'description_be': 'Зянон Ленскі (1864—1927). «Партрэт бабулі Схаластыкі Карказовіч з роду Уніхоўскіх» (1880—1890). Зборы Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'description_ru': 'Зенон Ленский (1864—1927). «Портрет бабушки Схоластики Карказович из рода Униховских» (1880—1890). Из собрания Национального исторического музея Республики Беларусь.',
		'categories': ('Zenon Łęski', '19th-century paintings from Belarus', '19th-century portrait paintings of women', 'Collections of the National Historical Museum of Belarus'),
		'use_artwork': True,
	},
	{
		'slug': 'abraz-troca-novazapavetnaja',
		'filename': 'Belarusian school icon of the New Testament Trinity donated by Vasiliy Volotkovich (1868) - National Historical Museum of Belarus.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1868',
		'description_en': 'Belarusian school icon of the New Testament Trinity dated 1868, bearing the donor inscription at bottom: "сію икону пожертвовал Василий Волоткович, 1868". Collection of the National Historical Museum of the Republic of Belarus. Cropped from the catalog photograph to remove the outer wooden frame.',
		'description_be': 'Абраз беларускай школы «Троіца Новазапаветная» з донарскім надпісам Васіля Валатковіча (1868). Зборы Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'description_ru': 'Икона белорусской школы «Троица Новозаветная» с вкладной надписью Василия Волотковича (1868). Из собрания Национального исторического музея Республики Беларусь.',
		'categories': ('Icons of Belarus', '19th-century icons', 'Icons of the Holy Trinity', 'Collections of the National Historical Museum of Belarus'),
		'use_artwork': True,
	},
	{
		'slug': 'abraz-svjati-mkola-6',
		'filename': 'Belarusian baroque icon of Saint Nicholas with IHS and Maria monograms (19th century) - National Historical Museum of Belarus.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Belarusian icon of Saint Nicholas wearing an episcopal mitre and holding a Gospel book with an IHS Christogram, flanked by Marian and IHS monograms reflecting the Uniate/baroque iconographic tradition. Collection of the National Historical Museum of the Republic of Belarus. Cropped from the catalog photograph to remove the outer border.',
		'description_be': 'Абраз «Святы Мікола» з манаграмамі IHS і Марыі (XIX ст.). Зборы Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'description_ru': 'Икона «Святой Николай» с монограммами IHS и Марии (XIX в.). Из собрания Национального исторического музея Республики Беларусь.',
		'categories': ('Icons of Belarus', '19th-century icons', 'Icons of Saint Nicholas', 'Collections of the National Historical Museum of Belarus'),
		'use_artwork': True,
	},
]


def main() -> None:
	'''Dry-run verify or upload Batch 39 (18 frame-cropped 2D Belarusian icons and portrait).'''
	dry_run = '--dry-run' in sys.argv
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		commons_site.login()

	receipts_path = Path('batch39_receipts.json')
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
		raise RuntimeError(f'Invalid categories in Batch 39: {bad_cats}')

	meta_dir = Path('downloads/batch39_regional_icons_art')
	img_dir = Path('downloads/batch39_cropped_2d')
	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for idx, spec in enumerate(ITEMS, start=1):
		slug = spec['slug']
		fname = spec['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate filename in Batch 39: {fname}')
		seen_filenames.add(fname)

		if not dry_run and slug in done_slugs:
			print(f'[{idx}/{total}] Already done: {slug}', flush=True)
			continue

		raw = json.loads((meta_dir / f'{slug}.json').read_text(encoding='utf-8'))
		rec = parse_exhibit_json(raw)
		local_img = img_dir / f'{slug}.jpg'
		img_bytes = local_img.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()

		decision = evaluate_rights(
			rec,
			visual_2d_verified=True,
			author_death_years=DEATH_YEARS,
			allow_anonymous_override=bool(spec.get('allow_anon', False)),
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
			use_artwork_template=bool(spec.get('use_artwork', False)),
		)

		if dry_run:
			tag = decision.license_wikitext.replace('\n', ' + ')
			print(f'[{idx}/{total}] DRY-RUN OK: {fname} | {tag}', flush=True)
			continue

		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{idx}/{total}] SKIP dup SHA-1 {slug}: {dups}', flush=True)
			receipts.append({'slug': slug, 'status': 'duplicate_sha1', 'existing': dups, 'sha1': sha1_hex})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			continue

		summary = f'Upload public domain 2D Belarusian museum icon/painting from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
		print(f'BATCH 39 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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

	print(f'BATCH 39 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)
	if bad or redlinks:
		raise SystemExit(1)


if __name__ == '__main__':
	main()
