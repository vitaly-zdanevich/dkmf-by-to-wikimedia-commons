'''Upload Batch 76 (28 visually verified pre-1918 Belarusian historical, naval, and literary photographs, 1908-1917, from dkmf.by).

All 28 items come from Belarusian national and regional museums on dkmf.by,
visually verified on contact sheets and full-resolution inspections as clean
flat 2D scans of pre-1918 anonymous photographs free of photographer/studio
imprints:
- High-Resolution Historical & Maritime Photographs (10 items >= 800 px):
  1908 cabinet portrait of brothers Pavel (Orthodox priest) and Joil Sasnoŭski
  (Imperial Russian Army officer, 1401x2093); c. 1901-1910 Vilna Catholic priest
  (1385x2173); 1910-1911 Imperial Russian Baltic Fleet naval cutters packed with
  sailors on stone quay (1079x677); 1910-1912 eight Baltic Fleet sailors of
  armored cruiser Pallada (1066x682); 1917 Baltic Fleet sailor D. P. Raščenia
  wearing "Admiral Makarov" cap tally (652x1079); 1912 commemorative portrait
  tableau of 67 board members to commercial service chief V. N. Antipov with
  steam train and lighthouse vignette (1920x1625); 1914 family of military
  physician L. H. Brylioŭ (1473x1832); 1914 studio portrait of WWI/Civil War
  veteran I. I. Litoška (969x1310); 1917 cabinet portrait of K. S. Bryliova
  (810x1233); plus 1901-1910 Kanstancyja Bahuševič (640x767).
- Belarusian Literary Figures & WWI Frontline Heritage (18 items):
  portraits of Yakub Kolas (1908-1912), Maryja Mickievič (1913), Yanka Kupala
  (1912-1916, incl. 1916 portrait in WWI uniform with Uładzisłava Łucevič),
  Ciška Hartny with sisters in Kapyĺ (1912-1913), Kanstancyja Bujło wedding in
  Polack (1916), 1916 WWI timber trenches near Damašy (Maladziečna District),
  1916 winter Neo-Gothic estate gatehouse in Malinaŭščyna, 1913 Kyiv real photo
  postcard, 1916 WWI soldiers, and 1917 Baltic Fleet minelayer Amur sailor
  Michaił Jaŭtuch with his wife.

Supports `--dry-run`, SHA-1 deduplication, cached perceptual Commons higher-res
deduplication, incremental receipts in `batch76_receipts.json`, and a post-upload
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
	# --- 1. High-Resolution Portraits, Clergy & Commemorative Tableau ---
	{
		'idx': 2,
		'filename': 'Brothers Pavel (Orthodox priest) and Joil Sasnouski (Imperial Russian officer) cabinet portrait (1908) - Vileyka Museum.jpg',
		'description_en': 'Cabinet portrait of two brothers photographed in Tambov Governorate, Russian Empire (1908): Russian Orthodox priest Pavel Illarionovich Sasnoŭski (left, wearing cassock and pectoral cross) and Imperial Russian Army officer Joil Sasnoŭski (right, in white summer tunic with shashka saber). Generic embossed "CABINET-PORTRAIT" mount without studio imprint (Vileyka Local History Museum).',
		'categories': ('Priests of the Russian Orthodox Church', 'Imperial Russian Army', 'Tambov Governorate', 'Cabinet cards from the Russian Empire', '1908 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Сосновские 1908', 'Pavel Sasnouski'),
		'dedup_categories': ('Cabinet cards from the Russian Empire',),
	},
	{
		'idx': 5,
		'filename': 'Young Roman Catholic priest photographed in Vilna (1901-1910) - Hrodna Museum of History of Religion.jpg',
		'description_en': 'Full-length studio portrait of an unidentified young Roman Catholic priest in a black cassock standing beside a balustrade pedestal in Vilna, Russian Empire (1901-1910; Hrodna State Museum of History of Religion).',
		'categories': ('Roman Catholic priests from Belarus', 'Roman Catholic priests', 'History of Vilnius', 'People of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('неизвестный ксёндз Вильня', 'Catholic priest Vilna 1910'),
		'dedup_categories': ('Roman Catholic priests from Belarus',),
	},
	{
		'idx': 6,
		'filename': 'Kanstancyja Bahusevic (daughter of Francisak Bahusevic) profile portrait (1901-1910) - Hrodna Historical Museum.jpg',
		'description_en': 'Profile bust portrait of Kanstancyja Bahuševič (daughter of Belarusian poet Francišak Bahuševič), mounted on heavy board (1901-1910; Hrodna State Historical and Archaeological Museum).',
		'categories': ('Francišak Bahuševič', 'People of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Богушевич Констанция', 'Kanstancyja Bahusevic'),
		'dedup_categories': ('Francišak Bahuševič',),
	},
	{
		'idx': 14,
		'filename': 'Commemorative portrait tableau of 67 board members to commercial service chief V. N. Antipov with train and lighthouse (19 Oct 1912, Minsk) - Hrodna Museum.jpg',
		'description_en': 'Commemorative composite portrait tableau dated 19 October 1912 presented to Commercial Service Chief V. N. (V. M.) Antipov in Minsk, displaying 67 captioned portrait medallions around a central portrait of Antipov and a thank-you address, framed by a painted steam passenger train at lower left and a coastal lighthouse with sailing ship at upper left (1912; Hrodna State Museum of History of Religion).',
		'categories': ('Rail transport in the Russian Empire', 'Rail transport in Belarus', 'History of Minsk', '1912 in Belarus', '1912 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Антипову 1912 Минск', 'Antipov 1912 Minsk'),
		'dedup_categories': ('1912 in Belarus', 'History of Minsk'),
	},
	{
		'idx': 23,
		'filename': 'Family of military physician L. H. Bryliou from Vialikija Haradziacicy (1914) - Liuban Museum.jpg',
		'description_en': 'Sepia studio family portrait of military physician L. H. Brylioŭ (resident of Vialikija Haradziacičy, Liubań area) in military tunic with his wife and two young children on an embossed mount (1914; Liubań Museum of People\'s Glory).',
		'categories': ('Liubań District', 'Minsk Governorate', '1914 in the Russian Empire', 'People of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Брилева 1914 Любань',),
		'dedup_categories': ('Liubań District',),
	},
	{
		'idx': 24,
		'filename': 'Studio portrait of WWI veteran I. I. Litoska seated in carved armchair (1914) - Liuban Museum.jpg',
		'description_en': 'Sepia studio portrait of I. I. Litoška (participant of World War I and the 1918-1920 Civil War) seated in an ornate carved armchair holding a book (1914; Liubań Museum of People\'s Glory).',
		'categories': ('Liubań District', '1914 in the Russian Empire', 'People of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Литошка 1914 Любань',),
		'dedup_categories': ('Liubań District',),
	},
	{
		'idx': 36,
		'filename': 'Cabinet portrait of K. S. Bryliova holding flowers and lace parasol (1917) - Liuban Museum.jpg',
		'description_en': 'Full-length cabinet portrait of K. S. Bryliova (wife of military physician L. R. Brylioŭ) holding a bouquet of flowers and a lace parasol beside a turned-leg table (1917; Liubań Museum of People\'s Glory).',
		'categories': ('Liubań District', 'Cabinet cards from the Russian Empire', '1917 in Belarus', '1917 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Брилева 1917 Любань',),
		'dedup_categories': ('Liubań District',),
	},
	# --- 2. Imperial Russian Navy — Baltic Fleet Cruisers Pallada, Admiral Makarov & Minelayer Amur ---
	{
		'idx': 11,
		'filename': 'Imperial Russian Baltic Fleet naval cutters packed with sailors at stone harbor quay (1910-1911) - Liuban Museum.jpg',
		'description_en': 'Pre-WWI photograph from the collection of Baltic Fleet sailor D. P. Raščenia (native of Kaściuki, Liubań area) showing two Imperial Russian Navy rowing cutters packed with white-uniformed sailors moored alongside a stone harbor quay beneath a naval officer in a cape, with sailing vessels and steamships in the port behind (1910-1911; Liubań Museum of People\'s Glory).',
		'categories': ('Imperial Russian Navy', 'Baltic Fleet', 'Ships of the Imperial Russian Navy', '1911 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Балтийский флот шлюпки 1911', 'Imperial Russian Navy cutters 1911'),
		'dedup_categories': ('Baltic Fleet', 'Imperial Russian Navy'),
	},
	{
		'idx': 13,
		'filename': 'Eight Imperial Russian Baltic Fleet sailors of armored cruiser Pallada in white summer uniforms (1910-1912) - Liuban Museum.jpg',
		'description_en': 'Group photograph of eight Imperial Russian Baltic Fleet sailors from the armored cruiser Pallada (cap ribbons reading "ПАЛЛАДА") in white summer jumpers and striped telnyashka undershirts, from the personal archive of sailor D. P. Raščenia of Kaściuki (1910-1912; Liubań Museum of People\'s Glory).',
		'categories': ('Pallada (ship, 1906)', 'Baltic Fleet', 'Imperial Russian Navy', '1912 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Паллада матросы 1912', 'Pallada sailors 1911'),
		'dedup_categories': ('Pallada (ship, 1906)', 'Baltic Fleet'),
	},
	{
		'idx': 37,
		'filename': 'Baltic Fleet sailor D. P. Rascenia of armored cruiser Admiral Makarov (1917) - Liuban Museum.jpg',
		'description_en': 'Full-length outdoor portrait of Imperial Russian / Russian Republic Baltic Fleet sailor D. P. Raščenia (native of Kaściuki, Liubań area, participant in the summer 1917 Baltic Fleet revolutionary events) wearing a double-breasted naval peacoat and peaked cap with "АДМИРАЛЪ МАКАРОВЪ" (armored cruiser Admiral Makarov) cap tally (1917; Liubań Museum of People\'s Glory).',
		'categories': ('Admiral Makarov (ship, 1906)', 'Baltic Fleet', 'Imperial Russian Navy', '1917 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Адмирал Макаров матрос 1917', 'Admiral Makarov sailor 1917'),
		'dedup_categories': ('Admiral Makarov (ship, 1906)', 'Baltic Fleet'),
	},
	{
		'idx': 39,
		'filename': 'Baltic Fleet minelayer Amur sailor Michail Jautuch with his wife (1917) - Baranavicy Museum.jpg',
		'description_en': 'Studio portrait of Baltic Fleet sailor Michaił Ivanavič Jaŭtuch (1888-1943, native of Savičy, Navahrudak Uyezd, enrolled in the 1st Baltic Naval Crew in 1909 and crewman of minelayer Amur) standing beside his seated wife Maryja Hryhorjeŭna (1917; Baranavičy Local History Museum).',
		'categories': ('Amur (ship, 1909)', 'Baltic Fleet', 'Imperial Russian Navy', '1917 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Евтух Амур 1917', 'Amur minelayer 1917'),
		'dedup_categories': ('Amur (ship, 1909)', 'Baltic Fleet'),
	},
	{
		'idx': 40,
		'filename': 'Baltic Fleet sailor Michail Jautuch in naval overcoat with Amur cap tally and his wife (1917) - Baranavicy Museum.jpg',
		'description_en': 'Full-length studio portrait of Baltic Fleet sailor Michaił Ivanavič Jaŭtuch (1888-1943) in naval greatcoat and cap bearing the "АМУРЪ" (minelayer Amur) ribbon standing with his wife Maryja Hryhorjeŭna in winter coat (1917; Baranavičy Local History Museum).',
		'categories': ('Amur (ship, 1909)', 'Baltic Fleet', 'Imperial Russian Navy', '1917 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Евтух матрос Амур 1917',),
		'dedup_categories': ('Amur (ship, 1909)', 'Baltic Fleet'),
	},
	# --- 3. Belarusian Literary Figures (1908-1916) ---
	{
		'idx': 3,
		'filename': 'Yakub Kolas seated outdoors in peaked cap with notebook (1908) - Yakub Kolas Museum.jpg',
		'description_en': 'Archival photograph of Belarusian poet Yakub Kolas seated outdoors in a dark blouse and peaked cap holding a notebook; print bearing dedication inscriptions to Natallia Siamionaŭna Turaviec (1908; State Literary-Memorial Museum of Yakub Kolas).',
		'categories': ('Yakub Kolas', '1908 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Yakub Kolas 1908', 'Якуб Колас 1908'),
		'dedup_categories': ('Yakub Kolas',),
	},
	{
		'idx': 4,
		'filename': 'Yakub Kolas bust portrait in dark kosovorotka shirt (1908) - Yakub Kolas Museum.jpg',
		'description_en': 'Archival bust portrait of Belarusian poet Yakub Kolas wearing a dark shirt (1908; State Literary-Memorial Museum of Yakub Kolas).',
		'categories': ('Yakub Kolas', '1908 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Yakub Kolas 1908 portrait', 'Якуб Колас портрет 1908'),
		'dedup_categories': ('Yakub Kolas',),
	},
	{
		'idx': 15,
		'filename': 'Yakub Kolas oval studio portrait in uniform tunic in Pinsk (1912) - Yakub Kolas Museum.jpg',
		'description_en': 'Oval studio portrait of Belarusian poet Yakub Kolas in a dark uniform tunic photographed in Pinsk (1912; State Literary-Memorial Museum of Yakub Kolas).',
		'categories': ('Yakub Kolas', 'History of Pinsk', '1912 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Yakub Kolas 1912 Pinsk', 'Якуб Колас Пинск 1912'),
		'dedup_categories': ('Yakub Kolas',),
	},
	{
		'idx': 16,
		'filename': 'Yanka Kupala seated at desk in Saint Petersburg (1912) - Yanka Kupala Museum.jpg',
		'description_en': 'Sepia photograph of Belarusian poet Yanka Kupala seated in profile at a study desk in Saint Petersburg (1912; State Literary Museum of Yanka Kupala).',
		'categories': ('Yanka Kupala', '1912 in Saint Petersburg', '1912 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Yanka Kupala 1912', 'Янка Купала 1912 Петербург'),
		'dedup_categories': ('Yanka Kupala',),
	},
	{
		'idx': 17,
		'filename': 'Yanka Kupala portrait in fur collar coat and astrakhan cap in Saint Petersburg (1912) - Yanka Kupala Museum.jpg',
		'description_en': 'Archival portrait of Belarusian poet Yanka Kupala wearing a winter fur-collared coat and astrakhan hat, photographed in Saint Petersburg (1912; State Literary Museum of Yanka Kupala).',
		'categories': ('Yanka Kupala', '1912 in Saint Petersburg', '1912 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Yanka Kupala 1912 hat', 'Янка Купала 1912'),
		'dedup_categories': ('Yanka Kupala',),
	},
	{
		'idx': 19,
		'filename': 'Maryja Dzmitryjeuna Mickievic (wife of Yakub Kolas) portrait (1913) - Yakub Kolas Museum.jpg',
		'description_en': 'Archival portrait of Maryja Dzmitryjeŭna Mickievič (née Kamieńskaja), wife of Belarusian poet Yakub Kolas (1913; State Literary-Memorial Museum of Yakub Kolas).',
		'categories': ('Yakub Kolas', '1913 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Мицкевич Мария 1913', 'Maryja Mickievic'),
		'dedup_categories': ('Yakub Kolas',),
	},
	{
		'idx': 20,
		'filename': 'Ciska Hartny (Zmicier Zylunovic) with sisters Kacjaryna and Lizavieta in Kapyl (1912-1913) - Museum of Belarusian Literature.jpg',
		'description_en': 'Full-length winter portrait of Belarusian writer and statesman Ciška Hartny (Źmicier Žyłunovič, 1887-1937) standing on the right in fur hat and cane beside his sisters Lizavieta and Kacjaryna in Kapyĺ, Minsk Governorate (1912-1913; State Museum of the History of Belarusian Literature).',
		'categories': ('Ciška Hartny', 'Kapyĺ', 'Minsk Governorate', '1913 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Тишка Гартный с сестрами', 'Ciska Hartny 1913'),
		'dedup_categories': ('Ciška Hartny',),
	},
	{
		'idx': 21,
		'filename': 'Yanka Kupala frontispiece portrait from book Slacham zyccia (1913, Saint Petersburg) - Yanka Kupala Museum.jpg',
		'description_en': 'Printed frontispiece portrait plate of Belarusian poet Yanka Kupala from his 1913 Saint Petersburg poetry collection "Šlacham žyćcia" (Along Life\'s Way) with facsimile autograph below (1913; State Literary Museum of Yanka Kupala).',
		'categories': ('Yanka Kupala', '1913 in Saint Petersburg', '1913 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Yanka Kupala 1913', 'Шляхам жыцця Купала 1913'),
		'dedup_categories': ('Yanka Kupala',),
	},
	{
		'idx': 32,
		'filename': 'Belarusian poetess Kanstancyja Bujlo on her wedding day with husband Vitalij Adolfavic in Polack (1916) - Museum of Belarusian Literature.jpg',
		'description_en': 'Full-length cabinet wedding portrait of Belarusian poetess Kanstancyja Bujło (Kanstancyja Kalečyc, 1893-1986) in bridal gown and veil beside her husband Vitalij Adolfavič in uniform in Polack (1916; State Museum of the History of Belarusian Literature).',
		'categories': ('Kanstancyja Bujlo', 'Poets from Belarus', 'History of Polack', '1916 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Буйло Констанция 1916', 'Kanstancyja Bujlo'),
		'dedup_categories': ('Kanstancyja Bujlo',),
	},
	{
		'idx': 33,
		'filename': 'Yanka Kupala in WWI uniform with wife Uladzislava Lucevic (1916) - Yanka Kupala Museum.jpg',
		'description_en': 'Original sepia studio photograph of Belarusian poet Yanka Kupala in his World War I Russian Empire road-construction detachment uniform alongside his wife Uładzisłava Francaŭna Łucevič (née Stankievič) (1916; State Literary Museum of Yanka Kupala).',
		'categories': ('Yanka Kupala', '1916 in Belarus', '1916 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Янка Купала и Владислава 1916', 'Yanka Kupala 1916'),
		'dedup_categories': ('Yanka Kupala',),
	},
	{
		'idx': 34,
		'filename': 'Yanka Kupala in WWI military tunic in Polack (1916) - Yanka Kupala Museum.jpg',
		'description_en': 'Archival portrait of Belarusian poet Yanka Kupala in World War I military tunic, likely photographed in Polack (1916; State Literary Museum of Yanka Kupala).',
		'categories': ('Yanka Kupala', 'History of Polack', '1916 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Янка Купала Полоцк 1916', 'Yanka Kupala Polack 1916'),
		'dedup_categories': ('Yanka Kupala',),
	},
	{
		'idx': 35,
		'filename': 'Yanka Kupala oval portrait in peaked military cap (1916) - Yanka Kupala Museum.jpg',
		'description_en': 'Archival oval portrait of Belarusian poet Yanka Kupala wearing a World War I peaked military cap and overcoat (1916; State Literary Museum of Yanka Kupala).',
		'categories': ('Yanka Kupala', '1916 in Belarus', '1916 in the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Янка Купала 1916 фуражка', 'Yanka Kupala cap 1916'),
		'dedup_categories': ('Yanka Kupala',),
	},
	# --- 4. WWI Belarus Frontline, Architecture & Real Photo Postcards ---
	{
		'idx': 22,
		'filename': 'Mother and young girl in white dress photographed in Kyiv (1913 real photo postcard) - Hrodna Historical Museum.jpg',
		'description_en': 'Real photo postcard from Kyiv showing a seated woman holding a young girl in a white dress on her lap against a rustic studio bench (1913; Hrodna State Historical and Archaeological Museum).',
		'categories': ('History of Kyiv', '1913 in the Russian Empire', 'People of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Киев 1913 женщина девочка',),
		'dedup_categories': ('History of Kyiv',),
	},
	{
		'idx': 28,
		'filename': 'Imperial Russian WWI soldier Andrej Prakapovic with comrade wearing St. George Cross (1916) - Liuban Museum.jpg',
		'description_en': 'World War I studio photograph of Imperial Russian Army soldier Andrej Ivanavič Prakapovič (native of Novaja Dubrova, Liubań District) seated with a comrade wearing the Cross of St. George (1916; Liubań Museum of People\'s Glory).',
		'categories': ('Imperial Russian Army', 'Liubań District', '1916 in the Russian Empire', 'Eastern Front theatre of World War I'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Прокопович 1916 Любань',),
		'dedup_categories': ('Liubań District',),
	},
	{
		'idx': 30,
		'filename': 'WWI timber-revetted frontline trenches near Damasy in Maladziecna District (1916) - Minsk Regional Museum.jpg',
		'description_en': 'World War I photograph inscribed "Окопы подъ Молодечно" (Trenches near Maladziečna) showing three Imperial Russian soldiers inside log-revetted frontline trenches near the village of Damašy, Maladziečna area (1916; Minsk Regional Local History Museum).',
		'categories': ('Maladziečna District', 'Eastern Front theatre of World War I', 'World War I trench warfare', 'Imperial Russian Army', '1916 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Окопы под Молодечно 1916', 'Домаши окопы 1916'),
		'dedup_categories': ('Maladziečna District', 'Eastern Front theatre of World War I'),
	},
	{
		'idx': 31,
		'filename': 'Neo-Gothic estate entrance gatehouse in Malinauscyna in winter snow (1916) - Minsk Regional Museum.jpg',
		'description_en': 'Winter photograph of the whitewashed Neo-Gothic twin-turret entrance gatehouse ("Brama") and fence of the Malinaŭščyna estate in Maladziečna District (1916; Minsk Regional Local History Museum).',
		'categories': ('Maladziečna District', 'Gates in Belarus', '1916 in Belarus'),
		'rights_kwargs': {'anonymous_published_country': 'BY'},
		'dedup_queries': ('Малиновщина брама 1916', 'Malinauscyna gatehouse'),
		'dedup_categories': ('Maladziečna District', 'Gates in Belarus'),
	},
]


def main() -> None:
	'''Run Batch 76 validation, deduplication, Commons upload, and live audit.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	base = Path('downloads/batch76_belarus_pre1931')
	meta_by_idx = {
		m['idx']: m
		for m in json.loads((base / 'candidates_meta.json').read_text(encoding='utf-8'))
	}
	receipts_path = Path('batch76_receipts.json')
	receipts: list[dict[str, Any]] = (
		json.loads(receipts_path.read_text(encoding='utf-8'))
		if receipts_path.exists()
		else []
	)
	done_slugs = {r['slug'] for r in receipts}

	commons_site = pywikibot.Site('commons', 'commons')
	dedup_cache: dict[str, Any] = {}

	all_cats = sorted({c for item in ITEMS for c in item['categories']} | {DKMF_COMMON_CATEGORY})
	for i in range(0, len(all_cats), 40):
		chunk = [f'Category:{c}' for c in all_cats[i:i + 40]]
		res = commons_site.simple_request(
			action='query',
			titles='|'.join(chunk),
			redirects='1',
			prop='templates',
			tllimit='max',
		).submit()
		if res['query'].get('redirects'):
			raise RuntimeError(f'Redirected categories in Batch 76: {res["query"]["redirects"]}')
		for p in res['query']['pages'].values():
			if 'missing' in p:
				raise RuntimeError(f'Missing category in Batch 76: {p["title"]}')
			for tm in p.get('templates', []):
				if tm['title'] == 'Template:Category redirect':
					raise RuntimeError(f'Soft-redirect category in Batch 76: {p["title"]}')

	total = len(ITEMS)
	seen_filenames: set[str] = set()
	for pos, item in enumerate(ITEMS, 1):
		m = meta_by_idx[item['idx']]
		rec = parse_exhibit_json(dict(m['raw']))
		img_path = Path(m['file'])
		if not img_path.exists():
			raise FileNotFoundError(f'Missing image file: {img_path}')

		fname = item['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate target filename in ITEMS: {fname}')
		seen_filenames.add(fname)

		if rec.slug in done_slugs and not dry_run:
			print(f'[{pos}/{total}] SKIP already processed #{item["idx"]} {rec.slug}', flush=True)
			continue

		dec = rights.evaluate_rights(
			rec,
			visual_2d_verified=True,
			current_year=2026,
			**item['rights_kwargs'],
		)
		if not dec.eligible:
			raise RuntimeError(f'Rights blocked #{item["idx"]} {rec.slug}: {dec.reason}')

		img_bytes = img_path.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()
		with Image.open(img_path) as im:
			img_w, img_h = im.size
		dims_tag = f'{img_w}x{img_h} px'
		if len(fname.encode('utf-8')) > 235:
			raise ValueError(f'Filename too long: {fname}')
		if 'high-res' in fname.lower() and max(img_w, img_h) < 1500:
			raise ValueError(f'Low-res file uses high-res in filename: {fname}')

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

		summary = f'Upload public domain 2D pre-1918 historical photograph ({dims_tag}) from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
		print(f'BATCH 76 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
		f'BATCH 76 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, '
		f'redlinks={len(redlinks)} {redlinks}, '
		f'dedup_cache=(cats={len(dedup_cache.get("categories", {}))}, '
		f'info={len(dedup_cache.get("imageinfo", {}))}, '
		f'hashes={len(dedup_cache.get("dhashes", {}))})',
		flush=True,
	)


if __name__ == '__main__':
	main()
