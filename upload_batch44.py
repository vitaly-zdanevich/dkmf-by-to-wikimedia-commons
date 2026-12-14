'''Upload Batch 44 (28 visually verified flat 2D banknotes, maps, prints, and manuscripts from dkmf.by).

Covers:
- 17 banknotes from bonistika (1992 and 1994 Belarusian rubles PD-BY-exempt;
  1937-1961 USSR banknotes PD-RU-exempt; 1944 Allied Military Currency 50 Mark
  PD-USGov; rare 1919-1920 Homiel City Government 5 Rubles bona with Homiel
  coat of arms; 1898-1917 Russian Empire and Provisional Government notes).
- 6 maps and historical prints from grafika (frame-cropped Charlet Bonaparte
  crossing the Alps, Dobrush Paper Mill estate plan, 18th-century Les Bergers
  Romains, Jan Peeters Doullens engraving, 1933 WIG Smorgonie 1:100,000 map,
  and 1930s Plan Miasta Slonima 1:25,000 under PL_URAA_1996 + PD-anon-70-EU).
- 5 flat 2D manuscripts from rukopisi (1912 Auguste-Louis d'Arenberg letter
  d. 1924, 1856/1911 Zdzieciol parish inventory, 1928 Radziwill Paris wedding
  card, Kandrat Liejka d. 1921 Snatworny Mak play manuscript, and 1864 Pahost
  parish birth register).

Supports `--dry-run`, SHA-1 deduplication, incremental receipts in
`batch44_receipts.json`, and a post-upload live Commons audit.
'''

from dataclasses import replace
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
from dkmf_client import CreatingTime, parse_exhibit_json
import rights


