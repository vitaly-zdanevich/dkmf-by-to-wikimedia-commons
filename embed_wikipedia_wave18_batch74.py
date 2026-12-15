'''Embed high-resolution (>=800px) Batch 74 Commons uploads across 8 Wikipedia languages (Wave 18).

Strict quality gates enforced in code:
1. Every embedded file is verified live on Commons to exist AND have `max(width, height) >= 800` px.
2. Every embed uses universal `|thumb|` markup (never Latin `|mini|` on Cyrillic wikis).
3. Targets 34 low-image-count articles across `be`, `be-tarask`, `ru`, `pl`, `uk`, `en`, `de`, and `lt`,
   illustrating Motaĺ, Ivanava District & Belarusian folk dress (Aliaksiej Miniuk 1930s studio print,
   720x1083), Polotsk District & Western Dvina River (1901-1917 railway truss bridge postcard by
   M. M. Livshits, 817x511), Belarusian cymbaly folk ensemble (1930 Ivianiec wedding, 848x544), and
   traditional flax spinning with distaff & spindle (1920-1939 Ivianiec, 560x848).

Supports `--dry-run` (checks live Commons dimensions + page anchors) and incremental receipts in
`wikipedia_wave18_receipts.json`.
'''

import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR


MIN_LONG_EDGE_PX = 800

MOTAL_FILE = 'Polesie rural youth in traditional shirts against painted folk backdrop in Motal by Aliaksiej Miniuk (1930s) - Motal Museum.jpg'
POLOTSK_BRIDGE_FILE = 'Polotsk railway truss bridge across Western Dvina River postcard by M M Livshits (1901-1917) - Polotsk Museum.jpg'
CYMBALY_FILE = 'Traditional village wedding with cymbaly, accordion and violin musicians in Ivianiec (1930) - Ivianiec Museum.jpg'
SPINNING_FILE = 'Girl spinning flax with distaff and spindle beside handwoven bedspread in Ivianiec (1920-1939) - Ivianiec Museum.jpg'


