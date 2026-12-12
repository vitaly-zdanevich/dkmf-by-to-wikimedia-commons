'''Upload curated, visually & legally verified Batch 21 (51 pre-1906 regional icons).

Completes 100% of visually verified flat 2D pre-1906 zhivopis across all Belarusian
regional museums on dkmf.by: Svislach Museum (15), Minsk Regional Museum in Maladzyechna (12),
Karelichy Museum (9), Lyuban Museum (8), Salihorsk Museum (3), Myadzyel Museum (2),
Iuye Museum of National Cultures (1), and Klieck Museum (1).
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
	# --- Svislach Historical and Local Lore Museum (15) ---
	{
		'slug': 'abraz-svjatija-4',
		'filename': 'Icon of Selected Saints in two tiers (1801-1830) - Svislach Museum.jpg',
		'date_wikitext': '{{other date|between|1801|1830}}',
		'description_en': 'Early 19th-century Orthodox icon of Selected Saints arranged in two registers (1801–1830). Collection of the Svislach Historical and Local Lore Museum.',
		'description_be': 'Абраз «Святыя» (1801–1830). Са збору Свіслацкага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Святые» (1801–1830). Из собрания Свислочского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Orthodox icons', 'Svislač'),
	},
	{
		'slug': 'abraz-svjatija',
		'filename': 'Multi-compartment icon of Selected Saints on dark wood (1801-1830) - Svislach Museum.jpg',
		'date_wikitext': '{{other date|between|1801|1830}}',
		'description_en': 'Early 19th-century multi-compartment Orthodox icon of Selected Saints painted on a recessed wooden panel (1801–1830). Collection of the Svislach Historical and Local Lore Museum.',
		'description_be': 'Абраз «Святыя» (1801–1830). Са збору Свіслацкага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Святые» (1801–1830). Из собрания Свислочского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Orthodox icons', 'Svislač'),
	},
	{
		'slug': 'abraz-mac-bozhaja-uladzmrskaja-13',
		'filename': 'Icon of Our Lady of Vladimir (1801-1830) - Svislach Museum.jpg',
		'date_wikitext': '{{other date|between|1801|1830}}',
		'description_en': 'Early 19th-century Orthodox icon of Our Lady of Vladimir (1801–1830). Collection of the Svislach Historical and Local Lore Museum.',
		'description_be': 'Абраз «Маці Божая Уладзімірская» (1801–1830). Са збору Свіслацкага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Божия Матерь Владимирская» (1801–1830). Из собрания Свислочского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Our Lady of Vladimir', 'Icons of Virgin Mary', 'Svislač'),
	},
	{
		'slug': 'abraz-bozha-mac-kazanskaja-3',
		'filename': 'Icon of Our Lady of Kazan on dark panel (1801-1830) - Svislach Museum.jpg',
		'date_wikitext': '{{other date|between|1801|1830}}',
		'description_en': 'Early 19th-century Orthodox icon of Our Lady of Kazan painted on a recessed dark wooden board (1801–1830). Collection of the Svislach Historical and Local Lore Museum.',
		'description_be': 'Абраз «Божа Маці Казанская» (1801–1830). Са збору Свіслацкага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Божией Матери Казанская» (1801–1830). Из собрания Свислочского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Our Lady of Kazan', 'Icons of Virgin Mary', 'Svislač'),
	},
	{
		'slug': 'abraz-bozha-mac',
		'filename': 'Icon of the Mother of God with Child blessing (1801-1830) - Svislach Museum.jpg',
		'date_wikitext': '{{other date|between|1801|1830}}',
		'description_en': 'Early 19th-century Orthodox icon of the Mother of God holding the blessing Christ Child (Hodegetria type, 1801–1830). Collection of the Svislach Historical and Local Lore Museum.',
		'description_be': 'Абраз «Божа Маці» (1801–1830). Са збору Свіслацкага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Божией Матери» (1801–1830). Из собрания Свислочского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Svislač'),
	},
	{
		'slug': 'abraz-usedzjarzhacel',
		'filename': 'Icon of Christ Pantocrator with scroll (1801-1830) - Svislach Museum.jpg',
		'date_wikitext': '{{other date|between|1801|1830}}',
		'description_en': 'Early 19th-century Orthodox icon of a monastic saint or Christ holding an unfurled scroll (catalogued as Pantocrator, 1801–1830). Collection of the Svislach Historical and Local Lore Museum.',
		'description_be': 'Абраз «Уседзяржацель» (1801–1830). Са збору Свіслацкага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Вседержитель» (1801–1830). Из собрания Свислочского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Orthodox icons', 'Svislač'),
	},
	{
		'slug': 'abraz-uznjasenne-hrista',
		'filename': 'Icon of the Ascension of Christ (1801-1830) - Svislach Museum.jpg',
		'date_wikitext': '{{other date|between|1801|1830}}',
		'description_en': 'Early 19th-century Orthodox icon of the Ascension of Christ (1801–1830). Collection of the Svislach Historical and Local Lore Museum.',
		'description_be': 'Абраз «Узнясенне Хрыста» (1801–1830). Са збору Свіслацкага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Вознесение Христа» (1801–1830). Из собрания Свислочского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Orthodox icons', 'Svislač'),
	},
	{
		'slug': 'abraz-5',
		'filename': 'Icon of Saint Nicholas the Wonderworker with open Gospel (1801-1830) - Svislach Museum.jpg',
		'date_wikitext': '{{other date|between|1801|1830}}',
		'description_en': 'Early 19th-century Orthodox icon of Saint Nicholas the Wonderworker holding an open Gospel (1801–1830). Collection of the Svislach Historical and Local Lore Museum.',
		'description_be': 'Абраз Святога Мікалая Цудатворца (1801–1830). Са збору Свіслацкага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона Святого Николая Чудотворца (1801–1830). Из собрания Свислочского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Nicholas', 'Svislač'),
	},
	{
		'slug': 'abraz-mac-bozhaja-kazanskaja-43',
		'filename': 'Icon of Our Lady of Kazan with ornamental painted border (1801-1830) - Svislach Museum.jpg',
		'date_wikitext': '{{other date|between|1801|1830}}',
		'description_en': 'Early 19th-century Orthodox icon of Our Lady of Kazan framed by a painted ornamental border (1801–1830). Collection of the Svislach Historical and Local Lore Museum.',
		'description_be': 'Абраз «Маці Божая Казанская» (1801–1830). Са збору Свіслацкага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Матерь Божия Казанская» (1801–1830). Из собрания Свислочского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Our Lady of Kazan', 'Icons of Virgin Mary', 'Svislač'),
	},
	{
		'slug': 'abraz-svjati-georgji-3',
		'filename': 'Icon of Saint George on horseback (1801-1830) - Svislach Museum.jpg',
		'date_wikitext': '{{other date|between|1801|1830}}',
		'description_en': 'Early 19th-century Orthodox icon of Saint George mounted on a white steed (1801–1830). Collection of the Svislach Historical and Local Lore Museum.',
		'description_be': 'Абраз «Святы Георгій» (1801–1830). Са збору Свіслацкага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Святой Георгий» (1801–1830). Из собрания Свислочского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint George', 'Svislač'),
	},
	{
		'slug': 'abraz-svjatija-3',
		'filename': 'Icon of Four Standing Saints (1801-1830) - Svislach Museum.jpg',
		'date_wikitext': '{{other date|between|1801|1830}}',
		'description_en': 'Early 19th-century Orthodox icon depicting four standing saints beneath Christ in the clouds (1801–1830). Collection of the Svislach Historical and Local Lore Museum.',
		'description_be': 'Абраз «Святыя» (1801–1830). Са збору Свіслацкага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Святые» (1801–1830). Из собрания Свислочского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Orthodox icons', 'Svislač'),
	},
	{
		'slug': 'abraz-mac-bozhaja-8',
		'filename': 'Icon of the Mother of God Hodegetria with Christ on right arm (1801-1815) - Svislach Museum.jpg',
		'date_wikitext': '{{other date|between|1801|1815}}',
		'author_wikitext': '{{unknown|artist}}',
		'description_en': 'Early 19th-century icon of the Mother of God holding the Christ Child (1801–1815). Collection of the Svislach Historical and Local Lore Museum.',
		'description_be': 'Абраз «Маці Божая» (1801–1815). Са збору Свіслацкага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Богоматерь» (1801–1815). Из собрания Свислочского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Svislač'),
	},
	{
		'slug': 'abraz-uvaskrashenne',
		'filename': 'Icon of the Resurrection of Christ rising from the tomb (1881-1900) - Svislach Museum.jpg',
		'date_wikitext': '{{other date|between|1881|1900}}',
		'description_en': 'Late 19th-century Belarusian icon of the Resurrection of Christ rising above the open tomb with an angel and guards (1881–1900). Collection of the Svislach Historical and Local Lore Museum.',
		'description_be': 'Абраз «Уваскрашэнне» (1881–1900). Са збору Свіслацкага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Воскрешение» (1881–1900). Из собрания Свислочского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Resurrection of Christ', 'Svislač'),
	},
	{
		'slug': 'abraz-hristos-2',
		'filename': 'Icon of Christ Pantocrator with open Gospel (1801-1830) - Svislach Museum.jpg',
		'date_wikitext': '{{other date|between|1801|1830}}',
		'description_en': 'Early 19th-century Orthodox icon of Christ Pantocrator blessing and holding an open Gospel (1801–1830). Collection of the Svislach Historical and Local Lore Museum.',
		'description_be': 'Абраз «Хрыстос» (1801–1830). Са збору Свіслацкага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Христос» (1801–1830). Из собрания Свислочского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Christ Pantocrator', 'Svislač'),
	},
	{
		'slug': 'abraz-svjati-5',
		'filename': 'Icon of the Resurrection of Christ with Twelve Great Feasts (1801-1830) - Svislach Museum.jpg',
		'date_wikitext': '{{other date|between|1801|1830}}',
		'description_en': 'Early 19th-century Orthodox icon of the Resurrection of Christ surrounded by the Twelve Great Feasts (1801–1830). Collection of the Svislach Historical and Local Lore Museum.',
		'description_be': 'Абраз «Святы» — Уваскрасенне Хрыстова з 12 святамі (1801–1830). Са збору Свіслацкага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Праздники» — Воскресение Христово с двунадесятыми праздниками (1801–1830). Из собрания Свислочского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Resurrection of Christ', 'Svislač'),
	},
	# --- Minsk Regional Museum of Local Lore in Maladzyechna (12) ---
	{
		'slug': 'abraz-neapalnaja-kupna',
		'filename': 'Icon of the Burning Bush with red star (19th century) - Minsk Regional Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of the Theotokos of the Burning Bush (Neopalimaya Kupina). Collection of the Minsk Regional Museum of Local Lore in Maladzyechna.',
		'description_be': 'Абраз «Неапальная купіна» (XIX ст.). Са збору Мінскага абласнога краязнаўчага музея ў Маладзечне.',
		'description_ru': 'Икона «Неопалимая купина» (XIX в.). Из собрания Минского областного краеведческого музея в Молодечно.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Neopalimaya Kupina icons', 'Icons of Virgin Mary', 'Maladziečna'),
	},
	{
		'slug': 'abraz-vibranija-svjatija-19',
		'filename': 'Icon of Five Selected Saints standing (19th century) - Minsk Regional Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of Five Selected Saints standing in a row. Collection of the Minsk Regional Museum of Local Lore in Maladzyechna.',
		'description_be': 'Абраз «Выбраныя Святыя» (XIX ст.). Са збору Мінскага абласнога краязнаўчага музея ў Маладзечне.',
		'description_ru': 'Икона «Избранные Святые» (XIX в.). Из собрания Минского областного краеведческого музея в Молодечно.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Orthodox icons', 'Maladziečna'),
	},
	{
		'slug': 'abraz-mac-bozhaja-feadaroskaja-3',
		'filename': 'Icon of the Feodorovskaya Mother of God (19th century) - Minsk Regional Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of the Feodorovskaya Mother of God. Collection of the Minsk Regional Museum of Local Lore in Maladzyechna.',
		'description_be': 'Абраз «Маці Божая Феадароўская» (XIX ст.). Са збору Мінскага абласнога краязнаўчага музея ў Маладзечне.',
		'description_ru': 'Икона «Богоматерь Феодоровская» (XIX в.). Из собрания Минского областного краеведческого музея в Молодечно.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Feodorovskaya', 'Icons of Virgin Mary', 'Maladziečna'),
	},
	{
		'slug': 'abraz-gaspodz-usedzjarzhicel-2',
		'filename': 'Icon of Christ Pantocrator on brown ground (19th century) - Minsk Regional Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of Christ Pantocrator blessing and holding an open Gospel. Collection of the Minsk Regional Museum of Local Lore in Maladzyechna.',
		'description_be': 'Абраз «Гасподзь Уседзяржыцель» (XIX ст.). Са збору Мінскага абласнога краязнаўчага музея ў Маладзечне.',
		'description_ru': 'Икона «Господь Вседержитель» (XIX в.). Из собрания Минского областного краеведческого музея в Молодечно.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Christ Pantocrator', 'Maladziečna'),
	},
	{
		'slug': 'abraz-gaspodz-usedzjarzhicel',
		'filename': 'Icon of Christ Pantocrator on red ground (19th century) - Minsk Regional Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of Christ Pantocrator holding an open Gospel against a warm ochre-red ground. Collection of the Minsk Regional Museum of Local Lore in Maladzyechna.',
		'description_be': 'Абраз «Гасподзь Уседзяржыцель» (XIX ст.). Са збору Мінскага абласнога краязнаўчага музея ў Маладзечне.',
		'description_ru': 'Икона «Господь Вседержитель» (XIX в.). Из собрания Минского областного краеведческого музея в Молодечно.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Christ Pantocrator', 'Maladziečna'),
	},
	{
		'slug': 'abraz-bozhaji-mac-neapalmaja-kupna',
		'filename': 'Icon of the Burning Bush on brown border (19th century) - Minsk Regional Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of the Theotokos of the Burning Bush with brown recessed borders. Collection of the Minsk Regional Museum of Local Lore in Maladzyechna.',
		'description_be': 'Абраз Божай Маці «Неапалімая купіна» (XIX ст.). Са збору Мінскага абласнога краязнаўчага музея ў Маладзечне.',
		'description_ru': 'Икона Богоматери «Неопалимая Купина» (XIX в.). Из собрания Минского областного краеведческого музея в Молодечно.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Neopalimaya Kupina icons', 'Icons of Virgin Mary', 'Maladziečna'),
	},
	{
		'slug': 'abraz-mac-bozhaja-troeruchica',
		'filename': 'Icon of the Three-handed Theotokos Trojerucica (19th century) - Minsk Regional Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of the Three-handed Theotokos (Trojerucica). Collection of the Minsk Regional Museum of Local Lore in Maladzyechna.',
		'description_be': 'Абраз «Маці Божая Троеручыца» (XIX ст.). Са збору Мінскага абласнога краязнаўчага музея ў Маладзечне.',
		'description_ru': 'Икона «Богоматерь Троеручица» (XIX в.). Из собрания Минского областного краеведческого музея в Молодечно.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Tricherusa', 'Icons of Virgin Mary', 'Maladziečna'),
	},
	{
		'slug': 'abraz-svjataja-ganna-kashinskaja-3',
		'filename': 'Icon of Saint Anna of Kashin with monastery view (19th century) - Minsk Regional Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of Saint Anna of Kashin standing in monastic habit beside a lakeside monastery under Christ in clouds. Collection of the Minsk Regional Museum of Local Lore in Maladzyechna.',
		'description_be': 'Абраз «Святая Ганна Кашынская» (XIX ст.). Са збору Мінскага абласнога краязнаўчага музея ў Маладзечне.',
		'description_ru': 'Икона «Святая Анна Кашинская» (XIX в.). Из собрания Минского областного краеведческого музея в Молодечно.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Anna of Kashin', 'Orthodox icons', 'Maladziečna'),
	},
	{
		'slug': 'abraz-blagaveshchanne',
		'filename': 'Icon of the Annunciation on red ground (19th century) - Minsk Regional Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of the Annunciation painted against a bright red architectural background. Collection of the Minsk Regional Museum of Local Lore in Maladzyechna.',
		'description_be': 'Абраз «Благавешчанне» (XIX ст.). Са збору Мінскага абласнога краязнаўчага музея ў Маладзечне.',
		'description_ru': 'Икона «Благовещение» (XIX в.). Из собрания Минского областного краеведческого музея в Молодечно.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of the Annunciation', 'Maladziečna'),
	},
	{
		'slug': 'abraz-mac-bozhaja-jaraslaskaja',
		'filename': 'Icon of the Yaroslavl Mother of God (19th century) - Minsk Regional Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of the Yaroslavl Mother of God framed by a blue-green border. Collection of the Minsk Regional Museum of Local Lore in Maladzyechna.',
		'description_be': 'Абраз «Маці Божая Яраслаўская» (XIX ст.). Са збору Мінскага абласнога краязнаўчага музея ў Маладзечне.',
		'description_ru': 'Икона «Богоматерь Ярославская» (XIX в.). Из собрания Минского областного краеведческого музея в Молодечно.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Maladziečna'),
	},
	{
		'slug': 'abraz-mneja-na-maji',
		'filename': 'Menaion icon for the month of May (19th century) - Minsk Regional Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox liturgical Menaion icon depicting the saints and feasts of the month of May. Collection of the Minsk Regional Museum of Local Lore in Maladzyechna.',
		'description_be': 'Абраз «Мінея на май» (XIX ст.). Са збору Мінскага абласнога краязнаўчага музея ў Маладзечне.',
		'description_ru': 'Икона «Минея на май» (XIX в.). Из собрания Минского областного краеведческого музея в Молодечно.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Menaion', 'Orthodox icons', 'Maladziečna'),
	},
	{
		'slug': 'abraz-prasvjataja-bogaljubmaja-bagarodzca',
		'filename': 'Icon of the Bogolyubskaya Mother of God (1881-1899) - Minsk Regional Museum.jpg',
		'date_wikitext': '{{other date|between|1881|1899}}',
		'description_en': 'Late 19th-century Orthodox icon of the Bogolyubskaya Mother of God standing with a prayer scroll before a kneeling figure and monastery (1881–1899). Collection of the Minsk Regional Museum of Local Lore in Maladzyechna.',
		'description_be': 'Абраз «Прасвятая Богалюбімая Багародзіца» (1881–1899). Са збору Мінскага абласнога краязнаўчага музея ў Маладзечне.',
		'description_ru': 'Икона «Пресвятая Боголюбская Богородица» (1881–1899). Из собрания Минского областного краеведческого музея в Молодечно.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Maladziečna'),
	},
	# --- Karelichy District Museum of Local Lore (9) ---
	{
		'slug': 'abraz-mac--boskaja-ush--smutkujuchih--radasc',
		'filename': 'Icon of the Theotokos Joy of All Who Sorrow on yellow border (1801-1820) - Karelichy Museum.jpg',
		'date_wikitext': '{{other date|between|1801|1820}}',
		'description_en': 'Early 19th-century Orthodox icon of the Theotokos "Joy of All Who Sorrow" with ochre borders (1801–1820). Collection of the Karelichy District Museum of Local Lore.',
		'description_be': 'Абраз «Маці Боская. Усіх смуткуючых Радасць» (1801–1820). Са збору Карэліцкага раённага краязнаўчага музея.',
		'description_ru': 'Икона «Матерь Божия. Всех скорбящих Радость» (1801–1820). Из собрания Кореличского районного краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Joy of All Who Sorrow', 'Icons of Virgin Mary', 'Kareličy'),
	},
	{
		'slug': 'abraz-mac--boskaja-usm--smutkujuchim--radasc-3',
		'filename': 'Icon of the Theotokos Joy of All Who Sorrow on dark red border (19th century) - Karelichy Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of the Theotokos "Joy of All Who Sorrow" with dark red borders. Collection of the Karelichy District Museum of Local Lore.',
		'description_be': 'Абраз «Маці Боская. Усіх смуткуючых Радасць» (XIX ст.). Са збору Карэліцкага раённага краязнаўчага музея.',
		'description_ru': 'Икона «Матерь Божия. Всех скорбящих Радость» (XIX в.). Из собрания Кореличского районного краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Joy of All Who Sorrow', 'Icons of Virgin Mary', 'Kareličy'),
	},
	{
		'slug': 'abraz-uvaskresenne---hristova--z--12--klejimam',
		'filename': 'Icon of the Resurrection of Christ with Twelve Great Feasts on dark border (19th century) - Karelichy Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of the Resurrection of Christ surrounded by the Twelve Great Feasts on a dark border. Collection of the Karelichy District Museum of Local Lore.',
		'description_be': 'Абраз «Уваскрэсенне Хрыстова» з 12 клеймамі (XIX ст.). Са збору Карэліцкага раённага краязнаўчага музея.',
		'description_ru': 'Икона «Воскресение Христово» с 12 клеймами (XIX в.). Из собрания Кореличского районного краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Resurrection of Christ', 'Kareličy'),
	},
	{
		'slug': 'abraz-uvaskresenne---hristova--z--12--klejimam-2',
		'filename': 'Icon of the Resurrection of Christ with Twelve Great Feasts and Trinity (1881-1900) - Karelichy Museum.jpg',
		'date_wikitext': '{{other date|between|1881|1900}}',
		'description_en': 'Late 19th-century Orthodox icon of the Resurrection of Christ surrounded by the Twelve Great Feasts (1881–1900). Collection of the Karelichy District Museum of Local Lore.',
		'description_be': 'Абраз «Уваскрэсенне Хрыстова» з 12 клеймамі (1881–1900). Са збору Карэліцкага раённага краязнаўчага музея.',
		'description_ru': 'Икона «Воскресение Христово» с 12 клеймами (1881–1900). Из собрания Кореличского районного краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Resurrection of Christ', 'Kareličy'),
	},
	{
		'slug': 'abraz-uvaskresenne---sashesce----pekla--z--12--klejimam',
		'filename': 'Icon of the Resurrection and Descent into Hell with Twelve Great Feasts (19th century) - Karelichy Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of the Resurrection and Descent into Hell surrounded by the Twelve Great Feasts framed by a warm brown border. Collection of the Karelichy District Museum of Local Lore.',
		'description_be': 'Абраз «Уваскрэсенне — Сашэсце ў пекла» з 12 клеймамі (XIX ст.). Са збору Карэліцкага раённага краязнаўчага музея.',
		'description_ru': 'Икона «Воскресение — Сошествие в ад» с 12 клеймами (XIX в.). Из собрания Кореличского районного краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Resurrection of Christ', 'Kareličy'),
	},
	{
		'slug': 'abraz-mac--bozhaja--kazanskaja-4',
		'filename': 'Icon of Our Lady of Kazan with border saints (19th century) - Karelichy Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of Our Lady of Kazan with standing border saints. Collection of the Karelichy District Museum of Local Lore.',
		'description_be': 'Абраз «Маці Божая Казанская» (XIX ст.). Са збору Карэліцкага раённага краязнаўчага музея.',
		'description_ru': 'Икона «Богоматерь Казанская» (XIX в.). Из собрания Кореличского районного краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Our Lady of Kazan', 'Icons of Virgin Mary', 'Kareličy'),
	},
	{
		'slug': 'abraz-mac--bozhaja--neapalmaja--kupna',
		'filename': 'Icon of the Burning Bush with ochre border (1881-1900) - Karelichy Museum.jpg',
		'date_wikitext': '{{other date|between|1881|1900}}',
		'description_en': 'Late 19th-century Orthodox icon of the Theotokos of the Burning Bush on a wooden board with ochre margins (1881–1900). Collection of the Karelichy District Museum of Local Lore.',
		'description_be': 'Абраз «Маці Божая Неапалімая Купіна» (1881–1900). Са збору Карэліцкага раённага краязнаўчага музея.',
		'description_ru': 'Икона «Богоматерь Неопалимая Купина» (1881–1900). Из собрания Кореличского районного краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Neopalimaya Kupina icons', 'Icons of Virgin Mary', 'Kareličy'),
	},
	{
		'slug': 'abraz-mac--bozhaja--neapalmaja--kupna-3',
		'filename': 'Icon of the Burning Bush with dark border (19th century) - Karelichy Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of the Theotokos of the Burning Bush with dark brown margins. Collection of the Karelichy District Museum of Local Lore.',
		'description_be': 'Абраз «Маці Божая Неапалімая Купіна» (XIX ст.). Са збору Карэліцкага раённага краязнаўчага музея.',
		'description_ru': 'Икона «Богоматерь Неопалимая Купина» (XIX в.). Из собрания Кореличского районного краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Neopalimaya Kupina icons', 'Icons of Virgin Mary', 'Kareličy'),
	},
	{
		'slug': 'abraz-mac--boskaja-usm--smutkujuchim--radasc-5',
		'filename': 'Icon of the Theotokos Joy of All Who Sorrow with inscriptions (1881-1900) - Karelichy Museum.jpg',
		'date_wikitext': '{{other date|between|1881|1900}}',
		'description_en': 'Late 19th-century Orthodox icon of the Theotokos "Joy of All Who Sorrow" with Church Slavonic border inscription (1881–1900). Collection of the Karelichy District Museum of Local Lore.',
		'description_be': 'Абраз «Маці Боская. Усім смуткуючым радасць» (1881–1900). Са збору Карэліцкага раённага краязнаўчага музея.',
		'description_ru': 'Икона «Богоматерь Всех скорбящих Радость» (1881–1900). Из собрания Кореличского районного краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Joy of All Who Sorrow', 'Icons of Virgin Mary', 'Kareličy'),
	},
	# --- Lyuban Museum of People's Glory (8) ---
	{
		'slug': 'kona-svioann-predtecha',
		'filename': 'Icon of Saint John the Baptist holding chalice and scroll (1901) - Lyuban Museum.jpg',
		'date_wikitext': '1901',
		'description_en': 'Early 20th-century Orthodox icon of Saint John the Baptist holding the chalice with the Christ Child and a scroll (1901). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Абраз «Святы Іаан Прадцеча» (1901). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Икона «Святой Иоанн Предтеча» (1901). Из собрания Любанского музея народной славы.',
		'categories': ('Icons in Belarus', '20th-century icons', 'Icons of John the Baptist', 'Liubań'),
	},
	{
		'slug': 'kona-voskresenie-hristovo-soshestvie-v-ad',
		'filename': 'Icon of the Resurrection and Descent into Hell with Twelve Great Feasts (19th century) - Lyuban Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of the Resurrection of Christ and Descent into Hell surrounded by the Twelve Great Feasts. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Абраз «Уваскрасенне Хрыстова, сашэсце ў пекла» (XIX ст.). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Икона «Воскресение Христово, сошествие в ад» (XIX в.). Из собрания Любанского музея народной славы.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Resurrection of Christ', 'Liubań'),
	},
	{
		'slug': 'kona-ioann-bogoslov',
		'filename': 'Round icon of Saint John the Evangelist with eagle (19th century) - Lyuban Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century circular Orthodox icon of Saint John the Evangelist holding his open Gospel beside his symbol the eagle. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Круглы абраз «Іаан Багаслоў» (XIX ст.). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Круглая икона «Иоанн Богослов» (XIX в.). Из собрания Любанского музея народной славы.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint John the Evangelist', 'Liubań'),
	},
	{
		'slug': 'ikona-voskresenie-i-soshestvie-a-ad',
		'filename': 'Icon of the Resurrection and Descent into Hell on brown border (19th century) - Lyuban Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of the Resurrection and Descent into Hell surrounded by Twelve Great Feasts on a dark brown border. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Абраз «Уваскрасенне і сашэсце ў пекла» (XIX ст.). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Икона «Воскресение и сошествие в ад» (XIX в.). Из собрания Любанского музея народной славы.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Resurrection of Christ', 'Liubań'),
	},
	{
		'slug': 'ikona-pokrov-4-1',
		'filename': 'Icon of the Intercession of the Theotokos on dark border (1880-1899) - Lyuban Museum.jpg',
		'date_wikitext': '{{other date|between|1880|1899}}',
		'description_en': 'Late 19th-century Orthodox icon of the Intercession of the Theotokos (Pokrov, 1880–1899). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Абраз «Пакроў» (1880–1899). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Икона «Покров» (1880–1899). Из собрания Любанского музея народной славы.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Intercession of the Theotokos', 'Icons of Virgin Mary', 'Liubań'),
	},
	{
		'slug': 'ikona-bogomater-troeruchitca',
		'filename': 'Icon of the Three-handed Theotokos with border saints (19th century) - Lyuban Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of the Three-handed Theotokos (Trojerucica) with standing border saints. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Абраз «Маці Божая Троеручыца» (XIX ст.). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Икона «Богоматерь Троеручица» (XIX в.). Из собрания Любанского музея народной славы.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Tricherusa', 'Icons of Virgin Mary', 'Liubań'),
	},
	{
		'slug': 'kona-pokrov',
		'filename': 'Icon of the Intercession of the Theotokos on gilded ground (1850-1855) - Lyuban Museum.jpg',
		'date_wikitext': '{{other date|between|1850|1855}}',
		'description_en': 'Mid-19th-century Orthodox icon of the Intercession of the Theotokos (Pokrov) on a gilded background (1850–1855). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Абраз «Пакроў» (1850–1855). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Икона «Покров» (1850–1855). Из собрания Любанского музея народной славы.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Intercession of the Theotokos', 'Icons of Virgin Mary', 'Liubań'),
	},
	{
		'slug': 'kona-bogomater-tihvinskaja',
		'filename': 'Icon of the Tikhvin Mother of God (19th century) - Lyuban Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of the Tikhvin Mother of God. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Абраз «Маці Божая Ціхвінская» (XIX ст.). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Икона «Богоматерь Тихвинская» (XIX в.). Из собрания Любанского музея народной славы.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Theotokos of Tikhvin', 'Icons of Virgin Mary', 'Liubań'),
	},
	# --- Salihorsk Local History Museum (3) ---
	{
		'slug': 'ikona-svjatoji-aleksandr-nevskiji-i-svjataja-anna',
		'filename': 'Icon of Saint Alexander Nevsky and Saint Anna (1890-1899) - Salihorsk Museum.jpg',
		'date_wikitext': '{{other date|between|1890|1899}}',
		'description_en': 'Late 19th-century Orthodox icon of Saint Prince Alexander Nevsky and Saint Anna beneath Christ in the clouds (1890–1899). Collection of the Salihorsk Local History Museum.',
		'description_be': 'Абраз «Святы Аляксандр Неўскі і Святая Ганна» (1890–1899). Са збору Салігорскага краязнаўчага музея.',
		'description_ru': 'Икона «Святой Александр Невский и Святая Анна» (1890–1899). Из собрания Солигорского краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Alexandr Nevsky', 'Salihorsk'),
	},
	{
		'slug': 'ikona-svjatie-ioan-i-andreji',
		'filename': 'Icon of Saints John, Andrew, and a Martyr (1850-1855) - Salihorsk Museum.jpg',
		'date_wikitext': '{{other date|between|1850|1855}}',
		'description_en': 'Mid-19th-century Orthodox icon depicting three standing saints including Saints John and Andrew (1850–1855). Collection of the Salihorsk Local History Museum.',
		'description_be': 'Абраз «Святыя Ян і Андрэй» (1850–1855). Са збору Салігорскага краязнаўчага музея.',
		'description_ru': 'Икона «Святые Иоанн и Андрей» (1850–1855). Из собрания Солигорского краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Orthodox icons', 'Salihorsk'),
	},
	{
		'slug': 'ikona-nikolaji-chudotvorec-14',
		'filename': 'Icon of Saint Nicholas the Wonderworker with open Gospel (1850-1855) - Salihorsk Museum.jpg',
		'date_wikitext': '{{other date|between|1850|1855}}',
		'description_en': 'Mid-19th-century Orthodox icon of Saint Nicholas the Wonderworker blessing and holding an open Gospel flanked by Christ and the Theotokos (1850–1855). Collection of the Salihorsk Local History Museum.',
		'description_be': 'Абраз «Мікалай Цудатворац» (1850–1855). Са збору Салігорскага краязнаўчага музея.',
		'description_ru': 'Икона «Николай Чудотворец» (1850–1855). Из собрания Солигорского краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Nicholas', 'Salihorsk'),
	},
	# --- Myadzyel Museum of People's Glory (2) ---
	{
		'slug': 'abraz-gaspodz-usedzjarzhicel-15',
		'filename': 'Icon of Christ Pantocrator holding orb on gold ground (19th century) - Myadzyel Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of Christ Pantocrator blessing and holding a globus cruciger on a gilded background. Collection of the Myadzyel Museum of People\'s Glory.',
		'description_be': 'Абраз «Гасподзь Уседзяржыцель» (XIX ст.). Са збору Мядзельскага музея народнай славы.',
		'description_ru': 'Икона «Господь Вседержитель» (XIX в.). Из собрания Мядельского музея народной славы.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Christ Pantocrator', 'Miadziel'),
	},
	{
		'slug': 'abraz-svjati-mkalaji-7',
		'filename': 'Icon of Saint Nicholas the Wonderworker on gold ground (19th century) - Myadzyel Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of Saint Nicholas the Wonderworker blessing and holding an open Gospel on a gilded background. Collection of the Myadzyel Museum of People\'s Glory.',
		'description_be': 'Абраз «Святы Мікалай» (XIX ст.). Са збору Мядзельскага музея народнай славы.',
		'description_ru': 'Икона «Святой Николай» (XIX в.). Из собрания Мядельского музея народной славы.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Nicholas', 'Miadziel'),
	},
	# --- Iuye Museum of National Cultures (1) ---
	{
		'slug': 'kona-svjati-aan-papjarednk',
		'filename': 'Icon of Saint John the Baptist holding chalice with Christ Child (1851-1880) - Iuye Museum.jpg',
		'date_wikitext': '{{other date|between|1851|1880}}',
		'description_en': 'Second half of the 19th-century Orthodox icon of Saint John the Baptist holding a chalice containing the Christ Child and a scroll (1851–1880). Collection of the Iuye Museum of National Cultures.',
		'description_be': 'Ікона «Святы Іаан Папярэднік» (1851–1880). Са збору Іўеўскага музея нацыянальных культур.',
		'description_ru': 'Икона «Святой Иоанн Предтеча» (1851–1880). Из собрания Ивьевского музея национальных культур.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of John the Baptist', 'Iŭje'),
	},
	# --- Museum of History of Klieck Region (1) ---
	{
		'slug': 'ikona-sviatoi-nikolai-chudotvoretc-1',
		'filename': 'Icon of Saint Nicholas the Wonderworker on floral gold ground (19th century) - Klieck Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of Saint Nicholas the Wonderworker on an ornate gilded background with Christ and the Theotokos in the upper corners. Collection of the Museum of History of Klieck Region.',
		'description_be': 'Абраз «Святы Мікалай Цудатворац» (XIX ст.). Са збору Музея гісторыі Клеччыны.',
		'description_ru': 'Икона «Святой Николай Чудотворец» (XIX в.). Из собрания Музея истории Клетчины.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Nicholas', 'Klieck'),
	},
]


def main() -> None:
	'''Upload all 51 curated Batch 21 items to Wikimedia Commons and audit.'''
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	base_dir = Path('downloads/batch20_all')
	receipts_path = Path('batch21_receipts.json')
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
			author_death_years={},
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
			author_wikitext='{{unknown|artist}}',
			date_wikitext=spec['date_wikitext'],
			categories=spec['categories'],
			image_url=rec.image_urls[0],
			use_artwork_template=True,
		)

		summary = f'Upload public domain Belarusian museum icon from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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

	print(f'BATCH 21 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
