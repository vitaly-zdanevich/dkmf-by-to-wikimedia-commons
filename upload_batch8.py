'''Upload curated, visually & legally verified Batch 8 (24 drawings, maps, and engravings).

Covers:
- 9 National Art Museum of Belarus master drawings & prints (Polenov, Polenova,
  Kramskoi, Shishkin x2, Serov, Levitan, Aivazovsky x2)
- 3 unique Belarusian historic maps & engineering plans (1883 Brest Fortress Fort VI,
  1830 central Hrodna street plan, 1825 Slonim County map)
- 9 Hrodna State Museum of the History of Religion high-res engravings (18th-19th c.)
- 3 Vawkavysk Bagration Museum flat 1812 engravings & watercolors.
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
	# --- A. National Art Museum of Belarus Master Drawings & Prints (9) ---
	{
		'slug': 'graficheskiji-list-portret-nikolaja-vasilevicha-ilina-pejizazh-obzchiji-vid-shipkinskogo-perevala',
		'filename': 'Vasily Polenov - Portrait of Nikolay Vasilyevich Ilyin (1877-1878) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Vasily Polenov}}',
		'author_death_years': {'Поленов В.Д. Василий Дмитриевич': 1927},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1877|1878}}',
		'use_artwork': True,
		'institution': '{{Institution:National Art Museum of the Republic of Belarus}}',
		'description_en': 'Graphite pencil drawing "Portrait of Nikolay Vasilyevich Ilyin" (1877–1878, paper, 16.8 × 26.1 cm, Shipka Pass series) by Vasily Polenov. Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Васіль Паленаў. «Партрэт Мікалая Васільевіча Ілліна» (1877—1878, папера, графітны аловак, 16,8 × 26,1 см). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Василий Поленов. «Портрет Николая Васильевича Ильина» (1877—1878, бумага, графитный карандаш, 16,8 × 26,1 см). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': (
			'Vasily Polenov',
			'Drawings in the National Arts Museum of the Republic of Belarus',
		),
	},
	{
		'slug': 'graficheskiji-list-ikonopisec',
		'filename': 'Yelena Polenova - Icon Painter (1894) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Yelena Polenova}}',
		'author_death_years': {'Поленова Е.Д. Елена Дмитриевна': 1898},
		'allow_anonymous_override': False,
		'date_wikitext': '1894',
		'use_artwork': True,
		'institution': '{{Institution:National Art Museum of the Republic of Belarus}}',
		'description_en': 'Watercolor on cardboard "Icon Painter" (1894, 50.7 × 36.8 cm) by Yelena Polenova. Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Алена Паленава. «Іканапісец» (1894, кардон, акварэль, 50,7 × 36,8 см). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Елена Поленова. «Иконописец» (1894, картон, акварель, 50,7 × 36,8 см). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': (
			'Yelena Polenova',
			'Drawings in the National Arts Museum of the Republic of Belarus',
		),
	},
	{
		'slug': 'graficheskiji-list-krestjanin',
		'filename': 'Ivan Kramskoi - Peasant (1879 charcoal drawing) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Ivan Kramskoi}}',
		'author_death_years': {'Крамской Іван Мікалаевіч': 1887},
		'allow_anonymous_override': False,
		'date_wikitext': '1879',
		'use_artwork': True,
		'institution': '{{Institution:National Art Museum of the Republic of Belarus}}',
		'description_en': 'Charcoal drawing "Peasant" (1879, paper) by Ivan Kramskoi. Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Іван Крамской. «Сялянін» (1879, папера, вугаль). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Иван Крамской. «Крестьянин» (1879, бумага, уголь). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': (
			'Drawings by Ivan Kramskoi',
			'Drawings in the National Arts Museum of the Republic of Belarus',
		),
	},
	{
		'slug': 'graficheskiji-list-saklja-v-krimu-alupka',
		'filename': 'Ivan Shishkin - Saklya in Crimea, Alupka (1879) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Ivan Shishkin}}',
		'author_death_years': {'Шишкин И.И. Иван Иванович': 1898},
		'allow_anonymous_override': False,
		'date_wikitext': '1879',
		'use_artwork': True,
		'institution': '{{Institution:National Art Museum of the Republic of Belarus}}',
		'description_en': 'Graphite, watercolor, and white gouache drawing on toned paper "Saklya in Crimea. Alupka" (1879, 26.8 × 37.8 cm) by Ivan Shishkin. Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Іван Шышкін. «Сакля ў Крыме. Алупка» (1879, таніраваная папера, графітны аловак, акварэль, бялілы, 26,8 × 37,8 см). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Иван Шишкин. «Сакля в Крыму. Алупка» (1879, тонированная бумага, графитный карандаш, акварель, белила, 26,8 × 37,8 см). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': (
			'Drawings by Ivan Shishkin',
			'Drawings in the National Arts Museum of the Republic of Belarus',
		),
	},
	{
		'slug': 'graficheskiji-list-krestjanka-s-korovami-v-lesu',
		'filename': 'Ivan Shishkin - Peasant Woman with Cows in the Forest (1873 etching) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Ivan Shishkin}}',
		'author_death_years': {'Шишкин И.И. Иван Иванович': 1898},
		'allow_anonymous_override': False,
		'date_wikitext': '1873',
		'use_artwork': True,
		'institution': '{{Institution:National Art Museum of the Republic of Belarus}}',
		'description_en': 'Etching on paper "Peasant Woman with Cows in the Forest" (1873, 24.5 × 30.8 cm) by Ivan Shishkin. Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Іван Шышкін. «Сялянка з каровамі ў лесе» (1873, папера, афорт, 24,5 × 30,8 см). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Иван Шишкин. «Крестьянка с коровами в лесу» (1873, бумага, офорт, 24,5 × 30,8 см). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': (
			'Etchings by Ivan Shishkin',
			'Prints in the National Arts Museum of the Republic of Belarus',
		),
	},
	{
		'slug': 'graficheskiji-list-amsterdam',
		'filename': 'Valentin Serov - Amsterdam (1885 watercolor) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Valentin Serov}}',
		'author_death_years': {'Серов В.А. Валентин Александрович': 1911},
		'allow_anonymous_override': False,
		'date_wikitext': '1885',
		'use_artwork': True,
		'institution': '{{Institution:National Art Museum of the Republic of Belarus}}',
		'description_en': 'Watercolor on paper "Amsterdam" (1885, 41 × 61.4 cm) by Valentin Serov. Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Валянцін Сяроў. «Амстэрдам» (1885, папера, акварэль, 41 × 61,4 см). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Валентин Серов. «Амстердам» (1885, бумага, акварель, 41 × 61,4 см). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': (
			'Valentin Serov',
			'Drawings in the National Arts Museum of the Republic of Belarus',
		),
	},
	{
		'slug': 'graficheskiji-list-prud',
		'filename': 'Isaac Levitan - Pond (1897 watercolor) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Isaac Levitan}}',
		'author_death_years': {'Левітан Ісак Ільіч': 1900},
		'allow_anonymous_override': False,
		'date_wikitext': '1897',
		'use_artwork': True,
		'institution': '{{Institution:National Art Museum of the Republic of Belarus}}',
		'description_en': 'Watercolor on paper "Pond" (1897, 47.8 × 61.9 cm) by Isaac Levitan. Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Ісак Левітан. «Сажалка» / «Пруд» (1897, папера, акварэль, 47,8 × 61,9 см). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Исаак Левитан. «Пруд» (1897, бумага, акварель, 47,8 × 61,9 см). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': (
			'Isaac Levitan',
			'Drawings in the National Arts Museum of the Republic of Belarus',
		),
	},
	{
		'slug': 'graficheskiji-list-morskoji-pejizazh',
		'filename': 'Ivan Aivazovsky - Seascape (1865 drawing) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Ivan Aivazovsky}}',
		'author_death_years': {'Айвазоўскі Іван Канстанцінавіч': 1900},
		'allow_anonymous_override': False,
		'date_wikitext': '1865',
		'use_artwork': True,
		'institution': '{{Institution:National Art Museum of the Republic of Belarus}}',
		'description_en': 'Pencil drawing on paper "Seascape" (1865) by Ivan Aivazovsky. Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Іван Айвазоўскі. «Марскі пейзаж» (1865, папера, свінцовы аловак). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Иван Айвазовский. «Морской пейзаж» (1865, бумага, свинцовый карандаш). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': (
			'Drawings by Ivan Aivazovsky',
			'Drawings in the National Arts Museum of the Republic of Belarus',
		),
	},
	{
		'slug': 'graficheskiji-list-korabli-na-more',
		'filename': 'Ivan Aivazovsky - Ships at Sea (1865 drawing) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Ivan Aivazovsky}}',
		'author_death_years': {'Айвазоўскі Іван Канстанцінавіч': 1900},
		'allow_anonymous_override': False,
		'date_wikitext': '1865',
		'use_artwork': True,
		'institution': '{{Institution:National Art Museum of the Republic of Belarus}}',
		'description_en': 'Pencil drawing on paper "Ships at Sea" (1865) by Ivan Aivazovsky. Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Іван Айвазоўскі. «Караблі на моры» (1865, папера, свінцовы аловак). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Иван Айвазовский. «Корабли на море» (1865, бумага, свинцовый карандаш). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': (
			'Drawings by Ivan Aivazovsky',
			'Drawings in the National Arts Museum of the Republic of Belarus',
		),
	},
	# --- B. Historic Belarusian Maps & Engineering Plans (3) ---
	{
		'slug': 'plan-proekt-forta--vi-lebedzev-',
		'filename': 'Engineering plan of Fort No. VI (Lebedev), Brest-Litovsk Fortress (1883) - Brest Fortress Memorial Complex.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1883',
		'use_artwork': False,
		'institution': '',
		'description_en': 'Engineering design plan for Fort No. VI (Lebedev) of the Brest-Litovsk Fortress (1883, ink on paper mounted on cloth, 60 × 95 cm), showing two caponiers, two half-caponiers, forward and main ramparts, and gorge ditch. Collection of the Brest Hero-Fortress Memorial Complex.',
		'description_be': 'Інжынерны план-праект форта № VI (Лебедзеў) Брэст-Літоўскай крэпасці (1883, папера на тканіне, туш, 60 × 95 см). З фондаў мемарыяльнага комплексу «Брэсцкая крэпасць-герой».',
		'description_ru': 'Инженерный план-проект форта № VI (Лебедев) Брест-Литовской крепости (1883, бумага на ткани, тушь, 60 × 95 см). Из фондов мемориального комплекса «Брестская крепость-герой».',
		'categories': (
			'Brest Fortress',
			'1883 maps',
			'19th-century maps of Belarus',
		),
	},
	{
		'slug': 'plan-40',
		'filename': 'Manuscript street plan of central Hrodna around Troitskaya and Zamkovaya streets (1830) - Hrodna Museum.jpg',
		'author_wikitext': 'Sankhotski (Санхоцкі, 1830)',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '1830',
		'use_artwork': False,
		'institution': '',
		'description_en': 'Hand-colored manuscript street plan of central Hrodna (1830, paper, 53 × 36.4 cm) showing Troitskaya, Zamkovaya, Dominikanskaya, and Mogilkovskaya streets, Dominikansky Lane, and the old Jewish cemetery, drawn by Sankhotski. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Рукапісны план цэнтральнай часткі Гродна ў раёне вуліц Троіцкай, Замкавай, Дамініканскай, Магілкаўскай і старых яўрэйскіх могілак (1830, аўтар Санхоцкі, папера, 53 × 36,4 см). З фондаў Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Рукописный план центральной части Гродно в районе улиц Троицкой, Замковой, Доминиканской, Могилковской и старого еврейского кладбища (1830, автор Санхоцкий, бумага, 53 × 36,4 см). Из фондов Гродненского государственного историко-археологического музея.',
		'categories': (
			'Old maps of Hrodna',
			'Maps of Hrodna',
			'1830 maps',
			'Hrodna State Historico-Archaeological Museum',
		),
	},
	{
		'slug': 'karta-litovsko-grodnenskoji-guberni-slonimskago-uezda',
		'filename': 'Manuscript map of Slonim County, Lithuanian-Hrodna Governorate (1825) - Hrodna Museum.jpg',
		'author_wikitext': 'Vasilevsky (Васілеўскі, 1825)',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '1825',
		'use_artwork': False,
		'institution': '',
		'description_en': 'Hand-colored manuscript map of Slonim County of the Lithuanian-Hrodna Governorate (1825, watermarked paper, 72 × 45.6 cm), showing county boundaries, settlements, and legend, drawn by Vasilevsky. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Рукапісная карта Літоўска-Гродзенскай губерні Слонімскага павета з абазначэннем населеных пунктаў і легендай (1825, аўтар Васілеўскі, папера з вадзянымі знакамі, 72 × 45,6 см). З фондаў Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Рукописная карта Литовско-Гродненской губернии Слонимского уезда с обозначением населённых пунктов и легендой (1825, автор Василевский, бумага с водяными знаками, 72 × 45,6 см). Из фондов Гродненского государственного историко-археологического музея.',
		'categories': (
			'Slonim',
			'1825 maps',
			'19th-century maps of Belarus',
			'Hrodna State Historico-Archaeological Museum',
		),
	},
	# --- C. Hrodna State Museum of the History of Religion High-Res Engravings (9) ---
	{
		'slug': 'graviura-tantcy-u-karchme',
		'filename': 'Tavern Dance after Adriaen van Ostade 1652 etching (1879-1900) - Hrodna Museum of Religion.jpg',
		'author_wikitext': 'After {{Creator:Adriaen van Ostade}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1879|1900}}',
		'use_artwork': True,
		'institution': '',
		'description_en': '19th-century facsimile etching (1879–1900, 37.3 × 42.6 cm) of Adriaen van Ostade\'s 1652 etching "Tavern Dance". Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Гравюра «Танцы ў карчме» (факсіміле афорта Адрыяна ван Астадэ 1652 г., 1879—1900, 37,3 × 42,6 см). Са збору Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Гравюра «Танцы в таверне» (факсимиле офорта Адриана ван Остаде 1652 г., 1879—1900, 37,3 × 42,6 см). Из собрания Гродненского государственного музея истории религии.',
		'categories': (
			'Adriaen van Ostade',
			'19th-century engravings',
			'Hrodna State Museum of the History of Religion',
		),
	},
	{
		'slug': 'graviura-peizazh-z-vidam-na-port-i-marskoe-uzbiarezhzha',
		'filename': 'Landscape with a Port and Seacoast after Joos de Momper and Cornelis Visscher (1879-1900) - Hrodna Museum of Religion.jpg',
		'author_wikitext': 'After Joos de Momper and Cornelis Visscher',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1879|1900}}',
		'use_artwork': True,
		'institution': '',
		'description_en': '19th-century facsimile etching (1879–1900, 39 × 56.5 cm) after Cornelis Visscher\'s engraving of a coastal landscape by Joos de Momper. Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Гравюра «Пейзаж з відам на порт і марское ўзбярэжжа» паводле карціны Ёаса дэ Момпера і гравюры Карнеліса Вісхера (1879—1900, 39 × 56,5 см). Са збору Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Гравюра «Пейзаж с видом на порт и морское побережье» по картине Йооса де Момпера и гравюре Корнелиса Висхера (1879—1900, 39 × 56,5 см). Из собрания Гродненского государственного музея истории религии.',
		'categories': (
			'Joos de Momper',
			'19th-century engravings',
			'Hrodna State Museum of the History of Religion',
		),
	},
	{
		'slug': 'graviura-prae-timore-exterriti-svnt-cvstodes-et-facti-svnt-velvt-mortvi',
		'filename': 'Resurrection of Christ - Prae timore exterriti sunt custodes (18th-century engraving) - Hrodna Museum of Religion.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|century|18}}',
		'use_artwork': True,
		'institution': '',
		'description_en': '18th-century copperplate etching depicting the Resurrection of Christ with Latin inscription "Prae timore exterriti sunt custodes, et facti sunt velut mortvi..." (25.7 × 30.2 cm). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Гравюра XVIII стагоддзя з выявай Уваскрасення Хрыста і лацінскім надпісам «Prae timore exterriti svnt cvstodes...» (25,7 × 30,2 см). Са збору Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Гравюра XVIII века с изображением Воскресения Христа и латинской надписью «Prae timore exterriti svnt cvstodes...» (25,7 × 30,2 см). Из собрания Гродненского государственного музея истории религии.',
		'categories': (
			'Resurrection of Christ in art',
			'18th-century engravings',
			'Hrodna State Museum of the History of Religion',
		),
	},
	{
		'slug': 'graviura-machabeo-pugnanti-contra-thimoteum',
		'filename': 'Judas Maccabeus Fighting Timotheus - Machabeo pugnanti contra Thimoteum (18th-century engraving) - Hrodna Museum of Religion.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|century|18}}',
		'use_artwork': True,
		'institution': '',
		'description_en': '18th-century etching illustrating 2 Maccabees 10:28–30 ("Machabeo pugnanti contra Thimoteum..."), depicting the battle of Judas Maccabeus against Timotheus and the apparition of five celestial horsemen (23 × 31.8 cm). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Гравюра XVIII стагоддзя да Другой кнігі Макавеяў «Machabeo pugnanti contra Thimoteum...» (23 × 31,8 см). Са збору Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Гравюра XVIII века ко Второй книге Маккавейской «Machabeo pugnanti contra Thimoteum...» (23 × 31,8 см). Из собрания Гродненского государственного музея истории религии.',
		'categories': (
			'Judas Maccabeus',
			'18th-century engravings',
			'Hrodna State Museum of the History of Religion',
		),
	},
	{
		'slug': 'graviura-sanctvs-dominicvs',
		'filename': 'Sanctus Dominicus (18th-century engraving) - Hrodna Museum of Religion.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|century|18}}',
		'use_artwork': True,
		'institution': '',
		'description_en': '18th-century etching "Sanctvs Dominicvs" depicting Saint Dominic holding a staff, book, and lily with a dog carrying a torch at right (37.2 × 23.9 cm). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Гравюра XVIII стагоддзя «Sanctvs Dominicvs» з выявай Святога Дамініка (37,2 × 23,9 см). Са збору Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Гравюра XVIII века «Sanctvs Dominicvs» с изображением Святого Доминика (37,2 × 23,9 см). Из собрания Гродненского государственного музея истории религии.',
		'categories': (
			'Saint Dominic in art',
			'18th-century engravings',
			'Hrodna State Museum of the History of Religion',
		),
	},
	{
		'slug': 'graviura-christus-in-emaus',
		'filename': 'Albrecht Schultheiss after Bartolomeo Schedoni - Christus in Emaus (19th-century engraving) - Hrodna Museum of Religion.jpg',
		'author_wikitext': 'Albrecht Schultheiss (1823–1909) after Bartolomeo Schedoni (1578–1615)',
		'author_death_years': {'Schultheifs A.': 1909, 'Schidone Bartolomeo': 1615},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|century|19}}',
		'use_artwork': True,
		'institution': '',
		'description_en': '19th-century engraving "Christus in Emaus" (Supper at Emmaus) by Albrecht Schultheiss after Bartolomeo Schedoni, bearing the collector stamp "Ze zbioru Jana hr. Tarnowskiego" (21.2 × 26.1 cm). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Гравюра XIX стагоддзя «Christus in Emaus» Альбрэхта Шультгайса паводле карціны Барталамеа Скедоні, са штампам збору графа Яна Тарноўскага (21,2 × 26,1 см). Са збору Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Гравюра XIX века «Christus in Emaus» Альбрехта Шультхайса по картине Бартоломео Скедони, со штампом собрания графа Яна Тарновского (21,2 × 26,1 см). Из собрания Гродненского государственного музея истории религии.',
		'categories': (
			'Bartolomeo Schedoni',
			'Supper at Emmaus',
			'19th-century engravings',
			'Hrodna State Museum of the History of Religion',
		),
	},
	{
		'slug': 'graviura-dic-grablegung-christi',
		'filename': 'Friedrich Knolle after Titian - Die Grablegung Christi (19th-century engraving) - Hrodna Museum of Religion.jpg',
		'author_wikitext': 'Friedrich Knolle (1807–1877) after Titian (1488/1490–1576)',
		'author_death_years': {'Knolle F.': 1877, 'Tiziano Vecellio': 1576},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|century|19}}',
		'use_artwork': True,
		'institution': '',
		'description_en': '19th-century engraving "Die Grablegung Christi" (Entombment of Christ) by Friedrich Knolle after Titian, bearing the collector stamp "Ze zbioru Jana hr. Tarnowskiego" (20.7 × 25.5 cm). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Гравюра XIX стагоддзя «Die Grablegung Christi» Фрыдрыха Кноле паводле карціны Тыцыяна, са штампам збору графа Яна Тарноўскага (20,7 × 25,5 см). Са збору Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Гравюра XIX века «Die Grablegung Christi» Фридриха Кнолле по картине Тициана, со штампом собрания графа Яна Тарновского (20,7 × 25,5 см). Из собрания Гродненского государственного музея истории религии.',
		'categories': (
			'Friedrich Knolle',
			'Engravings after Titian',
			'19th-century engravings',
			'Hrodna State Museum of the History of Religion',
		),
	},
	{
		'slug': 'graviura-the-jocund-peasants',
		'filename': 'The Jocund Peasants after William Woollett and Cornelis Dusart (1879-1900) - Hrodna Museum of Religion.jpg',
		'author_wikitext': 'After William Woollett (1735–1785) and Cornelis Dusart (1660–1704)',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1879|1900}}',
		'use_artwork': True,
		'institution': '',
		'description_en': '19th-century facsimile etching (1879–1900, 58.2 × 48.6 cm) of William Woollett\'s 1767 London engraving "The Jocund Peasants" after Cornelis Dusart. Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Гравюра «The Jocund Peasants» (факсіміле лонданскай гравюры Уільяма Вулета 1767 г. паводле карціны Карнеліса Дзюсарта, 1879—1900, 58,2 × 48,6 см). Са збору Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Гравюра «The Jocund Peasants» (факсимиле лондонской гравюры Уильяма Вуллетта 1767 г. по картине Корнелиса Дюсарта, 1879—1900, 58,2 × 48,6 см). Из собрания Гродненского государственного музея истории религии.',
		'categories': (
			'Cornelis Dusart',
			'19th-century engravings',
			'Hrodna State Museum of the History of Religion',
		),
	},
	{
		'slug': 'graviura-la-cruche-cassee',
		'filename': 'La cruche cassee after Jean-Baptiste Greuze (1879-1900 engraving) - Hrodna Museum of Religion.jpg',
		'author_wikitext': 'After {{Creator:Jean-Baptiste Greuze}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1879|1900}}',
		'use_artwork': True,
		'institution': '',
		'description_en': '19th-century facsimile etching (1879–1900, 76.7 × 57 cm) of an engraving after Jean-Baptiste Greuze\'s 1771 painting "La cruche cassée" (The Broken Pitcher). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Гравюра «La cruche cassee» паводле карціны Жана Батыста Гроза 1771 г. (1879—1900, 76,7 × 57 см). Са збору Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Гравюра «La cruche cassee» по картине Жана-Батиста Грёза 1771 г. (1879—1900, 76,7 × 57 см). Из собрания Гродненского государственного музея истории религии.',
		'categories': (
			'Jean-Baptiste Greuze',
			'19th-century engravings',
			'Hrodna State Museum of the History of Religion',
		),
	},
	# --- D. Vawkavysk Bagration Museum 1812 Engravings & Watercolors (3) ---
	{
		'slug': 'graficheskiji-list-knjaginja-ekaterina-pavlovna-bagration',
		'filename': 'Engraved portrait of Princess Ekaterina Pavlovna Bagration after Vladimir Borovikovsky (1801-1825) - Vawkavysk Bagration Museum.jpg',
		'author_wikitext': 'After {{Creator:Vladimir Borovikovsky}}',
		'author_death_years': {'Боровиковский В.Л. Владимир Лукич': 1825},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1801|1825}}',
		'use_artwork': True,
		'institution': '',
		'description_en': 'Early 19th-century engraved portrait of Princess Ekaterina Pavlovna Bagration (née Skavronskaya) after Vladimir Borovikovsky (1801–1825, 15 × 19 cm). Collection of the Vawkavysk Military History Museum named after Pyotr Bagration.',
		'description_be': 'Гравюрны партрэт княгіні Кацярыны Паўлаўны Баграціён паводле Уладзіміра Баравікоўскага (1801—1825, 15 × 19 см). З фондаў Ваўкавыскага ваенна-гістарычнага музея імя П. І. Баграціёна.',
		'description_ru': 'Гравюрный портрет княгини Екатерины Павловны Багратион по Владимиру Боровиковскому (1801—1825, 15 × 19 см). Из фондов Волковысского военно-исторического музея им. П. И. Багратиона.',
		'categories': (
			'Vladimir Borovikovsky',
			'19th-century engravings',
			'Vawkavysk',
		),
	},
	{
		'slug': 'graficheskiji-list-konchina-feldmarshala-knjazja-mi-kutuzova-smolenskago',
		'filename': 'Solomon Cardelli - Death of Field Marshal Prince M. I. Kutuzov-Smolensky (1813) - Vawkavysk Bagration Museum.jpg',
		'author_wikitext': 'Solomon Cardelli (1773–1818)',
		'author_death_years': {'Карделли С.И. СоломонЕфимович И.Л.': 1818},
		'allow_anonymous_override': False,
		'date_wikitext': '1813',
		'use_artwork': True,
		'institution': '',
		'description_en': '1813 engraving "Death of Field Marshal Prince M. I. Kutuzov-Smolensky" (Кончина фельдмаршала князя М. И. Кутузова-Смоленскаго, 14 × 22 cm) by Solomon Cardelli. Collection of the Vawkavysk Military History Museum named after Pyotr Bagration.',
		'description_be': 'Гравюра Саламона Кардэлі «Смерць фельдмаршала князя М. І. Кутузава-Смаленскага» (1813, 14 × 22 см). З фондаў Ваўкавыскага ваенна-гістарычнага музея імя П. І. Баграціёна.',
		'description_ru': 'Гравюра Соломона Карделли «Кончина фельдмаршала князя М. И. Кутузова-Смоленскаго» (1813, 14 × 22 см). Из фондов Волковысского военно-исторического музея им. П. И. Багратиона.',
		'categories': (
			'Mikhail Kutuzov',
			'Patriotic War of 1812',
			'19th-century engravings',
			'Vawkavysk',
		),
	},
	{
		'slug': 'graficheskiji-list-oficer-lejib-gvardii-ulanskogo-polka-vo-glave-eskadrona',
		'filename': 'Pavel Shipov - Officer of the Life Guards Uhlan Regiment Leading a Squadron (1897) - Vawkavysk Bagration Museum.jpg',
		'author_wikitext': 'Pavel Dmitrievich Shipov (1860–1919)',
		'author_death_years': {'Шипов П.Д. Павел Дмитриевич': 1919},
		'allow_anonymous_override': False,
		'date_wikitext': '1897',
		'use_artwork': True,
		'institution': '',
		'description_en': 'Watercolor "Officer of the Life Guards Uhlan Regiment Leading a Squadron" (1897, 64 × 48.5 cm) by Pavel Dmitrievich Shipov, depicting a mounted uhlan officer in 1896-pattern uniform with drawn sabre. Collection of the Vawkavysk Military History Museum named after Pyotr Bagration.',
		'description_be': 'Павел Шыпаў. Акварэль «Афіцэр лейб-гвардыі Уланскага палка на чале эскадрону» (1897, 64 × 48,5 см). З фондаў Ваўкавыскага ваенна-гістарычнага музея імя П. І. Баграціёна.',
		'description_ru': 'Павел Шипов. Акварель «Офицер лейб-гвардии Уланского полка во главе эскадрона» (1897, 64 × 48,5 см). Из фондов Волковысского военно-исторического музея им. П. И. Багратиона.',
		'categories': (
			'Pavel Shipov',
			'Vawkavysk',
		),
	},
]


def main() -> None:
	'''Upload Batch 8 drawings, maps, and engravings and run Commons audit.'''
	os.environ['PYWIKIBOT_DIR'] = DEFAULT_PYWIKIBOT_DIR
	import pywikibot

	pywikibot.config.put_throttle = 2.5
	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	receipts_path = Path('batch8_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists():
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_slugs = {r['slug'] for r in receipts if r.get('status') in ('uploaded', 'duplicate_sha1')}

	base_dir = Path('downloads/batch8')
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
			author_death_years=spec['author_death_years'],
			allow_anonymous_override=spec['allow_anonymous_override'],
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
			use_artwork_template=spec['use_artwork'],
			institution_template=spec['institution'],
		)

		summary = f'Upload public domain work from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
		time.sleep(1.0)

	# Built-in Commons audit
	uploaded_titles = [r['commons_title'] for r in receipts if r.get('status') == 'uploaded']
	res = commons_site.simple_request(
		action='query',
		titles='|'.join(uploaded_titles),
		prop='categories',
		cllimit='max',
	).submit()
	all_cats: set[str] = set()
	bad: list[tuple[str, str]] = []
	for p in res['query']['pages'].values():
		t = p['title']
		for c in p.get('categories', []):
			ct = c['title']
			all_cats.add(ct)
			low = ct.lower()
			if any(k in low for k in ['error', 'incorrect', 'unknown (other)', 'problem', 'invalid', 'untagged', 'no license']):
				bad.append((t, ct))

	cat_list = sorted(all_cats)
	redlinks: list[str] = []
	for i in range(0, len(cat_list), 50):
		cres = commons_site.simple_request(action='query', titles='|'.join(cat_list[i:i + 50])).submit()
		for p in cres['query']['pages'].values():
			if 'missing' in p:
				redlinks.append(p['title'])

	print(f'BATCH 8 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
