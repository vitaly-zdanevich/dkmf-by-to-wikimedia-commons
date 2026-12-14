'''Upload Batch 58 (27 visually verified flat 2D early books, historical manuscripts, WWI POW cards, interwar Polish and Soviet official documents from dkmf.by).

Covers:
- 2 early printed books (1554 Paris Cicero from Navahrudak Jesuit Library; 18th-c. Polish Missal dedicated to Primate Michał Poniatowski)
- 2 pre-1900 manuscripts (1876 Old Believer polemical manuscript dated ҂аѿо҃ѕ; 1899 Roman Civil Law lecture notebook of Prof. N. P. Bogolepov)
- 5 Russian Empire estate receipts (1907-1913) and 1 Russian Empire agricultural school certificate (1917)
- 5 WWI Kingdom of Bavaria POW Camp Beuerberg official postal card address sides (1915-1916, PD-GermanGov)
- 6 Second Polish Republic official/municipal/corporate documents (1927-1939), led by the 1500x1081 HD Polish Military 9th District Hospital Power of Attorney issued in Brześć nad Bugiem on 1 September 1939 for Major Dr. Andrzej Wężyk in Pinsk
- 6 USSR and BSSR portrait-free official state documents (1933-1949), including bilingual Russian/Latin-Uzbek NKPS railway labor book (1938), Hero of the Soviet Union pilot Grigory Pinchuk flight logbook (1940), 17 Sept 1941 Red Army order assigning poet Maksim Tank to front-line newspaper Za Savetskuyu Belarus, and 12 Nov 1949 Hrodzenskaya Prauda certificate for Vasil Bykaŭ.

Supports `--dry-run`, SHA-1 deduplication, incremental receipts in `batch58_receipts.json`,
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
	# --- 1. Early Printed Books & Pre-1900 Manuscripts (4) ---
	{
		'idx': 82,
		'filename': 'Cicero Tomus Quartus Paris 1554 edition from Navahrudak Jesuit Library - Mir Castle Museum.jpg',
		'description_en': 'Title page of Marcus Tullius Cicero\'s Latin philosophical works ("Tomus Quartus", Paris, Charles Estienne, 1554, "Cum privilegio Regis") bearing historical provenance of the Navahrudak Jesuit Library (Mir Castle Complex Museum).',
		'categories': ('Cicero', 'Navahrudak'),
		'rights_kwargs': {'force_year': 1554},
	},
	{
		'idx': 83,
		'filename': 'Polish Catholic Missal dedicated to Primate Michal Poniatowski (18th century) - Mir Castle Museum.jpg',
		'description_en': 'Dedication title page of an 18th-century Polish-language liturgical Missal (Mszał) printed in the Polish-Lithuanian Commonwealth and dedicated to Archbishop and Primate Michał Jerzy Poniatowski (Mir Castle Complex Museum).',
		'categories': ('Missals', 'Documents of Poland'),
		'rights_kwargs': {'force_year': 1790},
	},
	{
		'idx': 28,
		'filename': 'Old Believer manuscript polemical compilation against Hegumen Pavel Prussky (1876) - Hrodna Museum of History of Religion.jpg',
		'description_en': 'Opening spread of an 1876 Old Believer handwritten manuscript (383 folios, dated ҂аѿо҃ѕ / 1876 on the title page) presenting an Old Believer refutation of two published debates by Hegumen Pavel Prussky (Grodno State Museum of History of Religion).',
		'categories': ('Manuscripts in Belarus', 'Old Believers'),
		'rights_kwargs': {'force_year': 1876},
	},
	{
		'idx': 24,
		'filename': 'Handwritten History of Roman Civil Law lectures of Prof. N. P. Bogolepov (1899) - Rahachow Museum.jpg',
		'description_en': 'Calligraphic title spread of a late-19th-century handwritten Russian Empire university notebook titled "История Римского Гражданского Права" recording lectures by Professor N. P. Bogolepov (1846-1901) (Rahachow Museum of People\'s Glory).',
		'categories': ('Manuscripts in Belarus', 'Documents of the Russian Empire'),
		'rights_kwargs': {'published_pre_cutoff': True},
	},

	# --- 2. Russian Empire Receipts & School Certificate (6) ---
	{
		'idx': 26,
		'filename': 'Estate hay payment receipt No. 107 of Vera Petrova Horodziatychy (1907) - Lyuban Museum.jpg',
		'description_en': '1907 Russian Empire printed estate receipt No. 107 issued on behalf of landowner Vera Stepanovna Petrova to Sidor Bubich of Horodziatychy village for hay payment (Lyuban Museum of People\'s Glory).',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus'),
		'rights_kwargs': {'allow_anonymous_override': True, 'anonymous_published_country': 'RU'},
	},
	{
		'idx': 27,
		'filename': 'Estate hay payment receipt No. 333 of Vera Petrova Horodziatychy (1909) - Lyuban Museum.jpg',
		'description_en': '1909 Russian Empire printed estate receipt No. 333 issued on behalf of landowner Vera Stepanovna Petrova to Sidor Bubich of Horodziatychy village for hay payment (Lyuban Museum of People\'s Glory).',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus'),
		'rights_kwargs': {'allow_anonymous_override': True, 'anonymous_published_country': 'RU'},
	},
	{
		'idx': 30,
		'filename': 'Estate land rent receipt No. 401 of Vera Petrova Horodziatychy (1911) - Lyuban Museum.jpg',
		'description_en': '1911 Russian Empire printed estate receipt No. 401 issued on behalf of landowner Vera Stepanovna Petrova to Sidor Bubich of Horodziatychy village for land lease rent (Lyuban Museum of People\'s Glory).',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus'),
		'rights_kwargs': {'allow_anonymous_override': True, 'anonymous_published_country': 'RU'},
	},
	{
		'idx': 33,
		'filename': 'Estate land rent receipt No. 554 of Vera Petrova Horodziatychy (1913) - Lyuban Museum.jpg',
		'description_en': '1913 Russian Empire printed estate receipt No. 554 issued on behalf of landowner Vera Stepanovna Petrova to Sidor Bubich of Horodziatychy village for land lease rent (Lyuban Museum of People\'s Glory).',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus'),
		'rights_kwargs': {'allow_anonymous_override': True, 'anonymous_published_country': 'RU'},
	},
	{
		'idx': 34,
		'filename': 'Estate hay payment receipt No. 67 of Vera Petrova Horodziatychy (1913) - Lyuban Museum.jpg',
		'description_en': '1913 Russian Empire printed estate receipt No. 67 issued on behalf of landowner Vera Stepanovna Petrova to Sidor Bubich of Horodziatychy village for hay payment (Lyuban Museum of People\'s Glory).',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus'),
		'rights_kwargs': {'allow_anonymous_override': True, 'anonymous_published_country': 'RU'},
	},
	{
		'idx': 54,
		'filename': 'Privolskaya Secondary Girls School agricultural class graduation certificate (1917) - Drybin Museum.jpg',
		'description_en': '1917 Russian Empire official certificate of completion of the agricultural class at Privolskaya Secondary Girls\' School issued to Feodora Khromova (Drybin District Historical and Ethnographic Museum).',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt'},
	},

	# --- 3. WWI Kingdom of Bavaria POW Camp Beuerberg Official Postal Cards (5, address sides only) ---
	{
		'idx': 36,
		'filename': 'WWI Kingdom of Bavaria POW Camp Beuerberg postal card to Minsk Governorate (1915, card 1) - Lyuban Museum.jpg',
		'description_en': 'Address side of a 1915 World War I Kingdom of Bavaria official prisoner-of-war postal card ("Königreich Bayern / Postkarte / Kriegsgefangenenlager Beuerberg") bearing military camp stamp and Russian postal cancellations addressed to Minsk Governorate (Lyuban Museum of People\'s Glory).',
		'categories': ('World War I postcards', 'Postcards of Germany'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-GermanGov'},
	},
	{
		'idx': 39,
		'filename': 'WWI Kingdom of Bavaria POW Camp Beuerberg censored postal card to Minsk Governorate (October 1915) - Lyuban Museum.jpg',
		'description_en': 'Address side of an October 1915 World War I Kingdom of Bavaria official prisoner-of-war postal card ("Königreich Bayern / Postkarte") with Beuerberg/Puchheim censor stamp and Minsk postal cancellation (Lyuban Museum of People\'s Glory).',
		'categories': ('World War I postcards', 'Postcards of Germany'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-GermanGov'},
	},
	{
		'idx': 42,
		'filename': 'WWI Kingdom of Bavaria POW Camp Puchheim Beuerberg stamped postal card (December 1915) - Lyuban Museum.jpg',
		'description_en': 'Address side of a December 1915 World War I Kingdom of Bavaria official prisoner-of-war postal card ("Königreich Bayern / Postkarte") bearing Bavarian postage imprint, Puchheim censor stamp, and Minsk arrival cancel (Lyuban Museum of People\'s Glory).',
		'categories': ('World War I postcards', 'Postcards of Germany'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-GermanGov'},
	},
	{
		'idx': 46,
		'filename': 'WWI Kingdom of Bavaria POW Camp Beuerberg postal card to Sorochy Minsk Governorate (February 1916) - Lyuban Museum.jpg',
		'description_en': 'Address side of a February 1916 World War I Kingdom of Bavaria official prisoner-of-war postal card ("Kriegsgefangenen-Lager Beuerberg / Postkarte") bearing Minsk postal cancel (Lyuban Museum of People\'s Glory).',
		'categories': ('World War I postcards', 'Postcards of Germany'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-GermanGov'},
	},
	{
		'idx': 48,
		'filename': 'WWI Kingdom of Bavaria POW Camp Beuerberg censored postal card (1916) - Lyuban Museum.jpg',
		'description_en': 'Address side of a 1916 World War I Kingdom of Bavaria official prisoner-of-war postal card ("Kriegsgefangenen-Lager Beuerberg / Postkarte") bearing military censor markings and Minsk arrival cancellation (Lyuban Museum of People\'s Glory).',
		'categories': ('World War I postcards', 'Postcards of Germany'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-GermanGov'},
	},

	# --- 4. Interwar Second Polish Republic Official & Commercial Documents (6) ---
	{
		'idx': 60,
		'filename': 'Polska Macierz Szkolna building foundation charter Baranavichy (1927) - Baranavichy Museum.jpg',
		'description_en': '1927 Polish-language cornerstone foundation charter placed in the foundations of the Polska Macierz Szkolna educational society building constructed in Baranavichy in 1927-1931 (Baranavichy Local Lore Museum).',
		'categories': ('Documents of Poland', 'Baranavičy'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 63,
		'filename': 'Magistrate of Grodno Municipal Electric Power Plant invoice No. 3156 (1 March 1932) - Bahdanovich Museum.jpg',
		'description_en': '1 March 1932 Polish-language municipal utility invoice No. 3156 issued by the Grodno Municipal Electric Power Plant ("Magistrat m. Grodna. Elektrownia Miejska") with official date stamps (Maksim Bahdanovich Museum).',
		'categories': ('Documents of Poland', 'Hrodna'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 65,
		'filename': 'Drukarnia Express Grodno Dominikańska 8 printing invoice (1934) - Bahdanovich Museum.jpg',
		'description_en': '1934 Polish-language commercial invoice on letterhead of Drukarnia "Express" (ul. Dominikańska 8, Grodno) issued to Józef Waluda (Maksim Bahdanovich Museum).',
		'categories': ('Documents of Poland', 'Hrodna'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 66,
		'filename': 'Drukarnia Express Grodno printing receipt with Polish revenue stamp (15 May 1934) - Bahdanovich Museum.jpg',
		'description_en': '15 May 1934 Polish-language printing receipt issued in Grodno by Drukarnia "Express" to Józef Waluda bearing a Polish fiscal revenue stamp (Maksim Bahdanovich Museum).',
		'categories': ('Documents of Poland', 'Hrodna'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 70,
		'filename': 'B. Sommerfeld Piano Factory Bydgoszcz letterhead notice to Grodno (31 July 1939) - Bahdanovich Museum.jpg',
		'description_en': '31 July 1939 Polish-language promissory note payment notice on illustrated letterhead of the B. Sommerfeld Piano Factory in Bydgoszcz ("Fabryka Fortepianów i Pianin, ul. Śniadeckich 2") addressed to Józef Waluda in Grodno (Maksim Bahdanovich Museum).',
		'categories': ('Documents of Poland', 'Bydgoszcz', 'Hrodna'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'idx': 71,
		'filename': 'Polish Army 9th District Hospital power of attorney Brzesc nad Bugiem 1 September 1939 for Pinsk - Baranavichy Museum.jpg',
		'description_en': 'Official Polish Army mobilization power of attorney ("Upoważnienie", L.dz. 924/mob.) issued in Brześć nad Bugiem on 1 September 1939 — the opening day of World War II — by the Reserve Cadre of the 9th District Hospital authorizing Major Dr. Andrzej Wężyk to inspect premises for military purposes in Pińsk and Sosnówka (Baranavichy Local Lore Museum).',
		'categories': ('Military documents of Poland', '1939 in Poland', 'Pinsk', 'Documents of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},

	# --- 5. USSR & BSSR Portrait-Free Official State Documents (6) ---
	{
		'idx': 64,
		'filename': 'USSR official Work Record booklet (Trudovoy spisok) cover (1933) - Baranavichy Railway Museum.jpg',
		'description_en': '1933 Soviet official Work Record booklet ("Союз Советских Социалистических Республик / Трудовой список") issued to railway worker P. A. Puchkov (Baranavichy Railway Museum).',
		'categories': ('Documents of the Soviet Union', 'Baranavičy'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 68,
		'filename': 'USSR NKPS Unified Railway Worker Labor Book cover (1938) - Baranavichy Railway Museum.jpg',
		'description_en': '1938 official USSR People\'s Commissariat of Railways (NKPS) Unified Labor Book ("Единая трудовая книжка работника жел.-дор. транспорта") issued to G. A. Dmitrov (Baranavichy Railway Museum).',
		'categories': ('Documents of the Soviet Union', 'Baranavičy'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 69,
		'filename': 'USSR NKPS bilingual Russian and Latin-Uzbek Railway Worker Labor Book (1938) - Baranavichy Railway Museum.jpg',
		'description_en': '1938 official USSR People\'s Commissariat of Railways (NKPS) bilingual Russian and Latin-script Uzbek Unified Railway Worker Labor Book ("Temirjol transporti xadiminin birlasgan mihnat daftarcasi") issued to P. A. Puchkov (Baranavichy Railway Museum).',
		'categories': ('Documents of the Soviet Union', 'Baranavičy'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 75,
		'filename': 'Red Army pilot flight logbook spread of Hero of the Soviet Union Capt. Grigory Pinchuk (1940) - Loyew Museum.jpg',
		'description_en': 'Interior spread of the official Red Army Air Force flight logbook ("Книжка лётная") of Captain Grigory Sergeyevich Pinchuk, Hero of the Soviet Union, recording flight service from 1936 to August 1940 (Museum of the Battle for the Dnieper, Loyew).',
		'categories': ('Military documents of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 76,
		'filename': 'Red Army Main Political Directorate order assigning poet Maksim Tank to Za Savetskuyu Belarus (17 September 1941) - Myadzyel Museum.jpg',
		'description_en': 'Official military assignment order ("Предписание" No. 41135) issued on 17 September 1941 by the Main Political Directorate of the Red Army appointing Belarusian poet Yauhen Skurko (Maksim Tank) as staff writer of the front-line newspaper "Za Savetskuyu Belarus" (Myadzyel Museum of People\'s Glory).',
		'categories': ('Maksim Tank', 'Military documents of the Soviet Union', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 79,
		'filename': 'Hrodzenskaya Prauda official employment certificate for writer Vasil Bykau (12 November 1949) - Bahdanovich Museum.jpg',
		'description_en': '12 November 1949 official BSSR workplace certificate ("Справка") issued by the editorial office of "Hrodzenskaya Prauda" (organ of the Grodno Regional and City Soviets of Workers\' Deputies) certifying that Belarusian writer Vasil Bykaŭ served as copy editor of the Belarusian edition from 1 January 1948 to 12 November 1949 before military conscription (Maksim Bahdanovich Museum).',
		'categories': ('Vasil Bykaŭ', 'Hrodna', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
]


def main() -> None:
	'''Dry-run or upload Batch 58 to Wikimedia Commons with SHA-1 dedup and live audit.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	pool = {m['idx']: m for m in json.loads(Path('downloads/batch58_charters_docs/candidates_meta.json').read_text(encoding='utf-8'))}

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

	receipts_path = Path('batch58_receipts.json')
	receipts: list[dict[str, Any]] = (
		json.loads(receipts_path.read_text(encoding='utf-8')) if receipts_path.exists() else []
	)
	done_idxs = {r.get('idx') for r in receipts if r.get('status') in ('uploaded', 'duplicate_sha1', 'commons_higher_res_exists')}

	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for pos, item in enumerate(ITEMS, 1):
		fname = item['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate target filename in ITEMS: {fname}')
		seen_filenames.add(fname)

		if not dry_run and item['idx'] in done_idxs:
			print(f'[{pos}/{total}] Already done: #{item["idx"]} {fname}', flush=True)
			continue

		m = pool[item['idx']]
		raw_copy = dict(m['raw'])
		rkwargs = dict(item['rights_kwargs'])
		force_year = rkwargs.pop('force_year', None)
		if force_year is not None:
			raw_copy['CreatingTimes'] = [{'StartYear': force_year, 'EndYear': force_year, 'IsSupposably': False, 'PeriodString': f'{force_year} г.'}]
		rec = parse_exhibit_json(raw_copy)

		dec = rights.evaluate_rights(
			rec,
			visual_2d_verified=True,
			current_year=2026,
			**rkwargs,
		)
		if not dec.eligible:
			raise RuntimeError(f'Item #{item["idx"]} ({fname}) rejected by rights gate: {dec.reason}')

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
			print(f'[{pos}/{total}] DRY-RUN OK: #{item["idx"]} ({dims_tag}) {fname} | {tag}', flush=True)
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

		summary = f'Upload public domain 2D historical manuscript/official document ({dims_tag}) from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
			'width': m.get('w'),
			'height': m.get('h'),
			'license': dec.license_wikitext,
			'source_url': rec.detail_url,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{pos}/{total}] UPLOADED {result["title"]}', flush=True)
		time.sleep(0.5)

	if dry_run:
		print(f'BATCH 58 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
	print(f'BATCH 58 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
