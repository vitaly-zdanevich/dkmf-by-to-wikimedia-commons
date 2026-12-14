'''Pre-upload Wikimedia Commons higher-resolution perceptual duplicate checker.

Before uploading a candidate 2D artifact to Wikimedia Commons, searches relevant
Commons categories and `File:` search queries, filters candidates with equal or
higher pixel dimensions, downloads small thumbnails (128px), and compares 64-bit
perceptual difference hashes (dHash) to detect visual duplicates at higher
resolution. When a higher-resolution copy already exists on Commons, callers can
skip re-uploading a lower-resolution duplicate and still embed the existing
higher-resolution Commons file into related Wikipedia articles.
'''

from collections.abc import Iterable
import io
from pathlib import Path
from typing import Any
import urllib.request

from PIL import Image


USER_AGENT = 'dkmf-by-to-wikimedia-commons/1.7 (https://github.com/vitaly-zdanevich/dkmf-by-to-wikimedia-commons)'
RASTER_IMAGE_EXTENSIONS = frozenset({'.jpg', '.jpeg', '.png', '.tif', '.tiff', '.webp', '.gif'})


def compute_dhash(image: Image.Image, hash_size: int = 8) -> int:
	'''Compute a 64-bit horizontal gradient difference hash (dHash) for an image.'''
	gray = image.convert('L').resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
	pixels = list(gray.get_flattened_data()) if hasattr(gray, 'get_flattened_data') else list(gray.getdata())
	bits = 0
	row_w = hash_size + 1
	for row in range(hash_size):
		offset = row * row_w
		for col in range(hash_size):
			bits = (bits << 1) | int(pixels[offset + col + 1] > pixels[offset + col])
	return bits


def hamming_distance(h1: int, h2: int) -> int:
	'''Return the Hamming bit distance between two integer perceptual hashes.'''
	return (h1 ^ h2).bit_count()


def _fetch_bytes(url: str) -> bytes:
	'''Fetch raw bytes from a remote thumbnail URL.'''
	req = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
	with urllib.request.urlopen(req, timeout=20) as resp:
		return resp.read()


def find_commons_higher_res_matches(
	commons_site: Any,
	local_path: str | Path,
	*,
	search_queries: Iterable[str] = (),
	categories: Iterable[str] = (),
	max_hamming: int = 10,
	max_candidates: int = 40,
	thumb_width: int = 128,
	cache: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
	'''Find visually matching Wikimedia Commons files with equal or higher resolution.

	Optionally accepts a mutable `cache` dict reused across calls to cache
	category member lists, `imageinfo` metadata, and computed remote dHashes.
	Returns a list of dicts `{title, width, height, hamming, thumburl}` sorted by
	closest visual match (lowest Hamming distance), then highest resolution.
	'''
	with Image.open(local_path) as local_im:
		local_w, local_h = local_im.size
		local_hash = compute_dhash(local_im)
	local_long = max(local_w, local_h)

	cat_cache: dict[str, list[str]] = cache.setdefault('categories', {}) if cache is not None else {}
	info_cache: dict[str, dict[str, Any] | None] = cache.setdefault('imageinfo', {}) if cache is not None else {}
	hash_cache: dict[str, int | None] = cache.setdefault('dhashes', {}) if cache is not None else {}

	cand_titles: list[str] = []
	seen_titles: set[str] = set()

	def _add_title(title: str) -> None:
		if (
			title.startswith('File:')
			and Path(title).suffix.lower() in RASTER_IMAGE_EXTENSIONS
			and title not in seen_titles
			and len(cand_titles) < max_candidates
		):
			seen_titles.add(title)
			cand_titles.append(title)

	for query in search_queries:
		if not query or len(cand_titles) >= max_candidates:
			break
		res = commons_site.simple_request(
			action='query',
			list='search',
			srnamespace='6',
			srsearch=query,
			srlimit=str(min(20, max_candidates)),
		).submit()
		for hit in res.get('query', {}).get('search', []):
			_add_title(hit.get('title', ''))

	for cat in categories:
		if not cat or len(cand_titles) >= max_candidates:
			break
		cat_title = cat if cat.startswith('Category:') else f'Category:{cat}'
		if cat_title in cat_cache:
			members = cat_cache[cat_title]
		else:
			res = commons_site.simple_request(
				action='query',
				list='categorymembers',
				cmtitle=cat_title,
				cmnamespace='6',
				cmlimit=str(min(30, max_candidates)),
			).submit()
			members = [mem.get('title', '') for mem in res.get('query', {}).get('categorymembers', [])]
			cat_cache[cat_title] = members
		for title in members:
			_add_title(title)

	if not cand_titles:
		return []

	def _fetch_imageinfo_pages(titles_chunk: list[str]) -> list[dict[str, Any]]:
		try:
			res = commons_site.simple_request(
				action='query',
				titles='|'.join(titles_chunk),
				prop='imageinfo',
				iiprop='size|url',
				iiurlwidth=str(thumb_width),
			).submit()
			return list(res.get('query', {}).get('pages', {}).values())
		except Exception:
			if len(titles_chunk) <= 1:
				return []
			pages: list[dict[str, Any]] = []
			for single in titles_chunk:
				try:
					res = commons_site.simple_request(
						action='query',
						titles=single,
						prop='imageinfo',
						iiprop='size|url',
						iiurlwidth=str(thumb_width),
					).submit()
					pages.extend(res.get('query', {}).get('pages', {}).values())
				except Exception:
					info_cache[single] = None
			return pages

	uncached_titles = [t for t in cand_titles if t not in info_cache]
	for i in range(0, len(uncached_titles), 25):
		chunk = uncached_titles[i:i + 25]
		returned: set[str] = set()
		for page in _fetch_imageinfo_pages(chunk):
			title = page.get('title', '')
			returned.add(title)
			if 'missing' in page or not page.get('imageinfo'):
				info_cache[title] = None
				continue
			ii = page['imageinfo'][0]
			cw = int(ii.get('width') or 0)
			ch = int(ii.get('height') or 0)
			thumburl = ii.get('thumburl') or ii.get('url') or ''
			if not thumburl:
				info_cache[title] = None
				continue
			info_cache[title] = {
				'title': title,
				'width': cw,
				'height': ch,
				'thumburl': thumburl,
			}
		for title in chunk:
			if title not in returned:
				info_cache[title] = None

	higher_res: list[dict[str, Any]] = []
	for title in cand_titles:
		info = info_cache.get(title)
		if info and max(info['width'], info['height']) >= local_long:
			higher_res.append(info)

	matches: list[dict[str, Any]] = []
	for cand in higher_res:
		title = cand['title']
		if title in hash_cache:
			remote_hash = hash_cache[title]
		else:
			try:
				raw = _fetch_bytes(cand['thumburl'])
				with Image.open(io.BytesIO(raw)) as remote_im:
					remote_hash = compute_dhash(remote_im)
			except Exception:
				remote_hash = None
			hash_cache[title] = remote_hash
		if remote_hash is None:
			continue
		dist = hamming_distance(local_hash, remote_hash)
		if dist <= max_hamming:
			matches.append({
				'title': title,
				'width': cand['width'],
				'height': cand['height'],
				'hamming': dist,
				'thumburl': cand['thumburl'],
			})

	matches.sort(key=lambda m: (m['hamming'], -max(m['width'], m['height'])))
	return matches
