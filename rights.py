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
	  a studio/publisher) and creation/publication is safely over 120 years ago.
	- is_belarus_official_exempt: True only for Belarusian official documents,
	  state symbols, or banknotes exempt under Belarus Law Art. 7(2).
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
		us_cutoff = now_year - 96
		if latest_year is not None and latest_year <= us_cutoff:
			return RightsDecision(
				eligible=True,
				reason='Belarus official exemption (Art. 7(2)) + US expired publication',
				license_wikitext=f'{{{{{wrapper}|PD-US-expired}}}}\n{{{{PD-BY-exempt}}}}',
				latest_creation_year=latest_year,
				verified_death_year=None,
			)
		return RightsDecision(
			eligible=False,
			reason='Belarus official exempt item lacks confirmed pre-cutoff US PD status',
			license_wikitext='',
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

	# Case 2: Anonymous / unattributed 2D work -> strict >120-year + US cutoff rule.
	if date_error or latest_year is None:
		return RightsDecision(
			eligible=False,
			reason=date_error or 'missing creation date',
			license_wikitext='',
			latest_creation_year=latest_year,
			verified_death_year=None,
		)

	max_anonymous_year = now_year - 121  # 1905 in 2026 (>120 years old)
	if latest_year > max_anonymous_year:
		return RightsDecision(
			eligible=False,
			reason=f'anonymous/unattributed work year {latest_year} is newer than {max_anonymous_year}',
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

	return RightsDecision(
		eligible=True,
		reason=f'unattributed 2D work dated <= {latest_year} (>120 years old, pre-US cutoff)',
		license_wikitext=f'{{{{{wrapper}|PD-old-assumed-expired}}}}',
		latest_creation_year=latest_year,
		verified_death_year=None,
	)
