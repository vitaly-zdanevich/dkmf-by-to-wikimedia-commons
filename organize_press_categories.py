'''Create dedicated Wikimedia Commons categories for uploaded newspapers/periodicals, connect them to Wikidata (P373 + sitelink), and categorize all issues.

Handles:
- 10 new dedicated Commons categories (Narodnaja sprava, Biełaruskaja sprava,
  Biełaruskaja krynica, Zmahannie, Gazeta Nieświeska, Litovskie eparkhialnye
  vedomosti, Golos Minuvshego, Zemledelcheskaya gazeta, Grodnoer Zeitung,
  Biełaruski kalendar), each with {{Wikidata Infobox}} and verified parents
- Creating 3 missing Wikidata items (Gazeta Nieświeska, Litovskie Eparkhialnye
  Vedomosti, Biełaruski kalendar linked to be-tarask:Беларускі каляндар)
- Linking all new and previously unlinked existing press categories (Studenckaja
  dumka, Minskie eparhialnye vedomosti, Ogoniok) via P373 + commonswiki sitelink
- Placing every uploaded newspaper/magazine issue across Batches 24-38 into its
  dedicated newspaper/magazine category (idempotent)

Supports `--dry-run` and writes `press_categories_receipts.json`.
'''

import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR, add_category_to_wikitext
from wikidata_ops import (
	claim_target_exists,
	create_wikidata_item,
	get_wikidata_repo,
	link_commons_category_to_wikidata,
)


# Dedicated Commons categories to create (if missing) or verify, and their Wikidata QIDs.
# qid=None triggers idempotent creation from NEW_WIKIDATA_ITEMS below.
CATEGORY_SPECS: list[dict[str, Any]] = [
	{
		'category': 'Narodnaja sprava',
		'qid': 'Q6520505',
		'parents': ('Newspapers of Western Belarus', 'Belarusian-language newspapers'),
		'create_if_missing': True,
	},
	{
		'category': 'Biełaruskaja sprava',
		'qid': 'Q14916962',
		'parents': ('Newspapers of Western Belarus', 'Belarusian-language newspapers'),
		'create_if_missing': True,
	},
	{
		'category': 'Biełaruskaja krynica',
		'qid': 'Q13028733',
		'parents': ('Newspapers of Western Belarus', 'Belarusian-language newspapers'),
		'create_if_missing': True,
	},
	{
		'category': 'Zmahannie (newspaper)',
		'qid': 'Q124497675',
		'parents': ('Newspapers of Western Belarus', 'Belarusian-language newspapers'),
		'create_if_missing': True,
	},
	{
		'category': 'Gazeta Nieświeska',
		'qid': 'Q142564327',
		'new_wd_key': 'gazeta_nieswieska',
		'parents': ('Newspapers of Western Belarus', 'Newspapers in Polish', 'Niasviž'),
		'create_if_missing': True,
	},
	{
		'category': 'Litovskie eparkhialnye vedomosti',
		'qid': 'Q142564340',
		'new_wd_key': 'litovskie_eparkhialnye_vedomosti',
		'parents': ('Diocesan gazettes of the Russian Empire', '19th-century newspapers of Lithuania', 'Newspapers in Russian'),
		'create_if_missing': True,
	},
	{
		'category': 'Golos Minuvshego',
		'qid': 'Q19908691',
		'parents': ('Russian-language magazines', 'Magazines of Russia'),
		'create_if_missing': True,
	},
	{
		'category': 'Zemledelcheskaya gazeta',
		'qid': 'Q48952097',
		'parents': ('Newspapers of the Russian Empire by name', 'Newspapers in Russian'),
		'create_if_missing': True,
	},
	{
		'category': 'Grodnoer Zeitung',
		'qid': 'Q138774376',
		'parents': ('Newspapers of Belarus', 'Newspapers in German', 'Hrodna'),
		'create_if_missing': True,
	},
	{
		'category': 'Biełaruski kalendar',
		'qid': 'Q142564350',
		'new_wd_key': 'bielaruski_kalendar',
		'parents': ('Calendars of Belarus', 'Almanacs of Belarus', 'Belarusian-language books'),
		'create_if_missing': True,
	},
	# Existing Commons categories that still need Wikidata linkage / Wikidata Infobox.
	{
		'category': 'Studenckaja dumka',
		'qid': 'Q131932216',
		'parents': ('Magazines of Western Belarus',),
		'create_if_missing': False,
	},
	{
		'category': 'Minskie eparhialnye vedomosti',
		'qid': 'Q126678232',
		'parents': ('Diocesan gazettes of the Russian Empire',),
		'create_if_missing': False,
	},
	{
		'category': 'Ogoniok',
		'qid': 'Q1475939',
		'parents': (),
		'create_if_missing': False,
	},
]


