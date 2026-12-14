'''Unit tests with mock data for dkmf.by catalog parsing, rights, and Commons ops.'''

import hashlib
import json
from pathlib import Path
from unittest import mock

import pytest

import commons_ops
import dkmf_client
import rights
import wikidata_ops


MOCK_PAINTING_JSON = {
	'Id': '11111111-2222-3333-4444-555555555555',
	'Name': 'Картина «Пейзаж у реки»',
	'NameBe': 'Карціна «Пейзаж ля ракі»',
	'Url': 'kartina-peizazh-u-reki',
	'DetailUrl': '/catalog/kartina-peizazh-u-reki',
	'Image': {
		'Path': 'https://cdn.dkmf.by/Catalog/AAA/img1.JPG',
	},
	'Country': 'Расійская Імперыя',
	'Place': 'Мінск',
	'PlaceString': 'Расійская Імперыя, Мінск',
	'Latitude': 53.9,
	'Longitude': 27.56,
	'Width': 0.0,
	'Height': 40.5,
	'Length': 60.0,
	'PointsString': 'см',
	'Summary': 'Пейзаж с рекой и лесом.',
	'SummaryBe': 'Пейзаж з ракой і лесам.',
	'State': 'Хорошее',
	'StateBe': 'Добрае',
	'Additional': 'Инв. КП 123',
	'AdditionalBe': 'Інв. КП 123',
	'Shape': {
		'Name': 'Станковая живопись',
		'NameBe': 'Станковы жывапіс',
		'Species': {
			'Name': 'Живопись',
			'NameBe': 'Жывапіс',
			'Url': 'zhivopis',
			'TypeName': 'Выяўленчая',
		},
	},
	'Museum': 'Нацыянальны мастацкі музей Рэспублікі Беларусь',
	'Materials': ['Палатно'],
	'Technologies': ['Алей'],
	'Authors': ['Бялыніцкі-Біруля В.К.'],
	'CreatingTimes': [
		{
			'IsSupposably': False,
			'StartYear': 1910,
			'EndYear': 1912,
			'PeriodString': '1910 — 1912 гг.',
		}
	],
}


def test_parse_exhibit_json_and_extra_images() -> None:
	html = (
		'<a href="https://cdn.dkmf.by/Catalog/AAA/img1.JPG">1</a>'
		'<a href="https://cdn.dkmf.by/Catalog/AAA/img2.JPG">2</a>'
	)
	extra = dkmf_client.extract_detail_image_urls(html)
	rec = dkmf_client.parse_exhibit_json(MOCK_PAINTING_JSON, extra_image_urls=extra)

	assert rec.exhibit_id == '11111111-2222-3333-4444-555555555555'
	assert rec.detail_url == 'https://dkmf.by/catalog/kartina-peizazh-u-reki'
	assert rec.species_url == 'zhivopis'
	assert rec.image_urls == (
		'https://cdn.dkmf.by/Catalog/AAA/img1.JPG',
		'https://cdn.dkmf.by/Catalog/AAA/img2.JPG',
	)
	assert rec.width is None
	assert rec.height == 40.5
	assert rec.length == 60.0


def test_rights_rejects_3d_species() -> None:
	raw = dict(MOCK_PAINTING_JSON)
	raw['Shape'] = {
		'Name': 'Скульптура',
		'NameBe': 'Скульптура',
		'Species': {'Url': 'skulptura', 'Name': 'Скульптура', 'NameBe': 'Скульптура', 'TypeName': 'Выяўленчая'},
	}
	rec = dkmf_client.parse_exhibit_json(raw)
	dec = rights.evaluate_rights(rec, visual_2d_verified=True, author_death_years={'Бялыніцкі-Біруля В.К.': 1910}, current_year=2026)
	assert not dec.eligible
	assert 'non-2D' in dec.reason


def test_rights_requires_visual_2d_verification() -> None:
	rec = dkmf_client.parse_exhibit_json(MOCK_PAINTING_JSON)
	dec = rights.evaluate_rights(rec, visual_2d_verified=False, author_death_years={'Бялыніцкі-Біруля В.К.': 1957}, current_year=2026)
	assert not dec.eligible
	assert 'visual 2D' in dec.reason


