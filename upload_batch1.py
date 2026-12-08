'''Upload curated, visually and legally verified batch 1 (10 files) from dkmf.by.

For every file:
1. Evaluates dual-jurisdiction Belarus + US public domain eligibility via rights.py.
2. Computes SHA-1 and verifies absence on Wikimedia Commons via allimages API.
3. Uploads with descriptive filename, complete bilingual/multilingual metadata,
   verified categories, and Category:State Catalog of the Museum Fund of the
   Republic of Belarus.
4. Verifies post-upload SHA-1 and byte size.
5. Creates structured Wikidata items for the 7 National Art Museum paintings
   and links them back to the Commons Artwork template via |wikidata=Q....
'''

import hashlib
import json
import os
from pathlib import Path
import time
from typing import Any

from commons_ops import (
	DEFAULT_PYWIKIBOT_DIR,
	DKMF_COMMON_CATEGORY,
	build_commons_wikitext,
	check_commons_sha1,
	upload_to_commons,
)
from dkmf_client import parse_exhibit_json
from rights import evaluate_rights


BATCH1_ITEMS: list[dict[str, Any]] = [
	{
		'slug': 'zhivopis-obriv-etjud',
		'filename': 'Yehuda Pen - Cliff. Study (1915) - National Art Museum of Belarus.jpg',
		'use_artwork': True,
		'author_wikitext': '{{Creator:Yury Pen}}',
		'author_death_years': {'Пэн Юдаль Мойшавіч': 1937},
		'date_wikitext': '1915',
		'institution': '{{Institution:National Art Museum of the Republic of Belarus}}',
		'description_en': 'Cliff. Study (oil on canvas mounted on plywood, 34 × 47 cm, 1915) by Yehuda Pen, in the collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Юдаль Пэн. «Абрыў. Эцюд» (1915, палатно на фанеры, алей, 34 × 47 см). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Юдель Пэн. «Обрыв. Этюд» (1915, холст на фанере, масло, 34 × 47 см). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': (
			'Paintings by Yury Pen',
			'Paintings in the National Arts Museum of the Republic of Belarus',
			'20th-century landscape paintings in the National Arts Museum of the Republic of Belarus',
			'1915 paintings',
		),
		'wikidata_painting': {
			'labels': {'en': 'Cliff. Study', 'be': 'Абрыў. Эцюд', 'ru': 'Обрыв. Этюд'},
			'descriptions': {
				'en': '1915 painting by Yehuda Pen',
				'be': 'карціна Юдаля Пэна (1915)',
				'ru': 'картина Юделя Пэна (1915)',
			},
			'creator_qid': 'Q1392303',
			'collection_qid': 'Q2584571',
			'year': 1915,
			'materials': ['Q296955', 'Q12321255', 'Q219803'],
			'height_cm': 34.0,
			'width_cm': 47.0,
		},
	},
	{
		'slug': 'zhivopis-okraina-etjud',
		'filename': 'Yehuda Pen - Outskirts. Study (1925) - National Art Museum of Belarus.jpg',
		'use_artwork': True,
		'author_wikitext': '{{Creator:Yury Pen}}',
		'author_death_years': {'Пэн Юдаль Мойшавіч': 1937},
		'date_wikitext': '1925',
		'institution': '{{Institution:National Art Museum of the Republic of Belarus}}',
		'description_en': 'Outskirts. Study (oil on canvas mounted on plywood, 20 × 32.5 cm, 1925) by Yehuda Pen, in the collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Юдаль Пэн. «Ускраіна. Эцюд» (1925, палатно на фанеры, алей, 20 × 32,5 см). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Юдель Пэн. «Окраина. Этюд» (1925, холст на фанере, масло, 20 × 32,5 см). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': (
			'Paintings by Yury Pen',
			'Paintings in the National Arts Museum of the Republic of Belarus',
			'20th-century landscape paintings in the National Arts Museum of the Republic of Belarus',
			'1925 paintings',
		),
		'wikidata_painting': {
			'labels': {'en': 'Outskirts. Study', 'be': 'Ускраіна. Эцюд', 'ru': 'Окраина. Этюд'},
			'descriptions': {
				'en': '1925 painting by Yehuda Pen',
				'be': 'карціна Юдаля Пэна (1925)',
				'ru': 'картина Юделя Пэна (1925)',
			},
			'creator_qid': 'Q1392303',
			'collection_qid': 'Q2584571',
			'year': 1925,
			'materials': ['Q296955', 'Q12321255', 'Q219803'],
			'height_cm': 20.0,
			'width_cm': 32.5,
		},
	},
	{
		'slug': 'zhivopis-hristos-na-genisaretskom-ozere',
		'filename': 'Vasily Polenov - Christ on the Sea of Galilee (1892-1893) - National Art Museum of Belarus.jpg',
		'use_artwork': True,
		'author_wikitext': '{{Creator:Vasily Polenov}}',
		'author_death_years': {'Поленов В.Д. Василий Дмитриевич': 1927},
		'date_wikitext': '{{other date|between|1892|1893}}',
		'institution': '{{Institution:National Art Museum of the Republic of Belarus}}',
		'description_en': 'Christ on the Sea of Galilee (oil on canvas, 59 × 100.2 cm, 1892–1893) by Vasily Polenov, in the collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Васіль Паленаў. «Хрыстос на Генісарэцкім возеры» (1892—1893, палатно, алей, 59 × 100,2 см). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Василий Поленов. «Христос на Генисаретском озере» (1892—1893, холст, масло, 59 × 100,2 см). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': (
			'Paintings by Vasiliy Polenov',
			'Paintings in the National Arts Museum of the Republic of Belarus',
			'19th-century landscape paintings in the National Arts Museum of the Republic of Belarus',
			'1890s paintings',
			'Sea of Galilee in art',
		),
		'wikidata_painting': {
			'labels': {
				'en': 'Christ on the Sea of Galilee',
				'be': 'Хрыстос на Генісарэцкім возеры',
				'ru': 'Христос на Генисаретском озере',
			},
			'descriptions': {
				'en': '1892–1893 painting by Vasily Polenov in the National Art Museum of Belarus',
				'be': 'карціна Васіля Паленава (1892—1893)',
				'ru': 'картина Василия Поленова (1892—1893, Национальный художественный музей Республики Беларусь)',
			},
			'creator_qid': 'Q318393',
			'collection_qid': 'Q2584571',
			'year': 1893,
			'materials': ['Q296955', 'Q12321255'],
			'height_cm': 59.0,
			'width_cm': 100.2,
		},
	},
	{
		'slug': 'zhivopis-zima-7',
		'filename': 'Nikolai Sverchkov - Winter (1885) - National Art Museum of Belarus.jpg',
		'use_artwork': True,
		'author_wikitext': '{{Creator:Nikolai Sverchkov}}',
		'author_death_years': {'Сверчков Н.Е. Николай Егорович': 1898},
		'date_wikitext': '1885',
		'institution': '{{Institution:National Art Museum of the Republic of Belarus}}',
		'description_en': 'Winter (oil on canvas, 48.3 × 74 cm, 1885) by Nikolai Sverchkov, depicting a horse-drawn troika sleigh on a snowy road at sunset. Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Мікалай Свярчкоў. «Зіма» (1885, палатно, алей, 48,3 × 74 см). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Николай Сверчков. «Зима» (1885, холст, масло, 48,3 × 74 см). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': (
			'Paintings by Nikolai Sverchkov',
			'Paintings in the National Arts Museum of the Republic of Belarus',
			'19th-century landscape paintings in the National Arts Museum of the Republic of Belarus',
			'19th-century winter landscape paintings',
			'1885 paintings',
		),
		'wikidata_painting': {
			'labels': {'en': 'Winter', 'be': 'Зіма', 'ru': 'Зима'},
			'descriptions': {
				'en': '1885 painting by Nikolai Sverchkov',
				'be': 'карціна Мікалая Свярчкова (1885)',
				'ru': 'картина Николая Сверчкова (1885)',
			},
			'creator_qid': 'Q952189',
			'collection_qid': 'Q2584571',
			'year': 1885,
			'materials': ['Q296955', 'Q12321255'],
			'height_cm': 48.3,
			'width_cm': 74.0,
		},
	},
	{
		'slug': 'zhivopis-zakat-6',
		'filename': 'Julius von Klever - Sunset (1920) - National Art Museum of Belarus.jpg',
		'use_artwork': True,
		'author_wikitext': '{{Creator:Julius von Klever}}',
		'author_death_years': {'Клевер Ю.Ю. Юлий Юльевич': 1924},
		'date_wikitext': '1920',
		'institution': '{{Institution:National Art Museum of the Republic of Belarus}}',
		'description_en': 'Sunset (oil on canvas, 80.8 × 61 cm, 1920) by Julius Sergius von Klever, depicting a winter forest at sunset. Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Юлій Клевер. «Заход» (1920, палатно, алей, 80,8 × 61 см). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Юлий Клевер. «Закат» (1920, холст, масло, 80,8 × 61 см). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': (
			'Julius von Klever',
			'Paintings in the National Arts Museum of the Republic of Belarus',
			'20th-century landscape paintings in the National Arts Museum of the Republic of Belarus',
			'1920 paintings',
			'Sunsets in art',
		),
		'wikidata_painting': {
			'labels': {'en': 'Sunset', 'be': 'Заход', 'ru': 'Закат'},
			'descriptions': {
				'en': '1920 painting by Julius Sergius von Klever',
				'be': 'карціна Юлія Клевера (1920)',
				'ru': 'картина Юлия Клевера (1920)',
			},
			'creator_qid': 'Q89421',
			'collection_qid': 'Q2584571',
			'year': 1920,
			'materials': ['Q296955', 'Q12321255'],
			'height_cm': 80.8,
			'width_cm': 61.0,
		},
	},
	{
		'slug': 'zhivopis-soldati-2',
		'filename': 'Sergey Korovin - Soldiers (1885-1889) - National Art Museum of Belarus.jpg',
		'use_artwork': True,
		'author_wikitext': '{{Creator:Sergey Korovin}}',
		'author_death_years': {'Коровин С.А. Сергей Алексеевич': 1908},
		'date_wikitext': '{{other date|between|1885|1889}}',
		'institution': '{{Institution:National Art Museum of the Republic of Belarus}}',
		'description_en': 'Soldiers (oil on cardboard, 38 × 27.5 cm, 1885–1889) by Sergey Korovin, with lower-left authentication inscription by Konstantin Korovin dated 5 March 1912. Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Сяргей Каровін. «Салдаты» (1885—1889, кардон, алей, 38 × 27,5 см). Унізе злева пацвярджальны надпіс Канстанціна Каровіна ад 5 сакавіка 1912 года. Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Сергей Коровин. «Солдаты» (1885—1889, картон, масло, 38 × 27,5 см). Внизу слева удостоверяющая надпись Константина Коровина от 5 марта 1912 года. Из собрания Национального художественного музея Республики Беларусь.',
		'categories': (
			'Sergey Korovin',
			'Paintings in the National Arts Museum of the Republic of Belarus',
			'1880s paintings',
			'Soldiers of Russia in art',
		),
		'wikidata_painting': {
			'labels': {'en': 'Soldiers', 'be': 'Салдаты', 'ru': 'Солдаты'},
			'descriptions': {
				'en': '1885–1889 painting by Sergey Korovin',
				'be': 'карціна Сяргея Каровіна (1885—1889)',
				'ru': 'картина Сергея Коровина (1885—1889)',
			},
			'creator_qid': 'Q2272561',
			'collection_qid': 'Q2584571',
			'year': 1889,
			'materials': ['Q296955', 'Q389782'],
			'height_cm': 38.0,
			'width_cm': 27.5,
		},
	},
	{
		'slug': 'zhivopis-pejizazh-s-lodkoji-2',
		'filename': 'Konstantin Korovin - Landscape with a Boat (1880-1889) - National Art Museum of Belarus.jpg',
		'use_artwork': True,
		'author_wikitext': '{{Creator:Konstantin Korovin}}',
		'author_death_years': {'Каровін Канстанцін Аляксеевіч': 1939},
		'date_wikitext': '{{other date|between|1880|1889}}',
		'institution': '{{Institution:National Art Museum of the Republic of Belarus}}',
		'description_en': 'Landscape with a Boat (oil on canvas, 48.5 × 31.3 cm, 1880–1889) by Konstantin Korovin, in the collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Канстанцін Каровін. «Пейзаж з лодкай» (1880—1889, палатно, алей, 48,5 × 31,3 см). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Константин Коровин. «Пейзаж с лодкой» (1880—1889, холст, масло, 48,5 × 31,3 см). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': (
			'Paintings by Konstantin Korovin',
			'Paintings in the National Arts Museum of the Republic of Belarus',
			'19th-century landscape paintings in the National Arts Museum of the Republic of Belarus',
			'1880s paintings',
			'Rowboats in art',
		),
		'wikidata_painting': {
			'labels': {'en': 'Landscape with a Boat', 'be': 'Пейзаж з лодкай', 'ru': 'Пейзаж с лодкой'},
			'descriptions': {
				'en': '1880s painting by Konstantin Korovin',
				'be': 'карціна Канстанціна Каровіна (1880—1889)',
				'ru': 'картина Константина Коровина (1880—1889)',
			},
			'creator_qid': 'Q437792',
			'collection_qid': 'Q2584571',
			'year': 1885,
			'materials': ['Q296955', 'Q12321255'],
			'height_cm': 48.5,
			'width_cm': 31.3,
		},
	},
	{
		'slug': 'fotazdimak-chigunachni-most-praz-neman-u-grodne',
		'filename': 'Railway bridge over the Neman in Hrodna (1879) - Hrodna State Historical and Archaeological Museum.jpg',
		'use_artwork': False,
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'date_wikitext': '1879',
		'institution': '',
		'description_en': 'Black-and-white photograph (1879, 17.3 × 24.8 cm, mounted on passe-partout) showing the railway bridge over the Neman River on the outskirts of Hrodna, buildings along both riverbanks, boats, and timber rafting. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Чорна-белы фотаздымак (1879, 17,3 × 24,8 см, на паспарту) часткі чыгуначнага моста праз Нёман на ўскраіне Гродна, забудовы левага і правага берага і сплаву лесу па рацэ. З фондаў Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Чёрно-белая фотография (1879, 17,3 × 24,8 см, на паспарту) железнодорожного моста через Неман на окраине Гродно, застройки обоих берегов и сплава леса по реке. Из фондов Гродненского государственного историко-археологического музея.',
		'categories': (
			'Railway bridge in Hrodna',
			'Hrodna State Historico-Archaeological Museum',
			'1879 in Belarus',
			'19th-century photographs of Belarus',
		),
		'wikidata_painting': None,
	},
	{
		'slug': 'pashtoka-polock-kadetskji-korpus-dvina',
		'filename': 'Souvenir de Polotzk - Polotsk Cadet Corps and Dvina River postcard (1904).jpg',
		'use_artwork': False,
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'date_wikitext': '1904',
		'institution': '',
		'description_en': 'Collotype postcard from the series "Souvenir de Polotzk" (1904, 89 × 139 mm) showing a panoramic view of the Polotsk Cadet Corps (former Jesuit College and St. Stephen Church) across the Western Dvina River, with a four-line Russian poem at lower left and handwritten French correspondence. Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Фотатыпічная паштоўка з серыі «Souvenir de Polotzk» (1904, 89 × 139 мм) з панарамным відам на Полацкі кадэцкі корпус (былы езуіцкі калегіум і касцёл Святога Стэфана) і раку Дзвіну, вершам злева ўнізе і рукапісным тэкстам на французскай мове. Са збору Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Фототипическая открытка из серии «Souvenir de Polotzk» (1904, 89 × 139 мм) с панорамным видом на Полоцкий кадетский корпус и реку Двину, четверостишием внизу слева и рукописным текстом на французском языке. Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': (
			'Postcards of Polack',
			'Polack in the 1900s',
			'Jesuit College in Polack',
			'Church of Saint Stefan in Polack',
			'1904 in Belarus',
			'20th-century postcards of Belarus',
		),
		'wikidata_painting': None,
	},
	{
		'slug': 'fotografija-priezd-imperatora-aleksandra-iii-v-brest-litovskuju-krepost',
		'filename': 'Visit of Emperor Alexander III to Brest-Litovsk Fortress (1886).jpg',
		'use_artwork': False,
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'date_wikitext': '1886',
		'institution': '',
		'description_en': 'Historical photograph (1886, 15.5 × 21.5 cm) depicting the arrival of Russian Emperor Alexander III at Brest-Litovsk Fortress in front of the St. Nicholas Garrison Cathedral with military troops in formation. Collection of the Brest Hero-Fortress Memorial Complex.',
		'description_be': 'Гістарычны фотаздымак (1886, 15,5 × 21,5 см): прыезд імператара Аляксандра III у Брэст-Літоўскую крэпасць каля Свята-Мікалаеўскага гарнізоннага сабора са строем салдат. З фондаў мемарыяльнага комплексу «Брэсцкая крэпасць-герой».',
		'description_ru': 'Историческая фотография (1886, 15,5 × 21,5 см): приезд императора Александра III в Брест-Литовскую крепость у Свято-Николаевского гарнизонного собора со строем войск. Из фондов мемориального комплекса «Брестская крепость-герой».',
		'categories': (
			'Brest Fortress',
			'Fortress church of Saint Nicholas in Brest',
			'Alexander III of Russia',
			'1886 in Belarus',
			'19th-century photographs of Belarus',
		),
		'wikidata_painting': None,
	},
]


