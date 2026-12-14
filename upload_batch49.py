'''Upload Batch 49 (37 verified pre-1931 world postage stamps and standout banknotes from dkmf.by).

Covers:
- 33 visually verified flat 2D pre-1931 postage stamps from jurisdictions with
  verified Commons public-domain status (Brazil, Romania, British Cyprus,
  El Salvador 1906-1924, Russian Empire, New South Wales / Australia, North Borneo,
  Malta, Straits Settlements, Gold Coast, Antioquia / Colombia, Republic of China,
  Japan, Lithuania, and 1919 Latvia Sun motif by Ansis Cirulis d. 1942).
- 4 crisp standout banknotes (1915 Imperial Russian 50 Kopeks treasury note,
  1937 USSR 3 and 5 Chervontsev, and 1944 Narodowy Bank Polski 1 Zloty under
  PL_URAA_1996 + PD-anon-70-EU).

Supports `--dry-run`, SHA-1 deduplication, incremental receipts in
`batch49_receipts.json`, and a post-upload live Commons audit.
'''

import hashlib
import json
import os
from pathlib import Path
import sys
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
import rights


ITEMS: list[dict[str, Any]] = [
	{
		'idx': 1,
		'filename': 'Brazil postage stamp 300 reis Allegory of Commerce (1920) - Baranavichy Museum.jpg',
		'description_en': '1920 Republic of Brazil 300 réis definitive postage stamp depicting an allegory of commerce and industry (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of Brazil',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Brazil-Gov'},
	},
	{
		'idx': 2,
		'filename': 'Romania postage stamp 2 lei King Ferdinand I and Michael the Brave (1923) - Baranavichy Museum.jpg',
		'description_en': '1923 Kingdom of Romania 2 lei commemorative postage stamp depicting Michael the Brave and King Ferdinand I (Baranavichy Local Lore Museum).',
		'categories': ('Postage stamps of Romania',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RO-exempt'},
	},
	{
		'idx': 3,
		'filename': 'British Cyprus postage stamp 30 paras King George V (1913) - Baranavichy Museum.jpg',
		'description_en': '1913 British Cyprus 30 paras King George V definitive postage stamp (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of Cyprus',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-UKGov'},
	},
	{
		'idx': 4,
		'filename': 'British Cyprus postage stamp 5 paras King Edward VII (1907) - Baranavichy Museum.jpg',
		'description_en': '1907 British Cyprus 5 paras King Edward VII definitive postage stamp (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of Cyprus',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-UKGov'},
	},
	{
		'idx': 5,
		'filename': 'El Salvador postage stamp 1 centavo Daniel Hernandez Monument (1924) - Baranavichy Museum.jpg',
		'description_en': '1924 Republic of El Salvador 1 centavo definitive postage stamp depicting the monument to Daniel Hernández (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of El Salvador',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-anon-70'},
	},
	{
		'idx': 6,
		'filename': 'El Salvador postage stamp 1 centavo National Palace (1916) - Baranavichy Museum.jpg',
		'description_en': '1916 Republic of El Salvador 1 centavo green postage stamp depicting the National Palace of San Salvador (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of El Salvador',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-anon-70'},
	},
	{
		'idx': 7,
		'filename': 'El Salvador postage stamp 3 centavos Pedro Jose Escalon (1906) - Baranavichy Museum.jpg',
		'description_en': '1906 Republic of El Salvador 3 centavos yellow postage stamp depicting President Pedro José Escalón (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of El Salvador',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-anon-70'},
	},
	{
		'idx': 8,
		'filename': 'Russian Empire postage stamp 4 kopeks 17th standard issue (1915) - Baranavichy Museum.jpg',
		'description_en': '1915 Russian Empire 4 kopeks red definitive postage stamp of the 17th standard issue bearing the imperial coat of arms (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of the Russian Empire',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RusEmpire'},
	},
	{
		'idx': 9,
		'filename': 'New South Wales Australia postage stamp half penny Queen Victoria (1907) - Baranavichy Museum.jpg',
		'description_en': '1907 New South Wales (Commonwealth of Australia) half-penny green postage stamp depicting Queen Victoria (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of New South Wales',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Australia'},
	},
	{
		'idx': 10,
		'filename': 'North Borneo postage stamp 2 cents Banyan Tree (1909) - Baranavichy Museum.jpg',
		'description_en': '1909 State of North Borneo (British Protectorate) 2 cents green postage and revenue stamp depicting a native tree (Baranavichy Local Lore Museum).',
		'categories': ('Postage stamps of North Borneo',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-UKGov'},
	},
	{
		'idx': 11,
		'filename': 'Malta postage stamp 1 penny Self-Government overprint (1922) - Baranavichy Museum.jpg',
		'description_en': '1922 British Malta 1d orange postage stamp depicting Melita with Self-Government overprint (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of Malta',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-UKGov'},
	},
	{
		'idx': 12,
		'filename': 'Straits Settlements postage stamp 4 cents King Edward VII (1908) - Baranavichy Museum.jpg',
		'description_en': '1908 Straits Settlements (British Malaya) 4 cents violet postage stamp depicting King Edward VII (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of the Straits Settlements',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-UKGov'},
	},
	{
		'idx': 13,
		'filename': 'Gold Coast postage stamp 1 penny King Edward VII (1907) - Baranavichy Museum.jpg',
		'description_en': '1907 British Gold Coast 1d carmine postage and revenue stamp depicting King Edward VII (Baranavichy Local Lore Museum).',
		'categories': ('Postage stamps of the Gold Coast',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-UKGov'},
	},
	{
		'idx': 14,
		'filename': 'Colombia Antioquia postage stamp 3 centavos (1902) - Baranavichy Museum.jpg',
		'description_en': '1902 Republic of Colombia, Department of Antioquia, 3 centavos green numeral postage stamp (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of Antioquia', 'Stamps of Colombia'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Colombia'},
	},
	{
		'idx': 15,
		'filename': 'El Salvador postage stamp 17 centavos General Fernando Figueroa (1910) - Baranavichy Museum.jpg',
		'description_en': '1910 Republic of El Salvador 17 centavos olive-green postage stamp depicting President General Fernando Figueroa (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of El Salvador',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-anon-70'},
	},
	{
		'idx': 16,
		'filename': 'El Salvador postage stamp 5 centavos Pedro Jose Escalon (1908) - Baranavichy Museum.jpg',
		'description_en': '1908 Republic of El Salvador 5 centavos blue postage stamp depicting President Pedro José Escalón (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of El Salvador',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-anon-70'},
	},
	{
		'idx': 17,
		'filename': 'El Salvador postage stamp 1 centavo Pedro Jose Escalon (1906) - Baranavichy Museum.jpg',
		'description_en': '1906 Republic of El Salvador 1 centavo green postage stamp depicting President Pedro José Escalón (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of El Salvador',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-anon-70'},
	},
	{
		'idx': 18,
		'filename': 'El Salvador postage stamp 12 centavos General Fernando Figueroa (1910) - Baranavichy Museum.jpg',
		'description_en': '1910 Republic of El Salvador 12 centavos blue postage stamp depicting President General Fernando Figueroa (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of El Salvador',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-anon-70'},
	},
	{
		'idx': 19,
		'filename': 'El Salvador postage stamp 10 centavos General Fernando Figueroa (1910) - Baranavichy Museum.jpg',
		'description_en': '1910 Republic of El Salvador 10 centavos purple postage stamp depicting President General Fernando Figueroa (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of El Salvador',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-anon-70'},
	},
	{
		'idx': 20,
		'filename': 'El Salvador postage stamp 6 centavos General Fernando Figueroa (1910) - Baranavichy Museum.jpg',
		'description_en': '1910 Republic of El Salvador 6 centavos orange-red postage stamp depicting President General Fernando Figueroa (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of El Salvador',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-anon-70'},
	},
	{
		'idx': 21,
		'filename': 'El Salvador postage stamp 4 centavos General Fernando Figueroa (1910) - Baranavichy Museum.jpg',
		'description_en': '1910 Republic of El Salvador 4 centavos carmine postage stamp depicting President General Fernando Figueroa (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of El Salvador',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-anon-70'},
	},
	{
		'idx': 22,
		'filename': 'El Salvador postage stamp 3 centavos General Fernando Figueroa (1910) - Baranavichy Museum.jpg',
		'description_en': '1910 Republic of El Salvador 3 centavos orange-yellow postage stamp depicting President General Fernando Figueroa (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of El Salvador',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-anon-70'},
	},
	{
		'idx': 23,
		'filename': 'El Salvador official postage stamp 2 centavos Coat of Arms (1915) - Baranavichy Museum.jpg',
		'description_en': '1915 Republic of El Salvador 2 centavos green official postage stamp ("Franqueo Oficial") depicting the national coat of arms (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of El Salvador',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-anon-70'},
	},
	{
		'idx': 24,
		'filename': 'El Salvador postage stamp 13 centavos National Palace (1908) - Baranavichy Museum.jpg',
		'description_en': '1908 Republic of El Salvador 13 centavos brown-grey postage stamp depicting the National Palace of San Salvador (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of El Salvador',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-anon-70'},
	},
	{
		'idx': 25,
		'filename': 'El Salvador postage stamp 1 centavo National Palace with overprint (1908) - Baranavichy Museum.jpg',
		'description_en': '1908 Republic of El Salvador 1 centavo green postage stamp depicting the National Palace with shield overprint (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of El Salvador',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-anon-70'},
	},
	{
		'idx': 26,
		'filename': 'Republic of China postage stamp 10 cents Constitution Commemoration Temple of Heaven (1923) - Baranavichy Museum.jpg',
		'description_en': '1923 Republic of China 10 cents blue commemorative postage stamp celebrating the Constitution and depicting the Temple of Heaven in Beijing (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of China',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-China'},
	},
	{
		'idx': 27,
		'filename': 'Empire of Japan postage stamp 3 sen Chrysanthemum (1906) - Baranavichy Museum.jpg',
		'description_en': '1906 Empire of Japan 3 sen carmine definitive postage stamp bearing the Imperial Chrysanthemum Seal (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of Japan',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Japan'},
	},
	{
		'idx': 28,
		'filename': 'Lithuania postage stamp 30 centu on 8 auksinai overprint (1923) - Baranavichy Museum.jpg',
		'description_en': '1923 Republic of Lithuania 30 centų red surcharge overprint on 8 auksinai definitive postage stamp (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of Lithuania',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-LT-exempt'},
	},
	{
		'idx': 29,
		'filename': 'Latvia postage stamp 5 kapeikas Sun motif by Ansis Cirulis (1919) - Baranavichy Museum.jpg',
		'description_en': '1919 Latvia 5 kapeikas ("5 KOB.") postage stamp with the Rising Sun motif designed by Ansis Cīrulis (1883-1942) (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of Latvia',),
		'rights_kwargs': {'anonymous_published_country': 'EU'},
	},
	{
		'idx': 30,
		'filename': 'Lithuania postage stamp 1 auksinas Grand Duke Kestutis (1922) - Baranavichy Museum.jpg',
		'description_en': '1922 Republic of Lithuania 1 auksinas definitive postage stamp depicting Grand Duke Kęstutis (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of Lithuania',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-LT-exempt'},
	},
	{
		'idx': 31,
		'filename': 'Brazil postage stamp 700 reis President Rodrigues Alves (1906) - Baranavichy Museum.jpg',
		'description_en': '1906 Republic of Brazil 700 réis brown postage stamp depicting President Francisco de Paula Rodrigues Alves (Baranavichy Local Lore Museum).',
		'categories': ('Stamps of Brazil',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Brazil-Gov'},
	},
	{
		'idx': 32,
		'filename': 'Russian Empire Romanov Tercentenary 15 kopeks Tsar Nicholas I stamp (1913-1917) - Maksim Bahdanovich Museum.jpg',
		'description_en': 'Russian Empire 15 kopeks Romanov Tercentenary stamp depicting Emperor Nicholas I (Maksim Bahdanovich Literary Museum).',
		'categories': ('Stamps of the Russian Empire',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RusEmpire'},
	},
	{
		'idx': 33,
		'filename': 'Russian Empire postage stamp 1 ruble imperial arms high resolution (1917) - Hrodna Museum.jpg',
		'description_en': 'High-resolution 1917 Russian Empire 1 ruble brown and orange imperforate postage stamp bearing the imperial double-headed eagle (Hrodna State Historical and Archaeological Museum).',
		'categories': ('Stamps of the Russian Empire',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RusEmpire'},
	},
	{
		'idx': 49,
		'filename': 'USSR State Bank 3 Chervontsa banknote Lenin portrait (1937) - Lyuban Museum.jpg',
		'description_en': '1937 USSR State Bank 3 Chervontsa red banknote bearing a portrait of V. I. Lenin (Lyuban Museum of People\'s Glory).',
		'categories': ('Banknotes of the Soviet Union',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 52,
		'filename': 'USSR State Bank 5 Chervontsev banknote Lenin portrait (1937) - Svislach Museum.jpg',
		'description_en': '1937 USSR State Bank 5 Chervontsev green banknote bearing a portrait of V. I. Lenin (Svislach Historical and Local Lore Museum).',
		'categories': ('Banknotes of the Soviet Union',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 67,
		'filename': 'Russian Empire 50 Kopeks State Treasury note reverse (1915) - Lyuban Museum.jpg',
		'description_en': '1915 Russian Empire 50 kopeks small-change State Treasury note (Lyuban Museum of People\'s Glory).',
		'categories': ('Banknotes of the Russian Empire',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt'},
	},
	{
		'idx': 74,
		'filename': 'Narodowy Bank Polski 1 Zloty banknote Lublin issue (1944) - Klichau Museum.jpg',
		'description_en': '1944 Narodowy Bank Polski 1 złoty green banknote of the Lublin issue (Klichau Local Lore Museum).',
		'categories': ('Banknotes of Poland',),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
]


def main() -> None:
	'''Dry-run or execute live uploads for Batch 49 with Commons verification.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		commons_site.login()

	meta_map = {
		m['idx']: m
		for m in json.loads(Path('downloads/batch49_stamps_bonistika/candidates_meta.json').read_text(encoding='utf-8'))
	}
	receipts_path = Path('batch49_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists() and not dry_run:
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_titles = {
		r['commons_title'].removeprefix('File:')
		for r in receipts
		if r.get('status') == 'uploaded' and r.get('commons_title')
	}

	all_cats = sorted({f'Category:{c}' for item in ITEMS for c in item['categories']} | {f'Category:{DKMF_COMMON_CATEGORY}'})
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
		raise RuntimeError(f'Invalid categories in Batch 49: {bad_cats}')

	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for pos, item in enumerate(ITEMS, start=1):
		fname = item['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate filename in Batch 49: {fname}')
		seen_filenames.add(fname)

		if not dry_run and fname in done_titles:
			print(f'[{pos}/{total}] Already done: {fname}', flush=True)
			continue

		m = meta_map[item['idx']]
		rec = parse_exhibit_json(m['raw'])
		dec = rights.evaluate_rights(
			rec,
			visual_2d_verified=True,
			current_year=2026,
			**item['rights_kwargs'],
		)
		if not dec.eligible:
			raise RuntimeError(f"Item #{item['idx']} ({fname}) rejected by rights gate: {dec.reason}")

		img_path = Path(m['file'])
		if not img_path.exists():
			raise FileNotFoundError(f'Missing image file: {img_path}')
		img_bytes = img_path.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()

		wt = build_commons_wikitext(
			rec,
			dec,
			description_en=item['description_en'],
			categories=item['categories'],
			use_artwork_template=False,
			image_url=rec.image_urls[0],
		)

		if dry_run:
			tag = dec.license_wikitext.replace('\n', ' + ')
			print(f'[{pos}/{total}] DRY-RUN OK: {fname} | {tag}', flush=True)
			continue

		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{pos}/{total}] SKIP dup SHA-1 #{item["idx"]}: {dups}', flush=True)
			receipts.append({
				'slug': rec.slug,
				'idx': item['idx'],
				'status': 'duplicate_sha1',
				'existing': dups,
				'sha1': sha1_hex,
				'source_url': rec.detail_url,
			})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			continue

		summary = f'Upload public domain 2D historical stamp/banknote from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
		result = upload_to_commons(
			local_path=img_path,
			target_filename=fname,
			wikitext=wt,
			summary=summary,
		)
		if result['sha1'].lower() != sha1_hex.lower() or result['size'] != len(img_bytes):
			raise RuntimeError(f'Post-upload verification mismatch for #{item["idx"]}: {result}')

		receipts.append({
			'slug': rec.slug,
			'idx': item['idx'],
			'status': 'uploaded',
			'commons_title': result['title'],
			'commons_url': result['url'],
			'sha1': sha1_hex,
			'bytes': len(img_bytes),
			'license': dec.license_wikitext,
			'source_url': rec.detail_url,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{pos}/{total}] UPLOADED {result["title"]}', flush=True)
		time.sleep(0.5)

	if dry_run:
		print(f'BATCH 49 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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

	redlinks: list[str] = []
	cat_list = sorted(all_used_cats)
	for i in range(0, len(cat_list), 40):
		res = commons_site.simple_request(action='query', titles='|'.join(cat_list[i:i + 40])).submit()
		for p in res['query']['pages'].values():
			if 'missing' in p:
				redlinks.append(p['title'])
	print(f'BATCH 49 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
