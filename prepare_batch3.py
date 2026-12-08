'''Filter remaining verified nkhm-rb paintings + regional pre-1906 2D gems and build contact sheets for Batch 3.'''

import hashlib
import json
from pathlib import Path
import re
import struct
import urllib.parse
import urllib.request

from PIL import Image, ImageDraw

from commons_ops import COMMONS_USER_AGENT, check_commons_sha1
from dkmf_client import DkmfClient, parse_exhibit_json


# Verified Russian/Eastern European masters in nkhm-rb whose P570 death years & lifespans we verified from Wikidata
BATCH3_NKHM_AUTHORS = {
	'Левітан Ісак Ільіч',
	'Крамской Іван Мікалаевіч',
	'Репин И.Е. Илья Ефимович',
	'Шишкин И.И. Иван Иванович',
	'Каровін Канстанцін Аляксеевіч',
	'Айвазоўскі Іван Канстанцінавіч',
	'Серов В.А. Валентин Александрович',
	'Поленов В.Д. Василий Дмитриевич',
	'Макоўскі Ўладзімір Ягоравіч',
	'Саврасов А.К. Алексей Кондратьевич',
	'Машков И.И. Илья Иванович',
	'Малютин С.В. Сергей Васильевич',
	'Архипов А.Е. Абрам Ефимович',
	'Вишняков И.Я. Иван Яковлевич',
	'Малявин Ф.А. Филипп Андреевич',
	'Бухгольц Ф.Ф. Фёдор Фёдорович',
	'Макоўскі Канстанцін Ягоравіч',
	'Венецианов А.Г. Алексей Гаврилович',
	'Кустодиев Б.М. Борис Михайлович',
	'Федотов П.А. Павел Андреевич',
	'Верещагин В.В. Василий Васильевич',
	'Нестеров М.В. Михаил Васильевич',
	'Васнецов В.М. Виктор Михайлович',
	'Васнецов А.М. Аполлинарий Михайлович',
	'Васнецов ?.В. ? Виктор',
	'Куинджи А.И. Архип Иванович',
}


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
	'''Collect remaining verified nkhm-rb paintings + regional Belarusian pre-1906 2D items and build contact sheets.'''
	audit = json.loads(Path('downloads/nkhm_audit.json').read_text(encoding='utf-8'))
	authors = json.loads(Path('downloads/nkhm_authors.json').read_text(encoding='utf-8'))
	b1 = {r['slug'] for r in json.loads(Path('batch1_receipts.json').read_text(encoding='utf-8'))}

	nkhm_cands = []
	for rec in audit:
		if rec['existing_commons'] or rec['slug'] in b1:
			continue
		if len(rec['authors']) != 1 or rec['authors'][0] not in BATCH3_NKHM_AUTHORS:
			continue
		raw_auth = rec['authors'][0]
		ainfo = authors[raw_auth]
		birth, death = ainfo.get('birth'), ainfo.get('death')
		sy, ey = rec.get('start_year'), rec.get('end_year') or rec.get('start_year')
		if not ey or not birth or not death:
			continue
		if ey > 1930 or ey > death or (sy and sy < birth + 12):
			print(f'  SKIP date anomaly: {rec["slug"]} ({sy}-{ey}) vs {ainfo["en"]} ({birth}-{death})')
			continue
		nkhm_cands.append(rec)

	print(f'Batch 3 nkhm-rb candidates: {len(nkhm_cands)}')
	Path('downloads/nkhm_batch3_candidates.json').write_text(
		json.dumps(nkhm_cands, ensure_ascii=False, indent=2),
		encoding='utf-8',
	)

	# Build contact sheets for nkhm_batch3
	sheets_dir = Path('downloads/batch3_sheets')
	sheets_dir.mkdir(parents=True, exist_ok=True)
	cell_w, cell_h = 260, 240
	cols, rows = 4, 4
	per_sheet = cols * rows
	for s_idx in range(0, len(nkhm_cands), per_sheet):
		chunk = nkhm_cands[s_idx:s_idx + per_sheet]
		canvas = Image.new('RGB', (cols * cell_w, rows * cell_h), (240, 240, 240))
		draw = ImageDraw.Draw(canvas)
		for pos, rec in enumerate(chunk):
			r_idx, c_idx = divmod(pos, cols)
			x0, y0 = c_idx * cell_w, r_idx * cell_h
			img = Image.open(rec['local_path']).convert('RGB')
			img.thumbnail((cell_w - 12, cell_h - 36))
			px = x0 + (cell_w - img.width) // 2
			py = y0 + 28 + (cell_h - 36 - img.height) // 2
			canvas.paste(img, (px, py))
			label = f'#{s_idx + pos + 1} {rec["w"]}x{rec["h"]} {rec["end_year"] or rec["start_year"]}'
			draw.rectangle([x0, y0, x0 + cell_w - 1, y0 + 24], fill=(30, 30, 30))
			draw.text((x0 + 6, y0 + 5), label, fill=(255, 255, 255))
		out_sheet = sheets_dir / f'nkhm_b3_{s_idx // per_sheet + 1:02d}.jpg'
		canvas.save(out_sheet, quality=88)
		print(f'Saved {out_sheet} ({len(chunk)} images)')

	# Also collect regional Belarusian pre-1906 2D gems (fotodokumenti, bonistika, grafika, Polotsk postcards)
	client = DkmfClient()
	reg_dir = Path('downloads/regional')
	reg_dir.mkdir(parents=True, exist_ok=True)
	regional = []
	seen_reg = set(b1) | {'obligacija-goroda-gomelja-v-sto-rubleji', 'gramata-vlenskaga-unversteta'}

	reg_queries = [
		('fotodokumenti', {'Specieses': ['fotodokumenti'], 'EndYear': 1905}, 4),
		('bonistika', {'Specieses': ['bonistika'], 'EndYear': 1905}, 2),
		('polotsk_pc', {'Specieses': ['grafika-prikladnaja'], 'Museums': ['polotckii-muzei-zapovednik'], 'EndYear': 1905}, 1),
		('grafika', {'Specieses': ['grafika'], 'EndYear': 1905}, 4),
	]
	for tag, flt, max_pg in reg_queries:
		cnt, first = client.search_exhibits(page=0, filters=flt)
		pages = min(max_pg, (cnt + 11) // 12)
		for pg in range(pages):
			exs = first if pg == 0 else client.search_exhibits(page=pg, filters=flt)[1]
			for raw in exs:
				rec = parse_exhibit_json(raw)
				if rec.slug in seen_reg or not rec.image_urls:
					continue
				# Keep only clean unattributed items <= 1905 (or clearly dated non-supposably <= 1905)
				if rec.authors:
					continue
				if not rec.creating_times:
					continue
				ey = rec.creating_times[0].end_year or rec.creating_times[0].start_year
				if not ey or ey > 1905:
					continue
				seen_reg.add(rec.slug)
				out_p = reg_dir / f'{rec.slug}.jpg'
				if out_p.exists():
					data = out_p.read_bytes()
					sha1 = hashlib.sha1(data).hexdigest()
				else:
					data, sha1, _ = client.download_image(rec.image_urls[0], out_p)
				w, h = jpg_dims(data)
				existing = check_commons_sha1(sha1)
				if existing:
					continue
				(reg_dir / f'{rec.slug}.json').write_text(json.dumps(raw, ensure_ascii=False, indent=2), encoding='utf-8')
				regional.append({
					'slug': rec.slug,
					'tag': tag,
					'species': rec.species_url,
					'museum': rec.museum,
					'name_be': rec.name_be,
					'name_ru': rec.name_ru,
					'start_year': rec.creating_times[0].start_year,
					'end_year': ey,
					'is_supposably': rec.creating_times[0].is_supposably,
					'local_path': str(out_p),
					'w': w,
					'h': h,
					'sha1': sha1,
					'summary_be': rec.summary_be,
					'summary_ru': rec.summary_ru,
				})
	print(f'Regional unattributed pre-1906 NEW candidates: {len(regional)}')
	Path('downloads/regional_candidates.json').write_text(json.dumps(regional, ensure_ascii=False, indent=2), encoding='utf-8')


if __name__ == '__main__':
	main()
