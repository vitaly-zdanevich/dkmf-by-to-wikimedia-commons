'''Create Wikidata items for 4 featured master artworks uploaded in Batches 12 and 14.

Creates complete multilingual Wikidata items (en, be, ru) in one atomic editEntity
request per artwork (P31, P170, P195, P276, P571, P18, P973, and P180 where
applicable), and links each newly created QID into the corresponding Commons
{{Artwork}} template.
'''

import json
import os
from pathlib import Path
import time
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR
from wikidata_ops import get_wikidata_repo


ARTWORKS: list[dict[str, Any]] = [
	{
		'slug': 'zhivopis-portret-molodogo-cheloveka',
		'commons_filename': 'Yehuda Pen - Portrait of a Young Man (1900) - Mogilev Regional Art Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/zhivopis-portret-molodogo-cheloveka',
		'labels': {
			'en': 'Portrait of a Young Man',
			'be': 'Партрэт маладога чалавека',
			'ru': 'Портрет молодого человека',
		},
		'descriptions': {
			'en': 'painting by Yehuda Pen (1900)',
			'be': 'карціна Юдаля Пэна (1900)',
			'ru': 'картина Юделя Пэна (1900)',
		},
		'p31': 'Q3305213',  # painting
		'creator_qid': 'Q1392303',  # Yehuda Pen
		'collection_qid': 'Q3917566',  # Mogilev Regional Art Museum
		'year': 1900,
		'depicts_qid': '',
	},
	{
		'slug': 'graficheskiji-list-zemljanki-v-lesu',
		'commons_filename': 'Ivan Kramskoi - Dugouts in the Forest (1882) - National Art Museum of Belarus.jpg',
		'source_url': 'https://dkmf.by/catalog/graficheskiji-list-zemljanki-v-lesu',
		'labels': {
			'en': 'Dugouts in the Forest',
			'be': 'Зямлянкі ў лесе',
			'ru': 'Землянки в лесу',
		},
		'descriptions': {
			'en': 'watercolor and gouache artwork by Ivan Kramskoi (1882)',
			'be': 'твор Івана Крамскога (1882)',
			'ru': 'произведение Ивана Крамского (1882)',
		},
		'p31': 'Q18761202',  # watercolor painting
		'creator_qid': 'Q207758',  # Ivan Kramskoi
		'collection_qid': 'Q2584571',  # National Art Museum of Belarus
		'year': 1882,
		'depicts_qid': '',
	},
	{
		'slug': 'graficheskiji-list-chertopoloh',
		'commons_filename': 'Ivan Shishkin - Thistle (1870s graphite drawing) - National Art Museum of Belarus.jpg',
		'source_url': 'https://dkmf.by/catalog/graficheskiji-list-chertopoloh',
		'labels': {
			'en': 'Thistle',
			'be': 'Чартапалох',
			'ru': 'Чертополох',
		},
		'descriptions': {
			'en': 'drawing by Ivan Shishkin (1870s)',
			'be': 'малюнак Івана Шышкіна (1870-я)',
			'ru': 'рисунок Ивана Шишкина (1870-е)',
		},
		'p31': 'Q93184',  # drawing
		'creator_qid': 'Q193064',  # Ivan Shishkin
		'collection_qid': 'Q2584571',  # National Art Museum of Belarus
		'year': 1875,
		'depicts_qid': '',
	},
	{
		'slug': 'graficheskiji-list-portret-hudozhnika-ii-levitana',
		'commons_filename': 'Alexei Stepanov - Portrait of the Artist Isaac Levitan (1888) - National Art Museum of Belarus.jpg',
		'source_url': 'https://dkmf.by/catalog/graficheskiji-list-portret-hudozhnika-ii-levitana',
		'labels': {
			'en': 'Portrait of the Artist I. I. Levitan',
			'be': 'Партрэт мастака І. І. Левітана',
			'ru': 'Портрет художника И. И. Левитана',
		},
		'descriptions': {
			'en': 'drawing by Alexei Stepanov (1888)',
			'be': 'малюнак Аляксея Сцяпанава (1888)',
			'ru': 'рисунок Алексея Степанова (1888)',
		},
		'p31': 'Q93184',  # drawing
		'creator_qid': 'Q2834388',  # Alexei Stepanov
		'collection_qid': 'Q2584571',  # National Art Museum of Belarus
		'year': 1888,
		'depicts_qid': 'Q211356',  # Isaac Levitan
	},
]


