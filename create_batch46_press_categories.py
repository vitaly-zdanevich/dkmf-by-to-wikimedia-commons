'''Create and link dedicated Commons categories to Wikidata for Batch 46 periodicals.

Ensures every periodical uploaded in Batch 46 has a dedicated Commons category
connected to its Wikidata item (`P373` and `commonswiki` sitelink) with
`{{Wikidata Infobox}}`:
- Category:Zaranka (magazine) <-> Q18667431
- Category:Praleski (magazine) <-> Q18690089
- Category:Kraj (Saint Petersburg) <-> Q4042338
- Category:Russkaya Mysl <-> Q15628820 (adds missing commonswiki sitelink)
- Category:Novoye Slovo (1909-1914) <-> newly created Wikidata item

Idempotent and supports `--dry-run`. Writes `press_categories_batch46_receipts.json`.
'''

import json
import os
from pathlib import Path
import sys
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR
from wikidata_ops import get_wikidata_repo, link_commons_category_to_wikidata


CATEGORIES: list[dict[str, Any]] = [
	{
		'cat': 'Zaranka (magazine)',
		'qid': 'Q18667431',
		'parents': ('Magazines of Belarus', 'Magazines of Poland'),
		'summary': 'Create dedicated Commons category for Zaranka (1927-1931 Belarusian magazine) linked to Wikidata Q18667431',
	},
	{
		'cat': 'Praleski (magazine)',
		'qid': 'Q18690089',
		'parents': ('Magazines of Belarus', 'Magazines of Poland'),
		'summary': 'Create dedicated Commons category for Praleski (1934-1939 Belarusian magazine) linked to Wikidata Q18690089',
	},
	{
		'cat': 'Kraj (Saint Petersburg)',
		'qid': 'Q4042338',
		'parents': ('Newspapers of the Russian Empire', 'Magazines of Poland'),
		'summary': 'Create dedicated Commons category for Kraj (1882-1909 Polish weekly in Saint Petersburg) linked to Wikidata Q4042338',
	},
	{
		'cat': 'Russkaya Mysl',
		'qid': 'Q15628820',
		'parents': (),
		'existing_only': True,
		'summary': 'Link existing Category:Russkaya Mysl to Wikidata Q15628820',
	},
	{
		'cat': 'Novoye Slovo (1909-1914)',
		'qid': 'Q142566091',
		'create_wd': {
			'labels': {
				'en': 'Novoye Slovo (1909-1914)',
				'ru': 'Новое слово (журнал, 1909—1914)',
				'be': 'Новае слова (часопіс, 1909—1914)',
			},
			'descriptions': {
				'en': 'Russian literary monthly magazine published in Saint Petersburg (1909-1914)',
				'ru': 'российский ежемесячный литературный журнал, издававшийся в Санкт-Петербурге (1909—1914)',
				'be': 'расійскі штомесячны літаратурны часопіс, які выдаваўся ў Санкт-Пецярбургу (1909—1914)',
			},
			'p31': 'Q41298',
			'p495': 'Q34266',
			'p407': 'Q7737',
		},
		'parents': ('Magazines of the Russian Empire',),
		'summary': 'Create dedicated Commons category for Novoye Slovo (1909-1914 Saint Petersburg magazine) linked to Wikidata',
	},
]


def _create_magazine_qid(spec: dict[str, Any]) -> str:
	'''Create a Wikidata item for a periodical and return its new QID.'''
	import pywikibot

	repo = get_wikidata_repo()
	item = pywikibot.ItemPage(repo)
	item.editEntity(
		{
			'labels': spec['labels'],
			'descriptions': spec['descriptions'],
		},
		summary='Create Wikidata item for historical periodical from dkmf.by',
	)
	for prop, target_qid in (('P31', spec['p31']), ('P495', spec['p495']), ('P407', spec['p407'])):
		claim = pywikibot.Claim(repo, prop)
		claim.setTarget(pywikibot.ItemPage(repo, target_qid))
		item.addClaim(claim, summary=f'Add {prop} statement')
	return str(item.getID())


def main() -> None:
	'''Create missing Batch 46 periodical categories and connect them to Wikidata.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		site.login()

	receipts_path = Path('press_categories_batch46_receipts.json')
	receipts: dict[str, Any] = (
		json.loads(receipts_path.read_text(encoding='utf-8')) if receipts_path.exists() else {}
	)

	for spec in CATEGORIES:
		cat_name = spec['cat']
		qid = spec['qid'] or receipts.get(cat_name, {}).get('qid', '')
		if dry_run:
			print(f'DRY-RUN: Category:{cat_name} <-> {qid or "NEW_QID"}')
			continue

		if not qid and spec.get('create_wd'):
			qid = _create_magazine_qid(spec['create_wd'])
			print(f'CREATED Wikidata item {qid} for {cat_name}', flush=True)

		page = pywikibot.Category(site, f'Category:{cat_name}')
		cat_status = 'existing'
		if not page.exists() and not spec.get('existing_only'):
			parent_lines = '\n'.join(f'[[Category:{p}]]' for p in spec['parents'])
			page.text = f'{{{{Wikidata Infobox}}}}\n\n{parent_lines}\n'
			page.save(summary=spec['summary'])
			cat_status = 'created'
			print(f'CREATED Category:{cat_name}', flush=True)

		wd_res = link_commons_category_to_wikidata(qid, cat_name)
		print(f'LINKED Category:{cat_name} <-> {qid}: {wd_res}', flush=True)
		receipts[cat_name] = {'qid': qid, 'category_status': cat_status, **wd_res}
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
	main()