EDITS: list[dict[str, Any]] = [
	# --- 1. Motaĺ, Ivanava District & Belarusian Folk Costume (720x1083 px, 14 articles) ---
	{
		'lang': 'be',
		'title': 'Іванаўскі раён',
		'anchor': '== Гісторыя ==',
		'files': [(MOTAL_FILE, 'Палеская моладзь у традыцыйным адзенні ў Моталі (1930-я гады, фота Аляксея Мінюка)')],
		'summary': 'Дададзены міжваенны этнаграфічны фотаздымак з Моталя Аляксея Мінюка (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Янаўскі раён (Берасьцейская вобласьць)',
		'anchor': '== Насельніцтва ==',
		'files': [(MOTAL_FILE, 'Палеская моладзь у традыцыйным адзеньні ў Моталі (1930-я гады, фота Аляксея Мінюка)')],
		'summary': 'Дададзены міжваенны этнаграфічны фотаздымак з Моталя (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Rejon janowski (Białoruś)',
		'anchor': '== Ludność ==',
		'files': [(MOTAL_FILE, 'Młodzież poleska w tradycyjnych strojach w Motolu (lata 30. XX wieku, fot. Alaksiej Miniuk)')],
		'summary': 'Dodano międzywojenne zdjęcie etnograficzne z Motola (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Іванівський район (Берестейська область)',
		'anchor': '== Населення ==',
		'files': [(MOTAL_FILE, 'Поліська молодь у традиційному одязі в Мотолі (1930-ті роки, фото Олексія Мінюка)')],
		'summary': 'Додано міжвоєнну етнографічну фотографію з Мотоля (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Ivanava district',
		'anchor': '==Demographics==',
		'files': [(MOTAL_FILE, 'Polesie rural youth in traditional linen shirts photographed by Aliaksiej Miniuk in Motaĺ (1930s, Motaĺ Folk Art Museum)')],
		'summary': 'Added 1930s ethnographic photograph from Motal, Ivanava District (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Ivanavos rajonas',
		'anchor': '== Gyvenvietės ==',
		'position': 'before',
		'files': [(MOTAL_FILE, 'Polesės kaimo jaunimas tradiciniais marškiniais Motalyje (XX a. 4-asis dešimtmetis, fot. Aliaksejus Miniukas)')],
		'summary': 'Pridėta XX a. 4-ojo dešimtmečio Motalio etnografinė nuotrauka (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Моталь',
		'anchor': '== Гісторыя ==',
		'files': [(MOTAL_FILE, 'Моладзь у традыцыйным адзеньні ў Моталі (1930-я гады, фота Аляксея Мінюка)')],
		'summary': 'Дададзены міжваенны фотаздымак Аляксея Мінюка з Моталя (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Motol',
		'anchor': '== Historia ==',
		'files': [(MOTAL_FILE, 'Młodzież wiejska w Motolu na tle malowanego tła (lata 30. XX wieku, fot. Alaksiej Miniuk)')],
		'summary': 'Dodano archiwalne zdjęcie etnograficzne z Motola z lat 30. XX w. (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Мотоль',
		'anchor': '== Культура ==',
		'files': [(MOTAL_FILE, 'Поліська молодь у традиційному вбранні в Мотолі (1930-ті роки, фото Олексія Мінюка)')],
		'summary': 'Додано архівну фотографію Олексія Мінюка з Мотоля (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Motal',
		'anchor': '==History==',
		'files': [(MOTAL_FILE, 'Rural Polesie youth in traditional linen shirts in Motaĺ by local photographer Aliaksiej Miniuk (1930s)')],
		'summary': 'Added 1930s photograph by Aliaksiej Miniuk from Motal (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Motal',
		'anchor': '== Geschichte ==',
		'files': [(MOTAL_FILE, 'Jugendliche in traditioneller polesischer Kleidung in Motal (1930er Jahre, Foto: Aljaksej Minjuk)')],
		'summary': 'Historische ethnografische Aufnahme aus Motal (1930er Jahre) ergänzt (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Мотальскі музэй народнай творчасьці',
		'anchor': '== Фонды ==',
		'files': [(MOTAL_FILE, 'Моладзь у традыцыйным адзеньні (1930-я гады, фота Аляксея Мінюка са збору Мотальскага музэю)')],
		'summary': 'Дададзены фотаздымак Аляксея Мінюка з фондаў Мотальскага музэю (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Strój ludowy na Białorusi',
		'anchor': '== Zróżnicowanie regionalne ==',
		'files': [(MOTAL_FILE, 'Młodzież poleska w tradycyjnych lnianych koszulach w Motolu (lata 30. XX wieku, fot. Alaksiej Miniuk)')],
		'summary': 'Dodano międzywojenne zdjęcie strojów poleskich z Motola (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Білоруський національний стрій',
		'anchor': '== Класифікація білоруського національного строю ==',
		'files': [(MOTAL_FILE, 'Поліська молодь у традиційних сорочках у Мотолі (1930-ті роки, фото Олексія Мінюка)')],
		'summary': 'Додано міжвоєнну фотографію поліського строю з Мотоля (dkmf.by)',
	},

	# --- 2. Polotsk District & Western Dvina / Daugava Railway Bridge (1901-1917, 817x511 px, 13 articles) ---
	{
		'lang': 'be',
		'title': 'Полацкі раён',
		'anchor': '== Гісторыя ==',
		'files': [(POLOTSK_BRIDGE_FILE, 'Чыгуначны мост цераз Заходнюю Дзвіну ў Полацку на паштоўцы пачатку XX стагоддзя (выдавецтва М. М. Ліўшыца)')],
		'summary': 'Дададзена гістарычная паштоўка моста цераз Заходнюю Дзвіну ў Полацку (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Полацкі раён',
		'anchor': '== Гісторыя ==',
		'files': [(POLOTSK_BRIDGE_FILE, 'Чыгуначны мост празь Заходнюю Дзьвіну ў Полацку на паштоўцы пачатку XX стагодзьдзя')],
		'summary': 'Дададзена гістарычная паштоўка моста празь Дзьвіну ў Полацку (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Полоцкий район',
		'anchor': '== История ==',
		'files': [(POLOTSK_BRIDGE_FILE, 'Железнодорожный мост через Западную Двину в Полоцке на открытке начала XX века (издание М. М. Лившица)')],
		'summary': 'Добавлена дореволюционная открытка моста через Западную Двину в Полоцке (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Rejon połocki',
		'anchor': '== Geografia ==',
		'files': [(POLOTSK_BRIDGE_FILE, 'Most kolejowy przez Dźwinę w Połocku na pocztówce z początku XX wieku')],
		'summary': 'Dodano archiwalną pocztówkę mostu przez Dźwinę w Połocku (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Полоцький район',
		'anchor': '== Історія ==',
		'files': [(POLOTSK_BRIDGE_FILE, 'Залізничний міст через Західну Двіну в Полоцьку на листівці початку XX століття')],
		'summary': 'Додано архівну листівку моста через Західну Двіну в Полоцьку (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Rajon Polazk',
		'anchor': '== Geschichte ==',
		'files': [(POLOTSK_BRIDGE_FILE, 'Eisenbahnbrücke über die Düna in Polazk auf einer Postkarte vom Anfang des 20. Jahrhunderts')],
		'summary': 'Historische Postkarte der Dünabrücke in Polazk ergänzt (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Polocko rajonas',
		'anchor': '== Geografija ==',
		'files': [(POLOTSK_BRIDGE_FILE, 'Geležinkelio tiltas per Dauguvą Polocke XX a. pradžios atviruke')],
		'summary': 'Pridėtas XX a. pradžios Polocko tilto per Dauguvą atvirukas (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Дзвіна',
		'anchor': '== На рацэ ==',
		'files': [(POLOTSK_BRIDGE_FILE, 'Чыгуначны мост цераз Заходнюю Дзвіну ў Полацку (паштоўка пачатку XX стагоддзя)')],
		'summary': 'Дададзена гістарычная паштоўка моста цераз Заходнюю Дзвіну ў Полацку (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Дзьвіна',
		'anchor': '== На рацэ ==',
		'files': [(POLOTSK_BRIDGE_FILE, 'Чыгуначны мост празь Заходнюю Дзьвіну ў Полацку (паштоўка пачатку XX стагодзьдзя)')],
		'summary': 'Дададзена гістарычная паштоўка моста празь Дзьвіну ў Полацку (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Dźwina',
		'anchor': '== Historia ==',
		'files': [(POLOTSK_BRIDGE_FILE, 'Most kolejowy przez Dźwinę w Połocku na przedrewolucyjnej pocztówce')],
		'summary': 'Dodano historyczną pocztówkę mostu przez Dźwinę w Połocku (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Західна Двіна',
		'anchor': '== Історія ==',
		'files': [(POLOTSK_BRIDGE_FILE, 'Залізничний міст через Західну Двіну в Полоцьку (листівка початку XX століття)')],
		'summary': 'Додано історичну листівку моста через Західну Двіну в Полоцьку (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Dauguva',
		'anchor': '== Šaltiniai ==',
		'position': 'before',
		'files': [(POLOTSK_BRIDGE_FILE, 'Geležinkelio tiltas per Dauguvą Polocke (XX a. pradžios atvirukas)')],
		'summary': 'Pridėtas istorinis Polocko tilto per Dauguvą atvirukas (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Polockas',
		'anchor': '== Istorija ==',
		'files': [(POLOTSK_BRIDGE_FILE, 'Geležinkelio tiltas per Dauguvą Polocke XX a. pradžios atviruke')],
		'summary': 'Pridėtas XX a. pradžios Polocko tilto atvirukas (dkmf.by)',
	},

	# --- 3. Belarusian Folk Cymbaly Ensemble (1930 Ivianiec wedding, 848x544 px, 3 articles) ---
	{
		'lang': 'be-tarask',
		'title': 'Цымбалы',
		'anchor': '== Глядзіце таксама ==',
		'position': 'before',
		'files': [(CYMBALY_FILE, 'Вясковае вясельле ў Івянцы з традыцыйнымі музыкамі з цымбаламі, гармонікам і скрыпкай (1930 год)')],
		'summary': 'Дададзены этнаграфічны фотаздымак вясельля з цымбаламі ў Івянцы 1930 году (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Цимбали (концертні)',
		'anchor': '== Світлини ==',
		'position': 'before',
		'files': [(CYMBALY_FILE, 'Сільське весілля в Івенці з народними музиками — цимбалами, гармонікою та скрипкою (1930 рік)')],
		'summary': 'Додано етнографічну фотографію народних музик із цимбалами 1930 року (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Cimbolai',
		'anchor': '== Istorija ==',
		'files': [(CYMBALY_FILE, 'Kaimo vestuvės Ivenčiuje su liaudies muzikantais (cimbolai, armonika ir smuikas, 1930 m.)')],
		'summary': 'Pridėta 1930 m. etnografinė nuotrauka su cimbolininkais Ivenčiuje (dkmf.by)',
	},

	# --- 4. Flax Distaff & Hand Spindle (1920-1939 Ivianiec, 560x848 px, 4 articles) ---
	{
		'lang': 'be',
		'title': 'Кудзеля',
		'anchor': '== У культуры ==',
		'files': [(SPINNING_FILE, 'Дзяўчынка за пралкай з кудзеляй і верацяном у Івянцы (1920—1939 гады, Івянецкі музей традыцыйнай культуры)')],
		'summary': 'Дададзены этнаграфічны фотаздымак прадзення кудзелі ў Івянцы 1920—1939 гадоў (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Кудель',
		'anchor': '== Применение ==',
		'files': [(SPINNING_FILE, 'Девочка за прялкой с куделью и веретеном в Ивенце (1920—1939 годы, Ивенецкий музей традиционной культуры)')],
		'summary': 'Добавлена этнографическая фотография прядения кудели в Ивенце 1920-1939 годов (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Kądziel',
		'anchor': '== Przypisy ==',
		'position': 'before',
		'files': [(SPINNING_FILE, 'Dziewczynka przędąca kądziel na przęślicy z wrzecionem w Iwieńcu (1920–1939)')],
		'summary': 'Dodano archiwalne zdjęcie etnograficzne przędzenia kądzieli w Iwieńcu (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Wrzeciono (przędzalnictwo)',
		'anchor': '== Zobacz też ==',
		'position': 'before',
		'files': [(SPINNING_FILE, 'Dziewczynka przędąca len wrzecionem przy przęślicy w Iwieńcu (1920–1939)')],
		'summary': 'Dodano archiwalne zdjęcie etnograficzne przędzenia wrzecionem w Iwieńcu (dkmf.by)',
	},
]