def test_rights_belarus_2024_extension_and_us_dual_check() -> None:
	rec = dkmf_client.parse_exhibit_json(MOCK_PAINTING_JSON)

	# Author died 1957 (<=1973 PD in Belarus before Nov 2024 extension, <70 years ago) and work 1910-1912 (<=1930 US PD)
	# Must NOT pass PD-Belarus as PD-Art param 1 (which triggers Category:PD-scan with incorrect primary license).
	dec_ok = rights.evaluate_rights(
		rec,
		visual_2d_verified=True,
		author_death_years={'Бялыніцкі-Біруля В.К.': 1957},
		current_year=2026,
	)
	assert dec_ok.eligible
	assert '{{PD-Art|PD-Belarus}}' not in dec_ok.license_wikitext
	assert '{{PD-Art|PD-US-expired}}' in dec_ok.license_wikitext
	assert '{{PD-Belarus}}' in dec_ok.license_wikitext

	# Author died 1937 (>70 years ago) and work <=1930 -> clean PD-Art|PD-old-auto-expired|deathyear=1937
	dec_1937 = rights.evaluate_rights(
		rec,
		visual_2d_verified=True,
		author_death_years={'Бялыніцкі-Біруля В.К.': 1937},
		current_year=2026,
	)
	assert dec_1937.eligible
	assert dec_1937.license_wikitext == '{{PD-Art|PD-old-auto-expired|deathyear=1937}}'

	# Author died 1974 -> NOT PD in Belarus after Nov 2024 life+70 extension
	dec_1974 = rights.evaluate_rights(
		rec,
		visual_2d_verified=True,
		author_death_years={'Бялыніцкі-Біруля В.К.': 1974},
		current_year=2026,
	)
	assert not dec_1974.eligible
	assert 'Belarus' in dec_1974.reason

	# Author died 1920 -> >100 years ago + pre-1931 -> PD-old-auto-expired
	dec_old = rights.evaluate_rights(
		rec,
		visual_2d_verified=True,
		author_death_years={'Бялыніцкі-Біруля В.К.': 1920},
		current_year=2026,
	)
	assert dec_old.eligible
	assert dec_old.license_wikitext == '{{PD-Art|PD-old-auto-expired|deathyear=1920}}'


def test_rights_post_1930_requires_uraa_safe_death_year() -> None:
	raw = dict(MOCK_PAINTING_JSON)
	raw['CreatingTimes'] = [{'IsSupposably': False, 'StartYear': 1935, 'EndYear': 1935, 'PeriodString': '1935 г.'}]
	rec = dkmf_client.parse_exhibit_json(raw)

	# Died 1957: PD in Belarus, but NOT pre-1931 and NOT PD in Belarus on 1997 URAA date -> rejected
	dec_fail = rights.evaluate_rights(
		rec,
		visual_2d_verified=True,
		author_death_years={'Бялыніцкі-Біруля В.К.': 1957},
		current_year=2026,
	)
	assert not dec_fail.eligible
	assert 'US' in dec_fail.reason

	# Died 1945 (<=1946): already PD in Belarus on 12 Dec 1997 URAA date -> eligible
	dec_uraa = rights.evaluate_rights(
		rec,
		visual_2d_verified=True,
		author_death_years={'Бялыніцкі-Біруля В.К.': 1945},
		current_year=2026,
	)
	assert dec_uraa.eligible


def test_rights_anonymous_over_120_years_and_missing_author_death() -> None:
	# Named author with no verified death year -> rejected
	rec_named = dkmf_client.parse_exhibit_json(MOCK_PAINTING_JSON)
	dec_missing = rights.evaluate_rights(rec_named, visual_2d_verified=True, current_year=2026)
	assert not dec_missing.eligible
	assert 'missing verified death year' in dec_missing.reason

	# Anonymous work dated 1898 -> eligible under PD-scan|PD-old-assumed-expired
	raw_anon = dict(MOCK_PAINTING_JSON)
	raw_anon['Authors'] = []
	raw_anon['Shape'] = {
		'Name': 'Открытка',
		'NameBe': 'Паштоўка',
		'Species': {'Url': 'fotodokumenti', 'Name': 'Фотодокументы', 'NameBe': 'Фотадакументы', 'TypeName': 'Аўдыёвізуальная'},
	}
	raw_anon['CreatingTimes'] = [{'IsSupposably': False, 'StartYear': 1898, 'EndYear': 1898, 'PeriodString': '1898 г.'}]
	rec_anon = dkmf_client.parse_exhibit_json(raw_anon)
	dec_anon = rights.evaluate_rights(rec_anon, visual_2d_verified=True, current_year=2026)
	assert dec_anon.eligible
	assert dec_anon.license_wikitext == '{{PD-scan|PD-old-assumed-expired}}'

	# Anonymous work dated 1915 -> too recent for >120y assumption
	raw_anon_recent = dict(raw_anon)
	raw_anon_recent['CreatingTimes'] = [{'IsSupposably': False, 'StartYear': 1915, 'EndYear': 1915, 'PeriodString': '1915 г.'}]
	dec_recent = rights.evaluate_rights(
		dkmf_client.parse_exhibit_json(raw_anon_recent),
		visual_2d_verified=True,
		current_year=2026,
	)
	assert not dec_recent.eligible


def test_filename_sanitization_and_length_cap() -> None:
	name = commons_ops.build_descriptive_filename(
		'«Полоцкъ. Верхній замок?» a=b',
		year_label='1900',
		museum_short='Polotsk Museum',
		part_index=1,
		total_parts=2,
	)
	assert '?' not in name
	assert '«' not in name
	assert name.endswith('- 01.jpg')

	long_title = 'Вельмі доўгая назва ' * 30
	long_name = commons_ops.build_descriptive_filename(long_title, year_label='1890')
	assert len(long_name.encode('utf-8')) <= commons_ops.MAX_FILENAME_UTF8_BYTES
	assert long_name.endswith('.jpg')


