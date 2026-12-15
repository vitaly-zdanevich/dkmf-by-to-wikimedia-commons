'''Upload Batch 73 (15 visually verified pre-1931 Belarusian historical photographs, 1916-1929, from dkmf.by).

Covers:
- 4 World War I Eastern Front photographs in Belarus (1916-1917):
  - 1916 Officers of the 217th Kovrov Infantry Regiment celebrating Easter in forest (1024x768)
  - 1916 Epidemic hospital laundry and boiler cart in Maladziečna
  - 25 April - 7 May 1917 Delegates of the 1st Army Congress of the 2nd Army of the Western Front
  - June-August 1917 Military medical orderly I. P. Nikitin of the 133rd Infantry Division (1080x1337)
- 11 early BSSR / Russian Civil War & Soviet Border Troops photographs (1918-1929):
  - 1918-1922 Four soldiers beside Maxim M1910 machine gun & 1921 Red Army group portrait
  - 1923 Three high-resolution portraits of Commissar Ilya Kuzmich Naumov of the 13th Separate
    Border Battalion (Kojdanaŭ) showing budenovka, collar insignia "13.О.П.Б." & sleeve patches
    (1122x1690, 1027x1644, 1141x1692)
  - 1926 Orša Pioneer detachment, Čavusy Pioneers with Red Army soldiers, and Čavusy District
    Conference of Peasant Women
  - 7 November 1928 Mass public rally on Market Square in Lubań with wooden town shopfronts
    (2396x1694)
  - 1928 2nd Kojdanaŭ District Conference of Worker-Peasant Correspondents (Rabselkors)
  - 1920-1929 Officers and soldiers of the 11th Border Detachment (1746x1177)

Supports `--dry-run`, SHA-1 deduplication, cached perceptual Commons higher-res
deduplication, incremental receipts in `batch73_receipts.json`, and a post-upload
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
	# --- 1. World War I Eastern Front Photographs in Belarus (4) ---
	{
		'pool': 'batch73',
		'idx': 1,
		'filename': 'Officers of the 217th Kovrov Infantry Regiment celebrating Easter in forest (1916) - Viliejka Museum.jpg',
		'description_en': 'World War I Eastern Front photograph inscribed "Офицеры 217-го Ковровского [полка]" showing Imperial Russian Army officers seated along a white-clothed forest banquet table with Easter kulichi in 1916 (Viliejka Regional Museum of Local Lore).',
		'categories': ('Imperial Russian Army', 'Eastern Front theatre of World War I', '1916 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('217-го пехотного Ковровского полка 1916',),
		'dedup_categories': ('Imperial Russian Army',),
	},
	{
		'pool': 'batch73',
		'idx': 2,
		'filename': 'Laundry and water cart at WWI epidemic hospital in Maladziecna (1916) - Minsk Regional Museum.jpg',
		'description_en': 'World War I photograph showing female hospital staff and a horse-drawn barrel water cart outside the timber laundry building of the epidemic hospital in Maladziečna (Molodechno, 1916; Minsk Regional Museum of Local Lore).',
		'categories': ('History of Maladziečna', 'Maladziečna', 'Hospitals in Belarus', 'Eastern Front theatre of World War I', '1916 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Прачечная больнице Молодечно 1916',),
		'dedup_categories': ('History of Maladziečna',),
	},
	{
		'pool': 'batch73',
		'idx': 4,
		'filename': 'Delegates of the 1st Army Congress of the 2nd Army of the Western Front (25 April - 7 May 1917) - Niasviz Museum.jpg',
		'description_en': 'Group photograph inscribed "I-й АРМЕЙСКІЙ СЪѢЗДЪ II-й АРМІИ. СЪ 25-го АПРѢЛЯ ПО 7-е МАЯ 1917-го ГОДА." showing roughly one hundred delegates of the 1st Army Congress of the Russian 2nd Army of the Western Front following the February Revolution (April-May 1917; Niasviž Historical and Local Lore Museum).',
		'categories': ('Imperial Russian Army', 'Eastern Front theatre of World War I', 'History of Niasviž', '1917 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('I-го армейского съезда II армии 1917',),
		'dedup_categories': ('Imperial Russian Army',),
	},
	{
		'pool': 'batch73',
		'idx': 6,
		'filename': 'Military medical orderly I P Nikitin of the 133rd Infantry Division (1917) - Viliejka Museum.jpg',
		'description_en': 'Studio portrait of Imperial Russian Army military feldsher (medical orderly) I. P. Nikitin of the 133rd Infantry Division (20th Army Corps) seated beside his peaked field cap on the Western Front (June-August 1917; Viliejka Regional Museum of Local Lore).',
		'categories': ('Imperial Russian Army', 'Eastern Front theatre of World War I', '1917 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Никитин 133-й пехотной дивизии 1917',),
		'dedup_categories': ('Imperial Russian Army',),
	},

	# --- 2. Early BSSR, Civil War & Soviet Border Troops Photographs (11) ---
	{
		'pool': 'batch73',
		'idx': 7,
		'filename': 'Group of Red Army soldiers during the Russian Civil War (1921) - Minsk Regional Museum.jpg',
		'description_en': 'Group portrait of nine Red Army soldiers in gymnasterka tunics, peaked caps, and fur papakha during the Russian Civil War period (1921; Minsk Regional Museum of Local Lore).',
		'categories': ('Red Army', 'Civil war of Russia', '1921 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Группа бойцов Красной Армии 1921',),
		'dedup_categories': ('Red Army',),
	},
	{
		'pool': 'batch73',
		'idx': 18,
		'filename': 'Four soldiers beside a Maxim M1910 machine gun (1918-1922) - Minsk Regional Museum.jpg',
		'description_en': 'Group photograph showing four soldiers (left to right: F. Biriuk, F. Cycienia, A. Cycienia, Ja. Suščenia) standing behind a wheeled Maxim M1910 heavy machine gun during the 1918-1922 Civil War period (Minsk Regional Museum of Local Lore).',
		'categories': ('Civil war of Russia', 'Maxim M1910', '1922 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('пулемет образца 1910 года Молодечно',),
		'dedup_categories': ('Maxim M1910',),
	},
	{
		'pool': 'batch73',
		'idx': 15,
		'filename': 'Commissar Ilya Kuzmich Naumov of the Kojdanau Border Battalion portrait (1923) - Dziarzynsk Museum.jpg',
		'description_en': 'Portrait photograph of Ilya Kuzmich Naumov, military commissar of the Kojdanaŭ (Dziaržynsk) Border Battalion, seated in early Soviet Border Troops uniform (1923; Dziaržynsk Regional Museum of History and Local Lore).',
		'categories': ('Soviet Border Troops', 'History of Dziaržynsk', 'Dziaržynsk', '1923 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Наумов Илья Кузьмич Койдановского 1923',),
		'dedup_categories': ('Soviet Border Troops',),
	},
	{
		'pool': 'batch73',
		'idx': 16,
		'filename': 'Commissar Ilya Kuzmich Naumov of the 13th Border Battalion in tunic with sleeve emblem (1923) - Dziarzynsk Museum.jpg',
		'description_en': 'Half-length studio portrait of Commissar Ilya Kuzmich Naumov of the 13th Separate Border Battalion wearing an early Red Army / OGPU border guard tunic with chest razgovory and sleeve emblem (1923; Dziaržynsk Regional Museum of History and Local Lore).',
		'categories': ('Soviet Border Troops', 'History of Dziaržynsk', 'Dziaržynsk', '1923 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Наумов 13-го пограничного батальона 1923',),
		'dedup_categories': ('Soviet Border Troops',),
	},
	{
		'pool': 'batch73',
		'idx': 17,
		'filename': 'Commissar Ilya Kuzmich Naumov in budenovka and greatcoat of 13th Separate Border Battalion (1923) - Dziarzynsk Museum.jpg',
		'description_en': 'Half-length studio portrait of Commissar Ilya Kuzmich Naumov wearing a pointed budenovka helmet and belted greatcoat with collar insignia "13.О.П.Б." (13th Separate Border Battalion, Kojdanaŭ), sleeve emblem, and rank chevrons (1923; Dziaržynsk Regional Museum of History and Local Lore).',
		'categories': ('Soviet Border Troops', 'History of Dziaržynsk', 'Dziaržynsk', '1923 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Наумов 13 ОПБ 1923',),
		'dedup_categories': ('Soviet Border Troops',),
	},
	{
		'pool': 'batch73',
		'idx': 9,
		'filename': 'Orsa Young Pioneer detachment with leader M S Yelis (1926) - Orsa Museum.jpg',
		'description_en': 'Group photograph of an early Young Pioneer detachment in Orša led by Mikhail Savelyevich Yeliš in 1926 (Museum Complex of History and Culture of Oršanyščyna).',
		'categories': ('Orša', '1926 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Пионерский отряд Орша 1926',),
		'dedup_categories': ('Orša',),
	},
	{
		'pool': 'batch73',
		'idx': 10,
		'filename': 'Cavusy Young Pioneers visiting Red Army garrison regiment (1926) - Cavusy Museum.jpg',
		'description_en': 'Outdoor group photograph of Čavusy Young Pioneers visiting Red Army soldiers of the local garrison regiment in the 1920s (1926; Čavusy Regional Museum of History and Local Lore).',
		'categories': ('Čavusy', 'Red Army', '1926 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Чаусские пионеры красноармейцев 1926',),
		'dedup_categories': ('Čavusy',),
	},
	{
		'pool': 'batch73',
		'idx': 11,
		'filename': 'District Conference of Peasant Women in Cavusy (1926) - Cavusy Museum.jpg',
		'description_en': 'Winter group photograph inscribed "РАЙОННАЯ КОНФЕРЕНЦИЯ КРЕСТЬЯНОК. Чауссы - 26 г." mounted on embossed passe-partout showing peasant women delegates outside an arched brick building in Čavusy in 1926 (Čavusy Regional Museum of History and Local Lore).',
		'categories': ('Čavusy', '1926 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Районная конференция крестьянок Чаусы 1926',),
		'dedup_categories': ('Čavusy',),
	},
	{
		'pool': 'batch73',
		'idx': 12,
		'filename': 'Mass public rally on Market Square in Luban on 11th anniversary of October Revolution (7 November 1928) - Luban Museum.jpg',
		'description_en': 'Elevated panoramic photograph showing hundreds of residents gathered with banners around a white monument on Market Square in Lubań (Minsk Region, Byelorussian SSR) flanked by wooden town shopfronts on 7 November 1928 (Lubań Museum of People\'s Glory).',
		'categories': ('Liubań', '1928 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Митинг на площади в Любани 1928',),
		'dedup_categories': ('Liubań',),
	},
	{
		'pool': 'batch73',
		'idx': 13,
		'filename': 'Second Kojdanau District Conference of Worker-Peasant Correspondents (1928) - Dziarzynsk Museum.jpg',
		'description_en': 'Group photograph mounted on embossed cardboard passe-partout showing delegates of the 2nd Kojdanaŭ (Dziaržynsk) District Conference of Worker-Peasant Correspondents (Rabselkors) in 1928 (Dziaržynsk Regional Museum of History and Local Lore).',
		'categories': ('History of Dziaržynsk', 'Dziaržynsk', '1928 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Койдановская районная конференция Рабселькоров 1928',),
		'dedup_categories': ('History of Dziaržynsk',),
	},
	{
		'pool': 'batch73',
		'idx': 14,
		'filename': 'Commanders and guards of the 11th Border Detachment in forest (1920-1929) - Dziarzynsk Museum.jpg',
		'description_en': 'Group photograph of twelve early Soviet Border Troops officers and guards of the 11th Border Detachment resting on forest ground in boots and razgovory tunics (1920-1929; Dziaržynsk Regional Museum of History and Local Lore).',
		'categories': ('Soviet Border Troops', 'History of Dziaržynsk', 'Dziaržynsk', '1929 in Belarus', 'Photographs of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('11 Пограничный отряд Дзержинск',),
		'dedup_categories': ('Soviet Border Troops',),
	},
]


def _load_pool(meta_path: Path) -> dict[int, dict[str, Any]]:
	'''Load downloaded candidate metadata keyed by integer index.'''
	rows = json.loads(meta_path.read_text(encoding='utf-8'))
	return {int(r['idx']): r for r in rows}


def main() -> None:
	'''Run Batch 73 dry-run validation or live Wikimedia Commons upload + audit.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	pools = {
		'batch73': _load_pool(Path('downloads/batch73_belarus_photos_press/candidates_meta.json')),
	}

	all_cats = sorted({DKMF_COMMON_CATEGORY, *(c for item in ITEMS for c in item['categories'])})
	missing_cats: list[str] = []
	for cat_name in all_cats:
		cat_page = pywikibot.Category(commons_site, f'Category:{cat_name}')
		if not cat_page.exists() or cat_page.isCategoryRedirect():
			missing_cats.append(cat_name)
	if missing_cats:
		raise RuntimeError(f'Missing or redirected Commons categories: {missing_cats}')

	receipts_path = Path('batch73_receipts.json')
	receipts: list[dict[str, Any]] = json.loads(receipts_path.read_text(encoding='utf-8')) if receipts_path.exists() else []
	done_keys = {
		(r.get('pool', 'batch73'), r.get('idx'))
		for r in receipts
		if r.get('status') in ('uploaded', 'duplicate_sha1', 'commons_higher_res_exists')
	}

	dedup_cache: dict[str, Any] = {}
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
		rec = parse_exhibit_json(raw_copy)
		dec = rights.evaluate_rights(
			rec,
			visual_2d_verified=True,
			current_year=2026,
			**rkwargs,
		)
		if not dec.eligible:
			raise RuntimeError(f'Item {key} ({fname}) rejected by rights gate: {dec.reason}')

		img_path = Path(m['file'])
		if not img_path.exists():
			raise FileNotFoundError(f'Missing image file: {img_path}')
		img_bytes = img_path.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()
		with Image.open(img_path) as im:
			img_w, img_h = im.size
		dims_tag = f'{img_w}x{img_h} px'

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
			print(f'[{pos}/{total}] DRY-RUN OK: {key} ({dims_tag}) {fname} | {tag}', flush=True)
			continue

		if item.get('dedup_queries') or item.get('dedup_categories'):
			matches = find_commons_higher_res_matches(
				commons_site,
				img_path,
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
					'pool': item['pool'],
					'slug': rec.slug,
					'idx': item['idx'],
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

		summary = f'Upload public domain 2D historical artifact ({dims_tag}) from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
			'width': img_w,
			'height': img_h,
			'license': dec.license_wikitext,
			'source_url': rec.detail_url,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{pos}/{total}] UPLOADED {result["title"]}', flush=True)
		time.sleep(0.5)

	if dry_run:
		print(f'BATCH 73 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
	print(
		f'BATCH 73 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, '
		f'redlinks={len(redlinks)} {redlinks}, '
		f'dedup_cache=(cats={len(dedup_cache.get("categories", {}))}, '
		f'info={len(dedup_cache.get("imageinfo", {}))}, '
		f'hashes={len(dedup_cache.get("dhashes", {}))})',
		flush=True,
	)


if __name__ == '__main__':
	main()
