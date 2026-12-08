'''Wikimedia Commons deduplication, naming, description rendering, and uploads.

All Wikimedia API calls use direct connections (no VPN) with an explicit
User-Agent and retry backoff. SHA-1 deduplication queries MediaWiki's
`allimages` API before any upload.
'''

from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import time
from typing import Any
import urllib.error
import urllib.parse
import urllib.request

from dkmf_client import ExhibitRecord
from rights import RightsDecision


COMMONS_API_URL = 'https://commons.wikimedia.org/w/api.php'
COMMONS_USER_AGENT = 'dkmf-commons-uploader/1.0 (https://commons.wikimedia.org/wiki/Category:State_Catalog_of_the_Museum_Fund_of_the_Republic_of_Belarus)'
DKMF_COMMON_CATEGORY = 'State Catalog of the Museum Fund of the Republic of Belarus'
DEFAULT_PYWIKIBOT_DIR = '/home/vitaly/.pywikibot'
ILLEGAL_TITLE_CHARS_RE = re.compile(r'[\x00-\x1f\x7f\ufffd#<>\[\]|{}:/\\?*"\']')
QUERY_LIKE_BLACKLIST_RE = re.compile(r'.*[?&]+[^=]+=[^&]+.*')
MAX_FILENAME_UTF8_BYTES = 235
RETRYABLE_STATUS_CODES = frozenset({429, 500, 502, 503, 504})


@dataclass(frozen=True)
class UploadSpec:
	'''Complete specification for uploading one verified dkmf.by image to Commons.'''

	record: ExhibitRecord
	image_url: str
	filename: str
	wikitext: str
	rights: RightsDecision
	categories: tuple[str, ...]
	edit_summary: str


def escape_wikitext_value(text: str) -> str:
	'''Escape literal catalog punctuation that could break template syntax.'''
	cleaned = re.sub(r'\s+', ' ', text).strip()
	cleaned = cleaned.replace('{{', '<nowiki>{{</nowiki>').replace('}}', '<nowiki>}}</nowiki>')
	cleaned = cleaned.replace('|', '{{!}}')
	return cleaned


def sanitize_commons_filename(name: str) -> str:
	'''Sanitize a Commons filename to obey MediaWiki title and blacklist rules.'''
	cleaned = name.replace('«', '').replace('»', '').replace('“', '').replace('”', '')
	cleaned = ILLEGAL_TITLE_CHARS_RE.sub(' ', cleaned)
	cleaned = re.sub(r'\s+', ' ', cleaned).strip(' ._-')
	if QUERY_LIKE_BLACKLIST_RE.match(cleaned):
		cleaned = cleaned.replace('=', '-')
	return cleaned


def build_descriptive_filename(
	base_title: str,
	*,
	author: str = '',
	year_label: str = '',
	museum_short: str = '',
	part_index: int | None = None,
	total_parts: int = 1,
	extension: str = 'jpg',
) -> str:
	'''Construct a descriptive Commons filename within MediaWiki byte limits.'''
	parts: list[str] = []
	if author:
		parts.append(author)
	parts.append(base_title)
	if year_label:
		parts.append(f'({year_label})')
	if museum_short:
		parts.append(f'- {museum_short}')
	if part_index is not None and total_parts > 1:
		parts.append(f'- {part_index:02d}')

	ext = extension.lstrip('.').lower() or 'jpg'
	raw_stem = ' '.join(p for p in parts if p)
	stem = sanitize_commons_filename(raw_stem)
	suffix = f'.{ext}'

	encoded_suffix = suffix.encode('utf-8')
	max_stem_bytes = MAX_FILENAME_UTF8_BYTES - len(encoded_suffix)
	encoded_stem = stem.encode('utf-8')
	if len(encoded_stem) > max_stem_bytes:
		truncated = encoded_stem[:max_stem_bytes].decode('utf-8', 'ignore').rstrip(' ._-')
		stem = truncated
	return f'{stem}{suffix}'


