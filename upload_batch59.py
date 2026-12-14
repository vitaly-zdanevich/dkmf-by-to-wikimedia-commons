'''Upload Batch 59 (12 perceptual-dedup-verified unique historical bonds, banknotes, lottery tickets, paintings, and Horki photographs from dkmf.by).

Covers:
- 3 unique bonistika items from `batch59_bonistika_rem` (after skipping standard Imperial/Soviet/Reichsmark notes already on Commons in higher resolution):
  - 1934 Second Polish Republic 100 zloty State Bond (Lida Museum, PL_URAA_1996)
  - 1944 Czechoslovak Republic 5 korun liberation banknote reverse (955x480 px, higher resolution than existing Commons face, PD-RU-exempt)
  - 1986 BSSR Ministry of Finance 8 March Belarusian-language State Lottery Ticket (Orsha Museum, PD-BY-exempt)
- 7 genuinely missing-from-Commons paintings from `batch60_art_and_photos` (after `commons_dedup.py` excluded 42 NAMB/Polesie paintings already on Commons up to 4860x3161 px):
  - Jazep Drazdovic (1888-1954), "Dancer" (1927, tight-cropped canvas)
  - Yehuda Pen (1854-1937), "Self-Portrait" (1889), "Interpreters of the Talmud" (1935), and "Portrait of the Artist's Sister" (NHM Belarus, tight-cropped canvas)
  - Lev Kamenev (1833-1886), "Mountain Landscape"
  - Ivan Kramskoy (1837-1887), "Children in the Forest" (1887)
  - Alexei Stepanov (1858-1923), "Evening at the Estate"
- 2 pre-1901 Horki Agricultural Institute albumen photographs by Sigizmund Yurkovsky (1833-1901).

Supports `--dry-run`, SHA-1 deduplication, incremental receipts in `batch59_receipts.json`,
and a post-upload live Commons audit.
'''

