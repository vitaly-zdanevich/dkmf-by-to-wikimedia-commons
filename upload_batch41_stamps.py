'''Upload Batch 41: 283 visually verified pre-1906 world postage stamps from Baranavichy Local Lore Museum.

Covers the complete remaining pre-1906 philatelic collection from dkmf.by across 42
historical countries and territories (1858-1905), including El Salvador (41), Argentina
(32), Colombia (26), Kingdom of Hungary (25), Austria-Hungary and Austrian Levant (22),
Principality & Kingdom of Serbia (17), Liberia (12, incl. 1884 triangle & 1903 registered),
Qing Empire China (11, incl. 1878 Large Dragon, 1885 Small Dragon, 1894 Dowager, 1897-1905
Coiling Dragons), Kingdom of Wurttemberg (10), Guatemala (9), Empire of Japan (9),
Grand Duchy of Finland (7), Nicaragua (6), Transvaal (6), Denmark (4), Norway (4),
Russian Empire & Russian Levant (4), Spanish Philippines (4), New South Wales (4),
New Zealand (3), Straits Settlements (3), Spain (3), Belgium (2), British Cyprus (2),
Cape of Good Hope (2), Egypt (2), Kingdom of Italy (1), Korean Empire (1), Orange Free
State (1), Orange River Colony (1), Uruguay (1), Newfoundland (1), North Borneo (1),
Malta (1), Bolivia (1), French Senegal (1), British South Africa Company Rhodesia (1),
Colony of Natal (1), and French Guiana (1).

Every stamp was visually verified as a flat 2D scan on 8 contact sheets (with #194,
Argentina 1862-1864 5 centavos, rotated 180 deg upright), verified >120 years old
(<= 1905, PD-scan|PD-old-assumed-expired), SHA-1 deduplicated, and checked against
canonical Wikimedia Commons categories.
'''

import hashlib
import json
import os
from pathlib import Path
import re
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