def test_parse_allimages_sha1_response() -> None:
	sha1 = 'a' * 40
	assert commons_ops.parse_allimages_sha1_response({'query': {'allimages': []}}, sha1) == []
	assert commons_ops.parse_allimages_sha1_response(
		{'query': {'allimages': [{'title': 'File:Test.jpg', 'sha1': sha1}]}},
		sha1,
	) == ['File:Test.jpg']
	with pytest.raises(ValueError):
		commons_ops.parse_allimages_sha1_response({'query': {'allimages': []}, 'continue': {'aifrom': 'X'}}, sha1)
	with pytest.raises(ValueError):
		commons_ops.parse_allimages_sha1_response({'error': {'code': 'maxlag'}}, sha1)


def test_build_commons_wikitext_and_category_idempotency() -> None:
	rec = dkmf_client.parse_exhibit_json(MOCK_PAINTING_JSON)
	dec = rights.evaluate_rights(
		rec,
		visual_2d_verified=True,
		author_death_years={'Бялыніцкі-Біруля В.К.': 1920},
		current_year=2026,
	)
	wt = commons_ops.build_commons_wikitext(
		rec,
		dec,
		description_en='Landscape by a river.',
		categories=('Paintings in Belarus',),
		use_artwork_template=True,
		image_url=rec.image_urls[0],
	)
	assert '{{Artwork' in wt
	assert 'https://dkmf.by/catalog/kartina-peizazh-u-reki' in wt
	assert '[[Category:Paintings in Belarus]]' in wt
	assert f'[[Category:{commons_ops.DKMF_COMMON_CATEGORY}]]' in wt

	updated, changed = commons_ops.add_category_to_wikitext(wt)
	assert not changed
	assert updated == wt

	plain = '== Summary ==\n[[Category:Belarus]]\n'
	updated2, changed2 = commons_ops.add_category_to_wikitext(plain)
	assert changed2
	assert f'[[Category:{commons_ops.DKMF_COMMON_CATEGORY}]]' in updated2


def test_rights_belarus_official_exempt_and_unpublished_anonymous() -> None:
	bonistika_shape = {
		'Name': 'Денежный знак',
		'NameBe': 'Грашовы знак',
		'Species': {'Url': 'bonistika', 'Name': 'Бонистика', 'NameBe': 'Баністыка', 'TypeName': 'Пісьмовая'},
	}
	rec_1899 = dkmf_client.parse_exhibit_json(
		{
			**MOCK_PAINTING_JSON,
			'Authors': [],
			'Shape': bonistika_shape,
			'CreatingTimes': [{'StartYear': 1899, 'EndYear': 1899, 'IsSupposably': False, 'PeriodString': '1899'}],
		}
	)
	dec_exempt = rights.evaluate_rights(
		rec_1899,
		visual_2d_verified=True,
		is_belarus_official_exempt=True,
		current_year=2026,
	)
	assert dec_exempt.eligible
	assert dec_exempt.license_wikitext == '{{PD-scan|PD-US-expired}}\n{{PD-BY-exempt}}'

	rec_1995 = dkmf_client.parse_exhibit_json(
		{
			**MOCK_PAINTING_JSON,
			'Authors': [],
			'Shape': bonistika_shape,
			'CreatingTimes': [{'StartYear': 1995, 'EndYear': 1995, 'IsSupposably': False, 'PeriodString': '1995'}],
		}
	)
	dec_exempt_recent = rights.evaluate_rights(
		rec_1995,
		visual_2d_verified=True,
		is_belarus_official_exempt=True,
		current_year=2026,
	)
	assert not dec_exempt_recent.eligible

	dec_unpub = rights.evaluate_rights(
		rec_1899,
		visual_2d_verified=True,
		published_pre_cutoff=False,
		current_year=2026,
	)
	assert not dec_unpub.eligible


def test_dkmf_client_search_fetch_and_download_with_mocks(tmp_path: Path) -> None:
	client = dkmf_client.DkmfClient(max_attempts=2)
	search_payload = json.dumps({'Count': 1, 'Exhibits': [MOCK_PAINTING_JSON]}).encode('utf-8')
	detail_html = b'<img src="https://cdn.dkmf.by/Catalog/AAA/img2.JPG">'
	img_bytes = b'\xff\xd8\xff\xd9mockjpeg'

	with mock.patch.object(client, '_request_bytes', return_value=search_payload):
		total, items = client.search_exhibits(page=0, filters={'Specieses': ['zhivopis']})
	assert total == 1
	assert len(items) == 1

	with mock.patch.object(client, '_request_bytes', return_value=detail_html):
		rec, html = client.fetch_full_exhibit(MOCK_PAINTING_JSON)
	assert 'img2.JPG' in html
	assert len(rec.image_urls) == 2

	dest = tmp_path / 'sample.jpg'
	with mock.patch.object(client, '_request_bytes', return_value=img_bytes):
		payload, sha1_hex, sha256_hex = client.download_image('https://cdn.dkmf.by/Catalog/AAA/img1.JPG', dest)
	assert payload == img_bytes
	assert dest.read_bytes() == img_bytes
	assert sha1_hex == hashlib.sha1(img_bytes).hexdigest()
	assert sha256_hex == hashlib.sha256(img_bytes).hexdigest()


