'''Upload Batch 43: 93 visually verified 1906-1930 public-domain world postage stamps and 4 pre-1931 Horki and Mikhas Lynkou postcards (97 items).

Combines:
- 93 visually verified 1906-1930 flat 2D postage stamps from Baranavichy Local Lore
  Museum strictly filtered to countries whose 1906-1930 stamps are in the public domain
  in both their source country and the United States (Commons:Stamps):
  - Argentina (26, 1910-1930, PD-AR-Anonymous + PD-US-expired)
  - Russian Empire (22, 1908-1917, incl. 1913 Romanov Tercentenary & 1917 imperforate
    currency stamp, PD-RU-exempt|type=stamps + PD-US-expired)
  - Republic of Finland (16, 1917-1920 Saarinen Lion issue, PD-FinlandGov + PD-US-expired)
  - Republic of China (13, 1912-1930) and Qing China (4, 1909, incl. Xuantong Temple
    of Heaven, PD-China + PD-US-expired)
  - Dominion of New Zealand (5, 1909-1915, <= 1925 Crown 100-year PD, PD-New Zealand + PD-US-expired)
  - Republic of Colombia (4, 1917-1926, PD-Colombia + PD-US-expired)
  - US Philippines (3, 1906, PD-PhilippinesGov + PD-US-expired)
- 4 pre-1931 published Belarusian postcards: 3 high-resolution (1100px) 1910-1913 views
  of Horki (Taksatsiya building, Orshanskaya Street, Zarechye) and a 1929 photo postcard
  of Belarusian writer Mikhas Lynkou

Every item was visually verified on contact sheets, SHA-1 deduplicated, and checked
against canonical Wikimedia Commons categories.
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


# Country -> (English name, Commons category, official_exempt_tag, official_exempt_type)
STAMP_COUNTRIES: dict[str, tuple[str, str, str, str]] = {
	'Российская Империя': ('Russian Empire', 'Stamps of the Russian Empire', 'PD-RU-exempt', 'stamps'),
	'Финляндия': ('Finland', 'Stamps of Finland', 'PD-FinlandGov', ''),
	'Республика Аргентина': ('Argentina', 'Stamps of Argentina', 'PD-AR-Anonymous', ''),
	'Китайская империя (Империя Цин)': ('Qing China', 'Stamps of the Qing dynasty', 'PD-China', ''),
	'Китайская Республика (1912-1949 гг.)': ('Republic of China', 'Stamps of China', 'PD-China', ''),
	'Республика Колумбия': ('Colombia', 'Stamps of Colombia', 'PD-Colombia', ''),
	'Филиппины (владения США)': ('US Philippines', 'Stamps of the Philippines', 'PD-PhilippinesGov', ''),
	'Новая Зеландия (Британский доминион)': ('New Zealand', 'Postage stamps of New Zealand', 'PD-New Zealand', ''),
}

UNITS: list[tuple[str, str]] = [
	('сентаво', 'centavos'),
	('цент', 'cents'),
	('пенни', 'penny'),
	('пенс', 'pence'),
	('копе', 'kopeks'),
	('песо', 'pesos'),
	('марок', 'markkaa'),
	('марк', 'markkaa'),
]

EXTRA_POSTCARDS: list[dict[str, Any]] = [
	{
		'slug': 'otkritka-pochtovaja-gorki-zareche',
		'filename': 'Horki Zarechye panoramic view postcard (1910) - Horki Museum.jpg',
		'date_wikitext': '1910',
		'description_en': 'High-resolution pre-World War I printed postcard depicting a panoramic view of the Zarechye quarter in Horki ("Горки. Зарѣчье", 1910). Collection of the Horki District Historical and Ethnographic Museum.',
		'description_be': 'Паштовая картка «Горкі. Зарэчча» (1910). Зборы Горацкага раённага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Почтовая открытка «Горки. Заречье» (1910). Из собрания Горецкого районного историко-этнографического музея.',
		'categories': ('Horki', 'Postcards of Belarus'),
		'anon_country': 'BY',
	},
	{
		'slug': 'otkritka-pochtovaja-gorki-taksacija',
		'filename': 'Horki Taksatsiya building postcard (1911) - Horki Museum.jpg',
		'date_wikitext': '1911',
		'description_en': 'High-resolution pre-World War I printed postcard depicting the historic Taksatsiya building in Horki ("Горки. Таксація", 1911). Collection of the Horki District Historical and Ethnographic Museum.',
		'description_be': 'Паштовая картка «Горкі. Таксацыя» (1911). Зборы Горацкага раённага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Почтовая открытка «Горки. Таксация» (1911). Из собрания Горецкого районного историко-этнографического музея.',
		'categories': ('Horki', 'Postcards of Belarus'),
		'anon_country': 'BY',
	},
	{
		'slug': 'otkritka-pochtovaja-privet-iz-gorok',
		'filename': 'Horki Orshanskaya Street Privet iz Gorok postcard (1913) - Horki Museum.jpg',
		'date_wikitext': '1913',
		'description_en': 'High-resolution pre-World War I printed postcard titled "Привѣтъ изъ Горокъ. Оршанская ул." showing brick shops, merchant signs (L. Sh. Katok), and horse-drawn carts on Orshanskaya Street in Horki (1913). Collection of the Horki District Historical and Ethnographic Museum.',
		'description_be': 'Паштовая картка «Прывітанне з Горак. Аршанская вуліца» (1913). Зборы Горацкага раённага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Почтовая открытка «Привет из Горок. Оршанская ул.» (1913). Из собрания Горецкого районного историко-этнографического музея.',
		'categories': ('Horki', 'Postcards of Belarus'),
		'anon_country': 'BY',
	},
	{
		'slug': 'fotapashtoka-linko-mhas',
		'filename': 'Mikhas Lynkou portrait photo postcard (1929) - Maksim Bahdanovich Museum.jpg',
		'date_wikitext': '1929',
		'description_en': '1929 published portrait photo postcard of Belarusian writer and public figure Mikhas Lynkou (1899-1975). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Фотапаштоўка з партрэтам беларускага пісьменніка Міхася Лынькова (1929). Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Фотооткрытка с портретом белорусского писателя Михася Лынькова (1929). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Michaś Lyńkoŭ', 'Postcards of Belarus'),
		'anon_country': 'BY',
	},
]


def _parse_denomination(name: str, country_en: str) -> str:
	'''Extract an English denomination string from a Russian catalog stamp title.'''
	low = name.lower()
	unit_pat = '|'.join(u for u, _ in UNITS)
	m = re.search(rf'(\d+(?:\s+\d+/\d+|[./]\d+)?)\s*(?:[а-яёa-z-]+\s+)?({unit_pat})[а-яёa-z]*', low)
	if not m:
		raise ValueError(f'Could not parse denomination from: {name!r}')
	val = re.sub(r'\s+', '-', m.group(1).strip()).replace('/', '-')
	matched_unit = m.group(2)
	for src, en in UNITS:
		if matched_unit.startswith(src):
			if country_en == 'Finland' and en == 'penny':
				return f'{val} pennia'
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


def build_specs(stamps_dir: Path, extra_dir: Path) -> list[dict[str, Any]]:
	'''Build deterministic, collision-free upload specs for 93 stamps and 4 postcards.'''
	json_files = sorted(stamps_dir.glob('*.json'))
	if len(json_files) != 93:
		raise RuntimeError(f'Expected 93 verified stamp JSON files in {stamps_dir}, found {len(json_files)}')

	base_counts: dict[str, int] = {}
	prelim: list[dict[str, Any]] = []
	for jf in json_files:
		key = jf.stem
		raw = json.loads(jf.read_text(encoding='utf-8'))
		country_ru = (raw.get('Country') or '').strip()
		if country_ru not in STAMP_COUNTRIES:
			raise RuntimeError(f'Unmapped stamp country {country_ru!r} in {key}')
		country_en, country_cat, ex_tag, ex_type = STAMP_COUNTRIES[country_ru]
		name_ru = (raw.get('Name') or '').strip()
		name_be = (raw.get('NameBe') or name_ru).strip()
		denom = _parse_denomination(name_ru, country_en)
		date_lbl, date_wt, end_year = _date_label_and_wikitext(raw)
		if end_year > 1930:
			raise RuntimeError(f'Post-1930 stamp in Batch 43: {key} ({end_year})')
		if country_en == 'New Zealand' and end_year > 1925:
			raise RuntimeError(f'Post-1925 New Zealand stamp in Batch 43: {key} ({end_year})')

		low = name_ru.lower()
		kind = 'postage stamp'
		if 'суррогат' in low:
			kind = 'currency postage stamp'
		elif 'надпечатк' in low:
			kind = 'overprinted postage stamp'
		elif 'юбилейн' in low:
			kind = 'commemorative postage stamp'

		base_name = f'{country_en} {kind} {denom} ({date_lbl}) - Baranavichy Museum'
		base_counts[base_name] = base_counts.get(base_name, 0) + 1
		prelim.append({
			'key': key,
			'raw': raw,
			'country_en': country_en,
			'country_cat': country_cat,
			'ex_tag': ex_tag,
			'ex_type': ex_type,
			'name_ru': name_ru,
			'name_be': name_be,
			'denom': denom,
			'kind': kind,
			'date_lbl': date_lbl,
			'date_wt': date_wt,
			'end_year': end_year,
			'base_name': base_name,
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

		dec_year = (p['end_year'] // 10) * 10
		era_cat = f'{dec_year}s stamps'
		specs.append({
			'key': p['key'],
			'raw': p['raw'],
			'filename': fname,
			'date_wikitext': p['date_wt'],
			'description_en': f'Historical {p["country_en"]} {p["kind"]} of {p["denom"]} ({p["date_lbl"]}). Collection of the Baranavichy Local Lore Museum.',
			'description_be': f'{p["name_be"]} ({p["date_lbl"]}). Зборы Баранавіцкага краязнаўчага музея.',
			'description_ru': f'{p["name_ru"]} ({p["date_lbl"]}). Из собрания Барановичского краеведческого музея.',
			'categories': (p['country_cat'], era_cat),
			'exempt_tag': p['ex_tag'],
			'exempt_type': p['ex_type'],
			'anon_country': '',
			'local_img': stamps_dir / f'{p["key"]}.jpg',
		})

	for pc in EXTRA_POSTCARDS:
		slug = pc['slug']
		raw = json.loads((extra_dir / f'{slug}.json').read_text(encoding='utf-8'))
		specs.append({
			'key': slug,
			'raw': raw,
			'filename': pc['filename'],
			'date_wikitext': pc['date_wikitext'],
			'description_en': pc['description_en'],
			'description_be': pc['description_be'],
			'description_ru': pc['description_ru'],
			'categories': pc['categories'],
			'exempt_tag': '',
			'exempt_type': '',
			'anon_country': pc['anon_country'],
			'local_img': extra_dir / f'{slug}.jpg',
		})
	return specs


def main() -> None:
	'''Dry-run verify or upload Batch 43 (93 pre-1931 PD stamps and 4 pre-1931 Belarusian postcards).'''
	dry_run = '--dry-run' in sys.argv
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		commons_site.login()

	specs = build_specs(Path('downloads/batch43_stamps_1906_1930'), Path('downloads/batch43_extra_postcards'))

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
		raise RuntimeError(f'Invalid categories in Batch 43: {bad_cats}')

	receipts_path = Path('batch43_receipts.json')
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
			raise RuntimeError(f'Duplicate filename in Batch 43: {fname}')
		seen_filenames.add(fname)

		if not dry_run and key in done_keys:
			print(f'[{idx}/{total}] Already done: {key}', flush=True)
			continue

		rec = parse_exhibit_json(spec['raw'])
		local_img: Path = spec['local_img']
		img_bytes = local_img.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()

		ex_tag = spec['exempt_tag']
		decision = evaluate_rights(
			rec,
			visual_2d_verified=True,
			allow_anonymous_override=True,
			is_belarus_official_exempt=bool(ex_tag),
			official_exempt_tag=ex_tag or 'PD-BY-exempt',
			official_exempt_type=spec['exempt_type'],
			anonymous_published_country=spec['anon_country'],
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
			if idx <= 12 or idx > total - 8:
				tag = decision.license_wikitext.replace('\n', ' + ')
				print(f'[{idx}/{total}] DRY-RUN OK: {fname} | {tag}', flush=True)
			continue

		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{idx}/{total}] SKIP dup SHA-1 {key}: {dups}', flush=True)
			receipts.append({'slug': rec.slug, 'key': key, 'status': 'duplicate_sha1', 'existing': dups, 'sha1': sha1_hex})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			continue

		summary = f'Upload public domain pre-1931 postage stamp or postcard from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
		result = upload_to_commons(
			local_path=local_img,
			target_filename=fname,
			wikitext=wikitext,
			summary=summary,
		)
		if result['sha1'].lower() != sha1_hex.lower() or result['size'] != len(img_bytes):
			raise RuntimeError(f'Post-upload verification mismatch for {key}: {result}')

		receipts.append({
			'slug': rec.slug,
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
		print(f'BATCH 43 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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

	print(f'BATCH 43 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)
	if bad or redlinks:
		raise SystemExit(1)


if __name__ == '__main__':
	main()
