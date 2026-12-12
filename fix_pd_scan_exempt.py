'''Replace invalid primary parameter in Template:PD-scan on Batches 25-26.

Updates all 66 official-exempt files from `{{PD-scan|PD-BY-exempt}}\\n{{PD-US-expired}}`
to `{{PD-scan|PD-US-expired}}\\n{{PD-BY-exempt}}` on Wikimedia Commons, updates the
matching receipt JSON files, and runs a post-edit live category audit.
'''

import json
import os
from pathlib import Path
import time
import requests

import commons_ops


OLD_TAG = '{{PD-scan|PD-BY-exempt}}\n{{PD-US-expired}}'
NEW_TAG = '{{PD-scan|PD-US-expired}}\n{{PD-BY-exempt}}'
RECEIPT_FILES = [
	Path('batch25_receipts.json'),
	Path('batch26_receipts.json'),
]
EDIT_SUMMARY = (
	'Use PD-US-expired as primary parameter for Template:PD-scan '
	'(keep PD-BY-exempt alongside) to resolve PD-scan warning category'
)
API_URL = 'https://commons.wikimedia.org/w/api.php'
USER_AGENT = (
	'dkmf-commons-uploader/1.0 '
	'(https://commons.wikimedia.org/wiki/Category:State_Catalog_of_the_Museum_Fund_of_the_Republic_of_Belarus)'
)
WARNING_SUBSTRINGS = (
	'error',
	'incorrect',
	'unknown (other)',
	'problem',
	'untagged',
	'no license',
	'deletion',
	'missing',
)


def audit_titles(titles: list[str]) -> tuple[list[str], list[tuple[str, str]], list[str]]:
	'''Verify all given Commons titles exist and have zero warning or redlink categories.'''
	headers = {'User-Agent': USER_AGENT}
	missing: list[str] = []
	warnings: list[tuple[str, str]] = []
	all_cats: set[str] = set()

	for i in range(0, len(titles), 20):
		chunk = titles[i:i + 20]
		params: dict[str, str] = {
			'action': 'query',
			'format': 'json',
			'titles': '|'.join(chunk),
			'prop': 'categories',
			'cllimit': 'max',
		}
		while True:
			res = requests.post(API_URL, headers=headers, data=params, timeout=40).json()
			for page in res['query']['pages'].values():
				title = page['title']
				if 'missing' in page:
					if title not in missing:
						missing.append(title)
					continue
				for cat in page.get('categories', []):
					ct = cat['title']
					all_cats.add(ct)
					low = ct.lower()
					if (
						any(k in low for k in WARNING_SUBSTRINGS)
						and 'files with no machine-readable' not in low
						and 'missing sdc' not in low
					):
						pair = (title, ct)
						if pair not in warnings:
							warnings.append(pair)
			if 'continue' not in res:
				break
			params.update(res['continue'])
			time.sleep(0.3)
		time.sleep(0.4)

	cat_list = sorted(all_cats)
	redlinks: list[str] = []
	for i in range(0, len(cat_list), 40):
		chunk = cat_list[i:i + 40]
		res = requests.post(
			API_URL,
			headers=headers,
			data={
				'action': 'query',
				'format': 'json',
				'titles': '|'.join(chunk),
			},
			timeout=40,
		).json()
		for page in res['query']['pages'].values():
			if 'missing' in page:
				redlinks.append(page['title'])
		time.sleep(0.4)

	return missing, warnings, redlinks


def main() -> None:
	'''Patch live Commons pages and local receipts for Batches 25-26, then re-audit.'''
	os.environ['PYWIKIBOT_DIR'] = commons_ops.DEFAULT_PYWIKIBOT_DIR
	import pywikibot

	site = pywikibot.Site('commons', 'commons')
	site.login()

	updated = 0
	already_ok = 0
	all_titles: list[str] = []

	for receipt_path in RECEIPT_FILES:
		records = json.loads(receipt_path.read_text(encoding='utf-8'))
		changed_json = False
		for rec in records:
			if rec.get('status') != 'uploaded':
				continue
			title = str(rec['commons_title'])
			all_titles.append(title)
			if rec.get('license') != OLD_TAG:
				continue

			page = pywikibot.Page(site, title)
			text = page.get()
			if OLD_TAG in text:
				page.text = text.replace(OLD_TAG, NEW_TAG, 1)
				page.save(summary=EDIT_SUMMARY, minor=True)
				updated += 1
				print(f'FIXED ({updated}): {title}', flush=True)
			elif NEW_TAG in text:
				already_ok += 1
				print(f'ALREADY OK: {title}', flush=True)
			else:
				raise RuntimeError(f'Unexpected license block on {title}')

			rec['license'] = NEW_TAG
			changed_json = True

		if changed_json:
			receipt_path.write_text(json.dumps(records, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

	print(f'PD-SCAN FIX COMPLETE: updated={updated}, already_ok={already_ok}', flush=True)
	time.sleep(3.0)
	missing, warnings, redlinks = audit_titles(all_titles)
	print(
		f'POST-FIX AUDIT (BATCHES 25-26): files={len(all_titles)}, '
		f'missing={len(missing)} {missing}, '
		f'warnings={len(warnings)} {warnings[:10]}, '
		f'redlinks={len(redlinks)} {redlinks[:10]}',
		flush=True,
	)
	if missing or warnings or redlinks:
		raise SystemExit(1)


if __name__ == '__main__':
	main()
