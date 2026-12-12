'''Upload curated, visually & legally verified Batch 7 (11 regional paintings & frescoes).

Covers frameless 2D paintings and historic fresco fragments from regional
Belarusian museums outside the National Art Museum: Gomel Palace and Park
Ensemble, National Historical Museum of Belarus, Brest Regional Museum,
National Polotsk Museum-Reserve, Nesvizh Museum-Reserve, and Hrodna State
Museum of the History of Religion.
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
from upload_batch1 import create_painting_wikidata_item


ITEMS: list[dict[str, Any]] = [
	{
		'slug': 'zhivopis-vid-tiflisa',
		'filename': 'Nikanor Chernetsov - View of Tiflis (1837) - Gomel Palace and Park Ensemble.jpg',
		'author_wikitext': '{{Creator:Nikanor Chernetsov}}',
		'author_death_years': {'Чарняцоў Ніканор Рыгоравіч': 1879},
		'allow_anonymous_override': False,
		'date_wikitext': '1837',
		'description_en': 'View of Tiflis (1837, oil on canvas, 50 × 70 cm) by Nikanor Chernetsov, originally from the Paskevich family collection in Gomel. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Ніканор Чарняцоў. «Від Тыфліса» (1837, палатно, алей, 50 × 70 см), са збору Паскевічаў. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Никанор Чернецов. «Вид Тифлиса» (1837, холст, масло, 50 × 70 см), из коллекции Паскевичей. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': (
			'Nikanor Chernetsov',
			'Paintings of Tbilisi',
			'Gomel Palace complex',
			'19th-century landscape paintings',
		),
		'wikidata': {
			'labels': {'en': 'View of Tiflis', 'be': 'Від Тыфліса', 'ru': 'Вид Тифлиса'},
			'descriptions': {
				'en': '1837 painting by Nikanor Chernetsov in the Gomel Palace and Park Ensemble',
				'be': 'карціна Ніканора Чарняцова (1837)',
				'ru': 'картина Никанора Чернецова (1837)',
			},
			'creator_qid': 'Q15080902',
			'collection_qid': 'Q3919049',
			'year': 1837,
			'materials': ['Q296955', 'Q12321255'],
			'height_cm': 50.0,
			'width_cm': 70.0,
		},
	},
	{
		'slug': 'portret-paskevich-ivan-fedorovich',
		'filename': 'Stanislaw Marszalkiewicz - Portrait of Ivan Fyodorovich Paskevich (1834) - Gomel Palace and Park Ensemble.jpg',
		'author_wikitext': '{{Creator:Stanisław Marszałkiewicz}}',
		'author_death_years': {'Станислав М.(. Маршалкевич (1789-1872)': 1872},
		'allow_anonymous_override': False,
		'date_wikitext': '1834',
		'description_en': 'Miniature portrait of Field Marshal Ivan Fyodorovich Paskevich, Count of Erivan and Prince of Warsaw (1834, watercolor and gouache, 10.7 × 8.5 cm) by Stanisław Marszałkiewicz. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Станіслаў Маршалкевіч. Партрэт генерал-фельдмаршала Івана Фёдаравіча Паскевіча (1834, акварэль, гуаш, 10,7 × 8,5 см). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Станислав Маршалкевич. Портрет генерал-фельдмаршала Ивана Фёдоровича Паскевича (1834, акварель, гуашь, 10,7 × 8,5 см). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': (
			'Stanisław Marszałkiewicz',
			'Ivan Paskevich',
			'Gomel Palace complex',
			'19th-century portrait paintings',
		),
		'wikidata': {
			'labels': {
				'en': 'Portrait of Ivan Fyodorovich Paskevich',
				'be': 'Партрэт Івана Фёдаравіча Паскевіча',
				'ru': 'Портрет Ивана Фёдоровича Паскевича',
			},
			'descriptions': {
				'en': '1834 miniature portrait by Stanisław Marszałkiewicz',
				'be': 'мініяцюрны партрэт Станіслава Маршалкевіча (1834)',
				'ru': 'миниатюрный портрет Станислава Маршалкевича (1834)',
			},
			'creator_qid': 'Q23823696',
			'collection_qid': 'Q3919049',
			'year': 1834,
			'materials': ['Q50030', 'Q204330'],
			'height_cm': 10.7,
			'width_cm': 8.5,
		},
	},
	{
		'slug': 'zhivaps-partret--getmana',
		'filename': 'Aleksander Orlowski - Portrait of a Hetman (1820) - National Historical Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Aleksander Orłowski}}',
		'author_death_years': {'Арлоўскі Аляксандр Восіпавіч': 1832},
		'allow_anonymous_override': False,
		'date_wikitext': '1820',
		'description_en': 'Portrait of a Hetman (1820, pastel on cardboard, 84 × 67 cm) by Aleksander Orłowski. Collection of the National Historical Museum of the Republic of Belarus.',
		'description_be': 'Аляксандр Арлоўскі. «Партрэт гетмана» (1820, кардон, пастэль, 84 × 67 см). Са збору Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'description_ru': 'Александр Орловский. «Портрет гетмана» (1820, картон, пастель, 84 × 67 см). Из собрания Национального исторического музея Республики Беларусь.',
		'categories': (
			'Paintings by Aleksander Orłowski',
			'National Historical Museum of Belarus',
			'19th-century portrait paintings',
			'Paintings in Belarus',
		),
		'wikidata': {
			'labels': {'en': 'Portrait of a Hetman', 'be': 'Партрэт гетмана', 'ru': 'Портрет гетмана'},
			'descriptions': {
				'en': '1820 pastel portrait by Aleksander Orłowski',
				'be': 'пастэльны партрэт Аляксандра Арлоўскага (1820)',
				'ru': 'пастельный портрет Александра Орловского (1820)',
			},
			'creator_qid': 'Q937911',
			'collection_qid': 'Q2034395',
			'year': 1820,
			'materials': ['Q189085', 'Q389782'],
			'height_cm': 84.0,
			'width_cm': 67.0,
		},
	},
	{
		'slug': 'zhivopis-portret-korolja-stanislava-avgusta',
		'filename': 'Portrait of King Stanislaw August Poniatowski (1750-1799) - Brest Regional Museum.jpg',
		'author_wikitext': 'Attributed to {{Creator:Marcello Bacciarelli}}',
		'author_death_years': {'Бачарэлі Марчэла (?)': 1818},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1750|1799}}',
		'description_en': 'Full-length oil portrait of King Stanisław August Poniatowski (second half of the 18th century, oil on canvas, 225 × 156 cm), attributed to Marcello Bacciarelli. Collection of the Brest Regional Museum of Local Lore.',
		'description_be': 'Парадны партрэт караля Станіслава Аўгуста Панятоўскага (другая палова XVIII ст., палатно, алей, 225 × 156 см), прыпісваецца Марчэла Бачарэлі. Са збору Брэсцкага абласнога краязнаўчага музея.',
		'description_ru': 'Парадный портрет короля Станислава Августа Понятовского (вторая половина XVIII в., холст, масло, 225 × 156 см), приписывается Марчелло Баччарелли. Из собрания Брестского областного краеведческого музея.',
		'categories': (
			'Stanisław August Poniatowski',
			'18th-century portrait paintings',
			'Paintings in Belarus',
			'Brest, Belarus',
		),
		'wikidata': {
			'labels': {
				'en': 'Portrait of King Stanisław August Poniatowski',
				'be': 'Партрэт караля Станіслава Аўгуста',
				'ru': 'Портрет короля Станислава Августа',
			},
			'descriptions': {
				'en': '18th-century painting in the Brest Regional Museum',
				'be': 'партрэт XVIII стагоддзя ў Брэсцкім абласным краязнаўчым музеі',
				'ru': 'портрет XVIII века в Брестском областном краеведческом музее',
			},
			'creator_qid': 'Q380717',
			'collection_qid': 'Q13028852',
			'year': 1775,
			'materials': ['Q296955', 'Q12321255'],
			'height_cm': 225.0,
			'width_cm': 156.0,
		},
	},
	{
		'slug': 'zhivopis-ian-iii-sobesskii',
		'filename': 'Portrait of King Jan III Sobieski (1674-1696) - Nesvizh Museum-Reserve.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1674|1696}}',
		'description_en': '17th-century oval portrait of King Jan III Sobieski (1674–1696, oil on wood, 39 × 31.1 cm). Collection of the National Historical and Cultural Museum-Reserve "Nesvizh".',
		'description_be': 'Партрэт караля Яна III Сабескага (1674—1696, дрэва, алей, 39 × 31,1 см). Са збору Нацыянальнага гісторыка-культурнага музея-запаведніка «Нясвіж».',
		'description_ru': 'Портрет короля Яна III Собеского (1674—1696, дерево, масло, 39 × 31,1 см). Из собрания Национального историко-культурного музея-заповедника «Несвиж».',
		'categories': (
			'Niasviž',
			'17th-century portrait paintings',
			'Paintings in Belarus',
		),
		'wikidata': None,
	},
	{
		'slug': 'zhyvapis-partret-stefana-batoryia',
		'filename': 'Portrait of King Stephen Bathory (1850-1859) - Nesvizh Museum-Reserve.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1850|1859}}',
		'description_en': 'Portrait of King Stephen Báthory (1850s, oil on canvas, 91 × 72 cm). Collection of the National Historical and Cultural Museum-Reserve "Nesvizh".',
		'description_be': 'Партрэт караля Стэфана Баторыя (1850-я, палатно, алей, 91 × 72 см). Са збору Нацыянальнага гісторыка-культурнага музея-запаведніка «Нясвіж».',
		'description_ru': 'Портрет короля Стефана Батория (1850-е, холст, масло, 91 × 72 см). Из собрания Национального историко-культурного музея-заповедника «Несвиж».',
		'categories': (
			'Stephen Báthory',
			'Niasviž',
			'19th-century portrait paintings',
			'Paintings in Belarus',
		),
		'wikidata': None,
	},
	{
		'slug': 'zhivopis-volkonskiji-mihail-dmitrievich',
		'filename': 'Portrait of Mikhail Dmitrievich Volkonsky (1840-1850) - Gomel Palace and Park Ensemble.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1840|1850}}',
		'description_en': 'Miniature portrait of Prince Mikhail Dmitrievich Volkonsky in military uniform (1840–1850, watercolor and gouache). Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Мініяцюрны партрэт Міхаіла Дзмітрыевіча Валконскага (1840—1850, акварэль, гуаш). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Миниатюрный портрет Михаила Дмитриевича Волконского (1840—1850, акварель, гуашь). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': (
			'Gomel Palace complex',
			'19th-century portrait paintings',
			'Paintings in Belarus',
		),
		'wikidata': {
			'labels': {
				'en': 'Portrait of Mikhail Dmitrievich Volkonsky',
				'be': 'Партрэт Міхаіла Дзмітрыевіча Валконскага',
				'ru': 'Портрет Михаила Дмитриевича Волконского',
			},
			'descriptions': {
				'en': '1840s miniature portrait in the Gomel Palace and Park Ensemble',
				'be': 'мініяцюрны партрэт 1840-х гг. у Гомельскім палацава-паркавым ансамблі',
				'ru': 'миниатюрный портрет 1840-х гг. в Гомельском дворцово-парковом ансамбле',
			},
			'creator_qid': 'Q4233718',
			'collection_qid': 'Q3919049',
			'year': 1845,
			'materials': ['Q50030', 'Q204330'],
			'height_cm': 10.0,
			'width_cm': 8.0,
		},
	},
	{
		'slug': 'zhivopis-vid-selskogo-pejizazha',
		'filename': 'Rural Landscape with Shepherd and Cottage (1881-1899) - Gomel Palace and Park Ensemble.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1881|1899}}',
		'description_en': 'Rural landscape showing a shepherd leading cattle along a tree-lined path past a cottage (1881–1899, oil on canvas, 31 × 47 cm). Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Від сельскага пейзажу з пастухом, статкам кароў і хаткі пад дрэвамі (1881—1899, палатно, алей, 31 × 47 см). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Вид сельского пейзажа с пастухом, стадом коров и домиком (1881—1899, холст, масло, 31 × 47 см). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': (
			'Gomel Palace complex',
			'19th-century landscape paintings',
			'Paintings in Belarus',
		),
		'wikidata': None,
	},
	{
		'slug': 'scenaps-fragment-arhangel-2',
		'filename': 'Archangel wall painting fragment from Transfiguration Church in Polotsk (1885) - Polotsk Museum-Reserve.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1885',
		'description_en': 'Wall painting fragment depicting an Archangel (1885, oil on plaster, 96 × 135 cm), removed during conservation from the northern slope of the altar transverse arch of the Church of the Transfiguration in Polotsk. Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Фрагмент сценапісу «Архангел» (1885, шпаклёўка, алей, 96 × 135 см) з паўночнага схілу падпружнай аркі алтара Спаса-Праабражэнскай царквы ў Полацку. Са збору Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Фрагмент стенописи «Архангел» (1885, шпаклёвка, масло, 96 × 135 см) с северного склона подпружной арки алтаря Спасо-Преображенской церкви в Полоцке. Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': (
			'Polack',
			'Paintings in Belarus',
		),
		'wikidata': None,
	},
	{
		'slug': 'scenaps-fragment-svjatija-knjaz-uladzmr--aljaksandr-nesk',
		'filename': 'Saints Vladimir and Alexander Nevsky wall painting fragment from Transfiguration Church in Polotsk (1885).jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1885',
		'description_en': 'Wall painting fragment depicting Saint Princes Vladimir and Alexander Nevsky (1885, oil on plaster, 250 × 142 cm), from the southern slope of the transverse arch of the western arm of the Church of the Transfiguration in Polotsk. Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Фрагмент сценапісу «Святыя князі Уладзімір і Аляксандр Неўскі» (1885, шпаклёўка, алей, 250 × 142 см) са Спаса-Праабражэнскай царквы ў Полацку. Са збору Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Фрагмент стенописи «Святые князья Владимир и Александр Невский» (1885, шпаклёвка, масло, 250 × 142 см) из Спасо-Преображенской церкви в Полоцке. Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': (
			'Polack',
			'Paintings in Belarus',
		),
		'wikidata': None,
	},
	{
		'slug': 'abraz-svjataja-sjamja-2',
		'filename': 'Hiliary Khayetski - Holy Family (17th century) - Hrodna Museum of Religion.jpg',
		'author_wikitext': 'Hiliary Khayetski (Гілярый Хаецкі, 17th century)',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '{{other date|century|17}}',
		'description_en': '17th-century icon painting "The Holy Family" by Hiliary Khayetski (oil on canvas, 76.5 × 55 cm), depicting the Virgin Mary, Saint Joseph, and the Christ Child seated around a table with a paschal lamb. Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Гілярый Хаецкі. Абраз «Святая сям’я» (XVII ст., палатно, алей, 76,5 × 55 см). Са збору Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Гилярий Хаецкий. Икона «Святая семья» (XVII в., холст, масло, 76,5 × 55 см). Из собрания Гродненского государственного музея истории религии.',
		'categories': (
			'Hrodna State Museum of the History of Religion',
			'Holy Family in art',
			'Icons in Belarus',
			'Paintings in Belarus',
		),
		'wikidata': {
			'labels': {'en': 'Holy Family', 'be': 'Святая сям’я', 'ru': 'Святая семья'},
			'descriptions': {
				'en': '17th-century painting by Hiliary Khayetski in the Hrodna State Museum of the History of Religion',
				'be': 'абраз XVII ст. у Гродзенскім дзяржаўным музеі гісторыі рэлігіі',
				'ru': 'икона XVII века в Гродненском государственном музее истории религии',
			},
			'creator_qid': 'Q4233718',
			'collection_qid': 'Q12219067',
			'year': 1650,
			'materials': ['Q296955', 'Q12321255'],
			'height_cm': 76.5,
			'width_cm': 55.0,
		},
	},
]


def main() -> None:
	'''Upload Batch 7 regional paintings, create Wikidata items, and audit Commons.'''
	os.environ['PYWIKIBOT_DIR'] = DEFAULT_PYWIKIBOT_DIR
	import pywikibot

	pywikibot.config.put_throttle = 2.5
	pywikibot.config.usernames['wikidata']['wikidata'] = 'Vitaly Zdanevich'
	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()
	wd_site = pywikibot.Site('wikidata', 'wikidata')
	wd_site.login()

	receipts_path = Path('batch7_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists():
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_slugs = {r['slug'] for r in receipts if r.get('status') in ('uploaded', 'duplicate_sha1')}

	base_dir = Path('downloads/batch7')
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
		expected_title = f"File:{spec['filename']}"
		if dups and expected_title not in dups:
			print(f'[{idx}/{total}] SKIP dup SHA-1 {slug}: {dups}', flush=True)
			receipts.append({'slug': slug, 'status': 'duplicate_sha1', 'existing': dups, 'sha1': sha1_hex})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding='utf-8')
			continue

		if dups and expected_title in dups:
			fp = pywikibot.FilePage(commons_site, expected_title)
			result = {'title': expected_title, 'url': fp.full_url()}
		else:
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
				use_artwork_template=True,
			)

			summary = f'Upload public domain painting from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
			result = upload_to_commons(
				local_path=local_img,
				target_filename=spec['filename'],
				wikitext=wikitext,
				summary=summary,
			)
			if result['sha1'].lower() != sha1_hex.lower() or result['size'] != len(img_bytes):
				raise RuntimeError(f'Post-upload verification mismatch for {slug}: {result}')

		wd_qid = ''
		if spec.get('wikidata'):
			wd_qid = create_painting_wikidata_item(
				wd_site=wd_site,
				spec=spec['wikidata'],
				commons_filename=spec['filename'],
				detail_url=rec.detail_url,
			)
			file_page = pywikibot.FilePage(commons_site, f"File:{spec['filename']}")
			updated_text = file_page.text.replace('|wikidata = \n', f'|wikidata = {wd_qid}\n')
			if updated_text != file_page.text:
				file_page.text = updated_text
				file_page.save(summary=f'Link Wikidata item {wd_qid}', minor=True)

		row: dict[str, Any] = {
			'slug': slug,
			'status': 'uploaded',
			'commons_title': result['title'],
			'commons_url': result['url'],
			'sha1': sha1_hex,
			'bytes': len(img_bytes),
			'license': decision.license_wikitext,
			'source_url': rec.detail_url,
		}
		if wd_qid:
			row['wikidata_qid'] = wd_qid
		receipts.append(row)
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding='utf-8')
		print(f'[{idx}/{total}] UPLOADED {result["title"]} | WD={wd_qid or "-"}', flush=True)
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

	print(f'BATCH 7 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
