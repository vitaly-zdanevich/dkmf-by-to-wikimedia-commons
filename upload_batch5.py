'''Upload final curated Batch 5 (7 remaining National Art Museum paintings).

Completes the full visual, legal, and Commons-dedup audit of all 190 pre-1931
paintings in the National Art Museum of the Republic of Belarus catalog on dkmf.by.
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
from upload_batch4 import clean_title


AUTHOR_META: dict[str, dict[str, Any]] = {
	"Сіліванавіч Нікадзім Юр'евіч": {
		'en': 'Nikodim Silivanovich',
		'be': 'Нікадзім Сіліванавіч',
		'ru': 'Никодим Силиванович',
		'be_gen': 'Нікадзіма Сіліванавіча',
		'ru_gen': 'Никодима Силивановича',
		'qid': 'Q2340822',
		'death': 1919,
		'creator': '{{Creator:Nikodim Silivanovich}}',
		'cat': 'Nikodim Silivanovich',
	},
	'Альпяровіч Леў Абрамавіч': {
		'en': 'Lev Alperovich',
		'be': 'Леў Альпяровіч',
		'ru': 'Лев Альперович',
		'be_gen': 'Льва Альпяровіча',
		'ru_gen': 'Льва Альперовича',
		'qid': 'Q13031254',
		'death': 1913,
		'creator': '{{Creator:Lev Alperovich}}',
		'cat': 'Paintings by Lev Alperovich',
	},
	'Мацвееў Фёдар Міхайлавіч': {
		'en': 'Fyodor Matveyev',
		'be': 'Фёдар Мацвееў',
		'ru': 'Фёдор Матвеев',
		'be_gen': 'Фёдара Мацвеева',
		'ru_gen': 'Фёдора Матвеева',
		'qid': 'Q4284560',
		'death': 1826,
		'creator': '{{Creator:Fedor Matveev}}',
		'cat': 'Fedor Matveev',
	},
}

# (slug, en_title, museum_subcat, extra_cats)
PAINTING_SPECS: list[tuple[str, str, str, tuple[str, ...]]] = [
	(
		'zhivopis-soldat-s-malchikom',
		'Soldier with a Boy',
		'19th-century paintings in the National Arts Museum of the Republic of Belarus',
		(),
	),
	(
		'zhivopis-sidjazchiji-muzhchina',
		'Seated Man',
		'20th-century portrait paintings in the National Arts Museum of the Republic of Belarus',
		(),
	),
	(
		'zhivopis-na-skamejike-2',
		'On the Bench',
		'20th-century paintings in the National Arts Museum of the Republic of Belarus',
		(),
	),
	(
		'zhivopis-prachka',
		'Laundress',
		'20th-century paintings in the National Arts Museum of the Republic of Belarus',
		(),
	),
	(
		'zhivopis-italjanskiji-pejizazh-2',
		'Italian Landscape',
		'18th-century paintings in the National Arts Museum of the Republic of Belarus',
		(),
	),
	(
		'zhivopis-italjanskiji-pejizazh',
		'Italian Landscape',
		'19th-century landscape paintings in the National Arts Museum of the Republic of Belarus',
		(),
	),
	(
		'zhivopis-portret-anni-fedorovni-lanskoji',
		'Portrait of Anna Fyodorovna Lanskaya',
		'18th-century portrait paintings in the National Arts Museum of the Republic of Belarus',
		('18th-century portraits of women',),
	),
]


def main() -> None:
	'''Upload Batch 5 paintings, create Wikidata items, link QIDs, and audit Commons.'''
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

	receipts_path = Path('batch5_receipts.json')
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
		local_img = Path('downloads/nkhm') / f'{slug}.jpg'
		img_bytes = local_img.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()

		sy = rec.creating_times[0].start_year
		ey = rec.creating_times[0].end_year or sy
		year_label, date_wt, wd_year = date_parts(sy, ey)
		be_clean = clean_title(rec.name_be or rec.name_ru)
		ru_clean = clean_title(rec.name_ru or rec.name_be)
		dim_en = f'{rec.height:g} × {rec.length:g} cm' if (rec.height and rec.length) else ''
		dim_be = f'{rec.height:g} × {rec.length:g} см' if (rec.height and rec.length) else ''
		dim_part_en = f', {dim_en}' if dim_en else ''
		dim_part_be = f', {dim_be}' if dim_be else ''

		if rec.authors:
			auth_key = rec.authors[0]
			am = AUTHOR_META[auth_key]
			decision = evaluate_rights(
				rec,
				visual_2d_verified=True,
				author_death_years={auth_key: am['death']},
				current_year=2026,
			)
			filename = f"{am['en']} - {en_title} ({year_label}) - National Art Museum of Belarus.jpg"
			author_wt = am['creator']
			desc_en = f"{en_title} ({year_label}{dim_part_en}) by {am['en']}, in the collection of the National Art Museum of the Republic of Belarus."
			desc_be = f"{am['be']}. «{be_clean}» ({year_label}{dim_part_be}). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь."
			desc_ru = f"{am['ru']}. «{ru_clean}» ({year_label}{dim_part_be}). Из собрания Национального художественного музея Республики Беларусь."
			cats = tuple(dict.fromkeys([
				am['cat'],
				'Paintings in the National Arts Museum of the Republic of Belarus',
				museum_subcat,
				*extra_cats,
			]))
			creator_qid = am['qid']
			wd_desc = {
				'en': f"{year_label} painting by {am['en']}",
				'be': f"карціна {am['be_gen']} ({year_label})",
				'ru': f"картина {am['ru_gen']} ({year_label})",
			}
		else:
			decision = evaluate_rights(
				rec,
				visual_2d_verified=True,
				current_year=2026,
			)
			filename = f'{en_title} ({year_label}) - National Art Museum of Belarus.jpg'
			author_wt = '{{unknown|author}}'
			desc_en = f'{en_title} ({year_label}{dim_part_en}), unknown artist, in the collection of the National Art Museum of the Republic of Belarus.'
			desc_be = f'Невядомы мастак. «{be_clean}» ({year_label}{dim_part_be}). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.'
			desc_ru = f'Неизвестный художник. «{ru_clean}» ({year_label}{dim_part_be}). Из собрания Национального художественного музея Республики Беларусь.'
			cats = tuple(dict.fromkeys([
				'Paintings in the National Arts Museum of the Republic of Belarus',
				museum_subcat,
				*extra_cats,
			]))
			creator_qid = 'Q4233718'
			wd_desc = {
				'en': f'{year_label} painting by an unknown artist',
				'be': f'карціна невядомага мастака ({year_label})',
				'ru': f'картина неизвестного художника ({year_label})',
			}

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
			description_en=desc_en,
			description_be=desc_be,
			description_ru=desc_ru,
			author_wikitext=author_wt,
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
			'descriptions': wd_desc,
			'creator_qid': creator_qid,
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

	print(f'BATCH 5 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
