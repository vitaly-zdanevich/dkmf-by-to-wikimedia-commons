'''Upload Batch 82 (26 visually verified photo-free flat 2D official BSSR, Republic of Belarus & USSR state documents from dkmf.by).

Every single uploaded spread was visually inspected on contact sheets to ensure:
1. Genuine official state/government organ document exempt under `PD-BY-exempt`
   or `PD-RU-exempt` (Presidium of the Supreme Soviet of the USSR, Ministry of
   Education of the BSSR, Minsk/Brest Oblast Executive Committees, President of
   the Republic of Belarus / Military Commissariats, Belorussian Military District,
   and Minsk State Pedagogical Institute).
2. Zero glued modern portrait photos, zero 3D covers or metal medals, and zero
   unofficial/non-state party or NGO certificates (explicitly rejecting Umalatova
   1999 certificates, artists' union certificates, and veteran councils).

Highlights (26 items):
- High-resolution official gems (>= 800 px, 3 items):
  2285x842 1957 BSSR Ministry of Education certificate for "Excellence in Public
  Education" (Vydatnik narodnaj asviety); 1024x739 1946 USSR Order Book recording
  three Orders of the Red Star; 800x574 1971 USSR Order Book for Order of the Red
  Banner of Labour.
- USSR Order Books & Medal Certificates (20 items, 1946-1985):
  Orders of the Red Star, Lenin, Red Banner of Labour, Badge of Honor, and 1985
  40th-Anniversary Patriotic War 1st/2nd Class; Medals "For Labour Valour",
  "For Battle Merit", "50/60 Years of the Armed Forces of the USSR", and
  "Veteran of Labour" (signed A. Gorkin, M. Georgadze, T. Menteshashvili).
- BSSR & Republic of Belarus state certificates (3 items):
  1954 Minsk Pedagogical Institute academic transcript, 1972 BSSR Ministry of
  Education "Excellence in Public Education" certificate, and 2004 & 2005
  Presidential Jubilee Medal certificates of the Republic of Belarus.

Supports `--dry-run`, pre-flight live category verification, SHA-1 + perceptual
Commons dedup, incremental receipts in `batch82_receipts.json`, and live audit.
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
	# --- 1. High-Resolution Official State Documents (>= 800 px, 3) ---
	{
		'slug': 'svidetelstvo-k-znaku-vydatnik-narodnai-asvety',
		'page_idx': 1,
		'filename': 'BSSR Ministry of Education Excellence in Public Education badge certificate of M. M. Liavonovic (1957) - Liuban Museum.jpg',
		'description_en': 'High-resolution scan of an official Belarusian-language Ministry of Education of the Belarusian SSR certificate (Order No. 264, 1957) awarding the "Excellence in Public Education" ("Vydatnik narodnaj asviety") badge to teacher Maryja Martynau̇na Liavonovic of Liuban Secondary School No. 1 (Liuban Museum of People\'s Glory).',
		'categories': ('Education in Belarus', 'Awards of Belarus', 'Documents of Belarus', 'Liubań District', '1957 in Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Выдатнік народнай асветы 1957 Леонович',),
		'dedup_categories': ('Education in Belarus',),
	},
	{
		'slug': 'knizhka-ordenskaia-k-ordenu-krasnaia-zvezdy',
		'page_idx': 2,
		'filename': 'USSR Order Book A No. 414224 recording three Orders of the Red Star of N. P. Kapustin (1946) - Liuban Museum.jpg',
		'description_en': 'High-resolution scan of official USSR Order Book (A No. 414224, 1946) recording three Orders of the Red Star (Nos. 1863660, 1909781, and 2865339) awarded to N. P. Kapustin, countersigned by Presidium Secretary Alexander Gorkin (Liuban Museum of People\'s Glory).',
		'categories': ('Order of the Red Star', 'Documents of the Soviet Union', '1946 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Капустин орденская книжка 414224',),
		'dedup_categories': ('Order of the Red Star',),
	},
	{
		'slug': 'knizhka-ordenskaia-k-ordenu-trudovogo-krasnogo-znameni',
		'page_idx': 2,
		'filename': 'USSR Order Book Zh No. 457874 for Order of the Red Banner of Labour No. 636831 of M. M. Liavonovic (20 Jul 1971) - Liuban Museum.jpg',
		'description_en': 'Official USSR Order Book (Zh No. 457874) issued on 20 July 1971 for Order of the Red Banner of Labour No. 636831 awarded to educator Maryja Martynau̇na Liavonovic, bearing the Presidium seal and signature of M. Georgadze (Liuban Museum of People\'s Glory).',
		'categories': ('Order of the Red Banner of Labour', 'Documents of the Soviet Union', '1971 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Леонович орденская книжка 457874 1971',),
		'dedup_categories': ('Order of the Red Banner of Labour',),
	},
	# --- 2. USSR Order Books (1946-1985, 9) ---
	{
		'slug': 'dokument-nagradnoi-knizhka-ordenskaia-k-ordenu-krasnoi-zvezdy-1',
		'page_idx': 2,
		'filename': 'USSR Order Book No. 822185 for Order of the Red Star No. 938967 of R. I. Kaliadka (28 Jun 1946) - Liuban Museum.jpg',
		'description_en': 'Official USSR Order Book (No. 822185) issued on 28 June 1946 for Order of the Red Star No. 938967 awarded to Ryhor Ivanavic Kaliadka, signed by Presidium Secretary A. Gorkin (Liuban Museum of People\'s Glory).',
		'categories': ('Order of the Red Star', 'Documents of the Soviet Union', '1946 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Колядко орденская книжка 822185',),
		'dedup_categories': ('Order of the Red Star',),
	},
	{
		'slug': 'knizhka-ordenskaia-k-ordenam-krasnoi-zvezdy',
		'page_idx': 2,
		'filename': 'USSR Order Book No. 515906 recording two Orders of the Red Star of Lt. S. P. Machunou (14 May 1946) - Liuban Museum.jpg',
		'description_en': 'Official USSR Order Book (No. 515906) issued on 14 May 1946 recording two Orders of the Red Star (Nos. 1038639 and 1266031) awarded to Lieutenant Siamion Piatrovic Machunou, signed by Presidium Secretary A. Gorkin (Liuban Museum of People\'s Glory).',
		'categories': ('Order of the Red Star', 'Documents of the Soviet Union', '1946 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Махунов орденская книжка 515906',),
		'dedup_categories': ('Order of the Red Star',),
	},
	{
		'slug': 'knizhka-ordenskaia-k-ordenu-krasnoi-zvezdy',
		'page_idx': 2,
		'filename': 'USSR Order Book No. 822170 for Order of the Red Star No. 1907226 of A. J. Rusin (25 Jun 1946) - Liuban Museum.jpg',
		'description_en': 'Official USSR Order Book (No. 822170) issued on 25 June 1946 for Order of the Red Star No. 1907226 awarded to Anatol Jakaulevic Rusin, signed by Presidium Secretary A. Gorkin (Liuban Museum of People\'s Glory).',
		'categories': ('Order of the Red Star', 'Documents of the Soviet Union', '1946 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Русин орденская книжка 822170',),
		'dedup_categories': ('Order of the Red Star',),
	},
	{
		'slug': 'dokument-nagradnoi-knizhka-ordenskaia-k-ordenam-lenina-i-trudovogo-krasnogo-znameni',
		'page_idx': 2,
		'filename': 'USSR Order Book V No. 695306 recording two Orders of Lenin and Red Banner of Labour of T. J. Smirnou (8 May 1948) - Liuban Museum.jpg',
		'description_en': 'Official USSR Order Book (V No. 695306) issued on 8 May 1948 to Tsimafiej Jahoravic Smirnou recording Order of Lenin No. 69076, Order of the Red Banner of Labour No. 113024, and second Order of Lenin No. 127071, signed by Presidium Secretary A. Gorkin (Liuban Museum of People\'s Glory).',
		'categories': ('Order of Lenin', 'Order of the Red Banner of Labour', 'Documents of the Soviet Union', '1948 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Смирнов орденская книжка 695306',),
		'dedup_categories': ('Order of Lenin',),
	},
	{
		'slug': 'knizhka-ordenskaja-k-ordenu-znak-pocheta-marshina-nikolaja-timofeevicha-2',
		'page_idx': 2,
		'filename': 'USSR Order Book V No. 971774 for Order of the Badge of Honor No. 105735 of M. C. Marsyn (24 Jan 1949) - Baranavicy Museum.jpg',
		'description_en': 'Official USSR Order Book (V No. 971774) issued on 24 January 1949 for Order of the Badge of Honor No. 105735 awarded to Mikalaj Cimafiejevic Marsyn, signed by Presidium Secretary A. Gorkin (Baranavicy Local History Museum).',
		'categories': ('Order of the Badge of Honor', 'Documents of the Soviet Union', '1949 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Маршин орденская книжка 971774',),
		'dedup_categories': ('Order of the Badge of Honor',),
	},
	{
		'slug': 'knizhka-ordenskaja-k-ordenu-znak-pocheta-marshina-nikolaja-timofeevicha',
		'page_idx': 1,
		'filename': 'USSR Order Book Zh No. 458080 for Order of the Badge of Honor No. 561593 of M. C. Marsyn (29 Jul 1971) - Baranavicy Museum.jpg',
		'description_en': 'Official USSR Order Book (Zh No. 458080) issued on 29 July 1971 for Order of the Badge of Honor No. 561593 awarded to Mikalaj Cimafiejevic Marsyn by Decree of 16 June 1971, signed by M. Georgadze (Baranavicy Local History Museum).',
		'categories': ('Order of the Badge of Honor', 'Documents of the Soviet Union', '1971 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Маршин орденская книжка 458080',),
		'dedup_categories': ('Order of the Badge of Honor',),
	},
	{
		'slug': 'knizhka-ordenskaia-nagrazhdennogo-ordenom-otechestvennoi-voiny-i-stepeni',
		'page_idx': 1,
		'filename': 'USSR Order Book G No. 134893 for 1985 Order of the Patriotic War 1st Class of J. F. Samusievic (11 Mar 1985) - Liuban Museum.jpg',
		'description_en': 'Official 40th-Anniversary USSR Order Book (G No. 134893) for Order of the Patriotic War 1st Class No. 1297557 awarded to Jakau Fiodaravic Samusievic by Decree of 11 March 1985, signed by T. Menteshashvili (Liuban Museum of People\'s Glory).',
		'categories': ('Order of the Patriotic War', 'Documents of the Soviet Union', '1985 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Самусевич орденская книжка 134893',),
		'dedup_categories': ('Order of the Patriotic War',),
	},
	{
		'slug': 'knizhka-ordenskaia-nagrazhdennogo-ordenom-otechestvennoi-voiny-i-stepeni-1-1',
		'page_idx': 1,
		'filename': 'USSR Order Book V No. 667110 for 1985 Order of the Patriotic War 1st Class of A. J. Rusin (11 Mar 1985) - Liuban Museum.jpg',
		'description_en': 'Official 40th-Anniversary USSR Order Book (V No. 667110) for Order of the Patriotic War 1st Class No. 937461 awarded to Anatol Jakaulevic Rusin by Decree of 11 March 1985, signed by T. Menteshashvili (Liuban Museum of People\'s Glory).',
		'categories': ('Order of the Patriotic War', 'Documents of the Soviet Union', '1985 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Русин орденская книжка 667110',),
		'dedup_categories': ('Order of the Patriotic War',),
	},
	{
		'slug': 'knizhka-ordenskaja-k-ordenu-otechestvennoji-vojini--stepeni-marshina-nikolaja-timofeevicha',
		'page_idx': 1,
		'filename': 'USSR Order Book D No. 835058 for 1985 Order of the Patriotic War 2nd Class of M. C. Marsyn (11 Mar 1985) - Baranavicy Museum.jpg',
		'description_en': 'Official 40th-Anniversary USSR Order Book (D No. 835058) for Order of the Patriotic War 2nd Class No. 2005258 awarded to Mikalaj Cimafiejevic Marsyn by Decree of 11 March 1985, signed by T. Menteshashvili (Baranavicy Local History Museum).',
		'categories': ('Order of the Patriotic War', 'Documents of the Soviet Union', '1985 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Маршин орденская книжка 835058',),
		'dedup_categories': ('Order of the Patriotic War',),
	},
	# --- 3. USSR State Medal Certificates (1951-1981, 10) ---
	{
		'slug': 'udostoverenie-k-medali-za-trudovuju-doblest-marshina-nikolaja-timofeevicha',
		'page_idx': 1,
		'filename': 'USSR Medal For Labour Valour certificate G No. 940900 of M. C. Marsyn signed by A. Gorkin (4 Aug 1951) - Baranavicy Museum.jpg',
		'description_en': 'Official USSR Medal Certificate (G No. 940900) for the Medal "For Labour Valour" issued on 4 August 1951 to Mikalaj Cimafiejevic Marsyn, signed by Supreme Soviet Presidium Secretary Alexander Gorkin (Baranavicy Local History Museum).',
		'categories': ('Medal "For Labour Valour"', 'Certificates of the Soviet Union', '1951 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Маршин За трудовую доблесть 940900',),
		'dedup_categories': ('Medal "For Labour Valour"',),
	},
	{
		'slug': 'udostoverenie-k-medali-zh--696396-za-boevie-zaslugi-kurzina-stepana-vasilevicha',
		'page_idx': 2,
		'filename': 'USSR Medal For Battle Merit certificate Zh No. 696396 of partisan chief of staff S. V. Kurzin (18 Nov 1967) - Baranavicy Museum.jpg',
		'description_en': 'Official USSR Medal Certificate (Zh No. 696396) for the Medal "For Battle Merit" issued on 18 November 1967 to former partisan brigade chief of staff Sciapan Kurzin, signed by Presidium Secretary M. Georgadze (Baranavicy Local History Museum).',
		'categories': ('Medal "For Battle Merit"', 'Certificates of the Soviet Union', '1967 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Курзин За боевые заслуги 696396',),
		'dedup_categories': ('Medal "For Battle Merit"',),
	},
	{
		'slug': 'svidetelstvo-k-medali-50-let-vooruzhennykh-sil-sssr',
		'page_idx': 1,
		'filename': 'USSR Jubilee Medal 50 Years of the Armed Forces certificate of R. F. Kaliada in Kapyl District (23 Feb 1968) - Liuban Museum.jpg',
		'description_en': 'Official USSR Jubilee Medal certificate ("50 Years of the Armed Forces of the USSR", Decree of 26 December 1967) presented on 23 February 1968 by the Kapyl District Military Commissariat to Ryhor Fiodaravic Kaliada (Liuban Museum of People\'s Glory).',
		'categories': ('Jubilee Medal "50 Years of the Armed Forces of the USSR"', 'Certificates of the Soviet Union', 'Kapyĺ District', '1968 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Коляда 50 лет Вооруженных сил 1968',),
		'dedup_categories': ('Jubilee Medal "50 Years of the Armed Forces of the USSR"',),
	},
	{
		'slug': 'udostoverenie-k-iubileinoi-medali-50-let-vooruzhennykh-sil-sssr-5',
		'page_idx': 1,
		'filename': 'USSR Jubilee Medal 50 Years of the Armed Forces certificate of M. F. Simanovic in Liuban District (22 Feb 1968) - Liuban Museum.jpg',
		'description_en': 'Official USSR Jubilee Medal certificate ("50 Years of the Armed Forces of the USSR", Decree of 26 December 1967) presented on 22 February 1968 by the Liuban District Military Commissariat to Maksim Fiodaravic Simanovic (Liuban Museum of People\'s Glory).',
		'categories': ('Jubilee Medal "50 Years of the Armed Forces of the USSR"', 'Certificates of the Soviet Union', 'Liubań District', '1968 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Симанович 50 лет Вооруженных сил 1968',),
		'dedup_categories': ('Jubilee Medal "50 Years of the Armed Forces of the USSR"',),
	},
	{
		'slug': 'udostoverenie-k-iubileinoi-medali-50-let-vooruzhennykh-sil-sssr-2',
		'page_idx': 1,
		'filename': 'USSR Jubilee Medal 50 Years of the Armed Forces certificate of J. F. Samusievic in Liuban District (20 Feb 1969) - Liuban Museum.jpg',
		'description_en': 'Official USSR Jubilee Medal certificate ("50 Years of the Armed Forces of the USSR", Decree of 26 December 1967) presented on 20 February 1969 by the Liuban District Military Commissariat to Jakau Fiodaravic Samusievic (Liuban Museum of People\'s Glory).',
		'categories': ('Jubilee Medal "50 Years of the Armed Forces of the USSR"', 'Certificates of the Soviet Union', 'Liubań District', '1969 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Самусевич 50 лет Вооруженных сил 1969',),
		'dedup_categories': ('Jubilee Medal "50 Years of the Armed Forces of the USSR"',),
	},
	{
		'slug': 'udostoverenie-k-medali-veteran-truda-krishtofika-anatolija-ivanovicha',
		'page_idx': 1,
		'filename': 'USSR Medal Veteran of Labour certificate of A. I. Krystofik by Belorussian Military District (4 Nov 1977) - Baranavicy Museum.jpg',
		'description_en': 'Official USSR Medal "Veteran of Labour" certificate issued on 4 November 1977 (Order No. 180 of the Red Banner Belorussian Military District) on behalf of the Presidium of the Supreme Soviet of the USSR to Anatol Ivanavic Krystofik (Baranavicy Local History Museum).',
		'categories': ('Medal "Veteran of Labour"', 'Certificates of the Soviet Union', '1977 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Криштофик Ветеран труда 1977',),
		'dedup_categories': ('Medal "Veteran of Labour"',),
	},
	{
		'slug': 'udostoverenie-k-medali-veteran-truda-marshina-nikolaja-timofeevicha',
		'page_idx': 1,
		'filename': 'USSR Medal Veteran of Labour certificate of M. C. Marsyn by Brest Oblast Executive Committee (17 Jan 1977) - Baranavicy Museum.jpg',
		'description_en': 'Official USSR Medal "Veteran of Labour" certificate issued on 17 January 1977 by decision of the Brest Oblast Executive Committee on behalf of the Presidium of the Supreme Soviet of the USSR to Mikalaj Cimafiejevic Marsyn (Baranavicy Local History Museum).',
		'categories': ('Medal "Veteran of Labour"', 'Certificates of the Soviet Union', '1977 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Маршин Ветеран труда 1977 Брест',),
		'dedup_categories': ('Medal "Veteran of Labour"',),
	},
	{
		'slug': 'svidetelstvo-k-medali-60-let-vooruzhennykh-sil-sssr',
		'page_idx': 1,
		'filename': 'USSR Jubilee Medal 60 Years of the Armed Forces certificate of R. F. Kaliada (1978) - Liuban Museum.jpg',
		'description_en': 'Official USSR Jubilee Medal certificate ("60 Years of the Armed Forces of the USSR", Decree of 28 January 1978) presented in 1978 to Ryhor Fiodaravic Kaliada (Liuban Museum of People\'s Glory).',
		'categories': ('Jubilee Medal "60 Years of the Armed Forces of the USSR"', 'Certificates of the Soviet Union', '1978 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Коляда 60 лет Вооруженных сил 1978',),
		'dedup_categories': ('Jubilee Medal "60 Years of the Armed Forces of the USSR"',),
	},
	{
		'slug': 'svidetelstvo-k-medali-veteran-truda',
		'page_idx': 1,
		'filename': 'USSR Medal Veteran of Labour certificate of R. F. Kaliada by Minsk Oblast Executive Committee (8 Dec 1980) - Liuban Museum.jpg',
		'description_en': 'Official USSR Medal "Veteran of Labour" certificate issued on 8 December 1980 by decision of the Minsk Oblast Executive Committee on behalf of the Presidium of the Supreme Soviet of the USSR to Ryhor Fiodaravic Kaliada (Liuban Museum of People\'s Glory).',
		'categories': ('Medal "Veteran of Labour"', 'Certificates of the Soviet Union', '1980 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Коляда Ветеран труда 1980 Минск',),
		'dedup_categories': ('Medal "Veteran of Labour"',),
	},
	{
		'slug': 'udostoverenie-k-medali-veteran-truda-3-1',
		'page_idx': 1,
		'filename': 'USSR Medal Veteran of Labour certificate of A. J. Rusin by Minsk Oblast Executive Committee (26 Jan 1981) - Liuban Museum.jpg',
		'description_en': 'Official USSR Medal "Veteran of Labour" certificate issued on 26 January 1981 by decision of the Minsk Oblast Executive Committee on behalf of the Presidium of the Supreme Soviet of the USSR to Anatol Jakaulevic Rusin (Liuban Museum of People\'s Glory).',
		'categories': ('Medal "Veteran of Labour"', 'Certificates of the Soviet Union', '1981 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Русин Ветеран труда 1981 Минск',),
		'dedup_categories': ('Medal "Veteran of Labour"',),
	},
	# --- 4. BSSR & Republic of Belarus Official State Documents (4) ---
	{
		'slug': 'vypiska-iz-zachetnoi-vedomosti',
		'page_idx': 0,
		'filename': 'Minsk State Pedagogical Institute official academic transcript No. 1906 of J. F. Samusievic (12 Mar 1954) - Liuban Museum.jpg',
		'description_en': 'Official academic grade transcript (Vypiska iz zachetnoi vedomosti No. 1906, appendix to Diploma No. 696937) issued on 12 March 1954 by the Maxim Gorky Minsk State Pedagogical Institute to history graduate Jakau Fiodaravic Samusievic (Liuban Museum of People\'s Glory).',
		'categories': ('Belarusian State Pedagogical University', 'Documents of Belarus', '1954 in Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Выписка из зачетной ведомости 1954 Самусевич',),
		'dedup_categories': ('Belarusian State Pedagogical University',),
	},
	{
		'slug': 'dokument-nagradnoi-udostoverenie-k-znaku-vydatnik-narodnai-asvety',
		'page_idx': 1,
		'filename': 'BSSR Ministry of Education Excellence in Public Education certificate No. 89-k of P. R. Dauhucyc (15 May 1972) - Liuban Museum.jpg',
		'description_en': 'Official Belarusian-language Ministry of Education of the Belarusian SSR certificate (No. 89-k, 15 May 1972) awarding the "Excellence in Public Education" ("Vydatnik narodnaj asviety") badge to school principal Paviel Ryhoravic Dauhucyc (Liuban Museum of People\'s Glory).',
		'categories': ('Education in Belarus', 'Awards of Belarus', 'Documents of Belarus', 'Liubań District', '1972 in Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Выдатнік народнай асветы 1972 Долгучиц',),
		'dedup_categories': ('Education in Belarus',),
	},
	{
		'slug': 'udostoverenie-k-iubileinoi-medali-60-god-vyzvalennia-respubliki-belarus-ad-niametcka-fashystckikh-zakhopnikau',
		'page_idx': 1,
		'filename': 'Republic of Belarus Jubilee Medal 60 Years of Liberation certificate of J. F. Samusievic (5 Nov 2004) - Liuban Museum.jpg',
		'description_en': 'Official Republic of Belarus state medal certificate for the Jubilee Medal "60 Years of Liberation of the Republic of Belarus from German-Fascist Invaders", presented on 5 November 2004 by the Liuban District Military Commissariat on behalf of the President of the Republic of Belarus to Jakau Fiodaravic Samusievic (Liuban Museum of People\'s Glory).',
		'categories': ('Medals of Belarus', 'Awards of Belarus', 'Documents of Belarus', 'Liubań District', '2004 in Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('60 год вызвалення Рэспублікі Беларусь 2004 Самусевич',),
		'dedup_categories': ('Medals of Belarus',),
	},
	{
		'slug': 'null-1-16-3',
		'page_idx': 1,
		'filename': 'Republic of Belarus Jubilee Medal 60 Years of Victory certificate of J. F. Samusievic (8 Apr 2005) - Liuban Museum.jpg',
		'description_en': 'Official Republic of Belarus state medal certificate for the Jubilee Medal "60 Years of Victory in the Great Patriotic War 1941-1945", presented on 8 April 2005 by the Liuban District Military Commissariat on behalf of the President of the Republic of Belarus to Jakau Fiodaravic Samusievic (Liuban Museum of People\'s Glory).',
		'categories': ('Jubilee Medal "60 Years of Victory in the Great Patriotic War 1941–1945"', 'Medals of Belarus', 'Documents of Belarus', 'Liubań District', '2005 in Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('60 лет Победы 2005 Любань Самусевич',),
		'dedup_categories': ('Medals of Belarus',),
	},
]


def main() -> None:
	'''Dry-run or execute Batch 82 uploads to Wikimedia Commons.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	pywikibot.config.usernames['commons']['commons'] = 'Vitaly Zdanevich'
	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	meta_by_slug = {
		entry['slug']: entry
		for entry in json.loads(Path('downloads/batch82_official_docs/meta.json').read_text(encoding='utf-8'))
	}

	all_cats = sorted({f'Category:{c}' for it in ITEMS for c in it['categories']} | {f'Category:{DKMF_COMMON_CATEGORY}'})
	missing_or_bad: list[str] = []
	for i in range(0, len(all_cats), 40):
		chunk = all_cats[i:i + 40]
		res = commons_site.simple_request(
			action='query',
			titles='|'.join(chunk),
			redirects='1',
			prop='templates',
			tltemplates='Template:Category redirect',
			tllimit='max',
		).submit()
		if res['query'].get('redirects'):
			missing_or_bad.append(f'REDIRECT: {res["query"]["redirects"]}')
		for p in res['query']['pages'].values():
			if 'missing' in p:
				missing_or_bad.append(f'MISSING: {p["title"]}')
			if p.get('templates'):
				missing_or_bad.append(f'SOFT_REDIR: {p["title"]}')
	if missing_or_bad:
		raise RuntimeError('Category validation errors:\n' + '\n'.join(missing_or_bad))

	receipts_path = Path('batch82_receipts.json')
	receipts: list[dict[str, Any]] = (
		json.loads(receipts_path.read_text(encoding='utf-8'))
		if receipts_path.exists() and not dry_run
		else []
	)
	done_slugs = {r['slug'] for r in receipts}
	dedup_cache: dict[str, Any] = {}
	seen_filenames: set[str] = set()
	total = len(ITEMS)

	for pos, item in enumerate(ITEMS, 1):
		slug = item['slug']
		fname = item['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate target filename: {fname}')
		seen_filenames.add(fname)
		if len(fname.encode('utf-8')) > 235:
			raise ValueError(f'Filename too long: {fname}')

		m = meta_by_slug[slug]
		rec = parse_exhibit_json(dict(m['raw']))

		if not dry_run and slug in done_slugs:
			print(f'[{pos}/{total}] SKIP already processed {slug}', flush=True)
			continue

		dec = rights.evaluate_rights(
			rec,
			visual_2d_verified=True,
			current_year=2026,
			**item['rights_kwargs'],
		)
		if not dec.eligible:
			raise RuntimeError(f'Rights blocked {slug}: {dec.reason}')

		file_entry = m['all_files'][item['page_idx']]
		fpath = Path(file_entry['file'])
		if not fpath.exists():
			raise FileNotFoundError(f'Missing image file for {slug}: {fpath}')
		img_bytes = fpath.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()
		with Image.open(fpath) as im:
			img_w, img_h = im.size
		dims_tag = f'{img_w}x{img_h} px'

		wt = build_commons_wikitext(
			rec,
			dec,
			description_en=item['description_en'],
			categories=item['categories'],
			use_artwork_template=False,
			image_url=file_entry['url'],
		)
		if f'[[Category:{DKMF_COMMON_CATEGORY}]]' not in wt:
			raise RuntimeError(f'Missing shared category for {slug}')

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
					f'[{pos}/{total}] SKIP higher/equal-res exists {slug}: '
					f'{top["title"]} ({top["width"]}x{top["height"]}, d={top["hamming"]})',
					flush=True,
				)
				receipts.append({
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
			print(f'[{pos}/{total}] SKIP dup SHA-1 {slug}: {dups}', flush=True)
			receipts.append({
				'slug': slug,
				'status': 'duplicate_sha1',
				'existing': dups,
				'sha1': sha1_hex,
				'source_url': rec.detail_url,
			})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			continue

		summary = f'Upload public domain 2D official state document ({dims_tag}) from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
		result = upload_to_commons(
			local_path=fpath,
			target_filename=fname,
			wikitext=wt,
			summary=summary,
		)
		if result['sha1'].lower() != sha1_hex.lower() or result['size'] != len(img_bytes):
			raise RuntimeError(f'Post-upload verification mismatch for {slug}: {result}')

		receipts.append({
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
		print(f'BATCH 82 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
	print(f'BATCH 82 LIVE AUDIT: uploaded={len(uploaded_titles)}/{total} warnings={len(bad)} redlinks={len(redlinks)}', flush=True)
	if bad or redlinks:
		print('BAD:', bad, 'REDLINKS:', redlinks, flush=True)
		sys.exit(1)


if __name__ == '__main__':
	main()