def test_wikidata_claim_target_exists() -> None:
	class _EntityTarget:
		id = 'Q2584571'

	class _FileTarget:
		def title(self, with_ns: bool = True) -> str:
			return 'Example.jpg' if not with_ns else 'File:Example.jpg'

	class _Claim:
		def __init__(self, target):
			self._target = target

		def getTarget(self):
			return self._target

	class _Item:
		claims = {
			'P195': [_Claim(_EntityTarget())],
			'P18': [_Claim(_FileTarget())],
			'P856': [_Claim('https://dkmf.by')],
			'P999': [_Claim(None)],
		}

	item = _Item()
	assert wikidata_ops.claim_target_exists(item, 'P195', 'Q2584571')
	assert not wikidata_ops.claim_target_exists(item, 'P195', 'Q999')
	assert wikidata_ops.claim_target_exists(item, 'P18', 'Example.jpg')
	assert wikidata_ops.claim_target_exists(item, 'P856', 'https://dkmf.by')
	assert not wikidata_ops.claim_target_exists(item, 'P999', 'anything')


def test_rights_pre_1931_anonymous_published_and_exempt_tags() -> None:
	postcard_shape = {
		'Name': 'Открытки',
		'NameBe': 'Паштоўкі',
		'Species': {'Url': 'grafika-prikladnaja', 'Name': 'Графика прикладная', 'NameBe': 'Графіка прыкладная', 'TypeName': 'Выяўленчая'},
	}
	rec_1916 = dkmf_client.parse_exhibit_json(
		{
			**MOCK_PAINTING_JSON,
			'Authors': [],
			'Shape': postcard_shape,
			'CreatingTimes': [{'StartYear': 1916, 'EndYear': 1916, 'IsSupposably': False, 'PeriodString': '1916'}],
		}
	)
	dec_by = rights.evaluate_rights(
		rec_1916,
		visual_2d_verified=True,
		anonymous_published_country='BY',
		current_year=2026,
	)
	assert dec_by.eligible
	assert dec_by.license_wikitext == '{{PD-scan|PD-US-expired}}\n{{PD-Belarus}}'

	dec_ru = rights.evaluate_rights(
		rec_1916,
		visual_2d_verified=True,
		anonymous_published_country='RU',
		current_year=2026,
	)
	assert dec_ru.eligible
	assert dec_ru.license_wikitext == '{{PD-scan|PD-US-expired}}\n{{PD-Russia-expired}}'

	dec_eu = rights.evaluate_rights(
		rec_1916,
		visual_2d_verified=True,
		anonymous_published_country='EU',
		current_year=2026,
	)
	assert dec_eu.eligible
	assert dec_eu.license_wikitext == '{{PD-scan|PD-US-expired}}\n{{PD-anon-70-EU}}'

	# Unpublished anonymous 1916 work must still be rejected.
	dec_unpub = rights.evaluate_rights(
		rec_1916,
		visual_2d_verified=True,
		anonymous_published_country='BY',
		published_pre_cutoff=False,
		current_year=2026,
	)
	assert not dec_unpub.eligible

	# Post-1930 anonymous published work must be rejected under US cutoff.
	rec_1935 = dkmf_client.parse_exhibit_json(
		{
			**MOCK_PAINTING_JSON,
			'Authors': [],
			'Shape': postcard_shape,
			'CreatingTimes': [{'StartYear': 1935, 'EndYear': 1935, 'IsSupposably': False, 'PeriodString': '1935'}],
		}
	)
	dec_1935 = rights.evaluate_rights(
		rec_1935,
		visual_2d_verified=True,
		anonymous_published_country='BY',
		current_year=2026,
	)
	assert not dec_1935.eligible

	# Non-Belarusian official exempt tag (e.g. Polish/Russian pre-1931 banknote or stamp).
	dec_pl_exempt = rights.evaluate_rights(
		rec_1916,
		visual_2d_verified=True,
		is_belarus_official_exempt=True,
		official_exempt_tag='PD-Poland-exempt',
		current_year=2026,
	)
	assert dec_pl_exempt.eligible
	assert dec_pl_exempt.license_wikitext == '{{PD-scan|PD-US-expired}}\n{{PD-Poland-exempt}}'


