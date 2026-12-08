'''Survey standout pre-1906 2D public domain candidates on dkmf.by.

Filters to 2D species, prioritizes named Belarusian cities/landmarks, named
authors, paintings, graphics, historical photographs, postcards, and banknotes,
and prints metadata summary so candidates can be visually inspected and checked
for SHA-1 deduplication and legal eligibility.
'''

import json
import sys

from dkmf_client import DkmfClient, parse_exhibit_json


def main() -> None:
	'''Fetch and print high-value 2D exhibit candidates dated <= 1905.'''
	client = DkmfClient()

	queries = [
		('zhivopis_nkhm', {'Specieses': ['zhivopis'], 'Museums': ['nkhm-rb'], 'EndYear': 1925}),
		('zhivopis_nim', {'Specieses': ['zhivopis'], 'Museums': ['nim-rb'], 'EndYear': 1925}),
		('zhivopis_all', {'Specieses': ['zhivopis'], 'EndYear': 1905}),
		('grafika_all', {'Specieses': ['grafika'], 'EndYear': 1905}),
		('fotodokumenti_all', {'Specieses': ['fotodokumenti'], 'EndYear': 1905}),
		('grafika_prikl_polotsk', {'Specieses': ['grafika-prikladnaja'], 'Museums': ['polotckii-muzei-zapovednik'], 'EndYear': 1915}),
		('bonistika_all', {'Specieses': ['bonistika'], 'EndYear': 1905}),
		('dokumenti_all', {'Specieses': ['dokumenti'], 'EndYear': 1905}),
	]

	seen: set[str] = set()
	for label, flt in queries:
		count, exhibits = client.search_exhibits(page=0, filters=flt)
		print(f'\n=== {label} (total={count}) ===')
		pages_to_check = min(3, (count + 11) // 12) if label in ('zhivopis_all', 'fotodokumenti_all', 'grafika_all', 'grafika_prikl_polotsk') else 1
		for pg in range(pages_to_check):
			if pg > 0:
				_, exhibits = client.search_exhibits(page=pg, filters=flt)
			for raw in exhibits:
				rec = parse_exhibit_json(raw)
				if rec.slug in seen or not rec.image_urls:
					continue
				seen.add(rec.slug)
				name = rec.name_ru or rec.name_be
				if 'Марка почтовая' in name:
					continue
				t = rec.creating_times[0] if rec.creating_times else None
				tstr = f'{t.start_year}-{t.end_year}(s={t.is_supposably})' if t else 'NO_DATE'
				print(
					f'  slug={rec.slug} | {rec.species_url} | {tstr} | '
					f'auth={list(rec.authors)} | museum={rec.museum} | '
					f'be={rec.name_be[:45]} | ru={rec.name_ru[:45]}'
				)


if __name__ == '__main__':
	main()
