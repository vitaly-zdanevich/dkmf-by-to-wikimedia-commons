'''Upload Batch 67 (25 visually verified portrait-free official state documents 1935-2008 and 1937 Wilno Belarusian primer title page from dkmf.by).

Covers:
- 1937 Wilno Belarusian primer "Zasieŭki. Biełaruski lemantar dla chatniaha navučańnia"
  typographic title page by Siarhiej Paŭłovič (1875-1940) with epigraph by Yanka Kupala (1882-1942)
- 24 strictly portrait-free official USSR, BSSR, and Republic of Belarus state documents (1935-2008):
  - 1935 Orsha Two-Year Teachers' Institute Belarusian-language gradebook cover (cropped clean)
  - 1939 BSSR People's Commissariat of Education / Rahačoŭ State Teachers' Institute enrollment notice (800x568)
  - 1940 Supreme Soviet of the USSR (Soviet of Nationalities) deputy ID cover
  - 1941 & 1946 Red Army Soldier's Books (strictly portrait-free) and 1945 Red Army Officer's Supply Book
  - 1945 Executive Committee of the Lida City Soviet postwar reconstruction booklet No. 2793 (cropped clean)
  - 1939, 1941, 1957 & 1962 USSR / bilingual Belarusian-Russian BSSR Labor Books
  - 1944, 1947 & 1985 USSR Order Books, 1963 & 1964 Soviet Military ID covers, 1970-1988 medal/war-participant covers
  - 1993 WWII Disabled Veteran ID cover & 2008 Belarus Ministry of Defense 90th Anniversary medal certificate

Supports `--dry-run`, SHA-1 deduplication, cached perceptual Commons higher-res
deduplication, incremental receipts in `batch67_receipts.json`, and a post-upload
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
	# --- 1. 1937 Wilno Belarusian Primer Title Page (1) ---
	{
		'pool': 'batch67_press_books',
		'idx': 48,
		'filename': 'Siarhiej Paulovic — Zasieuki Belarusian primer title page Wilno (1937) - Maksim Bahdanovic Museum.jpg',
		'description_en': 'Typographic title page of the interwar Belarusian Latin-script home-study primer "Zasieŭki. Biełaruski lemantar dla chatniaha navučańnia" by Belarusian educator Siarhiej Paŭłovič (1875-1940), bearing a poetic epigraph by Yanka Kupala (1882-1942) and published by Belarusian Publishing House "Biełpres" in Wilno in 1937 (Maksim Bahdanovič Literary Museum).',
		'categories': ('Belarusian-language books published in Vilnius', 'Belarusian-language books', 'Books published in Vilnius', 'Primers'),
		'rights_kwargs': {'author_death_year': 1942},
		'dedup_queries': ('Zasieuki 1937', 'Paulovic Zasieuki'),
		'dedup_categories': ('Belarusian-language books published in Vilnius',),
	},

	# --- 2. Strictly Portrait-Free Official State Documents (24, 1935-2008) ---
	{
		'pool': 'batch68_official_docs_part3',
		'idx': 13,
		'file_override': 'downloads/batch68_official_docs_part3/013_cropped.jpg',
		'filename': 'Orsha Two-Year Teachers Institute Belarusian student gradebook cover of N. F. Vakar (1935) - Orsha Museum.jpg',
		'description_en': 'Front cover of an official Byelorussian SSR Belarusian-language student gradebook ("Заліковая кніжка студэнта Аршанскага 2-х гадовага Настаўніцкага Інстытута", literary department) issued in 1935 to Nadzieja Fiodaraŭna Vakar (Museum Complex of the History and Culture of Orsha Region).',
		'categories': ('Orša', 'Education in Belarus', 'Documents of the Byelorussian Soviet Socialist Republic', 'Documents of Belarus', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Заліковая кніжка Аршанскага Настаўніцкага Інстытута',),
		'dedup_categories': ('Orša',),
	},
	{
		'pool': 'batch68_official_docs_part3',
		'idx': 15,
		'filename': 'USSR Labor Book first page issued in BSSR (1939) - Vitebsk Regional Museum.jpg',
		'description_en': 'Official first page of a Soviet Labor Book ("Трудовая книжка") issued on 17 May 1939 in the Byelorussian SSR (Vitebsk Regional Museum of Local Lore).',
		'categories': ('Employment record books of the Soviet Union', 'Viciebsk', 'Documents of the Byelorussian Soviet Socialist Republic', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Трудовая книжка 1939 БССР Осиповская',),
		'dedup_categories': ('Employment record books of the Soviet Union',),
	},
	{
		'pool': 'batch68_official_docs_part3',
		'idx': 16,
		'filename': 'Rahachou State Teachers Institute BSSR Belarusian-language enrollment notice (15 July 1939) - Luban Museum.jpg',
		'description_en': 'Official Belarusian-language correspondence enrollment notice (No. O-2, dated 15 July 1939) issued by the Correspondence Department of the Rahačoŭ State Teachers\' Institute (People\'s Commissariat of Education of the BSSR, printed at the "Komunar" newspaper press in Rahačoŭ) admitting a student to the first year of the Literary Faculty (Luban Museum of People\'s Glory).',
		'categories': ('Rahačoŭ', 'Education in Belarus', 'Documents of the Byelorussian Soviet Socialist Republic', 'Documents of Belarus', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Рагачоўскага Дзяржаўнага Настаўніцкага Інстытута 1939',),
		'dedup_categories': ('Rahačoŭ',),
	},
	{
		'pool': 'batch68_official_docs_part3',
		'idx': 17,
		'filename': 'Supreme Soviet of the USSR Soviet of Nationalities deputy ID outer cover (1940) - Hancavichy Museum.jpg',
		'description_en': 'Outer cover of an official deputy identity booklet of the Soviet of Nationalities of the Supreme Soviet of the USSR ("Верховный Совет СССР — Совет Национальностей", 1940), embossed with the State Emblem of the USSR (Hancavičy Regional Museum of Local Lore).',
		'categories': ('Supreme Soviet of the Soviet Union', 'Hancavičy', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Верховный Совет СССР Совет Национальностей билет депутата',),
		'dedup_categories': ('Supreme Soviet of the Soviet Union',),
	},
	{
		'pool': 'batch68_official_docs_part3',
		'idx': 19,
		'filename': 'Red Army Soldiers Book open spread of H. I. Koliadka mobilized 27 June 1941 (1941) - Luban Museum.jpg',
		'description_en': 'Portrait-free interior spread of an official WWII Red Army Soldier\'s Book ("Книжка красноармейская") belonging to Senior Sergeant Grigory Ivanovich Koliadka (born 1913, Belarusian, mobilized 27 June 1941 into the 192nd Guards Rifle Regiment), showing service details and unit stamp with empty photograph box (Luban Museum of People\'s Glory).',
		'categories': ('Red Army documents', 'Red Army', 'Military documents of the Soviet Union', 'Soviet Union in World War II', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Книжка красноармейская Колядко 1941',),
		'dedup_categories': ('Red Army documents',),
	},
	{
		'pool': 'batch68_official_docs_part3',
		'idx': 20,
		'filename': 'USSR Labor Book cover (1941) - Baranavichy Railway Museum.jpg',
		'description_en': 'Front cover of an official Soviet Labor Book ("СССР. Трудовая книжка", 1941; Baranavičy Railway Museum).',
		'categories': ('Employment record books of the Soviet Union', 'Baranavičy', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('СССР Трудовая книжка 1941 обложка',),
		'dedup_categories': ('Employment record books of the Soviet Union',),
	},
	{
		'pool': 'batch68_official_docs_part3',
		'idx': 27,
		'filename': 'USSR Order Book front cover No. 173752 (1944) - Minsk Regional Museum.jpg',
		'description_en': 'Front cover of a wartime official USSR Order Book ("Союз Советских Социалистических Республик — Орденская книжка" No. 173752, 1944; Minsk Regional Museum of Local Lore).',
		'categories': ('Award certificates of the Soviet Union', 'Orders, decorations and medals of the Soviet Union', 'Soviet Union in World War II', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Орденская книжка 1944 обложка 173752',),
		'dedup_categories': ('Award certificates of the Soviet Union',),
	},
	{
		'pool': 'batch68_official_docs_part3',
		'idx': 35,
		'file_override': 'downloads/batch68_official_docs_part3/035_cropped.jpg',
		'filename': 'Lida City Soviet Executive Committee postwar reconstruction participant booklet No. 2793 (1945) - Lida Museum.jpg',
		'description_en': 'Front cover of an official municipal booklet issued in 1945 by the Executive Committee of the Lida City Soviet of Working People\'s Deputies ("Исполком Лидского городского Совета депутатов трудящихся — Личная книжка № 2793 участника восстановления города Лида", 1945; Lida Historical and Art Museum).',
		'categories': ('History of Lida', 'Lida', 'Documents of the Byelorussian Soviet Socialist Republic', 'Documents of Belarus', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Личная книжка участника восстановления города Лида 1945',),
		'dedup_categories': ('History of Lida', 'Lida'),
	},
	{
		'pool': 'batch68_official_docs_part3',
		'idx': 36,
		'filename': 'Red Army Officers Supply Book cover of I. A. Masko (1945) - Kletsk Museum.jpg',
		'description_en': 'Front cover of an official Red Army Officer\'s Supply Book ("Вещевая книжка офицера Красной Армии", 1945) belonging to Ivan Adamovich Masko (Museum of the History of Kletsk Region).',
		'categories': ('Red Army documents', 'Red Army', 'Military documents of the Soviet Union', 'Klieck', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Вещевая книжка офицера Красной Армии',),
		'dedup_categories': ('Red Army documents',),
	},
	{
		'pool': 'batch68_official_docs_part3',
		'idx': 38,
		'filename': 'Red Army Soldiers Book outer cover spread (1946) - Luban Museum.jpg',
		'description_en': 'Outer cover spread of an official Red Army Soldier\'s Book ("Книжка красноармейская", 1946) bearing the red five-pointed star emblem (Luban Museum of People\'s Glory).',
		'categories': ('Red Army documents', 'Red Army', 'Military documents of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Книжка красноармейская обложка звезда',),
		'dedup_categories': ('Red Army documents',),
	},
	{
		'pool': 'batch68_official_docs_part3',
		'idx': 41,
		'filename': 'USSR Order Book outer cover spread (1947) - Baranavichy Railway Museum.jpg',
		'description_en': 'Full outer cover spread of an official USSR Order Book ("Союз Советских Социалистических Республик — Орденская книжка", 1947; Baranavičy Railway Museum).',
		'categories': ('Award certificates of the Soviet Union', 'Orders, decorations and medals of the Soviet Union', 'Baranavičy', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Орденская книжка 1947 разворот',),
		'dedup_categories': ('Award certificates of the Soviet Union',),
	},
	{
		'pool': 'batch68_official_docs_part3',
		'idx': 56,
		'filename': 'BSSR bilingual Russian and Belarusian Labor Book front cover (1957) - Luban Museum.jpg',
		'description_en': 'Front cover of an official bilingual Russian and Belarusian Byelorussian SSR Labor Book ("СССР. Трудовая книжка / Працоўная кніжка", 1957; Luban Museum of People\'s Glory).',
		'categories': ('Employment record books of the Soviet Union', 'Documents of the Byelorussian Soviet Socialist Republic', 'Documents of Belarus', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Працоўная кніжка БССР 1957',),
		'dedup_categories': ('Employment record books of the Soviet Union',),
	},
	{
		'pool': 'batch68_official_docs_part3',
		'idx': 58,
		'filename': 'BSSR bilingual Russian and Belarusian Labor Book outer cover spread (1962) - Luban Museum.jpg',
		'description_en': 'Full outer cover spread of an official bilingual Russian and Belarusian Byelorussian SSR Labor Book ("Трудовая книжка / Працоўная кніжка", 1962; Luban Museum of People\'s Glory).',
		'categories': ('Employment record books of the Soviet Union', 'Documents of the Byelorussian Soviet Socialist Republic', 'Documents of Belarus', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Працоўная кніжка БССР 1962',),
		'dedup_categories': ('Employment record books of the Soviet Union',),
	},
	{
		'pool': 'batch68_official_docs_part3',
		'idx': 61,
		'filename': 'Soviet Military ID outer cover spread (1963) - Luban Museum.jpg',
		'description_en': 'Outer cover spread of an official USSR Ministry of Defense Military ID ("СССР — Военный билет — Министерство Обороны", 1963) embossed with the State Emblem of the USSR (Luban Museum of People\'s Glory).',
		'categories': ('Military documents of the Soviet Union', 'Army of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Военный билет СССР обложка разворот 1963',),
		'dedup_categories': ('Military documents of the Soviet Union',),
	},
	{
		'pool': 'batch68_official_docs_part3',
		'idx': 63,
		'filename': 'Soviet Military ID front cover NB 0779729 (1964) - Baranavichy Museum.jpg',
		'description_en': 'Front cover of an official USSR Ministry of Defense Military ID ("СССР — Военный билет — Министерство Обороны", Series NB No. 0779729, 1964; Baranavičy Regional Museum).',
		'categories': ('Military documents of the Soviet Union', 'Army of the Soviet Union', 'Baranavičy', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Военный билет СССР обложка 1964',),
		'dedup_categories': ('Military documents of the Soviet Union',),
	},
	{
		'pool': 'batch68_official_docs_part3',
		'idx': 70,
		'filename': 'USSR Lenin Centennial Jubilee Medal official certificate cover (1970) - Luban Museum.jpg',
		'description_en': 'Front cover of an official USSR state award certificate for the Jubilee Medal "In Commemoration of the 100th Anniversary of the Birth of Vladimir Ilyich Lenin" ("За доблестный труд", 1970; Luban Museum of People\'s Glory).',
		'categories': ('Jubilee Medal "In Commemoration of the 100th Anniversary of the Birth of Vladimir Ilyich Lenin"', 'Award certificates of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('100-летия Ленина удостоверение обложка',),
		'dedup_categories': ('Jubilee Medal "In Commemoration of the 100th Anniversary of the Birth of Vladimir Ilyich Lenin"',),
	},
	{
		'pool': 'batch68_official_docs_part3',
		'idx': 73,
		'filename': 'USSR Jubilee Medal Thirty Years of Victory certificate cover (1975) - Luban Museum.jpg',
		'description_en': 'Front cover of an official USSR state award certificate for the Jubilee Medal "Thirty Years of Victory in the Great Patriotic War 1941-1945" (1975; Luban Museum of People\'s Glory).',
		'categories': ('Jubilee Medal "Thirty Years of Victory in the Great Patriotic War 1941–1945"', 'Award certificates of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Тридцать лет Победы удостоверение обложка',),
		'dedup_categories': ('Jubilee Medal "Thirty Years of Victory in the Great Patriotic War 1941–1945"',),
	},
	{
		'pool': 'batch68_official_docs_part3',
		'idx': 76,
		'filename': 'USSR Jubilee Medal 60 Years of the Armed Forces certificate cover (1978) - Luban Museum.jpg',
		'description_en': 'Front cover of an official USSR state award certificate for the Jubilee Medal "60 Years of the Armed Forces of the USSR" (1978; Luban Museum of People\'s Glory).',
		'categories': ('Jubilee Medal "60 Years of the Armed Forces of the USSR"', 'Award certificates of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('60 лет Вооруженных Сил СССР удостоверение обложка',),
		'dedup_categories': ('Jubilee Medal "60 Years of the Armed Forces of the USSR"',),
	},
	{
		'pool': 'batch68_official_docs_part3',
		'idx': 79,
		'filename': 'USSR Temporary Award Certificate V 929395 (1979) - Luban Museum.jpg',
		'description_en': 'Front cover of an official Soviet temporary award certificate ("Временное удостоверение", Series V No. 929395, 1979; Luban Museum of People\'s Glory).',
		'categories': ('Award certificates of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Временное удостоверение СССР 929395',),
		'dedup_categories': ('Award certificates of the Soviet Union',),
	},
	{
		'pool': 'batch68_official_docs_part3',
		'idx': 81,
		'filename': 'USSR War Participant official ID outer cover spread (1981) - Hancavichy Museum.jpg',
		'description_en': 'Full outer cover spread of an official Soviet War Participant identity booklet ("Удостоверение участника войны", 1981), embossed with the State Emblem of the USSR (Hancavičy Regional Museum of Local Lore).',
		'categories': ('World War II veterans', 'Hancavičy', 'Documents of the Byelorussian Soviet Socialist Republic', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Удостоверение участника войны обложка',),
		'dedup_categories': ('World War II veterans',),
	},
	{
		'pool': 'batch68_official_docs_part3',
		'idx': 83,
		'filename': 'USSR Order of the Patriotic War 2nd Class Order Book cover (1985) - Luban Museum.jpg',
		'description_en': 'Front cover of an official USSR Order Book for the Order of the Patriotic War, 2nd Class ("Орденская книжка награжденного орденом Отечественной войны", 1985; Luban Museum of People\'s Glory).',
		'categories': ('Order of the Patriotic War', 'Award certificates of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Орденская книжка Отечественной войны обложка 1985',),
		'dedup_categories': ('Order of the Patriotic War',),
	},
	{
		'pool': 'batch68_official_docs_part3',
		'idx': 84,
		'filename': 'USSR Jubilee Medal 70 Years of the Armed Forces official certificate cover (1988) - Luban Museum.jpg',
		'description_en': 'Front cover of an official USSR state award certificate for the Jubilee Medal "70 Years of the Armed Forces of the USSR" (1988; Luban Museum of People\'s Glory).',
		'categories': ('Jubilee Medal "70 Years of the Armed Forces of the USSR"', 'Award certificates of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('70 лет Вооруженных Сил СССР удостоверение обложка',),
		'dedup_categories': ('Jubilee Medal "70 Years of the Armed Forces of the USSR"',),
	},
	{
		'pool': 'batch68_official_docs_part3',
		'idx': 87,
		'filename': 'Belarus WWII Disabled Veteran official ID cover (1993) - Luban Museum.jpg',
		'description_en': 'Front cover of an official Patriotic War Disabled Veteran identity booklet ("Удостоверение инвалида Отечественной войны", issued in the Republic of Belarus in 1993; Luban Museum of People\'s Glory).',
		'categories': ('Disabled veterans', 'World War II veterans', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Удостоверение инвалида Отечественной войны обложка',),
		'dedup_categories': ('Disabled veterans',),
	},
	{
		'pool': 'batch68_official_docs_part3',
		'idx': 89,
		'filename': 'Belarus Ministry of Defense Jubilee Medal 90 Years of Armed Forces official certificate cover (2008) - Luban Museum.jpg',
		'description_en': 'Front cover of an official state award certificate of the Ministry of Defense of the Republic of Belarus for the Jubilee Medal "90 Years of the Armed Forces of the Republic of Belarus" ("90 год Узброеных Сіл Рэспублікі Беларусь", 2008; Luban Museum of People\'s Glory).',
		'categories': ('Military of Belarus', 'Orders, decorations and medals of Belarus', 'Awards of Belarus', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('90 год Узброеных Сіл Рэспублікі Беларусь пасведчанне',),
		'dedup_categories': ('Orders, decorations and medals of Belarus',),
	},
]


def main() -> None:
	'''Run Batch 67 validation, cached higher-res Commons dedup, upload, and live audit.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	pools: dict[str, dict[int, dict[str, Any]]] = {}
	for pool_name in sorted({item['pool'] for item in ITEMS}):
		meta_path = Path('downloads') / pool_name / 'candidates_meta.json'
		pools[pool_name] = {m['idx']: m for m in json.loads(meta_path.read_text(encoding='utf-8'))}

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

	receipts_path = Path('batch67_receipts.json')
	receipts: list[dict[str, Any]] = (
		json.loads(receipts_path.read_text(encoding='utf-8')) if receipts_path.exists() else []
	)
	done_keys = {
		(r.get('pool'), r.get('idx'))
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

		item_key = (item['pool'], item['idx'])
		if not dry_run and item_key in done_keys:
			print(f'[{pos}/{total}] Already done: {item_key} {fname}', flush=True)
			continue

		m = pools[item['pool']][item['idx']]
		raw_copy = dict(m['raw'])
		rkwargs = dict(item['rights_kwargs'])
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
			raise RuntimeError(f'Item {item_key} ({fname}) rejected by rights gate: {dec.reason}')

		img_path = Path(item['file_override']) if item.get('file_override') else Path(m['file'])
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
			print(f'[{pos}/{total}] DRY-RUN OK: {item_key} ({dims_tag}) {fname} | {tag}', flush=True)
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
					f'[{pos}/{total}] SKIP higher/equal-res exists {item_key}: '
					f'{top["title"]} ({top["width"]}x{top["height"]}, d={top["hamming"]})',
					flush=True,
				)
				receipts.append({
					'slug': rec.slug,
					'pool': item['pool'],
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
			print(f'[{pos}/{total}] SKIP dup SHA-1 {item_key}: {dups}', flush=True)
			receipts.append({
				'slug': rec.slug,
				'pool': item['pool'],
				'idx': item['idx'],
				'status': 'duplicate_sha1',
				'existing': dups,
				'sha1': sha1_hex,
				'source_url': rec.detail_url,
			})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			continue

		summary = f'Upload public domain 2D archival document/primer ({dims_tag}) from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
		result = upload_to_commons(
			local_path=img_path,
			target_filename=fname,
			wikitext=wt,
			summary=summary,
		)
		if result['sha1'].lower() != sha1_hex.lower() or result['size'] != len(img_bytes):
			raise RuntimeError(f'Post-upload verification mismatch for {item_key}: {result}')

		receipts.append({
			'slug': rec.slug,
			'pool': item['pool'],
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
		print(f'BATCH 67 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
		f'BATCH 67 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, '
		f'redlinks={len(redlinks)} {redlinks}, '
		f'dedup_cache=(cats={len(dedup_cache.get("categories", {}))}, '
		f'info={len(dedup_cache.get("imageinfo", {}))}, '
		f'hashes={len(dedup_cache.get("dhashes", {}))})',
		flush=True,
	)


if __name__ == '__main__':
	main()
