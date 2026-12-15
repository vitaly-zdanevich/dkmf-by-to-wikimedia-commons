'''Upload Batch 64 (29 visually verified, strictly portrait-free official USSR/BSSR state documents from dkmf.by).

Covers:
- Literary & historical figures' official state documents:
  - Yanka Kupala's 1941 USSR passport cover, 1941 Chevrolet technical passport cover, and 1941 MVO Voentorg receipt
  - Yakub Kolas's 1954 Minsk GAI GAZ-M20 Pobeda technical passport coupon
  - Adam Bahdanovič & Viačasłaŭ Bahdanovič 1940 notarized state death certificates
  - Siamion Karatkievič 1953 Orsha Executive Committee certificate for son Uladzimir Karatkievič's studies
- WWII & Partisan official documents:
  - 3 official 1944 Belarusian Headquarters of the Partisan Movement (БШПД) service certificates (incl. 800x573 HD)
  - 1943 Red Army Airborne Troops parachutist certificate, 1940 Air Force course certificate, 1945 Supreme Commander commendation,
    1944-1967 portrait-free Order Book interiors, 1946-1953 military/evac hospital certificates
- Civic & award official documents:
  - 1947 USSR Ministry of Agriculture Horse Passport ("Паспорт лошади")
  - 1966 bilingual BSSR Pension Certificate, 1966 Minsk Pedagogical Institute diploma transcript
  - 1966-1968 USSR Jubilee Medal certificates (incl. 622x829 HD cover)

All post-1930 documents are strictly portrait-free official state documents exempt under PD-BY-exempt or PD-RU-exempt.
Supports `--dry-run`, SHA-1 deduplication, cached perceptual Commons higher-res deduplication,
incremental receipts in `batch64_receipts.json`, and a post-upload live Commons audit.
'''

