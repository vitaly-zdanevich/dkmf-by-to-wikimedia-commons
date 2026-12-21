'''Embed high-resolution (>=800px) Batch 82 official state documents into strictly direct-subject Wikipedia articles (Wave 22).

Strict quality gates enforced in code:
1. Every embedded file is verified live on Commons to exist AND have `max(width, height) >= 800` px.
2. Every embed uses universal `|thumb|` markup.
3. Strictly direct-subject matching into 0-1 image articles only:
   - `BSSR Ministry of Education Excellence in Public Education badge certificate of M. M. Liavonovic (1957) - Liuban Museum.jpg` (2285x842 px):
     embedded in the History section of the Ministry of Education of Belarus (`be-tarask`, `ru`; both had 0 images).
   - `USSR Order Book A No. 414224 recording three Orders of the Red Star of N. P. Kapustin (1946) - Liuban Museum.jpg` (1024x739 px):
     embedded in Order of the Red Star articles (`be`, `uk`, `pl`; 0-1 existing images).
   - `USSR Order Book Zh No. 457874 for Order of the Red Banner of Labour No. 636831 of M. M. Liavonovic (20 Jul 1971) - Liuban Museum.jpg` (800x574 px):
     embedded in Order of the Red Banner of Labour articles (`be`, `be-tarask`, `uk`, `pl`; 0-1 existing images).
4. Skips `lt.wikipedia.org`, over-illustrated articles, and post-2002 `be:Выдатнік адукацыі`.

Supports `--dry-run` and saves incremental receipts to `wikipedia_wave22_receipts.json`.
'''

import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR


MIN_LONG_EDGE_PX = 800

BSSR_EDU_1957 = 'BSSR Ministry of Education Excellence in Public Education badge certificate of M. M. Liavonovic (1957) - Liuban Museum.jpg'
RED_STAR_1946 = 'USSR Order Book A No. 414224 recording three Orders of the Red Star of N. P. Kapustin (1946) - Liuban Museum.jpg'
LABOUR_BANNER_1971 = 'USSR Order Book Zh No. 457874 for Order of the Red Banner of Labour No. 636831 of M. M. Liavonovic (20 Jul 1971) - Liuban Museum.jpg'


EDITS: list[dict[str, Any]] = [
	# --- 1. BSSR Ministry of Education 1957 Excellence Badge Certificate (2285x842 px) ---
	{
		'lang': 'be-tarask',
		'title': 'Міністэрства адукацыі Рэспублікі Беларусь',
		'anchor': '== Мінуўшчына ==',
		'files': [(BSSR_EDU_1957, 'Пасьведчаньне Міністэрства асьветы БССР аб узнагароджаньні нагрудным знакам «Выдатнік народнай асьветы» (1957)')],
		'summary': 'Дададзенае гістарычнае пасьведчаньне Міністэрства асьветы БССР 1957 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Министерство образования Беларуси',
		'anchor': '== История ==',
		'files': [(BSSR_EDU_1957, 'Удостоверение Министерства просвещения БССР к нагрудному знаку «Отличник народного просвещения» («Выдатнік народнай асветы», 1957)')],
		'summary': 'Добавлено историческое удостоверение Министерства просвещения БССР 1957 года (dkmf.by)',
	},
	# --- 2. Order of the Red Star 1946 Order Book (1024x739 px) ---
	{
		'lang': 'be',
		'title': 'Ордэн Чырвонай Зоркі',
		'anchor': '== Спасылкі ==',
		'position': 'before',
		'files': [(RED_STAR_1946, 'Ордэнская кніжка СССР 1946 года з запісам пра ўзнагароджанне трыма ордэнамі Чырвонай Зоркі (Любанскі музей народнай славы)')],
		'summary': 'Дададзена ордэнская кніжка 1946 года з запісамі пра ордэны Чырвонай Зоркі (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Орден Червоної Зірки',
		'anchor': '== Історія нагороди ==',
		'files': [(RED_STAR_1946, 'Орденська книжка СРСР 1946 року із записом про нагородження трьома орденами Червоної Зірки')],
		'summary': 'Додано орденську книжку 1946 року із записами про ордени Червоної Зірки (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Order Czerwonej Gwiazdy',
		'anchor': '== Zasady nadawania ==',
		'files': [(RED_STAR_1946, 'Radziecka książeczka orderowa z 1946 roku potwierdzająca trzykrotne nadanie Orderu Czerwonej Gwiazdy')],
		'summary': 'Dodano historyczną książeczkę orderową z 1946 roku z wpisami Orderu Czerwonej Gwiazdy (dkmf.by)',
	},
	# --- 3. Order of the Red Banner of Labour 1971 Order Book (800x574 px) ---
	{
		'lang': 'be',
		'title': 'Ордэн Працоўнага Чырвонага Сцяга',
		'anchor': '== Спасылкі ==',
		'position': 'before',
		'files': [(LABOUR_BANNER_1971, 'Ордэнская кніжка СССР 1971 года да ордэна Працоўнага Чырвонага Сцяга (Любанскі музей народнай славы)')],
		'summary': 'Дададзена ордэнская кніжка 1971 года да ордэна Працоўнага Чырвонага Сцяга (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Ордэн Працоўнага Чырвонага Сьцяга СССР',
		'anchor': '== Глядзіце таксама ==',
		'position': 'before',
		'files': [(LABOUR_BANNER_1971, 'Ордэнская кніжка СССР 1971 году да ордэна Працоўнага Чырвонага Сьцяга (Любанскі музэй народнай славы)')],
		'summary': 'Дададзеная ордэнская кніжка 1971 году да ордэна Працоўнага Чырвонага Сьцяга (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Орден Трудового Червоного Прапора',
		'anchor': '== Галерея ==',
		'position': 'before',
		'files': [(LABOUR_BANNER_1971, 'Орденська книжка СРСР 1971 року до ордена Трудового Червоного Прапора')],
		'summary': 'Додано орденську книжку 1971 року до ордена Трудового Червоного Прапора (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Order Czerwonego Sztandaru Pracy',
		'anchor': '== Statut orderu ==',
		'files': [(LABOUR_BANNER_1971, 'Radziecka książeczka orderowa z 1971 roku do Orderu Czerwonego Sztandaru Pracy')],
		'summary': 'Dodano historyczną książeczkę orderową z 1971 roku do Orderu Czerwonego Sztandaru Pracy (dkmf.by)',
	},
]


