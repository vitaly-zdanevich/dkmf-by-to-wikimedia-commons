'''Upload curated, visually & legally verified Batch 2 (36 artifacts) from dkmf.by.

Includes 34 genuinely missing Belarusian-master paintings from the National Art
Museum of the Republic of Belarus (visually inspected on contact sheets 01-05)
plus 2 visually verified 19th-century Belarusian historical documents/bonds.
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


MATERIAL_QIDS = {
	'Палатно': 'Q12321255',
	'Фанера': 'Q219803',
	'Кардон': 'Q389782',
	'Папера': 'Q11472',
	'Дрэва': 'Q287',
}

TECH_QIDS = {
	'Алей': 'Q296955',
}

AUTHOR_META: dict[str, dict[str, Any]] = {
	'Пэн Юдаль Мойшавіч': {
		'en': 'Yehuda Pen',
		'be': 'Юдаль Пэн',
		'ru': 'Юдель Пэн',
		'be_gen': 'Юдаля Пэна',
		'ru_gen': 'Юделя Пэна',
		'qid': 'Q1392303',
		'death': 1937,
		'creator': '{{Creator:Yury Pen}}',
		'cat': 'Paintings by Yury Pen',
	},
	'Волков В.В. Валентин Викторович': {
		'en': 'Valiancin Volkaŭ',
		'be': 'Валянцін Волкаў',
		'ru': 'Валентин Волков',
		'be_gen': 'Валянціна Волкава',
		'ru_gen': 'Валентина Волкова',
		'qid': 'Q3918979',
		'death': 1964,
		'creator': '{{Creator:Valiancin Volkaŭ}}',
		'cat': 'Paintings by Valiancin Volkaŭ',
	},
	'Гараўскі Апалінарый Гілярыевіч': {
		'en': 'Apollinary Goravsky',
		'be': 'Апалінарый Гараўскі',
		'ru': 'Аполлинарий Горавский',
		'be_gen': 'Апалінарыя Гараўскага',
		'ru_gen': 'Аполлинария Горавского',
		'qid': 'Q4143452',
		'death': 1900,
		'creator': '{{Creator:Apollinary Goravsky}}',
		'cat': 'Paintings by Apollinary Goravsky',
	},
	'Хруцкі Іван Фаміч': {
		'en': 'Ivan Khrutsky',
		'be': 'Іван Хруцкі',
		'ru': 'Иван Хруцкий',
		'be_gen': 'Івана Хруцкага',
		'ru_gen': 'Ивана Хруцкого',
		'qid': 'Q2509630',
		'death': 1885,
		'creator': '{{Creator:Ivan Khrutsky}}',
		'cat': 'Paintings by Ivan Khrutsky',
	},
	'Жукоўскі Станіслаў Юльянавіч': {
		'en': 'Stanisław Żukowski',
		'be': 'Станіслаў Жукоўскі',
		'ru': 'Станислав Жуковский',
		'be_gen': 'Станіслава Жукоўскага',
		'ru_gen': 'Станислава Жуковского',
		'qid': 'Q2498462',
		'death': 1944,
		'creator': '{{Creator:Stanislav Zhukovsky}}',
		'cat': 'Paintings by Stanislav Yulianovich Zhukovsky',
	},
}

# (slug, en_title, genre_cat_key, extra_cats)
PAINTING_SPECS: list[tuple[str, str, str, tuple[str, ...]]] = [
	# Yehuda Pen (16)
	('zhivopis-doroga-etjud', 'Road. Study', 'landscape', ()),
	('zhivopis-naturzchik-etjud', 'Male Model. Study', 'portrait', ()),
	('zhivopis-avtoportret-v-solomennoji-shljape', 'Self-Portrait in a Straw Hat', 'portrait', ()),
	('zhivopis-portret-starika-2', 'Portrait of an Old Man', 'portrait', ()),
	('zhivopis-muzhskoji-portret-5', 'Portrait of a Man', 'portrait', ()),
	('zhivopis-avtoportret-14', 'Self-Portrait', 'portrait', ()),
	('zhivopis-komsomolec-sapozhnik', 'Komsomol Shoemaker', 'general', ()),
	('zhivopis-luchosa', 'Luchosa River', 'landscape', ('Lučosa',)),
	('zhivopis-starik-s-perom-kopija-s-rembrandta', 'Old Man with a Quill (Copy after Rembrandt)', 'portrait', ()),
	('zhivopis-zhenskiji-portret-7', 'Portrait of a Woman', 'portrait', ()),
	('zhivopis-portret-neizvestnogo', 'Portrait of an Unknown Man', 'portrait', ()),
	('zhivopis-kupanie-na-vitbe-etjud', 'Bathing on the Vitba River. Study', 'landscape', ('Vitsba River',)),
	('zhivopis-izvozchiki', 'Cabmen', 'general', ()),
	('zhivopis-kurgan', 'Mound', 'landscape', ()),
	('zhivopis-u-kalitki-etjud', 'At the Gate. Study', 'general', ()),
	('zhivopis-lodochnaja-pristan-u-reki', 'Boat Pier by the River', 'landscape', ()),
	# Valiancin Volkaŭ (2)
	('zhivopis-pod-derevom', 'Under a Tree', 'portrait', ()),
	('zhivopis-armjanka-gimnazistka', 'Armenian Gymnasium Student', 'portrait', ()),
	# Apollinary Goravsky (5)
	('zhivopis-klever-v-cvetu', 'Clover in Bloom', 'landscape', ()),
	('zhivopis-pejizazh-s-rekoji-i-dorogoji', 'Landscape with a River and a Road', 'landscape', ()),
	('zhivopis-selskiji-pejizazh', 'Rural Landscape', 'landscape', ()),
	('zhivopis-zhenskiji-portret-u-rojalja', 'Portrait of a Woman at the Grand Piano', 'portrait', ()),
	('zhivopis-zhenskiji-portret-u-molberta', 'Portrait of a Woman at the Easel', 'portrait', ()),
	# Ivan Khrutsky (4)
	('zhivopis-portret-ieromonaha-vikentija-lisovskogo', 'Portrait of Hieromonk Vikenty Lisovsky', 'portrait', ()),
	('zhivopis-muzhskoji-portret-6', 'Portrait of a Man', 'portrait', ()),
	('zhivopis-bitaja-dich-ovozchi-gribi', 'Dead Game, Vegetables, and Mushrooms', 'still_life', ()),
	('zhivopis-portret-neizvestnoji-s-cvetami-i-fruktami', 'Portrait of an Unknown Woman with Flowers and Fruit', 'portrait', ('Still-life paintings in the National Arts Museum of the Republic of Belarus',)),
	# Stanisław Żukowski (7)
	('zhivopis-uglovaja-gostinaja-usadba-rozhdestveno', 'Corner Drawing Room (Rozhdestveno Estate)', 'general', ('Paintings of interiors',)),
	('zhivopis-letniji-vecher-na-ozere', 'Summer Evening on the Lake', 'landscape', ()),
	('zhivopis-biloe', 'The Past', 'general', ('Paintings of interiors',)),
	('zhivopis-v-mae', 'In May', 'general', ('Paintings of interiors',)),
	('zhivopis-nochju-interer', 'At Night (Interior)', 'general', ('Paintings of interiors',)),
	('zhivopis-koster-vesennjaja-noch', 'Campfire. Spring Night', 'landscape', ()),
	('zhivopis-noch-pod-rozhdestvo-interer-s-elkoji', 'Christmas Eve (Interior with a Christmas Tree)', 'general', ('Paintings of interiors',)),
]

EXTRA_NON_PAINTINGS: list[dict[str, Any]] = [
	{
		'slug': 'obligacija-goroda-gomelja-v-sto-rubleji',
		'json_path': 'downloads/batch1/obligacija-goroda-gomelja-v-sto-rubleji.json',
		'img_path': 'downloads/batch1/obligacija-goroda-gomelja-v-sto-rubleji_0.jpg',
		'filename': 'City of Gomel 100-ruble 5 percent bearer bond No. 186 (1899).jpg',
		'date_wikitext': '1899',
		'description_en': '100-ruble 5% bearer municipal bond No. 186 issued by the City of Gomel in 1899, bearing the seal of the Gomel City Council and signatures of the mayor, board members, and accountant. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Аблігацыя горада Гомеля № 186 вартасцю сто рублёў на прад’яўніка (5% гадавых), выпушчаная ў 1899 годзе, з пячаткай Гомельскай гарадской управы і подпісамі гарадскога галавы, членаў управы і бухгалтара. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Облигация города Гомеля № 186 в сто рублей на предъявителя (5% годовых), выпущенная в 1899 году, с печатью Гомельской городской управы и подписями городского головы, членов управы и бухгалтера. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': (
			'Homieĺ',
			'Gomel Palace complex',
			'Russian Empire Bonds',
			'Bonds of Russia',
			'1899 in Belarus',
		),
	},
	{
		'slug': 'gramata-vlenskaga-unversteta',
		'json_path': 'downloads/batch1/gramata-vlenskaga-unversteta.json',
		'img_path': 'downloads/batch1/gramata-vlenskaga-unversteta_0.jpg',
		'filename': 'Diploma of the Imperial University of Vilnius (1818) - Minsk Regional Museum.jpg',
		'date_wikitext': '1818',
		'description_en': 'Trilingual diploma (Latin, Russian, and Polish) issued in 1818 by the Imperial University of Vilnius (Caesarea Universitas Litterarum Vilnensis) under Emperor Alexander I, signed by Rector Szymon Malewski and Dean Zachariasz Niemczewski. Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Трохмоўная грамата (на лацінскай, рускай і польскай мовах), выдадзеная ў 1818 годзе Імператарскім Віленскім універсітэтам (Caesarea Universitas Litterarum Vilnensis) за подпісамі рэктара Шымана Малеўскага і дэкана Захарыяша Нямчэўскага. З фондаў Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Трёхъязычная грамота (на латинском, русском и польском языках), выданная в 1818 году Императорским Виленским университетом (Caesarea Universitas Litterarum Vilnensis) за подписями ректора Шимона Малевского и декана Захариаша Немчевского. Из фондов Минского областного краеведческого музея.',
		'categories': (
			'Vilnius University',
			'Diplomas',
			'1810s documents',
			'1818 in Belarus',
		),
	},
]


def strip_prefix(title: str) -> str:
	'''Remove leading Жывапіс/Живопись prefix and surrounding guillemets for clean labels.'''
	s = title.strip()
	for pref in ('Жывапіс ', 'Живопись '):
		if s.startswith(pref):
			s = s[len(pref):].strip()
	if s.startswith('«') and s.endswith('»') and s.count('«') == 1:
		s = s[1:-1].strip()
	return s


def date_parts(start_year: int | None, end_year: int | None) -> tuple[str, str, int]:
	'''Return (filename_year_label, commons_date_wikitext, wikidata_year).'''
	sy = start_year or end_year
	ey = end_year or start_year
	assert sy is not None and ey is not None
	if sy == ey:
		return str(sy), str(sy), sy
	return f'{sy}-{ey}', f'{{{{other date|between|{sy}|{ey}}}}}', ey


def museum_genre_category(century: int, genre_key: str) -> str:
	'''Return verified National Art Museum of Belarus century+genre category.'''
	c_str = '19th-century' if century == 19 else '20th-century'
	if genre_key == 'landscape':
		return f'{c_str} landscape paintings in the National Arts Museum of the Republic of Belarus'
	if genre_key == 'portrait':
		return f'{c_str} portrait paintings in the National Arts Museum of the Republic of Belarus'
	if genre_key == 'still_life':
		return 'Still-life paintings in the National Arts Museum of the Republic of Belarus'
	return f'{c_str} paintings in the National Arts Museum of the Republic of Belarus'


def main() -> None:
	'''Execute Batch 2 uploads with per-file rights checks, SHA-1 dedup, and Wikidata creation.'''
	os.environ['PYWIKIBOT_DIR'] = DEFAULT_PYWIKIBOT_DIR
	import pywikibot

	pywikibot.config.put_throttle = 1.5
	pywikibot.config.usernames['wikidata']['wikidata'] = 'Vitaly Zdanevich'
	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()
	wd_site = pywikibot.Site('wikidata', 'wikidata')
	wd_site.login()

	raw_all = json.loads(Path('downloads/nkhm_zhivopis_raw.json').read_text(encoding='utf-8'))
	raw_by_slug = {item['Url']: item for item in raw_all if item.get('Url')}

	receipts_path = Path('batch2_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists():
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_slugs = {r['slug'] for r in receipts if r.get('status') in ('uploaded', 'duplicate_sha1')}

	total_items = len(PAINTING_SPECS) + len(EXTRA_NON_PAINTINGS)
	counter = 0

	# Part 1: 34 National Art Museum paintings
	for slug, en_title, genre_key, extra_cats in PAINTING_SPECS:
		counter += 1
		if slug in done_slugs:
			print(f'[{counter}/{total_items}] Already done: {slug}', flush=True)
			continue

		raw = raw_by_slug[slug]
		rec = parse_exhibit_json(raw)
		auth_key = rec.authors[0]
		am = AUTHOR_META[auth_key]

		local_img = Path('downloads/nkhm') / f'{slug}.jpg'
		img_bytes = local_img.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()

		decision = evaluate_rights(
			rec,
			visual_2d_verified=True,
			author_death_years={auth_key: am['death']},
			current_year=2026,
		)
		if not decision.eligible:
			raise RuntimeError(f'Legal check failed for {slug}: {decision.reason}')

		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{counter}/{total_items}] SKIP dup SHA-1 {slug}: {dups}', flush=True)
			receipts.append({'slug': slug, 'status': 'duplicate_sha1', 'existing': dups, 'sha1': sha1_hex})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding='utf-8')
			continue

		sy = rec.creating_times[0].start_year
		ey = rec.creating_times[0].end_year or sy
		year_label, date_wt, wd_year = date_parts(sy, ey)
		century = 19 if wd_year <= 1900 else 20

		filename = f"{am['en']} - {en_title} ({year_label}) - National Art Museum of Belarus.jpg"
		be_clean = strip_prefix(rec.name_be or rec.name_ru)
		ru_clean = strip_prefix(rec.name_ru or rec.name_be)

		dim_en = f'{rec.height:g} × {rec.length:g} cm' if (rec.height and rec.length) else ''
		dim_be = f'{rec.height:g} × {rec.length:g} см' if (rec.height and rec.length) else ''
		dim_part_en = f', {dim_en}' if dim_en else ''
		dim_part_be = f', {dim_be}' if dim_be else ''

		desc_en = f"{en_title} ({year_label}{dim_part_en}) by {am['en']}, in the collection of the National Art Museum of the Republic of Belarus."
		desc_be = f"{am['be']}. «{be_clean}» ({year_label}{dim_part_be}). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь."
		desc_ru = f"{am['ru']}. «{ru_clean}» ({year_label}{dim_part_be}). Из собрания Национального художественного музея Республики Беларусь."

		cats = tuple(dict.fromkeys([
			am['cat'],
			'Paintings in the National Arts Museum of the Republic of Belarus',
			museum_genre_category(century, genre_key),
			*extra_cats,
		]))

		wikitext = build_commons_wikitext(
			rec,
			decision,
			description_en=desc_en,
			description_be=desc_be,
			description_ru=desc_ru,
			author_wikitext=am['creator'],
			date_wikitext=date_wt,
			categories=cats,
			image_url=rec.image_urls[0],
			use_artwork_template=True,
			institution_template='{{Institution:National Art Museum of the Republic of Belarus}}',
		)

		summary = f'Upload public domain painting from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
		result = upload_to_commons(
			local_path=local_img,
			target_filename=filename,
			wikitext=wikitext,
			summary=summary,
		)
		if result['sha1'].lower() != sha1_hex.lower() or result['size'] != len(img_bytes):
			raise RuntimeError(f'Post-upload verification mismatch for {slug}: {result}')

		# Create Wikidata painting item
		mat_qids: list[str] = []
		for t in rec.technologies:
			if t in TECH_QIDS and TECH_QIDS[t] not in mat_qids:
				mat_qids.append(TECH_QIDS[t])
		for m in rec.materials:
			if m in MATERIAL_QIDS and MATERIAL_QIDS[m] not in mat_qids:
				mat_qids.append(MATERIAL_QIDS[m])

		wd_spec = {
			'labels': {'en': en_title, 'be': be_clean, 'ru': ru_clean},
			'descriptions': {
				'en': f"{year_label} painting by {am['en']}",
				'be': f"карціна {am['be_gen']} ({year_label})",
				'ru': f"картина {am['ru_gen']} ({year_label})",
			},
			'creator_qid': am['qid'],
			'collection_qid': 'Q2584571',
			'year': wd_year,
			'materials': mat_qids,
			'height_cm': rec.height or 0.0,
			'width_cm': rec.length or 0.0,
		}
		wd_qid = create_painting_wikidata_item(
			wd_site=wd_site,
			spec=wd_spec,
			commons_filename=filename,
			detail_url=rec.detail_url,
		)

		# Link Wikidata QID back into Commons Artwork template
		file_page = pywikibot.FilePage(commons_site, f'File:{filename}')
		updated_text = file_page.text.replace('|wikidata = \n', f'|wikidata = {wd_qid}\n')
		if updated_text != file_page.text:
			file_page.text = updated_text
			file_page.save(summary=f'Link Wikidata item {wd_qid}', minor=True)

		print(f'[{counter}/{total_items}] UPLOADED {result["title"]} -> {wd_qid}', flush=True)
		receipts.append({
			'slug': slug,
			'status': 'uploaded',
			'commons_title': result['title'],
			'commons_url': result['url'],
			'sha1': sha1_hex,
			'bytes': len(img_bytes),
			'license': decision.license_wikitext,
			'wikidata_qid': wd_qid,
			'source_url': rec.detail_url,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding='utf-8')
		time.sleep(0.8)

	# Part 2: 2 visually verified 19th-century historical non-painting artifacts
	for extra in EXTRA_NON_PAINTINGS:
		counter += 1
		slug = extra['slug']
		if slug in done_slugs:
			print(f'[{counter}/{total_items}] Already done: {slug}', flush=True)
			continue

		raw = json.loads(Path(extra['json_path']).read_text(encoding='utf-8'))
		rec = parse_exhibit_json(raw)
		local_img = Path(extra['img_path'])
		img_bytes = local_img.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()

		decision = evaluate_rights(rec, visual_2d_verified=True, current_year=2026)
		if not decision.eligible:
			raise RuntimeError(f'Legal check failed for {slug}: {decision.reason}')

		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{counter}/{total_items}] SKIP dup SHA-1 {slug}: {dups}', flush=True)
			receipts.append({'slug': slug, 'status': 'duplicate_sha1', 'existing': dups, 'sha1': sha1_hex})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding='utf-8')
			continue

		wikitext = build_commons_wikitext(
			rec,
			decision,
			description_en=extra['description_en'],
			description_be=extra['description_be'],
			description_ru=extra['description_ru'],
			author_wikitext='{{unknown|author}}',
			date_wikitext=extra['date_wikitext'],
			categories=extra['categories'],
			image_url=rec.image_urls[0],
			use_artwork_template=False,
		)
		summary = f'Upload public domain artifact from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
		result = upload_to_commons(
			local_path=local_img,
			target_filename=extra['filename'],
			wikitext=wikitext,
			summary=summary,
		)
		if result['sha1'].lower() != sha1_hex.lower() or result['size'] != len(img_bytes):
			raise RuntimeError(f'Post-upload verification mismatch for {slug}: {result}')

		print(f'[{counter}/{total_items}] UPLOADED {result["title"]}', flush=True)
		receipts.append({
			'slug': slug,
			'status': 'uploaded',
			'commons_title': result['title'],
			'commons_url': result['url'],
			'sha1': sha1_hex,
			'bytes': len(img_bytes),
			'license': decision.license_wikitext,
			'wikidata_qid': '',
			'source_url': rec.detail_url,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding='utf-8')
		time.sleep(0.8)


if __name__ == '__main__':
	main()
