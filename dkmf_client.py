'''Client for querying and archiving exhibit metadata and images from dkmf.by.

This module talks directly to the public JSON API and HTML detail pages of the
State Catalog of the Museum Fund of the Republic of Belarus (https://dkmf.by).
It preserves both Belarusian and Russian metadata fields and all gallery image
URLs hosted on cdn.dkmf.by.
'''

from dataclasses import dataclass, field
import hashlib
import json
from pathlib import Path
import re
import time
from typing import Any
import urllib.error
import urllib.parse
import urllib.request


BASE_URL = 'https://dkmf.by'
CATALOG_API_URL = f'{BASE_URL}/catalog/getexhibits'
DEFAULT_USER_AGENT = 'dkmf-commons-uploader/1.0 (https://commons.wikimedia.org/wiki/Category:State_Catalog_of_the_Museum_Fund_of_the_Republic_of_Belarus)'
RETRYABLE_STATUS_CODES = frozenset({429, 500, 502, 503, 504})
CATALOG_CDN_IMAGE_RE = re.compile(r'https://cdn\.dkmf\.by/Catalog/[^"\'\s<>)]+', re.IGNORECASE)
TITLE_TAG_RE = re.compile(r'<h1[^>]*>(.*?)</h1>', re.IGNORECASE | re.DOTALL)
TAG_STRIP_RE = re.compile(r'<[^>]+>')


@dataclass(frozen=True)
class CreatingTime:
	'''Normalized creation-time interval from a dkmf.by exhibit record.'''

	start_year: int | None
	end_year: int | None
	is_supposably: bool
	period_string: str


@dataclass(frozen=True)
class ExhibitRecord:
	'''Structured bilingual metadata and image URLs for one dkmf.by exhibit.'''

	exhibit_id: str
	slug: str
	detail_url: str
	name_ru: str
	name_be: str
	museum: str
	type_name: str
	species_url: str
	species_ru: str
	species_be: str
	shape_ru: str
	shape_be: str
	authors: tuple[str, ...]
	materials: tuple[str, ...]
	technologies: tuple[str, ...]
	country: str
	place: str
	place_string: str
	latitude: float | None
	longitude: float | None
	width: float | None
	height: float | None
	length: float | None
	points_string: str
	summary_ru: str
	summary_be: str
	state_ru: str
	state_be: str
	additional_ru: str
	additional_be: str
	creating_times: tuple[CreatingTime, ...]
	image_urls: tuple[str, ...] = field(default_factory=tuple)
	raw_json: dict[str, Any] = field(default_factory=dict)


def _clean_text(value: Any) -> str:
	'''Collapse whitespace and coerce optional JSON values to clean strings.'''
	if value is None:
		return ''
	return re.sub(r'\s+', ' ', str(value)).strip()


def _clean_list(values: Any) -> tuple[str, ...]:
	'''Normalize a list of strings while removing empty items and duplicates.'''
	if not isinstance(values, list):
		return ()
	seen: list[str] = []
	for item in values:
		cleaned = _clean_text(item)
		if cleaned and cleaned not in seen:
			seen.append(cleaned)
	return tuple(seen)


def _to_float_or_none(value: Any) -> float | None:
	'''Convert a numeric value to float, treating zero/missing as None.'''
	if value is None:
		return None
	try:
		parsed = float(value)
	except (TypeError, ValueError):
		return None
	return parsed if parsed != 0.0 else None


def _to_int_or_none(value: Any) -> int | None:
	'''Convert an integer year value, treating non-positive or missing as None.'''
	if value is None:
		return None
	try:
		parsed = int(value)
	except (TypeError, ValueError):
		return None
	return parsed if parsed > 0 else None


def extract_detail_image_urls(html: str) -> tuple[str, ...]:
	'''Extract all unique full-resolution cdn.dkmf.by/Catalog image URLs from HTML.'''
	urls: list[str] = []
	for match in CATALOG_CDN_IMAGE_RE.findall(html):
		cleaned = match.rstrip(').,;')
		if cleaned and cleaned not in urls:
			urls.append(cleaned)
	return tuple(urls)