def _format_thumb(lang: str, filename: str, caption: str) -> str:
	'''Format a localized thumbnail wikilink using universal `|thumb|` syntax.'''
	ns = {
		'be': 'Файл',
		'be-tarask': 'Файл',
		'ru': 'Файл',
		'uk': 'Файл',
		'pl': 'Plik',
		'de': 'Datei',
		'lt': 'Vaizdas',
		'en': 'File',
	}[lang]
	return f'[[{ns}:{filename}|thumb|{caption}]]'


def _verify_commons_resolutions(commons_site: Any, filenames: list[str]) -> dict[str, tuple[int, int]]:
	'''Verify every target file exists on Commons and has max(w, h) >= MIN_LONG_EDGE_PX.'''
	unique = sorted(set(filenames))
	dims: dict[str, tuple[int, int]] = {}
	for i in range(0, len(unique), 25):
		chunk = [f'File:{fn}' for fn in unique[i:i + 25]]
		res = commons_site.simple_request(
			action='query',
			titles='|'.join(chunk),
			prop='imageinfo',
			iiprop='size',
		).submit()
		for p in res['query']['pages'].values():
			title = p.get('title', '').removeprefix('File:')
			if 'missing' in p or not p.get('imageinfo'):
				raise RuntimeError(f'Commons file missing: File:{title}')
			ii = p['imageinfo'][0]
			w, h = int(ii['width']), int(ii['height'])
			if max(w, h) < MIN_LONG_EDGE_PX:
				raise RuntimeError(f'Refusing low-resolution embed: File:{title} ({w}x{h} < {MIN_LONG_EDGE_PX}px)')
			dims[title] = (w, h)
	return dims


