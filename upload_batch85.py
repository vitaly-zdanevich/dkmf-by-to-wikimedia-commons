'''Upload Batch 85 (10 visually verified flat 2D pre-1931 Belarusian/Soviet press issues & anonymous historical photographs, including 1500x2065 Adam Bahdanovic 1926).

Includes:
- Pre-1931 Belarusian and Soviet periodicals (6 files across 4 exhibits, all in
  Wikidata-linked periodical categories):
  - Nasha Niva No. 35 (1910, front page featuring Mir Castle; Category:Nasha Niva).
  - Nasa Niwa Lacinka issues No. 1 and No. 35 (1912, 2 files; Category:Nasha Niva).
  - Bielaruskaja krynica Lacinka issues incl. Zorka supplement (Vilnia, 1926,
    2 files; Category:Biełaruskaja krynica).
  - Rabotnitsa No. 9 cover (USSR, 1927; Category:Rabotnitsa <-> Q7278804).
- Pre-1931 genuinely anonymous historical photographs (4 exhibits, verified
  free of studio/photographer signatures):
  - 1500x2065 px autographed studio portrait of Adam Jahoravic Bahdanovic
    (1862-1940, father of Maksim Bahdanovic), dated 13 Oct 1926 (RSFSR).
  - 1918 Orthodox Easter service in Preussisch Holland (Goljand) German WWI POW
    camp (German Empire).
  - 1928 group photograph of Belarusian writers (Uladzimir Dubouka, Ales Hurlo,
    Kuzma Corny, Ales Dudar, Jazep Pusca, Ales Jakimovic) with soldiers of the
    Belarusian Military District (BSSR).
  - 1929 portrait of actors Kanstancin Bylyc, Viktar Dziadziuska, and B. Busiel
    of Uladzislau Halubok's Belarusian State Travelling Theatre (BSSR).

Supports `--dry-run`, SHA-1 deduplication, cached perceptual Commons higher-res
deduplication, incremental receipts in `batch85_receipts.json`, and a post-upload
live Commons audit.
'''

import hashlib
import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from PIL import Image

