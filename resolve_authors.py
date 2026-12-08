'''Resolve every nkhm-rb artist string to verified Wikidata QID, P570 death year, and Commons templates.'''

import json
from pathlib import Path
import re
import time
import urllib.error
import urllib.parse
import urllib.request

from commons_ops import COMMONS_USER_AGENT


def query_variants(raw_name: str) -> list[tuple[str, str]]:
	'''Generate (lang, query) pairs handling Surname First Patronymic order.'''
	cleaned = re.sub(r'\b[А-ЯЁІЎA-Z]\.\s*[А-ЯЁІЎA-Z]\.\s*', '', raw_name)
	cleaned = re.sub(r'\?\.\s*[А-ЯЁІЎA-Z]\.\s*\?\s*', '', cleaned)
	cleaned = re.sub(r'\s+', ' ', cleaned).strip()
	tokens = cleaned.split()
	is_be = any(ch in cleaned for ch in 'ўіЎІ’\'') or cleaned.endswith(('віч', 'евіч', 'авіч'))
	primary_lang = 'be' if is_be else 'ru'
	secondary_lang = 'ru' if primary_lang == 'be' else 'be'

	variants: list[tuple[str, str]] = []
	if len(tokens) == 3:
		surname, first, patr = tokens
		variants.append((primary_lang, f'{first} {patr} {surname}'))
		variants.append((primary_lang, f'{first} {surname}'))
		variants.append((secondary_lang, f'{first} {patr} {surname}'))
	elif len(tokens) == 2:
		surname, first = tokens
		variants.append((primary_lang, f'{first} {surname}'))
		variants.append((secondary_lang, f'{first} {surname}'))
	variants.append((primary_lang, cleaned))
	variants.append((secondary_lang, cleaned))
	return variants


def api_get(host: str, params: dict[str, str]) -> dict:
	'''Execute GET query against Wikimedia/Wikidata API with polite retry on 429.'''
	url = f'https://{host}/w/api.php?' + urllib.parse.urlencode(params)
	for attempt in range(1, 5):
		req = urllib.request.Request(url, headers={'User-Agent': COMMONS_USER_AGENT})
		try:
			with urllib.request.urlopen(req, timeout=20) as resp:
				return json.loads(resp.read().decode('utf-8'))
		except urllib.error.HTTPError as exc:
			if exc.code in (429, 500, 502, 503, 504) and attempt < 4:
				time.sleep(2 ** attempt)
				continue
			raise
	return {}


def extract_year(claims: dict, prop: str) -> int | None:
	'''Extract integer year from a Wikidata time claim (P569/P570).'''
	for claim in claims.get(prop, []):
		dv = claim.get('mainsnak', {}).get('datavalue', {})
		val = dv.get('value', {})
		if isinstance(val, dict) and 'time' in val:
			m = re.match(r'[+-](\d{4})-', val['time'])
			if m:
				return int(m.group(1))
	return None


def main() -> None:
	'''Resolve all distinct authors in downloads/nkhm_zhivopis_raw.json.'''
	all_raw = json.loads(Path('downloads/nkhm_zhivopis_raw.json').read_text(encoding='utf-8'))
	raw_authors = sorted({a.strip() for ex in all_raw for a in (ex.get('Authors') or []) if a and a.strip()})

	name_to_qid: dict[str, str | None] = {}
	for raw_name in raw_authors:
		qid: str | None = None
		for lang, q in query_variants(raw_name):
			time.sleep(0.2)
			res = api_get('www.wikidata.org', {
				'action': 'wbsearchentities',
				'search': q,
				'language': lang,
				'limit': '5',
				'format': 'json',
			})
			hits = res.get('search', [])
			if not hits:
				continue
			chosen = None
			for h in hits:
				desc = (h.get('description') or '').lower()
				if any(k in desc for k in ('paint', 'artist', 'мастак', 'художн', 'жывапіс', 'живопис', 'illustrat', 'portrait', 'графік', 'график')):
					chosen = h
					break
			if not chosen:
				chosen = hits[0]
			qid = chosen['id']
			break
		name_to_qid[raw_name] = qid

	# Batch fetch all resolved QIDs in chunks of 40
	unique_qids = sorted({q for q in name_to_qid.values() if q})
	entities: dict[str, dict] = {}
	for i in range(0, len(unique_qids), 40):
		chunk = unique_qids[i:i + 40]
		res = api_get('www.wikidata.org', {
			'action': 'wbgetentities',
			'ids': '|'.join(chunk),
			'props': 'labels|descriptions|claims|sitelinks',
			'format': 'json',
		})
		entities.update(res.get('entities', {}))

	resolved: dict[str, dict] = {}
	for raw_name, qid in name_to_qid.items():
		if not qid or qid not in entities:
			print(f'UNRESOLVED: {raw_name}')
			resolved[raw_name] = {'raw': raw_name, 'qid': None}
			continue
		ent = entities[qid]
		claims = ent.get('claims', {})
		death_year = extract_year(claims, 'P570')
		birth_year = extract_year(claims, 'P569')
		p373 = claims['P373'][0]['mainsnak'].get('datavalue', {}).get('value', '') if 'P373' in claims else ''
		p1472 = claims['P1472'][0]['mainsnak'].get('datavalue', {}).get('value', '') if 'P1472' in claims else ''
		labels = ent.get('labels', {})
		en_label = labels.get('en', {}).get('value', '')
		be_label = labels.get('be', {}).get('value', '')
		ru_label = labels.get('ru', {}).get('value', '')
		sitelinks = {k: v['title'] for k, v in ent.get('sitelinks', {}).items() if k in ('bewiki', 'be_x_oldwiki', 'ruwiki', 'enwiki', 'plwiki')}
		resolved[raw_name] = {
			'raw': raw_name,
			'qid': qid,
			'en': en_label,
			'be': be_label,
			'ru': ru_label,
			'birth': birth_year,
			'death': death_year,
			'p373': p373,
			'p1472': p1472,
			'sitelinks': sitelinks,
		}
		print(f'{qid:10s} | {str(birth_year):>4s}-{str(death_year):<4s} | p1472={p1472[:26]:26s} | p373={p373[:26]:26s} | {en_label:26s} <= {raw_name}')

	Path('downloads/nkhm_authors.json').write_text(json.dumps(resolved, ensure_ascii=False, indent=2), encoding='utf-8')


if __name__ == '__main__':
	main()
