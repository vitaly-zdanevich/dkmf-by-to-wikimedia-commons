'''Upload Batch 48 (22 verified West Belarusian press issues and official BSSR/USSR state documents from dkmf.by).

Covers:
- 4 issues of Biełaruskaja krynica (Wilno, 1932-1935, directly into Wikidata-linked
  Category:Biełaruskaja krynica / Q13028733) and 1 Biełaruski kalendar for 1932
  (Category:Biełaruski kalendar / Q142564350) under PL_URAA_1996 + PD-anon-70-EU.
- 17 official BSSR and USSR state documents (PD-BY-exempt / PD-RU-exempt):
  Uladzimir Karatkevich 1954 Kyiv State University diploma, Yakub Kolas 1949
  Stalin Prize Laureate diploma, Academician M. Ye. Matsepura 1962 Lenin Prize
  diploma, Ales Bachyla 1938 BSSR teacher certificate, Danuta Bichel-Zahnetava
  1962 diploma / 1978 Supreme Soviet BSSR certificate / 1984 State Prize BSSR
  diploma, 1949 2nd BSSR Writers Congress mandate for M. Kalachynski, 1944 USSR
  Supreme Soviet Banner Charter (1595x1080), 1943 Belarusian-language Order of
  the Supreme Commander, 1939-1940 BSSR education certificates, and WWII Red Army
  citations and medal certificates.

Supports `--dry-run`, SHA-1 deduplication, incremental receipts in
`batch48_receipts.json`, and a post-upload live Commons audit.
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
	# --- 1. West Belarusian Press in Dedicated Wikidata-Linked Categories (5) ---
	{
		'idx': 1,
		'filename': 'Bielaruskaja Krynica West Belarusian newspaper No. 28 front page (Wilno, 25 July 1932) - Minsk Regional Museum.jpg',
		'description_en': 'Front page of the West Belarusian Christian-democratic newspaper "Biełaruskaja krynica" (Беларуская крыніца), No. 28, 25 July 1932, Wilno (Minsk Regional Museum of Local Lore).',
		'categories': ('Biełaruskaja krynica', 'Newspapers of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996', 'allow_anonymous_override': True},
	},
	{
		'idx': 2,
		'filename': 'Bielaruskaja Krynica West Belarusian newspaper No. 22 front page (Wilno, 28 May 1934) - Minsk Regional Museum.jpg',
		'description_en': 'Front page of the West Belarusian newspaper "Biełaruskaja krynica" (Беларуская крыніца), No. 22 (567), 28 May 1934, Wilno (Minsk Regional Museum of Local Lore).',
		'categories': ('Biełaruskaja krynica', 'Newspapers of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996', 'allow_anonymous_override': True},
	},
	{
		'idx': 3,
		'filename': 'Bielaruskaja Krynica West Belarusian newspaper No. 7 front page (Wilno, 18 February 1935) - Minsk Regional Museum.jpg',
		'description_en': 'Front page of the West Belarusian newspaper "Biełaruskaja krynica" (Беларуская крыніца), No. 7 (600), 18 February 1935, Wilno (Minsk Regional Museum of Local Lore).',
		'categories': ('Biełaruskaja krynica', 'Newspapers of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996', 'allow_anonymous_override': True},
	},
	{
		'idx': 4,
		'filename': 'Bielaruskaja Krynica West Belarusian newspaper No. 43 front page (Wilno, 17 November 1935) - Minsk Regional Museum.jpg',
		'description_en': 'Front page of the West Belarusian newspaper "Biełaruskaja krynica" (Беларуская крыніца), No. 43 (636), 17 November 1935, Wilno (Minsk Regional Museum of Local Lore).',
		'categories': ('Biełaruskaja krynica', 'Newspapers of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996', 'allow_anonymous_override': True},
	},
	{
		'idx': 5,
		'filename': 'Bielaruski Kalendar na 1932 hod open spread (Wilno, 1931) - Minsk Regional Museum.jpg',
		'description_en': 'Open spread of the West Belarusian almanac "Biełaruski kalendar na 1932 hod" (Беларускі каляндар на 1932 год), printed in Wilno in 1931 (Minsk Regional Museum of Local Lore).',
		'categories': ('Biełaruski kalendar', 'Magazines of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},

	# --- 2. Official BSSR & USSR State Diplomas, Citations & Decrees (17) ---
	{
		'idx': 15,
		'filename': 'Presidium of the Supreme Soviet of the USSR Banner Charter for 53rd Long-Range Aviation Regiment (8 June 1944) - Vitebsk Museum.jpg',
		'description_en': 'High-resolution official Banner Charter ("Грамота Президиума Верховного Совета СССР") dated 8 June 1944 signed by M. Kalinin awarding the Red Banner to the 53rd Long-Range Aviation Regiment (Vitebsk City Museum).',
		'categories': ('Award certificates of the Soviet Union', 'Red Army documents', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 16,
		'filename': 'Order of the Supreme Commander to Army General Rokossovsky in Belarusian (31 August 1943) - Lida Museum.jpg',
		'description_en': 'Official Belarusian-language printed Order of the Supreme Commander ("Загад Вярхоўнага Галоўнакамандуючага генералу арміі Ракасоўскаму") dated 31 August 1943 (Lida Historical and Art Museum).',
		'categories': ('Red Army documents', 'Documents of Belarus', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 22,
		'filename': 'Lenin Prize Laureate Diploma of BSSR Academician Mikhail Matsepura (22 April 1962) - Mazyr Museum.jpg',
		'description_en': 'Official 22 April 1962 USSR Lenin Prize Laureate diploma awarded to Academy of Sciences of the BSSR Academician Mikhail Yefimovich Matsepura (Mazyr United Local Lore Museum).',
		'categories': ('Award certificates of the Soviet Union', 'Diplomas of the Soviet Union', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 40,
		'filename': 'BSSR People Commissariat of Education elementary teacher certificate for poet Ales Bachyla (15 November 1938) - Pukhavichy Museum.jpg',
		'description_en': 'Official 15 November 1938 Belarusian-language certificate No. 14042 issued by the People\'s Commissariat of Education of the BSSR granting elementary school teacher rank to Belarusian poet Ales Bachyla (Pukhavichy District Local Lore Museum).',
		'categories': ('Documents of Belarus', 'Certificates of the Soviet Union', 'Belarusian literature'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 44,
		'filename': 'BSSR People Commissariat of Education Lyuban secondary school graduation certificate Atestat (18 June 1940) - Lyuban Museum.jpg',
		'description_en': 'Official 18 June 1940 Belarusian-language secondary school graduation certificate ("Народны Камісарыят Асветы БССР — Атэстат") bearing the BSSR state coat of arms (Lyuban Museum of People\'s Glory).',
		'categories': ('Documents of Belarus', 'Certificates of the Soviet Union', 'Liubań District'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 45,
		'filename': 'Uladzimir Karatkevich Kyiv State University graduation diploma (30 June 1954) - Orsha Museum.jpg',
		'description_en': 'Official 30 June 1954 Ukrainian-and-Russian graduation diploma No. Ж 378477 of Taras Shevchenko Kyiv State University issued to Belarusian writer Uladzimir Karatkevich (Orsha Museum Complex of History and Culture).',
		'categories': ('Diplomas of the Soviet Union', 'Documents of Belarus', 'Belarusian literature', 'Orša'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 46,
		'filename': 'State Prize of the Byelorussian SSR Laureate Diploma cover for Danuta Bichel-Zahnetava (1984) - Maksim Bahdanovich Museum.jpg',
		'description_en': 'Official 1984 cover of the State Prize of the Byelorussian SSR Laureate Diploma ("Дыплом лаўрэата Дзяржаўнай прэміі Беларускай ССР") awarded to poetess Danuta Bichel-Zahnetava (Maksim Bahdanovich Literary Museum).',
		'categories': ('Award certificates of the Soviet Union', 'Documents of Belarus', 'Belarusian literature'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 48,
		'filename': 'Yanka Kupala Hrodna Pedagogical Institute diploma of poetess Danuta Bichel-Zahnetava (1 July 1962) - Maksim Bahdanovich Museum.jpg',
		'description_en': 'Official 1 July 1962 Belarusian-and-Russian diploma No. О 175693 of the Yanka Kupala Hrodna State Pedagogical Institute issued to poetess Danuta Bichel-Zahnetava (Maksim Bahdanovich Literary Museum).',
		'categories': ('Diplomas of the Soviet Union', 'Documents of Belarus', 'Belarusian literature', 'Hrodna'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 50,
		'filename': 'BSSR People Commissariat of Education secondary teacher certificate Atestat (1939) - Kastsyukovichy Museum.jpg',
		'description_en': 'Official 1939 Belarusian-language secondary school teacher certificate No. 16796 issued by the People\'s Commissariat of Education of the BSSR bearing the BSSR state coat of arms (Kastsyukovichy Local Lore Museum).',
		'categories': ('Documents of Belarus', 'Certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 51,
		'filename': 'Supreme Soviet of the BSSR Honorary Certificate cover for Danuta Bichel-Zahnetava (25 September 1978) - Maksim Bahdanovich Museum.jpg',
		'description_en': 'Official 1978 Belarusian-language cover of the Honorary Certificate of the Supreme Soviet of the BSSR ("Ганаровая грамата Вярхоўнага Савета БССР") awarded to Danuta Bichel-Zahnetava (Maksim Bahdanovich Literary Museum).',
		'categories': ('Award certificates of the Soviet Union', 'Documents of Belarus', 'Belarusian literature'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 52,
		'filename': '2nd Congress of Soviet Writers of the BSSR delegate mandate for Mikhas Kalachynski (Minsk, June 1949) - Krupki Museum.jpg',
		'description_en': 'Official June 1949 Belarusian-language delegate mandate for the 2nd Congress of Soviet Writers of the BSSR in Minsk issued to poet Mikhas Kalachynski (Krupki Historical and Local Lore Museum).',
		'categories': ('Documents of Belarus', 'Belarusian literature', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 53,
		'filename': 'Yakub Kolas Stalin Prize Laureate Diploma cover (8 April 1949) - Yakub Kolas Museum.jpg',
		'description_en': 'Official 8 April 1949 cover of the USSR Stalin Prize 2nd Class Laureate Diploma ("Лауреату Сталинской премии") awarded to People\'s Poet of Belarus Yakub Kolas (State Literary-Memorial Museum of Yakub Kolas).',
		'categories': ('Award certificates of the Soviet Union', 'Diplomas of the Soviet Union', 'Belarusian literature'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 9,
		'filename': 'Red Army NKO USSR Supreme Commander citation certificate for Karelian Isthmus breakthrough (14 October 1944) - Lyuban Museum.jpg',
		'description_en': 'Official 14 October 1944 NKO USSR Red Army citation certificate awarded to Captain M. F. Krepsky for the breakthrough of Finnish defenses on the Karelian Isthmus north of Leningrad (Lyuban Museum of People\'s Glory).',
		'categories': ('Red Army documents', 'Award certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 11,
		'filename': 'USSR Jubilee Medal 40 Years of Victory certificate cover (7 May 1985) - Lyuban Museum.jpg',
		'description_en': 'Official 1985 USSR certificate cover for the Jubilee Medal "Forty Years of Victory in the Great Patriotic War 1941-1945" (Lyuban Museum of People\'s Glory).',
		'categories': ('Award certificates of the Soviet Union', 'Medals of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 30,
		'filename': 'USSR Jubilee Medal 40 Years of the Armed Forces certificate cover (1958) - Kapyl Museum.jpg',
		'description_en': 'Official 1958 USSR certificate cover for the Jubilee Medal "40 Years of the Armed Forces of the USSR" (Kapyl District Local Lore Museum).',
		'categories': ('Award certificates of the Soviet Union', 'Medals of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 32,
		'filename': 'USSR Jubilee Medal 30 Years of the Soviet Army and Navy certificate cover (1949) - Kapyl Museum.jpg',
		'description_en': 'Official 1949 USSR certificate cover for the Jubilee Medal "30 Years of the Soviet Army and Navy" (Kapyl District Local Lore Museum).',
		'categories': ('Award certificates of the Soviet Union', 'Medals of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 42,
		'filename': 'Red Army Supreme Commander citation certificate for capture of Altdamm near Stettin (20 March 1945) - Lyuban Museum.jpg',
		'description_en': 'Official March 1945 Red Army citation certificate per Order No. 304 for the capture of Altdamm east of Stettin, awarded to Private A. Ts. Dauhuchyts (Lyuban Museum of People\'s Glory).',
		'categories': ('Red Army documents', 'Award certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
]


def main() -> None:
	'''Dry-run or execute live uploads for Batch 48 with Commons verification.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		commons_site.login()

	meta_map = {
		m['idx']: m
		for m in json.loads(Path('downloads/batch48_candidates/candidates_meta.json').read_text(encoding='utf-8'))
	}
	receipts_path = Path('batch48_receipts.json')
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
		raise RuntimeError(f'Invalid categories in Batch 48: {bad_cats}')

	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for pos, item in enumerate(ITEMS, start=1):
		fname = item['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate filename in Batch 48: {fname}')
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

		summary = f'Upload public domain 2D West Belarusian periodical/official state document from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
		print(f'BATCH 48 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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

	print(f'BATCH 48 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)
	if bad or redlinks:
		raise SystemExit(1)


if __name__ == '__main__':
	main()
