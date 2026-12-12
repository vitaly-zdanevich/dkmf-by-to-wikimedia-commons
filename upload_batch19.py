'''Upload curated, visually & legally verified Batch 19 (52 frameless Gomel Palace icons).

Completes all frameless pre-1906 Orthodox and Belarusian folk icons from the
Gomel Palace and Park Ensemble (1780-1901), all visually verified on contact
sheets b18_01-b18_05 and SHA-1 deduplicated against Commons.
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
	{
		'slug': 'ikona-blagovezchenie-3',
		'filename': 'Icon of the Annunciation from Gomel Region (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of the Annunciation originating from Gomel Region. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Дабравешчанне» (XIX ст.), паходзіць з Гомельскай вобласці. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Благовещение» (XIX в.), бытовала на территории Гомельской области. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of the Annunciation', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-svjatoji-georgiji-pobedonosec',
		'filename': 'Icon of Saint George the Victorious from Gomel (1850-1901) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1850|1901}}',
		'description_en': 'Late 19th-century icon of Saint George the Victorious mounted on a white horse, formerly kept in Gomel (1850–1901). Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Святы Георгій Пераможца» (1850–1901), бытаваў у Гомелі. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Святой Георгий Победоносец» (1850–1901), бытовала в Гомеле. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint George', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-bogomater-ahtirskaja',
		'filename': 'Icon of Our Lady of Akhtyrka from Gomel Region (1850-1900) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1850|1900}}',
		'description_en': 'Second half of the 19th-century Orthodox icon of Our Lady of Akhtyrka praying before the Crucified Christ, originating from Gomel Region. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Маці Божая Ахтырская» (1850–1900), паходзіць з Гомельскай вобласці. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Богоматерь Ахтырская» (1850–1900), бытовала на территории Гомельской области. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-chetirehchastnaja-33',
		'filename': 'Four-part Orthodox icon with Theotokos and Saint John the Baptist (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century four-part Orthodox icon combining Marian and saintly scenes on a gilded background. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Чатырохчасткавы абраз (XIX ст.). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона четырёхчастная (XIX в.). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Orthodox icons', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-bogomater-fedorovskaja-4',
		'filename': 'Icon of Our Lady of Saint Theodore Feodorovskaya (1840-1888) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1840|1888}}',
		'description_en': '19th-century Orthodox icon of the Feodorovskaya Mother of God (Our Lady of Saint Theodore) with border saints (1840–1888). Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Маці Божая Фёдараўская» (1840–1888). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Богоматерь Фёдоровская» (1840–1888). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-bogomater-valaamskaja',
		'filename': 'Arched church icon of the Valaam Mother of God from Gomel (1850-1899) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1850|1899}}',
		'description_en': 'Second half of the 19th-century arched church icon of the Valaam Mother of God standing full-length holding the Christ Child, formerly kept in Gomel. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Храмавы абраз «Маці Божая Валаамская» (1850–1899), бытаваў у Гомелі. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Храмовая икона «Богоматерь Валаамская» (1850–1899), бытовала в Гомеле. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-bogomater-kazanskaja-8',
		'filename': 'Icon of Our Lady of Kazan with border saints (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of Our Lady of Kazan with gilded decorative borders and margin saints. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Маці Божая Казанская» са святымі на палях (XIX ст.). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Богоматерь Казанская» со святыми на полях (XIX в.). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Our Lady of Kazan', 'Icons of Virgin Mary', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-bogomater-ovsepetaja-2',
		'filename': 'Icon of the Crowned Theotokos Ovsepetaya from Dobryanka and Gomel (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Vetka-tradition icon of the Crowned Theotokos "Ovsepetaya", formerly kept in Dobryanka (Chernihiv region) and Gomel. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Маці Божая Аўсяпетая» (XIX ст.), бытаваў у Дабранцы і Гомелі. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Богоматерь Овсепетая» (XIX в.), бытовала в Добрянке и Гомеле. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-georgiji-pobedonosec-11',
		'filename': 'Folk icon of Saint George the Victorious with painted roses from Novozybkov (1891-1901) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1891|1901}}',
		'description_en': 'Late 19th-century folk icon of Saint George the Victorious on a white steed flanked by painted roses, formerly kept in Novozybkov (1891–1901). Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Народны абраз «Георгій Пераможца» з ружамі (1891–1901), бытаваў у Навазыбкаве. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Народная икона «Георгий Победоносец» с розами (1891–1901), бытовала в Новозыбкове. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint George', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-bogomater-kazanskaja-22',
		'filename': 'Folk icon of Our Lady of Kazan from Gomel District (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century folk icon of Our Lady of Kazan with floral background, originating from Gomel District. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Народны абраз «Маці Божая Казанская» (XIX ст.), паходзіць з Гомельскага раёна. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Народная икона «Богоматерь Казанская» (XIX в.), бытовала в Гомельском районе. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Our Lady of Kazan', 'Icons of Virgin Mary', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-svjatoji-nikolaji-10',
		'filename': 'Folk icon of Saint Nicholas in mitre from Khoiniki District (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Belarusian folk icon of Saint Nicholas in mitre flanked by roses, originating from Khoiniki District, Gomel Region. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Народны абраз «Святы Мікалай» у мітры (XIX ст.), паходзіць з Хойніцкага раёна. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Народная икона «Святой Николай» в митре (XIX в.), бытовала в Хойникском районе Гомельской области. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Nicholas', 'Chojniki District', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-tihon-zadonskiji',
		'filename': 'Folk icon of Saint Tikhon of Zadonsk with roses from Gomel (1850-1899) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1850|1899}}',
		'description_en': 'Second half of the 19th-century folk icon of Saint Tikhon of Zadonsk in bishop’s mitre and red mantle flanked by roses, acquired in Gomel. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Народны абраз «Святы Ціхан Задонскі» з ружамі (1850–1899), набыты ў Гомелі. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Народная икона «Тихон Задонский» с розами (1850–1899), приобретена в Гомеле. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Tikhon of Zadonsk', 'Orthodox icons', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-apostol-pavel-3',
		'filename': 'Icon fragment depicting Saint Paul the Apostle (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon depicting Saint Paul the Apostle in three-quarter view. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Апостал Павел» (XIX ст.). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Апостол Павел» (XIX в.). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Paul', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-pokrov-presvjatoji-bogorodici-9',
		'filename': 'Icon of the Intercession of the Theotokos from Gomel (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of the Intercession of the Theotokos acquired in Gomel. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Пакроў Прасвятой Багародзіцы» (XIX ст.), набыты ў Гомелі. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Покров Пресвятой Богородицы» (XIX в.), приобретена в Гомеле. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Intercession of the Theotokos', 'Icons of Virgin Mary', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-gospod-vsederzhitel-9',
		'filename': 'Icon of Crowned Christ Pantocrator from Dobrush District (1850-1899) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1850|1899}}',
		'description_en': 'Second half of the 19th-century icon of crowned Christ Pantocrator holding an open Gospel book, originating from Dobrush District, Gomel Region. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Гасподзь Уседзяржыцель» (1850–1899), паходзіць з Добрушскага раёна. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Господь Вседержитель» (1850–1899), бытовала в Добрушском районе Гомельской области. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Christ Pantocrator', 'Dobruš District', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-aleksandr-nevskiji-2',
		'filename': 'Icon of Saint Prince Alexander Nevsky from Streshyn, Zhlobin District (1881-1899) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1881|1899}}',
		'description_en': 'Late 19th-century icon of Saint Grand Prince Alexander Nevsky in ermine mantle and armor holding a sword, originating from Streshyn, Zhlobin District (1881–1899). Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Аляксандр Неўскі» (1881–1899), паходзіць з г.п. Стрэшын Жлобінскага раёна. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Александр Невский» (1881–1899), бытовала в г.п. Стрешин Жлобинского района. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Alexander Nevsky icons', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-bogomater-belinichskaja',
		'filename': 'Icon of Our Lady of Belynichi from Kletsk and Vasilevichy (1850-1899) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1850|1899}}',
		'description_en': 'Second half of the 19th-century icon of Our Lady of Belynichi ("Образ Белыничской Божией Матери"), formerly kept in Kletsk District and Vasilevichy, Rechytsa District. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Маці Божая Бялыніцкая» (1850–1899), бытаваў у Клецкім раёне і г. Васілевічы. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Богоматерь Белыничская» (1850–1899), бытовала в Клецком районе и г. Василевичи Речицкого района. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Bialyničy', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-voskresenie-gospodne',
		'filename': 'Thirteen-part icon of the Resurrection of the Lord with Twelve Great Feasts (1781-1799) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1781|1799}}',
		'description_en': 'Late 18th-century thirteen-part Orthodox icon of the Resurrection of the Lord surrounded by twelve liturgical feast scenes (1781–1799). Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Трынаццацічасткавы абраз «Уваскрэсенне Гасподняе» з дванаццаццю святамі (1781–1799). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Тринадцатичастная икона «Воскресение Господне» с двунадесятыми праздниками (1781–1799). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '18th-century icons', 'Resurrection of Christ in art', 'Orthodox icons', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-utoli-bolezni',
		'filename': 'Icon of the Theotokos Assuage My Sorrows from Vetka District (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Vetka-school icon of the Theotokos "Assuage My Sorrows" ("Utoli Moya Pechali / Utoli Bolezni") with inscribed prayer cartouche, originating from Vetka District. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Маці Божая Супакой мае смуткі (Уталі хваробы)» (XIX ст.), паходзіць з Веткаўскага раёна. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Богоматерь Утоли болезни» (XIX в.), бытовала в Ветковском районе Гомельской области. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Vietka District', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-bogomater-kazanskaja-6',
		'filename': 'Icon of Our Lady of Kazan from Novozybkov (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Old Believer icon of Our Lady of Kazan formerly kept in Novozybkov. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Маці Божая Казанская» (XIX ст.), бытаваў у Навазыбкаве. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Богоматерь Казанская» (XIX в.), бытовала в Новозыбкове. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Our Lady of Kazan', 'Icons of Virgin Mary', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-ioann-bogoslov',
		'filename': 'Full-length icon of Saint John the Evangelist (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century full-length iconostasis icon of Saint John the Evangelist originating from Gomel Region. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Іаан Багаслоў» у поўны рост (XIX ст.), паходзіць з Гомельскай вобласці. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Иоанн Богослов» в полный рост (XIX в.), бытовала на территории Гомельской области. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint John the Evangelist', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-nikolaji-chudotvorec-13',
		'filename': 'Icon of Saint Nicholas the Wonderworker from Dobrush District (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century icon of Saint Nicholas the Wonderworker holding an open Gospel book, originating from Dobrush District, Gomel Region. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Мікалай Цудатворац» (XIX ст.), паходзіць з Добрушскага раёна. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Николай Чудотворец» (XIX в.), бытовала в Добрушском районе Гомельской области. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Nicholas', 'Dobruš District', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-spas-nerukotvorniji-18',
		'filename': 'Icon of the Holy Face Mandylion with angels on gold ground (1850-1899) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1850|1899}}',
		'description_en': 'Second half of the 19th-century Vetka-tradition icon of the Holy Face (Mandylion / Spas Nerukotvorny) on floral gold ground with angels at top corners. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Спас Нерукатворны» на залатым фоне з анёламі (1850–1899). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Спас Нерукотворный» на золотом фоне с ангелами (1850–1899). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Mandylion', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-bogomater-nechajannaja-radost-6',
		'filename': 'Icon of the Theotokos Unexpected Joy from Makarychy, Petrykaw District (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of the Theotokos "Unexpected Joy" ("Nechayannaya Radost") with narrative inscription, originating from Makarychy village, Petrykaw District. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз Маці Божай «Нечаканая радасць» (XIX ст.), паходзіць з в. Макарычы Петрыкаўскага раёна. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона Богоматерь «Нечаянная радость» (XIX в.), бытовала в д. Макаричи Петриковского района Гомельской области. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-svjatoji-nikolaji-chudotvorec-10',
		'filename': 'Icon of Saint Nicholas the Wonderworker from Mitkovka (1790-1810) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1790|1810}}',
		'description_en': 'Turn-of-the-19th-century Old Believer icon of Saint Nicholas the Wonderworker (1790–1810), formerly kept in Mitkovka. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Святы Мікалай Цудатворац» (1790–1810), бытаваў у в. Міцькаўка. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Святой Николай Чудотворец» (1790–1810), бытовала в д. Митьковка. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '18th-century icons', '19th-century icons', 'Icons of Saint Nicholas', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-chetirehchastnaja-3',
		'filename': 'Four-part Orthodox icon with Christ Pantocrator and Theotokos (1801-1850) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1801|1850}}',
		'description_en': 'First half of the 19th-century four-part Orthodox icon depicting Christ Pantocrator, the Annunciation/Feast scene, Our Lady of Kazan, and a monastic saint on gilded ground (1801–1850). Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Чатырохчасткавы абраз (1801–1850). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона четырёхчастная (1801–1850). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Orthodox icons', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-spas-nerukotvorniji-10',
		'filename': 'Icon of the Holy Face Mandylion held by Archangels Michael, Raphael, and Gabriel (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Vetka-school icon of the Holy Face (Mandylion) held aloft by Archangels Michael, Raphael, and Gabriel with three narrative medallions below. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Спас Нерукатворны», які трымаюць архангелы Міхаіл, Рафаіл і Гаўрыіл (XIX ст.). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Спас Нерукотворный», плат которого держат архангелы Михаил, Рафаил и Гавриил (XIX в.). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Mandylion', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-trinadcatiklejimovaja',
		'filename': 'Thirteen-compartment icon with Twelve Great Feasts (1790-1810) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1790|1810}}',
		'description_en': 'Turn-of-the-19th-century thirteen-compartment Orthodox liturgical icon on gold ground (1790–1810). Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Трынаццацікляймовы абраз (1790–1810). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона тринадцатиклеймовая (1790–1810). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '18th-century icons', '19th-century icons', 'Orthodox icons', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-feodosiji-uglichskiji-uglickiji',
		'filename': 'Icon of Saint Theodosius of Chernihiv from Gomel (1891-1899) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1891|1899}}',
		'description_en': 'Late 19th-century Orthodox icon of Saint Theodosius of Chernihiv (Uglitsky, 1630s–1696, canonized 1896), formerly kept in Gomel (1891–1899). Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Свяціцель Феадосій Чарнігаўскі (Угліцкі)» (1891–1899), бытаваў у Гомелі. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Феодосий Углицкий (Черниговский)» (1891–1899), бытовала в Гомеле. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Orthodox icons', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-semiklejimovaja',
		'filename': 'Seven-compartment Orthodox icon (1780-1810) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1780|1810}}',
		'description_en': 'Turn-of-the-19th-century seven-compartment Orthodox devotional icon combining images of Christ, the Theotokos, and saints (1780–1810). Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Сямікляймовы абраз (1780–1810). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона семиклеймовая (1780–1810). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '18th-century icons', '19th-century icons', 'Orthodox icons', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-bogomater-blagouhanniji-cvet',
		'filename': 'Icon of the Theotokos Fragrant Flower (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of the Theotokos "Fragrant Flower" ("Blagoukhanny Tsvet") originating from Gomel Region. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Маці Божая Духмяная кветка» (XIX ст.), паходзіць з Гомельскай вобласці. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Богоматерь Благоуханный цвет» (XIX в.), бытовала на территории Гомельской области. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-spas-nerukotvorniji-27',
		'filename': 'Icon of the Holy Face Mandylion with narrative medallions (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Vetka-school icon of the Holy Face (Mandylion) flanked by archangels with three narrative medallions along the bottom. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Спас Нерукатворны» з трыма клеймамі ўнізе (XIX ст.). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Спас Нерукотворный» с тремя клеймами внизу (XIX в.). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Mandylion', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-svjatoji-pantelejimon',
		'filename': 'Folk icon of Saint Great Martyr Pantaleon with floral background (1850-1899) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1850|1899}}',
		'description_en': 'Second half of the 19th-century Belarusian folk icon of Saint Great Martyr Pantaleon holding his medicine box and spoon against painted foliage. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Народны абраз «Святы Панцеляймон» на кветкавым фоне (1850–1899). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Народная икона «Святой Пантелеймон» на цветочном фоне (1850–1899). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Pantaleon', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-ioann-voinstvenniji-2',
		'filename': 'Dated icon of Saint John the Warrior from Vetka (1877) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '1877',
		'description_en': 'Dated 1877 Vetka-school icon of Saint John the Warrior holding a cross and spear on chased gold ground, originating from the town of Vetka. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Іаан Воін» веткаўскай школы (1877), паходзіць з г. Ветка. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Иоанн Воин» ветковской школы (1877), бытовала в г. Ветка. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Orthodox icons', 'Vietka', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-celebnik-2',
		'filename': 'Thirty-three-compartment Healing Saints icon Tselebnik (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox "Tselebnik" icon comprising 33 compartments of intercessor and healing saints around Christ. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Трыццацітрохкляймовы абраз «Цалебнік» (XIX ст.). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Тридцатитрёхклеймовая икона «Целебник» (XIX в.). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Orthodox icons', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-svjatoji-georgiji-pobedonosec-2',
		'filename': 'Icon of Saint George the Victorious from Akshynka, Vetka District (1801-1850) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1801|1850}}',
		'description_en': 'First half of the 19th-century icon of Saint George the Victorious on horseback slaying the dragon, originating from Akshynka village, Vetka District. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Святы Георгій Пераможца» (1801–1850), паходзіць з в. Акшынка Веткаўскага раёна. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Святой Георгий Победоносец» (1801–1850), бытовала в д. Акшинка Ветковского района. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint George', 'Vietka District', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-bogomater-troeruchica-5',
		'filename': 'Folk icon of the Three-handed Theotokos with roses from Aharodnya, Dobrush District (1880-1899) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1880|1899}}',
		'description_en': 'Late 19th-century Belarusian folk icon of the Three-handed Theotokos (Trojeručica) with painted roses, originating from Aharodnya village, Dobrush District (1880–1899). Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Народны абраз «Маці Божая Траяручыца» з ружамі (1880–1899), паходзіць з в. Агародня Добрушскага раёна. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Народная икона «Богоматерь Троеручица» с розами (1880–1899), бытовала в д. Огородня Добрушского района. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Dobruš District', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-georgiji-pobedonosec-8',
		'filename': 'Icon of Saint George the Victorious from Lomysh, Khoiniki District (1850-1899) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1850|1899}}',
		'description_en': 'Second half of the 19th-century icon of Saint George the Victorious on horseback, originating from Lomysh village, Khoiniki District. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Георгій Пераможца» (1850–1899), паходзіць з в. Ломыш Хойніцкага раёна. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Георгий Победоносец» (1850–1899), бытовала в д. Ломыш Хойникского района. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint George', 'Chojniki District', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-spas-nerukotvorniji-2',
		'filename': 'Icon of the Holy Face Mandylion from Vetka District (1801-1850) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1801|1850}}',
		'description_en': 'First half of the 19th-century Vetka-school icon of the Holy Face (Mandylion) originating from Vetka District and Gomel (1801–1850). Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Спас Нерукатворны» (1801–1850), паходзіць з Веткаўскага раёна і Гомеля. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Спас Нерукотворный» (1801–1850), бытовала в Ветковском районе и Гомеле. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Mandylion', 'Vietka District', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-gospod-vsederzhitel-2',
		'filename': 'Icon of Christ Pantocrator from Gomel (1850-1899) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1850|1899}}',
		'description_en': 'Second half of the 19th-century icon of Christ Pantocrator blessing and holding an open Gospel book, formerly kept in Gomel. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Гасподзь Уседзяржыцель» (1850–1899), бытаваў у Гомелі. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Господь Вседержитель» (1850–1899), бытовала в Гомеле. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Christ Pantocrator', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-georgiji-pobedonosec-10',
		'filename': 'Folk icon of Winged Archangel or Warrior Saint from Buda-Kashalyova District (1850-1899) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1850|1899}}',
		'description_en': 'Second half of the 19th-century Belarusian folk icon (cataloged under Saint George / Archangel Michael) with sword and cross-bearing shield, originating from Buda-Kashalyova District. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Народны абраз святога воіна / Архістратыга Міхаіла (1850–1899), паходзіць з Буда-Кашалёўскага раёна. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Народная икона (в каталоге «Георгий Победоносец», с надписью «Архистратиг Михаил», 1850–1899), бытовала в Буда-Кошелёвском районе. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Michael', 'Buda-Kašaliova District', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-bogomater-smolenskaja-3',
		'filename': 'Icon of Our Lady of Smolensk from Babichy, Chachersk District (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century icon of Our Lady of Smolensk (Babichy icon-painting tradition), originating from Babichy village in Chachersk District, Gomel Region. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Маці Божая Смаленская» бабіцкай традыцыі (XIX ст.), паходзіць з в. Бабічы Чачэрскага раёна. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Богоматерь Смоленская» (XIX в.), бытовала в д. Бабичи Чечерского района Гомельской области. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Our Lady of Smolensk', 'Icons of Virgin Mary', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-arhistratig-mihail-2',
		'filename': 'Icon of Archangel Michael in Roman armor from Gomel (1850-1899) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1850|1899}}',
		'description_en': 'Second half of the 19th-century icon of Archangel Michael in plumed helmet and armor holding a fiery sword and shield, formerly kept in Gomel. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Архістратыг Міхаіл» у даспехах (1850–1899), бытаваў у Гомелі. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Архистратиг Михаил» в доспехах (1850–1899), бытовала в Гомеле. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Michael', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-svjataja-varvara-6',
		'filename': 'Folk icon of Saint Barbara with painted roses from Gomel Region (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Belarusian folk icon of Saint Great Martyr Barbara flanked by painted roses, originating from Gomel Region. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Народны абраз «Святая Варвара» з ружамі (XIX ст.), паходзіць з Гомельскай вобласці. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Народная икона «Святая Варвара» с розами (XIX в.), бытовала на территории Гомельской области. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Barbara', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-bogomater-troeruchica',
		'filename': 'Folk icon of the Three-handed Theotokos with red blossoms from Gomel Region (1850-1899) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1850|1899}}',
		'description_en': 'Second half of the 19th-century Belarusian folk icon of the Three-handed Theotokos (Trojeručica) with red blossoms in the upper corners, originating from Gomel Region. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Народны абраз «Маці Божая Траяручыца» з кветкамі (1850–1899), паходзіць з Гомельскай вобласці. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Народная икона «Богоматерь Троеручица» с цветами (1850–1899), бытовала на территории Гомельской области. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-savaof',
		'filename': 'Icon of God the Father Sabaoth from Makovye, Gomel District (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century icon of God the Father (Lord Sabaoth) with triangular halo and cherubim, originating from Makovye village, Gomel District. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Саваоф» (XIX ст.), паходзіць з в. Макаўе Гомельскага раёна. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Саваоф» (XIX в.), бытовала в д. Маковье Гомельского района. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'God the Father in art', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-svjataja-varvara-4',
		'filename': 'Icon of Saint Barbara holding chalice from Gomel (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century icon of Saint Great Martyr Barbara holding a golden chalice, formerly kept in Gomel. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Святая Варвара» з чашай (XIX ст.), бытаваў у Гомелі. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Святая Варвара» с чашей (XIX в.), бытовала в Гомеле. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Barbara', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-svjataja-natalja',
		'filename': 'Church icon of Saint Natalia from Gomel Region (1850-1899) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1850|1899}}',
		'description_en': 'Second half of the 19th-century full-length church icon of Saint Martyr Natalia holding a palm branch, originating from Gomel Region. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Храмавы абраз «Святая Наталля» (1850–1899), паходзіць з Гомельскай вобласці. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Храмовая икона «Святая Наталья» (1850–1899), бытовала на территории Гомельской области. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Orthodox icons', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-bogomater-troeruchica-beloberezhskaja',
		'filename': 'Icon of the Beloberezhskaya Three-handed Theotokos from Gomel Region (1850-1899) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1850|1899}}',
		'description_en': 'Second half of the 19th-century icon of the Beloberezhskaya Three-handed Theotokos (Trojeručica), originating from Gomel Region. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Маці Божая Траяручыца Белабярэжская» (1850–1899), паходзіць з Гомельскай вобласці. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Богоматерь Троеручица Белобережская» (1850–1899), бытовала на территории Гомельской области. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-svjatoji-vasiliji-2',
		'filename': 'Folk icon of Saint Basil with painted roses from Buda-Kashalyova District (1850-1899) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1850|1899}}',
		'description_en': 'Second half of the 19th-century Belarusian folk icon of Saint Basil (or Saint Blaise) in bishop’s mitre surrounded by painted roses, originating from Buda-Kashalyova District. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Народны абраз «Святы Васіль» з ружамі (1850–1899), паходзіць з Буда-Кашалёўскага раёна. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Народная икона «Святой Василий» с розами (1850–1899), бытовала в Буда-Кошелёвском районе. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Orthodox icons', 'Buda-Kašaliova District', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-nikolaji-chudotvorec-17',
		'filename': 'Folk icon of Saint Nicholas the Wonderworker with floral wreath from Vetka District (1850-1899) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1850|1899}}',
		'description_en': 'Second half of the 19th-century Belarusian folk icon of Saint Nicholas in mitre framed by painted roses, found in Vetka District. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Народны абраз «Мікалай Цудатворац» з ружамі (1850–1899), знойдзены ў Веткаўскім раёне. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Народная икона «Николай Чудотворец» с розами (1850–1899), найдена в Ветковском районе Гомельской области. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Nicholas', 'Vietka District', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-svjatoji--nikolaji-chudotvorec',
		'filename': 'Icon of Saint Nicholas the Wonderworker with open Gospel from Gomel Region (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of Saint Nicholas the Wonderworker holding an open Gospel book, flanked by Christ and the Theotokos, originating from Gomel Region. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Святы Мікалай Цудатворац» з адкрытым Евангеллем (XIX ст.), паходзіць з Гомельскай вобласці. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Святой Николай Чудотворец» с раскрытым Евангелием (XIX в.), бытовала на территории Гомельской области. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Nicholas', 'Gomel Palace complex'),
	},
]


def main() -> None:
	'''Upload all 52 verified Batch 19 Gomel Palace icons to Commons and audit.'''
	os.environ['PYWIKIBOT_DIR'] = DEFAULT_PYWIKIBOT_DIR
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	base_dir = Path('downloads/batch18')
	receipts_path = Path('batch19_receipts.json')
	receipts: list[dict[str, Any]] = json.loads(receipts_path.read_text(encoding='utf-8')) if receipts_path.exists() else []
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

	print(f'BATCH 19 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