COUNTRY_MAP: dict[str, tuple[str, str]] = {
	'Республика Сальвадор': ('El Salvador', 'Stamps of El Salvador'),
	'Республика Аргентина': ('Argentina', 'Stamps of Argentina'),
	'Республика Колумбия': ('Colombia', 'Stamps of Colombia'),
	'Королевство Венгрия в составе Австро-Венгерской империи': ('Kingdom of Hungary', 'Stamps of Hungary'),
	'Австро-Венгерская империя': ('Austria-Hungary', 'Stamps of Austria'),
	'Королевство Сербия': ('Kingdom of Serbia', 'Stamps of Serbia'),
	'Княжество Сербия': ('Principality of Serbia', 'Stamps of Serbia'),
	'Республика Либерия': ('Liberia', 'Postage stamps of Liberia'),
	'Китайская империя (Империя Цин)': ('Qing China', 'Stamps of the Qing dynasty'),
	'Германская империя': ('Kingdom of Wurttemberg', 'Stamps of Württemberg'),
	'Республика Гватемала': ('Guatemala', 'Postage stamps of Guatemala'),
	'Япония': ('Empire of Japan', 'Stamps of Japan'),
	'Япония.': ('Empire of Japan', 'Stamps of Japan'),
	'Великое княжество Финляндское в составе Россйиской империи': ('Grand Duchy of Finland', 'Stamps of Finland'),
	'Республика Никарагуа': ('Nicaragua', 'Stamps of Nicaragua'),
	'Южно-Африканская Республика (Трансвааль)': ('Transvaal', 'Stamps of Transvaal'),
	'Филиппины (Испанская колония)': ('Spanish Philippines', 'Stamps of the Philippines'),
	'Королевство Дания': ('Denmark', 'Stamps of Denmark'),
	'Королевство Норвегия': ('Norway', 'Stamps of Norway'),
	'Российская Империя': ('Russian Empire', 'Stamps of the Russian Empire'),
	'Новая Зеландия (Британский доминион)': ('New Zealand', 'Postage stamps of New Zealand'),
	'Австралийские штаты (Британские владения)': ('New South Wales', 'Stamps of New South Wales'),
	'Австралийский Союз': ('New South Wales', 'Stamps of New South Wales'),
	'Стрейтс-Сетлементс (Британские владения)': ('Straits Settlements', 'Stamps of the Straits Settlements'),
	'Королевство Испания': ('Spain', 'Stamps of Spain'),
	'Королевство Бельгия': ('Belgium', 'Stamps of Belgium'),
	'Кипр (под протекторатом Великобритании)': ('British Cyprus', 'Stamps of Cyprus'),
	'Мыс Доброй Надежды (Британские владения)': ('Cape of Good Hope', 'Stamps of the Cape of Good Hope'),
	'Королевство Италия': ('Kingdom of Italy', 'Stamps of the Kingdom of Italy'),
	'Колония Оранжевой реки (Британские владения)': ('Orange River Colony', 'Stamps of the Orange Free State'),
	'Оранжевое Свободное Государство (Оранжевая Республика)': ('Orange Free State', 'Stamps of the Orange Free State'),
	'Республика Уругвай': ('Uruguay', 'Postage stamps of Uruguay'),
	'Ньюфаундленд (Британские владения)': ('Newfoundland', 'Stamps of Newfoundland'),
	'Северное Борнео (Британские владения)': ('North Borneo', 'Postage stamps of North Borneo'),
	'Мальта (Британские владения)': ('Malta', 'Stamps of Malta'),
	'Республика Боливия': ('Bolivia', 'Stamps of Bolivia'),
	'Сенегал (Французские владения)': ('French Senegal', 'Stamps of Senegal'),
	'Великобритания': ('British South Africa Company Rhodesia', 'Stamps of Rhodesia'),
	'Наталь (Британские владения)': ('Colony of Natal', 'Stamps of Natal'),
	'Гвиана (Французские владения)': ('French Guiana', 'Stamps of French Guiana'),
	'Корейская империя': ('Korean Empire', 'Stamps of the Korean Empire'),
	'Египет (в составе Османской империи)': ('Egypt', 'Stamps of Egypt'),
	'Египет (под оккупацией Великобритании)': ('Egypt', 'Stamps of Egypt'),
}

UNITS: list[tuple[str, str]] = [
	('сентаво', 'centavos'),
	('centavos', 'centavos'),
	('сентесимо', 'centesimos'),
	('сентимо', 'centimos'),
	('сантим', 'centimes'),
	('чентезимо', 'centesimi'),
	('цент', 'cents'),
	('пенни', 'penny'),
	('пенс', 'pence'),
	('шиллинг', 'shilling'),
	('филлер', 'filler'),
	('крейцер', 'kreuzer'),
	('форинт', 'forint'),
	('геллер', 'heller'),
	('крон', 'krone'),
	('пиастр', 'piastre'),
	('piaster', 'piastre'),
	('пара', 'para'),
	('para', 'para'),
	('пфенниг', 'pfennig'),
	('эре', 'ore'),
	('скиллинг', 'skilling'),
	('копе', 'kopeks'),
	('сен', 'sen'),
	('рин', 'rin'),
	('чон', 'poon'),
	('милльем', 'milliemes'),
	('песо', 'pesos'),
	('реал', 'real'),
	('кандарин', 'candarins'),
	('киндарин', 'candarins'),
	('марок', 'mark'),
	('марк', 'mark'),
	('динар', 'dinar'),
	('франк', 'franc'),
	('малижим', 'milesima'),
	('милес', 'milesima'),
]


