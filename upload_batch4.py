'''Upload curated, visually & legally verified Batch 4 (14 National Art Museum paintings).

All 14 paintings were visually verified on contact sheets nkhm_b3_01..05,
checked against pre-existing Commons NAM Belarus categories and multilingual
Commons searches to avoid visual duplicates, and pass conservative dual
Belarus + US public-domain checks.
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
from upload_batch2 import MATERIAL_QIDS, TECH_QIDS, date_parts


AUTHOR_META: dict[str, dict[str, Any]] = {
	'Макоўскі Ўладзімір Ягоравіч': {
		'en': 'Vladimir Makovsky',
		'be': 'Уладзімір Макоўскі',
		'ru': 'Владимир Маковский',
		'be_gen': 'Уладзіміра Макоўскага',
		'ru_gen': 'Владимира Маковского',
		'qid': 'Q740592',
		'death': 1920,
		'creator': '{{Creator:Vladimir Makovsky}}',
		'cat': 'Paintings by Vladimir Makovsky',
	},
	'Архипов А.Е. Абрам Ефимович': {
		'en': 'Abram Arkhipov',
		'be': 'Абрам Архіпаў',
		'ru': 'Абрам Архипов',
		'be_gen': 'Абрама Архіпава',
		'ru_gen': 'Абрама Архипова',
		'qid': 'Q80588',
		'death': 1930,
		'creator': '{{Creator:Abram Arkhipov}}',
		'cat': 'Paintings by Abram Arkhipov',
	},
	'Машков И.И. Илья Иванович': {
		'en': 'Ilya Mashkov',
		'be': 'Ілья Машкоў',
		'ru': 'Илья Машков',
		'be_gen': 'Ільі Машкова',
		'ru_gen': 'Ильи Машкова',
		'qid': 'Q2704611',
		'death': 1944,
		'creator': '{{Creator:Ilya Mashkov}}',
		'cat': 'Paintings by Ilya Mashkov',
	},
	'Вишняков И.Я. Иван Яковлевич': {
		'en': 'Ivan Vishnyakov',
		'be': 'Іван Вішнякоў',
		'ru': 'Иван Вишняков',
		'be_gen': 'Івана Вішнякова',
		'ru_gen': 'Ивана Вишнякова',
		'qid': 'Q4112790',
		'death': 1761,
		'creator': '{{Creator:Ivan Yakovlevich Vishnyakov}}',
		'cat': 'Ivan Yakovlevich Vishnyakov',
	},
	'Малявин Ф.А. Филипп Андреевич': {
		'en': 'Filipp Malyavin',
		'be': 'Філіп Малявін',
		'ru': 'Филипп Малявин',
		'be_gen': 'Філіпа Малявіна',
		'ru_gen': 'Филиппа Малявина',
		'qid': 'Q1362444',
		'death': 1940,
		'creator': '{{Creator:Filipp Malyavin}}',
		'cat': 'Filipp Malyavin',
	},
	'Бухгольц Ф.Ф. Фёдор Фёдорович': {
		'en': 'Fyodor Buchholz',
		'be': 'Фёдар Бухгольц',
		'ru': 'Фёдор Бухгольц',
		'be_gen': 'Фёдара Бухгольца',
		'ru_gen': 'Фёдора Бухгольца',
		'qid': 'Q2774553',
		'death': 1942,
		'creator': '{{Creator:Fyodor Buchholz}}',
		'cat': 'Fyodor Buchholz',
	},
	'Айвазоўскі Іван Канстанцінавіч': {
		'en': 'Ivan Aivazovsky',
		'be': 'Іван Айвазоўскі',
		'ru': 'Иван Айвазовский',
		'be_gen': 'Івана Айвазоўскага',
		'ru_gen': 'Ивана Айвазовского',
		'qid': 'Q181568',
		'death': 1900,
		'creator': '{{Creator:Ivan Aivazovsky}}',
		'cat': 'Paintings by Ivan Aivazovsky',
	},
	'Крамской Іван Мікалаевіч': {
		'en': 'Ivan Kramskoi',
		'be': 'Іван Крамской',
		'ru': 'Иван Крамской',
		'be_gen': 'Івана Крамскога',
		'ru_gen': 'Ивана Крамского',
		'qid': 'Q207758',
		'death': 1887,
		'creator': '{{Creator:Ivan Kramskoi}}',
		'cat': 'Paintings by Ivan Kramskoy',
	},
	'Репин И.Е. Илья Ефимович': {
		'en': 'Ilya Repin',
		'be': 'Ілья Рэпін',
		'ru': 'Илья Репин',
		'be_gen': 'Ільі Рэпіна',
		'ru_gen': 'Ильи Репина',
		'qid': 'Q172911',
		'death': 1930,
		'creator': '{{Creator:Ilya Repin}}',
		'cat': 'Paintings by Ilya Yefimovich Repin',
	},
	'Серов В.А. Валентин Александрович': {
		'en': 'Valentin Serov',
		'be': 'Валянцін Сяроў',
		'ru': 'Валентин Серов',
		'be_gen': 'Валянціна Сярова',
		'ru_gen': 'Валентина Серова',
		'qid': 'Q217128',
		'death': 1911,
		'creator': '{{Creator:Valentin Serov}}',
		'cat': 'Paintings by Valentin Serov',
	},
	'Левітан Ісак Ільіч': {
		'en': 'Isaac Levitan',
		'be': 'Ісак Левітан',
		'ru': 'Исаак Левитан',
		'be_gen': 'Ісака Левітана',
		'ru_gen': 'Исаака Левитана',
		'qid': 'Q211356',
		'death': 1900,
		'creator': '{{Creator:Isaac Levitan}}',
		'cat': 'Still-life paintings by Isaac Levitan',
	},
}

# (slug, en_title, museum_subcat, extra_cats)
PAINTING_SPECS: list[tuple[str, str, str, tuple[str, ...]]] = [
	(
		'zhivopis-babi',
		'Peasant Women',
		'19th-century paintings in the National Arts Museum of the Republic of Belarus',
		(),
	),
	(
		'zhivopis-krestjanin-2',
		'Peasant',
		'19th-century portrait paintings in the National Arts Museum of the Republic of Belarus',
		(),
	),
	(
		'zhivopis-pejizazh-s-prudom',
		'Landscape with a Pond',
		'20th-century landscape paintings in the National Arts Museum of the Republic of Belarus',
		(),
	),
	(
		'zhivopis-portret-ivana-nikolaevicha-kocareva',
		'Portrait of Ivan Nikolaevich Kotsarev',
		'18th-century portrait paintings in the National Arts Museum of the Republic of Belarus',
		(),
	),
	(
		'zhivopis-devushka',
		'Girl',
		'19th-century portrait paintings in the National Arts Museum of the Republic of Belarus',
		(),
	),
	(
		'zhivopis-bezrabotica-gore',
		'Unemployment. Grief',
		'20th-century paintings in the National Arts Museum of the Republic of Belarus',
		(),
	),
	(
		'zhivopis-marina',
		'Marine',
		'19th-century landscape paintings in the National Arts Museum of the Republic of Belarus',
		('19th-century marine paintings',),
	),
	(
		'zhivopis-burja-2',
		'Storm',
		'19th-century landscape paintings in the National Arts Museum of the Republic of Belarus',
		('19th-century marine paintings',),
	),
	(
		'zhivopis-portret-agronoma-vjunnikova',
		'Portrait of Agronomist Vyunnikov',
		'19th-century portrait paintings in the National Arts Museum of the Republic of Belarus',
		(),
	),
	(
		'zhivopis-portret-aleksandra-alekseevicha-zcherbatova',
		'Portrait of Alexander Alexeevich Shcherbatov',
		'19th-century portrait paintings in the National Arts Museum of the Republic of Belarus',
		(),
	),
	(
		'zhivopis-portret-ili-ilicha-rostovceva',
		'Portrait of Ilya Ilyich Rostovtsev',
		'19th-century portrait paintings in the National Arts Museum of the Republic of Belarus',
		(),
	),
	(
		'zhivopis-portret-marii-fedorovni-andreevoji',
		'Portrait of Maria Fyodorovna Andreyeva',
		'20th-century portrait paintings in the National Arts Museum of the Republic of Belarus',
		('Portrait paintings by Ilya Repin',),
	),
	(
		'zhivopis-krimskiji-dvorik',
		'Crimean Courtyard',
		'19th-century landscape paintings in the National Arts Museum of the Republic of Belarus',
		(),
	),
	(
		'zhivopis-natjurmort-s-mednim-kuvshinom',
		'Still Life with a Copper Pitcher',
		'Still-life paintings in the National Arts Museum of the Republic of Belarus',
		(),
	),
]


def clean_title(title: str) -> str:
	'''Remove leading catalog prefixes and surrounding guillemets from a title.'''
	s = title.strip()
	for pref in ('Жывапіс. ', 'Живопись. ', 'Жывапіс ', 'Живопись '):
		if s.startswith(pref):
			s = s[len(pref):].strip()
	if s.startswith('«') and s.endswith('»') and s.count('«') == 1:
		s = s[1:-1].strip()
	return s


def main() -> None:
	'''Execute Batch 4 uploads, create Wikidata items, link QIDs, and audit Commons.'''
	os.environ['PYWIKIBOT_DIR'] = DEFAULT_PYWIKIBOT_DIR
	import pywikibot

	pywikibot.config.put_throttle = 2.5
	pywikibot.config.usernames['wikidata']['wikidata'] = 'Vitaly Zdanevich'
	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()
	wd_site = pywikibot.Site('wikidata', 'wikidata')
	wd_site.login()

	raw_all = json.loads(Path('downloads/nkhm_zhivopis_raw.json').read_text(encoding='utf-8'))
	raw_by_slug = {item['Url']: item for item in raw_all if item.get('Url')}

	receipts_path = Path('batch4_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists():
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_slugs = {r['slug'] for r in receipts if r.get('status') in ('uploaded', 'duplicate_sha1')}

	total_items = len(PAINTING_SPECS)
	for counter, (slug, en_title, museum_subcat, extra_cats) in enumerate(PAINTING_SPECS, start=1):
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
			expected_title = f'File:{am["en"]} - {en_title} ({date_parts(rec.creating_times[0].start_year, rec.creating_times[0].end_year or rec.creating_times[0].start_year)[0]}) - National Art Museum of Belarus.jpg'
			if expected_title in dups:
				fp = pywikibot.FilePage(commons_site, expected_title)
				qid_match = [ln.split('=')[1].strip() for ln in fp.text.splitlines() if ln.strip().startswith('|wikidata =')]
				wd_qid = qid_match[0] if qid_match else ''
				receipts.append({
					'slug': slug,
					'status': 'uploaded',
					'commons_title': expected_title,
					'commons_url': fp.full_url(),
					'sha1': sha1_hex,
					'bytes': len(img_bytes),
					'wikidata_qid': wd_qid,
					'license': decision.license_wikitext,
					'source_url': rec.detail_url,
				})
				receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding='utf-8')
				print(f'[{counter}/{total_items}] RECOVERED {expected_title} | WD={wd_qid}', flush=True)
				continue
			print(f'[{counter}/{total_items}] SKIP dup SHA-1 {slug}: {dups}', flush=True)
			receipts.append({'slug': slug, 'status': 'duplicate_sha1', 'existing': dups, 'sha1': sha1_hex})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding='utf-8')
			continue

		sy = rec.creating_times[0].start_year
		ey = rec.creating_times[0].end_year or sy
		year_label, date_wt, wd_year = date_parts(sy, ey)

		filename = f"{am['en']} - {en_title} ({year_label}) - National Art Museum of Belarus.jpg"
		be_clean = clean_title(rec.name_be or rec.name_ru)
		ru_clean = clean_title(rec.name_ru or rec.name_be)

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
			museum_subcat,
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

		file_page = pywikibot.FilePage(commons_site, f'File:{filename}')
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
			'wikidata_qid': wd_qid,
			'license': decision.license_wikitext,
			'source_url': rec.detail_url,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding='utf-8')
		print(f'[{counter}/{total_items}] UPLOADED {result["title"]} | WD={wd_qid}', flush=True)
		time.sleep(1.0)

	# Post-upload audit inside the same authenticated session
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

	print(f'BATCH 4 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