def main() -> None:
	'''Dry-run resolution & anchor checks or execute live Wikipedia Wave 18 edits.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	all_files = [fn for edit in EDITS for fn, _ in edit['files']]
	dims = _verify_commons_resolutions(commons_site, all_files)
	print(f'Verified {len(dims)} unique Commons files (all >= {MIN_LONG_EDGE_PX}px long edge).', flush=True)

	receipts_path = Path('wikipedia_wave18_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists() and not dry_run:
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_keys = {(r['lang'], r['title']) for r in receipts}

	sites: dict[str, Any] = {}
	total = len(EDITS)
	for pos, edit in enumerate(EDITS, start=1):
		lang = edit['lang']
		title = edit['title']
		anchor = edit['anchor']
		position = edit.get('position', 'after')
		if not dry_run and (lang, title) in done_keys:
			print(f'[{pos}/{total}] Already done: {lang}:{title}', flush=True)
			continue

		if lang not in sites:
			s = pywikibot.Site(lang, 'wikipedia')
			if not dry_run:
				s.login()
			sites[lang] = s
		site = sites[lang]
		page = pywikibot.Page(site, title)
		if not page.exists():
			raise RuntimeError(f'Missing page: {lang}:{title}')
		text = page.text
		if anchor not in text:
			raise RuntimeError(f'Anchor not found on {lang}:{title}: {anchor!r}')

		to_add = [
			(fn, cap)
			for fn, cap in edit['files']
			if fn not in text and fn.replace(' ', '_') not in text
		]
		if dry_run:
			res_str = ', '.join(f'{dims[fn][0]}x{dims[fn][1]}' for fn, _ in edit['files'])
			print(f'[{pos}/{total}] DRY-RUN OK: {lang}:{title} | {res_str} | pos={position} | add={len(to_add)}', flush=True)
			continue

		if not to_add:
			print(f'[{pos}/{total}] ALREADY PRESENT: {lang}:{title}', flush=True)
			receipts.append({'lang': lang, 'title': title, 'status': 'already_present', 'files': [fn for fn, _ in edit['files']]})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			continue

		block = '\n'.join(_format_thumb(lang, fn, cap) for fn, cap in to_add)
		if position == 'before':
			page.text = text.replace(anchor, f'{block}\n\n{anchor}', 1)
		else:
			page.text = text.replace(anchor, f'{anchor}\n{block}', 1)
		page.save(summary=edit['summary'], minor=False)
		receipts.append({'lang': lang, 'title': title, 'status': 'updated', 'files': [fn for fn, _ in to_add]})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{pos}/{total}] UPDATED: {lang}:{title}', flush=True)
		time.sleep(0.5)

	mode = 'DRY-RUN' if dry_run else 'LIVE'
	print(f'WIKIPEDIA WAVE 18 {mode} COMPLETE: {total}/{total}', flush=True)


if __name__ == '__main__':
	main()