def parse_exhibit_json(
	raw: dict[str, Any],
	extra_image_urls: tuple[str, ...] = (),
) -> ExhibitRecord:
	'''Parse one exhibit object returned by PUT /catalog/getexhibits.'''
	slug = _clean_text(raw.get('Url'))
	detail_path = _clean_text(raw.get('DetailUrl')) or (f'/catalog/{slug}' if slug else '')
	detail_url = urllib.parse.urljoin(BASE_URL, detail_path) if detail_path else BASE_URL

	shape = raw.get('Shape') or {}
	species = shape.get('Species') or {}

	times: list[CreatingTime] = []
	for item in raw.get('CreatingTimes') or []:
		if not isinstance(item, dict):
			continue
		times.append(
			CreatingTime(
				start_year=_to_int_or_none(item.get('StartYear')),
				end_year=_to_int_or_none(item.get('EndYear')),
				is_supposably=bool(item.get('IsSupposably')),
				period_string=_clean_text(item.get('PeriodString')),
			)
		)

	images: list[str] = []
	primary_image = _clean_text((raw.get('Image') or {}).get('Path'))
	if primary_image:
		images.append(primary_image)
	for url in extra_image_urls:
		cleaned = _clean_text(url)
		if cleaned and cleaned not in images:
			images.append(cleaned)

	return ExhibitRecord(
		exhibit_id=_clean_text(raw.get('Id')),
		slug=slug,
		detail_url=detail_url,
		name_ru=_clean_text(raw.get('Name')),
		name_be=_clean_text(raw.get('NameBe')),
		museum=_clean_text(raw.get('Museum')),
		type_name=_clean_text(species.get('TypeName')),
		species_url=_clean_text(species.get('Url')).lower(),
		species_ru=_clean_text(species.get('Name')),
		species_be=_clean_text(species.get('NameBe')),
		shape_ru=_clean_text(shape.get('Name')),
		shape_be=_clean_text(shape.get('NameBe')),
		authors=_clean_list(raw.get('Authors')),
		materials=_clean_list(raw.get('Materials')),
		technologies=_clean_list(raw.get('Technologies')),
		country=_clean_text(raw.get('Country')),
		place=_clean_text(raw.get('Place')),
		place_string=_clean_text(raw.get('PlaceString')).rstrip(', '),
		latitude=_to_float_or_none(raw.get('Latitude')),
		longitude=_to_float_or_none(raw.get('Longitude')),
		width=_to_float_or_none(raw.get('Width')),
		height=_to_float_or_none(raw.get('Height')),
		length=_to_float_or_none(raw.get('Length')),
		points_string=_clean_text(raw.get('PointsString')),
		summary_ru=_clean_text(raw.get('Summary')),
		summary_be=_clean_text(raw.get('SummaryBe')),
		state_ru=_clean_text(raw.get('State')),
		state_be=_clean_text(raw.get('StateBe')),
		additional_ru=_clean_text(raw.get('Additional')),
		additional_be=_clean_text(raw.get('AdditionalBe')),
		creating_times=tuple(times),
		image_urls=tuple(images),
		raw_json=raw,
	)


class DkmfClient:
	'''HTTP client for reading dkmf.by catalog endpoints and downloading images.'''

	def __init__(
		self,
		user_agent: str = DEFAULT_USER_AGENT,
		timeout: int = 25,
		max_attempts: int = 4,
	) -> None:
		'''Initialize the client with polite retries and explicit timeouts.'''
		self.user_agent = user_agent
		self.timeout = timeout
		self.max_attempts = max_attempts

	def _request_bytes(
		self,
		url: str,
		method: str = 'GET',
		json_body: dict[str, Any] | None = None,
	) -> bytes:
		'''Execute an HTTP request with bounded retries on transient failures.'''
		safe_url = urllib.parse.quote(url, safe=':/?&=%#+-_.~')
		data = None
		headers = {'User-Agent': self.user_agent}
		if json_body is not None:
			data = json.dumps(json_body).encode('utf-8')
			headers['Content-Type'] = 'application/json'

		last_error: Exception | None = None
		for attempt in range(1, self.max_attempts + 1):
			req = urllib.request.Request(safe_url, data=data, method=method, headers=headers)
			try:
				with urllib.request.urlopen(req, timeout=self.timeout) as resp:
					return resp.read()
			except urllib.error.HTTPError as exc:
				last_error = exc
				if exc.code not in RETRYABLE_STATUS_CODES or attempt == self.max_attempts:
					raise
			except (urllib.error.URLError, TimeoutError, OSError) as exc:
				last_error = exc
				if attempt == self.max_attempts:
					raise
			time.sleep(2 ** (attempt - 1))
		assert last_error is not None
		raise last_error

	def search_exhibits(
		self,
		page: int = 0,
		filters: dict[str, Any] | None = None,
	) -> tuple[int, list[dict[str, Any]]]:
		'''Query PUT /catalog/getexhibits and return (total_count, exhibits_list).'''
		payload = {
			'page': page,
			'filters': filters or {},
			'noskip': False,
		}
		raw = self._request_bytes(CATALOG_API_URL, method='PUT', json_body=payload)
		parsed = json.loads(raw.decode('utf-8', 'replace'))
		if not isinstance(parsed, dict) or not isinstance(parsed.get('Exhibits'), list):
			raise ValueError('Invalid dkmf.by getexhibits response structure')
		return int(parsed.get('Count', 0)), parsed['Exhibits']

	def fetch_detail_html(self, detail_url: str) -> str:
		'''Fetch the HTML detail page for an exhibit to discover all gallery images.'''
		raw = self._request_bytes(detail_url, method='GET')
		return raw.decode('utf-8', 'replace')

	def fetch_full_exhibit(self, raw_exhibit: dict[str, Any]) -> tuple[ExhibitRecord, str]:
		'''Parse an exhibit and augment its image list from its HTML detail page.'''
		prelim = parse_exhibit_json(raw_exhibit)
		detail_html = self.fetch_detail_html(prelim.detail_url)
		extra_images = extract_detail_image_urls(detail_html)
		return parse_exhibit_json(raw_exhibit, extra_image_urls=extra_images), detail_html

	def download_image(self, image_url: str, destination: Path) -> tuple[bytes, str, str]:
		'''Download an image unchanged and return (bytes, sha1_hex, sha256_hex).'''
		payload = self._request_bytes(image_url, method='GET')
		destination.parent.mkdir(parents=True, exist_ok=True)
		destination.write_bytes(payload)
		sha1_hex = hashlib.sha1(payload).hexdigest()
		sha256_hex = hashlib.sha256(payload).hexdigest()
		return payload, sha1_hex, sha256_hex
