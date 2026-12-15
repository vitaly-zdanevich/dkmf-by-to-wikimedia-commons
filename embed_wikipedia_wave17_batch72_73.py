'''Embed high-resolution (>=800px) Batches 72-73 Commons photographs across 8 Wikipedia languages (Wave 17).

Strict quality gates enforced in code:
1. Every embedded file is verified live on Commons to exist AND have `max(width, height) >= 800` px.
2. Every embed uses universal `|thumb|` markup (never Latin `|mini|` on Cyrillic wikis).
3. Targets 31 low-image-count articles across `be`, `be-tarask`, `ru`, `pl`, `uk`, `en`, `de`, and `lt`,
   illustrating Lubań & Lubań District (7 Nov 1928 Market Square rally, 2396x1694), Oltu & Olti Okrug /
   Caucasus Campaign / Russian Red Cross Society (1916 truck & field hospital camp in Oltu, 960x588),
   217th Kovrov Infantry Regiment & 55th Infantry Division (1916 Easter forest dinner, 1024x768), and
   early Soviet Budenovka uniform (1923 Commissar Naumov of 13th Separate Border Battalion, 1141x1692).

Supports `--dry-run` (checks live Commons dimensions + page anchors) and incremental receipts in
`wikipedia_wave17_receipts.json`.
'''

import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR


MIN_LONG_EDGE_PX = 800

LUBAN_FILE = 'Mass public rally on Market Square in Luban on 11th anniversary of October Revolution (7 November 1928) - Luban Museum.jpg'
OLTU_FILE = 'Imperial Russian Army truck and Red Cross tent hospital camp in Oltu (1916) - Gomel Palace Museum.jpg'
KOVROV_217_FILE = 'Officers of the 217th Kovrov Infantry Regiment celebrating Easter in forest (1916) - Viliejka Museum.jpg'
BUDENOVKA_FILE = 'Commissar Ilya Kuzmich Naumov in budenovka and greatcoat of 13th Separate Border Battalion (1923) - Dziarzynsk Museum.jpg'


