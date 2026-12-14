'''Upload Batch 55 (39 visually verified portrait-free official state documents and 2 pre-1900 Bahdanovich Museum historical photographs from dkmf.by).

Covers:
- 6 interwar Polish official certificates (1932-1945, Nesvizh, Kletsk, Polish II Corps Monte Cassino).
- 33 portrait-free BSSR, USSR, and Republic of Belarus official state certificates, mandates,
  award books, and ZAGS civil registry documents (1935-2004), including:
  - Maksim Tank 1944 BSSR Council of People's Commissars mandate and 1945 Partisan Medal certificate
  - Adam Bahdanovich (1940), Vyacheslav Bahdanovich (1940), and Alexandra Bahdanovich (1947) ZAGS death certificates
  - 1947 Supreme Soviet of the BSSR Deputy Free-Travel Pass (1500x1108)
  - 1947 Gosstrakh BSSR agricultural insurance policy (1007x1500)
  - 1943 Stalingrad, 1948 30 Years Soviet Army, 1967 20 Years Victory, 1970 Marshal Grechko,
    1977 Honored Cultural Worker of BSSR, 1979 60 Years Armed Forces, 1995 & 2004 Republic of Belarus medals.
- 2 pre-1900 Maksim Bahdanovich Literary Museum historical photographs:
  - 1895 Bahdanovich family group portrait (Adam, Maria, Vadim, Maksim, and Lev)
  - 1899 Maxim Gorky, Yekaterina Peshkova, Adam Bahdanovich, and Alexandra Volzhina by Maxim Dmitriev (1858-1948).

Supports `--dry-run`, SHA-1 deduplication, incremental receipts in `batch55_receipts.json`,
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
	# --- 1. Interwar Polish Official Certificates (6, PL_URAA_1996) ---
	{
		'pool': 'batch55_official_docs',
		'idx': 2,
		'filename': 'Nesvizh Roman Catholic parish baptismal extract for Maria Tatur (1932) - Nesvizh Museum.jpg',
		'description_en': '1932 Polish-language baptismal register extract issued by the Roman Catholic parish church in Nesvizh recording the February 1919 baptism of Maria Tatur (Nesvizh Museum of History and Local Lore).',
		'categories': ('Documents of Poland', 'Niasviž'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 3,
		'filename': 'Nesvizh official smallpox vaccination certificate for Halina Zhyven (1934) - Nesvizh Museum.jpg',
		'description_en': '1934 Polish-language official smallpox vaccination certificate issued in Nesvizh for Halina Zhyven (Nesvizh Museum of History and Local Lore).',
		'categories': ('Documents of Poland', 'Niasviž'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 4,
		'filename': 'Wladyslaw Syrokomla State Gymnasium in Nesvizh school certificate No. 27 (1934) - Nesvizh Museum.jpg',
		'description_en': '1934 school report certificate No. 27 issued by the Władysław Syrokomla State Coeducational Gymnasium in Nesvizh to Tadeusz Rybarski (Nesvizh Museum of History and Local Lore).',
		'categories': ('Documents of Poland', 'Niasviž'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 6,
		'filename': 'Nesvizh tailoring craft journeyman examination certificate (1938) - Nesvizh Museum.jpg',
		'description_en': '1938 Polish-language official tailoring craft journeyman examination certificate issued to Wanda Bialausiewicz in Nesvizh (Nesvizh Museum of History and Local Lore).',
		'categories': ('Documents of Poland', 'Niasviž'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 7,
		'filename': 'Kletsk public primary school graduation certificate No. 6 for Olga Dubina (1939) - Kletsk Museum.jpg',
		'description_en': '1939 Polish-language public primary school graduation certificate No. 6 issued in Kletsk to Olga Dubina (Museum of the History of Kletsk Region).',
		'categories': ('Documents of Poland', 'Klieck'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 33,
		'filename': 'Polish II Corps Monte Cassino Commemorative Cross certificate for sapper Anton Yesis (1945) - Kletsk Museum.jpg',
		'description_en': '1945 Polish II Corps official award certificate for the Monte Cassino Commemorative Cross ("2 Korpus Polski Italia 1944") issued to sapper Anton Yesis of the 13th Company, 10th Battalion, 2nd Warsaw Armoured Division (Museum of the History of Kletsk Region).',
		'categories': ('Polish II Corps', 'Battle of Monte Cassino', 'Documents of Poland', 'Klieck'),
		'rights_kwargs': {'anonymous_published_country': 'PL_URAA_1996'},
	},

	# --- 2. BSSR, USSR & Republic of Belarus Official State Documents (33, portrait-free) ---
	{
		'pool': 'batch55_official_docs',
		'idx': 5,
		'filename': 'BSSR Barysaw City ZAGS Marriage Certificate No. 488 (1935) - Museum of Theater and Music Culture of Belarus.jpg',
		'description_en': '1935 official BSSR NKVD ZAGS marriage certificate No. 488 issued by the Barysaw City Civil Registry Office (State Museum of the History of Theatrical and Musical Culture of Belarus).',
		'categories': ('Marriage certificates of the Soviet Union', 'Documents of Belarus', 'Barysaŭ'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 8,
		'filename': 'Official travel permit to depart Western Belarus from Siemiatycze to Roslavl (November 1939) - Pruzhany Palace Museum.jpg',
		'description_en': 'November 1939 official BSSR travel permit authorizing N. F. Farafonov and his family to depart Siemiatycze (Bielsk County, Western Belarus) for Roslavl (Pruzhany Palatsyk Estate Museum).',
		'categories': ('Documents of Belarus', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 10,
		'filename': 'Byelorussian SSR Order Book cover for Order of the Red Banner of Labour of the BSSR (1939) - Vitebsk Museum.jpg',
		'description_en': '1939 official red cover of Byelorussian SSR Order Book No. 035 for the Order of the Red Banner of Labour of the BSSR issued to Polina Osipovskaya (Vitebsk Regional Museum of Local Lore).',
		'categories': ('Documents of Belarus', 'Orders, decorations and medals of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 14,
		'filename': 'Official ZAGS Death Certificate of Adam Yegorovich Bahdanovich (16 April 1940) - Bahdanovich Museum.jpg',
		'description_en': 'Official NKVD USSR ZAGS Death Certificate No. 984 recording the death of Belarusian ethnographer Adam Yegorovich Bahdanovich (father of poet Maksim Bahdanovich) on 16 April 1940 (Maksim Bahdanovich Museum).',
		'categories': ('Adam Bahdanovich', 'Death certificates', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 15,
		'filename': 'Official ZAGS Death Certificate of Vyacheslav Adamovich Bahdanovich (25 May 1940) - Bahdanovich Museum.jpg',
		'description_en': 'Official NKVD USSR ZAGS Death Certificate No. 1441 recording the death of Vyacheslav Adamovich Bahdanovich on 25 May 1940 (Maksim Bahdanovich Museum).',
		'categories': ('Maksim Bahdanovich', 'Death certificates', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 18,
		'filename': 'USSR People Commissariat of Defense military exemption certificate (1943) - Hantsavichy Museum.jpg',
		'description_en': '1943 USSR People\'s Commissariat of Defense official certificate of exemption from military service No. 16/1407 issued to Anton Klevets (Hantsavichy District Museum of Local Lore).',
		'categories': ('Certificates of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 22,
		'filename': 'Medal For the Defence of Stalingrad award certificate No. 45321 (1943) - Krupki Museum.jpg',
		'description_en': '1943 official USSR award certificate No. 45321 for the Medal "For the Defence of Stalingrad" issued to P. A. Bespayasko (Krupki Museum of History and Local Lore).',
		'categories': ('Medal "For the Defence of Stalingrad"', 'Certificates of the Soviet Union', 'Orders, decorations and medals of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 24,
		'filename': 'BSSR Council of Peoples Commissars official mandate for poet Maksim Tank (3 November 1944) - Myadzyel Museum.jpg',
		'description_en': 'Official mandate issued on 3 November 1944 by the Council of People\'s Commissars of the BSSR appointing Belarusian poet Maksim Tank (Yauhen Skurko) as plenipotentiary for the evacuation of Belarusian population from Poland (Myadzyel Museum of People\'s Glory).',
		'categories': ('Maksim Tank', 'Documents of Belarus', 'Certificates of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 27,
		'filename': 'USSR Order Book cover for Order of the Red Banner of partisan commander F. A. Danovich (1944) - Baranavichy Museum.jpg',
		'description_en': '1944 USSR Order Book No. 172455 cover for the Order of the Red Banner awarded to Yakub Kolas partisan detachment commander Fyodor Danovich (Baranavichy Local Lore Museum).',
		'categories': ('Order of the Red Banner', 'Orders, decorations and medals of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 31,
		'filename': 'Red Army Higher Officers Artillery School wartime graduation certificate (1945) - Lyuban Museum.jpg',
		'description_en': '1945 official graduation certificate No. UO 1609 from the four-month wartime course at the Red Army Higher Officers Artillery School (Lyuban Museum of People\'s Glory).',
		'categories': ('Certificates of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 32,
		'filename': 'Belarusian Partisan Headquarters Medal Partisan of the Patriotic War certificate for Maksim Tank (1945) - Myadzyel Museum.jpg',
		'description_en': '1945 official Temporary Certificate No. 60317 signed by the Chief of the Belarusian Headquarters of the Partisan Movement awarding the Medal "To a Partisan of the Patriotic War" 1st Class to Belarusian poet Maksim Tank (Yauhen Skurko) (Myadzyel Museum of People\'s Glory).',
		'categories': ('Maksim Tank', 'Medal "To a Partisan of the Patriotic War"', 'Documents of Belarus', 'Certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 34,
		'filename': 'BSSR NKVD ZAGS Marriage Certificate No. 5 (1945) - Lyuban Museum.jpg',
		'description_en': '1945 official BSSR NKVD ZAGS Marriage Certificate No. 5 (Lyuban Museum of People\'s Glory).',
		'categories': ('Marriage certificates of the Soviet Union', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 39,
		'filename': 'USSR Order Book interior listing Order of Alexander Nevsky and Orders of Red Banner (1947) - Lyuban Museum.jpg',
		'description_en': '1947 USSR Order Book A No. 991755 interior spread listing awards of the Order of the Patriotic War 1st Class, Order of Alexander Nevsky, and two Orders of the Red Banner to M. F. Krepsky (Lyuban Museum of People\'s Glory).',
		'categories': ('Order of Alexander Nevsky (Soviet Union)', 'Order of the Red Banner', 'Order of the Patriotic War', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 40,
		'filename': 'Supreme Soviet of the BSSR Deputy Free-Travel Pass No. 272 (1947) - Minsk Regional Museum.jpg',
		'description_en': 'High-resolution Belarusian-language official pass No. 272 accompanying the Deputy Credential of the Supreme Soviet of the Byelorussian SSR issued to A. I. Valynets in 1947 (Minsk Regional Museum of Local Lore).',
		'categories': ('Supreme Soviet of the Byelorussian Soviet Socialist Republic', 'Documents of Belarus', 'Certificates of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 41,
		'filename': 'Gosstrakh USSR BSSR mandatory agricultural insurance policy No. 18-20 (1947) - Baranavichy Museum.jpg',
		'description_en': 'High-resolution 1947 Gosstrakh USSR official mandatory property and livestock insurance certificate No. 18/20 issued in Novaya Mysh District, BSSR (Baranavichy Local Lore Museum).',
		'categories': ('Documents of Belarus', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 42,
		'filename': 'Official ZAGS Death Certificate of Alexandra Afanasyevna Bahdanovich (9 September 1947) - Bahdanovich Museum.jpg',
		'description_en': 'Official USSR ZAGS Death Certificate No. 601 recording the death of Alexandra Afanasyevna Bahdanovich on 9 September 1947 (Maksim Bahdanovich Museum).',
		'categories': ('Maksim Bahdanovich', 'Death certificates', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 43,
		'filename': 'Jubilee Medal 30 Years of the Soviet Army and Navy official certificate (1948) - Lyuban Museum.jpg',
		'description_en': 'High-resolution 1948 official USSR award certificate with color medal print for the Jubilee Medal "30 Years of the Soviet Army and Navy" issued to Senior Lieutenant S. P. Makhunov (Lyuban Museum of People\'s Glory).',
		'categories': ('Jubilee Medal "30 Years of the Soviet Army and Navy"', 'Certificates of the Soviet Union', 'Orders, decorations and medals of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 44,
		'filename': 'USSR Order Book cover for Order of Lenin No. 930691 (1948) - Kastsyukovichy Museum.jpg',
		'description_en': '1948 USSR Order Book No. 930691 cover for the Order of Lenin awarded to Parfeny Vasilevsky (Kastsyukovichy Museum of Local Lore).',
		'categories': ('Order of Lenin', 'Orders, decorations and medals of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 73,
		'filename': 'Jubilee Medal Twenty Years of Victory 1941-1945 certificate cover (1967) - Lyuban Museum.jpg',
		'description_en': 'High-resolution 1967 official USSR award certificate B No. 1023339 for the Jubilee Medal "Twenty Years of Victory in the Great Patriotic War 1941–1945" (Lyuban Museum of People\'s Glory).',
		'categories': ('Jubilee Medal "Twenty Years of Victory in the Great Patriotic War 1941–1945"', 'Certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 80,
		'filename': 'Jubilee Medal 50 Years of the Armed Forces of the USSR certificate cover (1969) - Lyuban Museum.jpg',
		'description_en': '1969 official USSR award certificate cover for the Jubilee Medal "50 Years of the Armed Forces of the USSR" issued to N. P. Kapustin (Lyuban Museum of People\'s Glory).',
		'categories': ('Jubilee Medal "50 Years of the Armed Forces of the USSR"', 'Certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 81,
		'filename': 'Belarusian Partisan Certificate Pasvedchanne partyzana Belarusi cover (1969) - Minsk Regional Museum.jpg',
		'description_en': '1969 Belarusian-language official cover of "Pasvedchanne partyzana Belarusi" (Certificate of a Partisan of Belarus) No. 110867 issued to Grigory Panevin (Minsk Regional Museum of Local Lore).',
		'categories': ('Documents of Belarus', 'Certificates of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 84,
		'filename': 'USSR Ministry of Defense 25 Years of Victory badge certificate signed by Marshal A. Grechko (1970) - Lyuban Museum.jpg',
		'description_en': 'High-resolution 1970 USSR Ministry of Defense official certificate "For Valour and Courage in the Great Patriotic War" bearing facsimile signature of Marshal of the Soviet Union A. Grechko (Lyuban Museum of People\'s Glory).',
		'categories': ('Certificates of the Soviet Union', 'Orders, decorations and medals of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 88,
		'filename': 'USSR Driver License Permis de conduire red cover (1975) - Lyuban Museum.jpg',
		'description_en': '1975 official red cover of a Soviet driver\'s license ("Водительское удостоверение / Permis de conduire") issued in Lyuban, BSSR (Lyuban Museum of People\'s Glory).',
		'categories': ("Driver's licenses of the Soviet Union", 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 89,
		'filename': 'USSR Winner of Socialist Competition 1976 official badge certificate (1977) - Kalinkavichy Museum.jpg',
		'description_en': '1977 official USSR award certificate with color badge illustration for the "Winner of Socialist Competition 1976" badge (Kalinkavichy Local Lore Museum).',
		'categories': ('Certificates of the Soviet Union', 'Orders, decorations and medals of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 90,
		'filename': 'Presidium of the Supreme Soviet of the BSSR Honored Cultural Worker certificate No. 164 (25 November 1977) - Yelsk Museum.jpg',
		'description_en': 'Official certificate No. 164 issued on 25 November 1977 by the Presidium of the Supreme Soviet of the BSSR conferring the honorary title "Honored Cultural Worker of the Byelorussian SSR" upon Mikhail Zasynets (Yelsk Local Lore Museum).',
		'categories': ('Supreme Soviet of the Byelorussian Soviet Socialist Republic', 'Certificates of Belarus', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 92,
		'filename': 'Jubilee Medal 60 Years of the Armed Forces of the USSR interior certificate (1979) - Lyuban Museum.jpg',
		'description_en': 'High-resolution 1979 official USSR interior award certificate with color medal print for the Jubilee Medal "60 Years of the Armed Forces of the USSR" issued to N. P. Kapustin (Lyuban Museum of People\'s Glory).',
		'categories': ('Jubilee Medal "60 Years of the Armed Forces of the USSR"', 'Certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 108,
		'filename': 'USSR Marriage Certificate cover of poet Danuta Bichel-Zahnetava (1983) - Bahdanovich Museum.jpg',
		'description_en': '1983 official USSR Marriage Certificate cover belonging to Belarusian poet Danuta Bichel-Zahnetava and Arnold Zahnetau (Maksim Bahdanovich Museum).',
		'categories': ('Marriage certificates of the Soviet Union', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 114,
		'filename': 'USSR Order Book cover for Order of the Patriotic War 1st Class (1985) - Lyuban Museum.jpg',
		'description_en': '1985 official USSR Order Book cover for the Order of the Patriotic War 1st Class awarded to WWII veteran N. P. Kapustin (Lyuban Museum of People\'s Glory).',
		'categories': ('Order of the Patriotic War', 'Orders, decorations and medals of the Soviet Union', 'Documents of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 116,
		'filename': 'Jubilee Medal Forty Years of Victory 1941-1945 interior certificate (1985) - Kalinkavichy Museum.jpg',
		'description_en': '1985 official USSR interior award certificate with color medal print for the Jubilee Medal "Forty Years of Victory in the Great Patriotic War 1941–1945" (Kalinkavichy Local Lore Museum).',
		'categories': ('Jubilee Medal "Forty Years of Victory in the Great Patriotic War 1941–1945"', 'Certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 121,
		'filename': 'Jubilee Medal 70 Years of the Armed Forces of the USSR certificate cover (1988) - Lyuban Museum.jpg',
		'description_en': '1988 official USSR award certificate cover for the Jubilee Medal "70 Years of the Armed Forces of the USSR" issued to N. P. Kapustin (Lyuban Museum of People\'s Glory).',
		'categories': ('Jubilee Medal "70 Years of the Armed Forces of the USSR"', 'Certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 123,
		'filename': 'Jubilee Medal 70 Years of the Armed Forces of the USSR interior certificate (1989) - Kalinkavichy Museum.jpg',
		'description_en': '1989 official USSR interior award certificate with color medal print for the Jubilee Medal "70 Years of the Armed Forces of the USSR" issued to Ivan Shulyak (Kalinkavichy Local Lore Museum).',
		'categories': ('Jubilee Medal "70 Years of the Armed Forces of the USSR"', 'Certificates of the Soviet Union'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-RU-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 128,
		'filename': 'Republic of Belarus Jubilee Medal 50 Years of Victory 1941-1945 certificate (1995) - Lyuban Museum.jpg',
		'description_en': 'High-resolution 1995 Belarusian-language official Republic of Belarus award certificate with color medal print for the Jubilee Medal "50 Years of Victory in the Great Patriotic War 1941–1945" (Lyuban Museum of People\'s Glory).',
		'categories': ('Certificates of Belarus', 'Orders, decorations and medals of Belarus', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},
	{
		'pool': 'batch55_official_docs',
		'idx': 134,
		'filename': 'Republic of Belarus Jubilee Medal 60 Years of Liberation of Belarus interior certificate (2004) - Lyuban Museum.jpg',
		'description_en': 'High-resolution 2004 Belarusian-language official Republic of Belarus award certificate with color medal print for the Jubilee Medal "60 Years of Liberation of the Republic of Belarus from Nazi Invaders" (Lyuban Museum of People\'s Glory).',
		'categories': ('Certificates of Belarus', 'Orders, decorations and medals of Belarus', 'Documents of Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
	},

	# --- 3. Pre-1900 Bahdanovich Literary Museum Historical Photographs (2) ---
	{
		'pool': 'batch56_bahdanovich_photos',
		'idx': 6,
		'filename': 'Maxim Dmitriev - Maxim Gorky, Yekaterina Peshkova, Adam Bahdanovich and Alexandra Volzhina (1899) - Bahdanovich Museum.jpg',
		'description_en': '1899 group photograph taken by Russian photographer Maxim Petrovich Dmitriev (1858-1948) showing Maxim Gorky, Adam Yegorovich Bahdanovich, Maria Volzhina (Rodionova), Vladimir Rodionov (standing), and Yevgenia Rodionova, Yekaterina Peshkova with son Maxim, and Alexandra Volzhina (seated) (Maksim Bahdanovich Museum).',
		'categories': ('Maxim Gorky', 'Yekaterina Peshkova', 'Adam Bahdanovich', 'Maxim Dmitriev', '1899 in Russia'),
		'rights_kwargs': {'force_year': 1899, 'author_death_year': 1948},
	},
	{
		'pool': 'batch56_bahdanovich_photos',
		'idx': 7,
		'filename': 'Bahdanovich family portrait - Adam, Maria and children Vadim, Maksim and Lev (1895) - Bahdanovich Museum.jpg',
		'description_en': '1895 group portrait of the Bahdanovich family: Adam Yegorovich Bahdanovich, Maria Afanasyevna Bahdanovich (d. 1896), and their children Vadim, future Belarusian poet Maksim Bahdanovich, and Lev (Maksim Bahdanovich Museum).',
		'categories': ('Maksim Bahdanovich', 'Adam Bahdanovich', '1895 in Belarus'),
		'rights_kwargs': {'force_year': 1895, 'allow_anonymous_override': True},
	},
]


def main() -> None:
	'''Dry-run or execute Batch 55 uploads to Wikimedia Commons.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	pools: dict[str, dict[int, dict[str, Any]]] = {}
	for pname in ('batch55_official_docs', 'batch56_bahdanovich_photos'):
		p = Path('downloads') / pname / 'candidates_meta.json'
		pools[pname] = {m['idx']: m for m in json.loads(p.read_text(encoding='utf-8'))}

	receipts_path = Path('batch55_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists() and not dry_run:
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_titles = {r.get('commons_title', '').removeprefix('File:') for r in receipts}

	commons_site = pywikibot.Site('commons', 'commons')
	all_cats = sorted({c for item in ITEMS for c in item['categories']} | {DKMF_COMMON_CATEGORY})
	bad_cats: list[tuple[str, str]] = []
	for i in range(0, len(all_cats), 40):
		chunk = [f'Category:{c}' for c in all_cats[i:i + 40]]
		res = commons_site.simple_request(
			action='query',
			titles='|'.join(chunk),
			prop='templates',
			tltemplates='Template:Category redirect',
			tllimit='max',
		).submit()
		for p in res['query']['pages'].values():
			if 'missing' in p:
				bad_cats.append(('MISSING', p['title']))
			elif p.get('templates') or 'redirect' in p:
				bad_cats.append(('REDIR', p['title']))
	if bad_cats:
		raise RuntimeError(f'Invalid categories in Batch 55: {bad_cats}')

	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for pos, item in enumerate(ITEMS, start=1):
		fname = item['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate filename in Batch 55: {fname}')
		seen_filenames.add(fname)

		if not dry_run and fname in done_titles:
			print(f'[{pos}/{total}] Already done: {fname}', flush=True)
			continue

		m = pools[item['pool']][item['idx']]
		raw_copy = dict(m['raw'])
		rkwargs = dict(item['rights_kwargs'])
		force_year = rkwargs.pop('force_year', None)
		if force_year is not None:
			raw_copy['CreatingTimes'] = [{'StartYear': force_year, 'EndYear': force_year, 'IsSupposably': False, 'PeriodString': f'{force_year} г.'}]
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
			raise RuntimeError(f"Item #{item['idx']} ({fname}) rejected by rights gate: {dec.reason}")

		img_path = Path(m['file'])
		if not img_path.exists():
			raise FileNotFoundError(f'Missing image file: {img_path}')
		img_bytes = img_path.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()
		dims_tag = f"{m.get('w')}x{m.get('h')} px" if m.get('w') and m.get('h') else ''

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

		summary = f'Upload public domain 2D official document/historical photo ({dims_tag}) from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
		print(f'BATCH 55 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
	print(f'BATCH 55 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