import hashlib
import json
import os
from pathlib import Path
import sys
import time
from typing import Any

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
	{
		'idx': 6,
		'filename': 'USSR 1931-1934 FZU vocational school certificate No. 1150-28 (1932) - Lida Museum.jpg',
		'description_en': 'Official 1931-1934 Soviet factory apprenticeship school (FZU) certificate No. 1150/28 issued to Anatoly Krapivin (Lida Historical and Art Museum).',
		'categories': ('Documents of the Soviet Union',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 7,
		'filename': 'USSR NKVD Central Asia service certificate for I. I. Apanasevic (1934) - Kletsk Museum.jpg',
		'description_en': 'Official 1934 Tashkent certificate confirming Ivan Ivanovich Apanasevich\'s service in the Central Asian NKVD party purge commission (Museum of the History of Kletsk Region).',
		'categories': ('Documents of the Soviet Union',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 10,
		'filename': 'Viacaslau Bahdanovic notarized death certificate No. 1441 (1940) - Maksim Bahdanovic Museum.jpg',
		'description_en': 'Official 17 June 1940 notarized state copy (No. 14334) of Death Certificate No. 1441 for Viačasłaŭ Adamavič Bahdanovič (brother of Belarusian poet Maksim Bahdanovič), issued to Pavał Bahdanovič (Maksim Bahdanovič Literary Museum).',
		'categories': ('Death certificates', 'Documents of the Soviet Union', 'Adam Bahdanovich'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 11,
		'filename': 'Adam Bahdanovic notarized death certificate No. 984 Yaroslavl (1940) - Maksim Bahdanovic Museum.jpg',
		'description_en': 'Official 8 May 1940 Yaroslavl State Notary copy (No. 10128) of Death Certificate No. 984 for Belarusian ethnographer Adam Jahoravič Bahdanovič (1862-1940, father of poet Maksim Bahdanovič), issued to Mikoła Bahdanovič (Maksim Bahdanovič Literary Museum).',
		'categories': ('Adam Bahdanovich', 'Death certificates', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 12,
		'filename': 'Red Army Transcaucasian Military District Air Force aviation specialist certificate (1940) - Liuban Museum.jpg',
		'description_en': 'Official 20 April 1940 Red Army certificate of completion of junior aviation specialist courses under Order No. 030 of the Transcaucasian Military District Air Force issued to K. I. Val (Liubań Museum of People\'s Glory).',
		'categories': ('Documents of the Soviet Union',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 13,
		'filename': 'Yanka Kupala USSR multilingual passport cover (1941) - Yanka Kupala Literary Museum.jpg',
		'description_en': 'Outer multilingual cover ("ПАСПОРТ / ПАШПАРТ / PASPORT") of the official 8 February 1941 Soviet passport of Belarusian poet Yanka Kupala (Ivan Daminikavič Łucevič) (Yanka Kupala State Literary Museum).',
		'categories': ('Yanka Kupala', 'Passports of the Soviet Union', 'Documents of the Soviet Union', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_categories': ('Yanka Kupala', 'Passports of the Soviet Union'),
	},
	{
		'idx': 14,
		'filename': 'Yanka Kupala Moscow Military District Voentorg Atelier No. 2 receipt (10 September 1941) - Yanka Kupala Literary Museum.jpg',
		'description_en': 'Official 10 September 1941 receipt ("Справка") issued by Moscow Military District Voentorg Atelier No. 2 to Belarusian poet Yanka Kupala for 1,015 rubles paid for tailoring a suit and cap (Yanka Kupala State Literary Museum).',
		'categories': ('Yanka Kupala', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_categories': ('Yanka Kupala',),
	},
	{
		'idx': 15,
		'filename': 'Yanka Kupala 1937 Chevrolet automobile technical passport cover Moscow (1941) - Yanka Kupala Literary Museum.jpg',
		'description_en': 'Front cover of the official 11 July 1941 Moscow automobile technical passport ("Технический паспорт авто-мото-машины") for Belarusian poet Yanka Kupala\'s 1937 Chevrolet car (Yanka Kupala State Literary Museum).',
		'categories': ('Yanka Kupala', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_categories': ('Yanka Kupala',),
	},
	{
		'idx': 25,
		'filename': 'Red Army Airborne Troops parachutist certificate of B. A. Alejnikau (1943) - Liuban Museum.jpg',
		'description_en': 'Official 1943 Red Army Airborne Troops (ВДВ Красной Армии) parachutist certificate issued to B. A. Alejnikaŭ (Liubań Museum of People\'s Glory).',
		'categories': ('Soviet Airborne Troops', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 27,
		'filename': 'Belarusian Headquarters of the Partisan Movement service certificate for A. V. Kunickin (1944) - Krupki Museum.jpg',
		'description_en': 'Official 1944 Belarusian Headquarters of the Partisan Movement (Белорусский штаб партизанского движения) partisan service certificate No. 02/3165 issued to demolitionist A. V. Kuničkin (Krupki Historical and Local Lore Museum).',
		'categories': ('Partisans of the Soviet Union from the Byelorussian Soviet Socialist Republic', 'Documents of Belarus', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_categories': ('Partisans of the Soviet Union from the Byelorussian Soviet Socialist Republic',),
	},
	{
		'idx': 28,
		'filename': 'Belarusian Headquarters of the Partisan Movement service certificate for H. S. Bajdak (1944) - Krupki Museum.jpg',
		'description_en': 'Official 1944 Belarusian Headquarters of the Partisan Movement (Белорусский штаб партизанского движения) partisan service certificate No. 06/9345 issued to H. S. Bajdak of Krupki District (Krupki Historical and Local Lore Museum).',
		'categories': ('Partisans of the Soviet Union from the Byelorussian Soviet Socialist Republic', 'Documents of Belarus', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_categories': ('Partisans of the Soviet Union from the Byelorussian Soviet Socialist Republic',),
	},
	{
		'idx': 29,
		'filename': 'USSR Order Book No. B-878327 portrait-free interior of E. F. Samusievic (1944) - Liuban Museum.jpg',
		'description_en': 'Portrait-free interior spread (stamped "Действительна без фотокарточки") of 1944 USSR Order Book B No. 878327 issued to E. F. Samusievič for the Order of the Patriotic War 2nd Class, Order of the Red Star, and Medal for Battle Merit (Liubań Museum of People\'s Glory).',
		'categories': ('Awards of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 30,
		'filename': 'Belarusian Headquarters of the Partisan Movement service certificate for H. F. Hubarevic (1944) - Krupki Museum.jpg',
		'description_en': 'Official 1944 Belarusian Headquarters of the Partisan Movement (Белорусский штаб партизанского движения) partisan service certificate No. 6664 issued to H. F. Hubarevič (Krupki Historical and Local Lore Museum).',
		'categories': ('Partisans of the Soviet Union from the Byelorussian Soviet Socialist Republic', 'Documents of Belarus', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_categories': ('Partisans of the Soviet Union from the Byelorussian Soviet Socialist Republic',),
	},
	{
		'idx': 35,
		'filename': 'USSR Order Book No. 310452 portrait-free interior of T. Ja. Smirnou (1945) - Liuban Museum.jpg',
		'description_en': 'Portrait-free interior spread (stamped "Действительна без фотокарточки") of 1945 USSR Order Book No. 310452 issued to T. Ja. Smirnoŭ for the Order of the Patriotic War 1st Class and Medal for Battle Merit (Liubań Museum of People\'s Glory).',
		'categories': ('Awards of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 36,
		'filename': 'Red Army 194th Rifle Division commendation certificate for P. I. Halko (1945) - Klicau Museum.jpg',
		'description_en': 'Official 1945 Red Army 194th Rifle Division certificate confirming Supreme Commander Commendation Order No. 237 (21 January 1945) awarded to Corporal P. I. Halko (Kličaŭ Regional Museum).',
		'categories': ('Awards of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 44,
		'filename': 'Red Army military unit 17855 unused leave certificate for Capt. M. F. Krepski (1946) - Liuban Museum.jpg',
		'description_en': 'Official 1946 Red Army certificate No. 063 issued by headquarters of military unit 17855 confirming Captain M. F. Krepski\'s unused short-term leave (Liubań Museum of People\'s Glory).',
		'categories': ('Documents of the Soviet Union',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 45,
		'filename': 'USSR Ministry of Agriculture Horse Passport No. 35233226 cover (1947) - Nesvizh Museum.jpg',
		'description_en': 'Front cover of official 1947 USSR Ministry of Agriculture Horse Passport ("Паспорт лошади", approved 1947, No. 35233226) for a horse owned by Z. H. Knyš (Nesvizh Museum of History and Local Lore).',
		'categories': ('Agriculture in the Soviet Union', 'Documents of the Soviet Union', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 52,
		'filename': 'Liuban Military Commissariat 1st Kyiv Artillery School service certificate (1950) - Liuban Museum.jpg',
		'description_en': 'Official 1950 Liubań District Military Commissariat certificate No. 3/19-8 confirming M. F. Krepski\'s 1941 graduation from the 1st Kyiv Artillery School (Liubań Museum of People\'s Glory).',
		'categories': ('Documents of Belarus', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 53,
		'filename': 'Evacuation Hospital 1155 combat wound certificate copy for M. F. Krepski (1951) - Liuban Museum.jpg',
		'description_en': 'Official 1951 certified copy of 22 July 1942 Evacuation Hospital 1155 combat wound certificate No. 049 for M. F. Krepski (Liubań Museum of People\'s Glory).',
		'categories': ('Documents of the Soviet Union',),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 55,
		'filename': 'Liuban Military Commissariat WWII combat wounds certificate for Capt. M. F. Krepski (1953) - Liuban Museum.jpg',
		'description_en': 'Official 1953 Liubań District Military Commissariat certificate No. 212 confirming Captain M. F. Krepski\'s World War II combat wounds (Liubań Museum of People\'s Glory).',
		'categories': ('Documents of Belarus', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 56,
		'filename': 'Orsha City Executive Committee certificate for Siamion Karatkievic for Uladzimir Karatkievic studies (10 December 1953) - Orsha Museum.jpg',
		'description_en': 'Official 10 December 1953 Orsha City Executive Committee certificate No. 410 issued to Siamion Cimafiejevič Karatkievič confirming his pension status for submission to the university where his son, Belarusian writer Uladzimir Karatkievič, was studying (Orsha Museum Complex of History and Culture).',
		'categories': ('Uladzimir Karatkievič', 'Documents of Belarus', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_categories': ('Uladzimir Karatkievič',),
	},
	{
		'idx': 57,
		'filename': 'Yakub Kolas GAZ-M20 Pobeda automobile technical passport coupon Minsk GAI (1954) - Yakub Kolas Museum.jpg',
		'description_en': 'Official 1954 Minsk State Automobile Inspection (GAI) technical passport coupon ("Талон технического паспорта") for Belarusian writer Yakub Kolas\'s (Kanstancin Mickievič) GAZ-M20 Pobeda car (Yakub Kolas State Literary-Memorial Museum).',
		'categories': ('Yakub Kolas', 'GAZ-M20 Pobeda', 'Documents of Belarus', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_categories': ('Yakub Kolas',),
	},
	{
		'idx': 76,
		'filename': 'Minsk State Pedagogical Institute diploma transcript No. 712 for E. F. Samusievic (1966) - Liuban Museum.jpg',
		'description_en': 'Official 1966 diploma grade transcript No. 712 (supplement to Diploma B No. 992158) from the Maxim Gorky Minsk State Pedagogical Institute for history teacher E. F. Samusievič (Liubań Museum of People\'s Glory).',
		'categories': ('Belarusian State Pedagogical University', 'Documents of Belarus', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 78,
		'filename': 'USSR Medal 20 Years of Victory certificate A-2469465 cover (1966) - Liuban Museum.jpg',
		'description_en': 'Official 1966 USSR Jubilee Medal "Twenty Years of Victory in the Great Patriotic War 1941-1945" certificate spread A No. 2469465 awarded to R. I. Kaliadka (Liubań Museum of People\'s Glory).',
		'categories': ('Awards of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 79,
		'filename': 'USSR Medal 20 Years of Victory certificate A-2469997 cover (1966) - Liuban Museum.jpg',
		'description_en': 'Official 1966 USSR Jubilee Medal "Twenty Years of Victory in the Great Patriotic War 1941-1945" certificate spread A No. 2469997 awarded to A. Ja. Rosin (Liubań Museum of People\'s Glory).',
		'categories': ('Awards of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 81,
		'filename': 'BSSR Ministry of Social Security bilingual pension certificate No. 363795 Jelsk (1966) - Jelsk Museum.jpg',
		'description_en': 'Official 2 October 1966 bilingual Belarusian/Russian Byelorussian SSR Ministry of Social Security pension certificate No. 363795 issued in Jelsk to M. M. Zasiniec (Jelsk Local Lore Museum).',
		'categories': ('Documents of Belarus', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 85,
		'filename': 'USSR Order Book No. Zh-272041 interior Order of Lenin entry of R. I. Sierzant (1967) - Baranavichy Museum.jpg',
		'description_en': 'Interior entry page of 1967 USSR Order Book Ж No. 272041 recording the award of Order of Lenin No. 384102 to Rafail Ivanavič Sieržant (Baranavičy Regional Museum).',
		'categories': ('Awards of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 87,
		'filename': 'USSR Medal 50 Years of Armed Forces certificate interior of P. H. Dauhucyc (1968) - Liuban Museum.jpg',
		'description_en': 'Interior spread of official 1968 USSR Jubilee Medal "50 Years of the Armed Forces of the USSR" certificate awarded to P. H. Daŭhučyc under Presidium Decree of 26 December 1967 (Liubań Museum of People\'s Glory).',
		'categories': ('Awards of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 89,
		'filename': 'USSR Medal 50 Years of Armed Forces certificate cover of S. P. Machunou (1968) - Liuban Museum.jpg',
		'description_en': 'Front cover of official 1968 USSR Jubilee Medal "50 Years of the Armed Forces of the USSR" certificate awarded to S. P. Machunoŭ (Liubań Museum of People\'s Glory).',
		'categories': ('Awards of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
]


def main() -> None:
	'''Run Batch 64 validation, cached higher-res Commons dedup, upload, and post-upload audit.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	meta_path = Path('downloads/batch64_official_docs/candidates_meta.json')
	pool = {m['idx']: m for m in json.loads(meta_path.read_text(encoding='utf-8'))}

	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	# Pre-verify every target category exists and is not a redirect on Commons.
	all_cats = sorted({c for item in ITEMS for c in item['categories']} | {DKMF_COMMON_CATEGORY})
	missing_cats: list[str] = []
	redir_cats: list[str] = []
	for cat_name in all_cats:
		cat_page = pywikibot.Category(commons_site, f'Category:{cat_name}')
		if not cat_page.exists():
			missing_cats.append(cat_name)
		else:
			txt_low = cat_page.text.lower()
			if cat_page.isCategoryRedirect() or '{{catredir' in txt_low or '{{category redirect' in txt_low:
				redir_cats.append(cat_name)
	if missing_cats or redir_cats:
		raise RuntimeError(f'Category check failed: missing={missing_cats}, redir={redir_cats}')

	receipts_path = Path('batch64_receipts.json')
	receipts: list[dict[str, Any]] = (
		json.loads(receipts_path.read_text(encoding='utf-8')) if receipts_path.exists() else []
	)
	done_idxs = {r.get('idx') for r in receipts if r.get('status') in ('uploaded', 'duplicate_sha1', 'commons_higher_res_exists')}

	dedup_cache: dict[str, Any] = {}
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
		rec = parse_exhibit_json(dict(m['raw']))
		dec = rights.evaluate_rights(
			rec,
			visual_2d_verified=True,
			current_year=2026,
			**item['rights_kwargs'],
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
			print(f'[{pos}/{total}] DRY-RUN OK: #{item["idx"]:02d} ({dims_tag}) {fname} | {tag}', flush=True)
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
					f'[{pos}/{total}] SKIP higher/equal-res exists #{item["idx"]:02d}: '
					f'{top["title"]} ({top["width"]}x{top["height"]}, d={top["hamming"]})',
					flush=True,
				)
				receipts.append({
					'slug': rec.slug,
					'idx': item['idx'],
					'status': 'commons_higher_res_exists',
					'existing_title': top['title'],
					'existing_width': top['width'],
					'existing_height': top['height'],
					'hamming': top['hamming'],
					'local_width': m.get('w'),
					'local_height': m.get('h'),
					'source_url': rec.detail_url,
				})
				receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
				continue

		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{pos}/{total}] SKIP dup SHA-1 #{item["idx"]:02d}: {dups}', flush=True)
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

		summary = f'Upload public domain portrait-free official state document ({dims_tag}) from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
		print(f'BATCH 64 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
		f'BATCH 64 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, '
		f'redlinks={len(redlinks)} {redlinks}, '
		f'dedup_cache=(cats={len(dedup_cache.get("categories", {}))}, '
		f'info={len(dedup_cache.get("imageinfo", {}))}, '
		f'hashes={len(dedup_cache.get("dhashes", {}))})',
		flush=True,
	)


if __name__ == '__main__':
	main()