NEW_WIKIDATA_ITEMS: dict[str, dict[str, Any]] = {
	'gazeta_nieswieska': {
		'labels': {
			'en': 'Gazeta Nieświeska',
			'pl': 'Gazeta Nieświeska',
			'be': 'Gazeta Nieświeska',
			'be-tarask': 'Gazeta Nieświeska',
			'ru': 'Gazeta Nieświeska',
		},
		'descriptions': {
			'en': 'Polish-language local newspaper published in Niasviž in the 1920s',
			'pl': 'polskojęzyczna gazeta lokalna wydawana w Nieświeżu w latach 20. XX wieku',
			'be': 'польскамоўная газета, якая выдавалася ў Нясвіжы ў 1920-я гады',
			'be-tarask': 'польскамоўная газэта, якая выдавалася ў Нясьвіжы ў 1920-я гады',
			'ru': 'польскоязычная местная газета, издававшаяся в Несвиже в 1920-е годы',
		},
		'sitelinks': {},
		'claims': [
			('P31', 'Q11032'),   # newspaper
			('P407', 'Q809'),    # Polish
			('P291', 'Q742525'), # Niasviž
		],
		'p18': 'Gazeta Nieswieska newspaper front page (6 May 1922) - Nesvizh Museum-Reserve.jpg',
	},
	'litovskie_eparkhialnye_vedomosti': {
		'labels': {
			'en': 'Litovskie Eparkhialnye Vedomosti',
			'ru': 'Литовские епархиальные ведомости',
			'be': 'Літоўскія епархіяльныя ведамасці',
			'be-tarask': 'Літоўскія епархіяльныя ведамасьці',
		},
		'descriptions': {
			'en': 'official Russian Orthodox periodical of the Lithuanian Diocese published in Vilna (1863–1916)',
			'ru': 'официальный печатный орган Литовской епархии Русской православной церкви, издававшийся в Вильне (1863–1916)',
			'be': 'афіцыйнае выданне Літоўскай праваслаўнай епархіі ў Вільні (1863–1916)',
			'be-tarask': 'афіцыйнае выданьне Літоўскай праваслаўнай япархіі ў Вільні (1863–1916)',
		},
		'sitelinks': {},
		'claims': [
			('P31', 'Q11032'),  # newspaper
			('P407', 'Q7737'),  # Russian
			('P291', 'Q216'),   # Vilnius
		],
		'p18': 'Litovskie Eparkhialnye Vedomosti No. 1 front page (Vilna, 15 January 1873) - Luninets Museum.jpg',
	},
	'bielaruski_kalendar': {
		'labels': {
			'en': 'Biełaruski kalendar',
			'be': 'Беларускі каляндар',
			'be-tarask': 'Беларускі каляндар',
			'ru': 'Белорусский календарь',
			'pl': 'Biełaruski kalendar',
		},
		'descriptions': {
			'en': 'historical Belarusian-language annual almanac and calendar published in Vilna in the 1910s–1920s',
			'be': 'беларускі штогадовы каляндар-альманах, які выдаваўся ў Вільні ў 1910–1920-я гады',
			'be-tarask': 'беларускі штогадовы каляндар-альманах, які выдаваўся ў Вільні ў 1910–1920-я гады',
			'ru': 'белорусский ежегодный календарь-альманах, издававшийся в Вильне в 1910–1920-е годы',
		},
		'sitelinks': {'be_x_oldwiki': 'Беларускі каляндар'},
		'claims': [
			('P31', 'Q182415'), # almanac
			('P407', 'Q9091'),  # Belarusian
			('P291', 'Q216'),   # Vilnius
		],
		'p18': 'Bielaruski Kalendar na 1917 hod red cover with Pahonia coat of arms (Wilno, 1916) - Minsk Regional Museum.jpg',
	},
}


