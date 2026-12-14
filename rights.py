'''Conservative per-file legal eligibility gate for dkmf.by uploads to Commons.

Every uploaded file must be in the public domain in BOTH Belarus (source
country) and the United States (Wikimedia Commons hosting jurisdiction), and
museum photographs of 3D objects are excluded because faithful reproduction
rules (PD-Art / PD-scan) apply only to flat two-dimensional works.

Legal references:
- https://commons.wikimedia.org/wiki/Commons:Copyright_rules_by_territory/Belarus
- https://commons.wikimedia.org/wiki/Commons:When_to_use_the_PD-Art_tag
- https://commons.wikimedia.org/wiki/Commons:Licensing
- https://commons.wikimedia.org/wiki/Template:PD-Art
- https://commons.wikimedia.org/wiki/Template:PD-scan
- https://commons.wikimedia.org/wiki/Template:PD-Belarus
- https://commons.wikimedia.org/wiki/Template:PD-US-expired
'''

from dataclasses import dataclass
from datetime import datetime, timezone

from dkmf_client import ExhibitRecord


# Only these dkmf.by species can contain genuine flat 2D works.
# Even inside these species, visual 2D verification is still mandatory because
# museums occasionally photograph closed books or framed icons in 3D on cloth.
ALLOWED_2D_SPECIES = frozenset({
	'zhivopis',
	'grafika',
	'grafika-prikladnaja',
	'fotodokumenti',
	'dokumenti',
	'pechatnie-izdanija',
	'rukopisi',
	'bonistika',
})

ART_SPECIES = frozenset({'zhivopis', 'grafika'})

# Belarus amended its Civil Code on 19 November 2024, extending copyright
# non-retroactively from life+50 to life+70. Works whose authors died in or
# before 1973 were already in the public domain before that date and stayed PD.
BELARUS_PRE_EXTENSION_MAX_DEATH_YEAR = 1973

# Belarus joined the Berne Convention (URAA date) on 12 December 1997.
# Under Belarus Law No. 370-XIII of 16 May 1996 (life+50), works whose authors
# died in or before 1946 were already PD in Belarus on 12 December 1997.
BELARUS_URAA_SAFE_MAX_DEATH_YEAR = 1946

# Commons official-exemption tags permitted alongside PD-US-expired for pre-1931
# banknotes, state documents, and postage stamps by issuing jurisdiction.
ALLOWED_OFFICIAL_EXEMPT_TAGS = frozenset({
	'PD-BY-exempt',
	'PD-RU-exempt',
	'PD-Poland-exempt',
	'PD-Polishsymbol',
	'PD-UA-exempt',
	'PD-UAGov-Money',
	'PD-GermanGov',
	'PD-USGov',
	'PD-FinlandGov',
	'PD-AR-Anonymous',
	'PD-China',
	'PD-Colombia',
	'PD-PhilippinesGov',
	'PD-New Zealand',
	'PD-Brazil-Gov',
	'PD-RO-exempt',
	'PD-UKGov',
	'PD-Australia',
	'PD-LT-exempt',
	'PD-Japan',
	'PD-RusEmpire',
	'PD-anon-70',
	'PD-Guatemala',
	'PD-Liberia',
	'PD-Yugoslavia',
})

# Official currency and government edict tags accepted on Wikimedia Commons
# even for post-1930 issues per Commons:Currency and territory copyright rules.
POST_CUTOFF_EXEMPT_TAGS = frozenset({
	'PD-BY-exempt',
	'PD-RU-exempt',
	'PD-UAGov-Money',
	'PD-USGov',
})

# Poland's Act of 4 February 1994 (in force on the US URAA date of 1 January 1996)
# granted a 50-year term for anonymous/corporate works before the 2003 extension
# to 70 years; anonymous Polish works published <= 1945 were already PD in Poland
# on 1 January 1996 (PD-1996) and are >70 years old in the EU (PD-anon-70-EU).
POLAND_URAA_1996_MAX_ANONYMOUS_PUB_YEAR = 1945

# Under Art. 3 of Poland's Copyright Act of 29 March 1926 and Art. 2 of the Act
# of 10 July 1952, photographs published in Poland without an explicit copyright
# notice prior to 23 May 1994 entered the public domain in Poland and remained
# PD on the US URAA date of 1 January 1996 (Template:PD-Poland). We cap at 1993
# so no partial-1994 date can cross 23 May 1994.
POLAND_NO_NOTICE_PHOTO_MAX_YEAR = 1993