def test_rights_post_1930_official_currency_and_edicts() -> None:
	bonistika_shape = {
		'Name': 'Денежный знак',
		'NameBe': 'Грашовы знак',
		'Species': {'Url': 'bonistika', 'Name': 'Бонистика', 'NameBe': 'Баністыка', 'TypeName': 'Пісьмовая'},
	}
	rec_1992_by = dkmf_client.parse_exhibit_json(
		{
			**MOCK_PAINTING_JSON,
			'Authors': [],
			'Shape': bonistika_shape,
			'CreatingTimes': [{'StartYear': 1992, 'EndYear': 1992, 'IsSupposably': False, 'PeriodString': '1992'}],
		}
	)
	dec_by = rights.evaluate_rights(
		rec_1992_by,
		visual_2d_verified=True,
		is_belarus_official_exempt=True,
		official_exempt_tag='PD-BY-exempt',
		official_exempt_type='banknotes',
		allow_post_cutoff_exempt=True,
		current_year=2026,
	)
	assert dec_by.eligible
	assert dec_by.license_wikitext == '{{PD-BY-exempt|type=banknotes}}'

	dec_ru = rights.evaluate_rights(
		rec_1992_by,
		visual_2d_verified=True,
		is_belarus_official_exempt=True,
		official_exempt_tag='PD-RU-exempt',
		official_exempt_type='banknotes',
		allow_post_cutoff_exempt=True,
		current_year=2026,
	)
	assert dec_ru.eligible
	assert dec_ru.license_wikitext == '{{PD-RU-exempt|type=banknotes}}'

	dec_us = rights.evaluate_rights(
		rec_1992_by,
		visual_2d_verified=True,
		is_belarus_official_exempt=True,
		official_exempt_tag='PD-USGov',
		allow_post_cutoff_exempt=True,
		current_year=2026,
	)
	assert dec_us.eligible
	assert dec_us.license_wikitext == '{{PD-USGov}}'

	# Post-1930 German or Polish currency must still be rejected.
	dec_de = rights.evaluate_rights(
		rec_1992_by,
		visual_2d_verified=True,
		is_belarus_official_exempt=True,
		official_exempt_tag='PD-GermanGov',
		allow_post_cutoff_exempt=True,
		current_year=2026,
	)
	assert not dec_de.eligible

	dec_pl_post = rights.evaluate_rights(
		rec_1992_by,
		visual_2d_verified=True,
		is_belarus_official_exempt=True,
		official_exempt_tag='PD-Polishsymbol',
		allow_post_cutoff_exempt=True,
		current_year=2026,
	)
	assert not dec_pl_post.eligible

	# Pre-1931 official Polish notarial/civil-registry document uses canonical PD-Polishsymbol.
	rec_1929_pl = dkmf_client.parse_exhibit_json(
		{
			**MOCK_PAINTING_JSON,
			'Authors': [],
			'Shape': {'Name': 'Документ', 'NameBe': 'Дакумент', 'Species': {'Url': 'dokumenti', 'Name': 'Документы', 'NameBe': 'Дакументы', 'TypeName': 'Пісьмовая'}},
			'CreatingTimes': [{'StartYear': 1929, 'EndYear': 1929, 'IsSupposably': False, 'PeriodString': '1929 г.'}],
		}
	)
	dec_pl_pre = rights.evaluate_rights(
		rec_1929_pl,
		visual_2d_verified=True,
		is_belarus_official_exempt=True,
		official_exempt_tag='PD-Polishsymbol',
		current_year=2026,
	)
	assert dec_pl_pre.eligible
	assert dec_pl_pre.license_wikitext == '{{PD-scan|PD-US-expired}}\n{{PD-Polishsymbol}}'

	# Pre-1931 public-domain foreign postage stamps accept country-specific PD tags only before US cutoff.
	for tag in ('PD-FinlandGov', 'PD-AR-Anonymous', 'PD-China', 'PD-Colombia', 'PD-PhilippinesGov', 'PD-New Zealand'):
		dec_ok = rights.evaluate_rights(
			rec_1929_pl,
			visual_2d_verified=True,
			is_belarus_official_exempt=True,
			official_exempt_tag=tag,
			current_year=2026,
		)
		assert dec_ok.eligible
		assert dec_ok.license_wikitext == f'{{{{PD-scan|PD-US-expired}}}}\n{{{{{tag}}}}}'
		dec_post = rights.evaluate_rights(
			rec_1992_by,
			visual_2d_verified=True,
			is_belarus_official_exempt=True,
			official_exempt_tag=tag,
			allow_post_cutoff_exempt=True,
			current_year=2026,
		)
		assert not dec_post.eligible