# Mapping of Commons File titles (without File: prefix) -> dedicated press category name.
FILE_CATEGORY_MAP: list[tuple[str, str]] = [
	# Narodnaja sprava (7 dkmf.by uploads + 1 existing Commons file)
	('Narodnaja Sprava West Belarusian newspaper No. 1 front page (19 June 1926) - Minsk Regional Museum.jpg', 'Narodnaja sprava'),
	('Narodnaja Sprava West Belarusian newspaper No. 2 front page (2 July 1926) - Minsk Regional Museum.jpg', 'Narodnaja sprava'),
	('Narodnaja Sprava West Belarusian newspaper No. 3 front page (7 July 1926) - Minsk Regional Museum.jpg', 'Narodnaja sprava'),
	('Narodnaja Sprava West Belarusian newspaper No. 4 front page (4 August 1926) - Minsk Regional Museum.jpg', 'Narodnaja sprava'),
	('Narodnaja Sprava West Belarusian newspaper 1926 front page issue A - Minsk Regional Museum.jpg', 'Narodnaja sprava'),
	('Narodnaja Sprava West Belarusian newspaper 1926 front page issue B - Minsk Regional Museum.jpg', 'Narodnaja sprava'),
	('Narodnaja Sprava West Belarusian newspaper 1926 front page issue C - Minsk Regional Museum.jpg', 'Narodnaja sprava'),
	('Narodnaja sprava 26-1926.jpg', 'Narodnaja sprava'),
	# Biełaruskaja sprava (9 dkmf.by uploads + 1 existing Commons file)
	('Bielaruskaja Sprava Hramada newspaper No. 2 front page (15 April 1926) - Minsk Regional Museum.jpg', 'Biełaruskaja sprava'),
	('Bielaruskaja Sprava Hramada newspaper No. 4 front page (23 April 1926) - Minsk Regional Museum.jpg', 'Biełaruskaja sprava'),
	('Bielaruskaja Sprava Hramada newspaper No. 5 front page (28 April 1926) - Minsk Regional Museum.jpg', 'Biełaruskaja sprava'),
	('Bielaruskaja Sprava Hramada newspaper No. 8 front page (15 May 1926) - Minsk Regional Museum.jpg', 'Biełaruskaja sprava'),
	('Bielaruskaja Sprava Hramada newspaper No. 9 front page (19 May 1926) - Minsk Regional Museum.jpg', 'Biełaruskaja sprava'),
	('Bielaruskaja Sprava Hramada newspaper No. 10 front page (22 May 1926) - Minsk Regional Museum.jpg', 'Biełaruskaja sprava'),
	('Bielaruskaja Sprava Hramada newspaper No. 12 front page (29 May 1926) - Minsk Regional Museum.jpg', 'Biełaruskaja sprava'),
	('Bielaruskaja Sprava Hramada newspaper No. 20 front page (26 June 1926) - Minsk Regional Museum.jpg', 'Biełaruskaja sprava'),
	('Bielaruskaja Sprava Hramada newspaper No. 27 front page (25 July 1926) - Minsk Regional Museum.jpg', 'Biełaruskaja sprava'),
	('Belaruskaja sprava 4-1926.jpg', 'Biełaruskaja sprava'),
	# Biełaruskaja krynica (3)
	('Bielaruskaja Krynica newspaper No. 7 with Konfiskata censorship notice (17 February 1930) - Minsk Regional Museum.jpg', 'Biełaruskaja krynica'),
	('Bielaruskaja Krynica newspaper No. 19 front page (31 May 1930) - Minsk Regional Museum.jpg', 'Biełaruskaja krynica'),
	('Kalendar Krynica na 1921 hod green cover (Wilno, 1920) - Minsk Regional Museum.jpg', 'Biełaruskaja krynica'),
	# Zmahannie (1)
	('Zmahannie West Belarusian newspaper No. 5(26) front page (13 January 1924) - Minsk Regional Museum.jpg', 'Zmahannie (newspaper)'),
	# Sialanskaja Niva -> existing Category:Peasant field (2)
	('Sialianskaja Niva Belarusian Peasant Union newspaper masthead (21 September 1927) - Biaroza Museum.jpg', 'Peasant field'),
	('Sialianskaja Niva Belarusian Peasant Union newspaper No. 23(74) masthead (9 September 1927) - Maksim Bahdanovich Museum.jpg', 'Peasant field'),
	# Gazeta Nieświeska (3)
	('Gazeta Nieswieska newspaper front page (6 May 1922) - Nesvizh Museum-Reserve.jpg', 'Gazeta Nieświeska'),
	('Gazeta Nieswieska newspaper front page (28 April 1923) - Nesvizh Museum-Reserve.jpg', 'Gazeta Nieświeska'),
	('Gazeta Nieswieska newspaper front page (12 May 1923) - Nesvizh Museum-Reserve.jpg', 'Gazeta Nieświeska'),
	# Litovskie eparkhialnye vedomosti (4)
	('Litovskie Eparkhialnye Vedomosti No. 1 front page (Vilna, 15 January 1873) - Luninets Museum.jpg', 'Litovskie eparkhialnye vedomosti'),
	('Litovskie Eparkhialnye Vedomosti Vilna diocese official periodical title page (1882) - Luninets Museum.jpg', 'Litovskie eparkhialnye vedomosti'),
	('Litovskie Eparkhialnye Vedomosti 1902 annual volume title page (Vilna, 1902) - Luninets Museum.jpg', 'Litovskie eparkhialnye vedomosti'),
	('Litovskie Eparkhialnye Vedomosti Vilna diocese official periodical title page (1902) - Luninets Museum.jpg', 'Litovskie eparkhialnye vedomosti'),
	# Minskie eparhialnye vedomosti (1)
	('Minskiya Eparkhialnyya Vedomosti No. 20, Minsk Diocesan Gazette cover (15 September 1891) - Myadzyel Museum.jpg', 'Minskie eparhialnye vedomosti'),
	# Biełaruski kalendar (8)
	('Bielaruski Kalendar na 1913 hod cover (Wilno, 1913) - Hudzievichy Museum.jpg', 'Biełaruski kalendar'),
	('Bielaruski Kalendar na 1914 hod Art Nouveau cover (Wilno, 1914) - Hudzievichy Museum.jpg', 'Biełaruski kalendar'),
	('Bielaruski Kalendar Hod 1915 Lacinka color cover (Wilno, 1914) - Minsk Regional Museum.jpg', 'Biełaruski kalendar'),
	('Bielaruski Kalendar na 1916 hod open literary spread Staraja Bielarus (1916) - Maksim Bahdanovich Museum.jpg', 'Biełaruski kalendar'),
	('Bielaruski Kalendar na 1917 hod red cover with Pahonia coat of arms (Wilno, 1916) - Minsk Regional Museum.jpg', 'Biełaruski kalendar'),
	('Bielaruski Kalendar na 1925 hod cover (Wilno, 1925) - Minsk Regional Museum.jpg', 'Biełaruski kalendar'),
	('Bielaruski Kalendar na 1927 hod avant-garde color cover (Wilno, 1926) - Minsk Regional Museum.jpg', 'Biełaruski kalendar'),
	('Bielaruski Kalendar na 1928 hod Belarusian School Society cover (Wilno, 1928) - Minsk Regional Museum.jpg', 'Biełaruski kalendar'),
	# Kryvič (3)
	('Kryvic Belarusian literary journal No. 1(7) edited by Vaclau Lastouski (Jan-Mar 1924) - Maksim Bahdanovich Museum Hrodna.jpg', 'Kryvič'),
	('Vaclau Lastouski - Kryvic Belarusian cultural monthly No. 4 cover (Kaunas, 1923) - Minsk Regional Museum.jpg', 'Kryvič'),
	('Vaclau Lastouski - Kryvic Belarusian cultural monthly No. 2(8) cover (Kaunas, 1924) - Minsk Regional Museum.jpg', 'Kryvič'),
	# Sacha (magazine) (5)
	('Sacha Belarusian agricultural journal spread edited by Aliaksandr Ulasau (February 1913) - Maksim Bahdanovich Museum.jpg', 'Sacha (magazine)'),
	('Sacha first Belarusian agricultural monthly edited by Aliaksandr Ulasau (September 1913) - Maksim Bahdanovich Museum Hrodna.jpg', 'Sacha (magazine)'),
	('Sacha Belarusian agricultural monthly Issue 16 front cover (1913) - Minsk Regional Museum.jpg', 'Sacha (magazine)'),
	('Sacha Belarusian agricultural monthly No. 4(16) front cover (May 1929) - Minsk Regional Museum.jpg', 'Sacha (magazine)'),
	('Sacha West Belarusian agricultural monthly illustrated cover (Wilno, 1929) - Minsk Regional Museum.jpg', 'Sacha (magazine)'),
	# Rodnyja honi (3)
	('Rodnyja honi West Belarusian literary and cultural monthly Book 1 cover (Wilno, 1927) - Hudzievichy Museum.jpg', 'Rodnyja honi'),
	('Rodnyja Honi Belarusian journal No. 2 color cover by Jazep Horyd (Wilno, 1927) - Hudzievichy Museum.jpg', 'Rodnyja honi'),
	('Rodnyja Honi Belarusian literary journal Issue II title page (Wilno, 1927) - Minsk Regional Museum.jpg', 'Rodnyja honi'),
	# Single-issue notable Belarusian, Russian & Polish press into dedicated categories
	('Malanka West Belarusian satirical magazine cover (Wilno, 1928) - Minsk Regional Museum.jpg', 'Malanka (magazine)'),
	('Studenckaja Dumka Belarusian Student Union journal No. 1(7) spread (Wilno, 1926) - Minsk Regional Museum.jpg', 'Studenckaja dumka'),
	('Polymia Belarusian literary journal No. 7 cover (1925) - Yakub Kolas Museum.jpg', 'Połymia (magazine)'),
	('Maladniak Belarusian literary journal No. 5 cover (Minsk, May 1927) - Yakub Kolas Museum.jpg', 'Maładniak (magazine)'),
	('Zyccio Bielarusa Belarusian periodical open spread (1926) - Maksim Bahdanovich Museum.jpg', 'Žyćcio bielarusa'),
	('Tserkovnye Vedomosti Holy Synod official periodical title page (St. Petersburg, 1903) - Salihorsk Museum.jpg', 'Tserkovnye vedomosty'),
	('Priroda i Lyudi Russian illustrated popular science weekly No. 1 cover (St. Petersburg, 1914) - National Historical Museum of Belarus.jpg', 'Nature and People'),
	('Golos Minuvshego historical journal No. 1 front cover (January 1913) - Maksim Bahdanovich Museum.jpg', 'Golos Minuvshego'),
	('Niva illustrated magazine No. 1 cover (1 January 1905) - National Historical Museum of Belarus.jpg', 'Niva (magazine)'),
	('Ogoniok Soviet illustrated weekly magazine cover (1927) - Dzyarzhynsk Museum.jpg', 'Ogoniok'),
	('Tygodnik Illustrowany Polish weekly magazine cover (11 April 1925) - Maksim Bahdanovich Museum.jpg', 'Tygodnik Illustrowany'),
	('Zemledelcheskaya Gazeta Russian agricultural weekly No. 34 cover (20 August 1916) - Dzyarzhynsk Museum.jpg', 'Zemledelcheskaya gazeta'),
	('Amtliche Beilage der Grodnoer Zeitung No. 4 German administration ordinances (18 October 1916) - Hrodna Museum.jpg', 'Grodnoer Zeitung'),
	('Nasza Niwa Belarusian Lacinka newspaper No. 2 front page (17 November 1906) - Yakub Kolas Museum.jpg', 'Nasha Niva'),
	('Nasza Niwa Belarusian Lacinka newspaper No. 13 front page (1907) - Yanka Kupala Museum.jpg', 'Nasha Niva'),
	('Nasha Niva Belarusian Lacinka newspaper Nos. 51-52 front page (December 1911) - Maksim Bahdanovich Museum.jpg', 'Nasha Niva'),
	('Nasha Niva Belarusian newspaper literary page Dumki u darozi (14 December 1906) - Maksim Bahdanovich Museum.jpg', 'Nasha Niva'),
]


