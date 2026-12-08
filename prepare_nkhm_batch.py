'''Download all <=1930 nkhm-rb paintings, verify SHA-1 on Commons, and resolve authors via Wikidata.'''

import hashlib
import json
from pathlib import Path
import struct
import time
import urllib.parse
import urllib.request

from commons_ops import COMMONS_USER_AGENT, check_commons_sha1
from dkmf_client import DkmfClient, parse_exhibit_json


def api_get(host: str, params: dict[str, str]) -> dict:
	'''Perform a polite MediaWiki/Wikidata GET query.'''
	url = f'https://{host}/w/api.php?' + urllib.parse.urlencode(params)
	req = urllib.request.Request(url, headers={'User-Agent': COMMONS_USER_AGENT})
	with urllib.request.urlopen(req, timeout=20) as resp:
		return json.loads(resp.read().decode('utf-8'))


def jpg_dims(data: bytes) -> tuple[int, int]:
	'''Extract (width, height) from JPEG SOF header.'''
	idx = 2
	while idx < len(data) - 9:
		if data[idx] != 0xFF:
			break
		marker = data[idx + 1]
		if marker in (0xC0, 0xC1, 0xC2):
			height, width = struct.unpack('>HH', data[idx + 5:idx + 9])
			return width, height
		length = struct.unpack('>H', data[idx + 2:idx + 4])[0]
		idx += 2 + length
	return 0, 0


def main() -> None:
	'''Download all nkhm-rb <=1930 paintings and check Commons SHA-1 duplicates.'''
	raw_path = Path('downloads/nkhm_zhivopis_raw.json')
	all_raw = json.loads(raw_path.read_text(encoding='utf-8'))
	dl_dir = Path('downloads/nkhm')
	dl_dir.mkdir(parents=True, exist_ok=True)

	client = DkmfClient()
	records = []
	dup_count = 0
	new_count = 0

	for idx, raw in enumerate(all_raw, start=1):
		rec = parse_exhibit_json(raw)
		if not rec.image_urls:
			continue
		img_url = rec.image_urls[0]
		out_path = dl_dir / f'{rec.slug}.jpg'
		if out_path.exists():
			data = out_path.read_bytes()
			sha1 = hashlib.sha1(data).hexdigest()
		else:
			data, sha1, _ = client.download_image(img_url, out_path)
		w, h = jpg_dims(data)
		existing = check_commons_sha1(sha1)
		if existing:
			dup_count += 1
		else:
			new_count += 1

		period = rec.creating_times[0].period_string if rec.creating_times else ''
		sy = rec.creating_times[0].start_year if rec.creating_times else None
		ey = rec.creating_times[0].end_year if rec.creating_times else None
		records.append({
			'slug': rec.slug,
			'exhibit_id': rec.exhibit_id,
			'detail_url': rec.detail_url,
			'img_url': img_url,
			'local_path': str(out_path),
			'w': w,
			'h': h,
			'bytes': len(data),
			'sha1': sha1,
			'existing_commons': existing,
			'authors': list(rec.authors),
			'name_be': rec.name_be,
			'name_ru': rec.name_ru,
			'start_year': sy,
			'end_year': ey,
			'period': period,
			'materials': list(rec.materials),
			'technologies': list(rec.technologies),
			'height': rec.height,
			'length': rec.length,
			'summary_be': rec.summary_be,
			'summary_ru': rec.summary_ru,
		})
		if idx % 25 == 0 or idx == len(all_raw):
			print(f'[{idx}/{len(all_raw)}] new={new_count} dup={dup_count}', flush=True)

	Path('downloads/nkhm_audit.json').write_text(
		json.dumps(records, ensure_ascii=False, indent=2),
		encoding='utf-8',
	)
	print(f'DONE: total={len(records)} new={new_count} dup={dup_count}')

	# Print breakdown of NEW items by author
	by_auth: dict[str, int] = {}
	for r in records:
		if not r['existing_commons']:
			key = '; '.join(r['authors']) if r['authors'] else '<NO_AUTHOR>'
			by_auth[key] = by_auth.get(key, 0) + 1
	print('\nNEW (not on Commons by SHA-1) by author:')
	for k, v in sorted(by_auth.items(), key=lambda kv: -kv[1]):
		print(f'  {v:3d} | {k}')


if __name__ == '__main__':
	main()
