'''Create the DKMF Commons category/Wikidata item and backfill existing files.

Run with direct network access (without VPN), e.g.:
    sg vitaly -c 'python3 backfill_category.py --dry-run'
    sg vitaly -c 'python3 backfill_category.py --apply'
'''

import argparse
import json
import os
import re
import time
import urllib.parse
import urllib.request

from commons_ops import (
	COMMONS_API_URL,
	COMMONS_USER_AGENT,
	DEFAULT_PYWIKIBOT_DIR,
	DKMF_COMMON_CATEGORY,
	add_category_to_wikitext,
)


CATEGORY_PAGE_WIKITEXT = '''{{Wikidata Infobox}}
{{Source category}}
{{en|1=Files sourced from the [https://dkmf.by State Catalog of the Museum Fund of the Republic of Belarus] (dkmf.by).}}
{{be|1=Файлы з [https://dkmf.by Дзяржаўнага каталога Музейнага фонду Рэспублікі Беларусь] (dkmf.by).}}
{{ru|1=Файлы из [https://dkmf.by Государственного каталога Музейного фонда Республики Беларусь] (dkmf.by).}}

[[Category:Image sources of Belarus]]
[[Category:Images from museums]]
[[Category:Museums in Belarus]]
'''


def list_existing_dkmf_files() -> list[str]:
	'''Return all File: titles on Commons whose wikitext references dkmf.by.'''
	titles: list[str] = []
	offset = 0
	while True:
		params = {
			'action': 'query',
			'list': 'search',
			'srnamespace': '6',
			'srsearch': r'insource:/dkmf\.by/',
			'srlimit': '50',
			'sroffset': str(offset),
			'format': 'json',
		}
		data = urllib.parse.urlencode(params).encode('utf-8')
		req = urllib.request.Request(COMMONS_API_URL, data=data, headers={'User-Agent': COMMONS_USER_AGENT})
		with urllib.request.urlopen(req, timeout=25) as resp:
			payload = json.loads(resp.read().decode('utf-8'))
		batch = [item['title'] for item in payload['query']['search']]
		titles.extend(batch)
		if 'continue' not in payload:
			break
		offset = payload['continue']['sroffset']
	return titles


def ensure_category_page(site: object, dry_run: bool) -> bool:
	'''Create Category:State Catalog of the Museum Fund of the Republic of Belarus if missing.'''
	import pywikibot

	cat_page = pywikibot.Category(site, f'Category:{DKMF_COMMON_CATEGORY}')
	if cat_page.exists():
		print(f'Category already exists: {cat_page.title()}')
		return False
	if dry_run:
		print(f'[DRY-RUN] Would create {cat_page.title()}')
		return True
	cat_page.text = CATEGORY_PAGE_WIKITEXT
	cat_page.save(summary='Create source category for State Catalog of the Museum Fund of the Republic of Belarus (dkmf.by)')
	print(f'Created {cat_page.title()}')
	return True


def backfill_files(site: object, titles: list[str], dry_run: bool, limit: int = 0) -> dict[str, int]:
	'''Add the shared DKMF source category to existing Commons files citing dkmf.by.'''
	import pywikibot

	counts = {'checked': 0, 'updated': 0, 'already_present': 0, 'skipped_no_url': 0, 'errors': 0}
	target_titles = titles[:limit] if limit > 0 else titles

	for idx, title in enumerate(target_titles, start=1):
		counts['checked'] += 1
		try:
			page = pywikibot.FilePage(site, title)
			if not page.exists() or page.isRedirectPage():
				counts['skipped_no_url'] += 1
				continue
			text = page.text
			if not re.search(r'https?://(?:www\.|cdn\.)?dkmf\.by|dkmf\.by', text, re.IGNORECASE):
				counts['skipped_no_url'] += 1
				continue
			new_text, changed = add_category_to_wikitext(text, DKMF_COMMON_CATEGORY)
			if not changed:
				counts['already_present'] += 1
				continue
			if dry_run:
				print(f'[{idx}/{len(target_titles)}] [DRY-RUN] Would tag {title}')
				counts['updated'] += 1
				continue
			page.text = new_text
			page.save(
				summary=f'Add [[Category:{DKMF_COMMON_CATEGORY}]] (source cites dkmf.by)',
				minor=True,
			)
			counts['updated'] += 1
			if idx % 20 == 0 or idx == len(target_titles):
				print(f'[{idx}/{len(target_titles)}] Progress: {counts}', flush=True)
		except Exception as exc:
			counts['errors'] += 1
			print(f'[{idx}/{len(target_titles)}] ERROR on {title}: {exc}', flush=True)
			time.sleep(2)
	return counts


def main() -> None:
	'''CLI entrypoint for category creation and backfill.'''
	parser = argparse.ArgumentParser(description='Create DKMF Commons category and backfill existing files.')
	parser.add_argument('--apply', action='store_true', help='Perform live edits on Commons (default is dry-run).')
	parser.add_argument('--limit', type=int, default=0, help='Optional limit on number of files to process.')
	parser.add_argument('--throttle', type=float, default=2.0, help='Minimum seconds between write operations.')
	parser.add_argument('--pywikibot-dir', default=DEFAULT_PYWIKIBOT_DIR)
	args = parser.parse_args()

	dry_run = not args.apply
	os.environ['PYWIKIBOT_DIR'] = args.pywikibot_dir
	import pywikibot

	pywikibot.config.put_throttle = args.throttle
	site = pywikibot.Site('commons', 'commons')
	site.login()

	ensure_category_page(site, dry_run=dry_run)
	titles = list_existing_dkmf_files()
	print(f'Discovered {len(titles)} files referencing dkmf.by on Commons')
	counts = backfill_files(site, titles, dry_run=dry_run, limit=args.limit)
	print('Summary:', json.dumps(counts))


if __name__ == '__main__':
	main()