def create_painting_wikidata_item(
	wd_site: Any,
	spec: dict[str, Any],
	commons_filename: str,
	detail_url: str,
) -> str:
	'''Create a structured Wikidata item for an uploaded museum painting in one atomic POST.'''
	import pywikibot

	def item_claim(prop: str, qid: str) -> dict[str, Any]:
		return {
			'mainsnak': {
				'snaktype': 'value',
				'property': prop,
				'datavalue': {'type': 'wikibase-entityid', 'value': {'entity-type': 'item', 'numeric-id': int(qid[1:])}},
			},
			'type': 'statement',
			'rank': 'normal',
		}

	def str_claim(prop: str, val: str) -> dict[str, Any]:
		return {
			'mainsnak': {
				'snaktype': 'value',
				'property': prop,
				'datavalue': {'type': 'string', 'value': val},
			},
			'type': 'statement',
			'rank': 'normal',
		}

	def year_claim(prop: str, year: int) -> dict[str, Any]:
		return {
			'mainsnak': {
				'snaktype': 'value',
				'property': prop,
				'datavalue': {
					'type': 'time',
					'value': {
						'time': f'+{year:04d}-00-00T00:00:00Z',
						'timezone': 0,
						'before': 0,
						'after': 0,
						'precision': 9,
						'calendarmodel': 'http://www.wikidata.org/entity/Q1985727',
					},
				},
			},
			'type': 'statement',
			'rank': 'normal',
		}

	def cm_claim(prop: str, amount: float) -> dict[str, Any]:
		return {
			'mainsnak': {
				'snaktype': 'value',
				'property': prop,
				'datavalue': {
					'type': 'quantity',
					'value': {
						'amount': f'+{amount:g}',
						'unit': 'http://www.wikidata.org/entity/Q174728',
					},
				},
			},
			'type': 'statement',
			'rank': 'normal',
		}

	claims = [
		item_claim('P31', 'Q3305213'),
		item_claim('P170', spec['creator_qid']),
		item_claim('P195', spec['collection_qid']),
		item_claim('P276', spec['collection_qid']),
		year_claim('P571', spec['year']),
		str_claim('P18', commons_filename),
		str_claim('P973', detail_url),
		item_claim('P1343', 'Q142420441'),
		cm_claim('P2048', spec['height_cm']),
		cm_claim('P2049', spec['width_cm']),
	]
	for mat_qid in spec['materials']:
		claims.append(item_claim('P186', mat_qid))

	data = {
		'labels': {lang: {'language': lang, 'value': val} for lang, val in spec['labels'].items()},
		'descriptions': {lang: {'language': lang, 'value': val} for lang, val in spec['descriptions'].items()},
		'claims': claims,
	}

	token = wd_site.tokens['csrf']
	resp = pywikibot.comms.http.fetch(
		'https://www.wikidata.org/w/api.php',
		method='POST',
		data={
			'action': 'wbeditentity',
			'new': 'item',
			'data': json.dumps(data),
			'token': token,
			'summary': f'Create painting item from State Catalog of the Museum Fund of the Republic of Belarus ({detail_url})',
			'format': 'json',
		},
	)
	payload = json.loads(resp.text)
	if not payload.get('success'):
		raise RuntimeError(f'Wikidata creation failed: {resp.text[:400]}')
	return payload['entity']['id']


