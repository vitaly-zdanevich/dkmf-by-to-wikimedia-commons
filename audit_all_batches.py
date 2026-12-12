'''Run a comprehensive global audit across all uploaded dkmf.by batches on Commons.

Verifies:
1. Local receipt integrity (100% unique 40-char SHA-1 digests and Commons filenames).
2. Live Commons existence for every uploaded file (`missing_files == 0`).
3. Zero maintenance/error/warning categories on any uploaded file.
4. Zero redlink categories and zero soft/hard category redirects.
5. Live `categoryinfo` for `Category:State Catalog of the Museum Fund of the Republic of Belarus`.
6. Latest revision check on `User talk:Vitaly Zdanevich`.
'''

import json
from pathlib import Path
import time
import requests


USER_AGENT = (
	'dkmf-commons-uploader/1.0 '
	'(https://commons.wikimedia.org/wiki/Category:State_Catalog_of_the_Museum_Fund_of_the_Republic_of_Belarus)'
)
API_URL = 'https://commons.wikimedia.org/w/api.php'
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


def main() -> None:
	'''Execute full local and live Wikimedia Commons audit across all batches.'''
	headers = {'User-Agent': USER_AGENT}
	receipt_files = sorted(
		Path('.').glob('batch*_receipts.json'),
		key=lambda p: int(p.stem.split('_')[0].replace('batch', '')),
	)

	uploaded: list[dict[str, object]] = []
	seen_titles: set[str] = set()
	seen_sha1s: set[str] = set()
	dup_titles: list[str] = []
	dup_sha1s: list[str] = []
	bad_sha1s: list[str] = []

	for rf in receipt_files:
		data = json.loads(rf.read_text(encoding='utf-8'))
		for rec in data:
			if rec.get('status') != 'uploaded':
				continue
			title = str(rec['commons_title'])
			sha1 = str(rec.get('sha1', ''))
			if title in seen_titles:
				dup_titles.append(title)
			seen_titles.add(title)
			if len(sha1) != 40:
				bad_sha1s.append(f'{title}:{sha1}')
			if sha1 in seen_sha1s:
				dup_sha1s.append(f'{title}:{sha1}')
			seen_sha1s.add(sha1)
			uploaded.append(rec)

	print(
		f'LOCAL RECEIPTS: batches={len(receipt_files)}, uploaded={len(uploaded)}, '
		f'dup_titles={len(dup_titles)}, dup_sha1s={len(dup_sha1s)}, bad_sha1s={len(bad_sha1s)}',
		flush=True,
	)

	titles = [str(r['commons_title']) for r in uploaded]
	missing_files: list[str] = []
	warnings: list[tuple[str, str]] = []
	cat_to_files: dict[str, list[str]] = {}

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
			for p in res['query']['pages'].values():
				t = p['title']
				if 'missing' in p:
					if t not in missing_files:
						missing_files.append(t)
					continue
				for c in p.get('categories', []):
					ct = c['title']
					files_for_cat = cat_to_files.setdefault(ct, [])
					if t not in files_for_cat:
						files_for_cat.append(t)
					low = ct.lower()
					if (
						any(k in low for k in WARNING_SUBSTRINGS)
						and 'files with no machine-readable' not in low
						and 'missing sdc' not in low
						and not (low.startswith('category:artworks ') and 'missing' in low)
					):
						pair = (t, ct)
						if pair not in warnings:
							warnings.append(pair)
			if 'continue' not in res:
				break
			params.update(res['continue'])
			time.sleep(0.3)
		time.sleep(0.4)

	cat_list = sorted(cat_to_files)
	redlinks: list[str] = []
	soft_redirs: list[str] = []
	for i in range(0, len(cat_list), 40):
		chunk = cat_list[i:i + 40]
		params = {
			'action': 'query',
			'format': 'json',
			'titles': '|'.join(chunk),
			'prop': 'info|templates',
			'tltemplates': 'Template:Category redirect',
			'tllimit': 'max',
		}
		while True:
			res = requests.post(API_URL, headers=headers, data=params, timeout=40).json()
			for p in res['query']['pages'].values():
				ct = p['title']
				if 'missing' in p:
					if ct not in redlinks:
						redlinks.append(ct)
				elif p.get('templates') or 'redirect' in p:
					if ct not in soft_redirs:
						soft_redirs.append(ct)
			if 'continue' not in res:
				break
			params.update(res['continue'])
			time.sleep(0.3)
		time.sleep(0.4)

	# Shared category info & User talk check
	cat_res = requests.get(
		API_URL,
		headers=headers,
		params={
			'action': 'query',
			'format': 'json',
			'titles': 'Category:State Catalog of the Museum Fund of the Republic of Belarus|User talk:Vitaly Zdanevich',
			'prop': 'categoryinfo|revisions',
			'rvprop': 'timestamp|user|comment',
		},
		timeout=30,
	).json()

	for p in cat_res['query']['pages'].values():
		if 'categoryinfo' in p:
			print(f'LIVE CATEGORY INFO: {p["title"]} -> {p["categoryinfo"]}', flush=True)
		elif p['title'].startswith('User talk:'):
			revs = p.get('revisions', [])
			print(f'USER TALK LATEST: {revs[:1]}', flush=True)

	total_bytes = sum(int(r.get('bytes', 0)) for r in uploaded)
	print(
		f'GLOBAL LIVE AUDIT: checked={len(titles)}, total_mib={total_bytes / (1024 * 1024):.2f}, '
		f'missing_files={len(missing_files)} {missing_files[:10]}, '
		f'warnings={len(warnings)} {warnings[:15]}, '
		f'redlinks={len(redlinks)} {redlinks[:15]}, '
		f'soft_redirs={len(soft_redirs)} {soft_redirs[:15]}',
		flush=True,
	)
	for ct in redlinks:
		print(f'REDLINK DETAIL: {ct} -> {cat_to_files.get(ct, [])}', flush=True)
	for ct in soft_redirs:
		print(f'SOFT REDIR DETAIL: {ct} -> {cat_to_files.get(ct, [])}', flush=True)

	if dup_titles or dup_sha1s or bad_sha1s or missing_files or warnings or redlinks or soft_redirs:
		raise SystemExit(1)


if __name__ == '__main__':
	main()