def parse_allimages_sha1_response(payload: Any, expected_sha1: str) -> list[str]:
	'''Validate MediaWiki allimages JSON; only a complete empty list proves absence.'''
	if not isinstance(payload, dict):
		raise ValueError('Invalid Commons allimages response: expected JSON object')
	if 'error' in payload or 'errors' in payload:
		raise ValueError(f"Commons API error: {payload.get('error', payload.get('errors'))}")
	query = payload.get('query')
	if not isinstance(query, dict) or not isinstance(query.get('allimages'), list):
		raise ValueError('Invalid Commons allimages response: missing query.allimages list')
	items = query['allimages']
	if not items and 'continue' in payload:
		raise ValueError('Incomplete Commons allimages response: empty list with continue')

	titles: list[str] = []
	for item in items:
		if not isinstance(item, dict):
			raise ValueError('Invalid Commons allimages item: expected dict')
		sha1 = str(item.get('sha1', '')).lower()
		if sha1 != expected_sha1.lower():
			raise ValueError(f'Unexpected SHA-1 in Commons response: {sha1} != {expected_sha1}')
		title = str(item.get('title', '')).strip()
		if not title:
			raise ValueError('Invalid Commons allimages item: missing title')
		titles.append(title)
	return titles


def check_commons_sha1(
	sha1_hex: str,
	*,
	api_url: str = COMMONS_API_URL,
	user_agent: str = COMMONS_USER_AGENT,
	max_attempts: int = 5,
	timeout: int = 20,
) -> list[str]:
	'''Query Wikimedia Commons API for existing files with the exact SHA-1 digest.'''
	params = {
		'action': 'query',
		'list': 'allimages',
		'aisha1': sha1_hex.lower(),
		'aiprop': 'sha1|size|url',
		'ailimit': '10',
		'maxlag': '5',
		'format': 'json',
	}
	url = f'{api_url}?{urllib.parse.urlencode(params)}'
	last_error: Exception | None = None

	for attempt in range(1, max_attempts + 1):
		req = urllib.request.Request(url, headers={'User-Agent': user_agent})
		try:
			with urllib.request.urlopen(req, timeout=timeout) as resp:
				payload = json.loads(resp.read().decode('utf-8'))
			return parse_allimages_sha1_response(payload, sha1_hex)
		except urllib.error.HTTPError as exc:
			last_error = exc
			if exc.code not in RETRYABLE_STATUS_CODES or attempt == max_attempts:
				raise
		except (urllib.error.URLError, TimeoutError, ValueError, OSError) as exc:
			last_error = exc
			if attempt == max_attempts:
				raise
		time.sleep(2 ** attempt)
	assert last_error is not None
	raise last_error


def format_dimensions(record: ExhibitRecord) -> str:
	'''Format physical dimensions from dkmf.by fields (length x height x width).'''
	unit = record.points_string or 'cm'
	dims: list[str] = []
	if record.height is not None:
		dims.append(f'height: {record.height:g} {unit}')
	if record.length is not None:
		dims.append(f'length/width: {record.length:g} {unit}')
	if record.width is not None:
		dims.append(f'depth: {record.width:g} {unit}')
	return '; '.join(dims)