def _parse_denomination(name: str) -> str:
	'''Extract an English denomination string from a Russian catalog stamp title.'''
	low = name.lower()
	unit_pat = '|'.join(u for u, _ in UNITS)
	m = re.search(rf'(\d+(?:[./]\d+)?)\s*(?:[а-яёa-z-]+\s+)?({unit_pat})[а-яёa-z]*', low)
	if not m:
		raise ValueError(f'Could not parse denomination from: {name!r}')
	val = m.group(1).replace('/', '-')
	matched_unit = m.group(2)
	for src, en in UNITS:
		if matched_unit.startswith(src):
			return f'{val} {en}'
	raise ValueError(f'Unmapped unit {matched_unit!r} in {name!r}')


def _date_label_and_wikitext(raw: dict[str, Any]) -> tuple[str, str, int]:
	'''Return (filename date label, Commons date wikitext, latest year) from dkmf.by JSON.'''
	times = raw.get('CreatingTimes') or []
	starts = [int(t['StartYear']) for t in times if isinstance(t, dict) and t.get('StartYear')]
	ends = [int(t['EndYear']) for t in times if isinstance(t, dict) and t.get('EndYear')]
	if not starts and not ends:
		raise ValueError(f'Missing CreatingTimes for {raw.get("Id")}')
	y1 = min(starts or ends)
	y2 = max(ends or starts)
	if y1 == y2:
		return str(y1), str(y1), y2
	return f'{y1}-{y2}', f'{{{{other date|between|{y1}|{y2}}}}}', y2


def build_specs(base_dir: Path, rot_dir: Path) -> list[dict[str, Any]]:
	'''Build deterministic, collision-free upload specs for all 283 verified pre-1906 stamps.'''
	json_files = sorted(base_dir.glob('*.json'))
	if len(json_files) != 283:
		raise RuntimeError(f'Expected 283 verified stamp JSON files in {base_dir}, found {len(json_files)}')

	base_counts: dict[str, int] = {}
	prelim: list[dict[str, Any]] = []
	for jf in json_files:
		key = jf.stem
		raw = json.loads(jf.read_text(encoding='utf-8'))
		country_ru = (raw.get('Country') or '').strip()
		if country_ru not in COUNTRY_MAP:
			raise RuntimeError(f'Unmapped country {country_ru!r} in {key}')
		country_en, country_cat = COUNTRY_MAP[country_ru]
		name_ru = (raw.get('Name') or '').strip()
		name_be = (raw.get('NameBe') or name_ru).strip()
		denom = _parse_denomination(name_ru)
		if country_en == 'Grand Duchy of Finland' and denom.endswith(' penny'):
			denom = denom[:-6] + ' pennia'
		date_lbl, date_wt, end_year = _date_label_and_wikitext(raw)
		if end_year > 1905:
			raise RuntimeError(f'Non-pre-1906 stamp in Batch 41: {key} ({end_year})')

		# Preserve distinctive stamp type qualifier if present in title
		low = name_ru.lower()
		kind = 'postage stamp'
		if 'доплатн' in low:
			kind = 'postage due stamp'
		elif 'заказн' in low:
			kind = 'registered postage stamp'
		elif 'газетн' in low:
			kind = 'newspaper stamp'
		elif 'служебн' in low:
			kind = 'official postage stamp'
		elif 'телеграф' in low:
			kind = 'telegraph stamp'
		elif 'надпечатк' in low:
			kind = 'overprinted postage stamp'

		base_name = f'{country_en} {kind} {denom} ({date_lbl}) - Baranavichy Museum'
		base_counts[base_name] = base_counts.get(base_name, 0) + 1
		prelim.append({
			'key': key,
			'raw': raw,
			'country_en': country_en,
			'country_cat': country_cat,
			'name_ru': name_ru,
			'name_be': name_be,
			'denom': denom,
			'kind': kind,
			'date_lbl': date_lbl,
			'date_wt': date_wt,
			'end_year': end_year,
			'base_name': base_name,
			'rotated': (rot_dir / f'{key}.jpg').exists(),
		})

	used_idx: dict[str, int] = {}
	specs: list[dict[str, Any]] = []
	for p in prelim:
		bn = p['base_name']
		if base_counts[bn] > 1:
			n = used_idx.get(bn, 0) + 1
			used_idx[bn] = n
			fname = f'{bn} ({n}).jpg'
		else:
			fname = f'{bn}.jpg'

		era_cat = '19th-century stamps' if p['end_year'] <= 1900 else '1900s stamps'
		rot_note = ' Rotated upright from the museum catalog scan.' if p['rotated'] else ''
		specs.append({
			'key': p['key'],
			'raw': p['raw'],
			'filename': fname,
			'date_wikitext': p['date_wt'],
			'description_en': f'Historical {p["country_en"]} {p["kind"]} of {p["denom"]} ({p["date_lbl"]}). Collection of the Baranavichy Local Lore Museum.{rot_note}',
			'description_be': f'{p["name_be"]} ({p["date_lbl"]}). Зборы Баранавіцкага краязнаўчага музея.',
			'description_ru': f'{p["name_ru"]} ({p["date_lbl"]}). Из собрания Барановичского краеведческого музея.',
			'categories': (p['country_cat'], era_cat),
			'local_img': (rot_dir / f'{p["key"]}.jpg') if p['rotated'] else (base_dir / f'{p["key"]}.jpg'),
		})
	return specs


