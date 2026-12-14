'''Upload Batch 60 (25 visually verified portrait-free official state awards, Uladzimir Karatkievich and Yanka Kupala documents, and 1935 January Uprising map from dkmf.by).

Covers:
- 1935 Second Polish Republic Military Geographical Institute (WIG) historical map of Ludwik Narbutt's 1863 Uprising theater (Lida-Wilno)
- 2008 Republic of Belarus Order of Francysk Skaryna certificate No. 01195 cover (1500x1069 HD)
- 3 Uladzimir Karatkievich official educational/career documents (1954 Kyiv State University bilingual diploma, 1954 teacher placement confirmation, 1960 Higher Screenwriting Courses certificate)
- 1939 Yanka Kupala Order of Lenin Order Book No. 3914 cover
- 19 portrait-free USSR and BSSR official state award certificates and diplomas (1942-1990), including Hero of the Soviet Union charter, Liberation of Warsaw interior certificate, Order of the Patriotic War 1st/2nd Class interior certificates, and 6 high-resolution (>830 px) medal and order book scans.

Supports `--dry-run`, SHA-1 deduplication, incremental receipts in `batch60_receipts.json`,
and a post-upload live Commons audit.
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
	# --- 1. 1935 Historical Map (1) ---
	{
		'pool': 'batch61_maps_and_official',
		'idx': 5,
		'filename': 'Map of Ludwik Narbutt 1863 January Uprising operations Wilno to Lida (WIG 1935) - Hrodna Historical Museum.jpg',
		'description_en': '1935 Polish-language historical map "Teren działań Ludwika Narbutta w 1863 r." (1:300,000, printed by Wojskowy Instytut Geograficzny, 1935) showing the theater of operations of Ludwik Narbutt\'s insurgent unit during the 1863 January Uprising between Wilno, Rudniki Forest, Ejszyszki, and Lida (Grodno State Historical and Archaeological Museum).',
		'categories': ('January Uprising', 'Maps of Belarus', 'Maps of Poland', 'Lida'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},

	# --- 2. Order of Francysk Skaryna & Uladzimir Karatkievich Official Documents (4) ---
	{
		'pool': 'batch61_karatkievich',
		'idx': 1,
		'filename': 'Order of Francysk Skaryna official certificate No. 01195 cover (2008) - Minsk Regional Museum.jpg',
		'description_en': '2008 official Republic of Belarus leatherette certificate cover ("Пасведчанне да ордэна" with the State Emblem of Belarus) for Order of Francysk Skaryna certificate No. 01195 (Minsk Regional Museum of Local Lore).',
		'categories': ('Order of Francysk Skaryna', 'Certificates of Belarus', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch61_karatkievich',
		'idx': 2,
		'filename': 'Uladzimir Karatkievich Kyiv State University diploma No. 378477 (30 June 1954) - Orsha Museum.jpg',
		'description_en': '30 June 1954 official USSR Ministry of Higher Education bilingual Ukrainian and Russian graduation diploma No. 378477 awarded to Belarusian writer Uladzimir Karatkievich upon completing philology studies at Taras Shevchenko Kyiv State University (Museum Complex of History and Culture of Orshanshchyna).',
		'categories': ('Uladzimir Karatkievič', 'Taras Shevchenko National University of Kyiv', 'Diplomas of Ukraine', 'Certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch61_karatkievich',
		'idx': 4,
		'filename': 'Uladzimir Karatkievich Higher Screenwriting Courses graduation certificate No. 10 (1960) - Orsha Museum.jpg',
		'description_en': '1960 official USSR Higher Screenwriting Courses graduation certificate No. 10 issued to Belarusian writer Uladzimir Karatkievich (Museum Complex of History and Culture of Orshanshchyna).',
		'categories': ('Uladzimir Karatkievič', 'Certificates of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch61_karatkievich',
		'idx': 5,
		'filename': 'Uladzimir Karatkievich Ukrainian SSR Ministry of Education teacher placement confirmation No. 229 (1954) - Orsha Museum.jpg',
		'description_en': 'August 1954 official Ukrainian SSR Ministry of Education confirmation slip No. 229 certifying the arrival of Kyiv University graduate Uladzimir Karatkievich at his assigned teaching post in Lesovychi secondary school, Tarashcha district, Kyiv Oblast (Museum Complex of History and Culture of Orshanshchyna).',
		'categories': ('Uladzimir Karatkievič', 'Documents of Ukraine', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},

	# --- 3. Yanka Kupala & Portrait-Free USSR / BSSR State Award Certificates (20) ---
	{
		'pool': 'batch61_maps_and_official',
		'idx': 9,
		'filename': 'Yanka Kupala USSR Order of Lenin Order Book No. 3914 cover (February 1939) - Yanka Kupala Museum.jpg',
		'description_en': 'February 1939 official USSR Order Book cover for Order of Lenin No. 3914 awarded to Belarusian national poet Yanka Kupala (Yanka Kupala State Literary Museum).',
		'categories': ('Yanka Kupala', 'Order of Lenin', 'Orders, decorations and medals of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch61_maps_and_official',
		'idx': 10,
		'filename': 'USSR Medal For Labour Valour official certificate cover (1942) - Baranavichy Railway Museum.jpg',
		'description_en': '1942 official USSR red cover of the award certificate for the Medal "For Labour Valour" issued to railway worker V. I. Nazarenko (Baranavichy Railway Museum).',
		'categories': ('Medal "For Labour Valour"', 'Certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch61_maps_and_official',
		'idx': 11,
		'filename': 'Hero of the Soviet Union official charter cover of Akim Karpenko (1944) - Loyew Museum.jpg',
		'description_en': '1944 official USSR red cover of the Hero of the Soviet Union honorary charter ("Герою Советского Союза") awarded to Akim Pavlovich Karpenko (Museum of the Battle for the Dnieper, Loyew).',
		'categories': ('Hero of the Soviet Union', 'Certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch61_maps_and_official',
		'idx': 13,
		'filename': 'USSR Medal For the Defence of Moscow certificate cover (1945) - Lyuban Museum.jpg',
		'description_en': '1945 official USSR award certificate cover (III No. 003862) for the Medal "For the Defence of Moscow" issued to M. F. Krepsky (Lyuban Museum of People\'s Glory).',
		'categories': ('Medal "For the Defence of Moscow"', 'Certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch61_maps_and_official',
		'idx': 15,
		'filename': 'USSR Medal For the Liberation of Warsaw interior award certificate B No. 169190 (1945) - Dobrush Museum.jpg',
		'description_en': '1945 official USSR interior award certificate B No. 169190 for the Medal "For the Liberation of Warsaw" issued to Red Army soldier A. M. Shevchenko (Dobrush District Museum of Local Lore).',
		'categories': ('Medal "For the Liberation of Warsaw"', 'Certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch61_maps_and_official',
		'idx': 16,
		'filename': 'USSR Medal For the Capture of Berlin official certificate cover A No. 194369 (1945) - Lyuban Museum.jpg',
		'description_en': '1945 official USSR award certificate cover A No. 194369 for the Medal "For the Capture of Berlin" issued to Senior Lieutenant N. P. Kapustin (Lyuban Museum of People\'s Glory).',
		'categories': ('Medal "For the Capture of Berlin"', 'Certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch61_maps_and_official',
		'idx': 17,
		'filename': 'USSR Medal For the Capture of Konigsberg official certificate cover A No. 071784 (1945) - Lyuban Museum.jpg',
		'description_en': '1945 official USSR award certificate cover A No. 071784 for the Medal "For the Capture of Königsberg" issued to Senior Lieutenant N. P. Kapustin of the 544th Rifle Regiment (Lyuban Museum of People\'s Glory).',
		'categories': ('Medal "For the Capture of Königsberg"', 'Certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch61_maps_and_official',
		'idx': 19,
		'filename': 'USSR Medal For Valiant Labour in the Great Patriotic War certificate cover (1946) - Hantsavichy Museum.jpg',
		'description_en': '1946 official USSR award certificate cover for the Medal "For Valiant Labour in the Great Patriotic War 1941-1945" issued to Anton Klevets (Hantsavichy District Museum of Local Lore).',
		'categories': ('Certificates of the Soviet Union', 'Orders, decorations and medals of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch61_maps_and_official',
		'idx': 20,
		'filename': 'USSR Medal For the Victory over Germany certificate cover A No. 0344397 (1946) - Hantsavichy Museum.jpg',
		'description_en': '1946 official USSR award certificate cover A No. 0344397 for the Medal "For the Victory over Germany in the Great Patriotic War 1941-1945" issued to Anton Klevets (Hantsavichy District Museum of Local Lore).',
		'categories': ('Medal "For the Victory over Germany in the Great Patriotic War 1941–1945"', 'Certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch61_maps_and_official',
		'idx': 21,
		'filename': 'USSR Medal To a Partisan of the Patriotic War 1st Class certificate cover No. 021263 (1948) - Baranavichy Museum.jpg',
		'description_en': '1948 official USSR red cover of award certificate No. 021263 for the Medal "To a Partisan of the Patriotic War" 1st Class issued to partisan commander Fyodor Danovich (Baranavichy Local Lore Museum).',
		'categories': ('Medal "To a Partisan of the Patriotic War"', 'Certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch61_maps_and_official',
		'idx': 22,
		'filename': 'USSR Order of Lenin Order Book cover G No. 367400 (1951) - Baranavichy Railway Museum.jpg',
		'description_en': '1951 official USSR Order Book cover G No. 367400 for the Order of Lenin awarded to Baranavichy railway safety inspector V. I. Nazarenko (Baranavichy Railway Museum).',
		'categories': ('Order of Lenin', 'Orders, decorations and medals of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch61_maps_and_official',
		'idx': 23,
		'filename': 'USSR Medal For Courage official certificate cover D No. 001793 (1951) - Lyuban Museum.jpg',
		'description_en': '1951 official USSR red cover of award certificate D No. 001793 for the Medal "For Courage" (medal No. 3424043) issued to Senior Lieutenant N. P. Kapustin (Lyuban Museum of People\'s Glory).',
		'categories': ('Medal "For Courage" (Russia)', 'Certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch61_maps_and_official',
		'idx': 30,
		'filename': 'BSSR Minsk Financial College official diploma grade transcript No. 715032 (1962) - Lyuban Museum.jpg',
		'description_en': '1962 official BSSR academic grade transcript extract attached to diploma No. 715032 of Minsk Financial College issued to M. T. Zhudrik (Lyuban Museum of People\'s Glory).',
		'categories': ('Certificates of Belarus', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch61_maps_and_official',
		'idx': 35,
		'filename': 'USSR Medal For Battle Merit official certificate cover Zh No. 419092 (1968) - Hantsavichy Museum.jpg',
		'description_en': '1968 official USSR red cover of award certificate Zh No. 419092 for the Medal "For Battle Merit" issued to Anton Klevets (Hantsavichy District Museum of Local Lore).',
		'categories': ('Medal "For Battle Merit"', 'Certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch61_maps_and_official',
		'idx': 40,
		'filename': 'USSR Order of the Red Banner of Labour Order Book cover I No. 453119 (1976) - Minsk Regional Museum.jpg',
		'description_en': '1976 official USSR burgundy leatherette Order Book cover I No. 453119 for the Order of the Red Banner of Labour issued to Lidia Lykova (Minsk Regional Museum of Local Lore).',
		'categories': ('Orders, decorations and medals of the Soviet Union', 'Certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch61_maps_and_official',
		'idx': 41,
		'filename': 'USSR Medal Veteran of Labour spread cover (1976) - Lyuban Museum.jpg',
		'description_en': '1976 official USSR open cover of the award certificate for the Medal "Veteran of Labour" issued by the Minsk Regional Executive Committee to teacher N. N. Leonovich (Lyuban Museum of People\'s Glory).',
		'categories': ('Medal "Veteran of Labour"', 'Certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch61_maps_and_official',
		'idx': 48,
		'filename': 'USSR Medal Veteran of Labour official red certificate cover (1979) - Lyuban Museum.jpg',
		'description_en': '1979 official USSR vertical red cover of the award certificate for the Medal "Veteran of Labour" issued by the Minsk Regional Executive Committee to S. P. Makhunov (Lyuban Museum of People\'s Glory).',
		'categories': ('Medal "Veteran of Labour"', 'Certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch61_maps_and_official',
		'idx': 52,
		'filename': 'USSR Order of the Patriotic War 1st Class interior award certificate V No. 681494 (1985) - Baranavichy Railway Museum.jpg',
		'description_en': '1985 official USSR interior award certificate V No. 681494 for the Order of the Patriotic War 1st Class issued by Decree of the Presidium of the Supreme Soviet of the USSR (11 March 1985) to Fyodor Matyushin (Baranavichy Railway Museum).',
		'categories': ('Order of the Patriotic War', 'Certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch61_maps_and_official',
		'idx': 55,
		'filename': 'USSR Order of the Patriotic War 2nd Class interior award certificate Zh No. 907305 (1985) - Kalinkavichy Museum.jpg',
		'description_en': '1985 official USSR interior award certificate Zh No. 907305 for the Order of the Patriotic War 2nd Class issued by Decree of the Presidium of the Supreme Soviet of the USSR (11 March 1985) to Ivan Shulyak (Kalinkavichy Museum of Local Lore).',
		'categories': ('Order of the Patriotic War', 'Certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch61_maps_and_official',
		'idx': 58,
		'filename': 'BSSR Honorary Diploma cover for WWII veteran N. P. Kapustin (1990) - Lyuban Museum.jpg',
		'description_en': '1990 official BSSR Honorary Diploma ("Почётная грамота") cover awarded to World War II veteran N. P. Kapustin (Lyuban Museum of People\'s Glory).',
		'categories': ('Certificates of Belarus', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
]


def main() -> None:
	'''Dry-run or upload Batch 60 to Wikimedia Commons with SHA-1 dedup and live audit.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	pools: dict[str, dict[int, dict[str, Any]]] = {}
	for pname in ('batch61_maps_and_official', 'batch61_karatkievich'):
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

	receipts_path = Path('batch60_receipts.json')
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
		dims_tag = f'{m.get("w")}x{m.get("h")} px' if m.get('w') and m.get('h') else ''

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

		summary = f'Upload public domain 2D map/official state document ({dims_tag}) from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
			'width': m.get('w'),
			'height': m.get('h'),
			'license': dec.license_wikitext,
			'source_url': rec.detail_url,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{pos}/{total}] UPLOADED {result["title"]}', flush=True)
		time.sleep(0.5)

	if dry_run:
		print(f'BATCH 60 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
	print(f'BATCH 60 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