def _verify_commons_resolutions(commons_site: Any, filenames: set[str]) -> None:
	'''Verify all referenced Commons files exist and satisfy >= MIN_LONG_EDGE_PX.'''
	for fname in sorted(filenames):
		fp = commons_site.simple_request(
			action='query',
			titles=f'File:{fname}',
			prop='imageinfo',
			iiprop='size',
		).submit()
		pages = list(fp['query']['pages'].values())
		if not pages or 'missing' in pages[0] or not pages[0].get('imageinfo'):
			raise RuntimeError(f'Commons file missing: File:{fname}')
		info = pages[0]['imageinfo'][0]
		w, h = int(info['width']), int(info['height'])
		if max(w, h) < MIN_LONG_EDGE_PX:
			raise RuntimeError(f'Resolution too low ({w}x{h} < {MIN_LONG_EDGE_PX}px): File:{fname}')
		print(f'COMMONS OK: {w}x{h} px File:{fname}', flush=True)


def main() -> None:
	'''Dry-run or execute strictly matched Wave 22 Wikipedia embeds.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	pywikibot.config.usernames['commons']['commons'] = 'Vitaly Zdanevich'
	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	all_files = {fn for e in EDITS for fn, _ in e['files']}
	_verify_commons_resolutions(commons_site, all_files)

	receipts_path = Path('wikipedia_wave22_receipts.json')
	receipts: list[dict[str, Any]] = (
		json.loads(receipts_path.read_text(encoding='utf-8'))
		if receipts_path.exists() and not dry_run
		else []
	)
	done_keys = {(r['lang'], r['title']) for r in receipts}

	sites: dict[str, Any] = {}
	total = len(EDITS)
	for idx, edit in enumerate(EDITS, 1):
		lang = edit['lang']
		title = edit['title']
		if not dry_run and (lang, title) in done_keys:
			print(f'[{idx}/{total}] SKIP already done: {lang}:{title}', flush=True)
			continue

		if lang not in sites:
			pywikibot.config.usernames['wikipedia'][lang] = 'Vitaly Zdanevich'
			sites[lang] = pywikibot.Site(lang, 'wikipedia')
			sites[lang].login()

		page = pywikibot.Page(sites[lang], title)
		if not page.exists():
			raise RuntimeError(f'Missing page: {lang}:{title}')
		if page.isRedirectPage():
			raise RuntimeError(f'Redirect page: {lang}:{title}')

		text = page.text
		anchor = edit['anchor']
		if anchor not in text:
			raise RuntimeError(f'Anchor not found in {lang}:{title}: {anchor!r}')

		already_all = all(fn in text or fn.replace(' ', '_') in text for fn, _ in edit['files'])
		if already_all:
			print(f'[{idx}/{total}] ALREADY PRESENT: {lang}:{title}', flush=True)
			continue

		lines = [f'[[File:{fn}|thumb|{cap}]]' for fn, cap in edit['files'] if fn not in text and fn.replace(' ', '_') not in text]
		snippet = '\n'.join(lines)
		if edit.get('position') == 'before':
			new_text = text.replace(anchor, f'{snippet}\n\n{anchor}', 1)
		else:
			new_text = text.replace(anchor, f'{anchor}\n{snippet}', 1)

		if dry_run:
			print(f'[{idx}/{total}] DRY-RUN OK: {lang}:{title} ({len(lines)} img @ {anchor})', flush=True)
			continue

		page.text = new_text
		page.save(summary=edit['summary'])
		receipts.append({
			'lang': lang,
			'title': title,
			'files': [fn for fn, _ in edit['files']],
			'anchor': anchor,
			'status': 'added',
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{idx}/{total}] EMBEDDED {lang}:{title}', flush=True)
		time.sleep(2.0)

	mode = 'DRY-RUN' if dry_run else 'LIVE'
	print(f'WIKIPEDIA WAVE 22 {mode} COMPLETE! ({len(receipts)}/{total})', flush=True)


if __name__ == '__main__':
	main()
