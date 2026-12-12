'''Upload Batch 34: 44 visually verified unique Belarusian manuscripts, Tatar Kitabs/Hamails, icons, engravings, and unhosted National Art Museum works.

Combines:
- 14 unique pre-1906 manuscripts: Belarusian Lipka Tatar Kitabs (1830, 1850),
  illuminated Hamail (1900), manuscript Qurans (1817, 1830, 1863), Old Believer
  Znamenny chant manuscripts (1800, 1899), and 1754-1891 Catholic/Orthodox parish registers
- 8 unframed Belarusian icons & museum engravings/drawings (1859 St. Euphrosyne of Polotsk,
  1867 Blessing of the Children, late 19th-c. Polotsk four-part icon, 1873 Vetka Faith/Hope/Love/Sophia,
  1900 Chachersk St. George, Perugino/Huyot Madonna engraving, Vasily Meshkov 1919 drawing,
  Valentin Serov 1911 sketch)
- 22 unhosted National Art Museum of Belarus paintings by verified-deceased masters
  (Hipolit Horawski 1863 January Uprising "At the Cross", Apolinary Horawski x5,
  Lev Alperovich x3, Stanislav Zhukovsky x3, Yury Pen 1903, Viktor Vasnetsov 1892,
  Ivan Kramskoi 1871, Vasily Polenov 1875, Vasily Vereshchagin, Konstantin Korovin 1889,
  Konstantin Makovsky 1889, Sergey Svetoslavsky, Semyon Nikiforov 1903, Arseny Shurygin)

Every item was visually verified as a flat 2D scan on contact sheets, SHA-1
deduplicated against Wikimedia Commons, checked against existing Commons titles,
and verified public domain in both Belarus and the United States.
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
	'Поленов В.Д. Василий Дмитриевич': 1927,
	'Каменев Л.Л. Лев Львович': 1886,
	'Макоўскі Канстанцін Ягоравіч': 1915,
	'Светославский С.И. Сергей Иванович': 1931,
	'Никифоров С.Г. Семён Гавриилович': 1912,
	'Верещагин В.В. Василий Васильевич': 1904,
	'Сцяпанаў Аляксей Сцяпанавіч': 1923,
	'Шурыгін Арсеній Мікалаевіч': 1873,
	'Васнецов В.М. Виктор Михайлович': 1926,
	'Крамской Іван Мікалаевіч': 1887,
	'Пэн Юдаль Мойшавіч': 1937,
	'Каровін Канстанцін Аляксеевіч': 1939,
	'Жукоўскі Станіслаў Юльянавіч': 1944,
	'Гараўскі Апалінарый Гілярыевіч': 1900,
	'Альпяровіч Леў Абрамавіч': 1913,
	'Huyot F.': 1921,
	'Perugino Pietro': 1523,
	'Мешков В.Н. Василий Никитич': 1946,
	'Серов В.А. Валентин Александрович': 1911,
}


ITEMS: list[dict[str, Any]] = [
	# --- 1. Belarusian Lipka Tatar Manuscripts, Znamenny Chants & Parish Registers (14) ---
	{
		'slug': 'kniga-rukapisnaia-raspevy-zbornik-staraverski-znamenny-speu',
		'filename': 'Old Believer Znamenny chant hook-notation manuscript Raspevy spread (c. 1800) - Polotsk Museum-Reserve.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|circa|1800}}',
		'description_en': 'High-resolution open spread of an Old Believer liturgical manuscript anthology ("Распевы", c. 1800) written in Church Slavonic with red-and-black Znamenny chant neumatic (hook) notation. Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Разгортка стараверскага рукапіснага зборніка «Распевы» са знаменнай крюкавай натацыяй (каля 1800). Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Разворот старообрядческого рукописного сборника «Распевы» со знаменной крюковой нотацией (ок. 1800). Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Znamenny chant', 'Old Believers', 'Polotsk', '18th-century manuscripts'),
	},
	{
		'slug': 'kniga-4-1',
		'filename': 'Old Believer illuminated Znamenny chant manuscript leaf with floral initial (1899) - Vetka Museum.jpg',
		'author_wikitext': 'Ivan Grigoryevich Bespalikov (19th-century Old Believer scribe)',
		'date_wikitext': '1899',
		'description_en': 'Illuminated manuscript leaf with polychrome floral initial, ornamental headpiece, and Znamenny chant notation (1899). Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Ілюмінаваны аркуш стараверскага рукапісу са знаменнай натацыяй і раслінным ініцыялам (1899). Зборы Веткаўскага музея стараабрадніцтва і беларускіх традыцый.',
		'description_ru': 'Иллюминированный лист старообрядческой рукописи со знаменной нотацией и растительным инициалом (1899). Из собрания Ветковского музея старообрядчества и белорусских традиций.',
		'categories': ('Znamenny chant', 'Old Believers', '19th-century manuscripts'),
		'allow_anon': True,
	},
	{
		'slug': 'knga-ktab',
		'filename': 'Belarusian Lipka Tatar manuscript Kitab in Belarusian Arabic script (c. 1830) - Navahrudak Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|circa|1830}}',
		'description_en': 'Open manuscript spread of a 19th-century Belarusian Lipka Tatar Kitab (c. 1830), a religious and literary miscellany written in the Belarusian Arabic alphabet. Collection of the Navahrudak Historical and Local Lore Museum.',
		'description_be': 'Разгортка беларуска-татарскага рукапіснага Кітаба (каля 1830), напісанага беларускім арабскім пісьмом. Зборы Навагрудскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Разворот белорусско-татарского рукописного Китаба (ок. 1830), написанного белорусским арабским письмом. Из собрания Новогрудского историко-краеведческого музея.',
		'categories': ('Belarusian Arabic alphabet', 'Lipka Tatars', '19th-century manuscripts'),
	},
	{
		'slug': 'kniga-kitab',
		'filename': 'Belarusian Lipka Tatar manuscript Kitab open spread (c. 1850) - Hrodna Museum of the History of Religion.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|circa|1850}}',
		'description_en': 'Open manuscript spread of a mid-19th-century Belarusian Lipka Tatar Kitab (c. 1850) written in black and red ink in Arabic script. Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Разгортка рукапіснага Кітаба сярэдзіны XIX ст. Зборы Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Разворот рукописного Китаба середины XIX в. Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Belarusian Arabic alphabet', 'Lipka Tatars', '19th-century manuscripts'),
	},
	{
		'slug': 'knga-hamal-5',
		'filename': 'Belarusian Lipka Tatar illuminated manuscript Hamail with geometric star and floral ornament (c. 1900) - Hrodna Museum of the History of Religion.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|circa|1900}}',
		'description_en': 'High-resolution illuminated spread of a Belarusian Lipka Tatar manuscript Hamail (prayer and devotional book, c. 1900) decorated with polychrome eight-pointed star and floral diagrams. Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Ілюмінаваная разгортка беларуска-татарскага рукапіснага Хамаіла з каляровымі геаметрычнымі і расліннымі арнаментамі (каля 1900). Зборы Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Иллюминированный разворот белорусско-татарского рукописного Хамаила с цветными геометрическими и растительными орнаментами (ок. 1900). Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Belarusian Arabic alphabet', 'Lipka Tatars', '19th-century manuscripts'),
	},
	{
		'slug': 'karan',
		'filename': 'Manuscript Quran copied by Ibrahim Miskievich in Belarus (1817) - Kletsk Museum.jpg',
		'author_wikitext': 'Ibrahim Miskievich (1817 scribe)',
		'date_wikitext': '1817',
		'description_en': 'High-resolution open spread of a manuscript Quran copied in 1817 by Belarusian Lipka Tatar scribe Ibrahim Miskievich. Collection of the Museum of the History of Kletsk Region.',
		'description_be': 'Разгортка рукапіснага Карана, перапісанага Ібрагімам Міськевічам у 1817 годзе. Зборы Музея гісторыі Клеччыны.',
		'description_ru': 'Разворот рукописного Корана, переписанного Ибрагимом Мискевичем в 1817 году. Из собрания Музея истории Клетчины.',
		'categories': ('Al-Quran', 'Lipka Tatars', '19th-century manuscripts'),
		'allow_anon': True,
	},
	{
		'slug': 'knga-karan-5',
		'filename': 'Belarusian Lipka Tatar manuscript Quran spread (c. 1830) - Navahrudak Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|circa|1830}}',
		'description_en': 'Open spread of a manuscript Quran (c. 1830) from the Belarusian Lipka Tatar community of the Navahrudak region. Collection of the Navahrudak Historical and Local Lore Museum.',
		'description_be': 'Разгортка рукапіснага Карана (каля 1830) з Навагрудчыны. Зборы Навагрудскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Разворот рукописного Корана (ок. 1830) с Новогрудчины. Из собрания Новогрудского историко-краеведческого музея.',
		'categories': ('Al-Quran', 'Lipka Tatars', '19th-century manuscripts'),
	},
	{
		'slug': 'knga-karan-2',
		'filename': 'Illuminated manuscript Quran with blue and gold marginal medallion (1863) - Hrodna Museum of the History of Religion.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1863',
		'description_en': 'High-resolution spread of an 1863 illuminated manuscript Quran with gilt and blue marginal rosette ornament. Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Разгортка ілюмінаванага рукапіснага Карана 1863 года з пазалочаным і блакітным арнаментам. Зборы Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Разворот иллюминированного рукописного Корана 1863 года с золочёным и голубым орнаментом. Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Al-Quran', 'Lipka Tatars', '19th-century manuscripts'),
	},
	{
		'slug': 'krezchenija-novopogostskogo-kostela-s-1754-po-1778-gg',
		'filename': 'Navapahost Catholic Church baptismal register 1754-1778 with red wax seals - Miory Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1754|1778}}',
		'description_en': '18th-century Catholic parish baptismal register of Navapahost Church covering 1754–1778, bearing official red wax seals. Collection of the Miory Historical and Ethnographic Museum.',
		'description_be': 'Метрычная кніга хрышчэнняў Навапагосцкага касцёла за 1754–1778 гады з сургучнымі пячаткамі. Зборы Міёрскага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Метрическая книга крещений Новопогостского костёла за 1754–1778 годы с сургучными печатями. Из собрания Миорского историко-этнографического музея.',
		'categories': ('Parish registers', 'Documents of Belarus', '18th-century manuscripts'),
	},
	{
		'slug': 'o-brakosochetavshihsja-i-umershih',
		'filename': 'Parish marriage and death metric register spread (1844) - Miory Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1844',
		'description_en': 'Open spread of an 1844 parish metric register recording marriages and deaths in Miory area, Belarus. Collection of the Miory Historical and Ethnographic Museum.',
		'description_be': 'Разгортка метрычнай кнігі аб шлюбах і памерлых за 1844 год. Зборы Міёрскага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Разворот метрической книги о бракосочетавшихся и умерших за 1844 год. Из собрания Миорского историко-этнографического музея.',
		'categories': ('Parish registers', 'Documents of Belarus', '19th-century manuscripts'),
	},
	{
		'slug': 'kniga-metricheskaia-tcerkovnaia',
		'filename': 'Church parish metric register spread (1849) - Miory Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1849',
		'description_en': 'Open spread of an 1849 church parish metric register preserved in Miory District, Belarus. Collection of the Miory Historical and Ethnographic Museum.',
		'description_be': 'Разгортка царкоўнай метрычнай кнігі за 1849 год. Зборы Міёрскага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Разворот церковной метрической книги за 1849 год. Из собрания Миорского историко-этнографического музея.',
		'categories': ('Parish registers', 'Documents of Belarus', '19th-century manuscripts'),
	},
	{
		'slug': 'predbrachnih-obiskov-pogostkogo-prihodskogo-kostela',
		'filename': 'Pahost Catholic parish premarital examination register spread (1864) - Miory Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1864',
		'description_en': 'Open spread of the 1864 premarital examination register of the Pahost Catholic parish church. Collection of the Miory Historical and Ethnographic Museum.',
		'description_be': 'Разгортка кнігі перадшлюбных вобыскаў Пагосцкага парафіяльнага касцёла за 1864 год. Зборы Міёрскага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Разворот книги предбрачных обысков Погостского приходского костёла за 1864 год. Из собрания Миорского историко-этнографического музея.',
		'categories': ('Parish registers', 'Documents of Belarus', '19th-century manuscripts'),
	},
	{
		'slug': 'o-rodivshihsja-brakosochetavshihsja-i-umershih-1',
		'filename': 'Church metric register of births marriages and deaths spread (1878) - Miory Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1878',
		'description_en': 'Open spread of an 1878 Imperial-era church metric register of births, marriages, and deaths. Collection of the Miory Historical and Ethnographic Museum.',
		'description_be': 'Разгортка царкоўнай метрычнай кнігі аб народжаных, шлюбах і памерлых за 1878 год. Зборы Міёрскага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Разворот церковной метрической книги о родившихся, бракосочетавшихся и умерших за 1878 год. Из собрания Миорского историко-этнографического музея.',
		'categories': ('Parish registers', 'Documents of Belarus', '19th-century manuscripts'),
	},
	{
		'slug': 'o-rodivshihsja-umershih-i-brakosochetavshihsja',
		'filename': 'Church metric register of births marriages and deaths spread (1891) - Miory Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1891',
		'description_en': 'Open spread of an 1891 church metric register of births, marriages, and deaths. Collection of the Miory Historical and Ethnographic Museum.',
		'description_be': 'Разгортка царкоўнай метрычнай кнігі за 1891 год. Зборы Міёрскага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Разворот церковной метрической книги за 1891 год. Из собрания Миорского историко-этнографического музея.',
		'categories': ('Parish registers', 'Documents of Belarus', '19th-century manuscripts'),
	},
	# --- 2. Unframed Belarusian Icons, Engravings & Rare Museum Drawings (8) ---
	{
		'slug': 'abraz-blaslaulenne-dziatcei',
		'filename': 'Yakau Ziankovich - Blessing of the Children religious painting (1867) - Hrodna Museum of the History of Religion.jpg',
		'author_wikitext': 'Yakau Ziankovich (19th-century Belarusian icon painter)',
		'date_wikitext': '1867',
		'description_en': 'High-resolution 1867 religious painting "Blessing of the Children" ("Благаслаўленне дзяцей") by Yakau Ziankovich. Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Абраз «Благаслаўленне дзяцей» (1867) працы Якава Зяньковіча. Зборы Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Икона «Благословение детей» (1867) работы Якова Зеньковича. Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Icons of Belarus', 'Eastern Orthodox icons'),
		'allow_anon': True,
		'use_artwork': True,
	},
	{
		'slug': 'abraz-svjataja-efrasnnja-polackaja',
		'filename': 'Nafonta Kalashnikava - Saint Euphrosyne of Polotsk icon (1859) - Hrodna Museum of the History of Religion.jpg',
		'author_wikitext': 'Nafonta Kalashnikava (19th-century icon painter)',
		'date_wikitext': '1859',
		'description_en': '1859 Belarusian icon of Saint Euphrosyne of Polotsk holding white lilies and a cross, painted by Nafonta Kalashnikava. Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Абраз «Святая Ефрасіння Полацкая» (1859) працы Нафонты Калашнікавай. Зборы Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Икона «Святая Евфросиния Полоцкая» (1859) работы Нафонты Калашниковой. Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Predslava Sviatoslavna of Vitebsk', 'Icons of Belarus', 'Eastern Orthodox icons'),
		'allow_anon': True,
		'use_artwork': True,
	},
	{
		'slug': 'abraz-uvaskresenne-hristova-mac-bozhaja-znamenne-vibranija-svjatija',
		'filename': 'Belarusian four-part Orthodox icon Resurrection Theotokos of the Sign and Chosen Saints (late 19th century) - Polotsk Museum-Reserve.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': 'Late 19th-century Belarusian Orthodox icon depicting the Resurrection of Christ, Our Lady of the Sign, and a synaxis of chosen saints. Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Абраз канца XIX ст. «Уваскрасенне Хрыстова. Маці Божая Знаменне. Выбраныя святыя». Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Икона конца XIX в. «Воскресение Христово. Богоматерь Знамение. Избранные святые». Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Icons of Belarus', 'Eastern Orthodox icons', 'Polotsk'),
		'use_artwork': True,
	},
	{
		'slug': 'ikona-vera-nadezhda-ljubov-i-mat-ih-sofija',
		'filename': 'Simon Yakovlev Zaytsev - Saints Faith Hope Love and Mother Sophia Old Believer icon (1873) - Vetka Museum.jpg',
		'author_wikitext': 'Simon Yakovlev Zaytsev (19th-century Old Believer icon painter)',
		'date_wikitext': '1873',
		'description_en': '1873 Vetka Old Believer icon of Martyrs Faith, Hope, Love, and their Mother Sophia by Simon Yakovlev Zaytsev. Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Стараверскі абраз 1873 года «Вера, Надзея, Любоў і маці іх Сафія» працы Сімана Якаўлева Зайцава. Зборы Веткаўскага музея.',
		'description_ru': 'Старообрядческая икона 1873 года «Вера, Надежда, Любовь и мать их София» работы Симона Яковлева Зайцева. Из собрания Ветковского музея.',
		'categories': ('Icons of Belarus', 'Eastern Orthodox icons', 'Old Believers'),
		'allow_anon': True,
		'use_artwork': True,
	},
	{
		'slug': 'ikona-georgiji-pobedonosec-4',
		'filename': 'Saint George the Victorious with border hagiographical scenes Belarusian icon (c. 1900) - Chachersk Museum.jpg',
		'author_wikitext': 'Uladzimir and Hauryła Herakou (c. 1900 icon painters)',
		'date_wikitext': '{{other date|circa|1900}}',
		'description_en': 'Late 19th / c. 1900 Belarusian icon of Saint George the Victorious slaying the dragon surrounded by border scenes including Prophet Elijah. Collection of the Chachersk Historical and Ethnographic Museum.',
		'description_be': 'Абраз «Георгій Перамаганосец» са сцэнамі жыція (каля 1900). Зборы Чачэрскага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Икона «Георгий Победоносец» с клеймами (ок. 1900). Из собрания Чечерского историко-этнографического музея.',
		'categories': ('Icons of Belarus', 'Eastern Orthodox icons', 'Saint George in art'),
		'allow_anon': True,
		'use_artwork': True,
	},
	{
		'slug': 'graviura-madonna-z-dzitcem-i-sv-roza-sa-sv-katciarynai',
		'filename': 'Jules Huyot after Pietro Perugino - Madonna and Child with Saints Rose and Catherine engraving (1901-1910) - Hrodna Museum of the History of Religion.jpg',
		'author_wikitext': 'Jules Huyot (1841–1921), after Pietro Perugino (1446–1523)',
		'date_wikitext': '{{other date|between|1901|1910}}',
		'description_en': 'High-resolution print engraving by Jules Huyot (1841–1921) after Pietro Perugino\'s (1446–1523) "Madonna and Child with Saints Rose and Catherine". Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Гравюра Жуля Юё паводле П’етра Перуджына «Мадонна з Дзіцём і св. Розай і Кацярынай» (1901–1910). Зборы Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Гравюра Жюля Юйо по Пьетро Перуджино «Мадонна с Младенцем и св. Розой и Екатериной» (1901–1910). Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Pietro Perugino',),
		'use_artwork': True,
	},
	{
		'slug': 'graficheskiji-list-portret-zavjalova',
		'filename': 'Vasily Meshkov - Portrait of Zavyalov drawing (1919) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Vasily Nikitich Meshkov (1868–1946)',
		'date_wikitext': '1919',
		'description_en': '1919 graphic portrait of Zavyalov by painter and draughtsman Vasily Meshkov (1868–1946). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Графічны партрэт Заўялава (1919) працы Васіля Мяшкова (1868–1946). Зборы Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Графический портрет Завьялова (1919) работы Василия Мешкова (1868–1946). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Drawings in the National Arts Museum of the Republic of Belarus',),
		'use_artwork': True,
	},
	{
		'slug': 'graficheskiji-list-medved-s-kontrabasom-iz-illjustraciji-k-basnjam-iakrilova--nabrosok',
		'filename': 'Valentin Serov - Bear with Double Bass Krylov fable sketch (1911) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Valentin Serov (1865–1911)',
		'date_wikitext': '1911',
		'description_en': '1911 pencil sketch "Bear with Double Bass" (illustration to Ivan Krylov\'s fables) by Valentin Serov (1865–1911). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Эскіз Валянціна Сярова (1865–1911) «Мядзведзь з кантрабасам» да баек І. А. Крылова (1911). Зборы Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Набросок Валентина Серова (1865–1911) «Медведь с контрабасом» к басням И. А. Крылова (1911). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Valentin Serov', 'Drawings in the National Arts Museum of the Republic of Belarus'),
		'use_artwork': True,
	},
	# --- 3. Unhosted National Art Museum of Belarus Paintings (22) ---
	{
		'slug': 'zhivopis-u-kresta-smert-povstanca',
		'filename': 'Hipolit Horawski - At the Cross Death of an Insurgent (1863) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Hipolit Horawski (1828–after 1864)',
		'date_wikitext': '1863',
		'description_en': '1863 historical painting "At the Cross. Death of an Insurgent" ("У креста. Смерть повстанца") by Belarusian painter Hipolit Horawski (born 1828), depicting a fallen rebel of the 1863–1864 January Uprising beside a roadside cross in winter. Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Карціна Іпаліта Гараўскага «Каля крыжа. Смерць паўстанца» (1863), прысвечаная паўстанню 1863–1864 гадоў. Зборы Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Картина Ипполита Горавского «У креста. Смерть повстанца» (1863), посвящённая восстанию 1863–1864 годов. Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('January Uprising in art', '19th-century paintings in the National Arts Museum of the Republic of Belarus'),
		'allow_anon': True,
		'use_artwork': True,
	},
	{
		'slug': 'zhivopis-portret-ll-kon-v-detstve',
		'filename': 'Yury Pen - Portrait of L. L. Kon in Childhood (1903) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Yury Pen}}',
		'date_wikitext': '1903',
		'description_en': '1903 oil portrait "Portrait of L. L. Kon in Childhood" by Vitebsk master Yehuda (Yury) Pen (1854–1937). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Партрэт Л. Л. Кон у дзяцінстве (1903) працы Юдаля Пэна (1854–1937). Зборы Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Портрет Л. Л. Кон в детстве (1903) работы Юделя Пэна (1854–1937). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Paintings by Yury Pen', '20th-century paintings in the National Arts Museum of the Republic of Belarus'),
		'use_artwork': True,
	},
	{
		'slug': 'zhivopis-njanja',
		'filename': 'Lev Alperovich - The Nanny (1910) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Lev Alperovich (1874–1913)',
		'date_wikitext': '1910',
		'description_en': '1910 painting "The Nanny" ("Няня") by Belarusian painter Lev Alperovich (1874–1913). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Карціна Льва Альпяровіча (1874–1913) «Няня» (1910). Зборы Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Картина Льва Альперовича (1874–1913) «Няня» (1910). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Lev Alperovich', '20th-century paintings in the National Arts Museum of the Republic of Belarus'),
		'use_artwork': True,
	},
	{
		'slug': 'zhivopis-parohod-u-berega',
		'filename': 'Lev Alperovich - Steamer by the Shore (1905) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Lev Alperovich (1874–1913)',
		'date_wikitext': '1905',
		'description_en': '1905 painting "Steamer by the Shore" ("Пароход у берега") by Belarusian painter Lev Alperovich (1874–1913). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Карціна Льва Альпяровіча (1874–1913) «Параход каля берага» (1905). Зборы Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Картина Льва Альперовича (1874–1913) «Пароход у берега» (1905). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Lev Alperovich', '20th-century paintings in the National Arts Museum of the Republic of Belarus'),
		'use_artwork': True,
	},
	{
		'slug': 'zhivopis-zhenzchina-u-morja',
		'filename': 'Lev Alperovich - Woman by the Sea (1905) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Lev Alperovich (1874–1913)',
		'date_wikitext': '1905',
		'description_en': '1905 study "Woman by the Sea" ("Женщина у моря") by Belarusian painter Lev Alperovich (1874–1913). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Эцюд Льва Альпяровіча (1874–1913) «Жанчына каля мора» (1905). Зборы Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Этюд Льва Альперовича (1874–1913) «Женщина у моря» (1905). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Lev Alperovich', '20th-century paintings in the National Arts Museum of the Republic of Belarus'),
		'use_artwork': True,
	},
	{
		'slug': 'zhivopis-kajuzchajasja-marija-magdalina',
		'filename': 'Apolinary Horawski - Penitent Mary Magdalene (1861) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Apolinary Horawski (1833–1900)',
		'date_wikitext': '1861',
		'description_en': '1861 painting "Penitent Mary Magdalene" ("Кающаяся Мария Магдалина") by Belarusian painter Apolinary Horawski (1833–1900). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Карціна Апалінарыя Гараўскага (1833–1900) «Марыя Магдаліна, якая каецца» (1861). Зборы Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Картина Аполлинария Горавского (1833–1900) «Кающаяся Мария Магдалина» (1861). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Apollinary Goravsky', '19th-century paintings in the National Arts Museum of the Republic of Belarus'),
		'use_artwork': True,
	},
	{
		'slug': 'zhivopis-portret-materi-2',
		'filename': 'Apolinary Horawski - Portrait of the Artists Mother (1868) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Apolinary Horawski (1833–1900)',
		'date_wikitext': '1868',
		'description_en': '1868 portrait "Portrait of Mother" by Belarusian painter Apolinary Horawski (1833–1900). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Партрэт маці (1868) працы Апалінарыя Гараўскага (1833–1900). Зборы Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Портрет матери (1868) работы Аполлинария Горавского (1833–1900). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Apollinary Goravsky', '19th-century portrait paintings in the National Arts Museum of the Republic of Belarus'),
		'use_artwork': True,
	},
	{
		'slug': 'zhivopis-portret-neizvestnoji-s-palitroji',
		'filename': 'Apolinary Horawski - Portrait of an Unknown Woman with a Palette (1867) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Apolinary Horawski (1833–1900)',
		'date_wikitext': '1867',
		'description_en': '1867 oval portrait "Portrait of an Unknown Woman with a Palette" by Apolinary Horawski (1833–1900). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Партрэт невядомай з палітрай (1867) працы Апалінарыя Гараўскага (1833–1900). Зборы Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Портрет неизвестной с палитрой (1867) работы Аполлинария Горавского (1833–1900). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Apollinary Goravsky', '19th-century portrait paintings in the National Arts Museum of the Republic of Belarus'),
		'use_artwork': True,
	},
	{
		'slug': 'zhivopis-vecher-14',
		'filename': 'Apolinary Horawski - Evening (1854) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Apolinary Horawski (1833–1900)',
		'date_wikitext': '1854',
		'description_en': '1854 landscape painting "Evening" ("Вечер") by Apolinary Horawski (1833–1900). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Пейзаж «Вечар» (1854) працы Апалінарыя Гараўскага (1833–1900). Зборы Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Пейзаж «Вечер» (1854) работы Аполлинария Горавского (1833–1900). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Apollinary Goravsky', '19th-century landscape paintings in the National Arts Museum of the Republic of Belarus'),
		'use_artwork': True,
	},
	{
		'slug': 'zhivopis-u-kuznici',
		'filename': 'Apolinary Horawski - At the Forge (1862) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Apolinary Horawski (1833–1900)',
		'date_wikitext': '1862',
		'description_en': '1862 landscape painting "At the Forge" ("У кузницы") by Apolinary Horawski (1833–1900). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Пейзаж «Каля кузні» (1862) працы Апалінарыя Гараўскага (1833–1900). Зборы Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Пейзаж «У кузницы» (1862) работы Аполлинария Горавского (1833–1900). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Apollinary Goravsky', '19th-century landscape paintings in the National Arts Museum of the Republic of Belarus'),
		'use_artwork': True,
	},
	{
		'slug': 'zhivopis-rechka-s-kupalneji',
		'filename': 'Stanislav Zhukovsky - River with Bathhouse (1903) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Stanislav Zhukovsky (1873–1944)',
		'date_wikitext': '1903',
		'description_en': '1903 landscape painting "River with a Bathhouse" ("Речка с купальней") by Stanislav Zhukovsky (1873–1944). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Пейзаж Станіслава Жукоўскага (1873–1944) «Рэчка з купальняй» (1903). Зборы Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Пейзаж Станислава Жуковского (1873–1944) «Речка с купальней» (1903). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Stanislav Zhukovskiy', '20th-century landscape paintings in the National Arts Museum of the Republic of Belarus'),
		'use_artwork': True,
	},
	{
		'slug': 'zhivopis-lesnaja-doroga-3',
		'filename': 'Stanislav Zhukovsky - Forest Road (1898) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Stanislav Zhukovsky (1873–1944)',
		'date_wikitext': '1898',
		'description_en': '1898 autumn landscape "Forest Road" ("Лесная дорога") by Stanislav Zhukovsky (1873–1944). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Восеньскі пейзаж Станіслава Жукоўскага (1873–1944) «Лясная дарога» (1898). Зборы Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Осенний пейзаж Станислава Жуковского (1873–1944) «Лесная дорога» (1898). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Stanislav Zhukovskiy', '19th-century landscape paintings in the National Arts Museum of the Republic of Belarus'),
		'use_artwork': True,
	},
	{
		'slug': 'zhivopis-posledniji-sneg-5',
		'filename': 'Stanislav Zhukovsky - Last Snow (1896) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Stanislav Zhukovsky (1873–1944)',
		'date_wikitext': '1896',
		'description_en': '1896 early spring landscape "Last Snow" ("Последний снег") by Stanislav Zhukovsky (1873–1944). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Пейзаж Станіслава Жукоўскага (1873–1944) «Апошні снег» (1896). Зборы Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Пейзаж Станислава Жуковского (1873–1944) «Последний снег» (1896). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Stanislav Zhukovskiy', '19th-century landscape paintings in the National Arts Museum of the Republic of Belarus'),
		'use_artwork': True,
	},
	{
		'slug': 'zhivopis-u-vodopoja',
		'filename': 'Sergey Svetoslavsky - At the Watering Place - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Sergey Svetoslavsky (1857–1931)',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': 'Pastoral painting "At the Watering Place" ("У водопоя") by Ukrainian–Russian painter Sergey Svetoslavsky (1857–1931). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Карціна Сяргея Светаслаўскага (1857–1931) «На вадапоі». Зборы Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Картина Сергея Светославского (1857–1931) «У водопоя». Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Sergey Svetoslavsky', '19th-century paintings in the National Arts Museum of the Republic of Belarus'),
		'use_artwork': True,
	},
	{
		'slug': 'zhivopis-portret-vladimira-i-sofi-trubeckih-deteji-knjazja-petra-nikolaevicha-trubeckogo',
		'filename': 'Semyon Nikiforov - Portrait of Vladimir and Sofia Trubetskoy Children of Prince Pyotr Trubetskoy (1903) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Semyon Nikiforov (1877–1912)',
		'date_wikitext': '1903',
		'description_en': '1903 double portrait of Vladimir and Sofia Trubetskoy, children of Prince Pyotr Nikolaevich Trubetskoy, by Semyon Nikiforov (1877–1912). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Партрэт Уладзіміра і Соф’і Трубяцкіх (1903) працы Сямёна Нікіфарава (1877–1912). Зборы Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Портрет Владимира и Софьи Трубецких (1903) работы Семёна Никифорова (1877–1912). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Semyon Nikiforov', '20th-century paintings in the National Arts Museum of the Republic of Belarus'),
		'use_artwork': True,
	},
	{
		'slug': 'zhivopis-urok-muziki',
		'filename': 'Arseny Shurygin - The Music Lesson (1860s) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Arseny Shurygin (1841–1873)',
		'date_wikitext': '{{other date|decade|1860}}',
		'description_en': '1860s genre painting "The Music Lesson" ("Урок музыки") by Russian painter Arseny Shurygin (1841–1873). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Жанравая карціна Арсенія Шурыгіна (1841–1873) «Урок музыкі» (1860-я). Зборы Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Жанровая картина Арсения Шурыгина (1841–1873) «Урок музыки» (1860-е). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('19th-century paintings in the National Arts Museum of the Republic of Belarus',),
		'use_artwork': True,
	},
	{
		'slug': 'zhivopis-portret-mihaila-viktorovicha-vasnecova-sina-hudozhnika-v-detstve',
		'filename': 'Viktor Vasnetsov - Portrait of Mikhail Viktorovich Vasnetsov the Artists Son in Childhood (1892) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Viktor Vasnetsov (1848–1926)',
		'date_wikitext': '1892',
		'description_en': '1892 portrait of Mikhail Viktorovich Vasnetsov (the artist\'s son in childhood) by Viktor Vasnetsov (1848–1926). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Партрэт Міхаіла Віктаравіча Васняцова, сына мастака ў дзяцінстве (1892), працы Віктара Васняцова (1848–1926). Зборы Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Портрет Михаила Викторовича Васнецова, сына художника в детстве (1892), работы Виктора Васнецова (1848–1926). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Viktor Vasnetsov', '19th-century portrait paintings in the National Arts Museum of the Republic of Belarus'),
		'use_artwork': True,
	},
	{
		'slug': 'zhivopis-osen-18',
		'filename': 'Konstantin Korovin - Autumn (1889) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Konstantin Korovin (1861–1939)',
		'date_wikitext': '1889',
		'description_en': '1889 landscape painting "Autumn" ("Осень") by Russian Impressionist master Konstantin Korovin (1861–1939). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Пейзаж «Восень» (1889) працы Канстанціна Каровіна (1861–1939). Зборы Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Пейзаж «Осень» (1889) работы Константина Коровина (1861–1939). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Konstantin Korovin', '19th-century landscape paintings in the National Arts Museum of the Republic of Belarus'),
		'use_artwork': True,
	},
	{
		'slug': 'zhivopis-slepoji',
		'filename': 'Konstantin Makovsky - The Blind Man (1889) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Konstantin Makovsky (1839–1915)',
		'date_wikitext': '1889',
		'description_en': '1889 character study "The Blind Man" ("Слепой") by Konstantin Makovsky (1839–1915). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Эцюд «Сляпы» (1889) працы Канстанціна Макоўскага (1839–1915). Зборы Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Этюд «Слепой» (1889) работы Константина Маковского (1839–1915). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Konstantin Makovsky', '19th-century paintings in the National Arts Museum of the Republic of Belarus'),
		'use_artwork': True,
	},
	{
		'slug': 'zhivopis-turkmen-etjud',
		'filename': 'Vasily Vereshchagin - Turkmen Study (1870s) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Vasily Vereshchagin (1842–1904)',
		'date_wikitext': '{{other date|decade|1870}}',
		'description_en': 'Central Asian study "Turkmen" ("Туркмен") by Russian war and ethnographic painter Vasily Vereshchagin (1842–1904). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Эцюд «Туркмен» (1870-я) працы Васіля Верашчагіна (1842–1904). Зборы Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Этюд «Туркмен» (1870-е) работы Василия Верещагина (1842–1904). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Vasily Vereshchagin', '19th-century paintings in the National Arts Museum of the Republic of Belarus'),
		'use_artwork': True,
	},
	{
		'slug': 'zhivopis-odaliska',
		'filename': 'Vasily Polenov - Odalisque (1875) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Vasily Polenov (1844–1927)',
		'date_wikitext': '1875',
		'description_en': '1875 oil study "Odalisque" ("Одалиска") by Vasily Polenov (1844–1927). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Карціна Васіля Паленава (1844–1927) «Адаліска» (1875). Зборы Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Картина Василия Поленова (1844–1927) «Одалиска» (1875). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Vasily Dmitrievich Polenov', '19th-century paintings in the National Arts Museum of the Republic of Belarus'),
		'use_artwork': True,
	},
	{
		'slug': 'zhivopis-na-tjage',
		'filename': 'Ivan Kramskoi - Woodcock Hunting Na tyage (1871) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Ivan Kramskoi (1837–1887)',
		'date_wikitext': '1871',
		'description_en': '1871 genre painting "At the Woodcock Stand" ("На тяге") by Ivan Kramskoi (1837–1887). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Карціна Івана Крамскога (1837–1887) «На цязе» (1871). Зборы Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Картина Ивана Крамского (1837–1887) «На тяге» (1871). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Ivan Nikolaevich Kramskoy', '19th-century paintings in the National Arts Museum of the Republic of Belarus'),
		'use_artwork': True,
	},
]


def main() -> None:
	'''Dry-run verify or upload Batch 34 (44 unique Belarusian manuscripts, icons, engravings, and paintings).'''
	dry_run = '--dry-run' in sys.argv
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		commons_site.login()

	receipts_path = Path('batch34_receipts.json')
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
		raise RuntimeError(f'Invalid categories in Batch 34: {bad_cats}')

	base_dir = Path('downloads/batch34_art_rem')
	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for idx, spec in enumerate(ITEMS, start=1):
		slug = spec['slug']
		fname = spec['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate filename in Batch 34: {fname}')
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

		summary = f'Upload public domain 2D museum manuscript/artwork from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
		print(f'BATCH 34 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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

	print(f'BATCH 34 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)
	if bad or redlinks:
		raise SystemExit(1)


if __name__ == '__main__':
	main()