def _ensure_new_wikidata_item(key: str, dry_run: bool) -> str:
	'''Create a missing newspaper Wikidata item with core claims and P18.'''
	spec = NEW_WIKIDATA_ITEMS[key]
	if dry_run:
		return f'DRY_NEW_{key}'

	import pywikibot

	qid = create_wikidata_item(
		labels=spec['labels'],
		descriptions=spec['descriptions'],
		sitelinks=spec['sitelinks'] or None,
		summary=f'Create Wikidata item for historical periodical {spec["labels"]["en"]} (from dkmf.by uploads)',
	)
	repo = get_wikidata_repo()
	item = pywikibot.ItemPage(repo, qid)
	item.get()

	for prop_id, target_qid in spec['claims']:
		if not claim_target_exists(item, prop_id, target_qid):
			claim = pywikibot.Claim(repo, prop_id)
			claim.setTarget(pywikibot.ItemPage(repo, target_qid))
			item.addClaim(claim, summary=f'Add {prop_id}={target_qid} for {spec["labels"]["en"]}')
			time.sleep(0.3)

	if spec.get('p18') and not item.claims.get('P18'):
		commons_site = pywikibot.Site('commons', 'commons')
		claim = pywikibot.Claim(repo, 'P18')
		claim.setTarget(pywikibot.FilePage(commons_site, f'File:{spec["p18"]}'))
		item.addClaim(claim, summary=f'Add P18 image for {spec["labels"]["en"]}')
		time.sleep(0.3)

	return qid


