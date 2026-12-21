'''Create and link dedicated Commons categories to Wikidata for Batch 80 periodicals.

Targets:
- Category:Kałośsie (1935–1939) <-> existing Q13030928 (be:Калоссе (часопіс))
- Category:Nioman (1931–1932) <-> new Wikidata item (interwar Belarusian monthly in Vilnia)
- Category:Samapomach (1932–1933) <-> new Wikidata item (interwar Belarusian cooperative journal in Vilnia)

Note: Nasha Zarya (1912-1913) already has existing Category:Nasha zarya linked to Q6966823.

Idempotent and supports `--dry-run`. Writes `press_categories_batch80_receipts.json`.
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
		'cat': 'Kałośsie (1935–1939)',
		'qid': 'Q13030928',
		'parents': ('Belarusian-language magazines', 'Magazines of Poland', 'Vilnius in the 1930s'),
		'summary': 'Create dedicated Commons category for Kałośsie (1935-1939 Vilnia Belarusian literary-scientific journal) linked to Wikidata Q13030928',
	},
	{
		'cat': 'Nioman (1931–1932)',
		'qid': '',
		'create_wd': {
			'labels': {
				'en': 'Nioman (1931–1932 magazine)',
				'be': 'Нёман (часопіс, 1931—1932)',
				'be-tarask': 'Нёман (часопіс, 1931—1932)',
				'ru': 'Нёман (журнал, 1931—1932)',
				'pl': 'Nioman (czasopismo 1931–1932)',
			},
			'descriptions': {
				'en': 'Belarusian literary, artistic and scientific monthly published in Vilnia (1931–1932)',
				'be': 'беларускі літаратурна-мастацка-навуковы месячнік, які выдаваўся ў Вільні ў 1931—1932 гадах',
				'be-tarask': 'беларускі літаратурна-мастацка-навуковы месячнік у Вільні (1931—1932)',
				'ru': 'белорусский литературно-художественно-научный ежемесячник, издававшийся в Вильне в 1931—1932 годах',
			},
			'p31': 'Q41298',
			'p495': 'Q207272',
			'p407': 'Q9091',
		},
		'parents': ('Belarusian-language magazines', 'Magazines of Poland', 'Vilnius in the 1930s'),
		'summary': 'Create dedicated Commons category for Nioman (1931-1932 Vilnia Belarusian monthly) linked to Wikidata',
	},
	{
		'cat': 'Samapomach (1932–1933)',
		'qid': 'Q142862310',
		'create_wd': {
			'labels': {
				'en': 'Samapomach (1932–1933 journal)',
				'be': 'Самапомач (часопіс, 1932—1933)',
				'be-tarask': 'Самапомач (часопіс, 1932—1933)',
				'ru': 'Самапомач (журнал, 1932—1933)',
				'pl': 'Samapomacz (czasopismo 1932–1933)',
			},
			'descriptions': {
				'en': 'Belarusian cooperative and economic periodical published in Vilnia (1932–1933)',
				'be': 'беларускі кааператыўна-гаспадарчы часопіс, які выдаваўся ў Вільні ў 1932—1933 гадах',
				'be-tarask': 'беларускі каапэратыўна-гаспадарчы часопіс у Вільні (1932—1933)',
				'ru': 'белорусский кооперативно-хозяйственный журнал, издававшийся в Вильне в 1932—1933 годах',
			},
			'p31': 'Q41298',
			'p495': 'Q207272',
			'p407': 'Q9091',
		},
		'parents': ('Belarusian-language magazines', 'Magazines of Poland', 'Vilnius in the 1930s'),
		'summary': 'Create dedicated Commons category for Samapomach (1932-1933 Vilnia Belarusian cooperative journal) linked to Wikidata',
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
		summary='Create Wikidata item for historical Belarusian periodical from dkmf.by',
	)
	for prop, target_qid in (('P31', spec['p31']), ('P495', spec['p495']), ('P407', spec['p407'])):
		claim = pywikibot.Claim(repo, prop)
		claim.setTarget(pywikibot.ItemPage(repo, target_qid))
		item.addClaim(claim, summary=f'Add {prop} statement')
	return str(item.getID())


def main() -> None:
	'''Create missing Batch 80 periodical categories and connect them to Wikidata.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	pywikibot.config.usernames['commons']['commons'] = 'Vitaly Zdanevich'
	site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		site.login()

	receipts_path = Path('press_categories_batch80_receipts.json')
	receipts: dict[str, Any] = (
		json.loads(receipts_path.read_text(encoding='utf-8')) if receipts_path.exists() else {}
	)

	# Pass 1: Create all Commons categories first so Batch 80 has zero redlinks
	for spec in CATEGORIES:
		cat_name = spec['cat']
		qid = spec['qid'] or receipts.get(cat_name, {}).get('qid', '')
		if dry_run:
			print(f'DRY-RUN: Category:{cat_name} <-> {qid or "NEW_QID"}')
			continue

		page = pywikibot.Category(site, f'Category:{cat_name}')
		cat_status = receipts.get(cat_name, {}).get('category_status', 'existing')
		if not page.exists():
			parent_lines = '\n'.join(f'[[Category:{p}]]' for p in spec['parents'])
			page.text = f'{{{{Wikidata Infobox}}}}\n\n{parent_lines}\n'
			page.save(summary=spec['summary'])
			cat_status = 'created'
			print(f'CREATED Category:{cat_name}', flush=True)
		receipts.setdefault(cat_name, {})['category_status'] = cat_status
		if qid:
			receipts[cat_name]['qid'] = qid
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

	if dry_run:
		return

	# Pass 2: Create/link Wikidata items
	for spec in CATEGORIES:
		cat_name = spec['cat']
		rec = receipts.get(cat_name, {})
		if rec.get('qid') and rec.get('linked'):
			print(f'ALREADY LINKED: Category:{cat_name} <-> {rec["qid"]}', flush=True)
			continue
		qid = spec['qid'] or rec.get('qid', '')
		if not qid and spec.get('create_wd'):
			qid = _create_magazine_qid(spec['create_wd'])
			rec['qid'] = qid
			receipts[cat_name] = rec
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			print(f'CREATED Wikidata item {qid} for {cat_name}', flush=True)
		elif qid and spec.get('create_wd'):
			# Ensure core P31/P495/P407 statements exist on previously created item
			repo = get_wikidata_repo()
			wd_item = pywikibot.ItemPage(repo, qid)
			wd_item.get()
			for prop, target_qid in (
				('P31', spec['create_wd']['p31']),
				('P495', spec['create_wd']['p495']),
				('P407', spec['create_wd']['p407']),
			):
				if not wd_item.claims.get(prop):
					claim = pywikibot.Claim(repo, prop)
					claim.setTarget(pywikibot.ItemPage(repo, target_qid))
					wd_item.addClaim(claim, summary=f'Add {prop} statement')
					print(f'ADDED {prop}={target_qid} on {qid}', flush=True)

		wd_res = link_commons_category_to_wikidata(qid, cat_name)
		print(f'LINKED Category:{cat_name} <-> {qid}: {wd_res}', flush=True)
		receipts[cat_name] = {**rec, 'qid': qid, 'linked': True, **wd_res}
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
	main()