ITEMS: list[dict[str, Any]] = [
	# --- 1. Belarusian & USSR & Allied & Pre-1931 Banknotes (17) ---
	{
		'idx': 43,
		'filename': 'National Bank of the Republic of Belarus 1000 Rubles banknote reverse with Pahonia (1992) - Orsha Museum.jpg',
		'description_en': 'Reverse of the 1992 National Bank of the Republic of Belarus 1,000-ruble settlement note featuring the Pahonia state coat of arms (Orsha Museum Complex).',
		'categories': ('Banknotes of Belarus, 1992', 'Banknotes of Belarus', 'Orša'),
		'rights_kwargs': {
			'is_belarus_official_exempt': True,
			'official_exempt_tag': 'PD-BY-exempt',
			'allow_post_cutoff_exempt': True,
		},
	},
	{
		'idx': 44,
		'filename': 'National Bank of the Republic of Belarus 20000 Rubles banknote reverse (1994) - Orsha Museum.jpg',
		'description_en': 'Reverse of the 1994 National Bank of the Republic of Belarus 20,000-ruble settlement note, serial AM 9782079 (Orsha Museum Complex).',
		'categories': ('Banknotes of Belarus', 'Orša'),
		'rights_kwargs': {
			'is_belarus_official_exempt': True,
			'official_exempt_tag': 'PD-BY-exempt',
			'allow_post_cutoff_exempt': True,
		},
	},
	{
		'idx': 41,
		'filename': 'USSR State Bank 10 Rubles banknote of 1961 pattern reverse (1961) - Orsha Museum.jpg',
		'description_en': 'Reverse of the 1961 USSR State Bank 10-ruble banknote showing denominations in the 15 languages of the Union republics, serial ПИ 9211990 (Orsha Museum Complex).',
		'categories': ('Banknotes of the Soviet Union, 1961', 'Banknotes of the Soviet Union', 'Orša'),
		'rights_kwargs': {
			'is_belarus_official_exempt': True,
			'official_exempt_tag': 'PD-RU-exempt',
			'official_exempt_type': 'banknotes',
			'allow_post_cutoff_exempt': True,
		},
	},
	{
		'idx': 56,
		'filename': 'USSR State Treasury 1 Ruble banknote with miner obverse (1938) - Orsha Museum.jpg',
		'description_en': 'Obverse of the 1938 USSR State Treasury 1-ruble note depicting a coal miner, serial БР 773320 (Orsha Museum Complex).',
		'categories': ('Banknotes of the Soviet Union, 1938', 'Banknotes of the Soviet Union', 'Orša'),
		'rights_kwargs': {
			'is_belarus_official_exempt': True,
			'official_exempt_tag': 'PD-RU-exempt',
			'official_exempt_type': 'banknotes',
			'allow_post_cutoff_exempt': True,
		},
	},
	{
		'idx': 53,
		'filename': 'USSR State Bank 3 Chervontsa banknote with Lenin portrait obverse (1937) - Orsha Museum.jpg',
		'description_en': 'Obverse of the 1937 USSR State Bank 3-chervonets banknote featuring Vladimir Lenin portrait, serial 548795 ЦЧ (Orsha Museum Complex).',
		'categories': ('Banknotes of the Soviet Union, 1937', 'Banknotes of the Soviet Union', 'Orša'),
		'rights_kwargs': {
			'is_belarus_official_exempt': True,
			'official_exempt_tag': 'PD-RU-exempt',
			'official_exempt_type': 'banknotes',
			'allow_post_cutoff_exempt': True,
		},
	},
	{
		'idx': 54,
		'filename': 'USSR State Bank 5 Chervontsev banknote with Lenin portrait obverse (1937) - Orsha Museum.jpg',
		'description_en': 'Obverse of the 1937 USSR State Bank 5-chervonets banknote featuring Vladimir Lenin portrait, serial 410352 ПИ (Orsha Museum Complex).',
		'categories': ('Banknotes of the Soviet Union, 1937', 'Banknotes of the Soviet Union', 'Orša'),
		'rights_kwargs': {
			'is_belarus_official_exempt': True,
			'official_exempt_tag': 'PD-RU-exempt',
			'official_exempt_type': 'banknotes',
			'allow_post_cutoff_exempt': True,
		},
	},
	{
		'idx': 32,
		'filename': 'Allied Military Currency Germany 50 Mark banknote Soviet issue obverse (1944) - Hantsavichy Museum.jpg',
		'description_en': 'Obverse of the 1944 Allied Military Authority (Alliierte Militärbehörde) 50-mark occupation banknote, Soviet printing issue with leading dash serial -40626382 (Hantsavichy Local Lore Museum).',
		'categories': ('Mark of the Allied occupation Zone (1944-1948, soviet issue)',),
		'rights_kwargs': {
			'is_belarus_official_exempt': True,
			'official_exempt_tag': 'PD-USGov',
			'allow_post_cutoff_exempt': True,
		},
	},
	{
		'idx': 31,
		'filename': 'Homiel City Government 5 Rubles local emergency banknote with Homiel coat of arms (1919-1920) - Gomel Palace and Park Ensemble.jpg',
		'description_en': 'Local 5-ruble emergency banknote (bona) issued by the Homiel (Gomel) City Administration (1919-1920), displaying the historical Homiel coat of arms with a lynx (Gomel Palace and Park Ensemble).',
		'categories': ('Banknotes of Belarus', 'History of Gomel', 'Gomel'),
		'rights_kwargs': {
			'is_belarus_official_exempt': True,
			'official_exempt_tag': 'PD-BY-exempt',
		},
	},
	{
		'idx': 59,
		'filename': 'Russian Empire 1 Ruble State Credit Note of 1898 pattern obverse series NA-20 (1898) - Maksim Bahdanovich Museum.jpg',
		'description_en': 'Obverse of the 1898 Russian Empire 1-ruble State Credit Note, series НА-20 (Maksim Bahdanovich Literary Museum).',
		'categories': ('Banknotes of the Russian Empire, 1898', 'Banknotes of the Russian Empire'),
		'rights_kwargs': {
			'is_belarus_official_exempt': True,
			'official_exempt_tag': 'PD-RU-exempt',
			'official_exempt_type': 'banknotes',
		},
	},
	{
		'idx': 52,
		'filename': 'Russian Empire 1 Ruble State Credit Note of 1898 pattern reverse (1898) - Orsha Museum.jpg',
		'description_en': 'Reverse of the 1898 Russian Empire 1-ruble State Credit Note featuring the Imperial double-headed eagle (Orsha Museum Complex).',
		'categories': ('Banknotes of the Russian Empire, 1898', 'Banknotes of the Russian Empire', 'Orša'),
		'rights_kwargs': {
			'is_belarus_official_exempt': True,
			'official_exempt_tag': 'PD-RU-exempt',
			'official_exempt_type': 'banknotes',
		},
	},
	{
		'idx': 40,
		'filename': 'Russian Empire 3 Rubles State Credit Note of 1905 pattern obverse series OV-798801 (1905) - Orsha Museum.jpg',
		'description_en': 'Obverse of the 1905 Russian Empire 3-ruble State Credit Note, series ОВ 798801 (Orsha Museum Complex).',
		'categories': ('Banknotes of the Russian Empire, 1905', 'Banknotes of the Russian Empire', 'Orša'),
		'rights_kwargs': {
			'is_belarus_official_exempt': True,
			'official_exempt_tag': 'PD-RU-exempt',
			'official_exempt_type': 'banknotes',
		},
	},
	{
		'idx': 51,
		'filename': 'Russian Empire 5 Rubles State Credit Note of 1909 pattern from Barysau Cathedral hoard (1909) - Barysau Museum.jpg',
		'description_en': 'Obverse of a 1909-pattern Russian Empire 5-ruble State Credit Note discovered in the 1988 coin and banknote hoard in the bell tower of Holy Resurrection Cathedral in Barysau (Barysau United Museum).',
		'categories': ('Banknotes of the Russian Empire, 1909', 'Banknotes of the Russian Empire', 'Barysaŭ'),
		'rights_kwargs': {
			'is_belarus_official_exempt': True,
			'official_exempt_tag': 'PD-RU-exempt',
			'official_exempt_type': 'banknotes',
		},
	},
	{
		'idx': 39,
		'filename': 'Russian Empire 5 Rubles State Credit Note of 1909 pattern reverse (1909) - Orsha Museum.jpg',
		'description_en': 'Reverse of the 1909-pattern Russian Empire 5-ruble State Credit Note showing the Imperial coat of arms (Orsha Museum Complex).',
		'categories': ('Banknotes of the Russian Empire, 1909', 'Banknotes of the Russian Empire', 'Orša'),
		'rights_kwargs': {
			'is_belarus_official_exempt': True,
			'official_exempt_tag': 'PD-RU-exempt',
			'official_exempt_type': 'banknotes',
		},
	},
	{
		'idx': 57,
		'filename': 'Russian Empire 25 Rubles State Credit Note of 1909 pattern obverse series VH-543210 (1909) - Orsha Museum.jpg',
		'description_en': 'Obverse of the 1909-pattern Russian Empire 25-ruble State Credit Note, series ВХ 543210 (Orsha Museum Complex).',
		'categories': ('Banknotes of the Russian Empire, 1909', 'Banknotes of the Russian Empire', 'Orša'),
		'rights_kwargs': {
			'is_belarus_official_exempt': True,
			'official_exempt_tag': 'PD-RU-exempt',
			'official_exempt_type': 'banknotes',
		},
	},
	{
		'idx': 58,
		'filename': 'Russian Empire 50 Kopeks wartime treasury currency note obverse (1915) - Maksim Bahdanovich Museum.jpg',
		'description_en': 'Obverse of the 1915 Russian Empire 50-kopek wartime treasury paper currency note circulating on par with silver coinage (Maksim Bahdanovich Literary Museum).',
		'categories': ('Banknotes of the Russian Empire, 1915', 'Banknotes of the Russian Empire'),
		'rights_kwargs': {
			'is_belarus_official_exempt': True,
			'official_exempt_tag': 'PD-RU-exempt',
			'official_exempt_type': 'banknotes',
		},
	},
	{
		'idx': 60,
		'filename': 'Russian Empire 50 Kopeks wartime treasury currency note reverse (1915) - Klichau Museum.jpg',
		'description_en': 'Reverse of the 1915 Russian Empire 50-kopek wartime treasury currency note (Klichau Local Lore Museum).',
		'categories': ('Banknotes of the Russian Empire, 1915', 'Banknotes of the Russian Empire'),
		'rights_kwargs': {
			'is_belarus_official_exempt': True,
			'official_exempt_tag': 'PD-RU-exempt',
			'official_exempt_type': 'banknotes',
		},
	},
	{
		'idx': 14,
		'filename': 'Russian Provisional Government 250 Rubles State Credit Note obverse series AB-127 (1917) - Klichau Museum.jpg',
		'description_en': 'Obverse of the 1917 Russian Provisional Government 250-ruble State Credit Note, series АБ-127 (Klichau Local Lore Museum).',
		'categories': ('Banknotes of Russia, 1917', 'Banknotes of the Russian Empire'),
		'rights_kwargs': {
			'is_belarus_official_exempt': True,
			'official_exempt_tag': 'PD-RU-exempt',
			'official_exempt_type': 'banknotes',
		},
	},

	# --- 2. Maps, City Plans & Historical Engravings (6) ---
	{
		'idx': 63,
		'cropped_file': 'downloads/batch44_cropped/063_cropped.jpg',
		'filename': 'Nicolas-Toussaint Charlet - Bonaparte franchissant les Alpes colored print (1810-1817) - Vaukavysk Bagration Museum.jpg',
		'description_en': 'Hand-colored French print "Bonaparte franchissant les Alpes" by Nicolas-Toussaint Charlet (1792-1845), frame cropped (P. I. Bagration Military History Museum in Vaukavysk).',
		'categories': ('Nicolas Toussaint Charlet', 'Napoleon I of France in art'),
		'use_artwork_template': True,
		'rights_kwargs': {
			'author_death_years': {'Шарле Н.Т. Никола Туссен': 1845},
		},
	},
	{
		'idx': 70,
		'cropped_file': 'downloads/batch44_cropped/070_cropped.jpg',
		'filename': 'Plan of the Lands of the Dobrush Paper Mill (19th century) - Dobrush Museum.jpg',
		'description_en': 'Nineteenth-century manuscript estate map "Планъ Земель Добрушской Писчебумажной Фабрики" (Plan of the Lands of the Dobrush Paper Mill), frame cropped (Dobrush Local Lore Museum).',
		'categories': ('Dobruš', 'Old maps of Belarus', 'Maps of Belarus'),
		'rights_kwargs': {},
	},
	{
		'idx': 72,
		'cropped_file': 'downloads/batch44_cropped/072_cropped.jpg',
		'filename': 'Les Bergers Romains 18th-century French engraving dedicated to Armand-Jerome Bignon (18th century) - Bykhau Museum.jpg',
		'description_en': 'Eighteenth-century French pastoral engraving "Les Bergers Romains", dedicated to Armand-Jérôme Bignon, frame cropped (Bykhau Historical and Local Lore Museum).',
		'categories': ('18th-century engravings',),
		'use_artwork_template': True,
		'rights_kwargs': {},
	},
	{
		'idx': 74,
		'filename': 'WIG 1-100000 topographic map Pas 31 Slup 43 Smorgonie (Warsaw, 1933) - Smarhon Museum.jpg',
		'description_en': 'Polish Wojskowy Instytut Geograficzny (WIG) 1:100,000 topographic map sheet Pas 31 Słup 43 "Smorgonie" published in Warsaw in 1933, depicting Smarhoń and surrounding area (Smarhoń Historical and Local Lore Museum).',
		'categories': ('Maps by Wojskowy Instytut Geograficzny (1:100 000 scale)', 'History of Smarhoń', 'Smarhoń', 'Old maps of Belarus', 'Old maps of Poland'),
		'override_year': 1933,
		'rights_kwargs': {
			'anonymous_published_country': 'PL_URAA_1996',
		},
	},
	{
		'idx': 75,
		'filename': 'Plan Miasta Slonima 1-25000 with Shchara river view (J. M. Ryppe bookshop, 1930s) - Slonim Museum.jpg',
		'description_en': 'Interwar 1:25,000 town plan of Słonim ("Plan Miasta Słonima", published by J. M. Ryppe bookshop in Słonim, 1930s) with an inset photograph of the Shchara River (I. I. Stabrouski Slonim Local Lore Museum).',
		'categories': ('History of Słonim', 'Slonim', 'Old maps of Belarus', 'Old maps of Poland'),
		'override_year': 1935,
		'rights_kwargs': {
			'anonymous_published_country': 'PL_URAA_1996',
		},
	},
	{
		'idx': 76,
		'cropped_file': 'downloads/batch44_cropped/076_cropped.jpg',
		'filename': 'Jan Peeters - Dourlans panoramic engraving of Doullens (17th century) - Mir Castle Museum.jpg',
		'description_en': 'Seventeenth-century panoramic engraving "Dourlans" depicting Doullens in northern France, signed "Ioh. Peeters delin." (Jan Peeters the Elder, 1624-1678), frame cropped (Mir Castle Complex Museum).',
		'categories': ('Jan Peeters (I)', 'Doullens', '17th-century engravings'),
		'use_artwork_template': True,
		'override_year': 1665,
		'override_authors': ('Jan Peeters the Elder',),
		'rights_kwargs': {
			'author_death_years': {'Jan Peeters the Elder': 1678},
		},
	},

	# --- 3. Flat 2D Historical Manuscripts (5) ---
	{
		'idx': 85,
		'filename': "Prince Auguste-Louis d'Arenberg autograph letter to Princess Marie-Dorothee Radziwill (Paris, 1912) - Nesvizh Museum.jpg",
		'description_en': "Autograph letter in French written on mourning stationery from 20 Rue de la Ville-l'Évêque, Paris, in 1912 by Prince Auguste-Louis d'Arenberg (1837-1924) to his cousin Princess Marie-Dorothée Radziwiłł de Castellane (National Historical and Cultural Museum-Reserve Nesvizh).",
		'categories': ('House of Radziwiłł', 'Niasviž', 'Letters', '20th-century manuscripts'),
		'override_authors': ("Auguste-Louis d'Arenberg",),
		'rights_kwargs': {
			'author_death_years': {"Auguste-Louis d'Arenberg": 1924},
			'published_pre_cutoff': False,
		},
	},
	{
		'idx': 88,
		'filename': 'Inventare Zdziencielskiego Rzymsko-Katolickiego Kosciola parish visitation manuscript (1856-1911) - Dzyatlava Museum.jpg',
		'description_en': 'Title page dated 1856 from the visitation and property inventory manuscript of the Zdziecioł (Dziatlava) Roman Catholic parish church covering 1856-1911 (Dziatlava Historical and Local Lore Museum).',
		'categories': ('Dziatlava', 'Parish registers', '19th-century manuscripts', 'History of Belarus'),
		'rights_kwargs': {
			'is_belarus_official_exempt': True,
			'official_exempt_tag': 'PD-RU-exempt',
		},
	},
	{
		'idx': 90,
		'filename': 'Wedding announcement card of Princess Anne-Marie Radziwill and Duc de Maille (Paris, 16 June 1928) - Nesvizh Museum.jpg',
		'description_en': 'Printed French wedding announcement card issued by Prince Dominique Radziwiłł and Princess Léon Radziwiłł for the marriage of Princess Anne-Marie Radziwiłł and the Duc de Maillé at Saint-Pierre-du-Gros-Caillou, Paris, 16 June 1928 (National Historical and Cultural Museum-Reserve Nesvizh).',
		'categories': ('House of Radziwiłł', 'Niasviž', 'Wedding invitations'),
		'rights_kwargs': {
			'anonymous_published_country': 'EU',
		},
	},
	{
		'idx': 92,
		'filename': 'Kandrat Liejka - Snatworny Mak autograph play manuscript (early 20th century) - Hudzievichy Museum.jpg',
		'description_en': 'Title page of the Polish-language autograph manuscript notebook of the play "Snatworny Mak" by Belarusian writer and educator Kandrat Liejka (1860-1921) (Hudzievichy State Literary and Local Lore Museum).',
		'categories': ('Belarusian literature', 'Hudzievičy', '20th-century manuscripts'),
		'rights_kwargs': {
			'author_death_years': {'Лейка К.Т. Кандрат Тодаравіч': 1921},
			'published_pre_cutoff': False,
		},
	},
	{
		'idx': 95,
		'filename': 'Pahost Roman Catholic parish birth register O rodivshikhsya (1864) - Miory Museum.jpg',
		'description_en': 'Open spread from the 1864 birth register ("О родившихся") of the Pahost Roman Catholic parish church (Miory Historical and Ethnographic Museum).',
		'categories': ('Miory District', 'Parish registers', '19th-century manuscripts', 'History of Belarus'),
		'rights_kwargs': {},
	},
]


