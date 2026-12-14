'''Create and link dedicated Commons categories to Wikidata for Batch 50 periodicals.

Targets:
- Category:Ziarno (magazine) <-> existing Q9390911 (pl:Ziarno (czasopismo))
- Category:Plon (magazine) <-> new Wikidata item (interwar Polish agricultural magazine)
- Category:Pedagogicheskie Sovety <-> new Wikidata item (Russian Empire pedagogical journal)

Idempotent and supports `--dry-run`. Writes `press_categories_batch50_receipts.json`.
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
		'cat': 'Ziarno (magazine)',
		'qid': 'Q9390911',
		'parents': ('Magazines of Poland', 'Polish-language magazines'),
		'summary': 'Create dedicated Commons category for Ziarno (Polish illustrated weekly, Warsaw) linked to Wikidata Q9390911',
	},
	{
		'cat': 'Plon (magazine)',
		'qid': '',
		'create_wd': {
			'labels': {
				'en': 'Plon (Polish agricultural magazine)',
				'pl': 'Plon (czasopismo rolnicze)',
				'ru': 'Plon (сельскохозяйственный журнал)',
				'be': 'Plon (сельскагаспадарчы часопіс)',
			},
			'descriptions': {
				'en': 'interwar Polish illustrated agricultural magazine published in the Second Polish Republic',
				'pl': 'polskie ilustrowane czasopismo rolnicze okresu międzywojennego',
				'ru': 'польский иллюстрированный сельскохозяйственный журнал межвоенного периода',
				'be': 'польскі ілюстраваны сельскагаспадарчы часопіс міжваеннага перыяду',
			},
			'p31': 'Q41298',
			'p495': 'Q207272',
			'p407': 'Q809',
		},
		'parents': ('Magazines of Poland', 'Polish-language magazines'),
		'summary': 'Create dedicated Commons category for Plon (interwar Polish agricultural magazine) linked to Wikidata',
	},
	{
		'cat': 'Pedagogicheskie Sovety',
		'qid': '',
		'create_wd': {
			'labels': {
				'en': 'Pedagogicheskie Sovety',
				'ru': 'Педагогические советы (журнал)',
				'be': 'Педагагічныя парады (часопіс)',
			},
			'descriptions': {
				'en': 'Russian Empire pedagogical periodical published in the early 20th century',
				'ru': 'российский педагогический журнал начала XX века',
				'be': 'расійскі педагагічны часопіс пачатку XX стагоддзя',
			},
			'p31': 'Q41298',
			'p495': 'Q34266',
			'p407': 'Q7737',
		},
		'parents': ('Magazines of the Russian Empire', 'Russian-language magazines'),
		'summary': 'Create dedicated Commons category for Pedagogicheskie Sovety (1912 Russian Empire journal) linked to Wikidata',
	},
]


def _create_magazine_qid(spec: dict[str, Any]) -> str:
	'''Create a Wikidata item for a historical periodical and return its new QID.'''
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
	'''Create missing Batch 50 periodical categories and connect them to Wikidata.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		site.login()

	receipts_path = Path('press_categories_batch50_receipts.json')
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
		if not page.exists():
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
