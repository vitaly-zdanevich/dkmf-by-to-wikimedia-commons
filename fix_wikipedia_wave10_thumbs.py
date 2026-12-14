'''Fix broken |mini| syntax across Wave 10 Wikipedia edits, prune low-resolution (<600px) embeds, and re-embed high-resolution be: articles undone due to |mini|.

Actions:
1. For all 42 live non-German Wikipedia articles containing `|mini|` from Wave 10:
   - If the embedded Commons image has `max(width, height) >= 600` px: replace `|mini|` with `|thumb|`.
   - If the embedded Commons image has `max(width, height) < 600` px: remove the low-resolution embed line.
2. For the 6 `be:` articles undone specifically because of broken `|mini|` whose files have `max(width, height) >= 600` px
   (`Віцебск`, `Глыбокае`, `Гродна`, `Друя`, `Орша`, `Полацк`): re-embed ONLY the >=600px images with valid `|thumb|`.
3. Do NOT re-embed low-resolution reverts (`be:Магілёў` 448px, `be:Якуб Колас` 257px, `en:Yudel Pen` 398px).

Supports `--dry-run` and saves receipts to `wikipedia_wave10_fix_receipts.json`.
'''

import json
import os
from pathlib import Path
import re
import sys
import time
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR


MIN_LONG_EDGE_PX = 600

REPORT_PATH = Path('/home/vitaly/.gemini/antigravity-cli/brain/9e4aedfc-8bb8-4680-a06c-5afc58932c94/scratch/wiki_reverts_report.json')

# High-resolution (>=600px) be: articles undone solely due to broken |mini| syntax
REEMBED_BE: list[dict[str, Any]] = [
	{
		'lang': 'be',
		'title': 'Глыбокае',
		'anchor': '== Гісторыя ==',
		'files': [
			('Hlybokaye Trading Row and House of Podnos 2K historical postcard (1918) - Hlybokaye Museum.jpg', 'Гандлёвы рад і Дом Падноса ў Глыбокім (паштоўка 1918 г., Глыбоцкі гісторыка-этнаграфічны музей)'),
		],
	},
	{
		'lang': 'be',
		'title': 'Полацк',
		'anchor': '== Гісторыя ==',
		'files': [
			('Polotsk wide riverfront panorama postcard Polozk (1917) - Polotsk Museum-Reserve.jpg', 'Панарама Полацка і Сафійскага сабора з Заходняй Дзвіны (паштоўка 1917 г., Полацкі музей-запаведнік)'),
			('Polotsk Teachers Seminary historical postcard (1915) - Polotsk Museum-Reserve.jpg', 'Полацкая настаўніцкая семінарыя на паштоўцы 1915 г.'),
		],
	},
	{
		'lang': 'be',
		'title': 'Віцебск',
		'anchor': '== Гісторыя ==',
		'files': [
			('Vitebsk Zamkovaya Street tramway colorized high-res postcard (1918) - Hrodna Museum of History of Religion.jpg', 'Замкавая вуліца і трамвай у Віцебску на каляровай паштоўцы 1918 г.'),
			('Vitebsk Vitsba Bridge and cathedrals high-res postcard (1909) - Hrodna Museum of History of Religion.jpg', 'Віцьбенскі мост і храмы Віцебска (паштоўка 1909 г.)'),
		],
	},
	{
		'lang': 'be',
		'title': 'Гродна',
		'anchor': '== Гісторыя ==',
		'files': [
			('J. L. Szereszewski Tobacco Factory in Hrodna Rozkosz cigarette label (1910) - Hrodna Museum.jpg', 'Этыкетка гродзенскай тытунёвай фабрыкі І. Л. Шарашэўскага «Роскошъ / Rozkosz» (1910, Гродзенскі гісторыка-археалагічны музей)'),
		],
	},
	{
		'lang': 'be',
		'title': 'Друя',
		'anchor': '== Гісторыя ==',
		'files': [
			('Druya ruins of former Dominican Church pre-1910 postcard (1909) - Hrodna Museum of History of Religion.jpg', 'Руіны былога дамініканскага касцёла ў Друі (паштоўка 1909 г.)'),
			('Druya former Dominican Church baroque facade postcard (1909) - Hrodna Museum of History of Religion.jpg', 'Фасад дамініканскага касцёла ў Друі (паштоўка 1909 г.)'),
		],
	},
	{
		'lang': 'be',
		'title': 'Орша',
		'anchor': '== Гісторыя ==',
		'files': [
			('Orsha Moscow-Brest Railway Station pre-1917 postcard - Orsha Museum.jpg', 'Чыгуначны вакзал Маскоўска-Брэсцкай чыгункі ў Оршы (паштоўка пач. XX ст., Аршанскі музей)'),
			('Orsha Petersburgskaya Street and Fire Tower pre-1910 postcard - Orsha Museum.jpg', 'Пецярбургская вуліца і пажарная каланча ў Оршы (паштоўка 1910 г.)'),
		],
	},
]


def _long_edge(dims: dict[str, dict[str, Any]], fname: str) -> int:
	'''Return max(width, height) in pixels for a Commons filename.'''
	info = dims.get(fname) or dims.get(fname.replace('_', ' ')) or {}
	return max(info.get('width') or 0, info.get('height') or 0)


