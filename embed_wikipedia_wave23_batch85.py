'''Embed high-resolution (>=800px) Batch 85 portrait into strictly direct-subject Wikipedia article (Wave 23).

Strict quality gates enforced in code:
1. Verified live on Commons to exist AND have `max(width, height) >= 800` px
   (`1500x2065` px autographed 13 Oct 1926 Yaroslavl studio portrait of Adam
   Jahoravic Bahdanovic).
2. Universal `|thumb|` markup placed directly at the Yaroslavl biography
   paragraph of `ru:Богданович, Адам Егорович` (8.8 KB article whose Yaroslavl
   period previously lacked any portrait).
3. Skips already heavily illustrated articles (`be`, `be-tarask`) and the short
   1-paragraph `en` stub.

Supports `--dry-run` and saves receipts to `wikipedia_wave23_receipts.json`.
'''

import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR


MIN_LONG_EDGE_PX = 800
ADAM_1926 = 'Adam Bahdanovic seated portrait autographed 13 Oct 1926 (Yaroslavl) - Maksim Bahdanovic Museum.jpg'


EDITS: list[dict[str, Any]] = [
	{
		'lang': 'ru',
		'title': 'Богданович, Адам Егорович',
		'anchor': 'В 1907\u00a0семья переехала в [[Ярославль]]',
		'position': 'before',
		'files': [(ADAM_1926, 'Адам Егорович Богданович в Ярославле с автографом от 13 октября 1926 года (Литературный музей Максима Богдановича)')],
		'summary': 'Добавлен портрет Адама Егоровича Богдановича 1926 года с автографом из ярославского периода (dkmf.by)',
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
	'''Dry-run or execute strictly matched Wave 23 Wikipedia embed.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	pywikibot.config.usernames['commons']['commons'] = 'Vitaly Zdanevich'
	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	all_files = {fn for e in EDITS for fn, _ in e['files']}
	_verify_commons_resolutions(commons_site, all_files)

	receipts_path = Path('wikipedia_wave23_receipts.json')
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
			new_text = text.replace(anchor, f'{snippet}\n{anchor}', 1)
		else:
			new_text = text.replace(anchor, f'{anchor}\n{snippet}', 1)

		if dry_run:
			print(f'[{idx}/{total}] DRY-RUN OK: {lang}:{title} ({len(lines)} img @ {anchor[:40]})', flush=True)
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
	print(f'WIKIPEDIA WAVE 23 {mode} COMPLETE! ({len(receipts)}/{total})', flush=True)


if __name__ == '__main__':
	main()
