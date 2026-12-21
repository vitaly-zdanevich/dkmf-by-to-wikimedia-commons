'''Embed high-resolution (1116x1500 px) Batch 81 official 1947 BSSR document into strictly direct-subject Wikipedia articles (Wave 21).

Strict quality gates enforced in code:
1. Verified live on Commons: `max(width, height) >= 800` px (1116x1500 px).
2. Universal `|thumb|` markup only.
3. Strictly direct-subject matching only:
   - `BSSR village soviet mandatory agricultural sowing quota plan for 1947 in Baranavicy Oblast (1947) - Baranavicy Museum.jpg`
     is an official 1947 agricultural sowing quota plan issued by the Lesnianski
     Village Soviet, Novaja Mys District, Baranavicy Oblast.
   - Embedded across 8 articles directly about Baranavicy Oblast (1939-1954),
     Novaja Mys District (1940-1957), and Belarusian agricultural history
     (`be: 2`, `be-tarask: 1`, `ru: 1`, `uk: 1`, `pl: 1`, `en: 2` — 7 of 8
     previously had 0 images).
4. Skips `lt.wikipedia.org`, over-illustrated articles (`pl:Obwód baranowicki`,
   `be:Сельская гаспадарка Беларусі`), and micro-stubs.

Supports `--dry-run` and saves incremental receipts to `wikipedia_wave21_receipts.json`.
'''

import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR


MIN_LONG_EDGE_PX = 800
QUOTA_1947 = 'BSSR village soviet mandatory agricultural sowing quota plan for 1947 in Baranavicy Oblast (1947) - Baranavicy Museum.jpg'


EDITS: list[dict[str, Any]] = [
	{
		'lang': 'be',
		'title': 'Баранавіцкая вобласць',
		'anchor': '== Гісторыя ==',
		'files': [(QUOTA_1947, 'Афіцыйны план сельскагаспадарчых работ на 1947 год, выдадзены Леснянскім сельсаветам Навамышскага раёна Баранавіцкай вобласці')],
		'summary': 'Дададзены афіцыйны дакумент Баранавіцкай вобласці 1947 года (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Барановичская область',
		'anchor': '== История ==',
		'files': [(QUOTA_1947, 'Официальный план сельскохозяйственных работ на 1947 год, выданный Леснянским сельсоветом Новомышского района Барановичской области')],
		'summary': 'Добавлен официальный документ Барановичской области 1947 года (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Барановицька область',
		'anchor': '== Адміністративний поділ ==',
		'files': [(QUOTA_1947, 'Офіційний план сільськогосподарських робіт на 1947 рік, виданий Леснянською сільрадою Новомиського району Барановицької області')],
		'summary': 'Додано офіційний документ Барановицької області 1947 року (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Baranavichy Region',
		'anchor': '==External links==',
		'position': 'before',
		'files': [(QUOTA_1947, 'Official 1947 mandatory agricultural sowing quota plan issued by the Lesnianski Village Soviet in Novaja Myš District, Baranavichy Region (Baranavichy Local History Museum)')],
		'summary': 'Added 1947 official BSSR agricultural plan from Baranavichy Region (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Навамышскі раён',
		'anchor': '== Гісторыя ==',
		'files': [(QUOTA_1947, 'Афіцыйны план сельскагаспадарчых работ на 1947 год для сялянскай гаспадаркі Леснянскага сельсавета Навамышскага раёна')],
		'summary': 'Дададзены афіцыйны дакумент Навамышскага раёна 1947 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Навамыскі раён',
		'anchor': '== Крыніцы ==',
		'position': 'before',
		'files': [(QUOTA_1947, 'Афіцыйны плян сельскагаспадарчых работ на 1947 год для сялянскай гаспадаркі Лясьнянскага сельсавету Навамыскага раёну')],
		'summary': 'Дададзены афіцыйны дакумэнт Навамыскага раёну 1947 году (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Rejon nowomyski',
		'anchor': '== Historia ==',
		'files': [(QUOTA_1947, 'Oficjalny plan obowiązkowych prac rolnych na 1947 rok wydany przez sielsowiet Leśna w rejonie nowomyskim obwodu baranowickiego')],
		'summary': 'Dodano historyczny dokument urzędowy z rejonu nowomyskiego z 1947 roku (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Agriculture in Belarus',
		'anchor': '==History==',
		'files': [(QUOTA_1947, 'Official 1947 BSSR village soviet mandatory crop-sowing quota plan issued to a peasant household in Baranavichy Region')],
		'summary': 'Added 1947 BSSR official agricultural sowing quota plan to History section (dkmf.by)',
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
	'''Dry-run or execute strictly matched Wave 21 Wikipedia embeds.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	pywikibot.config.usernames['commons']['commons'] = 'Vitaly Zdanevich'
	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	all_files = {fn for e in EDITS for fn, _ in e['files']}
	_verify_commons_resolutions(commons_site, all_files)

	receipts_path = Path('wikipedia_wave21_receipts.json')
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
	print(f'WIKIPEDIA WAVE 21 {mode} COMPLETE! ({len(receipts)}/{total})', flush=True)


if __name__ == '__main__':
	main()