from commons_dedup import find_commons_higher_res_matches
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
	# --- 1. Pre-1931 Press & Periodicals (6 files across 4 exhibits) ---
	{
		'key': 'gazeta-nasha-nva-53#p2',
		'slug': 'gazeta-nasha-nva-53',
		'meta_src': 'downloads/batch85_press_brochures/meta.json',
		'file': 'downloads/batch85_press_brochures/01_gazeta-nasha-nva-53_p2.jpg',
		'file_index': 1,
		'filename': 'Nasha Niva Belarusian weekly No. 35 front page with Mir Castle (Vilnia, 1910) - Minsk Regional Museum.jpg',
		'description_en': 'Front page spread of the Belarusian weekly newspaper "Nasha Niva" (Year V, No. 35, 26 August 1910, Vilnia) featuring an illustration of Mir Castle (Minsk Regional Local History Museum).',
		'categories': ('Nasha Niva', 'Belarusian-language newspapers', '1910 in Belarus'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'BY'},
		'dedup_queries': ('Наша Ніва 1910 35 Мірскі замак',),
		'dedup_categories': ('Nasha Niva',),
	},
	{
		'key': 'gazeta-nasa-niwa-35#p2',
		'slug': 'gazeta-nasa-niwa-35',
		'meta_src': 'downloads/batch85_press_brochures/meta.json',
		'file': 'downloads/batch85_press_brochures/02_gazeta-nasa-niwa-35_p2.jpg',
		'file_index': 1,
		'filename': 'Nasa Niwa Belarusian Lacinka weekly No. 1 front page (Vilnia, 1912) - Minsk Regional Museum.jpg',
		'description_en': 'Front page of the Belarusian Latin-script (Lacinka) edition of "Nasa Niwa" (No. 1, 1912, Vilnia; Minsk Regional Local History Museum).',
		'categories': ('Nasha Niva', 'Belarusian-language newspapers', '1912 in Belarus'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'BY'},
		'dedup_queries': ('Nasa Niwa 1912 1',),
		'dedup_categories': ('Nasha Niva',),
	},
	{
		'key': 'gazeta-nasa-niwa-35#p3',
		'slug': 'gazeta-nasa-niwa-35',
		'meta_src': 'downloads/batch85_press_brochures/meta.json',
		'file': 'downloads/batch85_press_brochures/02_gazeta-nasa-niwa-35_p3.jpg',
		'file_index': 2,
		'filename': 'Nasa Niwa Belarusian Lacinka weekly No. 35 spread (Vilnia, 1912) - Minsk Regional Museum.jpg',
		'description_en': 'Open spread including No. 35 of the Belarusian Latin-script (Lacinka) edition of "Nasa Niwa" (1912, Vilnia; Minsk Regional Local History Museum).',
		'categories': ('Nasha Niva', 'Belarusian-language newspapers', '1912 in Belarus'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'BY'},
		'dedup_queries': ('Nasa Niwa 1912 35',),
		'dedup_categories': ('Nasha Niva',),
	},
	{
		'key': 'gazeta-ielaruskaja-krynica-2#p2',
		'slug': 'gazeta-ielaruskaja-krynica-2',
		'meta_src': 'downloads/batch85_press_brochures/meta.json',
		'file': 'downloads/batch85_press_brochures/03_gazeta-ielaruskaja-krynica-2_p2.jpg',
		'file_index': 1,
		'filename': 'Bielaruskaja krynica New Year issue No. 1 front page (Vilnia, 1926) - Minsk Regional Museum.jpg',
		'description_en': 'Front page of the Belarusian Latin-script weekly newspaper "Bielaruskaja krynica" (No. 1, January 1926, Vilnia, Second Polish Republic) with New Year greeting "Z Novym Hodam! Z Novym Scasciem!" (Minsk Regional Local History Museum).',
		'categories': ('Biełaruskaja krynica', 'Belarusian-language newspapers', '1926 in Poland', 'Vilnius in the 1920s'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'EU'},
		'dedup_queries': ('Bielaruskaja krynica 1926 1',),
		'dedup_categories': ('Biełaruskaja krynica',),
	},
	{
		'key': 'gazeta-ielaruskaja-krynica-2#p3',
		'slug': 'gazeta-ielaruskaja-krynica-2',
		'meta_src': 'downloads/batch85_press_brochures/meta.json',
		'file': 'downloads/batch85_press_brochures/03_gazeta-ielaruskaja-krynica-2_p3.jpg',
		'file_index': 2,
		'filename': 'Bielaruskaja krynica and Zorka childrens supplement spread (Vilnia, 1926) - Minsk Regional Museum.jpg',
		'description_en': 'Open spread of the 1926 Vilnia weekly "Bielaruskaja krynica" showing issue No. 2 of its illustrated Belarusian children\'s supplement "Zorka" alongside a main newspaper front page (Minsk Regional Local History Museum).',
		'categories': ('Biełaruskaja krynica', 'Belarusian-language newspapers', '1926 in Poland', 'Vilnius in the 1920s'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'EU'},
		'dedup_queries': ('Bielaruskaja krynica Zorka 1926',),
		'dedup_categories': ('Biełaruskaja krynica',),
	},
	{
		'key': 'zhurnal-rabotnica#p2',
		'slug': 'zhurnal-rabotnica',
		'meta_src': 'downloads/batch85_press_brochures/meta.json',
		'file': 'downloads/batch85_press_brochures/07_zhurnal-rabotnica_p2.jpg',
		'file_index': 1,
		'filename': 'Rabotnitsa Soviet womens magazine No. 9 front cover (1927) - Belarus Museum.jpg',
		'description_en': 'Photographic front cover of the Soviet women\'s magazine "Rabotnitsa" ("Работница", Issue No. 9, 1927; State Catalog of the Museum Fund of Belarus).',
		'categories': ('Rabotnitsa', 'Magazines of the Soviet Union', 'Russian-language magazines', '1927 in the Soviet Union'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'RU'},
		'dedup_queries': ('Работница 1927 9',),
		'dedup_categories': ('Rabotnitsa',),
	},
	# --- 2. Pre-1931 Anonymous Historical Photographs (4 exhibits) ---
	{
		'key': 'fotografija-pasha-1918-g-v-lagere-voennoplennih-goljand#p1',
		'slug': 'fotografija-pasha-1918-g-v-lagere-voennoplennih-goljand',
		'meta_src': 'downloads/batch85_anon_photos/meta.json',
		'file': 'downloads/batch85_anon_photos/10_fotografija-pasha-1918-g-v-l_p1.jpg',
		'file_index': 0,
		'filename': 'Orthodox Easter service at Preussisch Holland WWI POW camp (1918) - Pruzany Palacyk Museum.jpg',
		'description_en': 'Horizontal photograph of a large crowd of prisoners of war gathered in a circle around an Orthodox priest holding a cross during Easter 1918 service in the Preussisch Holland (Goljand) POW camp in Germany (Pruzany Palacyk Estate Museum).',
		'categories': ('1918 in Germany',),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'EU'},
		'dedup_queries': ('Пасха 1918 лагерь военнопленных Голянд',),
		'dedup_categories': (),
	},
	{
		'key': 'fatagrafja-bagdanovch-adam-jagoravch-6#p1',
		'slug': 'fatagrafja-bagdanovch-adam-jagoravch-6',
		'meta_src': 'downloads/batch85_anon_photos/meta.json',
		'file': 'downloads/batch85_anon_photos/13_fatagrafja-bagdanovch-adam-j_p1.jpg',
		'file_index': 0,
		'filename': 'Adam Bahdanovic seated portrait autographed 13 Oct 1926 (Yaroslavl) - Maksim Bahdanovic Museum.jpg',
		'description_en': 'High-resolution mounted studio portrait of Belarusian ethnographer, historian, and folklorist Adam Jahoravic Bahdanovic (1862-1940), father of poet Maksim Bahdanovic, seated in an armchair in a white suit, bearing his autograph and date "13/X 26 g." on the mount (Yaroslavl, RSFSR, 1926; Maksim Bahdanovic Literary Museum).',
		'categories': ('Adam Bahdanovich', 'Yaroslavl', '1926 in Russia'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'RU'},
		'dedup_queries': ('Адам Багдановіч 1926', 'Adam Bahdanovich 1926'),
		'dedup_categories': ('Adam Bahdanovich',),
	},
	{
		'key': 'fatagrafja-grupa-belaruskh-psmennka-sjarod-vona-belaruskaji-vaennaji-akrug#p1',
		'slug': 'fatagrafja-grupa-belaruskh-psmennka-sjarod-vona-belaruskaji-vaennaji-akrug',
		'meta_src': 'downloads/batch85_anon_photos/meta.json',
		'file': 'downloads/batch85_anon_photos/15_fatagrafja-grupa-belaruskh-p_p1.jpg',
		'file_index': 0,
		'filename': 'Belarusian writers Dubouka Corny Dudar Pusca with Belarusian Military District soldiers (1928) - Minsk Regional Museum.jpg',
		'description_en': 'Mounted 1928 group photograph of Belarusian writers among soldiers of the Belarusian Military District: front row includes Uladzimir Dubouka (3rd from left), Ales Hurlo (4th), and Kuzma Corny (6th); second row includes Ales Dudar (2nd), Jazep Pusca (5th), and Ales Jakimovic (9th) (Minsk Regional Local History Museum).',
		'categories': ('Uladzimir Duboŭka', 'Kuźma Čorny', 'Jazep Pušča', 'Writers from Belarus', 'Red Army', '1928 in Belarus'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'BY'},
		'dedup_queries': ('Дубоўка Чорны Дудар Пушча 1928',),
		'dedup_categories': ('Uladzimir Duboŭka', 'Kuźma Čorny'),
	},
	{
		'key': 'kbilich-vdedjushka-bbusel#p1',
		'slug': 'kbilich-vdedjushka-bbusel',
		'meta_src': 'downloads/batch85_anon_photos/meta.json',
		'file': 'downloads/batch85_anon_photos/16_kbilich-vdedjushka-bbusel_p1.jpg',
		'file_index': 0,
		'filename': 'Actors Kanstancin Bylyc Viktar Dziadziuska and B. Busiel of Belarusian State Travelling Theatre (1929) - Theatre Museum of Belarus.jpg',
		'description_en': 'Group portrait inscribed "Masckom Bielar. Dziarz. V. Teatra" depicting actors Kanstancin Bylyc, Viktar Dziadziuska, and B. Busiel of the Belarusian State Travelling Theatre directed by Uladzislau Halubok in 1929 (State Museum of the History of Theatrical and Musical Culture of Belarus).',
		'categories': ('Theatre of Belarus', '1929 in Belarus'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'BY'},
		'dedup_queries': ('Былич Дедюшка Бусел 1929',),
		'dedup_categories': ('Theatre of Belarus',),
	},
]