def build_commons_wikitext(
	record: ExhibitRecord,
	rights: RightsDecision,
	*,
	description_en: str,
	description_be: str = '',
	description_ru: str = '',
	author_wikitext: str = '',
	date_wikitext: str = '',
	categories: tuple[str, ...] = (),
	image_url: str = '',
	extra_fields: dict[str, str] | None = None,
	use_artwork_template: bool = False,
	institution_template: str = '',
	wikidata_qid: str = '',
) -> str:
	'''Build full Commons file description wikitext preserving all dkmf.by metadata.'''
	be_desc = description_be or record.summary_be or record.name_be
	ru_desc = description_ru or record.summary_ru or record.name_ru

	meta_lines: list[str] = []
	if record.name_be:
		meta_lines.append(f"* '''Назва (be):''' {escape_wikitext_value(record.name_be)}")
	if record.name_ru and record.name_ru != record.name_be:
		meta_lines.append(f"* '''Название (ru):''' {escape_wikitext_value(record.name_ru)}")
	if record.museum:
		meta_lines.append(f"* '''Музей / Museum:''' {escape_wikitext_value(record.museum)}")
	if record.type_name:
		meta_lines.append(f"* '''Тып крыніцы / Type:''' {escape_wikitext_value(record.type_name)}")
	if record.species_be or record.species_ru:
		sp_text = ' / '.join(dict.fromkeys(x for x in (record.species_be, record.species_ru) if x))
		meta_lines.append(f"* '''Від / Species:''' {escape_wikitext_value(sp_text)}")
	if record.shape_be or record.shape_ru:
		sh_text = ' / '.join(dict.fromkeys(x for x in (record.shape_be, record.shape_ru) if x))
		meta_lines.append(f"* '''Разнавіднасць / Form:''' {escape_wikitext_value(sh_text)}")
	if record.authors:
		meta_lines.append(f"* '''Аўтары / Authors:''' {escape_wikitext_value('; '.join(record.authors))}")
	if record.materials:
		meta_lines.append(f"* '''Матэрыялы / Materials:''' {escape_wikitext_value(', '.join(record.materials))}")
	if record.technologies:
		meta_lines.append(f"* '''Тэхналогія / Technique:''' {escape_wikitext_value(', '.join(record.technologies))}")
	if record.place_string:
		meta_lines.append(f"* '''Месца / Place:''' {escape_wikitext_value(record.place_string)}")
	if record.creating_times:
		periods = '; '.join(t.period_string for t in record.creating_times if t.period_string)
		if periods:
			meta_lines.append(f"* '''Перыяд стварэння / Date:''' {escape_wikitext_value(periods)}")
	dims = format_dimensions(record)
	if dims:
		meta_lines.append(f"* '''Памеры / Dimensions:''' {escape_wikitext_value(dims)}")
	if record.state_be or record.state_ru:
		st_text = record.state_be or record.state_ru
		meta_lines.append(f"* '''Стан / Condition:''' {escape_wikitext_value(st_text)}")
	if record.additional_be or record.additional_ru:
		add_text = record.additional_be or record.additional_ru
		meta_lines.append(f"* '''Дадаткова / Notes:''' {escape_wikitext_value(add_text)}")
	if record.exhibit_id:
		meta_lines.append(f"* '''DKMF ID:''' <code>{escape_wikitext_value(record.exhibit_id)}</code>")

	desc_blocks: list[str] = []
	if description_en:
		desc_blocks.append(f'{{{{en|1={escape_wikitext_value(description_en)}}}}}')
	if be_desc:
		desc_blocks.append(f'{{{{be|1={escape_wikitext_value(be_desc)}}}}}')
	if ru_desc:
		desc_blocks.append(f'{{{{ru|1={escape_wikitext_value(ru_desc)}}}}}')
	if meta_lines:
		desc_blocks.append('\n'.join(meta_lines))

	full_description = '\n'.join(desc_blocks)
	source_line = f'[{record.detail_url} State Catalog of the Museum Fund of the Republic of Belarus (dkmf.by)]'
	if image_url:
		source_line += f' ([{image_url} original image])'

	effective_date = date_wikitext or (
		record.creating_times[0].period_string if record.creating_times else ''
	)
	effective_author = author_wikitext or (
		'; '.join(record.authors) if record.authors else '{{unknown|author}}'
	)

	if use_artwork_template:
		medium_parts = list(record.materials) + list(record.technologies)
		medium_text = escape_wikitext_value(', '.join(medium_parts))
		title_text = escape_wikitext_value(record.name_be or record.name_ru)
		lines = [
			'== {{int:filedesc}} ==',
			'{{Artwork',
			f'|artist = {effective_author}',
			f'|title = {{{{title|be={escape_wikitext_value(record.name_be)}|ru={escape_wikitext_value(record.name_ru)}}}}}' if (record.name_be and record.name_ru) else f'|title = {title_text}',
			f'|description = {full_description}',
			f'|date = {effective_date}',
			f'|medium = {medium_text}',
			f'|dimensions = {escape_wikitext_value(dims)}',
			f'|institution = {institution_template or escape_wikitext_value(record.museum)}',
			f'|source = {source_line}',
			f'|wikidata = {wikidata_qid}',
			'}}',
		]
	else:
		other_fields_text = ''
		if extra_fields:
			other_fields_text = '\n'.join(
				f'{{{{Information field|name={k}|value={v}}}}}'
				for k, v in extra_fields.items()
			)
		lines = [
			'== {{int:filedesc}} ==',
			'{{Information',
			f'|description = {full_description}',
			f'|date = {effective_date}',
			f'|source = {source_line}',
			f'|author = {effective_author}',
			'|permission = ',
			'|other versions = ',
			f'|other fields = {other_fields_text}',
			'}}',
		]

	lines.extend([
		'',
		'== {{int:license-header}} ==',
		rights.license_wikitext,
		'',
	])

	final_categories: list[str] = []
	for cat in list(categories) + [DKMF_COMMON_CATEGORY]:
		cleaned_cat = cat.strip()
		if cleaned_cat.startswith('Category:'):
			cleaned_cat = cleaned_cat[len('Category:'):]
		if cleaned_cat and cleaned_cat not in final_categories:
			final_categories.append(cleaned_cat)

	for cat in final_categories:
		lines.append(f'[[Category:{cat}]]')

	return '\n'.join(lines) + '\n'


