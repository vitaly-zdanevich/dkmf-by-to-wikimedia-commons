'''Upload curated, visually & legally verified Batch 17 (26 Polotsk frescoes/icons & Navahrudak icons).

Covers frameless 18th-19th-century wall fresco fragments and Orthodox icons from
two Belarusian regional museum collections:
- 9 works from the National Polotsk Historical and Cultural Museum-Reserve, including
  four 1833-1885 wall fresco fragments, a high-resolution (1600x1321) 1701-1750 icon
  of the Holy Trinity, and 18th-19th-century Polotsk icons
- 17 frameless 19th-century icons from the Navahrudak Historical and Local Lore Museum.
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
	# --- A. National Polotsk Historical and Cultural Museum-Reserve (9) ---
	{
		'slug': 'sviataia-troitca',
		'filename': 'Icon of the Holy Trinity (1701-1750) - Polotsk Museum-Reserve.jpg',
		'date_wikitext': '{{other date|between|1701|1750}}',
		'description_en': 'First half of the 18th-century Belarusian icon of the Old Testament Holy Trinity showing the three angels seated at a round table with Abraham and Sarah (1701–1750). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Абраз «Святая Троіца» (1701–1750): тры анёлы за сталом з Абрагамам і Сарай. Са збору Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Икона «Святая Троица» (1701–1750): три ангела за столом с Авраамом и Саррой. Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Icons in Belarus', '18th-century icons', 'Icons of the Holy Trinity', 'Polotsk'),
	},
	{
		'slug': 'nikolaji-chudotvorec-1',
		'filename': 'Icon of Saint Nicholas the Wonderworker with town architecture (1701-1750) - Polotsk Museum-Reserve.jpg',
		'date_wikitext': '{{other date|between|1701|1750}}',
		'description_en': 'First half of the 18th-century icon of Saint Nicholas the Wonderworker standing in full bishop’s vestments flanked by detailed architectural cityscapes and clouds above (1701–1750). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Абраз «Мікола Цудатворца» ў поўны рост на фоне гарадской архітэктуры (1701–1750). Са збору Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Икона «Николай Чудотворец» в полный рост на фоне городской архитектуры (1701–1750). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Icons in Belarus', '18th-century icons', 'Icons of Saint Nicholas', 'Polotsk'),
	},
	{
		'slug': 'chudo-georgija-nad-zmeem',
		'filename': 'Icon of the Miracle of Saint George and the Dragon (1701-1796) - Polotsk Museum-Reserve.jpg',
		'date_wikitext': '{{other date|century|18}}',
		'description_en': '18th-century Belarusian baroque icon of the Miracle of Saint George slaying the Dragon on a rearing white horse (1701–1796). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Абраз «Цуд Георгія аб змеі» (XVIII ст.). Са збору Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Икона «Чудо Георгия над змеем» (XVIII в.). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Icons in Belarus', '18th-century icons', 'Icons of Saint George', 'Polotsk'),
	},
	{
		'slug': 'abraz-zachacce-svjatoji-ganni',
		'filename': 'Icon of the Conception of Saint Anne (19th century) - Polotsk Museum-Reserve.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon depicting the Annunciation to Saint Anne in the garden with an angel appearing in clouds above. Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Абраз «Зачацце святой Ганны» (XIX ст.). Са збору Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Икона «Зачатие святой Анны» (XIX в.). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Orthodox icons', 'Polotsk'),
	},
	{
		'slug': 'car-careji',
		'filename': 'Arched icon of Christ King of Kings enthroned (19th century) - Polotsk Museum-Reserve.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century arched icon of Christ "King of Kings" enthroned in imperial and episcopal vestments holding an orb. Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Абраз «Цар Царам» (XIX ст.). Са збору Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Икона «Царь Царей» (XIX в.). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Christ the King', 'Icons of Jesus Christ', 'Polotsk'),
	},
	{
		'slug': 'scenaps-fragment-anel',
		'filename': 'Wall fresco fragment Angel from Polotsk Transfiguration Church (1885) - Polotsk Museum-Reserve.jpg',
		'date_wikitext': '1885',
		'description_en': 'Detached wall fresco fragment depicting a full-length Angel (1885, Polotsk). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Фрагмент сценапісу «Анёл» (1885). Са збору Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Фрагмент стенописи «Ангел» (1885). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('19th-century religious paintings', 'Polotsk'),
	},
	{
		'slug': 'scenaps-fragment-cuda-u-kane-gallejiskaji',
		'filename': 'Wall fresco fragment Miracle at the Wedding at Cana (1833) - Polotsk Museum-Reserve.jpg',
		'date_wikitext': '1833',
		'description_en': 'Detached 1833 wall fresco fragment depicting the Miracle at the Wedding at Cana. Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Фрагмент сценапісу «Цуда ў Кане Галілейскай» (1833). Са збору Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Фрагмент стенописи «Чудо в Кане Галилейской» (1833). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('19th-century religious paintings', 'Polotsk'),
	},
	{
		'slug': 'scenaps-fragment-svjatija-pakutnk-raman--knjaz-vjachasla-cheshsk',
		'filename': 'Wall fresco fragment Holy Martyrs Romanus and Prince Wenceslaus of Bohemia (1833) - Polotsk Museum-Reserve.jpg',
		'date_wikitext': '1833',
		'description_en': 'Detached 1833 wall fresco fragment depicting the Holy Martyrs Romanus and Prince Wenceslaus of Bohemia. Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Фрагмент сценапісу «Святыя пакутнікі Раман і князь Вячаслаў Чэшскі» (1833). Са збору Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Фрагмент стенописи «Святые мученики Роман и князь Вячеслав Чешский» (1833). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('19th-century religious paintings', 'Polotsk'),
	},
	{
		'slug': 'scenaps-fragment-strashni-sud-lona-araamava',
		'filename': 'Wall fresco fragment Last Judgment, Bosom of Abraham (1833) - Polotsk Museum-Reserve.jpg',
		'date_wikitext': '1833',
		'description_en': 'Detached 1833 wall fresco fragment depicting the Last Judgment ("Bosom of Abraham"). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Фрагмент сценапісу «Страшны суд. Лона Аўраамава» (1833). Са збору Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Фрагмент стенописи «Страшный суд. Лоно Авраамово» (1833). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('19th-century religious paintings', 'Last Judgment', 'Polotsk'),
	},
	# --- B. Navahrudak Historical and Local Lore Museum (17) ---
	{
		'slug': 'abraz-svjati-prarok-aan-hrisccel',
		'filename': 'Icon of Saint Prophet John the Baptist (19th century) - Navahrudak Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of Saint Prophet John the Baptist holding a scroll. Collection of the Navahrudak Historical and Local Lore Museum.',
		'description_be': 'Абраз «Святы Прарок Іаан Хрысціцель» (XIX ст.). Са збору Навагрудскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Святой Пророк Иоанн Креститель» (XIX в.). Из собрания Новогрудского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of John the Baptist', 'Navahrudak'),
	},
	{
		'slug': 'abraz-mac-bozhaja-trohruchica',
		'filename': 'Icon of the Three-handed Theotokos Trojerucica (1881-1900) - Navahrudak Museum.jpg',
		'date_wikitext': '{{other date|between|1881|1900}}',
		'description_en': 'Late 19th-century Orthodox icon of the Three-handed Theotokos (Trojeručica) (1881–1900). Collection of the Navahrudak Historical and Local Lore Museum.',
		'description_be': 'Абраз «Маці Божая Трохручыца» (1881–1900). Са збору Навагрудскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Богоматерь Троеручица» (1881–1900). Из собрания Новогрудского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Navahrudak'),
	},
	{
		'slug': 'abraz-svjati-davd-z-dvuma-svjatim-perad-spasam-na-ablakah',
		'filename': 'Icon of Saint David and two saints before Christ in clouds (1881-1900) - Navahrudak Museum.jpg',
		'date_wikitext': '{{other date|between|1881|1900}}',
		'description_en': 'Late 19th-century Orthodox icon depicting Saint David with two standing saints beneath Christ in clouds (1881–1900). Collection of the Navahrudak Historical and Local Lore Museum.',
		'description_be': 'Абраз «Святы Давід з двума святымі перад Спасам на аблаках» (1881–1900). Са збору Навагрудскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Святой Давид с двумя святыми перед Спасом на облаках» (1881–1900). Из собрания Новогрудского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Orthodox icons', 'Navahrudak'),
	},
	{
		'slug': 'abraz-mac-bozhaja-neapalmaja-kupna-6',
		'filename': 'Icon of the Theotokos of the Burning Bush (19th century) - Navahrudak Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of the Theotokos of the Burning Bush ("Neopalimaya Kupina") within an eight-pointed star of red and dark-green rhombuses. Collection of the Navahrudak Historical and Local Lore Museum.',
		'description_be': 'Абраз «Маці Божая Неапалімая Купіна» (XIX ст.). Са збору Навагрудскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Богоматерь Неопалимая Купина» (XIX в.). Из собрания Новогрудского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Burning bush', 'Icons of Virgin Mary', 'Navahrudak'),
	},
	{
		'slug': 'abraz-gaspodz-usedzjarzhicel-28',
		'filename': 'Icon of Christ Pantocrator with open Gospel (1881-1900) - Navahrudak Museum.jpg',
		'date_wikitext': '{{other date|between|1881|1900}}',
		'description_en': 'Late 19th-century Orthodox icon of Christ Pantocrator blessing and holding an open Gospel book (1881–1900). Collection of the Navahrudak Historical and Local Lore Museum.',
		'description_be': 'Абраз «Гасподзь Уседзяржыцель» (1881–1900). Са збору Навагрудскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Господь Вседержитель» (1881–1900). Из собрания Новогрудского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Christ Pantocrator', 'Navahrudak'),
	},
	{
		'slug': 'abraz-svjatija-kacjarina-sjamen-aan-alena-perad-spasam-na-ablokah',
		'filename': 'Icon of Saints Catherine, Simeon, John, and Helena before Christ (19th century) - Navahrudak Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox family icon depicting Saints Catherine, Simeon, John, and Helena standing beneath Christ in clouds. Collection of the Navahrudak Historical and Local Lore Museum.',
		'description_be': 'Абраз «Святыя Кацярына, Сямён, Іаан, Алена перад Спасам на аблоках» (XIX ст.). Са збору Навагрудскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Святые Екатерина, Семён, Иоанн, Елена перед Спасом на облаках» (XIX в.). Из собрания Новогрудского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Orthodox icons', 'Navahrudak'),
	},
	{
		'slug': 'abraz-svjati-georgji-peramaganosec',
		'filename': 'Icon of Saint George the Victorious slaying the Dragon (1881-1900) - Navahrudak Museum.jpg',
		'date_wikitext': '{{other date|between|1881|1900}}',
		'description_en': 'Late 19th-century Orthodox icon of Saint George the Victorious mounted on a white horse spearing the dragon before a fortified tower (1881–1900). Collection of the Navahrudak Historical and Local Lore Museum.',
		'description_be': 'Абраз «Святы Георгій Перамаганосец» (1881–1900). Са збору Навагрудскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Святой Георгий Победоносец» (1881–1900). Из собрания Новогрудского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint George', 'Navahrudak'),
	},
	{
		'slug': 'abraz-svjati-mkalaji-4',
		'filename': 'Icon of Saint Nicholas with open Gospel and border saints (19th century) - Navahrudak Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of Saint Nicholas the Wonderworker holding an open Gospel book, flanked by Christ and the Theotokos. Collection of the Navahrudak Historical and Local Lore Museum.',
		'description_be': 'Абраз «Святы Мікалай» з адкрытым Евангеллем (XIX ст.). Са збору Навагрудскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Святой Николай» с раскрытым Евангелием (XIX в.). Из собрания Новогрудского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Nicholas', 'Navahrudak'),
	},
	{
		'slug': 'abraz-mac-bozhaja-z-dzcem-5',
		'filename': 'Icon of Our Lady of Kazan on dark ground (19th century) - Navahrudak Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of the Theotokos with the Christ Child (Our Lady of Kazan type) with gilded halos. Collection of the Navahrudak Historical and Local Lore Museum.',
		'description_be': 'Абраз «Маці Божая з дзіцём» (XIX ст.). Са збору Навагрудскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Богоматерь с ребёнком» (XIX в.). Из собрания Новогрудского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Our Lady of Kazan', 'Icons of Virgin Mary', 'Navahrudak'),
	},
	{
		'slug': 'abraz-razhastvo-mac-bozhaji',
		'filename': 'Icon of the Nativity of the Theotokos (1881-1900) - Navahrudak Museum.jpg',
		'date_wikitext': '{{other date|between|1881|1900}}',
		'description_en': 'Late 19th-century multi-scene Orthodox icon of the Nativity of the Theotokos (1881–1900). Collection of the Navahrudak Historical and Local Lore Museum.',
		'description_be': 'Абраз «Ражаство Маці Божай» (1881–1900). Са збору Навагрудскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Рождество Богоматери» (1881–1900). Из собрания Новогрудского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Navahrudak'),
	},
	{
		'slug': 'abraz-mkalaji-cudatvorac-9',
		'filename': 'Icon of Saint Nicholas the Wonderworker on gilded halo (1881-1900) - Navahrudak Museum.jpg',
		'date_wikitext': '{{other date|between|1881|1900}}',
		'description_en': 'Late 19th-century Orthodox icon of Saint Nicholas the Wonderworker with golden halo holding a closed Gospel book (1881–1900). Collection of the Navahrudak Historical and Local Lore Museum.',
		'description_be': 'Абраз «Мікалай Цудатворац» (1881–1900). Са збору Навагрудскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Николай Чудотворец» (1881–1900). Из собрания Новогрудского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Nicholas', 'Navahrudak'),
	},
	{
		'slug': 'abraz-car-slavi',
		'filename': 'Icon of Christ King of Glory enthroned (1881-1900) - Navahrudak Museum.jpg',
		'date_wikitext': '{{other date|between|1881|1900}}',
		'description_en': 'Late 19th-century Orthodox icon of Christ "King of Glory" seated enthroned in crown and vestments holding an orb (1881–1900). Collection of the Navahrudak Historical and Local Lore Museum.',
		'description_be': 'Абраз «Цар Славы» (1881–1900). Са збору Навагрудскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Царь Славы» (1881–1900). Из собрания Новогрудского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Christ the King', 'Icons of Jesus Christ', 'Navahrudak'),
	},
	{
		'slug': 'abraz-neapalmaja-kupna-2',
		'filename': 'Icon of the Burning Bush with brown borders (1881-1900) - Navahrudak Museum.jpg',
		'date_wikitext': '{{other date|between|1881|1900}}',
		'description_en': 'Late 19th-century Orthodox icon of the Burning Bush ("Neopalimaya Kupina") framed by dark-brown painted margins (1881–1900). Collection of the Navahrudak Historical and Local Lore Museum.',
		'description_be': 'Абраз «Неапалімая купіна» (1881–1900). Са збору Навагрудскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Неопалимая купина» (1881–1900). Из собрания Новогрудского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Burning bush', 'Icons of Virgin Mary', 'Navahrudak'),
	},
	{
		'slug': 'abraz-spas-usedzjarzhicel-na-ablokah',
		'filename': 'Arched icon of Christ Pantocrator on clouds (19th century) - Navahrudak Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century arched Orthodox icon of Christ Pantocrator emerging from clouds holding a cross-topped orb. Collection of the Navahrudak Historical and Local Lore Museum.',
		'description_be': 'Абраз «Спас Уседзяржыцель на аблоках» (XIX ст.). Са збору Навагрудскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Спас Вседержитель на облаках» (XIX в.). Из собрания Новогрудского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Christ Pantocrator', 'Navahrudak'),
	},
	{
		'slug': 'abraz-mkalaji-cudatvorac-2',
		'filename': 'Icon of Saint Nicholas the Wonderworker in mitre on gold ground (1881-1900) - Navahrudak Museum.jpg',
		'date_wikitext': '{{other date|between|1881|1900}}',
		'description_en': 'Late 19th-century Orthodox icon of Saint Nicholas the Wonderworker in bishop’s mitre flanked by Christ and the Theotokos on clouds (1881–1900). Collection of the Navahrudak Historical and Local Lore Museum.',
		'description_be': 'Абраз «Мікалай Цудатворац» у мітры (1881–1900). Са збору Навагрудскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Николай Чудотворец» в митре (1881–1900). Из собрания Новогрудского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Nicholas', 'Navahrudak'),
	},
	{
		'slug': 'abraz-svjati-mkalaji-18',
		'filename': 'Folk icon of Saint Nicholas with floral background (19th century) - Navahrudak Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Belarusian folk icon of Saint Nicholas in mitre flanked by floral ornaments on a white ground. Collection of the Navahrudak Historical and Local Lore Museum.',
		'description_be': 'Народны абраз «Святы Мікалай» з кветкавым арнаментам (XIX ст.). Са збору Навагрудскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Народная икона «Святой Николай» с цветочным орнаментом (XIX в.). Из собрания Новогрудского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Nicholas', 'Navahrudak'),
	},
	{
		'slug': 'abraz-svjati-mkalaji-14',
		'filename': 'Icon of Saint Nicholas with open Gospel and standing border saints (19th century) - Navahrudak Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of Saint Nicholas blessing and holding an open Gospel book with standing saints on both borders. Collection of the Navahrudak Historical and Local Lore Museum.',
		'description_be': 'Абраз «Святы Мікалай» са святымі на палях (XIX ст.). Са збору Навагрудскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Икона «Святой Николай» со святыми на полях (XIX в.). Из собрания Новогрудского историко-краеведческого музея.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Nicholas', 'Navahrudak'),
	},
]


def main() -> None:
	'''Upload all 26 verified Batch 17 Polotsk and Navahrudak works to Commons and audit.'''
	os.environ['PYWIKIBOT_DIR'] = DEFAULT_PYWIKIBOT_DIR
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	base_dir = Path('downloads/batch17')
	receipts_path = Path('batch17_receipts.json')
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

		summary = f'Upload public domain Belarusian museum icon/fresco from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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

	print(f'BATCH 17 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