def main() -> None:
	'''Dry-run or apply Wave 10 thumbnail and resolution fixes across Wikipedia.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	report = json.loads(REPORT_PATH.read_text(encoding='utf-8'))
	dims: dict[str, dict[str, Any]] = report['file_dims']
	broken_mini: list[dict[str, Any]] = report['broken_mini']

	receipts_path = Path('wikipedia_wave10_fix_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists() and not dry_run:
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_keys = {(r['op'], r['lang'], r['title']) for r in receipts}

	sites: dict[str, Any] = {}

	def get_site(lang: str) -> Any:
		if lang not in sites:
			s = pywikibot.Site(lang, 'wikipedia')
			if not dry_run:
				s.login()
			sites[lang] = s
		return sites[lang]

	# Part 1: Repair all 42 live pages with |mini|
	for idx, entry in enumerate(broken_mini, start=1):
		lang = entry['lang']
		title = entry['title']
		if not dry_run and ('fix_mini', lang, title) in done_keys:
			print(f'[FIX {idx}/{len(broken_mini)}] Already done: {lang}:{title}', flush=True)
			continue

		site = get_site(lang)
		page = pywikibot.Page(site, title)
		text = page.text
		lines = text.splitlines()
		new_lines: list[str] = []
		fixed: list[str] = []
		removed: list[str] = []

		for ln in lines:
			m = re.match(r'^(\[\[[^:]+:([^|\]]+))\|mini\|(.+\]\])$', ln.strip())
			if m:
				fname = m.group(2).strip()
				le = _long_edge(dims, fname)
				if le >= MIN_LONG_EDGE_PX:
					new_lines.append(f'{m.group(1)}|thumb|{m.group(3)}')
					fixed.append(f'{fname} ({le}px)')
				else:
					removed.append(f'{fname} ({le}px)')
					continue
			else:
				new_lines.append(ln)

		new_text = '\n'.join(new_lines)
		if text.endswith('\n'):
			new_text += '\n'

		if new_text == text:
			print(f'[FIX {idx}/{len(broken_mini)}] NO-OP: {lang}:{title}', flush=True)
			continue

		if dry_run:
			print(f'[FIX {idx}/{len(broken_mini)}] DRY-RUN {lang}:{title} | fixed={len(fixed)} removed_lowres={len(removed)} | {fixed} {removed}', flush=True)
			continue

		if fixed and removed:
			summary = 'Fix broken |mini| thumbnail markup (-> |thumb|) and remove low-resolution image (<600px)'
		elif fixed:
			summary = 'Fix broken |mini| thumbnail markup (-> |thumb|) so thumbnail and caption render properly'
		else:
			summary = 'Remove low-resolution image (<600px) with broken |mini| markup'

		page.text = new_text
		page.save(summary=summary, minor=False)
		receipts.append({
			'op': 'fix_mini',
			'lang': lang,
			'title': title,
			'fixed': fixed,
			'removed_lowres': removed,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[FIX {idx}/{len(broken_mini)}] SAVED {lang}:{title} (fixed={len(fixed)}, removed={len(removed)})', flush=True)
		time.sleep(0.5)

	# Part 2: Re-embed high-resolution (>=600px) be: articles undone solely for broken |mini|
	for idx, entry in enumerate(REEMBED_BE, start=1):
		lang = entry['lang']
		title = entry['title']
		anchor = entry['anchor']
		if not dry_run and ('reembed', lang, title) in done_keys:
			print(f'[REEMBED {idx}/{len(REEMBED_BE)}] Already done: {lang}:{title}', flush=True)
			continue

		for fname, _ in entry['files']:
			le = _long_edge(dims, fname)
			if le < MIN_LONG_EDGE_PX:
				raise RuntimeError(f'Refusing to re-embed low-res file {fname} ({le}px < {MIN_LONG_EDGE_PX}px)')

		site = get_site(lang)
		page = pywikibot.Page(site, title)
		text = page.text
		if anchor not in text:
			raise RuntimeError(f'Anchor {anchor!r} not found on {lang}:{title}')

		to_add = [
			(fn, cap)
			for fn, cap in entry['files']
			if fn not in text and fn.replace(' ', '_') not in text
		]
		if not to_add:
			print(f'[REEMBED {idx}/{len(REEMBED_BE)}] ALREADY PRESENT: {lang}:{title}', flush=True)
			continue

		if dry_run:
			print(f'[REEMBED {idx}/{len(REEMBED_BE)}] DRY-RUN {lang}:{title} | add={len(to_add)}', flush=True)
			continue

		block = '\n'.join(f'[[Файл:{fn}|thumb|{cap}]]' for fn, cap in to_add)
		page.text = text.replace(anchor, f'{anchor}\n{block}', 1)
		page.save(
			summary='Выпраўлены фармат мініяцюры (thumb замест памылковага mini), вернута выява высокай раздзяляльнасці (dkmf.by)',
			minor=False,
		)
		receipts.append({
			'op': 'reembed',
			'lang': lang,
			'title': title,
			'added': [fn for fn, _ in to_add],
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[REEMBED {idx}/{len(REEMBED_BE)}] SAVED {lang}:{title} ({len(to_add)} files)', flush=True)
		time.sleep(0.5)

	mode = 'DRY-RUN' if dry_run else 'LIVE'
	print(f'WAVE 10 THUMBNAIL FIX {mode} COMPLETE!', flush=True)


if __name__ == '__main__':
	main()