def main() -> None:
	'''Dry-run verify or upload Batch 41 (283 pre-1906 world postage stamps).'''
	dry_run = '--dry-run' in sys.argv
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		commons_site.login()

	base_dir = Path('downloads/batch41_stamps_le1905')
	rot_dir = Path('downloads/batch41_stamps_rotated')
	specs = build_specs(base_dir, rot_dir)

	all_cats = sorted({f'Category:{c}' for s in specs for c in s['categories']})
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
		raise RuntimeError(f'Invalid categories in Batch 41: {bad_cats}')

	receipts_path = Path('batch41_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists() and not dry_run:
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_keys = {r.get('key') for r in receipts if r.get('status') in ('uploaded', 'duplicate_sha1')}

	seen_filenames: set[str] = set()
	total = len(specs)
	for idx, spec in enumerate(specs, start=1):
		key = spec['key']
		fname = spec['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate filename in Batch 41: {fname}')
		seen_filenames.add(fname)

		if not dry_run and key in done_keys:
			print(f'[{idx}/{total}] Already done: {key}', flush=True)
			continue

		rec = parse_exhibit_json(spec['raw'])
		local_img: Path = spec['local_img']
		img_bytes = local_img.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()

		decision = evaluate_rights(
			rec,
			visual_2d_verified=True,
			allow_anonymous_override=True,
			current_year=2026,
		)
		if not decision.eligible:
			raise RuntimeError(f'Legal check failed for {key}: {decision.reason}')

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

		if dry_run:
			if idx <= 15 or idx > total - 10:
				tag = decision.license_wikitext.replace('\n', ' + ')
				print(f'[{idx}/{total}] DRY-RUN OK: {fname} | {tag}', flush=True)
			continue

		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{idx}/{total}] SKIP dup SHA-1 {key}: {dups}', flush=True)
			receipts.append({'slug': rec.url_slug, 'key': key, 'status': 'duplicate_sha1', 'existing': dups, 'sha1': sha1_hex})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			continue

		summary = f'Upload public domain pre-1906 historical postage stamp scan from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
		result = upload_to_commons(
			local_path=local_img,
			target_filename=fname,
			wikitext=wikitext,
			summary=summary,
		)
		if result['sha1'].lower() != sha1_hex.lower() or result['size'] != len(img_bytes):
			raise RuntimeError(f'Post-upload verification mismatch for {key}: {result}')

		receipts.append({
			'slug': rec.url_slug,
			'key': key,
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
		print(f'BATCH 41 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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

	print(f'BATCH 41 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)
	if bad or redlinks:
		raise SystemExit(1)


if __name__ == '__main__':
	main()