def main() -> None:
	'''Dry-run or execute live uploads for Batch 44 with Commons verification.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		commons_site.login()

	meta_map = {
		m['idx']: m
		for m in json.loads(Path('downloads/batch44_candidates/candidates_meta.json').read_text(encoding='utf-8'))
	}
	receipts_path = Path('batch44_receipts.json')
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
		raise RuntimeError(f'Invalid categories in Batch 44: {bad_cats}')

	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for pos, item in enumerate(ITEMS, start=1):
		fname = item['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate filename in Batch 44: {fname}')
		seen_filenames.add(fname)

		if not dry_run and fname in done_titles:
			print(f'[{pos}/{total}] Already done: {fname}', flush=True)
			continue

		m = meta_map[item['idx']]
		rec = parse_exhibit_json(m['raw'])
		if 'override_year' in item:
			yr = item['override_year']
			rec = replace(rec, creating_times=(CreatingTime(yr, yr, False, f'{yr} г.'),))
		if 'override_authors' in item:
			rec = replace(rec, authors=item['override_authors'])
		dec = rights.evaluate_rights(
			rec,
			visual_2d_verified=True,
			current_year=2026,
			**item['rights_kwargs'],
		)
		if not dec.eligible:
			raise RuntimeError(f"Item #{item['idx']} ({fname}) rejected by rights gate: {dec.reason}")

		img_path = Path(item.get('cropped_file', m['file']))
		if not img_path.exists():
			raise FileNotFoundError(f'Missing image file: {img_path}')
		img_bytes = img_path.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()

		wt = build_commons_wikitext(
			rec,
			dec,
			description_en=item['description_en'],
			categories=item['categories'],
			use_artwork_template=item.get('use_artwork_template', False),
			image_url=rec.image_urls[0],
		)

		if dry_run:
			tag = dec.license_wikitext.replace('\n', ' + ')
			print(f'[{pos}/{total}] DRY-RUN OK: {fname} | {tag} | {img_path.name}', flush=True)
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

		summary = f'Upload public domain 2D museum banknote/map/print/manuscript from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
		print(f'BATCH 44 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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

	print(f'BATCH 44 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)
	if bad or redlinks:
		raise SystemExit(1)


if __name__ == '__main__':
	main()