def add_category_to_wikitext(wikitext: str, category: str = DKMF_COMMON_CATEGORY) -> tuple[str, bool]:
	'''Append [[Category:...]] idempotently if not already present in wikitext.'''
	normalized = category.strip()
	if normalized.startswith('Category:'):
		normalized = normalized[len('Category:'):]
	pattern = re.compile(
		r'\[\[\s*(?:Category|Категория|Катэгорыя)\s*:\s*'
		+ re.escape(normalized).replace(r'\ ', r'[ _]+')
		+ r'\s*(?:\|[^\]]*)?\]\]',
		re.IGNORECASE,
	)
	if pattern.search(wikitext):
		return wikitext, False
	trimmed = wikitext.rstrip('\n')
	return f'{trimmed}\n[[Category:{normalized}]]\n', True


def upload_to_commons(
	local_path: Path,
	target_filename: str,
	wikitext: str,
	summary: str,
	*,
	pywikibot_dir: str = DEFAULT_PYWIKIBOT_DIR,
) -> dict[str, Any]:
	'''Upload a verified file to Wikimedia Commons via Pywikibot and verify SHA-1.'''
	os.environ['PYWIKIBOT_DIR'] = pywikibot_dir
	import pywikibot

	site = pywikibot.Site('commons', 'commons')
	site.login()

	file_page = pywikibot.FilePage(site, f'File:{target_filename}')
	if file_page.exists():
		raise FileExistsError(f'Target Commons file already exists: File:{target_filename}')

	uploaded = site.upload(
		file_page,
		source_filename=str(local_path),
		comment=summary,
		text=wikitext,
		ignore_warnings=False,
		report_success=True,
	)
	if not uploaded:
		raise RuntimeError(f'Commons upload returned False for File:{target_filename}')

	# Post-upload readback verification
	refreshed = pywikibot.FilePage(site, f'File:{target_filename}')
	info = refreshed.latest_file_info
	return {
		'title': refreshed.title(),
		'sha1': info.sha1,
		'size': info.size,
		'url': refreshed.full_url(),
	}
