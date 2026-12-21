'''Upload Batch 81 (23 visually verified photo-free flat 2D official BSSR & USSR state documents from dkmf.by).

Every single uploaded page is visually inspected on contact sheets to ensure:
1. Genuine official state/government document exempt under `PD-BY-exempt` or
   `PD-RU-exempt` (Presidium of the Supreme Soviet of the USSR/BSSR, Council
   of People's Commissars of the BSSR, City/District Executive Committees,
   BSSR state ministries & pedagogical institute).
2. Zero glued modern portrait photographs (selecting photo-free text/seal/emblem
   spreads only) and zero 3D leather/velvet covers.

Highlights (23 items):
- Belarusian cultural figures & heroes (11 items):
  1975 Supreme Soviet of the BSSR travel pass No. 234 of National Writer Vasil
  Bykau; 1976 Viciebsk City Executive Committee Honorary Citizen resolution for
  Hero of the Soviet Union Jefrasinnia Ziankova; 1943-1944 SNK BSSR sculptor
  credential validation page of Zair Azhur; eight official USSR state award
  books, jubilee medal certificate, and travel/cash coupon books of National
  Poet Piatrus Brouka (Order of Lenin 1955 & 1965, Order of the October
  Revolution 1971, Hero of Socialist Labor & Order of Lenin 1972, Order of
  Friendship of Peoples 1975, 50 Years of USSR Armed Forces 1969, 1974 travel
  coupon book, Feb 1944 cash coupons).
- Historic BSSR & USSR state records & award charters (12 items):
  1116x1500 high-resolution 1947 BSSR village soviet mandatory agricultural
  quota plan (Baranavicy Oblast); 1936-1942 BSSR internal passport propiska
  spread (Barysau); 1958 Hero of Socialist Labor charter signed by Kliment
  Voroshilov & Mikhail Georgadze; 1949 Hero of Socialist Labor order book of
  Mikalaj Vialenka; three WWII/postwar Order Books (Patriotic War 1st Class
  1949, Red Star 1949, three-order book 1946); 1959 BSSR Ministry of Education
  partisan school certificate (Liuban); 1966 bilingual Belarusian/Russian state
  diploma of Minsk State Pedagogical Institute; and three USSR medal certificates
  (Victory over Germany 1945, Labor Valor 1945, Battle Merit 1965).

Supports `--dry-run`, pre-flight live category verification, SHA-1 + perceptual
Commons dedup, incremental receipts in `batch81_receipts.json`, and live audit.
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
	# --- 1. Belarusian Cultural Figures & Heroes (11) ---
	{
		'slug': 'bilet-deputatskiji-bikova-vasilija-vladimirovicha',
		'page_idx': 1,
		'filename': 'Supreme Soviet of the BSSR deputy free-travel pass No. 234 of writer Vasil Bykau (1975) - Hrodna Museum.jpg',
		'description_en': 'Official Belarusian-language deputy travel certificate (Pasviedcannie No. 234) issued by the Supreme Soviet of the Belarusian SSR (9th convocation, 1975) to Belarusian National Writer Vasil Uladzimiravic Bykau, bearing the BSSR state coat of arms and Presidium seal (Hrodna State Museum of History and Archaeology).',
		'categories': ('Vasil Bykaŭ', 'Supreme Soviet of the Byelorussian Soviet Socialist Republic', 'Documents of Belarus', '1975 in Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Быкаў пасведчанне 234 1975',),
		'dedup_categories': ('Vasil Bykaŭ',),
	},
	{
		'slug': 'uvazhaemomu-grazhdaninu-vitebska',
		'page_idx': 1,
		'filename': 'Honorary Citizen of Viciebsk bilingual official certificate of Hero of the Soviet Union Jefrasinnia Ziankova (26 Feb 1976) - Viciebsk Museum.jpg',
		'description_en': 'Bilingual Belarusian and Russian official diploma of the Executive Committee of the Viciebsk City Soviet (Resolution No. 59 of 26 February 1976) conferring Honorary Citizenship of Viciebsk on Hero of the Soviet Union Jefrasinnia Savieljeuna Ziankova (Viciebsk Regional Museum of Local Lore).',
		'categories': ('Viciebsk', 'History of Viciebsk', 'Heroes of the Soviet Union', 'Documents of Belarus', '1976 in Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Зенькова почетный гражданин Витебска 1976',),
		'dedup_categories': ('History of Viciebsk',),
	},
	{
		'slug': 'udostoverenie-5',
		'page_idx': 1,
		'filename': 'BSSR Council of People Commissars validation stamps page of sculptor Zair Azhur credential (1943-1944) - Zair Azhur Museum.jpg',
		'description_en': 'Official validation stamps spread (1943-1944) from the sculptor credential issued by the Administration of Affairs of the Council of People\'s Commissars of the Belarusian SSR (SNK BSSR) to Belarusian sculptor Zair Isaakavic Azhur (Memorial Studio Museum of Zair Azhur).',
		'categories': ('Zair Azgur', 'Documents of Belarus', '1943 in Belarus', '1944 in Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Азгур удостоверение СНК БССР 1943',),
		'dedup_categories': ('Zair Azgur',),
	},
	{
		'slug': 'ordenskaja-knzhka-4',
		'page_idx': 1,
		'filename': 'USSR Order Book G No. 904743 of poet Piatrus Brouka for Order of Lenin No. 293421 (29 Apr 1955) - Piatrus Brouka Museum.jpg',
		'description_en': 'Official USSR Order Book (G No. 904743) issued on 29 April 1955 to Belarusian poet Piatrus Brouka for Order of Lenin No. 293421 awarded by Decree of the Presidium of the Supreme Soviet of the USSR of 25 February 1955 (Literary Museum of Piatrus Brouka).',
		'categories': ('Piatruś Broŭka', 'Order of Lenin', 'Documents of the Soviet Union', '1955 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Бровка орденская книжка 1955 293421',),
		'dedup_categories': ('Piatruś Broŭka',),
	},
	{
		'slug': 'ordenskaja-knzhka-3',
		'page_idx': 2,
		'filename': 'USSR Order Book E No. 208166 of poet Piatrus Brouka for Order of Lenin No. 345315 (24 Sep 1965) - Piatrus Brouka Museum.jpg',
		'description_en': 'Official USSR Order Book (E No. 208166) issued on 24 September 1965 to Belarusian poet Piatrus Brouka for Order of Lenin No. 345315 awarded by Decree of the Presidium of the Supreme Soviet of the USSR of 24 June 1965, countersigned by M. Georgadze (Literary Museum of Piatrus Brouka).',
		'categories': ('Piatruś Broŭka', 'Order of Lenin', 'Documents of the Soviet Union', '1965 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Бровка орденская книжка 1965 345315',),
		'dedup_categories': ('Piatruś Broŭka',),
	},
	{
		'slug': 'ordenskaja-knzhka',
		'page_idx': 2,
		'filename': 'USSR Order Book Zh No. 458107 of poet Piatrus Brouka for Order of the October Revolution No. 43024 (29 Jul 1971) - Piatrus Brouka Museum.jpg',
		'description_en': 'Official USSR Order Book (Zh No. 458107) issued on 29 July 1971 to Belarusian poet Piatrus Brouka for Order of the October Revolution No. 43024 awarded by Decree of the Presidium of the Supreme Soviet of the USSR of 2 July 1971 (Literary Museum of Piatrus Brouka).',
		'categories': ('Piatruś Broŭka', 'Order of the October Revolution', 'Documents of the Soviet Union', '1971 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Бровка орденская книжка 1971 43024',),
		'dedup_categories': ('Piatruś Broŭka',),
	},
	{
		'slug': 'ordenskaja-knzhka-2',
		'page_idx': 2,
		'filename': 'USSR Order Book Zh No. 858898 of poet Piatrus Brouka for Hero of Socialist Labor and Order of Lenin (3 Oct 1972) - Piatrus Brouka Museum.jpg',
		'description_en': 'Official USSR Order Book (Zh No. 858898) issued on 3 October 1972 to Belarusian poet Piatrus Brouka recording Hero of Socialist Labor title, Order of Lenin No. 400105, and Hammer and Sickle Gold Medal No. 16289, signed by M. Georgadze (Literary Museum of Piatrus Brouka).',
		'categories': ('Piatruś Broŭka', 'Hero of Socialist Labour', 'Order of Lenin', 'Documents of the Soviet Union', '1972 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Бровка орденская книжка 1972 400105',),
		'dedup_categories': ('Piatruś Broŭka',),
	},
	{
		'slug': 'ordenskaja-knzhka-7',
		'page_idx': 1,
		'filename': 'USSR Order Book Z No. 390624 of poet Piatrus Brouka for Order of Friendship of Peoples No. 855 (26 May 1975) - Piatrus Brouka Museum.jpg',
		'description_en': 'Official USSR Order Book (Z No. 390624) issued on 26 May 1975 to Belarusian poet Piatrus Brouka for Order of Friendship of Peoples No. 855 awarded by Decree of the Presidium of the Supreme Soviet of the USSR of 19 May 1975 (Literary Museum of Piatrus Brouka).',
		'categories': ('Piatruś Broŭka', 'Order of Friendship of Peoples', 'Documents of the Soviet Union', '1975 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Бровка орденская книжка 1975 855',),
		'dedup_categories': ('Piatruś Broŭka',),
	},
	{
		'slug': 'pasvedchanne-3',
		'page_idx': 1,
		'filename': 'USSR Jubilee Medal 50 Years of the Armed Forces certificate of poet Piatrus Brouka (6 Feb 1969) - Piatrus Brouka Museum.jpg',
		'description_en': 'Official USSR Jubilee Medal certificate ("50 Years of the Armed Forces of the USSR", Decree of 26 December 1967) presented on 6 February 1969 to Belarusian poet Piatrus Brouka (Literary Museum of Piatrus Brouka).',
		'categories': ('Piatruś Broŭka', 'Jubilee Medal "50 Years of the Armed Forces of the USSR"', 'Certificates of the Soviet Union', '1969 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Бровка 50 лет Вооруженных сил 1969',),
		'dedup_categories': ('Piatruś Broŭka',),
	},
	{
		'slug': 'knzhka-talona-2',
		'page_idx': 1,
		'filename': 'USSR Hero of Socialist Labor free rail-air-water travel coupon No. 024491 of poet Piatrus Brouka (1974) - Piatrus Brouka Museum.jpg',
		'description_en': 'Official USSR state travel entitlement coupon (No. 024491, stamped 1974) from the free rail, air, and water passenger ticket booklet issued to Hero of Socialist Labor Piatrus Brouka (Literary Museum of Piatrus Brouka).',
		'categories': ('Piatruś Broŭka', 'Hero of Socialist Labour', 'Documents of the Soviet Union', '1974 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Бровка книжка талонов 024491',),
		'dedup_categories': ('Piatruś Broŭka',),
	},
	{
		'slug': 'kupon',
		'page_idx': 1,
		'filename': 'USSR Order Book monthly cash payment coupons of poet Piatrus Brouka (Feb 1944) - Piatrus Brouka Museum.jpg',
		'description_en': 'Open spread of the official wartime USSR Order Book cash payment coupon booklet (15 rubles monthly allowance) issued to Belarusian poet Piatrus Brouka in February 1944 (Literary Museum of Piatrus Brouka).',
		'categories': ('Piatruś Broŭka', 'Documents of the Soviet Union', '1944 in Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Бровка купон орденская книжка 1944',),
		'dedup_categories': ('Piatruś Broŭka',),
	},
	# --- 2. Historic BSSR & USSR State Records, Charters & Award Books (12) ---
	{
		'slug': 'plan-selsko-khoziaistvennykh-rabot-na-1947-god-grazhdaninu-zeidel-frantc-adamovich',
		'page_idx': 0,
		'filename': 'BSSR village soviet mandatory agricultural sowing quota plan for 1947 in Baranavicy Oblast (1947) - Baranavicy Museum.jpg',
		'description_en': 'High-resolution scan of an official 1947 BSSR village soviet mandatory agricultural work plan ("Plan selsko-khozyaistvennykh rabot na 1947 god") issued by the Lesnianski Village Soviet (Novaja Mys District, Baranavicy Oblast) assigning compulsory crop-sowing quotas to peasant household Franc Adamavic Zejdel in Svajaski (Baranavicy Local History Museum).',
		'categories': ('Baranavičy', 'Baranavičy District', 'Agriculture in Belarus', 'Documents of Belarus', '1947 in Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('План сельскохозяйственных работ 1947 Зейдель',),
		'dedup_categories': ('Agriculture in Belarus',),
	},
	{
		'slug': 'dokument-pasport-korniushko-lidii-alekseevny',
		'page_idx': 1,
		'filename': 'BSSR internal passport propiska residence registration spread in Barysau (1936-1942) - Barysau Museum.jpg',
		'description_en': 'Official bilingual Russian and Belarusian residence registration spread (Propiska / Prapiska) from the 1936 Soviet internal passport of Lidzija Karniuska in Barysau, showing NKVD militia stamps of 1936 and wartime municipal registration stamps of 1942 (Barysau United Museum).',
		'categories': ('Barysaŭ', 'Passports of the Soviet Union', 'Documents of Belarus', '1936 in Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Корнюшко паспорт Борисов 1936',),
		'dedup_categories': ('Passports of the Soviet Union',),
	},
	{
		'slug': 'dokument-nagradnoi-svidetelstvo-geroia-sotcialisticheskogo-truda',
		'page_idx': 2,
		'filename': 'USSR Hero of Socialist Labor charter signed by Kliment Voroshilov and Mikhail Georgadze (18 Jan 1958) - Liuban Museum.jpg',
		'description_en': 'Official USSR Presidium of the Supreme Soviet Hero of Socialist Labor charter issued by Decree of 18 January 1958 to Tsimafiej Smirnou, bearing the USSR state coat of arms, official seal, and signatures of Presidium Chairman Kliment Voroshilov and Secretary Mikhail Georgadze (Liuban Museum of People\'s Glory).',
		'categories': ('Hero of Socialist Labour', 'Certificates of the Soviet Union', 'Documents of the Soviet Union', '1958 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Грамота Героя Социалистического Труда Смирнов 1958',),
		'dedup_categories': ('Hero of Socialist Labour',),
	},
	{
		'slug': 'knizhka-ordenskaja-v--757390-na-orden-lenina-i-zolotuju-medal-serp-i-molot-velenko-nikolaja-leontevicha',
		'page_idx': 1,
		'filename': 'USSR Order Book V No. 757390 of Hero of Socialist Labor Mikalaj Vialenka signed by A. Gorkin (26 Apr 1949) - Baranavicy Museum.jpg',
		'description_en': 'Official USSR Order Book (V No. 757390) issued on 26 April 1949 to Hero of Socialist Labor Mikalaj Liavoncievic Vialenka recording Order of Lenin No. 93918 and Hammer and Sickle Gold Medal No. 3126, signed by Supreme Soviet Presidium Secretary Alexander Gorkin (Baranavicy Local History Museum).',
		'categories': ('Hero of Socialist Labour', 'Order of Lenin', 'Documents of the Soviet Union', '1949 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Веленько орденская книжка 1949',),
		'dedup_categories': ('Hero of Socialist Labour',),
	},
	{
		'slug': 'knizhka-ordenskaja-g--007246-k-ordenu-otechestvennoji-vojini--stepeni-krishtofika-anatolija-nikolaevicha',
		'page_idx': 2,
		'filename': 'USSR Order Book G No. 007246 for Order of the Patriotic War 1st Class of Anatol Krystofik (12 Sep 1949) - Baranavicy Museum.jpg',
		'description_en': 'Official USSR Order Book (G No. 007246) issued on 12 September 1949 for Order of the Patriotic War 1st Class No. 295626 awarded to Baranavicy wartime underground leader Anatol Krystofik, signed by Presidium Secretary A. Gorkin (Baranavicy Local History Museum).',
		'categories': ('Order of the Patriotic War', 'Baranavičy', 'Documents of the Soviet Union', '1949 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Криштофик орденская книжка 1949',),
		'dedup_categories': ('Order of the Patriotic War',),
	},
	{
		'slug': 'knizhka-ordenskaja--813471-k-ordenu-krasnaja-zvezda--kurzina-stepana-vasilevicha',
		'page_idx': 2,
		'filename': 'USSR Order Book V No. 813471 for Order of the Red Star of partisan chief of staff Sciapan Kurzin (10 Oct 1949) - Baranavicy Museum.jpg',
		'description_en': 'Official USSR Order Book (V No. 813471) issued on 10 October 1949 for Order of the Red Star No. 2894993 awarded to Sciapan Kurzin, chief of staff of the "25 Years of the BSSR" partisan brigade, signed by Presidium Secretary A. Gorkin (Baranavicy Local History Museum).',
		'categories': ('Order of the Red Star', 'Baranavičy', 'Documents of the Soviet Union', '1949 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Курзин орденская книжка 1949',),
		'dedup_categories': ('Order of the Red Star',),
	},
	{
		'slug': 'knizhka-ordenskaja-s-zapisju-treh-ordenov-fedorenko-dmitrija-dmitrievicha',
		'page_idx': 1,
		'filename': 'USSR Order Book A No. 348993 recording three WWII orders of Dzmitryj Fiadarenka (30 Nov 1946) - Baranavicy Museum.jpg',
		'description_en': 'Official USSR Order Book (A No. 348993) issued on 30 November 1946 to Dzmitryj Fiadarenka recording two Orders of the Red Star (Nos. 36829 and 3185747) and Order of the Patriotic War 2nd Class (No. 57349), signed by Presidium Secretary A. Gorkin (Baranavicy Local History Museum).',
		'categories': ('Order of the Red Star', 'Order of the Patriotic War', 'Documents of the Soviet Union', '1946 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Федоренко орденская книжка 1946',),
		'dedup_categories': ('Order of the Red Star',),
	},
	{
		'slug': 'svidetelstvo-o-rabote-v-partizanskoi-shkole',
		'page_idx': 0,
		'filename': 'Liuban District Education Department certificate confirming wartime partisan school teaching 1942-1943 (1959) - Liuban Museum.jpg',
		'description_en': 'Official certificate issued by the Liuban District Department of Public Education (Ministry of Education of the BSSR, 1959) confirming wartime teaching service in a partisan forest school from 1 October 1942 to 2 May 1943 (Liuban Museum of People\'s Glory).',
		'categories': ('Liubań District', 'Documents of Belarus', '1959 in Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Свидетельство партизанская школа Любань 1959',),
		'dedup_categories': ('Liubań District',),
	},
	{
		'slug': 'diplom-ob-okonchanii-instituta',
		'page_idx': 1,
		'filename': 'Bilingual Belarusian-Russian state diploma V No. 992158 of Minsk State Pedagogical Institute (28 Jun 1966) - Liuban Museum.jpg',
		'description_en': 'Official bilingual Belarusian and Russian higher education diploma (V No. 992158) issued on 28 June 1966 by the Maxim Gorky Minsk State Pedagogical Institute to history graduate J. F. Samusievic (Liuban Museum of People\'s Glory).',
		'categories': ('Belarusian State Pedagogical University', 'Diplomas of the Soviet Union', 'Documents of Belarus', '1966 in Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Диплом МГПИ 1966 Самусевич',),
		'dedup_categories': ('Diplomas of the Soviet Union',),
	},
	{
		'slug': 'svidetelstvo-k-medali-za-pobedu-nad-germaniei-v-velikoi-otechestvennoi-voine-1941-1945-gg',
		'page_idx': 1,
		'filename': 'USSR Medal For the Victory over Germany certificate No. 0017404 of Guards Sr. Lt. R. Kaliada (28 Aug 1945) - Liuban Museum.jpg',
		'description_en': 'Official USSR certificate (No. 0017404) for the Medal "For the Victory over Germany in the Great Patriotic War 1941-1945" (Decree of 9 May 1945), presented on 28 August 1945 to Guards Senior Lieutenant Ryhor Fiodaravic Kaliada (Liuban Museum of People\'s Glory).',
		'categories': ('Medal "For the Victory over Germany in the Great Patriotic War 1941–1945"', 'Certificates of the Soviet Union', '1945 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Удостоверение За победу над Германией 0017404',),
		'dedup_categories': ('Medal "For the Victory over Germany in the Great Patriotic War 1941–1945"',),
	},
	{
		'slug': 'udostoverenie-k-medali-za-trudovuju-doblest-marshina-nikolaja-timofeevicha-2',
		'page_idx': 2,
		'filename': 'USSR Medal For Labor Valor certificate No. 075347 of Mikalaj Marsyn signed by A. Gorkin (17 Dec 1945) - Baranavicy Museum.jpg',
		'description_en': 'Official USSR certificate (No. 075347) for the Medal "For Labor Valor" (No. 56812) issued on 17 December 1945 to Brest-Litovsk Railway official Mikalaj Cimafiejevic Marsyn, signed by Supreme Soviet Presidium Secretary Alexander Gorkin (Baranavicy Local History Museum).',
		'categories': ('Medal "For Labour Valour"', 'Certificates of the Soviet Union', '1945 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Маршин За трудовую доблесть 075347',),
		'dedup_categories': ('Medal "For Labour Valour"',),
	},
	{
		'slug': 'udostoverenie-k-medali-za-boevye-zaslugi-1-1',
		'page_idx': 1,
		'filename': 'USSR Medal For Battle Merit certificate E No. 834356 signed by M. Georgadze (19 Oct 1965) - Liuban Museum.jpg',
		'description_en': 'Official USSR certificate (E No. 834356) for the Medal "For Battle Merit" awarded by Decree of the Presidium of the Supreme Soviet of the USSR of 24 May 1965 to J. F. Samusievic and issued on 19 October 1965, signed by Presidium Secretary M. Georgadze (Liuban Museum of People\'s Glory).',
		'categories': ('Medal "For Battle Merit"', 'Certificates of the Soviet Union', '1965 in the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('За боевые заслуги 834356 1965',),
		'dedup_categories': ('Medal "For Battle Merit"',),
	},
]


def main() -> None:
	'''Dry-run or execute Batch 81 uploads to Wikimedia Commons.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	pywikibot.config.usernames['commons']['commons'] = 'Vitaly Zdanevich'
	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	meta_by_slug = {
		entry['slug']: entry
		for entry in json.loads(Path('downloads/batch81_official_docs/meta.json').read_text(encoding='utf-8'))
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

	receipts_path = Path('batch81_receipts.json')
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
		print(f'BATCH 81 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
	print(f'BATCH 81 LIVE AUDIT: uploaded={len(uploaded_titles)}/{total} warnings={len(bad)} redlinks={len(redlinks)}', flush=True)
	if bad or redlinks:
		print('BAD:', bad, 'REDLINKS:', redlinks, flush=True)
		sys.exit(1)


if __name__ == '__main__':
	main()