def test_wikidata_link_commons_category_helper() -> None:
	class _FakeClaim:
		def __init__(self, repo, prop_id: str) -> None:
			self.repo = repo
			self.prop_id = prop_id
			self.target = None

		def setTarget(self, value) -> None:
			self.target = value

		def getTarget(self):
			return self.target

	class _FakeItem:
		def __init__(self, claims=None, sitelinks=None) -> None:
			self.claims = claims or {}
			self.sitelinks = sitelinks or {}
			self.added_claims: list[_FakeClaim] = []
			self.added_sitelinks: list[dict[str, str]] = []

		def get(self) -> None:
			return None

		def addClaim(self, claim: _FakeClaim, summary: str = '') -> None:
			self.added_claims.append(claim)
			self.claims.setdefault(claim.prop_id, []).append(claim)

		def setSitelink(self, sitelink: dict[str, str], summary: str = '') -> None:
			self.added_sitelinks.append(sitelink)
			self.sitelinks[sitelink['site']] = sitelink['title']

	import sys
	import types

	item = _FakeItem()
	fake_repo = object()
	fake_pwb = types.SimpleNamespace(ItemPage=lambda repo, qid: item, Claim=_FakeClaim)
	with mock.patch.dict(sys.modules, {'pywikibot': fake_pwb}):
		with mock.patch.object(wikidata_ops, 'get_wikidata_repo', return_value=fake_repo):
			res1 = wikidata_ops.link_commons_category_to_wikidata('Q6520505', 'Category:Narodnaja sprava')
			assert res1 == {'p373_added': True, 'sitelink_added': True}
			assert item.added_claims[0].prop_id == 'P373'
			assert item.added_claims[0].target == 'Narodnaja sprava'
			assert item.added_sitelinks[0] == {'site': 'commonswiki', 'title': 'Category:Narodnaja sprava'}

			# Second call must be a complete no-op (idempotent).
			res2 = wikidata_ops.link_commons_category_to_wikidata('Q6520505', 'Narodnaja sprava')
			assert res2 == {'p373_added': False, 'sitelink_added': False}

	# Topic item with P910 (separate Wikimedia category item) must add P373 without conflicting commonswiki sitelink.
	split_item = _FakeItem(claims={'P910': [_FakeClaim(fake_repo, 'P910')]})
	fake_pwb2 = types.SimpleNamespace(ItemPage=lambda repo, qid: split_item, Claim=_FakeClaim)
	with mock.patch.dict(sys.modules, {'pywikibot': fake_pwb2}):
		with mock.patch.object(wikidata_ops, 'get_wikidata_repo', return_value=fake_repo):
			res3 = wikidata_ops.link_commons_category_to_wikidata('Q1475939', 'Ogoniok')
			assert res3 == {'p373_added': True, 'sitelink_added': False}
			assert not split_item.added_sitelinks


def test_rights_poland_pre_1946_anonymous_uraa_1996() -> None:
	map_shape = {
		'Name': 'Карта',
		'NameBe': 'Карта',
		'Species': {'Url': 'grafika', 'Name': 'Графика', 'NameBe': 'Графіка', 'TypeName': 'Выяўленчая'},
	}
	rec_1933 = dkmf_client.parse_exhibit_json(
		{
			**MOCK_PAINTING_JSON,
			'Authors': [],
			'Shape': map_shape,
			'CreatingTimes': [{'StartYear': 1933, 'EndYear': 1933, 'IsSupposably': False, 'PeriodString': '1933 г.'}],
		}
	)
	dec_ok = rights.evaluate_rights(
		rec_1933,
		visual_2d_verified=True,
		anonymous_published_country='PL_URAA_1996',
		current_year=2026,
	)
	assert dec_ok.eligible
	assert dec_ok.license_wikitext == '{{PD-Art|PD-1996|country=Poland}}\n{{PD-anon-70-EU}}'

	# Works published in Poland after 1945 were NOT in PD on 1 Jan 1996 under Poland's 50-year term.
	rec_1946 = dkmf_client.parse_exhibit_json(
		{
			**MOCK_PAINTING_JSON,
			'Authors': [],
			'Shape': map_shape,
			'CreatingTimes': [{'StartYear': 1946, 'EndYear': 1946, 'IsSupposably': False, 'PeriodString': '1946 г.'}],
		}
	)
	dec_bad = rights.evaluate_rights(
		rec_1946,
		visual_2d_verified=True,
		anonymous_published_country='PL_URAA_1996',
		current_year=2026,
	)
	assert not dec_bad.eligible


def test_rights_verified_pre1931_stamp_exempt_tags() -> None:
	stamp_shape = {
		'Name': 'Марки почтовые',
		'NameBe': 'Маркі паштовыя',
		'Species': {'Url': 'grafika-prikladnaja', 'Name': 'Графика прикладная', 'NameBe': 'Графіка прыкладная', 'TypeName': 'Выяўленчая'},
	}
	rec_1920 = dkmf_client.parse_exhibit_json(
		{
			**MOCK_PAINTING_JSON,
			'Authors': [],
			'Shape': stamp_shape,
			'CreatingTimes': [{'StartYear': 1920, 'EndYear': 1920, 'IsSupposably': False, 'PeriodString': '1920 г.'}],
		}
	)
	for tag in (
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
	):
		dec = rights.evaluate_rights(
			rec_1920,
			visual_2d_verified=True,
			is_belarus_official_exempt=True,
			official_exempt_tag=tag,
			current_year=2026,
		)
		assert dec.eligible, f'Expected {tag} to be allowed for pre-1931 stamp'
		assert f'{{{{{tag}}}}}' in dec.license_wikitext
		assert '{{PD-scan|PD-US-expired}}' in dec.license_wikitext


