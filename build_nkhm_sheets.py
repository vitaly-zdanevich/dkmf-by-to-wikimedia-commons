'''Filter Belarusian-master nkhm-rb paintings, cross-check existing Commons titles, and build contact sheets.'''

import json
from pathlib import Path
import re
import urllib.parse
import urllib.request

from PIL import Image, ImageDraw

from commons_ops import COMMONS_USER_AGENT


TARGET_AUTHORS = {
	'Пэн Юдаль Мойшавіч',
	'Жукоўскі Станіслаў Юльянавіч',
	'Бялыніцкі-Біруля Вітольд Каэтанавіч',
	'Гараўскі Апалінарый Гілярыевіч',
	'Хруцкі Іван Фаміч',
	'Альпяровіч Леў Абрамавіч',
	'Драздовіч Язэп Нарцызавіч',
	'Волков В.В. Валентин Викторович',
	'Олешкевич И.И. Иосиф Иванович',
}


def norm_title(text: str) -> str:
	'''Normalize a painting title for fuzzy duplicate detection against Commons.'''
	s = text.lower()
	s = re.sub(r'^(?:жывапіс|живопись|картина|карціна|этюд|эцюд)\s*', '', s)
	s = re.sub(r'[«»"\'.,!?:;()—–\-]', ' ', s)
	s = re.sub(r'\s+', ' ', s).strip()
	return s


def search_commons_category_files(cat_name: str) -> list[str]:
	'''List up to 500 filenames inside a Commons category.'''
	url = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode({
		'action': 'query',
		'list': 'categorymembers',
		'cmtitle': f'Category:{cat_name}',
		'cmtype': 'file',
		'cmlimit': '500',
		'format': 'json',
	})
	req = urllib.request.Request(url, headers={'User-Agent': COMMONS_USER_AGENT})
	with urllib.request.urlopen(req, timeout=20) as resp:
		data = json.loads(resp.read().decode('utf-8'))
	return [x['title'] for x in data.get('query', {}).get('categorymembers', [])]


def main() -> None:
	'''Filter candidates, flag existing Commons title overlaps, and build contact sheets.'''
	audit = json.loads(Path('downloads/nkhm_audit.json').read_text(encoding='utf-8'))
	authors = json.loads(Path('downloads/nkhm_authors.json').read_text(encoding='utf-8'))
	existing_dkmf = json.loads(Path('downloads/commons_existing_titles.json').read_text(encoding='utf-8'))

	# Gather existing Commons filenames from each target artist's Commons category (P373) too
	all_existing_files = set(existing_dkmf)
	for raw_auth in TARGET_AUTHORS:
		p373 = (authors.get(raw_auth) or {}).get('p373')
		if p373:
			for c in (p373, f'Paintings by {p373}'):
				all_existing_files.update(search_commons_category_files(c))

	existing_norm = [(t, norm_title(t.removeprefix('File:').rsplit('.', 1)[0])) for t in all_existing_files]
	print(f'Cross-checking against {len(existing_norm)} existing Commons filenames')

	selected = []
	skipped_overlap = []
	skipped_date = []

	for rec in audit:
		if rec['existing_commons']:
			continue
		if len(rec['authors']) != 1 or rec['authors'][0] not in TARGET_AUTHORS:
			continue
		raw_auth = rec['authors'][0]
		ainfo = authors[raw_auth]
		birth = ainfo.get('birth')
		death = ainfo.get('death')
		sy = rec.get('start_year')
		ey = rec.get('end_year') or sy
		if not ey or not birth or not death:
			skipped_date.append((rec['slug'], 'missing date/lifespan'))
			continue
		if ey > 1930 or ey > death or (sy and sy < birth + 12):
			skipped_date.append((rec['slug'], f'year {sy}-{ey} outside lifespan {birth}-{death}'))
			continue

		# Check if title already appears on Commons (especially earlier dkmf.by uploads!)
		n_be = norm_title(rec['name_be'])
		n_ru = norm_title(rec['name_ru'])
		overlap = []
		for orig_title, n_ex in existing_norm:
			for cand in (n_be, n_ru):
				if len(cand) >= 5 and cand in n_ex:
					overlap.append(orig_title)
					break
		if overlap:
			skipped_overlap.append((rec['slug'], rec['name_be'] or rec['name_ru'], overlap[:2]))
			continue

		selected.append(rec)

	print(f'SELECTED CLEAN CANDIDATES: {len(selected)}')
	print(f'SKIPPED DATE ANOMALIES: {len(skipped_date)}')
	for x in skipped_date:
		print('  DATE:', x)
	print(f'SKIPPED POSSIBLE TITLE OVERLAP ON COMMONS: {len(skipped_overlap)}')
	for x in skipped_overlap[:30]:
		print('  OVERLAP:', x)

	Path('downloads/nkhm_batch2_candidates.json').write_text(
		json.dumps(selected, ensure_ascii=False, indent=2),
		encoding='utf-8',
	)

	# Build 4x4 numbered contact sheets for visual 2D verification
	sheets_dir = Path('downloads/nkhm_sheets')
	sheets_dir.mkdir(parents=True, exist_ok=True)
	cell_w, cell_h = 260, 240
	cols, rows = 4, 4
	per_sheet = cols * rows

	for sheet_idx in range(0, len(selected), per_sheet):
		chunk = selected[sheet_idx:sheet_idx + per_sheet]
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
			label = f'#{sheet_idx + pos + 1} {rec["w"]}x{rec["h"]} {rec["end_year"] or rec["start_year"]}'
			draw.rectangle([x0, y0, x0 + cell_w - 1, y0 + 24], fill=(30, 30, 30))
			draw.text((x0 + 6, y0 + 5), label, fill=(255, 255, 255))
		out_sheet = sheets_dir / f'sheet_{sheet_idx // per_sheet + 1:02d}.jpg'
		canvas.save(out_sheet, quality=88)
		print(f'Saved contact sheet: {out_sheet} ({len(chunk)} images)')


if __name__ == '__main__':
	main()
