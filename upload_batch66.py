'''Upload Batch 66 (strictly portrait-free official state documents 1931-2010 from dkmf.by).

Covers 27 visually verified flat 2D official documents from `batch67_official_docs_part2`:
- 4 Interwar Polish Republic (Second Polish Republic) official documents (PL_URAA_1996):
  - 1930-1931 bilingual Polish/Belarusian Kletsk Belarusian Gymnasium student ID No. 520
  - 1931 Baranavičy Magistrate Technical Department architectural house blueprint (945x1500)
  - 1931 Baranavičy Magistrate Technical Department official building permit Nr. 17969 (942x1500)
  - 28 August 1939 Polish Army leave pass ("Karta urlopowa") stamped Horodziej 10 IX 1939
- 17 USSR / BSSR official state documents (1969-1990, PD-RU-exempt / PD-BY-exempt):
  - Piatruś Broŭka's 1970 Lenin Centennial Medal certificate cover (cropped cleanly)
  - 1970 & 1978 BSSR "Partisan of Belarus" certificates (cover & outer spread)
  - 1975 BSSR GAI driver's license warning coupon ("Талон предупреждений")
  - 1985 Order of the Patriotic War Order Book front cover (451x640) & full outer spread (800x560)
  - Official USSR Armed Forces & WWII Victory Jubilee Medal certificates (1969-1988)
  - 1990 BSSR state secondary school employment verification certificate
- 6 Republic of Belarus official state award certificates (1995-2010, PD-BY-exempt):
  - 1995 "50 Years of Victory", 1996 Medal of Zhukov, 2000 "Veteran of the War 1941-1945",
    2004 "60 Years of Liberation of Belarus", 2005 "60 Years of Victory", 2010 "65 Years of Victory"

Supports `--dry-run`, SHA-1 deduplication, cached perceptual Commons higher-res
deduplication, incremental receipts in `batch66_receipts.json`, and a post-upload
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
	# --- 1. Interwar Second Polish Republic Official Documents (4, PL_URAA_1996) ---
	{
		'idx': 2,
		'filename': 'Kletsk Belarusian Gymnasium bilingual student ID No. 520 of Ivan Nikanovic (1930-1931) - Kletsk Museum.jpg',
		'description_en': 'Bilingual Polish and Belarusian student identity card ("Legitymacja / Вучнёўскі білет" No. 520) of seventh-grade pupil Ivan Nikanovič (Jan Nikonowicz) of the Kletsk Belarusian Gymnasium, issued in Kletsk on 12 October 1930 and valid until 30 June 1931, bearing the bilingual oval school stamp and signatures of director Hryhor Jakubionak and secretary W. Azeń (Museum of the History of Kletsk Region).',
		'categories': ('History of Klieck', 'Klieck', 'Documents of the Second Polish Republic', 'Documents of Poland', 'Documents of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
		'dedup_queries': ('Kletsk Belarusian Gymnasium student', 'Клецкая Беларуская Гімназія білет'),
		'dedup_categories': ('History of Klieck', 'Klieck'),
	},
	{
		'idx': 3,
		'filename': 'Baranavichy Magistrate Technical Department brick house architectural blueprint Senatorska 97 (1931) - Baranavichy Museum.jpg',
		'description_en': 'Architectural construction blueprint ("Projekt na budowę parterowego domu murowanego na placu położonym w m. Baranowiczach przy ul. Senatorskiej pod Nr. 97") drafted in 1931 by the Technical Department of the Magistrate of Baranavičy for resident Jakub Karaim, showing the floor plan ("Rzut poziomy"), 1:500 site plan ("Sytuacja"), and 1:5000 street orientation map ("Plan orjentacyjny" with ul. Senatorska, ul. Ułańska, ul. Kosowska, and ul. Dąbrowskiego) (Baranavičy Regional Museum).',
		'categories': ('Architecture of Baranavičy', 'History of Baranavičy', 'Baranavičy', 'Architecture of Belarus', 'Documents of the Second Polish Republic', 'Documents of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
		'dedup_queries': ('Baranowicze Senatorska 97', 'Projekt na budowe Baranowicze'),
		'dedup_categories': ('Architecture of Baranavičy', 'History of Baranavičy'),
	},
	{
		'idx': 4,
		'filename': 'Baranavichy Magistrate Technical Department building permit Nr. 17969 Senatorska 97 (1931) - Baranavichy Museum.jpg',
		'description_en': 'Official municipal building permit ("Zezwolenie" Nr. 17969, approving project Nr. 156) issued on 16 September 1931 by the Technical Department of the Magistrate of Baranavičy ("Magistrat m. Baranowicz, Wydział Techniczny") to Jakub Karaim for constructing a brick house at ul. Senatorska 97, stamped with the red municipal seal and signed by the Mayor and City Architect (Baranavičy Regional Museum).',
		'categories': ('History of Baranavičy', 'Baranavičy', 'Documents of the Second Polish Republic', 'Documents of Poland', 'Documents of Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
		'dedup_queries': ('Magistrat Baranowicz 1931', 'Zezwolenie Baranowicze 1931'),
		'dedup_categories': ('History of Baranavičy',),
	},
	{
		'idx': 11,
		'filename': 'Polish Army military leave pass Karta urlopowa Nr. 546230 stamped Horodziej 10 September 1939 - Nesvizh Museum.jpg',
		'description_en': 'Official Polish Ministry of Military Affairs ("M. S. Wojsk.") leave pass ("Karta urlopowa", Series A, Nr. 546230) issued on 28 August 1939 by Supply Column No. 909 ("Kolumna taborowa Nr. 909") to reserve private Konstanty Jaroszewicz for travel from Mława via Warsaw to Sietownia (Horodziej commune, Nieśwież county), bearing railway station stamps including "HORODZIEJ 10 IX 1939" (Nesvizh Museum of History and Local Lore).',
		'categories': ('Niasviž', 'Military documents of Poland', 'Military of the Second Polish Republic', 'Documents of the Second Polish Republic', 'Documents of Poland'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
		'dedup_queries': ('Karta urlopowa 1939', 'Horodziej 1939'),
		'dedup_categories': ('Military documents of Poland',),
	},

	# --- 2. USSR & BSSR Official State Documents (17, 1969-1990) ---
	{
		'idx': 18,
		'filename': 'USSR Jubilee Medal 50 Years of the Armed Forces certificate of R. I. Koliadka (1969) - Luban Museum.jpg',
		'description_en': 'Official USSR state award certificate open spread for the Jubilee Medal "50 Years of the Armed Forces of the USSR" (Decree of the Presidium of the Supreme Soviet of the USSR of 26 December 1967), issued to R. I. Koliadka in 1969 (Luban Museum of People\'s Glory).',
		'categories': ('Jubilee Medal "50 Years of the Armed Forces of the USSR"', 'Award certificates of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('50 лет Вооруженных Сил удостоверение Колядка',),
		'dedup_categories': ('Jubilee Medal "50 Years of the Armed Forces of the USSR"',),
	},
	{
		'idx': 21,
		'filename': 'USSR Lenin Centennial Jubilee Medal certificate of P. H. Dauhucyc (1970) - Luban Museum.jpg',
		'description_en': 'Official USSR state award certificate open spread for the Jubilee Medal "In Commemoration of the 100th Anniversary of the Birth of Vladimir Ilyich Lenin" ("За доблестный труд", Decree of 5 November 1969), issued to P. H. Daŭhučyc in 1970 (Luban Museum of People\'s Glory).',
		'categories': ('Jubilee Medal "In Commemoration of the 100th Anniversary of the Birth of Vladimir Ilyich Lenin"', 'Award certificates of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('100-летия Ленина удостоверение Долгучиц',),
		'dedup_categories': ('Jubilee Medal "In Commemoration of the 100th Anniversary of the Birth of Vladimir Ilyich Lenin"',),
	},
	{
		'idx': 22,
		'filename': 'USSR 25 Years of Victory badge certificate of P. H. Dauhucyc (1970) - Luban Museum.jpg',
		'description_en': 'Official USSR Ministry of Defense award certificate open spread for the "25 Years of Victory in the Great Patriotic War" badge, issued in 1970 to school director P. H. Daŭhučyc (Luban Museum of People\'s Glory).',
		'categories': ('Award certificates of the Soviet Union', 'Awards of the Soviet Union', 'Documents of the Soviet Union', 'Soviet Union in World War II'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('25 лет Победы удостоверение Долгучиц',),
		'dedup_categories': (),
	},
	{
		'idx': 23,
		'filename': 'BSSR Partisan of Belarus official certificate cover No. 107519 (1970) - Luban Museum.jpg',
		'description_en': 'Front cover of an official Byelorussian SSR state certificate "Удостоверение партизана Беларуси" (No. 107519, issued in 1970 to reconnaissance chief E. F. Samusevič of the F. E. Dzerzhinsky partisan detachment, 95th Frunze Brigade) (Luban Museum of People\'s Glory).',
		'categories': ('Partisans of the Soviet Union from the Byelorussian Soviet Socialist Republic', 'Documents of the Byelorussian Soviet Socialist Republic', 'Documents of Belarus', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Удостоверение партизана Беларуси',),
		'dedup_categories': ('Partisans of the Soviet Union from the Byelorussian Soviet Socialist Republic',),
	},
	{
		'idx': 24,
		'file_override': 'downloads/batch67_official_docs_part2/024_cropped.jpg',
		'filename': 'USSR Lenin Centennial Jubilee Medal certificate cover of Piatrus Brouka (1970) - Piatrus Brouka Literary Museum.jpg',
		'description_en': 'Front cover of the official USSR state award certificate belonging to Belarusian poet Piatruś Broŭka (1905-1980) for the Jubilee Medal "In Commemoration of the 100th Anniversary of the Birth of Vladimir Ilyich Lenin" (1970; Piatruś Broŭka Literary Museum).',
		'categories': ('Piatruś Broŭka', 'Jubilee Medal "In Commemoration of the 100th Anniversary of the Birth of Vladimir Ilyich Lenin"', 'Award certificates of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Броўка Пасведчанне Ленін 1970',),
		'dedup_categories': ('Piatruś Broŭka',),
	},
	{
		'idx': 30,
		'filename': 'USSR Jubilee Medal Thirty Years of Victory certificate of P. R. Dauhucyc (1975) - Luban Museum.jpg',
		'description_en': 'Official USSR state award certificate open spread for the Jubilee Medal "Thirty Years of Victory in the Great Patriotic War 1941-1945" (Decree of 25 April 1975), issued to P. R. Daŭhučyc in 1975 (Luban Museum of People\'s Glory).',
		'categories': ('Jubilee Medal "Thirty Years of Victory in the Great Patriotic War 1941–1945"', 'Award certificates of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Тридцать лет Победы удостоверение Долгучиц',),
		'dedup_categories': ('Jubilee Medal "Thirty Years of Victory in the Great Patriotic War 1941–1945"',),
	},
	{
		'idx': 32,
		'filename': 'BSSR GAI drivers license warning coupon AAI 755144 Luban (1975) - Luban Museum.jpg',
		'description_en': 'Official Soviet BSSR State Automobile Inspection (GAI) driver\'s license warning coupon ("Талон предупреждений к водительскому удостоверению" Series AAI No. 755144, tied to license AAL No. 281144), issued in 1975 to Luban resident A. E. Rosin (Luban Museum of People\'s Glory).',
		'categories': ("Driver's licenses of the Soviet Union", 'Documents of the Byelorussian Soviet Socialist Republic', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Талон предупреждений к водительскому удостоверению 755144',),
		'dedup_categories': ("Driver's licenses of the Soviet Union",),
	},
	{
		'idx': 34,
		'filename': 'USSR Jubilee Medal Thirty Years of Victory certificate of R. I. Koliadka (1976) - Luban Museum.jpg',
		'description_en': 'Official USSR state award certificate open spread for the Jubilee Medal "Thirty Years of Victory in the Great Patriotic War 1941-1945" (Decree of 25 April 1975), issued to R. I. Koliadka in 1976 (Luban Museum of People\'s Glory).',
		'categories': ('Jubilee Medal "Thirty Years of Victory in the Great Patriotic War 1941–1945"', 'Award certificates of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Тридцать лет Победы удостоверение Колядка',),
		'dedup_categories': ('Jubilee Medal "Thirty Years of Victory in the Great Patriotic War 1941–1945"',),
	},
	{
		'idx': 41,
		'filename': 'USSR Jubilee Medal 60 Years of the Armed Forces certificate cover of K. K. Dorakh (1978) - Minsk Regional Museum.jpg',
		'description_en': 'Front cover of an official USSR state award certificate for the Jubilee Medal "60 Years of the Armed Forces of the USSR" (1978), issued to K. K. Dorakh (Minsk Regional Museum of Local Lore).',
		'categories': ('Jubilee Medal "60 Years of the Armed Forces of the USSR"', 'Award certificates of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('60 лет Вооруженных Сил СССР удостоверение обложка',),
		'dedup_categories': ('Jubilee Medal "60 Years of the Armed Forces of the USSR"',),
	},
	{
		'idx': 42,
		'filename': 'USSR Jubilee Medal 60 Years of the Armed Forces certificate of P. R. Dauhucyc (1978) - Luban Museum.jpg',
		'description_en': 'Official USSR state award certificate open spread for the Jubilee Medal "60 Years of the Armed Forces of the USSR" (Decree of 28 January 1978), issued to P. R. Daŭhučyc in 1978 (Luban Museum of People\'s Glory).',
		'categories': ('Jubilee Medal "60 Years of the Armed Forces of the USSR"', 'Award certificates of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('60 лет Вооруженных Сил удостоверение Долгучиц',),
		'dedup_categories': ('Jubilee Medal "60 Years of the Armed Forces of the USSR"',),
	},
	{
		'idx': 45,
		'filename': 'BSSR Partisan of Belarus official certificate full outer spread No. 151642 (1978) - Luban Museum.jpg',
		'description_en': 'Full outer cover spread of an official Byelorussian SSR state certificate "Удостоверение партизана Беларуси" (No. 151642, issued in 1978 to partisan A. C. Daŭhučyc of the V. I. Chapaev detachment, S. M. Kirov Brigade) (Luban Museum of People\'s Glory).',
		'categories': ('Partisans of the Soviet Union from the Byelorussian Soviet Socialist Republic', 'Documents of the Byelorussian Soviet Socialist Republic', 'Documents of Belarus', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Удостоверение партизана Беларуси 151642',),
		'dedup_categories': ('Partisans of the Soviet Union from the Byelorussian Soviet Socialist Republic',),
	},
	{
		'idx': 48,
		'filename': 'USSR Jubilee Medal 60 Years of the Armed Forces certificate open spread (1979) - Kalinkavichy Museum.jpg',
		'description_en': 'Official USSR state award certificate open spread for the Jubilee Medal "60 Years of the Armed Forces of the USSR" (1979; Kalinkavičy Regional Museum of Local Lore).',
		'categories': ('Jubilee Medal "60 Years of the Armed Forces of the USSR"', 'Award certificates of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('60 лет Вооруженных Сил удостоверение 1979',),
		'dedup_categories': ('Jubilee Medal "60 Years of the Armed Forces of the USSR"',),
	},
	{
		'idx': 64,
		'filename': 'USSR Order of the Patriotic War Order Book front cover (1985) - Nesvizh Museum-Reserve.jpg',
		'description_en': 'Front cover of an official USSR Order Book ("Орденская книжка награжденного орденом Отечественной войны", Series B No. 667521, issued in 1985 to Ivan Moiseyevich Tsar for the Order of the Patriotic War, 1st Class), bearing the State Emblem of the USSR (National Historical and Cultural Museum-Reserve "Niasviž").',
		'categories': ('Order of the Patriotic War', 'Award certificates of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Орденская книжка Отечественной войны обложка',),
		'dedup_categories': ('Order of the Patriotic War',),
	},
	{
		'idx': 65,
		'filename': 'USSR Order of the Patriotic War Order Book full outer cover spread (1985) - Luban Museum.jpg',
		'description_en': 'Full outer cover spread of an official USSR Order Book ("Орденская книжка награжденного орденом Отечественной войны", Series B No. 996301, issued under the Decree of the Presidium of the Supreme Soviet of the USSR of 11 March 1985 for the Order of the Patriotic War, 2nd Class, No. 1485080) bearing the embossed State Emblem of the USSR (Luban Museum of People\'s Glory).',
		'categories': ('Order of the Patriotic War', 'Award certificates of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Орденская книжка Отечественной войны разворот',),
		'dedup_categories': ('Order of the Patriotic War',),
	},
	{
		'idx': 70,
		'filename': 'USSR Jubilee Medal Forty Years of Victory certificate cover (1985) - Luban Museum.jpg',
		'description_en': 'Front cover of an official USSR state award certificate for the Jubilee Medal "Forty Years of Victory in the Great Patriotic War 1941-1945" (Decree of 12 April 1985), issued to E. F. Samusevič (Luban Museum of People\'s Glory).',
		'categories': ('Jubilee Medal "Forty Years of Victory in the Great Patriotic War 1941–1945"', 'Award certificates of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Сорок лет Победы удостоверение Самусевич',),
		'dedup_categories': ('Jubilee Medal "Forty Years of Victory in the Great Patriotic War 1941–1945"',),
	},
	{
		'idx': 73,
		'filename': 'USSR Jubilee Medal 70 Years of the Armed Forces certificate cover (1988) - Luban Museum.jpg',
		'description_en': 'Front cover of an official USSR state award certificate for the Jubilee Medal "70 Years of the Armed Forces of the USSR" (Decree of 28 January 1988), issued to E. F. Samusevič (Luban Museum of People\'s Glory).',
		'categories': ('Jubilee Medal "70 Years of the Armed Forces of the USSR"', 'Award certificates of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('70 лет Вооруженных Сил удостоверение Самусевич',),
		'dedup_categories': ('Jubilee Medal "70 Years of the Armed Forces of the USSR"',),
	},
	{
		'idx': 74,
		'filename': 'BSSR state secondary school employment verification certificate No. 67 (1990) - Luban Museum.jpg',
		'description_en': 'Official Byelorussian SSR state secondary school certificate (No. 67, 1990) confirming E. F. Samusevič\'s employment as a history teacher at Sarotsy Secondary School (Luban Museum of People\'s Glory).',
		'categories': ('Documents of the Byelorussian Soviet Socialist Republic', 'Documents of Belarus', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Справка Саротской СШ Самусевич',),
		'dedup_categories': (),
	},

	# --- 3. Republic of Belarus Official State Award Certificates (6, 1995-2010) ---
	{
		'idx': 75,
		'filename': 'Belarus Jubilee Medal 50 Years of Victory official certificate cover in Belarusian (1995) - Luban Museum.jpg',
		'description_en': 'Front cover of an official Belarusian-language state award certificate of the Republic of Belarus ("Пасведчанне да юбілейнага медаля «50 гадоў Перамогі ў Вялікай Айчыннай вайне 1941–1945 гг.»"), issued in 1995 on behalf of the President of the Republic of Belarus to E. F. Samusevič (Luban Museum of People\'s Glory).',
		'categories': ('Jubilee Medal "50 Years of Victory in the Great Patriotic War 1941–1945"', 'Orders, decorations and medals of Belarus', 'Awards of Belarus', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Пасведчанне 50 гадоў Перамогі Беларусь',),
		'dedup_categories': ('Jubilee Medal "50 Years of Victory in the Great Patriotic War 1941–1945"',),
	},
	{
		'idx': 76,
		'filename': 'Belarus Medal of Zhukov official state certificate cover No. 0132584 (1996) - Luban Museum.jpg',
		'description_en': 'Front cover of an official state award certificate of the Republic of Belarus for the Medal of Zhukov (No. 0132584), issued in 1996 on behalf of the President of the Republic of Belarus to E. F. Samusevič (Luban Museum of People\'s Glory).',
		'categories': ('Medal of Zhukov', 'Orders, decorations and medals of Belarus', 'Awards of Belarus', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Свидетельство к медали Жукова Беларусь',),
		'dedup_categories': ('Medal of Zhukov',),
	},
	{
		'idx': 81,
		'filename': 'Belarus Veteran of the War 1941-1945 official badge certificate spread (2000) - Luban Museum.jpg',
		'description_en': 'Official state award certificate open spread of the Republic of Belarus for the commemorative badge "Veteran of the War 1941-1945" ("Знак «Ветеран войны 1941-1945 гг.»"), issued in 2000 for the 55th anniversary of Victory to E. F. Samusevič (Luban Museum of People\'s Glory).',
		'categories': ('Orders, decorations and medals of Belarus', 'Awards of Belarus', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Знак Ветеран войны 1941-1945 Беларусь удостоверение',),
		'dedup_categories': (),
	},
	{
		'idx': 82,
		'filename': 'Belarus Jubilee Medal 60 Years of Liberation of Belarus certificate cover (2004) - Minsk Regional Museum.jpg',
		'description_en': 'Front cover of an official Belarusian-language state award certificate of the Republic of Belarus for the Jubilee Medal "60 Years of Liberation of the Republic of Belarus from German-Fascist Invaders" ("60 год вызвалення Рэспублікі Беларусь ад нямецка-фашысцкіх захопнікаў", 2004), belonging to H. M. Panievin (Minsk Regional Museum of Local Lore).',
		'categories': ('Orders, decorations and medals of Belarus', 'Awards of Belarus', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('60 год вызвалення Рэспублікі Беларусь пасведчанне',),
		'dedup_categories': (),
	},
	{
		'idx': 85,
		'filename': 'Belarus Jubilee Medal 60 Years of Victory official state certificate cover (2005) - Minsk Regional Museum.jpg',
		'description_en': 'Front cover of an official state award certificate of the Republic of Belarus for the Jubilee Medal "60 Years of Victory in the Great Patriotic War 1941-1945" (2005), belonging to H. M. Panievin (Minsk Regional Museum of Local Lore).',
		'categories': ('Jubilee Medal "60 Years of Victory in the Great Patriotic War 1941–1945"', 'Orders, decorations and medals of Belarus', 'Awards of Belarus', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('60 лет Победы удостоверение Беларусь 2005',),
		'dedup_categories': ('Jubilee Medal "60 Years of Victory in the Great Patriotic War 1941–1945"',),
	},
	{
		'idx': 90,
		'filename': 'Belarus Jubilee Medal 65 Years of Victory official state certificate cover (2010) - Luban Museum.jpg',
		'description_en': 'Front cover of an official state award certificate of the Republic of Belarus for the Jubilee Medal "65 Years of Victory in the Great Patriotic War 1941-1945" (2010), issued on behalf of the President of the Republic of Belarus to E. F. Samusevič (Luban Museum of People\'s Glory).',
		'categories': ('Jubilee Medal "65 Years of Victory in the Great Patriotic War 1941–1945"', 'Orders, decorations and medals of Belarus', 'Awards of Belarus', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('65 лет Победы удостоверение Беларусь 2010',),
		'dedup_categories': ('Jubilee Medal "65 Years of Victory in the Great Patriotic War 1941–1945"',),
	},
]


def main() -> None:
	'''Run Batch 66 validation, cached higher-res Commons dedup, upload, and live audit.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	meta_path = Path('downloads/batch67_official_docs_part2/candidates_meta.json')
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

	receipts_path = Path('batch66_receipts.json')
	receipts: list[dict[str, Any]] = (
		json.loads(receipts_path.read_text(encoding='utf-8')) if receipts_path.exists() else []
	)
	done_idxs = {
		r.get('idx')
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

		if not dry_run and item['idx'] in done_idxs:
			print(f'[{pos}/{total}] Already done: #{item["idx"]} {fname}', flush=True)
			continue

		m = pool[item['idx']]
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
			raise RuntimeError(f'Item #{item["idx"]} ({fname}) rejected by rights gate: {dec.reason}')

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
			print(f'[{pos}/{total}] DRY-RUN OK: #{item["idx"]} ({dims_tag}) {fname} | {tag}', flush=True)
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
					f'[{pos}/{total}] SKIP higher/equal-res exists #{item["idx"]}: '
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
					'local_width': img_w,
					'local_height': img_h,
					'source_url': rec.detail_url,
				})
				receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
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

		summary = f'Upload public domain 2D official state document ({dims_tag}) from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
			'width': img_w,
			'height': img_h,
			'license': dec.license_wikitext,
			'source_url': rec.detail_url,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{pos}/{total}] UPLOADED {result["title"]}', flush=True)
		time.sleep(0.5)

	if dry_run:
		print(f'BATCH 66 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
		f'BATCH 66 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, '
		f'redlinks={len(redlinks)} {redlinks}, '
		f'dedup_cache=(cats={len(dedup_cache.get("categories", {}))}, '
		f'info={len(dedup_cache.get("imageinfo", {}))}, '
		f'hashes={len(dedup_cache.get("dhashes", {}))})',
		flush=True,
	)


if __name__ == '__main__':
	main()
