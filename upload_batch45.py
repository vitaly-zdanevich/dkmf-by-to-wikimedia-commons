'''Upload Batch 45 (22 visually verified, frame-cropped paintings and flat 2D icons from dkmf.by).

Covers:
- 2 Yehuda Pen (1854-1937) paintings (Girl with a Shawl, Pinsk; Portrait of an
  Old Man, National Historical Museum of Belarus).
- January Suchodolski (1797-1875) 1832 Surrender of Abbas-Abad Fortress (Gomel).
- 1701 3K Still Life with Game, Oysters and Cat (Ruzhany Palace Complex).
- 1701-1750 Battle of Christians and Muslims (Mir Castle Complex).
- 6 19th-century paintings from the Museum of Belarusian Polesie in Pinsk
  (Konstantin Makovsky, Ivan Aivazovsky 1847, Alexey Bogolyubov, Firs Zhuravlev
  1887, Nikolai Bogdanov-Belsky 1894, and anonymous 1800-1850 female portrait).
- Tadeusz Maria Rostworowski (1860-1928) 1904 Immaculate Conception (Hrodna).
- 10 flat 2D pre-1906 Belarusian icons from Polotsk, Vetka, Minsk Regional,
  Karelichy, Orsha, and Klichau museums (with #171 and #174 rotated upright).

Supports `--dry-run`, SHA-1 deduplication, incremental receipts in
`batch45_receipts.json`, and a post-upload live Commons audit.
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
	# --- 1. Yehuda Pen (1854-1937) ---
	{
		'idx': 1,
		'filename': 'Yehuda Pen - Girl with a Shawl (1890s) - Museum of Belarusian Polesie.jpg',
		'description_en': 'Oil painting "Girl with a Shawl" (Девушка с шалью / Дзяўчына з шалем) by Yehuda Pen (1854-1937), 1890s, frame cropped (Museum of Belarusian Polesie, Pinsk).',
		'categories': ('Yury Pen', '19th-century paintings from Belarus', '19th-century portrait paintings of women', 'Pinsk'),
		'rights_kwargs': {'author_death_years': {'Пэн Юдаль Мойшавіч': 1937}},
	},
	{
		'idx': 7,
		'filename': 'Yehuda Pen - Portrait of an Old Man - National Historical Museum of Belarus.jpg',
		'description_en': 'Oil painting "Portrait of an Old Man" (Портрет старика / Партрэт старога) by Yehuda Pen (1854-1937), frame cropped (National Historical Museum of the Republic of Belarus).',
		'categories': ('Yury Pen', 'Collections of the National Historical Museum of Belarus', 'Paintings in Belarus'),
		'rights_kwargs': {'author_death_years': {'Пэн Юдаль Мойшавіч': 1937}},
	},

	# --- 2. Regional Palace & Museum Masterpieces ---
	{
		'idx': 9,
		'filename': 'Battle of Christians and Muslims (1701-1750) - Mir Castle Museum.jpg',
		'description_en': 'Eighteenth-century oil painting "Battle of Christians and Muslims" depicting 17th-century European and Ottoman cavalry in combat, frame cropped (Mir Castle Complex Museum).',
		'categories': ('Paintings of battles', 'Mir Castle Complex', 'Paintings in Belarus'),
		'rights_kwargs': {},
	},
	{
		'idx': 10,
		'filename': 'January Suchodolski - Surrender of Abbas-Abad Fortress (1832) - Gomel Palace and Park Ensemble.jpg',
		'description_en': 'Oil painting "Surrender of Abbas-Abad Fortress" (Сдача крепости Аббас-Аббады, 1832) by January Suchodolski (1797-1875) from the Paskevich collection, frame cropped (Gomel Palace and Park Ensemble).',
		'categories': ('Paintings by January Suchodolski', 'Gomel Palace and Park Ensemble (museum)', 'Paintings of battles', 'Paintings in Belarus'),
		'rights_kwargs': {'author_death_years': {'Сухадольскі Януарый': 1875}},
	},
	{
		'idx': 11,
		'filename': 'Still Life with Game, Oysters and Cat (1701) - Ruzhany Palace Complex.jpg',
		'description_en': 'High-resolution 1701 oil still-life painting with dead game, oysters, bottles, and a cat, frame cropped (Ruzhany Palace Complex of the Sapiehas).',
		'categories': ('18th-century still-life paintings', 'Still-life paintings of dead game', 'Paintings in Belarus'),
		'rights_kwargs': {},
	},
	{
		'idx': 12,
		'filename': 'Konstantin Makovsky - Portrait of a Woman (1890s) - Museum of Belarusian Polesie.jpg',
		'description_en': 'Oil painting "Portrait of a Woman" (Женский портрет, 1890s) by Konstantin Makovsky (1839-1915), frame cropped (Museum of Belarusian Polesie, Pinsk).',
		'categories': ('Paintings by Konstantin Makovsky', '19th-century portrait paintings of women', 'Pinsk', 'Paintings in Belarus'),
		'rights_kwargs': {'author_death_years': {'Макоўскі Канстанцін Ягоравіч': 1915}},
	},
	{
		'idx': 13,
		'filename': 'Ivan Aivazovsky - The Sea (1847) - Museum of Belarusian Polesie.jpg',
		'description_en': 'Storm seascape oil painting "The Sea" (Море, 1847) by Ivan Aivazovsky (1817-1900), frame cropped (Museum of Belarusian Polesie, Pinsk).',
		'categories': ('Paintings by Ivan Aivazovsky', 'Pinsk', 'Paintings in Belarus'),
		'rights_kwargs': {'author_death_years': {'Айвазоўскі Іван Канстанцінавіч': 1900}},
	},
	{
		'idx': 14,
		'filename': 'Alexey Bogolyubov - Parade of the Russian Fleet (1854-1869) - Museum of Belarusian Polesie.jpg',
		'description_en': 'Marine oil painting "Parade of the Russian Fleet" (Парад русского флота, 1854-1869) by Alexey Bogolyubov (1824-1896), frame cropped (Museum of Belarusian Polesie, Pinsk).',
		'categories': ('Paintings by Alexey Bogolyubov', 'Pinsk', 'Paintings in Belarus'),
		'rights_kwargs': {'author_death_years': {'Багалюбаў Аляксей Пятровіч': 1896}},
	},
	{
		'idx': 15,
		'filename': 'Firs Zhuravlev - Family Scene (1887) - Museum of Belarusian Polesie.jpg',
		'description_en': 'Genre oil painting "Family Scene" (Семейная сцена, 1887) by Firs Zhuravlev (1836-1901), frame cropped (Museum of Belarusian Polesie, Pinsk).',
		'categories': ('Paintings by Firs Zhuravlev', 'Pinsk', 'Paintings in Belarus'),
		'rights_kwargs': {'author_death_years': {'Жураўлёў Фірс Сяргеевіч': 1901}},
	},
	{
		'idx': 16,
		'filename': 'Nikolai Bogdanov-Belsky - Beggars (1894) - Museum of Belarusian Polesie.jpg',
		'description_en': 'Oil painting "Beggars" (Нищие, 1894) by Nikolai Bogdanov-Belsky (1868-1945), frame cropped (Museum of Belarusian Polesie, Pinsk).',
		'categories': ('Paintings by Nikolai Bogdanov-Belsky', 'Pinsk', 'Paintings in Belarus'),
		'rights_kwargs': {'author_death_years': {'Багданаў-Бельскі Мікалай Пятровіч': 1945}},
	},
	{
		'idx': 18,
		'filename': 'Portrait of a Woman in a Blue Bonnet (1800-1850) - Museum of Belarusian Polesie.jpg',
		'description_en': 'First half of the 19th-century oil portrait of a woman in a dark dress, silver-grey shawl, and blue bonnet, frame cropped (Museum of Belarusian Polesie, Pinsk).',
		'categories': ('19th-century portrait paintings of women', '19th-century paintings from Belarus', 'Pinsk'),
		'rights_kwargs': {},
	},
	{
		'idx': 178,
		'filename': 'Tadeusz Maria Rostworowski - Immaculate Conception (1904) - Hrodna Museum of the History of Religion.jpg',
		'description_en': 'Oil painting "Immaculate Conception" (Богоматерь Непорочная, 1904) by Polish-Belarusian architect and painter Tadeusz Maria Nałęcz-Rostworowski (1860-1928) (Hrodna State Museum of the History of Religion).',
		'categories': ('Tadeusz Maria Rostworowski', 'Immaculate Conception in art', 'Hrodna State Museum of the History of Religion', 'Paintings in Belarus'),
		'rights_kwargs': {'author_death_years': {'Наленч-Раствароўскі Тадэвуш-Марыя': 1928}},
	},

	# --- 3. Flat 2D Pre-1906 Belarusian Regional Icons (10) ---
	{
		'idx': 103,
		'filename': 'Christ Pantocrator oil icon (19th century) - Polotsk Museum-Reserve.jpg',
		'description_en': 'Nineteenth-century Belarusian oil-painted icon of Christ Pantocrator, frame cropped (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Icons of Belarus', '19th-century icons', 'Icons of Christ Pantocrator', 'Polack National Historical and Cultural Museum-Reserve'),
		'rights_kwargs': {},
	},
	{
		'idx': 104,
		'filename': 'Miracle of Saints Florus and Laurus icon (19th century) - Minsk Regional Museum.jpg',
		'description_en': 'Nineteenth-century painted icon depicting the Miracle of Saints Florus and Laurus with Archangel Michael and horses (Minsk Regional Museum of Local Lore).',
		'categories': ('Icons of Belarus', '19th-century icons', 'Icons of Florus and Laurus'),
		'rights_kwargs': {},
	},
	{
		'idx': 107,
		'filename': 'Nativity of Christ octagonal Old Believer icon (1790-1815) - Vetka Museum.jpg',
		'description_en': 'Octagonal painted icon of the Nativity of Christ, 1790-1815 (Vetka Museum of Old Believers and Belarusian Traditions named after F. R. Shkliarau).',
		'categories': ('Icons of Belarus', '18th-century icons', '19th-century icons', 'Vietka museum'),
		'rights_kwargs': {},
	},
	{
		'idx': 109,
		'filename': 'Saint Nicholas the Wonderworker painted icon (19th century) - Karelichy Museum.jpg',
		'description_en': 'Nineteenth-century painted wooden icon of Saint Nicholas the Wonderworker holding the open Gospel (Karelichy District Local Lore Museum).',
		'categories': ('Icons of Belarus', '19th-century icons', 'Icons of Saint Nicholas', 'Kareličy District'),
		'rights_kwargs': {},
	},
	{
		'idx': 126,
		'filename': 'Theotokos of the Burning Bush Neopalimaya Kupina icon (1850-1900) - Vetka Museum.jpg',
		'description_en': 'Second half of the 19th-century Vetka school painted icon "The Burning Bush" (Неопалимая Купина), frame cropped (Vetka Museum of Old Believers and Belarusian Traditions).',
		'categories': ('Icons of Belarus', '19th-century icons', 'Vietka museum'),
		'rights_kwargs': {},
	},
	{
		'idx': 130,
		'filename': 'Saint Barbara oil icon (18th century) - Polotsk Museum-Reserve.jpg',
		'description_en': 'Eighteenth-century Belarusian oil-painted icon of Saint Barbara holding chalice and sword, frame cropped (National Polotsk Historical and Cultural Museum-Reserve).',
		'categories': ('Icons of Belarus', '18th-century icons', 'Icons of Saint Barbara', 'Polack National Historical and Cultural Museum-Reserve'),
		'rights_kwargs': {},
	},
	{
		'idx': 161,
		'filename': 'Saint Alexander Nevsky painted icon (1892) - Orsha Museum.jpg',
		'description_en': 'Painted icon of Saint Alexander Nevsky, 1892, frame cropped (Orsha Museum Complex of History and Culture).',
		'categories': ('Icons of Belarus', '19th-century icons', 'Icons of Alexandr Nevsky', 'Orša'),
		'rights_kwargs': {},
	},
	{
		'idx': 163,
		'filename': 'Old Testament Holy Trinity painted icon (1850-1860) - Orsha Museum.jpg',
		'description_en': 'Painted icon of the Old Testament Holy Trinity, 1850-1860 (Orsha Museum Complex of History and Culture).',
		'categories': ('Icons of Belarus', '19th-century icons', 'Icons of the Holy Trinity', 'Orša'),
		'rights_kwargs': {},
	},
	{
		'idx': 171,
		'filename': 'Four-part icon with Mother of God, Saint Nicholas, and Saint George (19th century) - Klichau Museum.jpg',
		'description_en': 'Nineteenth-century Belarusian four-part painted icon featuring the Mother of God, Saint Nicholas, Saint George slaying the dragon, and three saints, rotated upright (Klichau Local Lore Museum).',
		'categories': ('Icons of Belarus', '19th-century icons', 'Icons of Saint Nicholas', 'Kličaŭ District'),
		'rights_kwargs': {},
	},
	{
		'idx': 174,
		'filename': 'Saint Pantaleon painted kovcheg icon (1870-1899) - Klichau Museum.jpg',
		'description_en': 'Late 19th-century Belarusian painted wooden kovcheg icon of Great Martyr Saint Pantaleon, rotated upright (Klichau Local Lore Museum).',
		'categories': ('Icons of Belarus', '19th-century icons', 'Icons of Saint Pantaleon', 'Kličaŭ District'),
		'rights_kwargs': {},
	},
]


def main() -> None:
	'''Dry-run or execute live uploads for Batch 45 with Commons verification.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		commons_site.login()

	meta_map = {
		m['idx']: m
		for m in json.loads(Path('downloads/batch45_zhivopis_candidates/candidates_meta.json').read_text(encoding='utf-8'))
	}
	receipts_path = Path('batch45_receipts.json')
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
		raise RuntimeError(f'Invalid categories in Batch 45: {bad_cats}')

	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for pos, item in enumerate(ITEMS, start=1):
		fname = item['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate filename in Batch 45: {fname}')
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

		img_path = Path(f"downloads/batch45_cropped/{item['idx']:03d}_cropped.jpg")
		if not img_path.exists():
			raise FileNotFoundError(f'Missing cropped image: {img_path}')
		img_bytes = img_path.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()

		wt = build_commons_wikitext(
			rec,
			dec,
			description_en=item['description_en'],
			categories=item['categories'],
			use_artwork_template=True,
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

		summary = f'Upload public domain 2D painting/icon from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
		print(f'BATCH 45 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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

	print(f'BATCH 45 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)
	if bad or redlinks:
		raise SystemExit(1)


if __name__ == '__main__':
	main()
