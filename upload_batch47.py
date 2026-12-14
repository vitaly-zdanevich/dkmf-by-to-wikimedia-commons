'''Upload Batch 47 (47 visually verified flat 2D archival and official state documents from dkmf.by).

Covers:
- 19 pre-1931 archival documents: 5 plates from the 1891 Vilna Museum of
  Antiquities catalog (Lahoysk Museum), architectural survey plan of Nesvizh
  Town Hall (1901-1921), 1904/1912 172nd Lida Infantry Regiment clergy/confession
  register, 1851-1877 Kostyki church register, 1912 Uzda parish construction
  contract, Kapyl 1723/1902 parish extracts and 1920 Rymataushchyna cadastral
  plan, 1917 Imperial teaching diplomas, 1913 Hrodna notarial extract, and
  1907-1915 official land/hay rent receipts.
- 28 post-1930 official BSSR, Republic of Belarus, and USSR state award
  certificates, Order Books, Red Army Supreme Commander citations, Belarusian
  State University 1959 diploma, 1944 Lida Pedagogical School certificate,
  1970 BSSR Supreme Soviet Honorary Certificate, and Order of Francysk Skaryna
  certificate (all without modern studio portraits, under PD-BY-exempt or
  PD-RU-exempt).

Supports `--dry-run`, SHA-1 deduplication, incremental receipts in
`batch47_receipts.json`, and a post-upload live Commons audit.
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
	# --- 1. Pre-1931 Archival & Official Documents (19) ---
	{
		'idx': 17,
		'filename': 'Vilna Museum of Antiquities photographic catalog plate Exhibition Halls (1891) - Lahoysk Museum.jpg',
		'description_en': 'Original photographic plate "Залы музея" (Exhibition Halls) from the 1891 catalog of the Vilna Museum of Antiquities (Lahoysk Historical and Local Lore Museum).',
		'categories': ('Museum of Antiquities in Vilnius', 'History of Vilnius', 'Documents of the Russian Empire'),
		'rights_kwargs': {},
	},
	{
		'idx': 43,
		'filename': 'Vilna Museum of Antiquities catalog Table VII description sheet (1891) - Lahoysk Museum.jpg',
		'description_en': 'Printed descriptive text sheet "Таблица VII" from the 1891 catalog of the Vilna Museum of Antiquities (Lahoysk Historical and Local Lore Museum).',
		'categories': ('Museum of Antiquities in Vilnius', 'History of Vilnius', 'Documents of the Russian Empire'),
		'rights_kwargs': {},
	},
	{
		'idx': 44,
		'filename': 'Vilna Museum of Antiquities photographic catalog plate archaeological daggers and artifacts (1891) - Lahoysk Museum.jpg',
		'description_en': 'Original photographic plate of archaeological artifacts and daggers from the 1891 catalog of the Vilna Museum of Antiquities (Lahoysk Historical and Local Lore Museum).',
		'categories': ('Museum of Antiquities in Vilnius', 'History of Vilnius', 'Documents of the Russian Empire'),
		'rights_kwargs': {},
	},
	{
		'idx': 45,
		'filename': 'Vilna Museum of Antiquities photographic catalog plate equestrian figure Table I (1891) - Lahoysk Museum.jpg',
		'description_en': 'Original photographic plate "Таб. I" depicting a historical equestrian figure from the 1891 catalog of the Vilna Museum of Antiquities (Lahoysk Historical and Local Lore Museum).',
		'categories': ('Museum of Antiquities in Vilnius', 'History of Vilnius', 'Documents of the Russian Empire'),
		'rights_kwargs': {},
	},
	{
		'idx': 46,
		'filename': 'Vilna Museum of Antiquities photographic catalog plate medieval chains and enkolpions Table II (1891) - Lahoysk Museum.jpg',
		'description_en': 'Original photographic plate "Таб. II" depicting medieval chains and pectoral reliquaries from the 1891 catalog of the Vilna Museum of Antiquities (Lahoysk Historical and Local Lore Museum).',
		'categories': ('Museum of Antiquities in Vilnius', 'History of Vilnius', 'Documents of the Russian Empire'),
		'rights_kwargs': {},
	},
	{
		'idx': 41,
		'filename': 'Projekt istniejacego gmachu Magistratu w Nieswiezu architectural plan of Nesvizh Town Hall (1901-1921) - Nesvizh Museum.jpg',
		'description_en': 'Architectural survey plan "Projekt istniejącego gmachu Magistratu w Nieświeżu" showing the ground plan and dimensions of the historical Nesvizh Town Hall, 1901-1921 (National Historical and Cultural Museum-Reserve Nesvizh).',
		'categories': ('Town hall in Niasviž', 'Niasviž', 'Architectural drawings', 'History of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Polishsymbol'},
	},
	{
		'idx': 31,
		'filename': '172nd Lida Infantry Regiment Church clergy register Klirovaya vedomost (1904-1912) - Lida Museum.jpg',
		'description_en': 'High-resolution title page of the clergy and parish register ("Клировая ведомость церкви 172-го пехотного Лидского полка") (Lida Historical and Art Museum).',
		'categories': ('Lida', 'Parish registers', 'Documents of the Russian Empire', 'History of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt'},
	},
	{
		'idx': 23,
		'filename': 'Kostyki Orthodox Church income and expenditure register open spread (1851-1877) - Minsk Regional Museum.jpg',
		'description_en': 'Open spread of the 1851-1877 financial ledger of Kostyki parish church (Minsk Regional Museum of Local Lore).',
		'categories': ('Parish registers', 'Documents of the Russian Empire', 'History of Belarus'),
		'rights_kwargs': {},
	},
	{
		'idx': 27,
		'filename': 'Uzda Orthodox parish assembly church construction contract (1912) - Uzda Museum.jpg',
		'description_en': 'Official 1912 parish assembly agreement of Uzda parishioners undertaking delivery of timber, bricks, and stone for church construction (Uzda District Historical and Local Lore Museum).',
		'categories': ('Uzda District', 'Documents of the Russian Empire', 'History of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt'},
	},
	{
		'idx': 32,
		'filename': 'Kapyl Roman Catholic parish baptismal metric extract for 1723 entry - Kapyl Museum.jpg',
		'description_en': 'Certified Imperial Russian extract from the Kapyl Roman Catholic parish baptismal register citing a 1723 entry, bearing official revenue stamps (Kapyl District Local Lore Museum).',
		'categories': ('Kapyĺ', 'Parish registers', 'Documents of the Russian Empire'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt'},
	},
	{
		'idx': 33,
		'filename': 'Kapyl parish marriage metric register extract with Imperial stamps (1902) - Kapyl Museum.jpg',
		'description_en': 'Certified 1902 Imperial Russian marriage metric extract bearing four official revenue stamps (Kapyl District Local Lore Museum).',
		'categories': ('Kapyĺ', 'Parish registers', 'Documents of the Russian Empire'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt'},
	},
	{
		'idx': 34,
		'filename': 'Cadastral land survey plan of Zastenok Rymataushchyna Novy Dvor (1920) - Kapyl Museum.jpg',
		'description_en': 'Hand-drawn 1920 Polish-language cadastral land survey plan of Zastenok Rymataushchyna / khutor Novy Dvor No. 4 (Kapyl District Local Lore Museum).',
		'categories': ('Kapyĺ', 'Documents of Belarus', 'History of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Polishsymbol'},
	},
	{
		'idx': 37,
		'filename': 'Imperial Russian church singing teaching certificate for Feodora Khromova (1917) - Drybin Museum.jpg',
		'description_en': 'Official 1917 Russian Empire certificate authorizing Feodora Sofronovna Khromova to teach church singing (Drybin District Historical and Ethnographic Museum).',
		'categories': ('Drybin District', 'Documents of the Russian Empire'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt'},
	},
	{
		'idx': 39,
		'filename': 'Privolye parish school graduation certificate for Feodora Khromova (1917) - Drybin Museum.jpg',
		'description_en': 'Official 1917 graduation certificate from Privolye two-class parish school issued to Feodora Khromova (Drybin District Historical and Ethnographic Museum).',
		'categories': ('Drybin District', 'Documents of the Russian Empire'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt'},
	},
	{
		'idx': 40,
		'filename': 'Parish school teacher qualification certificate for Feodora Khromova (1917) - Drybin Museum.jpg',
		'description_en': 'Official 1917 qualification certificate granting parish school teacher status to Feodora Khromova (Drybin District Historical and Ethnographic Museum).',
		'categories': ('Drybin District', 'Documents of the Russian Empire'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt'},
	},
	{
		'idx': 42,
		'filename': 'Hrodna Notarial Archive official property extract (1913) - Hudzievichy Museum.jpg',
		'description_en': 'Official 1913 certified extract from the Hrodna Notarial Archive land registry book (Hudzievichy State Literary and Local Lore Museum).',
		'categories': ('Hrodna', 'Documents of the Russian Empire'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt'},
	},
	{
		'idx': 1,
		'filename': 'Imperial Russian land rent receipt No. 614 V. S. Petrova estate (1 February 1915) - Lyuban Museum.jpg',
		'description_en': 'Official printed and handwritten land rent receipt No. 614 dated 1 February 1915 for 9 rubles on the estate of V. S. Petrova (Lyuban Museum of People\'s Glory).',
		'categories': ('Liubań District', 'Receipts', 'Documents of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU', 'allow_anonymous_override': True},
	},
	{
		'idx': 3,
		'filename': 'Imperial Russian land rent receipt No. 248 V. S. Petrova estate (14 August 1910) - Lyuban Museum.jpg',
		'description_en': 'Official printed and handwritten land rent receipt No. 248 dated 14 August 1910 for 15 rubles on the estate of V. S. Petrova (Lyuban Museum of People\'s Glory).',
		'categories': ('Liubań District', 'Receipts', 'Documents of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU', 'allow_anonymous_override': True},
	},
	{
		'idx': 10,
		'filename': 'Imperial Russian hay harvest receipt V. S. Petrova estate (25 February 1908) - Lyuban Museum.jpg',
		'description_en': 'Printed and handwritten hay harvest rent receipt dated 25 February 1908 on the estate of V. S. Petrova (Lyuban Museum of People\'s Glory).',
		'categories': ('Liubań District', 'Receipts', 'Documents of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU', 'allow_anonymous_override': True},
	},

	# --- 2. Official Post-1930 BSSR, Republic of Belarus & USSR State Documents (28) ---
	{
		'idx': 49,
		'filename': 'Republic of Belarus Order of Francysk Skaryna certificate cover (2008) - Minsk Regional Museum.jpg',
		'description_en': 'Official cover of Republic of Belarus state award certificate No. 01195 for the Order of Francysk Skaryna bearing the state emblem (Minsk Regional Museum of Local Lore).',
		'categories': ('Order of Francysk Skaryna', 'Orders, decorations and medals of Belarus', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 50,
		'filename': 'USSR Order Book Ordenskaya knizhka official cover (1971) - Minsk Regional Museum.jpg',
		'description_en': 'High-resolution official cover of a 1971 USSR Order Book ("Орденская книжка") for the Order of the Badge of Honor (Minsk Regional Museum of Local Lore).',
		'categories': ('Orders of the Soviet Union', 'Award certificates of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 56,
		'filename': 'USSR Medal For the Defence of the Caucasus official award certificate (1945) - Lyuban Museum.jpg',
		'description_en': 'Official 1945 USSR Supreme Soviet certificate for the Medal "For the Defence of the Caucasus" awarded to Senior Lieutenant S. P. Makhunov (Lyuban Museum of People\'s Glory).',
		'categories': ('Medal "For the Defence of the Caucasus"', 'Award certificates of the Soviet Union', 'Red Army documents'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 59,
		'filename': 'Red Army 992nd Rifle Regiment official wound certificate (22 December 1943) - Myadzel Museum.jpg',
		'description_en': 'Official 1943 Red Army wound certificate ("Справка о ранении") issued by the 992nd Rifle Regiment to Yu. I. Mogilevsky (Myadzel Museum of People\'s Glory).',
		'categories': ('Red Army documents', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 60,
		'filename': 'USSR Medal To a Partisan of the Patriotic War official award certificate (5 August 1947) - Lyuban Museum.jpg',
		'description_en': 'Official 1947 USSR certificate No. 032248 for the Medal "To a Partisan of the Patriotic War" awarded to partisan commissar N. P. Kapustin (Lyuban Museum of People\'s Glory).',
		'categories': ('Medal "To a Partisan of the Patriotic War"', 'Award certificates of the Soviet Union', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 61,
		'filename': 'BSSR Partisan of Belarus official certificate cover Pasvedchanne partyzana Belarusi (1969) - Lyuban Museum.jpg',
		'description_en': 'Official Belarusian-language cover of the BSSR "Partisan of Belarus" certificate ("Пасведчанне партызана Беларусі", 1969) (Lyuban Museum of People\'s Glory).',
		'categories': ('Documents of Belarus', 'Documents of the Soviet Union', 'History of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 62,
		'filename': 'Red Army temporary award certificate for Medal For Courage (7 October 1943) - Lyuban Museum.jpg',
		'description_en': 'Official 1943 Red Army temporary certificate No. 1254318 for the Medal "For Courage" (За отвагу) awarded to Lieutenant S. P. Makhunov (Lyuban Museum of People\'s Glory).',
		'categories': ('Medal "For Courage"', 'Award certificates of the Soviet Union', 'Red Army documents'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 64,
		'filename': 'USSR Medal For the Victory over Germany certificate cover (1946) - Lyuban Museum.jpg',
		'description_en': 'Official 1946 cover of the USSR certificate for the Medal "For the Victory over Germany in the Great Patriotic War 1941-1945" (Lyuban Museum of People\'s Glory).',
		'categories': ('Medal "For the Victory over Germany in the Great Patriotic War 1941–1945"', 'Award certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 66,
		'filename': 'USSR Jubilee Medal 100th Anniversary of Lenin official award certificate (1970) - Lyuban Museum.jpg',
		'description_en': 'Official 1970 USSR Supreme Soviet certificate for the Jubilee Medal "In Commemoration of the 100th Anniversary of the Birth of Vladimir Ilyich Lenin" (Lyuban Museum of People\'s Glory).',
		'categories': ('Award certificates of the Soviet Union', 'Medals of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 68,
		'filename': 'Republic of Belarus Jubilee Medal 60 Years of Liberation of Belarus certificate (2004) - Lyuban Museum.jpg',
		'description_en': 'Official 2004 Republic of Belarus state award certificate for the Jubilee Medal "60 Years of Liberation of the Republic of Belarus from Nazi Invaders" (Lyuban Museum of People\'s Glory).',
		'categories': ('Medals of Belarus', 'Orders, decorations and medals of Belarus', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 73,
		'filename': 'USSR Order of the Patriotic War Order Book cover (1985) - Lyuban Museum.jpg',
		'description_en': 'Official 1985 USSR Order Book cover for recipients of the Order of the Patriotic War (Lyuban Museum of People\'s Glory).',
		'categories': ('Order of the Patriotic War', 'Orders of the Soviet Union', 'Award certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 74,
		'filename': 'Red Army citation booklet Defeat of German Tank Group Southwest of Budapest (March 1945) - Lyuban Museum.jpg',
		'description_en': 'Official March 1945 Red Army citation booklet presented to participants in the defeat of the German tank group southwest of Budapest (Lyuban Museum of People\'s Glory).',
		'categories': ('Red Army documents', 'Award certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 75,
		'filename': 'USSR Medal For the Defence of Stalingrad official award certificate (29 March 1948) - Lyuban Museum.jpg',
		'description_en': 'Official 1948 USSR Supreme Soviet certificate for the Medal "For the Defence of Stalingrad" awarded to B. A. Oleynikov (Lyuban Museum of People\'s Glory).',
		'categories': ('Medal "For the Defence of Stalingrad"', 'Award certificates of the Soviet Union', 'Red Army documents'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 76,
		'filename': 'Red Army citation booklet Victorious Battles in Hungary Austria Czechoslovakia (1945) - Lyuban Museum.jpg',
		'description_en': 'Official 1945 Red Army citation booklet presented to participants in battles in Hungary, Austria, and Czechoslovakia, March-May 1945 (Lyuban Museum of People\'s Glory).',
		'categories': ('Red Army documents', 'Award certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 77,
		'filename': 'USSR Medal For the Capture of Budapest official award certificate (24 August 1946) - Lyuban Museum.jpg',
		'description_en': 'Official 1946 USSR Supreme Soviet certificate No. A 041485 for the Medal "For the Capture of Budapest" awarded to Captain M. F. Krepsky (Lyuban Museum of People\'s Glory).',
		'categories': ('Medal "For the Capture of Budapest"', 'Award certificates of the Soviet Union', 'Red Army documents'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 87,
		'filename': 'Republic of Belarus Jubilee Medal 50 Years of Victory certificate cover (1995) - Lyuban Museum.jpg',
		'description_en': 'Official 1995 Belarusian-language certificate cover for the Jubilee Medal "50 Years of Victory in the Great Patriotic War" issued by Presidential Decree of Belarus (Lyuban Museum of People\'s Glory).',
		'categories': ('Medals of Belarus', 'Orders, decorations and medals of Belarus', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 88,
		'filename': 'Republic of Belarus Medal of Zhukov official certificate cover (1996) - Lyuban Museum.jpg',
		'description_en': 'Official 1996 Belarusian-language certificate cover for the Medal of Zhukov bearing the emblem of the Republic of Belarus (Lyuban Museum of People\'s Glory).',
		'categories': ('Medals of Belarus', 'Orders, decorations and medals of Belarus', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 90,
		'filename': 'Supreme Soviet of the BSSR Honorary Certificate Pochetnaia Gramota (5 May 1970) - Lyuban Museum.jpg',
		'description_en': 'Official 5 May 1970 Honorary Certificate ("Почётная грамота") of the Presidium of the Supreme Soviet of the Byelorussian SSR (Lyuban Museum of People\'s Glory).',
		'categories': ('Award certificates of the Soviet Union', 'Documents of Belarus', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 93,
		'filename': 'USSR Medal For Battle Merit official certificate interior (1965) - Lyuban Museum.jpg',
		'description_en': 'Official 1965 interior spread of a USSR certificate No. E 834300 for the Medal "For Battle Merit" (За боевые заслуги) (Lyuban Museum of People\'s Glory).',
		'categories': ('Medal "For Battle Merit"', 'Award certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 96,
		'filename': 'USSR Medal For the Liberation of Warsaw official award certificate (9 February 1946) - Lyuban Museum.jpg',
		'description_en': 'Official 1946 USSR Supreme Soviet certificate No. A 039221 for the Medal "For the Liberation of Warsaw" awarded to Captain M. F. Krepsky (Lyuban Museum of People\'s Glory).',
		'categories': ('Medal "For the Liberation of Warsaw"', 'Award certificates of the Soviet Union', 'Red Army documents'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 97,
		'filename': 'USSR Medal For the Defence of Leningrad official award certificate (29 July 1943) - Lyuban Museum.jpg',
		'description_en': 'Official 1943 USSR Supreme Soviet certificate No. Н 01760 for the Medal "For the Defence of Leningrad" awarded to M. F. Krepsky (Lyuban Museum of People\'s Glory).',
		'categories': ('Medal "For the Defence of Leningrad"', 'Award certificates of the Soviet Union', 'Red Army documents'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 98,
		'filename': 'USSR Order Book interior Order of the Red Star and Order of the Red Banner (1948) - Lyuban Museum.jpg',
		'description_en': 'Official 1948 USSR Order Book interior spread No. A 996065 recording awards of the Order of the Red Star and Order of the Red Banner (Lyuban Museum of People\'s Glory).',
		'categories': ('Orders of the Soviet Union', 'Award certificates of the Soviet Union', 'Red Army documents'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 102,
		'filename': 'USSR Medal For the Liberation of Prague official award certificate (20 July 1946) - Lyuban Museum.jpg',
		'description_en': 'Official 1946 USSR Supreme Soviet certificate No. A 232080 for the Medal "For the Liberation of Prague" awarded to Senior Sergeant A. Ye. Rosin (Lyuban Museum of People\'s Glory).',
		'categories': ('Medal "For the Liberation of Prague"', 'Award certificates of the Soviet Union', 'Red Army documents'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 103,
		'filename': 'USSR Medal For the Victory over Germany official certificate interior (22 January 1946) - Lyuban Museum.jpg',
		'description_en': 'Official 1946 interior spread of USSR Supreme Soviet certificate No. A 0336814 for the Medal "For the Victory over Germany in the Great Patriotic War 1941-1945" (Lyuban Museum of People\'s Glory).',
		'categories': ('Medal "For the Victory over Germany in the Great Patriotic War 1941–1945"', 'Award certificates of the Soviet Union', 'Red Army documents'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 116,
		'filename': 'Belarusian State University History Faculty bilingual diploma (Minsk, 1959) - Lyuban Museum.jpg',
		'description_en': 'Official 1959 Belarusian-and-Russian diploma No. Н 652109 of the History Faculty of Belarusian State University named after V. I. Lenin in Minsk (Lyuban Museum of People\'s Glory).',
		'categories': ('Belarusian State University', 'Diplomas of the Soviet Union', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 127,
		'filename': 'Red Army Supreme Commander citation certificate for Oder crossing and capture of Stettin (26 April 1945) - Minsk Regional Museum.jpg',
		'description_en': 'Official 26 April 1945 Red Army Supreme Commander citation certificate for forcing the Oder River and capturing Stettin, awarded to Junior Sergeant K. K. Dorokh (Minsk Regional Museum of Local Lore).',
		'categories': ('Red Army documents', 'Award certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 130,
		'filename': 'USSR Order of the Patriotic War 2nd Class official Order Book interior (1985) - Kalinkavichy Museum.jpg',
		'description_en': 'Official 1985 USSR Order Book No. 561061 for the 40th-anniversary award of the Order of the Patriotic War, 2nd Class (Kalinkavichy Local Lore Museum).',
		'categories': ('Order of the Patriotic War', 'Orders of the Soviet Union', 'Award certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'idx': 137,
		'filename': 'Ministry of Education of the BSSR Lida Pedagogical School honors certificate Atestat (19 August 1944) - Lida Museum.jpg',
		'description_en': 'Official 19 August 1944 Belarusian-language honors certificate ("Міністэрства асветы БССР — Атэстат") from Lida Pedagogical School (Lida Historical and Art Museum).',
		'categories': ('Lida', 'Documents of Belarus', 'Certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
]


def main() -> None:
	'''Dry-run or execute live uploads for Batch 47 with Commons verification.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		commons_site.login()

	meta_map = {
		m['idx']: m
		for m in json.loads(Path('downloads/batch47_docs_candidates/candidates_meta.json').read_text(encoding='utf-8'))
	}
	receipts_path = Path('batch47_receipts.json')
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
		raise RuntimeError(f'Invalid categories in Batch 47: {bad_cats}')

	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for pos, item in enumerate(ITEMS, start=1):
		fname = item['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate filename in Batch 47: {fname}')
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

		summary = f'Upload public domain 2D archival/official document from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
		print(f'BATCH 47 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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

	print(f'BATCH 47 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)
	if bad or redlinks:
		raise SystemExit(1)


if __name__ == '__main__':
	main()
