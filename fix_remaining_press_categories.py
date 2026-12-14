'''Create, link to Wikidata, and assign dedicated Commons categories for 5 earlier uploaded magazines.

Targets:
- Category:Golos Tserkvi (1912—1918) <-> existing Q16512641 (assign to Golos Tserkvi No. 6 cover)
- Category:Izvestiya TsK KPSS <-> existing Q109287127 (create cat, link WD, assign to 1929 No. 7 cover)
- Category:Chitalnya Narodnoy Shkoly <-> new Wikidata item (create cat & QID, add P18, assign to 1899 cover)
- Category:Ves Mir (1910-1918 magazine) <-> new Wikidata item (create cat & QID, add P18, assign to 1913 cover)
- Category:Torfyanoye Delo <-> new Wikidata item (create cat & QID, add P18, assign to 1928 cover)

Idempotent and supports `--dry-run`. Writes `press_categories_fix_receipts.json`.
'''

import json
import os
from pathlib import Path
import sys
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR
from wikidata_ops import (
	add_image_to_wikidata_item,
	get_wikidata_repo,
	link_commons_category_to_wikidata,
)


TARGETS: list[dict[str, Any]] = [
	{
		'cat': 'Golos Tserkvi (1912—1918)',
		'qid': 'Q16512641',
		'existing_only': True,
		'parents': (),
		'file': 'File:Golos Tserkvi Orthodox monthly journal No. 6 cover (June 1914) - Klichau Museum.jpg',
		'extra_file_cats': (),
		'source_url': 'https://dkmf.by/catalog/zhurnal-golos-tcerkvi',
		'summary': 'Categorize Golos Tserkvi 1914 cover in dedicated Wikidata-linked Category:Golos Tserkvi (1912—1918)',
	},
	{
		'cat': 'Izvestiya TsK KPSS',
		'qid': 'Q109287127',
		'parents': ('Magazines of the Soviet Union', 'Russian-language magazines'),
		'file': 'File:Izvestiya Central Committee of the AUCP(b) journal No. 7(266) cover (20 March 1929) - Dzyarzhynsk Museum.jpg',
		'extra_file_cats': (),
		'source_url': 'https://dkmf.by/catalog/zhurnal-partii-b',
		'summary': 'Create and assign dedicated Wikidata-linked Category:Izvestiya TsK KPSS (Q109287127)',
	},
	{
		'cat': 'Chitalnya Narodnoy Shkoly',
		'qid': '',
		'create_wd': {
			'labels': {
				'en': 'Chitalnya Narodnoy Shkoly',
				'ru': 'Читальня народной школы',
				'be': 'Чытальня народнай школы',
			},
			'descriptions': {
				'en': 'Russian Empire illustrated educational literary magazine published in Saint Petersburg (1888-1917)',
				'ru': 'российский иллюстрированный образовательный и литературный журнал, издававшийся в Санкт-Петербурге (1888—1917)',
				'be': 'расійскі ілюстраваны адукацыйна-літаратурны часопіс, які выдаваўся ў Санкт-Пецярбургу (1888—1917)',
			},
			'p31': 'Q41298',
			'p495': 'Q34266',
			'p407': 'Q7737',
		},
		'parents': ('Magazines of the Russian Empire', 'Russian-language magazines'),
		'file': 'File:Chitalnya Narodnoy Shkoly magazine cover Kazhetsya (1899) - National Historical Museum of Belarus.jpg',
		'extra_file_cats': ('Magazines of the Russian Empire',),
		'source_url': 'https://dkmf.by/catalog/chasops-chitalnja-narodnoji-shkoli',
		'summary': 'Create and assign dedicated Wikidata-linked Category:Chitalnya Narodnoy Shkoly',
	},
	{
		'cat': 'Ves Mir (1910-1918 magazine)',
		'qid': '',
		'create_wd': {
			'labels': {
				'en': 'Ves Mir (1910-1918 magazine)',
				'ru': 'Весь мир (журнал, 1910—1918)',
				'be': 'Весь мир (часопіс, 1910—1918)',
			},
			'descriptions': {
				'en': 'Russian Empire illustrated weekly magazine published in Saint Petersburg (1910-1918)',
				'ru': 'российский еженедельный иллюстрированный журнал, издававшийся в Санкт-Петербурге (1910—1918)',
				'be': 'расійскі штотыднёвы ілюстраваны часопіс, які выдаваўся ў Санкт-Пецярбургу (1910—1918)',
			},
			'p31': 'Q41298',
			'p495': 'Q34266',
			'p407': 'Q7737',
		},
		'parents': ('Magazines of the Russian Empire', 'Russian-language magazines'),
		'file': 'File:Ves Mir illustrated weekly magazine No. 34 cover (August 1913) - Kruhlaye Museum.jpg',
		'extra_file_cats': (),
		'source_url': 'https://dkmf.by/catalog/zhurnal-ves-mir',
		'summary': 'Create and assign dedicated Wikidata-linked Category:Ves Mir (1910-1918 magazine)',
	},
	{
		'cat': 'Torfyanoye Delo',
		'qid': '',
		'create_wd': {
			'labels': {
				'en': 'Torfyanoye Delo',
				'ru': 'Торфяное дело',
				'be': 'Тарфяная справа (часопіс)',
			},
			'descriptions': {
				'en': 'Soviet scientific and technical journal on the peat industry published in Moscow (1924-1934)',
				'ru': 'советский научно-технический журнал по торфяной промышленности, издававшийся в Москве (1924—1934)',
				'be': 'савецкі навукова-тэхнічны часопіс па тарфяной прамысловасці, які выдаваўся ў Маскве (1924—1934)',
			},
			'p31': 'Q41298',
			'p495': 'Q15180',
			'p407': 'Q7737',
		},
		'parents': ('Magazines of the Soviet Union', 'Russian-language magazines'),
		'file': 'File:Torfyanoye Delo Soviet Peat Institute journal No. 9 cover (Moscow, 1928) - Dzyarzhynsk Museum.jpg',
		'extra_file_cats': (),
		'source_url': 'https://dkmf.by/catalog/zhurnal-torfianoe-delo-1',
		'summary': 'Create and assign dedicated Wikidata-linked Category:Torfyanoye Delo',
	},
]


