'''Replace soft category redirects on uploaded dkmf.by Commons files.

Scans all uploaded files across `batch*_receipts.json`, identifies any file
currently placed in one of the 30 known Wikimedia Commons soft category
redirects, and replaces each `[[Category:...]]` link with its canonical
target category without introducing duplicate category links.

Run with `--dry-run` to preview planned edits without modifying Commons.
'''

import json
import os
from pathlib import Path
import re
import sys

import commons_ops


REDIRECT_MAP: dict[str, str] = {
	'Alexander Nevsky icons': 'Icons of Alexandr Nevsky',
	'Anna of Kashin': 'Anna of Rostov, Grand Princess of Vladimir',
	'Ascension of Christ': 'Ascension of Jesus Christ',
	'Baptism of Christ': 'Baptism of Jesus Christ',
	'Brest, Belarus': 'Brest (Belarus)',
	'Ciška Hartny': 'Zmicier Žylunovič',
	'Coronation of the Virgin': 'Coronation of Mary',
	'Crucifixion of Jesus': 'Crucifixion of Christ',
	'Drawings by Ivan Kramskoi': 'Drawings by Ivan Nikolaevich Kramskoy',
	'Hrodna Region': 'Grodno Region',
	'Icons of the Annunciation': 'Icons of Annunciation',
	'Icons of the Trinity': 'Icons of the Holy Trinity',
	'Imperial German Army': 'Deutsches Heer',
	'Ivan Kramskoi': 'Ivan Nikolaevich Kramskoy',
	'Mahilioŭ': 'Mogilev',
	'Napoleon Bonaparte': 'Napoleon I of France',
	'Nikolai Kasatkin': 'Nikolay Alekseyevich Kasatkin',
	'Orthodox icons': 'Eastern Orthodox icons',
	'Patriotic War of 1812': 'French invasion of Russia',
	'Polack': 'Polotsk',
	'Radziwiłł family': 'House of Radziwiłł',
	'Resurrection of Christ in art': 'Resurrection of Christ',
	'Sacred Heart': 'Sacred Heart of Jesus Christ',
	'Stanisław August Poniatowski': 'Stanislaus II August of Poland',
	'Stephen Báthory': 'Stefan Batory',
	'Theotokos of Pochaiv': 'Theotokos of Pochayiv',
	'Vasily Polenov': 'Vasiliy Polenov',
	'Vawkavysk': 'Vaŭkavysk',
	'Vileyka': 'Viliejka',
	'Vileyka District': 'Viliejka District',
}


def _cat_pattern(cat_name: str) -> re.Pattern[str]:
	'''Build a case-insensitive regex matching [[Category:<cat_name>(|sortkey)?]].'''
	escaped = re.escape(cat_name).replace(r'\ ', r'[ _]+')
	return re.compile(
		r'\[\[\s*Category\s*:\s*' + escaped + r'(\s*(?:\|[^\]]*)?)\]\]',
		re.IGNORECASE,
	)


def replace_soft_redirects(wikitext: str, old_cats: list[str]) -> tuple[str, list[tuple[str, str]]]:
	'''Replace soft-redirect categories in wikitext, avoiding duplicate target categories.'''
	updated = wikitext
	applied: list[tuple[str, str]] = []

	for old_name in old_cats:
		new_name = REDIRECT_MAP[old_name]
		old_re = _cat_pattern(old_name)
		if not old_re.search(updated):
			continue
		new_re = _cat_pattern(new_name)
		if new_re.search(updated):
			# Target category is already present: remove the redundant redirect line cleanly.
			line_re = re.compile(
				r'[ \t]*\[\[\s*Category\s*:\s*'
				+ re.escape(old_name).replace(r'\ ', r'[ _]+')
				+ r'(?:\s*\|[^\]]*)?\]\][ \t]*\n?',
				re.IGNORECASE,
			)
			updated = line_re.sub('', updated)
		else:
			updated = old_re.sub(lambda m: f'[[Category:{new_name}{m.group(1)}]]', updated)
		applied.append((old_name, new_name))

	return updated, applied


def main() -> None:
	'''Find all uploaded files using soft category redirects and update them on Commons.'''
	dry_run = '--dry-run' in sys.argv
	os.environ['PYWIKIBOT_DIR'] = commons_ops.DEFAULT_PYWIKIBOT_DIR
	import pywikibot

	site = pywikibot.Site('commons', 'commons')
	site.login()

	receipt_files = sorted(
		Path('.').glob('batch*_receipts.json'),
		key=lambda p: int(p.stem.split('_')[0].replace('batch', '')),
	)
	titles = [
		str(rec['commons_title'])
		for rf in receipt_files
		for rec in json.loads(rf.read_text(encoding='utf-8'))
		if rec.get('status') == 'uploaded'
	]

	redirect_full_names = {f'Category:{k}': k for k in REDIRECT_MAP}
	file_to_old_cats: dict[str, list[str]] = {}

	for i in range(0, len(titles), 40):
		chunk = titles[i:i + 40]
		params: dict[str, str] = {
			'action': 'query',
			'titles': '|'.join(chunk),
			'prop': 'categories',
			'cllimit': 'max',
		}
		while True:
			res = site.simple_request(**params).submit()
			for page_data in res['query']['pages'].values():
				title = page_data['title']
				for cat in page_data.get('categories', []):
					ct = cat['title']
					if ct in redirect_full_names:
						lst = file_to_old_cats.setdefault(title, [])
						name = redirect_full_names[ct]
						if name not in lst:
							lst.append(name)
			if 'continue' not in res:
				break
			params.update(res['continue'])

	print(f'FILES WITH SOFT CATEGORY REDIRECTS: {len(file_to_old_cats)}', flush=True)
	edited = 0
	template_only: list[tuple[str, list[str]]] = []

	for idx, (title, old_cats) in enumerate(sorted(file_to_old_cats.items()), start=1):
		page = pywikibot.Page(site, title)
		text = page.get()
		new_text, applied = replace_soft_redirects(text, old_cats)
		if not applied or new_text == text:
			template_only.append((title, old_cats))
			print(f'[{idx}/{len(file_to_old_cats)}] TEMPLATE-ONLY (no direct wikitext match): {title} {old_cats}', flush=True)
			continue
		changes_str = ', '.join(f'{o} -> {n}' for o, n in applied)
		if dry_run:
			print(f'[{idx}/{len(file_to_old_cats)}] DRY-RUN: {title} | {changes_str}', flush=True)
		else:
			page.text = new_text
			page.save(summary=f'Replace soft category redirect(s): {changes_str}', minor=True)
			edited += 1
			print(f'[{idx}/{len(file_to_old_cats)}] FIXED ({edited}): {title} | {changes_str}', flush=True)

	print(
		f'SOFT REDIRECT CLEANUP {"DRY-RUN" if dry_run else "LIVE"} COMPLETE: '
		f'matched={len(file_to_old_cats)}, edited={edited}, template_only={len(template_only)}',
		flush=True,
	)


if __name__ == '__main__':
	main()