def _build_claims(repo: Any, commons_site: Any, spec: dict[str, Any]) -> list[dict[str, Any]]:
	'''Construct Pywikibot JSON claim payloads for one artwork item.'''
	import pywikibot

	claims: list[Any] = []
	for prop, target_qid in [
		('P31', spec['p31']),
		('P170', spec['creator_qid']),
		('P195', spec['collection_qid']),
		('P276', spec['collection_qid']),
	]:
		c = pywikibot.Claim(repo, prop)
		c.setTarget(pywikibot.ItemPage(repo, target_qid))
		claims.append(c)

	if spec['depicts_qid']:
		c_dep = pywikibot.Claim(repo, 'P180')
		c_dep.setTarget(pywikibot.ItemPage(repo, spec['depicts_qid']))
		claims.append(c_dep)

	c_date = pywikibot.Claim(repo, 'P571')
	c_date.setTarget(pywikibot.WbTime(year=spec['year']))
	claims.append(c_date)

	c_img = pywikibot.Claim(repo, 'P18')
	c_img.setTarget(pywikibot.FilePage(commons_site, f'File:{spec["commons_filename"]}'))
	claims.append(c_img)

	c_url = pywikibot.Claim(repo, 'P973')
	c_url.setTarget(spec['source_url'])
	claims.append(c_url)

	return [c.toJSON() for c in claims]


def main() -> None:
	'''Create 4 Wikidata artwork items atomically and link QIDs on Commons.'''
	os.environ['PYWIKIBOT_DIR'] = DEFAULT_PYWIKIBOT_DIR
	import pywikibot

	repo = get_wikidata_repo()
	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	receipts_path = Path('wikidata_batch12_14_receipts.json')
	receipts: list[dict[str, Any]] = json.loads(receipts_path.read_text(encoding='utf-8')) if receipts_path.exists() else []
	done = {r['slug']: r for r in receipts}
	summary = 'Create artwork item from State Catalog of the Museum Fund of the Republic of Belarus (dkmf.by)'

	for spec in ARTWORKS:
		slug = spec['slug']
		if slug in done:
			qid = done[slug]['qid']
			print(f'Already created {slug}: {qid}', flush=True)
		else:
			item = pywikibot.ItemPage(repo)
			data: dict[str, Any] = {
				'labels': spec['labels'],
				'descriptions': spec['descriptions'],
				'claims': _build_claims(repo, commons_site, spec),
			}
			item.editEntity(data, summary=summary)
			qid = item.getID()
			receipts.append({
				'slug': slug,
				'qid': qid,
				'commons_filename': spec['commons_filename'],
				'source_url': spec['source_url'],
			})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding='utf-8')
			print(f'CREATED {qid} for {slug}', flush=True)
			time.sleep(1.0)

		# Link |wikidata = QID on Commons Artwork template
		file_page = pywikibot.Page(commons_site, f'File:{spec["commons_filename"]}')
		txt = file_page.text
		if '|wikidata = \n' in txt:
			file_page.text = txt.replace('|wikidata = \n', f'|wikidata = {qid}\n', 1)
			file_page.save(summary=f'Link Wikidata item {qid}', minor=True)
			print(f'LINKED {qid} on Commons: {spec["commons_filename"]}', flush=True)
			time.sleep(0.5)


if __name__ == '__main__':
	main()