def main() -> None:
	'''Dry-run verify or create/link press categories and categorize all uploaded issues.'''
	dry_run = '--dry-run' in sys.argv
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		commons_site.login()

	receipts_path = Path('press_categories_receipts.json')
	receipts: dict[str, Any] = {'categories': {}, 'files': {}}
	if receipts_path.exists() and not dry_run:
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))

	# 1. Verify all parent categories exist and are non-redirects.
	all_parents = sorted({f'Category:{p}' for spec in CATEGORY_SPECS for p in spec['parents']})
	bad_parents: list[tuple[str, str]] = []
	for i in range(0, len(all_parents), 40):
		res = commons_site.simple_request(
			action='query',
			titles='|'.join(all_parents[i:i + 40]),
			prop='info|templates',
			tltemplates='Template:Category redirect',
			tllimit='max',
		).submit()
		for p in res['query']['pages'].values():
			if 'missing' in p:
				bad_parents.append(('MISSING', p['title']))
			elif p.get('templates') or 'redirect' in p:
				bad_parents.append(('REDIR', p['title']))
	if bad_parents:
		raise RuntimeError(f'Invalid parent categories: {bad_parents}')

	# 2. Verify all target files exist on Commons.
	all_files = [f'File:{fn}' for fn, _ in FILE_CATEGORY_MAP]
	missing_files: list[str] = []
	for i in range(0, len(all_files), 40):
		res = commons_site.simple_request(action='query', titles='|'.join(all_files[i:i + 40])).submit()
		for p in res['query']['pages'].values():
			if 'missing' in p:
				missing_files.append(p['title'])
	if missing_files:
		raise RuntimeError(f'Missing Commons files: {missing_files}')

	# 3. Create / update Commons categories and connect to Wikidata.
	for spec in CATEGORY_SPECS:
		cat_name = spec['category']
		cat_page = pywikibot.Category(commons_site, f'Category:{cat_name}')
		exists = cat_page.exists()
		qid = spec['qid'] or receipts['categories'].get(cat_name, {}).get('qid')

		if dry_run:
			print(
				f'DRY-RUN CAT: Category:{cat_name} | exists={exists} | qid={qid or spec.get("new_wd_key")} | parents={spec["parents"]}',
				flush=True,
			)
			continue

		cat_status = 'unchanged'
		if not exists and spec['create_if_missing']:
			lines = ['{{Wikidata Infobox}}', '']
			for par in spec['parents']:
				lines.append(f'[[Category:{par}]]')
			cat_page.text = '\n'.join(lines) + '\n'
			cat_page.save(summary=f'Create dedicated newspaper/periodical category for {cat_name} with Wikidata Infobox')
			cat_status = 'created'
			time.sleep(0.5)
		elif exists:
			text = cat_page.get()
			new_text = text
			changed = False
			if '{{Wikidata Infobox' not in new_text and '{{wikidata infobox' not in new_text.lower():
				new_text = '{{Wikidata Infobox}}\n\n' + new_text
				changed = True
			for par in spec['parents']:
				new_text, added = add_category_to_wikitext(new_text, category=par)
				if added:
					changed = True
			if changed:
				cat_page.text = new_text
				cat_page.save(summary=f'Add Wikidata Infobox / parent category to Category:{cat_name}')
				cat_status = 'updated'
				time.sleep(0.5)

		if not qid and spec.get('new_wd_key'):
			qid = _ensure_new_wikidata_item(spec['new_wd_key'], dry_run=False)

		wd_res = {'p373_added': False, 'sitelink_added': False}
		if qid:
			wd_res = link_commons_category_to_wikidata(
				qid,
				cat_name,
				summary=f'Link Commons category Category:{cat_name} (P373 and commonswiki sitelink)',
			)
			time.sleep(0.5)

		receipts['categories'][cat_name] = {'status': cat_status, 'qid': qid, **wd_res}
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'CAT OK: Category:{cat_name} ({cat_status}) -> {qid} {wd_res}', flush=True)

	# 4. Add dedicated press category to each uploaded issue.
	updated_files = 0
	for idx, (fname, cat_name) in enumerate(FILE_CATEGORY_MAP, start=1):
		if not dry_run and receipts['files'].get(fname) == cat_name:
			print(f'[{idx}/{len(FILE_CATEGORY_MAP)}] Already categorized: {fname} -> {cat_name}', flush=True)
			continue

		if dry_run:
			print(f'[{idx}/{len(FILE_CATEGORY_MAP)}] DRY-RUN FILE: {fname} -> Category:{cat_name}', flush=True)
			continue

		page = pywikibot.FilePage(commons_site, f'File:{fname}')
		text = page.get()
		new_text, changed = add_category_to_wikitext(text, category=cat_name)
		if changed:
			page.text = new_text
			page.save(summary=f'Add dedicated newspaper/periodical category [[Category:{cat_name}]]')
			updated_files += 1
			time.sleep(0.4)
		receipts['files'][fname] = cat_name
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{idx}/{len(FILE_CATEGORY_MAP)}] {"ADDED" if changed else "ALREADY IN"} Category:{cat_name}: {fname}', flush=True)

	print(
		f'PRESS CATEGORIES {"DRY-RUN" if dry_run else "LIVE"} COMPLETE: '
		f'{len(CATEGORY_SPECS)} categories, {len(FILE_CATEGORY_MAP)} files checked ({updated_files} edited)!',
		flush=True,
	)


if __name__ == '__main__':
	main()