def test_commons_dedup_dhash_and_higher_res_check(tmp_path) -> None:
	import io
	from PIL import Image, ImageDraw
	import commons_dedup

	# Create a synthetic distinctive image at two resolutions: 400x300 (local) and 1200x900 (Commons)
	def _make_sample(size: tuple[int, int]) -> Image.Image:
		im = Image.new('RGB', size, (240, 235, 220))
		dr = ImageDraw.Draw(im)
		w, h = size
		dr.rectangle([int(w * 0.1), int(h * 0.15), int(w * 0.45), int(h * 0.85)], fill=(30, 40, 60))
		dr.ellipse([int(w * 0.55), int(h * 0.2), int(w * 0.9), int(h * 0.75)], fill=(170, 60, 40))
		dr.line([0, int(h * 0.9), w, int(h * 0.1)], fill=(15, 15, 15), width=max(2, w // 60))
		return im

	local_img = _make_sample((400, 300))
	local_path = tmp_path / 'local.jpg'
	local_img.save(local_path, quality=85)

	thumb_buf = io.BytesIO()
	_make_sample((128, 96)).save(thumb_buf, format='JPEG', quality=85)
	thumb_bytes = thumb_buf.getvalue()

	other_buf = io.BytesIO()
	Image.new('RGB', (128, 96), (20, 200, 20)).save(other_buf, format='JPEG')
	other_bytes = other_buf.getvalue()

	assert commons_dedup.hamming_distance(
		commons_dedup.compute_dhash(local_img),
		commons_dedup.compute_dhash(_make_sample((128, 96))),
	) <= 4

	class _MockReq:
		def __init__(self, data):
			self._data = data

		def submit(self):
			return self._data

	class _MockSite:
		def simple_request(self, **kwargs):
			if kwargs.get('list') == 'search':
				return _MockReq({'query': {'search': [{'title': 'File:Same_Higher_Res.jpg'}, {'title': 'File:Different_Image.jpg'}, {'title': 'File:Same_Lower_Res.jpg'}]}})
			if kwargs.get('prop') == 'imageinfo':
				return _MockReq({
					'query': {
						'pages': {
							'1': {'title': 'File:Same_Higher_Res.jpg', 'imageinfo': [{'width': 1200, 'height': 900, 'thumburl': 'https://mock/same.jpg'}]},
							'2': {'title': 'File:Different_Image.jpg', 'imageinfo': [{'width': 1600, 'height': 1200, 'thumburl': 'https://mock/diff.jpg'}]},
							'3': {'title': 'File:Same_Lower_Res.jpg', 'imageinfo': [{'width': 200, 'height': 150, 'thumburl': 'https://mock/same.jpg'}]},
						}
					}
				})
			return _MockReq({'query': {}})

	def _fake_fetch(url: str) -> bytes:
		return thumb_bytes if 'same.jpg' in url else other_bytes

	with mock.patch.object(commons_dedup, '_fetch_bytes', side_effect=_fake_fetch):
		matches = commons_dedup.find_commons_higher_res_matches(
			_MockSite(),
			local_path,
			search_queries=('test painting',),
			max_hamming=10,
		)

	assert len(matches) == 1
	assert matches[0]['title'] == 'File:Same_Higher_Res.jpg'
	assert matches[0]['width'] == 1200
	assert matches[0]['height'] == 900
	assert matches[0]['hamming'] <= 4


def test_rights_polish_photo_no_notice() -> None:
	photo_shape = {
		'Name': 'Открытки',
		'NameBe': 'Паштоўкі',
		'Species': {'Url': 'pechatnie-izdanija', 'Name': 'Печатные издания', 'NameBe': 'Друкаваныя выданні', 'TypeName': 'Пісьмовая'},
	}
	rec_1939 = dkmf_client.parse_exhibit_json(
		{
			**MOCK_PAINTING_JSON,
			'Authors': ['Вацлав Бялковский'],
			'Shape': photo_shape,
			'CreatingTimes': [{'StartYear': 1930, 'EndYear': 1939, 'IsSupposably': False, 'PeriodString': '1930 — 1939 гг.'}],
		}
	)
	dec_ok = rights.evaluate_rights(
		rec_1939,
		visual_2d_verified=True,
		is_polish_photo_no_notice=True,
		current_year=2026,
	)
	assert dec_ok.eligible
	assert dec_ok.license_wikitext == '{{PD-Poland}}'

	rec_1995 = dkmf_client.parse_exhibit_json(
		{
			**MOCK_PAINTING_JSON,
			'Authors': ['Вацлав Бялковский'],
			'Shape': photo_shape,
			'CreatingTimes': [{'StartYear': 1995, 'EndYear': 1995, 'IsSupposably': False, 'PeriodString': '1995 г.'}],
		}
	)
	dec_late = rights.evaluate_rights(
		rec_1995,
		visual_2d_verified=True,
		is_polish_photo_no_notice=True,
		current_year=2026,
	)
	assert not dec_late.eligible
	assert '1993' in dec_late.reason


def test_commons_dedup_cache_reuses_category_and_dhashes(tmp_path) -> None:
	import io
	from PIL import Image, ImageDraw
	import commons_dedup

	im = Image.new('RGB', (400, 300), (230, 220, 200))
	dr = ImageDraw.Draw(im)
	dr.rectangle([40, 40, 200, 250], fill=(20, 60, 120))
	dr.line([0, 290, 399, 10], fill=(10, 10, 10), width=6)
	local_path = tmp_path / 'sample.jpg'
	im.save(local_path, quality=85)

	thumb_buf = io.BytesIO()
	im.resize((128, 96)).save(thumb_buf, format='JPEG', quality=85)
	thumb_bytes = thumb_buf.getvalue()

	api_calls: list[str] = []

	class _MockReq:
		def __init__(self, data):
			self._data = data

		def submit(self):
			return self._data

	class _MockSite:
		def simple_request(self, **kwargs):
			key = kwargs.get('list') or kwargs.get('prop') or ''
			api_calls.append(key)
			if kwargs.get('list') == 'categorymembers':
				return _MockReq({'query': {'categorymembers': [{'title': 'File:Cached_Item.jpg'}]}})
			if kwargs.get('prop') == 'imageinfo':
				return _MockReq({
					'query': {
						'pages': {
							'1': {'title': 'File:Cached_Item.jpg', 'imageinfo': [{'width': 1200, 'height': 900, 'thumburl': 'https://mock/cached.jpg'}]},
						}
					}
				})
			return _MockReq({'query': {}})

	cache: dict[str, object] = {}
	with mock.patch.object(commons_dedup, '_fetch_bytes', return_value=thumb_bytes) as fetch_mock:
		m1 = commons_dedup.find_commons_higher_res_matches(
			_MockSite(),
			local_path,
			categories=('Braslaŭ',),
			cache=cache,
		)
		m2 = commons_dedup.find_commons_higher_res_matches(
			_MockSite(),
			local_path,
			categories=('Braslaŭ',),
			cache=cache,
		)

	assert len(m1) == 1 and len(m2) == 1
	assert fetch_mock.call_count == 1
	assert api_calls == ['categorymembers', 'imageinfo']


def test_commons_dedup_skips_non_raster_files_and_handles_urlparamnormal(tmp_path) -> None:
	import io
	from PIL import Image, ImageDraw
	import commons_dedup

	im = Image.new('RGB', (400, 300), (240, 230, 210))
	dr = ImageDraw.Draw(im)
	dr.rectangle([30, 30, 220, 260], fill=(30, 80, 140))
	local_path = tmp_path / 'book.jpg'
	im.save(local_path, quality=85)

	thumb_buf = io.BytesIO()
	im.resize((128, 96)).save(thumb_buf, format='JPEG', quality=85)
	thumb_bytes = thumb_buf.getvalue()

	queried_titles: list[str] = []

	class _MockReq:
		def __init__(self, data=None, err=None):
			self._data = data
			self._err = err

		def submit(self):
			if self._err is not None:
				raise self._err
			return self._data

	class _MockSite:
		def simple_request(self, **kwargs):
			if kwargs.get('list') == 'categorymembers':
				return _MockReq({
					'query': {
						'categorymembers': [
							{'title': 'File:Broken_Book.pdf'},
							{'title': 'File:Scan.djvu'},
							{'title': 'File:Bad_Thumb.tif'},
							{'title': 'File:Good_Match.jpg'},
						]
					}
				})
			if kwargs.get('prop') == 'imageinfo':
				titles = kwargs['titles']
				queried_titles.append(titles)
				if 'File:Bad_Thumb.tif' in titles:
					return _MockReq(err=RuntimeError('urlparamnormal: Could not normalize image parameters'))
				return _MockReq({
					'query': {
						'pages': {
							'1': {'title': 'File:Good_Match.jpg', 'imageinfo': [{'width': 1200, 'height': 900, 'thumburl': 'https://mock/good.jpg'}]},
						}
					}
				})
			return _MockReq({'query': {}})

	with mock.patch.object(commons_dedup, '_fetch_bytes', return_value=thumb_bytes):
		matches = commons_dedup.find_commons_higher_res_matches(
			_MockSite(),
			local_path,
			categories=('Polish-language books',),
		)

	assert all('.pdf' not in t and '.djvu' not in t for t in queried_titles)
	assert len(matches) == 1
	assert matches[0]['title'] == 'File:Good_Match.jpg'