def main() -> None:
	'''Verify, upload, and link all 10 curated batch 1 items.'''
	os.environ['PYWIKIBOT_DIR'] = DEFAULT_PYWIKIBOT_DIR
	import pywikibot

	pywikibot.config.put_throttle = 2
	pywikibot.config.usernames['wikidata']['wikidata'] = 'Vitaly Zdanevich'
	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()
	wd_site = pywikibot.Site('wikidata', 'wikidata')
	wd_site.login()

	dl_dir = Path('downloads/batch1')
	receipts_path = Path('batch1_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists():
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_slugs = {r['slug'] for r in receipts if r.get('status') == 'uploaded'}

	for idx, item in enumerate(BATCH1_ITEMS, start=1):
		slug = item['slug']
		if slug in done_slugs:
			print(f'[{idx}/10] Already uploaded: {slug}', flush=True)
			continue

		raw = json.loads((dl_dir / f'{slug}.json').read_text(encoding='utf-8'))
		rec = parse_exhibit_json(raw)
		local_img = dl_dir / f'{slug}_0.jpg'
		img_bytes = local_img.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()

		# 1. Legal eligibility gate per file
		decision = evaluate_rights(
			rec,
			visual_2d_verified=True,
			author_death_years=item['author_death_years'],
			current_year=2026,
		)
		if not decision.eligible:
			raise RuntimeError(f'Legal check failed for {slug}: {decision.reason}')

		# 2. SHA-1 deduplication via Wikimedia Commons API
		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{idx}/10] SKIP duplicate SHA-1 for {slug}: {dups}', flush=True)
			receipts.append({'slug': slug, 'status': 'duplicate_sha1', 'existing': dups, 'sha1': sha1_hex})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding='utf-8')
			continue

		# 3. Build rich bilingual/multilingual Commons wikitext
		wikitext = build_commons_wikitext(
			rec,
			decision,
			description_en=item['description_en'],
			description_be=item['description_be'],
			description_ru=item['description_ru'],
			author_wikitext=item['author_wikitext'],
			date_wikitext=item['date_wikitext'],
			categories=item['categories'],
			image_url=rec.image_urls[0],
			use_artwork_template=item['use_artwork'],
			institution_template=item['institution'],
		)

		summary = f'Upload public domain artifact from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
		result = upload_to_commons(
			local_path=local_img,
			target_filename=item['filename'],
			wikitext=wikitext,
			summary=summary,
		)
		if result['sha1'].lower() != sha1_hex.lower() or result['size'] != len(img_bytes):
			raise RuntimeError(f'Post-upload verification mismatch for {slug}: {result}')

		print(f'[{idx}/10] UPLOADED {result["title"]} (sha1={sha1_hex[:12]}, {len(img_bytes)} bytes)', flush=True)

		# 4. Create Wikidata item for paintings and link back to Commons page
		wd_qid = ''
		if item['wikidata_painting']:
			wd_qid = create_painting_wikidata_item(
				wd_site=wd_site,
				spec=item['wikidata_painting'],
				commons_filename=item['filename'],
				detail_url=rec.detail_url,
			)
			print(f'[{idx}/10] CREATED Wikidata {wd_qid} for {item["filename"]}', flush=True)
			# Link wikidata QID into the Commons Artwork template
			file_page = pywikibot.FilePage(commons_site, f'File:{item["filename"]}')
			updated_text = file_page.text.replace('|wikidata = \n', f'|wikidata = {wd_qid}\n')
			if updated_text != file_page.text:
				file_page.text = updated_text
				file_page.save(summary=f'Link Wikidata item {wd_qid}', minor=True)

		receipts.append({
			'slug': slug,
			'status': 'uploaded',
			'commons_title': result['title'],
			'commons_url': result['url'],
			'sha1': sha1_hex,
			'bytes': len(img_bytes),
			'license': decision.license_wikitext,
			'rights_reason': decision.reason,
			'wikidata_qid': wd_qid,
			'source_url': rec.detail_url,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding='utf-8')
		time.sleep(1.5)


if __name__ == '__main__':
	main()