# Source-country Commons tags for genuinely anonymous/pseudonymous works
# lawfully published before the US 95-year cutoff (<= 1930 in 2026):
# - BY: Belarus Law 262-Z Art. 20(3) pre-2024 non-retroactive (50 yr pma/pub)
# - RU: Russian Civil Code Art. 1281 (50 yr after anonymous pub before 1943)
# - EU: EU Directive 2006/116/EC Art. 1(3) (70 yr after lawful publication)
ANONYMOUS_PUBLISHED_COUNTRY_TAGS = {
	'BY': 'PD-Belarus',
	'RU': 'PD-Russia-expired',
	'EU': 'PD-anon-70-EU',
}


@dataclass(frozen=True)
class RightsDecision:
	'''Result of evaluating whether one dkmf.by file may be uploaded to Commons.'''

	eligible: bool
	reason: str
	license_wikitext: str
	latest_creation_year: int | None
	verified_death_year: int | None


def _latest_creation_year(record: ExhibitRecord) -> tuple[int | None, str]:
	'''Return the latest bounded creation year, or explain why dating is unsafe.'''
	if not record.creating_times:
		return None, 'missing creation date'
	latest: int | None = None
	for item in record.creating_times:
		year = item.end_year or item.start_year
		if year is None:
			return None, 'unbounded or unparsed creation date'
		if latest is None or year > latest:
			latest = year
	return latest, ''


def _is_belarus_pd_by_death(death_year: int, current_year: int) -> bool:
	'''Check Belarus public domain status for a known author death year.'''
	if death_year <= BELARUS_PRE_EXTENSION_MAX_DEATH_YEAR:
		return True
	return current_year - death_year > 70


def _is_us_pd(
	latest_year: int | None,
	death_year: int | None,
	current_year: int,
	published_pre_cutoff: bool,
) -> bool:
	'''Check United States public domain status (pre-cutoff publication or URAA).'''
	us_pub_cutoff = current_year - 96  # 1930 in 2026 (published before 1 Jan 1931)
	if published_pre_cutoff and latest_year is not None and latest_year <= us_pub_cutoff:
		return True
	if death_year is not None and death_year <= BELARUS_URAA_SAFE_MAX_DEATH_YEAR:
		return True
	return False