EDITS: list[dict[str, Any]] = [
	# --- 1. Lubań & Lubań District (7 Nov 1928 Market Square Rally, 2396x1694 px, 12 articles) ---
	{
		'lang': 'be',
		'title': 'Любань',
		'anchor': '== Гісторыя ==',
		'files': [(LUBAN_FILE, 'Мітынг на рыначнай плошчы ў Любані 7 лістапада 1928 года (Любанскі музей народнай славы)')],
		'summary': 'Дададзены гістарычны фотаздымак рыначнай плошчы ў Любані 1928 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Любань',
		'anchor': '== Гісторыя ==',
		'files': [(LUBAN_FILE, 'Мітынг на рыначнай плошчы ў Любані 7 лістапада 1928 году (Любанскі музэй народнай славы)')],
		'summary': 'Дададзены гістарычны фотаздымак рыначнай плошчы ў Любані 1928 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Любань (город, Беларусь)',
		'anchor': '== История ==',
		'files': [(LUBAN_FILE, 'Митинг на рыночной площади в Любани 7 ноября 1928 года (Любанский музей народной славы)')],
		'summary': 'Добавлена историческая фотография рыночной площади в Любани 1928 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Lubań (rejon lubański)',
		'anchor': '== Historia ==',
		'files': [(LUBAN_FILE, 'Wiec na placu rynkowym w Lubaniu 7 listopada 1928 roku (Muzeum Chwały Ludowej w Lubaniu)')],
		'summary': 'Dodano archiwalne zdjęcie placu rynkowego w Lubaniu z 1928 r. (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Любань (Білорусь)',
		'anchor': '== Див. також ==',
		'position': 'before',
		'files': [(LUBAN_FILE, 'Мітинг на ринковій площі в Любані 7 листопада 1928 року')],
		'summary': 'Додано історичну фотографію ринкової площі в Любані 1928 року (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Lyuban, Belarus',
		'anchor': '==History==',
		'files': [(LUBAN_FILE, 'Public rally on Market Square in Lubań flanked by wooden town shopfronts (7 November 1928, Lubań Museum)')],
		'summary': 'Added 1928 historical photograph of Market Square in Lyuban (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Liubanė',
		'anchor': '== Istorija ==',
		'files': [(LUBAN_FILE, 'Mitingas Liubanės turgaus aikštėje (1928 m. lapkričio 7 d.)')],
		'summary': 'Pridėta 1928 m. Liubanės turgaus aikštės nuotrauka (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Любанскі раён',
		'anchor': '== Гісторыя ==',
		'files': [(LUBAN_FILE, 'Мітынг на рыначнай плошчы ў Любані 7 лістапада 1928 года')],
		'summary': 'Дададзены гістарычны фотаздымак Любані 1928 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Любанскі раён',
		'anchor': '== Гаспадарчая дзейнасьць ==',
		'position': 'before',
		'files': [(LUBAN_FILE, 'Мітынг на рыначнай плошчы ў Любані 7 лістапада 1928 году')],
		'summary': 'Дададзены гістарычны фотаздымак Любані 1928 году (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Rejon lubański',
		'anchor': '== Gospodarka i infrastruktura ==',
		'position': 'before',
		'files': [(LUBAN_FILE, 'Wiec na placu rynkowym w Lubaniu (7 listopada 1928)')],
		'summary': 'Dodano archiwalne zdjęcie z rejonu lubańskiego z 1928 r. (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Любанський район',
		'anchor': '== Адміністративний поділ ==',
		'position': 'before',
		'files': [(LUBAN_FILE, 'Мітинг на ринковій площі в Любані (7 листопада 1928 року)')],
		'summary': 'Додано історичну фотографію Любанського району 1928 року (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Liubanės rajonas',
		'anchor': '== Gyvenvietės ==',
		'position': 'before',
		'files': [(LUBAN_FILE, 'Mitingas Liubanės turgaus aikštėje 1928 m. lapkričio 7 d.')],
		'summary': 'Pridėta 1928 m. Liubanės rajono istorinė nuotrauka (dkmf.by)',
	},

	# --- 2. Oltu, Olti Okrug, Caucasus Campaign & Russian Red Cross Society (1916, 960x588 px, 11 articles) ---
	{
		'lang': 'ru',
		'title': 'Олту',
		'anchor': '== История ==',
		'files': [(OLTU_FILE, 'Палаточный лагерь Российского Красного Креста и военный грузовик в Ольтах (1916 год, Гомельский дворцово-парковый ансамбль)')],
		'summary': 'Добавлена историческая фотография полевого лагеря Красного Креста в Ольтах 1916 года (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Oltu',
		'anchor': '==History==',
		'files': [(OLTU_FILE, 'Imperial Russian Army supply truck and Russian Red Cross tent hospital camp in Oltu during World War I (1916)')],
		'summary': 'Added 1916 WWI historical photograph of Oltu field hospital camp (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Oltu',
		'anchor': '== Geschichte ==',
		'files': [(OLTU_FILE, 'Lastwagen der Kaiserlich Russischen Armee und Feldlazarett des Russischen Roten Kreuzes in Oltu (1916)')],
		'summary': 'Historische Aufnahme aus Oltu von 1916 ergänzt (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Ольтинский округ',
		'anchor': '== История ==',
		'files': [(OLTU_FILE, 'Полевой лагерь Красного Креста и армейский автомобиль в Ольтах (1916 год)')],
		'summary': 'Добавлена фотография 1916 года из Ольтинского округа (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Olti okrug',
		'anchor': '== History ==',
		'files': [(OLTU_FILE, 'Imperial Russian Army truck and Red Cross tent hospital camp in Oltu, Olti Okrug (1916)')],
		'summary': 'Added 1916 historical photograph from Olti Okrug (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Kampania kaukaska',
		'anchor': '== Historia ==',
		'files': [(OLTU_FILE, 'Samochód ciężarowy armii rosyjskiej i polowy szpital namiotowy Czerwonego Krzyża w Ołtach na froncie kaukaskim (1916)')],
		'summary': 'Dodano archiwalne zdjęcie z kampanii kaukaskiej z 1916 r. (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Кавказький театр воєнних дій Першої світової війни',
		'anchor': '== Операції ==',
		'files': [(OLTU_FILE, 'Військова вантажівка та наметовий шпиталь Червоного Хреста в Ольтах на Кавказькому фронті (1916 рік)')],
		'summary': 'Додано архівну фотографію Кавказького фронту 1916 року (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Rosyjski Czerwony Krzyż',
		'anchor': '== Historia ==',
		'files': [(OLTU_FILE, 'Polowy szpital namiotowy Rosyjskiego Czerwonego Krzyża w Ołtach na froncie kaukaskim (1916)')],
		'summary': 'Dodano historyczne zdjęcie szpitala polowego Rosyjskiego Czerwonego Krzyża z 1916 r. (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Російський Червоний Хрест',
		'anchor': '== Історія ==',
		'files': [(OLTU_FILE, 'Наметовий шпиталь Російського Червоного Хреста в Ольтах на Кавказькому фронті (1916 рік)')],
		'summary': 'Додано історичну фотографію польового шпиталю 1916 року (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Russian Red Cross Society',
		'anchor': '== Controversies ==',
		'position': 'before',
		'files': [(OLTU_FILE, 'Russian Red Cross tent hospital camp and Imperial Russian Army truck in Oltu on the Caucasus Front (1916)')],
		'summary': 'Added 1916 historical photograph of a Russian Red Cross field hospital camp (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Russisches Rotes Kreuz',
		'anchor': '== Geschichte ==',
		'files': [(OLTU_FILE, 'Feldlazarett des Russischen Roten Kreuzes in Oltu an der Kaukasusfront (1916)')],
		'summary': 'Historische Aufnahme eines Feldlazaretts des Russischen Roten Kreuzes von 1916 ergänzt (dkmf.by)',
	},

	# --- 3. 217th Kovrov Infantry Regiment & 55th Infantry Division (1916, 1024x768 px, 5 articles) ---
	{
		'lang': 'ru',
		'title': 'Ковровский 217-й пехотный полк',
		'anchor': '== Участие в боевых действиях ==',
		'files': [(KOVROV_217_FILE, 'Офицеры 217-го пехотного Ковровского полка празднуют Пасху на фронте (1916 год, Вилейский краеведческий музей)')],
		'summary': 'Добавлена фронтовая фотография офицеров 217-го пехотного Ковровского полка 1916 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': '217 Pułk Piechoty (Imperium Rosyjskie)',
		'anchor': '== Charakterystyka ==',
		'files': [(KOVROV_217_FILE, 'Oficerowie 217 Kowrowskiego Pułku Piechoty podczas Wielkanocy na froncie (1916)')],
		'summary': 'Dodano frontowe zdjęcie oficerów 217 pułku piechoty z 1916 r. (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': '55-я пехотная дивизия (Российская империя)',
		'anchor': '== Первая мировая война ==',
		'files': [(KOVROV_217_FILE, 'Офицеры 217-го пехотного Ковровского полка 55-й пехотной дивизии на праздновании Пасхи (1916 год)')],
		'summary': 'Добавлена фотография офицеров 217-го полка 55-й пехотной дивизии 1916 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': '55 Dywizja Piechoty (Imperium Rosyjskie)',
		'anchor': '== Struktura organizacyjna ==',
		'files': [(KOVROV_217_FILE, 'Oficerowie 217 Kowrowskiego Pułku Piechoty 55 Dywizji Piechoty na froncie (1916)')],
		'summary': 'Dodano frontowe zdjęcie oficerów 217 pułku 55 Dywizji Piechoty z 1916 r. (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': '55th Infantry Division (Russian Empire)',
		'anchor': '==Organization==',
		'files': [(KOVROV_217_FILE, 'Officers of the 217th Kovrov Infantry Regiment (55th Infantry Division) celebrating Easter in a forest camp on the Eastern Front (1916)')],
		'summary': 'Added 1916 Eastern Front photograph of officers of the 217th Kovrov Infantry Regiment (dkmf.by)',
	},

	# --- 4. Budenovka Uniform Portrait (1923, 1141x1692 px, 3 articles) ---
	{
		'lang': 'en',
		'title': 'Budenovka',
		'anchor': '==History==',
		'files': [(BUDENOVKA_FILE, 'Commissar Ilya Kuzmich Naumov of the 13th Separate Border Battalion wearing a pointed budenovka and greatcoat with razgovory (1923, Dziaržynsk Museum)')],
		'summary': 'Added 1923 studio photograph showing budenovka headgear and greatcoat insignia (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Budionnówka',
		'anchor': '== Pochodzenie ==',
		'files': [(BUDENOVKA_FILE, 'Komisarz 13 Samodzielnego Batalionu Granicznego Ilja Naumow w budionnówce i szynelu z rozmowami (1923)')],
		'summary': 'Dodano archiwalne zdjęcie z 1923 r. ukazujące budionnówkę i umundurowanie (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Budjonowka',
		'anchor': '== Geschichte ==',
		'files': [(BUDENOVKA_FILE, 'Kommissar Ilja Naumow vom 13. Selbstständigen Grenzbataillon mit Budjonowka und Mantel (1923)')],
		'summary': 'Historische Aufnahme einer Budjonowka von 1923 ergänzt (dkmf.by)',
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
	'''Dry-run resolution & anchor checks or execute live Wikipedia Wave 17 edits.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	all_files = [fn for edit in EDITS for fn, _ in edit['files']]
	dims = _verify_commons_resolutions(commons_site, all_files)
	print(f'Verified {len(dims)} unique Commons files (all >= {MIN_LONG_EDGE_PX}px long edge).', flush=True)

	receipts_path = Path('wikipedia_wave17_receipts.json')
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
	print(f'WIKIPEDIA WAVE 17 {mode} COMPLETE: {total}/{total}', flush=True)


if __name__ == '__main__':
	main()