def _create_magazine_qid(spec: dict[str, Any]) -> str:
	'''Create a Wikidata item for a historical magazine and return its QID.'''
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
	'''Create missing magazine categories, link Wikidata, and categorize all 5 files.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		site.login()

	receipts_path = Path('press_categories_fix_receipts.json')
	receipts: dict[str, Any] = (
		json.loads(receipts_path.read_text(encoding='utf-8')) if receipts_path.exists() else {}
	)

	for spec in TARGETS:
		cat_name = spec['cat']
		qid = spec['qid'] or receipts.get(cat_name, {}).get('qid', '')
		file_title = spec['file']
		if dry_run:
			print(f'DRY-RUN: Category:{cat_name} <-> {qid or "NEW_QID"} | file={file_title}')
			continue

		created_wd = False
		if not qid and spec.get('create_wd'):
			qid = _create_magazine_qid(spec['create_wd'])
			created_wd = True
			print(f'CREATED Wikidata item {qid} for {cat_name}', flush=True)

		cat_page = pywikibot.Category(site, f'Category:{cat_name}')
		cat_status = 'existing'
		if not cat_page.exists() and not spec.get('existing_only'):
			parent_lines = '\n'.join(f'[[Category:{p}]]' for p in spec['parents'])
			cat_page.text = f'{{{{Wikidata Infobox}}}}\n\n{parent_lines}\n'
			cat_page.save(summary=spec['summary'])
			cat_status = 'created'
			print(f'CREATED Category:{cat_name}', flush=True)

		wd_res = link_commons_category_to_wikidata(qid, cat_name)
		p18_added = False
		if created_wd or qid in ('Q109287127',):
			p18_added = add_image_to_wikidata_item(
				qid=qid,
				commons_filename=file_title.removeprefix('File:'),
				source_url=spec['source_url'],
				summary='Add P18 magazine cover from State Catalog of the Museum Fund of the Republic of Belarus (dkmf.by)',
			)

		fpage = pywikibot.FilePage(site, file_title)
		if not fpage.exists():
			raise RuntimeError(f'Missing file on Commons: {file_title}')
		text = fpage.text
		cats_to_add = [cat_name, *spec['extra_file_cats']]
		changed = False
		for c in cats_to_add:
			marker = f'[[Category:{c}]]'
			if marker not in text:
				text = text.rstrip() + f'\n{marker}\n'
				changed = True
		if changed:
			fpage.text = text
			fpage.save(summary=spec['summary'])
			print(f'CATEGORIZED {file_title} -> {cats_to_add}', flush=True)

		receipts[cat_name] = {
			'qid': qid,
			'category_status': cat_status,
			'file': file_title,
			'file_updated': changed,
			'p18_added': p18_added,
			**wd_res,
		}
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
	main()