def evaluate_rights(
	record: ExhibitRecord,
	*,
	visual_2d_verified: bool,
	author_death_years: dict[str, int] | None = None,
	allow_anonymous_override: bool = False,
	is_belarus_official_exempt: bool = False,
	official_exempt_tag: str = 'PD-BY-exempt',
	official_exempt_type: str = '',
	allow_post_cutoff_exempt: bool = False,
	is_polish_photo_no_notice: bool = False,
	anonymous_published_country: str = '',
	published_pre_cutoff: bool = True,
	current_year: int | None = None,
) -> RightsDecision:
	'''Evaluate legal eligibility for uploading a dkmf.by image to Commons.

	Parameters:
	- record: Parsed dkmf.by exhibit metadata.
	- visual_2d_verified: Must be True only after verifying the image is a flat
	  2D reproduction rather than a 3D museum photograph with depth/staging.
	- author_death_years: Mapping of each named author string in record.authors
	  to a verified death year (e.g. sourced from Wikidata/biographical data).
	- allow_anonymous_override: True when an item has no named author (or only
	  a studio/publisher imprint) rather than an individual author.
	- is_belarus_official_exempt: True only for official state documents,
	  banknotes, or postage signs exempt in their source jurisdiction.
	- official_exempt_tag: Commons exemption template paired with PD-US-expired
	  when `is_belarus_official_exempt` is True (defaults to `PD-BY-exempt`).
	- official_exempt_type: Optional `type=` parameter for `PD-BY-exempt` or
	  `PD-RU-exempt` (e.g. `'banknotes'`).
	- allow_post_cutoff_exempt: True only for official currency or government
	  edicts in jurisdictions (`PD-BY-exempt`, `PD-RU-exempt`, `PD-UAGov-Money`,
	  `PD-USGov`) accepted on Commons after the US 95-year cutoff.
	- is_polish_photo_no_notice: True only for photographs by Polish authors or
	  first published in Poland without an explicit copyright notice on or
	  before 1993 (prior to 23 May 1994), covered by `Template:PD-Poland`.
	- anonymous_published_country: Source jurisdiction code (`BY`, `RU`, or `EU`)
	  for genuinely anonymous works lawfully published on or before the US
	  expiration cutoff (`<= current_year - 96`).
	- published_pre_cutoff: Whether the item was published/circulated by its
	  recorded creation year (True for prints, postcards, banknotes, published
	  photographs, and pre-cutoff exhibited paintings; set False for unpublished
	  private manuscripts unless author death year satisfies URAA/120-year rules).
	- current_year: Calendar year for term calculation (defaults to UTC today).
	'''
	now_year = current_year if current_year is not None else datetime.now(timezone.utc).year
	latest_year, date_error = _latest_creation_year(record)
	death_map = author_death_years or {}
	wrapper = 'PD-Art' if record.species_url in ART_SPECIES else 'PD-scan'

	if record.species_url not in ALLOWED_2D_SPECIES:
		return RightsDecision(
			eligible=False,
			reason=f'excluded non-2D species: {record.species_url or "unknown"}',
			license_wikitext='',
			latest_creation_year=latest_year,
			verified_death_year=None,
		)

	if not visual_2d_verified:
		return RightsDecision(
			eligible=False,
			reason='visual 2D faithful-reproduction verification required',
			license_wikitext='',
			latest_creation_year=latest_year,
			verified_death_year=None,
		)

	if is_belarus_official_exempt:
		if official_exempt_tag not in ALLOWED_OFFICIAL_EXEMPT_TAGS:
			return RightsDecision(
				eligible=False,
				reason=f'unsupported official exempt tag: {official_exempt_tag}',
				license_wikitext='',
				latest_creation_year=latest_year,
				verified_death_year=None,
			)
		us_cutoff = now_year - 96
		tag_expr = (
			f'{official_exempt_tag}|type={official_exempt_type}'
			if official_exempt_type
			else official_exempt_tag
		)
		if latest_year is not None and latest_year <= us_cutoff:
			return RightsDecision(
				eligible=True,
				reason=f'Official exemption ({official_exempt_tag}) + US expired publication',
				license_wikitext=f'{{{{{wrapper}|PD-US-expired}}}}\n{{{{{tag_expr}}}}}',
				latest_creation_year=latest_year,
				verified_death_year=None,
			)
		if allow_post_cutoff_exempt and official_exempt_tag in POST_CUTOFF_EXEMPT_TAGS:
			return RightsDecision(
				eligible=True,
				reason=f'Post-cutoff official currency/edict exemption ({official_exempt_tag})',
				license_wikitext=f'{{{{{tag_expr}}}}}',
				latest_creation_year=latest_year,
				verified_death_year=None,
			)
		return RightsDecision(
			eligible=False,
			reason='Official exempt item lacks confirmed pre-cutoff US PD status',
			license_wikitext='',
			latest_creation_year=latest_year,
			verified_death_year=None,
		)

	if is_polish_photo_no_notice:
		if date_error or latest_year is None:
			return RightsDecision(
				eligible=False,
				reason=date_error or 'missing creation date for Polish photograph',
				license_wikitext='',
				latest_creation_year=latest_year,
				verified_death_year=None,
			)
		if latest_year > POLAND_NO_NOTICE_PHOTO_MAX_YEAR:
			return RightsDecision(
				eligible=False,
				reason=f'Polish photograph year {latest_year} exceeds no-notice cutoff {POLAND_NO_NOTICE_PHOTO_MAX_YEAR}',
				license_wikitext='',
				latest_creation_year=latest_year,
				verified_death_year=None,
			)
		return RightsDecision(
			eligible=True,
			reason=f'Polish photograph published <= {latest_year} without copyright notice (PD-Poland / URAA 1996)',
			license_wikitext='{{PD-Poland}}',
			latest_creation_year=latest_year,
			verified_death_year=None,
		)

	# Case 1: Named authors present -> every author must have a verified death year
	# unless explicitly overridden as an old anonymous/studio work > 120 years old.
	if record.authors and not allow_anonymous_override:
		missing_authors = [a for a in record.authors if a not in death_map]
		if missing_authors:
			return RightsDecision(
				eligible=False,
				reason=f'missing verified death year for author(s): {", ".join(missing_authors)}',
				license_wikitext='',
				latest_creation_year=latest_year,
				verified_death_year=None,
			)
		max_death = max(death_map[a] for a in record.authors)
		if not _is_belarus_pd_by_death(max_death, now_year):
			return RightsDecision(
				eligible=False,
				reason=f'not public domain in Belarus (latest author death {max_death})',
				license_wikitext='',
				latest_creation_year=latest_year,
				verified_death_year=max_death,
			)
		if not _is_us_pd(latest_year, max_death, now_year, published_pre_cutoff):
			return RightsDecision(
				eligible=False,
				reason=f'not confirmed public domain in US (death={max_death}, year={latest_year})',
				license_wikitext='',
				latest_creation_year=latest_year,
				verified_death_year=max_death,
			)
		if now_year - max_death > 70 and (
			published_pre_cutoff and latest_year is not None and latest_year <= now_year - 96
		):
			tags = f'{{{{{wrapper}|PD-old-auto-expired|deathyear={max_death}}}}}'
		elif now_year - max_death > 70 and max_death <= BELARUS_URAA_SAFE_MAX_DEATH_YEAR:
			tags = f'{{{{{wrapper}|PD-old-auto-1996|deathyear={max_death}|country=Belarus}}}}'
		else:
			tags = f'{{{{{wrapper}|PD-US-expired}}}}\n{{{{PD-Belarus}}}}'
		return RightsDecision(
			eligible=True,
			reason=f'verified author death {max_death} satisfies Belarus and US public domain',
			license_wikitext=tags,
			latest_creation_year=latest_year,
			verified_death_year=max_death,
		)

	# Case 2: Anonymous / unattributed 2D work.
	if date_error or latest_year is None:
		return RightsDecision(
			eligible=False,
			reason=date_error or 'missing creation date',
			license_wikitext='',
			latest_creation_year=latest_year,
			verified_death_year=None,
		)

	if not published_pre_cutoff:
		return RightsDecision(
			eligible=False,
			reason='unpublished anonymous work requires explicit publication/URAA verification',
			license_wikitext='',
			latest_creation_year=latest_year,
			verified_death_year=None,
		)

	# Case 2a: Pre-US-cutoff (<= 1930 in 2026) genuinely anonymous published work
	# in a verified jurisdiction whose anonymous publication term has expired, OR
	# pre-1946 anonymous/corporate Polish work already PD on 1 Jan 1996 (URAA).
	if anonymous_published_country:
		if anonymous_published_country == 'PL_URAA_1996':
			if latest_year <= POLAND_URAA_1996_MAX_ANONYMOUS_PUB_YEAR and (now_year - latest_year > 70):
				return RightsDecision(
					eligible=True,
					reason=f'anonymous/corporate Polish work dated <= {latest_year} (PD in Poland on 1996-01-01 and >70y EU)',
					license_wikitext=f'{{{{{wrapper}|PD-1996|country=Poland}}}}\n{{{{PD-anon-70-EU}}}}',
					latest_creation_year=latest_year,
					verified_death_year=None,
				)
			return RightsDecision(
				eligible=False,
				reason=f'anonymous Polish work year {latest_year} is newer than URAA 1996 cutoff {POLAND_URAA_1996_MAX_ANONYMOUS_PUB_YEAR}',
				license_wikitext='',
				latest_creation_year=latest_year,
				verified_death_year=None,
			)
		country_tag = ANONYMOUS_PUBLISHED_COUNTRY_TAGS.get(anonymous_published_country)
		if not country_tag:
			return RightsDecision(
				eligible=False,
				reason=f'unsupported anonymous published country: {anonymous_published_country}',
				license_wikitext='',
				latest_creation_year=latest_year,
				verified_death_year=None,
			)
		us_cutoff = now_year - 96
		if latest_year <= us_cutoff:
			return RightsDecision(
				eligible=True,
				reason=f'anonymous published work ({anonymous_published_country}) dated <= {latest_year} (<= US cutoff {us_cutoff})',
				license_wikitext=f'{{{{{wrapper}|PD-US-expired}}}}\n{{{{{country_tag}}}}}',
				latest_creation_year=latest_year,
				verified_death_year=None,
			)
		return RightsDecision(
			eligible=False,
			reason=f'anonymous published work year {latest_year} is newer than US cutoff {us_cutoff}',
			license_wikitext='',
			latest_creation_year=latest_year,
			verified_death_year=None,
		)

	# Case 2b: Strict >120-year + US cutoff rule when jurisdiction is unspecified.
	max_anonymous_year = now_year - 121  # 1905 in 2026 (>120 years old)
	if latest_year > max_anonymous_year:
		return RightsDecision(
			eligible=False,
			reason=f'anonymous/unattributed work year {latest_year} is newer than {max_anonymous_year}',
			license_wikitext='',
			latest_creation_year=latest_year,
			verified_death_year=None,
		)

	return RightsDecision(
		eligible=True,
		reason=f'unattributed 2D work dated <= {latest_year} (>120 years old, pre-US cutoff)',
		license_wikitext=f'{{{{{wrapper}|PD-old-assumed-expired}}}}',
		latest_creation_year=latest_year,
		verified_death_year=None,
	)