def main() -> None:
	'''Validate, deduplicate, upload, and live-audit Batch 85 items.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))

	import pywikibot

	pywikibot.config.usernames['commons']['commons'] = 'Vitaly Zdanevich'
	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	meta_cache: dict[str, dict[str, Any]] = {}
	for src in {it['meta_src'] for it in ITEMS}:
		meta_cache[src] = {m['slug']: m for m in json.loads(Path(src).read_text(encoding='utf-8'))}

	all_cats = sorted({f'Category:{c}' for it in ITEMS for c in it['categories']} | {f'Category:{DKMF_COMMON_CATEGORY}'})
	missing_or_bad: list[str] = []
	for i in range(0, len(all_cats), 40):
		chunk = all_cats[i:i + 40]
		res = commons_site.simple_request(
			action='query',
			titles='|'.join(chunk),
			prop='templates|info',
			tltemplates='Template:Category redirect',
			tllimit='max',
		).submit()
		for p in res.get('query', {}).get('pages', {}).values():
			t = p.get('title', '')
			if 'missing' in p:
				missing_or_bad.append(f'MISSING: {t}')
			elif p.get('templates'):
				missing_or_bad.append(f'SOFT_REDIR: {t}')
			elif 'redirect' in p:
				missing_or_bad.append(f'HARD_REDIR: {t}')
	if missing_or_bad:
		raise RuntimeError('Category validation errors:\n' + '\n'.join(missing_or_bad))

	receipts_path = Path('batch85_receipts.json')
	receipts: list[dict[str, Any]] = (
		json.loads(receipts_path.read_text(encoding='utf-8'))
		if receipts_path.exists() and not dry_run
		else []
	)
	done_keys = {r.get('key', r['slug']) for r in receipts}
	dedup_cache: dict[str, Any] = {}
	seen_filenames: set[str] = set()
	total = len(ITEMS)

	for pos, item in enumerate(ITEMS, 1):
		key = item['key']
		slug = item['slug']
		fname = item['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate target filename: {fname}')
		seen_filenames.add(fname)
		if len(fname.encode('utf-8')) > 235:
			raise ValueError(f'Filename too long: {fname}')

		m = meta_cache[item['meta_src']][slug]
		rec = parse_exhibit_json(dict(m['raw']))

		if not dry_run and key in done_keys:
			print(f'[{pos}/{total}] SKIP already processed {key}', flush=True)
			continue

		dec = rights.evaluate_rights(
			rec,
			visual_2d_verified=True,
			current_year=2026,
			**item['rights_kwargs'],
		)
		if not dec.eligible:
			raise RuntimeError(f'Rights blocked {key}: {dec.reason}')

		fpath = Path(item['file'])
		if not fpath.exists():
			raise FileNotFoundError(f'Missing image file for {key}: {fpath}')
		img_bytes = fpath.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()
		with Image.open(fpath) as im:
			img_w, img_h = im.size
		dims_tag = f'{img_w}x{img_h} px'

		file_idx = int(item.get('file_index', 0))
		all_files = m.get('all_files', [])
		img_url = all_files[file_idx]['url'] if file_idx < len(all_files) else (rec.image_urls[0] if rec.image_urls else '')

		wt = build_commons_wikitext(
			rec,
			dec,
			description_en=item['description_en'],
			categories=item['categories'],
			use_artwork_template=False,
			image_url=img_url,
		)
		if f'[[Category:{DKMF_COMMON_CATEGORY}]]' not in wt:
			raise RuntimeError(f'Missing shared category for {key}')

		if dry_run:
			tag = dec.license_wikitext.replace('\n', ' + ')
			print(f'[{pos}/{total}] DRY-RUN OK: ({dims_tag}) {fname} | {tag}', flush=True)
			continue

		if item.get('dedup_queries') or item.get('dedup_categories'):
			matches = find_commons_higher_res_matches(
				commons_site,
				fpath,
				search_queries=item.get('dedup_queries', ()),
				categories=item.get('dedup_categories', ()),
				max_hamming=10,
				cache=dedup_cache,
			)
			if matches:
				top = matches[0]
				print(
					f'[{pos}/{total}] SKIP higher/equal-res exists {key}: '
					f'{top["title"]} ({top["width"]}x{top["height"]}, d={top["hamming"]})',
					flush=True,
				)
				receipts.append({
					'key': key,
					'slug': slug,
					'status': 'commons_higher_res_exists',
					'existing_title': top['title'],
					'existing_width': top['width'],
					'existing_height': top['height'],
					'hamming': top['hamming'],
					'local_width': img_w,
					'local_height': img_h,
					'source_url': rec.detail_url,
				})
				receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
				continue

		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{pos}/{total}] SKIP dup SHA-1 {key}: {dups}', flush=True)
			receipts.append({
				'key': key,
				'slug': slug,
				'status': 'duplicate_sha1',
				'existing': dups,
				'sha1': sha1_hex,
				'source_url': rec.detail_url,
			})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			continue

		summary = f'Upload public domain 2D museum artifact ({dims_tag}) from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
		result = upload_to_commons(
			local_path=fpath,
			target_filename=fname,
			wikitext=wt,
			summary=summary,
		)
		if result['sha1'].lower() != sha1_hex.lower() or result['size'] != len(img_bytes):
			raise RuntimeError(f'Post-upload verification mismatch for {key}: {result}')

		receipts.append({
			'key': key,
			'slug': slug,
			'status': 'uploaded',
			'commons_title': result['title'],
			'commons_url': result['url'],
			'sha1': sha1_hex,
			'bytes': len(img_bytes),
			'width': img_w,
			'height': img_h,
			'license': dec.license_wikitext,
			'source_url': rec.detail_url,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{pos}/{total}] UPLOADED {result["title"]} ({dims_tag})', flush=True)
		time.sleep(0.5)

	if dry_run:
		print(f'BATCH 85 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
	print(f'BATCH 85 LIVE AUDIT: uploaded={len(uploaded_titles)}/{total} warnings={len(bad)} redlinks={len(redlinks)}', flush=True)
	if bad or redlinks:
		print('BAD:', bad, 'REDLINKS:', redlinks, flush=True)
		sys.exit(1)


if __name__ == '__main__':
	main()
