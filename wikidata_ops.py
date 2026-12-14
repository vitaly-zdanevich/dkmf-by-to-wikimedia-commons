'''Wikidata helpers for linking uploaded dkmf.by images and creating items.

Uses Pywikibot with the configured account (Vitaly Zdanevich) over a direct
connection (without VPN). All mutations check for existing claims before adding
statements to remain idempotent.
'''

import os
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR


def get_wikidata_repo(
	pywikibot_dir: str = DEFAULT_PYWIKIBOT_DIR,
	username: str = 'Vitaly Zdanevich',
	maxlag: int = 25,
) -> Any:
	'''Return a logged-in Pywikibot Wikidata DataSite.'''
	os.environ['PYWIKIBOT_DIR'] = pywikibot_dir
	import pywikibot

	pywikibot.config.usernames['wikidata']['wikidata'] = username
	pywikibot.config.maxlag = maxlag
	site = pywikibot.Site('wikidata', 'wikidata')
	site.login()
	return site.data_repository()


def claim_target_exists(item: Any, prop_id: str, expected_id_or_str: str) -> bool:
	'''Check whether a Wikidata item already has a claim with the given value.'''
	claims = item.claims.get(prop_id, [])
	for claim in claims:
		target = claim.getTarget()
		if target is None:
			continue
		if isinstance(target, str):
			if target == expected_id_or_str:
				return True
			continue
		if hasattr(target, 'id') and target.id == expected_id_or_str:
			return True
		if hasattr(target, 'title') and target.title(with_ns=False) == expected_id_or_str:
			return True
		if str(target) == expected_id_or_str:
			return True
	return False


def add_image_to_wikidata_item(
	qid: str,
	commons_filename: str,
	*,
	source_url: str = '',
	summary: str = 'Add image from State Catalog of the Museum Fund of the Republic of Belarus (dkmf.by)',
	pywikibot_dir: str = DEFAULT_PYWIKIBOT_DIR,
) -> bool:
	'''Add P18 (image) to an existing Wikidata item if no P18 is present yet.'''
	import pywikibot

	repo = get_wikidata_repo(pywikibot_dir=pywikibot_dir)
	item = pywikibot.ItemPage(repo, qid)
	item.get()
	if item.claims.get('P18'):
		return False

	commons_site = pywikibot.Site('commons', 'commons')
	file_page = pywikibot.FilePage(commons_site, f'File:{commons_filename}')
	claim = pywikibot.Claim(repo, 'P18')
	claim.setTarget(file_page)
	item.addClaim(claim, summary=summary)

	if source_url:
		ref_url = pywikibot.Claim(repo, 'P854')
		ref_url.setTarget(source_url)
		claim.addSources([ref_url], summary=summary)
	return True


def link_commons_category_to_wikidata(
	qid: str,
	category_name: str,
	*,
	set_sitelink: bool = True,
	summary: str = 'Link Wikimedia Commons category (P373 and commonswiki sitelink)',
	pywikibot_dir: str = DEFAULT_PYWIKIBOT_DIR,
) -> dict[str, bool]:
	'''Idempotently add P373 (Commons category) and commonswiki sitelink to a Wikidata item.

	Skips adding a `commonswiki` sitelink when `set_sitelink` is False or when the item
	already declares a separate category item via P910 (topic's main category).
	'''
	import pywikibot

	clean_name = category_name.strip()
	if clean_name.startswith('Category:'):
		clean_name = clean_name[len('Category:'):]
	full_title = f'Category:{clean_name}'

	repo = get_wikidata_repo(pywikibot_dir=pywikibot_dir)
	item = pywikibot.ItemPage(repo, qid)
	item.get()

	p373_added = False
	if not claim_target_exists(item, 'P373', clean_name):
		claim = pywikibot.Claim(repo, 'P373')
		claim.setTarget(clean_name)
		item.addClaim(claim, summary=summary)
		p373_added = True

	sitelink_added = False
	has_split_category_item = bool(item.claims.get('P910'))
	if set_sitelink and not has_split_category_item and 'commonswiki' not in item.sitelinks:
		item.setSitelink({'site': 'commonswiki', 'title': full_title}, summary=summary)
		sitelink_added = True

	return {'p373_added': p373_added, 'sitelink_added': sitelink_added}


def create_wikidata_item(
	labels: dict[str, str],
	descriptions: dict[str, str],
	*,
	aliases: dict[str, list[str]] | None = None,
	sitelinks: dict[str, str] | None = None,
	summary: str = 'Create item from State Catalog of the Museum Fund of the Republic of Belarus (dkmf.by)',
	pywikibot_dir: str = DEFAULT_PYWIKIBOT_DIR,
) -> str:
	'''Create a new Wikidata item with multilingual labels, descriptions, and sitelinks.'''
	import pywikibot

	repo = get_wikidata_repo(pywikibot_dir=pywikibot_dir)
	item = pywikibot.ItemPage(repo)
	data: dict[str, Any] = {
		'labels': labels,
		'descriptions': descriptions,
	}
	if aliases:
		data['aliases'] = aliases
	if sitelinks:
		data['sitelinks'] = [
			{'site': site_key, 'title': title}
			for site_key, title in sitelinks.items()
		]
	item.editEntity(data, summary=summary)
	return item.getID()
