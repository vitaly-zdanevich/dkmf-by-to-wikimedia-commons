'''Download candidate exhibits for batch 1, archive metadata, and check SHA-1 on Commons.'''

import json
from pathlib import Path
import struct

from commons_ops import check_commons_sha1
from dkmf_client import DkmfClient


SLUGS = [
	('zhivopis-obriv-etjud', {'Specieses': ['zhivopis'], 'Museums': ['nkhm-rb'], 'EndYear': 1925}),
	('zhivopis-okraina-etjud', {'Specieses': ['zhivopis'], 'Museums': ['nkhm-rb'], 'EndYear': 1925}),
	('zhivopis-naturzchik-etjud', {'Specieses': ['zhivopis'], 'Museums': ['nkhm-rb'], 'EndYear': 1925}),
	('zhivopis-sidjazchiji-hristos', {'Specieses': ['zhivopis'], 'Museums': ['nkhm-rb'], 'EndYear': 1925}),
	('zhivopis-hristos-na-genisaretskom-ozere', {'Specieses': ['zhivopis'], 'Museums': ['nkhm-rb'], 'EndYear': 1925}),
	('zhivopis-zima-7', {'Specieses': ['zhivopis'], 'Museums': ['nkhm-rb'], 'EndYear': 1925}),
	('zhivopis-zakat-6', {'Specieses': ['zhivopis'], 'Museums': ['nkhm-rb'], 'EndYear': 1925}),
	('zhivopis-soldati-2', {'Specieses': ['zhivopis'], 'Museums': ['nkhm-rb'], 'EndYear': 1925}),
	('zhivopis-pejizazh-s-lodkoji-2', {'Specieses': ['zhivopis'], 'Museums': ['nkhm-rb'], 'EndYear': 1925}),
	('fotazdimak-chigunachni-most-praz-neman-u-grodne', {'Specieses': ['fotodokumenti'], 'EndYear': 1905}),
	('pashtoka-polock-kadetskji-korpus-dvina', {'Specieses': ['grafika-prikladnaja'], 'Museums': ['polotckii-muzei-zapovednik'], 'EndYear': 1915}),
	('fotografija-priezd-imperatora-aleksandra-iii-v-brest-litovskuju-krepost', {'Specieses': ['fotodokumenti'], 'EndYear': 1905}),
	('obligacija-goroda-gomelja-v-sto-rubleji', {'Specieses': ['bonistika'], 'EndYear': 1905}),
	('plan-mjastechka-navaelnja', {'Specieses': ['grafika'], 'EndYear': 1905}),
	('gramata-vlenskaga-unversteta', {'Specieses': ['dokumenti'], 'EndYear': 1905}),
	('fatagrafja-jakub-kolas-128', {'Specieses': ['fotodokumenti'], 'EndYear': 1905}),
]


def jpg_dims(data: bytes) -> tuple[int, int]:
	'''Parse JPEG SOF header to extract image (width, height).'''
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
	'''Fetch metadata, download full images, and run Commons SHA-1 deduplication.'''
	client = DkmfClient()
	target_set = {slug for slug, _ in SLUGS}
	found_raw: dict[str, dict] = {}

	unique_filters: list[dict] = []
	for _, flt in SLUGS:
		if flt not in unique_filters:
			unique_filters.append(flt)

	for flt in unique_filters:
		count, _ = client.search_exhibits(page=0, filters=flt)
		pages = min(4, (count + 11) // 12)
		for pg in range(pages):
			_, exhibits = client.search_exhibits(page=pg, filters=flt)
			for ex in exhibits:
				slug = ex.get('Url')
				if slug in target_set and slug not in found_raw:
					found_raw[slug] = ex

	dl_dir = Path('downloads/batch1')
	dl_dir.mkdir(parents=True, exist_ok=True)
	summary = []

	for slug, _ in SLUGS:
		raw = found_raw.get(slug)
		if not raw:
			print('NOT FOUND:', slug)
			continue
		rec, html = client.fetch_full_exhibit(raw)
		(dl_dir / f'{slug}.json').write_text(json.dumps(raw, ensure_ascii=False, indent=2), encoding='utf-8')
		(dl_dir / f'{slug}.html').write_text(html, encoding='utf-8')
		for idx, img_url in enumerate(rec.image_urls):
			out_path = dl_dir / f'{slug}_{idx}.jpg'
			data, sha1, _ = client.download_image(img_url, out_path)
			w, h = jpg_dims(data)
			existing = check_commons_sha1(sha1)
			period = rec.creating_times[0].period_string if rec.creating_times else ''
			authors = list(rec.authors)
			info = {
				'slug': slug,
				'idx': idx,
				'total_imgs': len(rec.image_urls),
				'path': str(out_path),
				'img_url': img_url,
				'w': w,
				'h': h,
				'bytes': len(data),
				'sha1': sha1,
				'existing_commons': existing,
				'authors': authors,
				'museum': rec.museum,
				'name_be': rec.name_be,
				'name_ru': rec.name_ru,
				'period': period,
				'summary_be': rec.summary_be,
				'summary_ru': rec.summary_ru,
			}
			summary.append(info)
			status = f'DUP:{existing[0]}' if existing else 'NEW'
			print(f'{status:10s} | {slug}_{idx} | {w:4d}x{h:<4d} ({len(data) // 1024:3d}KB) | {period:15s} | auth={authors} | {rec.name_ru[:42]}')

	(dl_dir / 'candidates.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')


if __name__ == '__main__':
	main()
