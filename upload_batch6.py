'''Upload curated, visually & legally verified Batch 6 (12 historical documents & postcards).

Covers pre-1906 flat 2D archival scans from regional Belarusian museums:
- Panoramic postcards of Hlybokaye (1885-1904), Vitebsk St. Barbara's Church (1895-1904),
  and Odesa Cyclists' Society Velodrome (1902)
- 1586 Royal Privilege signed by King Stephen Báthory (Hrodna Museum)
- 1697 Babruysk deed of sale (Babruysk Museum)
- 1883 surveyed land plan of Svoyashki farmstead, Novogrudok County (Baranavichy Museum)
- 1882-1905 Nesvizh archival documents (Nesvizh Teachers' Seminary, Volunteer Fire Society,
  Radziwiłł Ordynacja treasury receipt, 1888 passport, and 1905 Order of Saint Anna patent).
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
		'slug': 'pashtouka-glybokae',
		'filename': 'Panoramic view of Hlybokaye with the Carmelite and Holy Trinity churches, postcard (1885-1904) - Hlybokaye Museum.jpg',
		'date_wikitext': '{{other date|between|1885|1904}}',
		'description_en': 'Historical postcard showing a panoramic view of Hlybokaye (Glubokoye) with the former Carmelite Church (now Cathedral of the Nativity of the Blessed Virgin Mary) and Holy Trinity Church on the horizon, captioned "Глубокое" at lower left (1885–1904). Collection of the Hlybokaye Historical and Ethnographic Museum.',
		'description_be': 'Гістарычная паштоўка з панарамным відам на Глыбокае з былым кармеліцкім касцёлам (цяпер сабор Раства Прасвятой Багародзіцы) і Троіцкім касцёлам, надпіс «Глубокое» злева ўнізе (1885—1904). Са збору Глыбоцкага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Историческая открытка с панорамным видом на Глубокое с бывшим кармелитским костёлом (ныне собор Рождества Пресвятой Богородицы) и Троицким костёлом, надпись «Глубокое» слева внизу (1885—1904). Из собрания Глубокского историко-этнографического музея.',
		'categories': (
			'Hlybokaje',
			'Postcards of Belarus',
			'20th-century postcards of Belarus',
			'1904 in Belarus',
		),
	},
	{
		'slug': 'pashtoka-gruss-aus-witesk-katholische-kirche',
		'filename': 'Gruss aus Witebsk - Church of Saint Barbara in Vitebsk postcard (1895-1904) - Hrodna Museum of Religion.jpg',
		'date_wikitext': '{{other date|between|1895|1904}}',
		'description_en': 'Historical postcard "Gruss aus Witebsk. Katholische Kirche" (1895–1904) depicting the neo-Romanesque Catholic Church of Saint Barbara in Vitebsk. Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Гістарычная паштоўка «Gruss aus Witebsk. Katholische Kirche» (1895—1904) з выявай касцёла Святой Барбары ў Віцебску. Са збору Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Историческая открытка «Gruss aus Witebsk. Katholische Kirche» (1895—1904) с изображением костёла Святой Варвары в Витебске. Из собрания Гродненского государственного музея истории религии.',
		'categories': (
			'Church of Saint Barbara in Viciebsk',
			'Postcards of Viciebsk',
			'Viciebsk in the 1900s',
			'20th-century postcards of Belarus',
		),
	},
	{
		'slug': 'kartka-pashtovaja-odessa---odessa-obzchestvo-velosipedistov-ciklodrom-la-s---te-des-amateurs-de-iziclet',
		'filename': 'Odessa Cyclists Society Velodrome entrance gate, postcard No. 11 (1902) - Minsk Regional Museum.jpg',
		'date_wikitext': '1902',
		'description_en': 'Historical postcard No. 11 (1902) showing the decorative wooden entrance gate of the Odessa Cyclists Society Velodrome ("Одесса. — Odessa. Общество Велосипедистовъ Циклодромъ"). Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Гістарычная паштоўка № 11 (1902) з выявай уваходнай брамы веладрома Адэскага таварыства веласіпедыстаў («Одесса. — Odessa. Общество Велосипедистовъ Циклодромъ»). З фондаў Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Историческая открытка № 11 (1902) с изображением входных ворот циклодрома Одесского общества велосипедистов («Одесса. — Odessa. Общество Велосипедистовъ Циклодромъ»). Из фондов Минского областного краеведческого музея.',
		'categories': (
			'Postcards of Odesa',
			'1902 in Ukraine',
			'Velodromes in Ukraine',
		),
	},
	{
		'slug': 'plan-khutora-svoiashki-krestianina-i-o-zeidelia-minskoi-gubernii-novogrudskogo-uezda-sniat-v-1883-g-vsego-v-plane-14-desiatin-dobavleny-2-desiatiny',
		'filename': 'Surveyed land plan of Svoyashki farmstead, Novogrudok County, Minsk Governorate (1883) - Baranavichy Museum.jpg',
		'date_wikitext': '1883',
		'description_en': 'Hand-drawn surveyed land plan of the Svoyashki farmstead belonging to peasant I. O. Zeidel in Novogrudok County, Minsk Governorate (14 dessiatinas plus 2 added dessiatinas), surveyed in 1883. Collection of the Baranavichy Museum of Local Lore.',
		'description_be': 'Рукапісны план хутара Сваяшкі селяніна І. В. Зэйдэля Навагрудскага павета Мінскай губерні (14 дзесяцін з дадаткам 2 дзесяцін), зняты ў 1883 годзе. Са збору Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Рукописный план хутора Свояшки крестьянина И. О. Зейделя Новогрудского уезда Минской губернии (14 десятин и добавлены 2 десятины), снят в 1883 году. Из собрания Барановичского краеведческого музея.',
		'categories': (
			'Maps of Belarus',
			'1883 maps',
			'Baranavičy',
			'1880s documents',
		),
	},
	{
		'slug': 'pryvilei-stefana-batoryia-andreiu-iundzilu',
		'filename': 'Royal privilege of King Stephen Bathory to Andrei Yundzil (1586) - Hrodna Museum.jpg',
		'date_wikitext': '1586',
		'description_en': 'Royal privilege issued in 1586 by Stephen Báthory, King of Poland and Grand Duke of Lithuania, to Andrei Yundzil, written in Chancery Ruthenian with an embossed paper royal seal and the King\'s autograph signature "Stephanus Rex" at lower right. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Каралеўскі прывілей Стафана Баторыя Андрэю Юндзілу (1586) на старабеларускай мове з папяровай пячаткай і аўтографам караля «Stephanus Rex» справа ўнізе. З фондаў Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Королевская привилегия Стефана Батория Андрею Юндилу (1586) на старобелорусском языке с тисненой бумажной печатью и автографом короля «Stephanus Rex» справа внизу. Из фондов Гродненского государственного историко-археологического музея.',
		'categories': (
			'Stephen Báthory',
			'1586 documents',
			'16th-century manuscripts',
			'Hrodna State Historico-Archaeological Museum',
		),
	},
	{
		'slug': 'dokument-pismo-prodazhnoe-mezchanina-bobrujiskogo-tarasa-abramickogo',
		'filename': 'Deed of sale of Babruysk burgher Taras Abramitsky (1697) - Babruysk Museum.jpg',
		'date_wikitext': '1697',
		'description_en': 'Handwritten deed of sale (1697) executed by Babruysk burgher Taras Abramitsky in the Grand Duchy of Lithuania. Collection of the Babruysk Museum of Local Lore.',
		'description_be': 'Рукапісны продажы ліст бабруйскага мешчаніна Тараса Абраміцкага (1697). З фондаў Бабруйскага краязнаўчага музея.',
		'description_ru': 'Рукописное продажное письмо бобруйского мещанина Тараса Абрамицкого (1697). Из фондов Бобруйского краеведческого музея.',
		'categories': (
			'Babrujsk',
			'1697 documents',
			'17th-century documents',
		),
	},
	{
		'slug': 'lst-direktara-njasvzhskaji-nastanckaji-semnari--njasvzhskuju-garadskuju-dumu',
		'filename': 'Letter of the Director of the Nesvizh Teachers Seminary to the Nesvizh City Duma (1882) - Nesvizh Museum.jpg',
		'date_wikitext': '1882',
		'description_en': 'Official letter (13 May 1882) from the Director of the Nesvizh Teachers\' Seminary (Vilna Educational District) to the Nesvizh City Duma. Collection of the Nesvizh Historical and Local Lore Museum.',
		'description_be': 'Афіцыйны ліст дырэктара Нясвіжскай настаўніцкай семінарыі ў Нясвіжскую гарадскую думу (13 мая 1882). Са збору Нясвіжскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Официальное письмо директора Несвижской учительской семинарии в Несвижскую городскую думу (13 мая 1882). Из собрания Несвижского историко-краеведческого музея.',
		'categories': (
			'Niasviž',
			'1882 in Belarus',
			'1880s documents',
			'Documents of the Russian Empire',
		),
	},
	{
		'slug': 'pratakol-pasjadzhennja-chlena-njasvzhskaga-dobraahvotnaga-pazharnaga-tavaristva',
		'filename': 'Minutes of the Nesvizh Volunteer Fire Society meeting (23 August 1901) - Nesvizh Museum.jpg',
		'date_wikitext': '1901-08-23',
		'description_en': 'Minutes of a board meeting of the Nesvizh Volunteer Fire Society (23 August 1901) on official letterhead with handwritten signatures of board members. Collection of the Nesvizh Historical and Local Lore Museum.',
		'description_be': 'Пратакол пасяджэння праўлення Нясвіжскага добраахвотнага пажарнага таварыства ад 23 жніўня 1901 года з подпісамі членаў праўлення. Са збору Нясвіжскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Протокол заседания правления Несвижского добровольного пожарного общества от 23 августа 1901 года с подписями членов правления. Из собрания Несвижского историко-краеведческого музея.',
		'categories': (
			'Niasviž',
			'1901 in Belarus',
			'1900s documents',
			'Documents of the Russian Empire',
		),
	},
	{
		'slug': 'kvtancija-galonaji-kasi-maentka-knjazja-radzvla-na-mja-slanmskaga-mkalaja',
		'filename': 'Receipt of the Main Treasury of Prince Antoni Wilhelm Radziwill estates in Nesvizh (1902) - Nesvizh Museum.jpg',
		'date_wikitext': '1902',
		'description_en': 'Printed and handwritten financial receipt issued in 1902 by the Main Treasury of the Estates of Prince Ordynat Antoni Wilhelm Radziwiłł in Nesvizh to Mikalai Slonimski. Collection of the Nesvizh Historical and Local Lore Museum.',
		'description_be': 'Квітанцыя Галоўнай касы маёнткаў князя-ардыната Антонія Вільгельма Радзівіла ў Нясвіжы на імя Мікалая Слонімскага (1902). Са збору Нясвіжскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Квитанция Главной кассы имений князя-ордината Антония Вильгельма Радзивилла в Несвиже на имя Николая Слонимского (1902). Из собрания Несвижского историко-краеведческого музея.',
		'categories': (
			'Niasviž',
			'Radziwiłł family',
			'1902 in Belarus',
			'1900s documents',
		),
	},
	{
		'slug': 'pashpart-gadavi-njasvzhskaji-mjashchank-gchigr',
		'filename': 'One-year passport of Nesvizh burgher Hanna Chyhir (1888) - Nesvizh Museum.jpg',
		'date_wikitext': '1888',
		'description_en': 'One-year internal passport issued in 1888 by the Nesvizh Townspeople Administration under Emperor Alexander III to Nesvizh burgher Hanna Chyhir (Chigir). Collection of the Nesvizh Historical and Local Lore Museum.',
		'description_be': 'Гадавы пашпарт нясвіжскай мяшчанкі Ганны Іванаўны Чыгір, выдадзены ў 1888 годзе Нясвіжскай мяшчанскай управай. Са збору Нясвіжскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Годовой паспорт несвижской мещанки Анны Ивановны Чигирь, выданный в 1888 году Несвижской мещанской управой. Из собрания Несвижского историко-краеведческого музея.',
		'categories': (
			'Niasviž',
			'Passports of the Russian Empire',
			'1888 in Belarus',
			'1880s documents',
		),
	},
	{
		'slug': 'pasvedchanne-ab-priznachenn-na-pasadu--inspektoru-narodnih-uchilizch-vitebskoji-guberni-schensnovichu',
		'filename': 'Appointment certificate of K. K. Shchensnovich as Director of the Nesvizh Teachers Seminary (1904) - Nesvizh Museum-Reserve.jpg',
		'date_wikitext': '1904-01-17',
		'description_en': 'Official notice from the Trustee of the Vilna Educational District (17 January 1904, No. 459) notifying State Councillor Shchensnovich, Inspector of Public Schools of Vitebsk Governorate, of his Imperial appointment as Director of the Nesvizh Teachers\' Seminary. Collection of the National Historical and Cultural Museum-Reserve "Nesvizh".',
		'description_be': 'Афіцыйнае пасведчанне папячыцеля Віленскай навучальнай акругі ад 17 студзеня 1904 года № 459 аб прызначэнні інспектара народных вучылішчаў Віцебскай губерні Счэнсновіча дырэктарам Нясвіжскай настаўніцкай семінарыі. Са збору Нацыянальнага гісторыка-культурнага музея-запаведніка «Нясвіж».',
		'description_ru': 'Официальное уведомление попечителя Виленского учебного округа от 17 января 1904 года № 459 о назначении инспектора народных училищ Витебской губернии Сченсновича директором Несвижской учительской семинарии. Из собрания Национального историко-культурного музея-заповедника «Несвиж».',
		'categories': (
			'Niasviž',
			'1904 in Belarus',
			'1900s documents',
			'Documents of the Russian Empire',
		),
	},
	{
		'slug': 'gramata-pasvedchanne-da-ordena-svjatoji-ganni--stupen',
		'filename': 'Imperial patent awarding Order of Saint Anna 3rd Class to Director Shchensnovich of Nesvizh Teachers Seminary (1905).jpg',
		'date_wikitext': '1905-05-02',
		'description_en': 'Imperial charter issued in Saint Petersburg on 2 May 1905 by Emperor Nicholas II awarding the Imperial Order of Saint Anna, 3rd Class, to State Councillor Kondrat Shchensnovich, Director of the Nesvizh Teachers\' Seminary. Collection of the National Historical and Cultural Museum-Reserve "Nesvizh".',
		'description_be': 'Імператарская грамата ад 2 мая 1905 года аб узнагароджанні дырэктара Нясвіжскай настаўніцкай семінарыі стацкага саветніка Кандрата Счэнсновіча ордэнам Святой Ганны III ступені. Са збору Нацыянальнага гісторыка-культурнага музея-запаведніка «Нясвіж».',
		'description_ru': 'Императорская грамота от 2 мая 1905 года о награждении директора Несвижской учительской семинарии статского советника Кондрата Сченсновича орденом Святой Анны III степени. Из собрания Национального историко-культурного музея-заповедника «Несвиж».',
		'categories': (
			'Niasviž',
			'Order of Saint Anna',
			'1905 in Belarus',
			'1900s documents',
			'Documents of the Russian Empire',
		),
	},
]


def main() -> None:
	'''Upload Batch 6 archival documents & postcards and run Commons audit.'''
	os.environ['PYWIKIBOT_DIR'] = DEFAULT_PYWIKIBOT_DIR
	import pywikibot

	pywikibot.config.put_throttle = 2.5
	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	receipts_path = Path('batch6_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists():
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_slugs = {r['slug'] for r in receipts if r.get('status') in ('uploaded', 'duplicate_sha1')}

	base_dir = Path('downloads/batch6_gems')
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

		decision = evaluate_rights(rec, visual_2d_verified=True, current_year=2026)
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
			author_wikitext='{{unknown|author}}',
			date_wikitext=spec['date_wikitext'],
			categories=spec['categories'],
			image_url=rec.image_urls[0],
			use_artwork_template=False,
		)

		summary = f'Upload public domain historical artifact from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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

	print(f'BATCH 6 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
