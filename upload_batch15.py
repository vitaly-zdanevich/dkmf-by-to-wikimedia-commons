'''Upload curated, visually & legally verified Batch 15 (15 flat 2D historical manuscripts).

Covers 18th-19th-century manuscript leaves, letters, and illuminated pages (1719-1899):
- 1785 autograph letter of Field Marshal Alexander Suvorov (1730-1800) and 1796-1799
  Kobryn Royal Economy estate revenue table (Kobryn A. V. Suvorov Museum)
- 1762 autograph letter of Grand Chancellor of Lithuania Prince Michał Fryderyk
  Czartoryski (1696-1775) from Wołczyn, 1719 Hołyński letter (oldest document in the
  Krychaw hoard), 1795 Mstsislaw Carmelite Monastery letter, 1813/1827 letters, 1849
  brick receipt, and Sozh grain harvest table (Krychaw Historical Museum)
- 3 high-resolution (up to 1530x1900) 18th-19th-century Latin and Polish theological
  manuscript leaves (Hrodna State Museum of the History of Religion)
- 2 1781 Latin university lecture manuscripts on physics and algebra (NHMB)
- Illuminated 19th-century Old Believer Znamenny chant manuscript leaf (Vetka Museum).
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
		'slug': 'pismo-3',
		'filename': 'Autograph letter of Alexander Suvorov addressed to Matveyevich (1785) - Kobryn Suvorov Museum.jpg',
		'author_wikitext': 'Alexander Vasilyevich Suvorov (1730–1800)',
		'author_death_years': {'Сувораў Аляксандр Васільевіч': 1800},
		'allow_anonymous_override': False,
		'date_wikitext': '1785',
		'description_en': '1785 autograph manuscript letter of Russian military commander Alexander Vasilyevich Suvorov (1730–1800) addressed to "Matveyevich". Collection of the A. V. Suvorov Kobryn Military Historical Museum.',
		'description_be': 'Аўтограф ліста Аляксандра Васільевіча Суворава да «Мацвеевіча» (1785). Са збору Кобрынскага ваенна-гістарычнага музея імя А. В. Суворава.',
		'description_ru': 'Автограф письма Александра Васильевича Суворова к «Матвеевичу» (1785). Из собрания Кобринского военно-исторического музея имени А. В. Суворова.',
		'categories': ('Alexander Suvorov', '1785 documents', '18th-century manuscripts', 'Kobryn'),
	},
	{
		'slug': 'list-primernoe-ischislenie-skolko-v-kobrinskoji-ekonomii',
		'filename': 'Revenue calculation sheet of the Kobryn Royal Economy estates (1796-1799) - Kobryn Suvorov Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1796|1799}}',
		'description_en': 'Late 18th-century manuscript financial table ("Примерное исчисление сколько в Кобринской экономии...") listing the keys, farmsteads, villages, and forests of the Kobryn Economy with revenues in rubles and kopecks (1796–1799). Collection of the A. V. Suvorov Kobryn Military Historical Museum.',
		'description_be': 'Рукапісная фінансавая ведамасць ключоў, фальваркаў і вёсак Кобрынскай эканоміі (1796–1799). Са збору Кобрынскага ваенна-гістарычнага музея імя А. В. Суворава.',
		'description_ru': 'Рукописная ведомость ключей, фольварков, деревень и пущ Кобринской экономии с указанием доходов (1796–1799). Из собрания Кобринского военно-исторического музея имени А. В. Суворова.',
		'categories': ('18th-century manuscripts', 'Kobryn', 'Alexander Suvorov'),
	},
	{
		'slug': 'pismo-k-juzefu-golinskomu-4',
		'filename': 'Autograph letter of Grand Chancellor Prince Michal Fryderyk Czartoryski to Jozef Holynski from Wolczyn (18 January 1762) - Krychaw Museum.jpg',
		'author_wikitext': 'Prince Michał Fryderyk Czartoryski (1696–1775)',
		'author_death_years': {'Михаил Ф.Ч. Фредерик Чарторыйский': 1775},
		'allow_anonymous_override': False,
		'date_wikitext': '1762-01-18',
		'description_en': 'Signed Polish manuscript letter written from Wołczyn on 18 January 1762 by Grand Chancellor of Lithuania Prince Michał Fryderyk Czartoryski (1696–1775) to Józef Hołyński concerning his candidacy as deputy to the upcoming sejmik. Collection of the Krychaw Historical Museum.',
		'description_be': 'Аўтограф ліста вялікага канцлера літоўскага князя Міхала Фрыдэрыка Чартарыйскага з Воўчына да Юзафа Галынскага (18 студзеня 1762). Са збору Гістарычнага музея г. Крычава.',
		'description_ru': 'Автограф письма великого канцлера литовского князя Михаила Фредерика Чарторыйского из Волчина к Юзефу Голынскому (18 января 1762). Из собрания Исторического музея г. Кричева.',
		'categories': ('1762 documents', '18th-century manuscripts', 'Polish-language manuscripts', 'Grand Duchy of Lithuania', 'Kryčaŭ'),
	},
	{
		'slug': 'pismo-k-kazimezhu-golinskomu-',
		'filename': 'Polish manuscript letter by Onufry Menzynski from the Krychaw archival hoard (17 March 1719) - Krychaw Museum.jpg',
		'author_wikitext': 'Onufry Menżyński (1719)',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '1719-03-17',
		'description_en': 'Polish manuscript letter dated 17 March 1719 from Onufry Menżyński regarding oat deliveries at a farmstead — the oldest dated document from the Krychaw archival hoard. Collection of the Krychaw Historical Museum.',
		'description_be': 'Ліст Ануфрыя Мянжынскага ад 17 сакавіка 1719 года (найстарэйшы дакумент з крычаўскага архіўнага скарбу). Са збору Гістарычнага музея г. Крычава.',
		'description_ru': 'Письмо Онуфрия Менжинского от 17 марта 1719 года (старейший документ из кричевского клада). Из собрания Исторического музея г. Кричева.',
		'categories': ('1719 documents', '18th-century manuscripts', 'Polish-language manuscripts', 'Grand Duchy of Lithuania', 'Kryčaŭ'),
	},
	{
		'slug': 'pismo-k-janu-i-barbare-golinskim',
		'filename': 'Letter with wax seal from the Mstsislaw Carmelite Monastery to Jan and Barbara Holynski (4 June 1795) - Krychaw Museum.jpg',
		'author_wikitext': 'Mstsislaw Carmelite Monastery',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1795-06-04',
		'description_en': 'Polish manuscript letter with black wax seal dated 4 June 1795 from the Carmelite Monastery of Mstsislaw to Jan and Barbara Hołyński acknowledging a 60-ruble donation for perpetual commemoration prayers. Collection of the Krychaw Historical Museum.',
		'description_be': 'Ліст з пячаткай з Мсціслаўскага кляштара кармелітаў да Яна і Барбары Галынскіх (4 чэрвеня 1795). Са збору Гістарычнага музея г. Крычава.',
		'description_ru': 'Письмо с печатью из Мстиславского монастыря кармелитов к Яну и Барбаре Голынским (4 июня 1795). Из собрания Исторического музея г. Кричева.',
		'categories': ('1795 documents', '18th-century manuscripts', 'Polish-language manuscripts', 'Mscislaŭ', 'Kryčaŭ'),
	},
	{
		'slug': 'pismo-k-vikentiju-ivanovichu-golinskomu',
		'filename': 'Russian manuscript letter by Vasily Strelov to Vikenty Holynski (8 April 1813) - Krychaw Museum.jpg',
		'author_wikitext': 'Vasily Strelov (1813)',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '1813-04-08',
		'description_en': 'Russian manuscript letter dated 8 April 1813 from Vasily Strelov to Vikenty Ivanovich Hołyński regarding a power of attorney from his wife Lyubov Hołyńska. Collection of the Krychaw Historical Museum.',
		'description_be': 'Рукапісны ліст Васіля Стрэлава да Вікенція Іванавіча Галынскага (8 красавіка 1813). Са збору Гістарычнага музея г. Крычава.',
		'description_ru': 'Рукописное письмо Василия Стрелова к Викентию Ивановичу Голынскому (8 апреля 1813). Из собрания Исторического музея г. Кричева.',
		'categories': ('1813 documents', '19th-century manuscripts', 'Kryčaŭ'),
	},
	{
		'slug': 'pismo-5',
		'filename': 'Polish commercial letter from Riga by Kirill Argunov (30 May 1827) - Krychaw Museum.jpg',
		'author_wikitext': 'Kirill Argunov (1827)',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '1827-05-30',
		'description_en': 'Polish-language commercial letter written from Riga on 30 May 1827 by Kirill Argunov reporting on his trade transactions in Riga. Collection of the Krychaw Historical Museum.',
		'description_be': 'Гандлёвы ліст Кірыла Аргунова з Рыгі на польскай мове (30 мая 1827). Са збору Гістарычнага музея г. Крычава.',
		'description_ru': 'Торговое письмо Кирилла Аргунова из Риги на польском языке (30 мая 1827). Из собрания Исторического музея г. Кричева.',
		'categories': ('1827 documents', '19th-century manuscripts', 'Polish-language manuscripts', 'Kryčaŭ'),
	},
	{
		'slug': 'raspiska-v-poluchenii-kirpicha',
		'filename': 'Manuscript brick delivery receipt in Krychaw for 900 bricks (18 October 1849) - Krychaw Museum.jpg',
		'author_wikitext': 'G. Krivonosov (1849)',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '1849-10-18',
		'description_en': 'Russian manuscript receipt dated 18 October 1849 recording the delivery of 900 bricks in Krychaw by brickmakers Fedos Ivanov and Timofey Gerasimov. Collection of the Krychaw Historical Museum.',
		'description_be': 'Рукапісная распіска аб дастаўцы 900 штук цэглы ў Крычаве (18 кастрычніка 1849). Са збору Гістарычнага музея г. Крычава.',
		'description_ru': 'Рукописная расписка о доставке 900 кирпичей в Кричеве (18 октября 1849). Из собрания Исторического музея г. Кричева.',
		'categories': ('1849 documents', '19th-century manuscripts', 'Kryčaŭ'),
	},
	{
		'slug': 'vedomost-po-zhitu-i-pshenice',
		'filename': 'Polish rye and wheat harvest ledger for farmsteads beyond the Sozh River (19th century) - Krychaw Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1851|1899}}',
		'description_en': '19th-century Polish-language agricultural harvest statement recording rye and wheat yields across farmsteads beyond the Sozh River (including Khotsimsk, Yuzefovo, Bohdanowce, and Zubova Buda). Collection of the Krychaw Historical Museum.',
		'description_be': 'Рукапісная ведамасць ураджаю жыта і пшаніцы ў фальварках за ракой Сож (другая палова XIX ст.). Са збору Гістарычнага музея г. Крычава.',
		'description_ru': 'Рукописная ведомость урожая ржи и пшеницы в фольварках за рекой Сож (вторая половина XIX в.). Из собрания Исторического музея г. Кричева.',
		'categories': ('19th-century manuscripts', 'Polish-language manuscripts', 'Kryčaŭ'),
	},
	{
		'slug': 'kniga-kanvaliut-prologus-in-universam-theologiam',
		'filename': 'Latin theological manuscript Prologus in Universam Theologiam (18th century) - Hrodna Museum of the History of Religion.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|century|18}}',
		'description_en': 'Opening manuscript leaf of an 18th-century Latin theological convolute ("Prologus in Universam Theologiam / De locis theologii / Tractatus theologicus critico-dogmaticus"). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Лацінскі тэалагічны рукапіс-канвалют «Prologus in Universam Theologiam» (XVIII ст.). Са збору Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Латинский богословский рукописный конволют «Prologus in Universam Theologiam» (XVIII в.). Из собрания Гродненского государственного музея истории религии.',
		'categories': ('18th-century manuscripts', 'Latin-language manuscripts', 'Hrodna State Museum of the History of Religion'),
	},
	{
		'slug': 'kniga-kazanie-na-niedziele-pierwsza-adwentu',
		'filename': 'Polish sermon manuscript Kazanie na Niedziele Pierwsza Adwentu (1801-1850) - Hrodna Museum of the History of Religion.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1801|1850}}',
		'description_en': 'First half of the 19th-century Polish manuscript sermon leaf "Kazanie na Niedzielę Pierwszą Adwentu" (Sermon for the First Sunday of Advent, from a 98-leaf codex). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Польскамоўны рукапіс казанняў «Kazanie na Niedzielę Pierwszą Adwentu» (1801–1850). Са збору Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Польскоязычная рукопись проповедей «Kazanie na Niedzielę Pierwszą Adwentu» (1801–1850). Из собрания Гродненского государственного музея истории религии.',
		'categories': ('19th-century manuscripts', 'Polish-language manuscripts', 'Hrodna State Museum of the History of Religion'),
	},
	{
		'slug': 'rukapis-intencya-przed-nauka-y-nabozenstwem',
		'filename': 'Polish devotional manuscript Intencya przed nauka y nabozenstwem (1780-1810) - Hrodna Museum of the History of Religion.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1780|1810}}',
		'description_en': 'Turn-of-the-19th-century Polish manuscript devotional text "Intencya przed nauką y nabożeństwem" (1780–1810, 6 leaves). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Польскамоўны рукапіс «Intencya przed nauką y nabożeństwem» (1780–1810). Са збору Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Польскоязычная рукопись «Intencya przed nauką y nabożeństwem» (1780–1810). Из собрания Гродненского государственного музея истории религии.',
		'categories': ('18th-century manuscripts', 'Polish-language manuscripts', 'Hrodna State Museum of the History of Religion'),
	},
	{
		'slug': 'knga-prolegomenon-in-phisicam',
		'filename': 'Latin physics lecture manuscript Prolegomenon in Phisicam (1781) - National Historical Museum of Belarus.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1781',
		'description_en': 'Opening leaf of a 1781 Latin lecture notes manuscript "Prolegomenon in Phisicam" (Introduction to Physics) from the Grand Duchy of Lithuania. Collection of the National Historical Museum of the Republic of Belarus.',
		'description_be': 'Лацінскі рукапіс курса ўводзін у фізіку «Prolegomenon in Phisicam» (1781). З фондаў Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'description_ru': 'Латинская рукопись конспекта курса введения в физику «Prolegomenon in Phisicam» (1781). Из фондов Национального исторического музея Республики Беларусь.',
		'categories': ('1781 documents', '18th-century manuscripts', 'Latin-language manuscripts', 'National Historical Museum of Belarus'),
	},
	{
		'slug': 'knga-elementa-algerae',
		'filename': 'Latin algebra lecture manuscript Elementa Algebrae (1781) - National Historical Museum of Belarus.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1781',
		'description_en': 'Opening leaf of a 1781 Latin lecture notes manuscript "Elementa Algebrae" (Elements of Algebra) from the Grand Duchy of Lithuania. Collection of the National Historical Museum of the Republic of Belarus.',
		'description_be': 'Лацінскі рукапіс курса алгебры «Elementa Algebrae» (1781). З фондаў Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'description_ru': 'Латинская рукопись конспекта курса алгебры «Elementa Algebrae» (1781). Из фондов Национального исторического музея Республики Беларусь.',
		'categories': ('1781 documents', '18th-century manuscripts', 'Latin-language manuscripts', 'National Historical Museum of Belarus'),
	},
	{
		'slug': 'kniga-6',
		'filename': 'Illuminated Old Believer Znamenny chant manuscript leaf with floral headpiece and initial (1850-1899) - Vetka Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1850|1899}}',
		'description_en': 'Illuminated manuscript leaf in half-uncial script with hook (Znamenny / kryuki) musical notation, polychrome floral headpiece, vyaz rubrication, and decorated initial (second half of the 19th century). Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Ілюмінаваная старонка стараабрадніцкай пеўчай рукапіснай кнігі з крукавой натацыяй і застаўкай (1850–1899). Са збору Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Иллюминированный лист старообрядческой певческой рукописной книги с крюковой нотацией, заставкой и инициалом (1850–1899). Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('19th-century manuscripts', 'Znamenny chant', 'Old Believers', 'Vietka'),
	},
]


def main() -> None:
	'''Upload all 15 verified Batch 15 historical manuscripts to Commons and audit.'''
	os.environ['PYWIKIBOT_DIR'] = DEFAULT_PYWIKIBOT_DIR
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	base_dir = Path('downloads/batch15')
	receipts_path = Path('batch15_receipts.json')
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
			use_artwork_template=False,
		)

		summary = f'Upload public domain historical manuscript from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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

	print(f'BATCH 15 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