import hashlib
import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from PIL import Image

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
	# --- 1. Unique Bonistika (3) ---
	{
		'pool': 'batch59_bonistika_rem',
		'idx': 35,
		'use_artwork': False,
		'filename': 'Second Polish Republic 100 zloty State Bond with coupon sheet (1934) - Lida Museum.jpg',
		'description_en': '1934 Second Polish Republic 100 złoty state bond ("Obligacja Rzeczypospolitej Polskiej") bearing the Polish eagle emblem and attached interest coupon sheet (Lida Historical and Art Museum).',
		'categories': ('Bonds', 'Documents of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'pool': 'batch59_bonistika_rem',
		'idx': 50,
		'use_artwork': False,
		'filename': 'Czechoslovak Republic 5 korun 1944 liberation banknote reverse - Klichau Museum.jpg',
		'description_en': 'Reverse of a 1944 Czechoslovak Republic 5 korun liberation banknote ("Republika Československá / Tato poukázka platí pět korun", series HP 664558), printed in the USSR for liberated Czechoslovakia (Klichaŭ District Museum of Local Lore).',
		'categories': ('Banknotes of Czechoslovakia', 'Banknotes of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'official_exempt_type': 'banknotes', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch59_bonistika_rem',
		'idx': 55,
		'use_artwork': False,
		'filename': 'BSSR Ministry of Finance 8 March 1986 Belarusian-language State Lottery Ticket - Orsha Museum.jpg',
		'description_en': '1986 official Byelorussian SSR Ministry of Finance Belarusian-language state cash-and-prize lottery ticket ("Грашова-рэчавая латарэя Міністэрства фінансаў БССР, 8 сакавіка 1986", 50 kopecks, draw 143, series 05862) (Museum Complex of History and Culture of Orshanshchyna).',
		'categories': ('Lottery tickets of the Soviet Union', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},

	# --- 2. Unique Paintings Missing from Commons (7) ---
	{
		'pool': 'batch60_art_and_photos',
		'idx': 7,
		'cropped_file': 'downloads/batch60_art_and_photos/cropped/007_zhivopis-tancovzchica.jpg',
		'use_artwork': True,
		'filename': 'Jazep Drazdovic - Dancer (Tancouscyca, 1927) - National Art Museum of Belarus.jpg',
		'description_en': '1927 painting "Dancer" ("Танцоўшчыца" / "Танцовщица") by Belarusian painter Jazep Drazdovič (1888-1954), signed "ЯДР" in the upper right, tight-cropped to the painted canvas (National Art Museum of the Republic of Belarus).',
		'categories': ('Jazep Drazdovič', 'Paintings in Belarus'),
		'rights_kwargs': {'author_death_year': 1954},
	},
	{
		'pool': 'batch60_art_and_photos',
		'idx': 30,
		'use_artwork': True,
		'filename': 'Yehuda Pen - Self-Portrait (1889) - National Art Museum of Belarus.jpg',
		'description_en': '1889 self-portrait oil painting ("Автопортрет") by painter Yehuda Pen (Yury Pen, 1854-1937) holding a brush (National Art Museum of the Republic of Belarus).',
		'categories': ('Yury Pen', 'Paintings in Belarus'),
		'rights_kwargs': {'author_death_year': 1937},
	},
	{
		'pool': 'batch60_art_and_photos',
		'idx': 33,
		'use_artwork': True,
		'filename': 'Yehuda Pen - Interpreters of the Talmud (1935) - National Art Museum of Belarus.jpg',
		'description_en': '1935 oil painting "Interpreters of the Talmud" ("Толкователи Талмуда") by Belarusian Jewish painter Yehuda Pen (Yury Pen, 1854-1937) (National Art Museum of the Republic of Belarus).',
		'categories': ('Yury Pen', 'Paintings in Belarus'),
		'rights_kwargs': {'author_death_year': 1937},
	},
	{
		'pool': 'batch60_art_and_photos',
		'idx': 35,
		'cropped_file': 'downloads/batch60_art_and_photos/cropped/035_zhivaps-partret-sjastri-mastaka.jpg',
		'use_artwork': True,
		'filename': 'Yehuda Pen - Portrait of the Artist Sister - NHM Belarus.jpg',
		'description_en': 'Oil portrait "Portrait of the Artist\'s Sister" ("Партрэт сястры мастака") by Yehuda Pen (Yury Pen, 1854-1937), signed "Ю. Пэн" at lower right, tight-cropped to the painted canvas (National Historical Museum of the Republic of Belarus).',
		'categories': ('Yury Pen', 'Paintings in Belarus'),
		'rights_kwargs': {'force_year': 1930, 'author_death_year': 1937},
	},
	{
		'pool': 'batch60_art_and_photos',
		'idx': 13,
		'use_artwork': True,
		'filename': 'Lev Kamenev - Mountain Landscape - National Art Museum of Belarus.jpg',
		'description_en': '19th-century oil landscape painting "Mountain Landscape" ("Горный пейзаж") by Russian landscape painter Lev Lvovich Kamenev (1833-1886) (National Art Museum of the Republic of Belarus).',
		'categories': ('Lev Kamenev', 'Paintings in Belarus'),
		'rights_kwargs': {'force_year': 1875, 'author_death_year': 1886},
	},
	{
		'pool': 'batch60_art_and_photos',
		'idx': 16,
		'use_artwork': True,
		'filename': 'Ivan Kramskoy - Children in the Forest (1887) - National Art Museum of Belarus.jpg',
		'description_en': '1887 oil painting "Children in the Forest" ("Дети в лесу") by Russian painter Ivan Nikolaevich Kramskoy (1837-1887) (National Art Museum of the Republic of Belarus).',
		'categories': ('Paintings by Ivan Kramskoy', 'Paintings in Belarus'),
		'rights_kwargs': {'author_death_year': 1887},
	},
	{
		'pool': 'batch60_art_and_photos',
		'idx': 46,
		'use_artwork': True,
		'filename': 'Alexei Stepanov - Evening at the Estate - National Art Museum of Belarus.jpg',
		'description_en': 'Oil painting "Evening at the Estate" ("Вечер в усадьбе") by Russian painter Alexei Stepanovich Stepanov (1858-1923) (National Art Museum of the Republic of Belarus).',
		'categories': ('Alexei Stepanov', 'Paintings in Belarus'),
		'rights_kwargs': {'force_year': 1895, 'author_death_year': 1923},
	},

	# --- 3. Pre-1901 Horki Agricultural Institute Photographs by Sigizmund Yurkovsky (2) ---
	{
		'pool': 'batch60_art_and_photos',
		'idx': 68,
		'use_artwork': False,
		'filename': 'Horki Agricultural Institute Directors Wing photograph by Sigizmund Yurkovsky (pre-1901) - Horki Museum.jpg',
		'description_en': 'Late 19th-century mounted albumen photograph titled "Горки. Директорскій флигель" depicting the Director\'s Wing of the Horki Agricultural Institute, photographed by Belarusian photographic pioneer Sigizmund Yurkovsky (1833-1901) (Horki District Historical and Ethnographic Museum).',
		'categories': ('Horki',),
		'rights_kwargs': {'force_year': 1900, 'author_death_year': 1901},
	},
	{
		'pool': 'batch60_art_and_photos',
		'idx': 69,
		'use_artwork': False,
		'filename': 'Horki Agricultural Institute Ivanovo Estate Farm photograph by Sigizmund Yurkovsky (pre-1901) - Horki Museum.jpg',
		'description_en': 'Late 19th-century mounted albumen photograph titled "Горки. Фольварокъ Иваново" depicting the experimental Ivanovo Estate farm of the Horki Agricultural Institute with sheep and farm buildings, photographed by Sigizmund Yurkovsky (1833-1901) (Horki District Historical and Ethnographic Museum).',
		'categories': ('Horki',),
		'rights_kwargs': {'force_year': 1900, 'author_death_year': 1901},
	},
]


def main() -> None:
	'''Dry-run or upload Batch 59 to Wikimedia Commons with SHA-1 dedup and live audit.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	pools: dict[str, dict[int, dict[str, Any]]] = {}
	for pname in ('batch59_bonistika_rem', 'batch60_art_and_photos'):
		pools[pname] = {
			m['idx']: m
			for m in json.loads(Path(f'downloads/{pname}/candidates_meta.json').read_text(encoding='utf-8'))
		}

	commons_site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		commons_site.login()

	all_cats = sorted({c for item in ITEMS for c in item['categories']} | {DKMF_COMMON_CATEGORY})
	missing_cats: list[str] = []
	for i in range(0, len(all_cats), 40):
		chunk = [f'Category:{c}' for c in all_cats[i:i + 40]]
		res = commons_site.simple_request(action='query', titles='|'.join(chunk)).submit()
		for p in res['query']['pages'].values():
			if 'missing' in p:
				missing_cats.append(p['title'])
	if missing_cats:
		raise RuntimeError(f'Missing Commons categories before upload: {missing_cats}')

	receipts_path = Path('batch59_receipts.json')
	receipts: list[dict[str, Any]] = (
		json.loads(receipts_path.read_text(encoding='utf-8')) if receipts_path.exists() else []
	)
	done_keys = {(r.get('pool'), r.get('idx')) for r in receipts if r.get('status') in ('uploaded', 'duplicate_sha1')}

	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for pos, item in enumerate(ITEMS, 1):
		fname = item['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate target filename in ITEMS: {fname}')
		seen_filenames.add(fname)

		key = (item['pool'], item['idx'])
		if not dry_run and key in done_keys:
			print(f'[{pos}/{total}] Already done: {key} {fname}', flush=True)
			continue

		m = pools[item['pool']][item['idx']]
		raw_copy = dict(m['raw'])
		rkwargs = dict(item['rights_kwargs'])
		force_year = rkwargs.pop('force_year', None)
		if force_year is not None:
			raw_copy['CreatingTimes'] = [{'StartYear': force_year, 'EndYear': force_year, 'IsSupposably': False, 'PeriodString': f'{force_year} г.'}]
		rec = parse_exhibit_json(raw_copy)
		death_yr = rkwargs.pop('author_death_year', None)
		if death_yr is not None and rec.authors:
			rkwargs['author_death_years'] = {a: death_yr for a in rec.authors}

		dec = rights.evaluate_rights(
			rec,
			visual_2d_verified=True,
			current_year=2026,
			**rkwargs,
		)
		if not dec.eligible:
			raise RuntimeError(f'Item {key} ({fname}) rejected by rights gate: {dec.reason}')

		img_path = Path(item.get('cropped_file') or m['file'])
		if not img_path.exists():
			raise FileNotFoundError(f'Missing image file: {img_path}')
		with Image.open(img_path) as im:
			w, h = im.size
		img_bytes = img_path.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()
		dims_tag = f'{w}x{h} px'

		wt = build_commons_wikitext(
			rec,
			dec,
			description_en=item['description_en'],
			categories=item['categories'],
			use_artwork_template=bool(item.get('use_artwork')),
			image_url=rec.image_urls[0],
		)

		if dry_run:
			tag = dec.license_wikitext.replace('\n', ' + ')
			print(f'[{pos}/{total}] DRY-RUN OK: {key} ({dims_tag}) {fname} | {tag}', flush=True)
			continue

		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{pos}/{total}] SKIP dup SHA-1 {key}: {dups}', flush=True)
			receipts.append({
				'pool': item['pool'],
				'slug': rec.slug,
				'idx': item['idx'],
				'status': 'duplicate_sha1',
				'existing': dups,
				'sha1': sha1_hex,
				'source_url': rec.detail_url,
			})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			continue

		summary = f'Upload public domain 2D artwork/bonistika/historical photo ({dims_tag}) from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
		result = upload_to_commons(
			local_path=img_path,
			target_filename=fname,
			wikitext=wt,
			summary=summary,
		)
		if result['sha1'].lower() != sha1_hex.lower() or result['size'] != len(img_bytes):
			raise RuntimeError(f'Post-upload verification mismatch for {key}: {result}')

		receipts.append({
			'pool': item['pool'],
			'slug': rec.slug,
			'idx': item['idx'],
			'status': 'uploaded',
			'commons_title': result['title'],
			'commons_url': result['url'],
			'sha1': sha1_hex,
			'bytes': len(img_bytes),
			'width': w,
			'height': h,
			'license': dec.license_wikitext,
			'source_url': rec.detail_url,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{pos}/{total}] UPLOADED {result["title"]}', flush=True)
		time.sleep(0.5)

	if dry_run:
		print(f'BATCH 59 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
	print(f'BATCH 59 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
