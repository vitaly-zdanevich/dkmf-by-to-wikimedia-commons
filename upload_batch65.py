'''Upload Batch 65 (visually verified flat 2D rare early books, title pages, and postcards 1591-1917 from dkmf.by).

Covers 18 curated flat 2D items drawn from `batch65_rare_books_maps` and
`batch66_books_1851_1930`, including:
- 1591 Moscow Church Slavonic "Triodion (Триодь цветная)" printed by Andronik
  Timofeyevich Nevezha (d. 1602), Vetka Museum (800x533)
- 1802 Vladimir Russian medical treatise translated from Friedrich Hoffmann
- 1811 Saint Petersburg Ivan Ryzhsky "Наука стихотворства" (Yakub Kolas Museum)
- 1849 Paris Adam Mickiewicz "Œuvres poétiques complètes" trans. Christien Ostrowski
- 1889 Kraków Zuzanna Morawska (pseud. A. z Dąbrowy, d. 1922) "Wieczory jesienne" (838x1291)
- 1892 Włodzimierz Spasowicz (d. 1906) "Pisma" contents page (850x1267)
- 1893 Saint Petersburg "Училище благочестія" Vol. II
- 1895 Warsaw Amand von Schweiger-Lerchenfeld "Geografia Powszechna illustrowana"
- 1896 Vitebsk Pavel Yakushevich (d. 1911) "Недуги школьнаго классицизма"
- 1896 Gustav von Schönberg (d. 1908) "Положеніе труда въ промышленности" (880x1239)
- 1897 Julian Antoni Łukaszkiewicz (d. 1937) "Przewodnik po Włoszech" (858x1266)
- 1898 Warsaw Gustav Krahmer / Włodzimierz Trąmpczyński "Syberya"
- 1899 Saint Petersburg Franz Mracek medical atlas Vol. XVI
- 1901 Saint Petersburg Vogt & Koch "Исторія нѣмецкой литературы" trans. A. L. Pogodin (d. 1947)
- 1901-1912 Russian Empire New Year greeting postcard "Съ Новымъ Годомъ"
- 1913 Wilno Maksim Bahdanovič "Вянок" cover (dedup-checked against existing Commons copies)
- 1901-1917 Saint Petersburg / Moscow A. L. Pogodin "Почему не говорятъ животныя"
- 1901-1917 Orsha Pushkin Public Library charity postcard reverse (Scherer, Nabholz & Co.)

Supports `--dry-run`, SHA-1 deduplication, cached perceptual Commons higher-res
deduplication, incremental receipts in `batch65_receipts.json`, and a post-upload
live Commons audit.
'''

import hashlib
import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from PIL import Image

from commons_dedup import find_commons_higher_res_matches
from commons_ops import (
	DEFAULT_PYWIKIBOT_DIR,
	DKMF_COMMON_CATEGORY,
	build_commons_wikitext,
	check_commons_sha1,
	upload_to_commons,
)
from dkmf_client import parse_exhibit_json
import rights


ITEMS: list[dict[str, Any]] = [
	# --- 1. Early Printed Books & Rare Title Pages (1591-1849) ---
	{
		'pool': 'batch65_rare_books_maps',
		'idx': 2,
		'filename': 'Triodion (Triod Tsvetnaya) printed by Andronik Timofeyevich Nevezha in Moscow (1591) - Vetka Museum.jpg',
		'description_en': 'Open spread of the Church Slavonic Pentecostarion ("Триодь цветная" / Triodion) printed in Moscow in 1591 by Andronik Timofeyevich Nevezha (d. 1602), showing an ornamental black-and-white floral woodcut headpiece and Cyrillic rubricated text in red and black ink (Vetka Museum of Old Believers and Belarusian Traditions named after F. R. Shklyarau).',
		'categories': ('Triodion', 'Church Slavonic-language books', '16th-century books', 'Books published in Moscow'),
		'rights_kwargs': {'author_death_year': 1602},
		'dedup_queries': ('Triodion 1591 Nevezha', 'Триодь цветная 1591'),
		'dedup_categories': ('Triodion', 'Church Slavonic-language books'),
	},
	{
		'pool': 'batch65_rare_books_maps',
		'idx': 35,
		'filename': 'Friedrich Hoffmann — Vrach sam sebe title page Vladimir (1802) - Museum of History of Medicine of Belarus.jpg',
		'description_en': 'Title page of the Russian translation of Friedrich Hoffmann (1660-1742) "Врачь самъ себѣ, или собраніе полезныхъ наставленій..." (The Physician to Himself), translated from Latin by Moscow Imperial University student Pyotr Ozerov and printed in Vladimir at the Provincial Government Press in 1802 (Museum of the History of Medicine of Belarus).',
		'categories': ('19th-century books', 'Russian-language books', 'Books published in Vladimir', 'Books about medicine', 'History of medicine'),
		'rights_kwargs': {},
		'dedup_queries': ('Врачь сам себе 1802', 'Hoffmann Vrach Vladimir'),
		'dedup_categories': ('Books published in Vladimir',),
	},
	{
		'pool': 'batch65_rare_books_maps',
		'idx': 40,
		'filename': 'Ivan Ryzhsky — Nauka stikhotvorstva title page Saint Petersburg (1811) - Yakub Kolas Museum.jpg',
		'description_en': 'Title page of "Наука стихотворства" (The Art of Versification) by Ivan Stepanovich Ryzhsky (1755-1811), member of the Imperial Russian Academy, printed in Saint Petersburg by V. Plavilshchikov in 1811 (from the personal collection at the Yakub Kolas State Literary Memorial Museum).',
		'categories': ('19th-century books', 'Russian-language books', 'Books published in Saint Petersburg', 'Books about literature'),
		'rights_kwargs': {'author_death_year': 1811},
		'dedup_queries': ('Наука стихотворства 1811', 'Рижский Наука стихотворства'),
		'dedup_categories': ('Books published in Saint Petersburg',),
	},
	{
		'pool': 'batch65_rare_books_maps',
		'idx': 55,
		'filename': 'Adam Mickiewicz — Oeuvres poetiques completes Vol. 1 title page Paris (1849) - Adam Mickiewicz House-Museum.jpg',
		'description_en': 'Title page spread of Tome I of "Œuvres poétiques complètes de Adam Mickiewicz" (1798-1855), third edition translated into French by Christien Ostrowski (1811-1882) and published in Paris by Plon Frères and Victor Lecou in 1849 (Adam Mickiewicz House-Museum in Navahrudak).',
		'categories': ('Adam Mickiewicz', 'French-language books', '19th-century books', 'Books published in Paris'),
		'rights_kwargs': {'author_death_year': 1882},
		'dedup_queries': ('Oeuvres poetiques completes Mickiewicz 1849',),
		'dedup_categories': ('Adam Mickiewicz',),
	},

	# --- 2. 19th- & Early 20th-Century Books, Covers & Postcards (1889-1917) ---
	{
		'pool': 'batch66_books_1851_1930',
		'idx': 19,
		'filename': 'Zuzanna Morawska (A. z Dabrowy) — Wieczory jesienne front cover Krakow (1889) - Dziarzynava Museum.jpg',
		'description_en': 'Front cover of "Wieczory jesienne. Opowiadanie matki" by Polish writer and educator Zuzanna Morawska (1848-1922, writing under the pseudonym A. z Dąbrowy), published in Kraków by G. Gebethner i Spółka in 1889 (Dziaržynava Estate-Museum).',
		'categories': ('Polish-language books', '19th-century books', 'Books published in Kraków'),
		'rights_kwargs': {'author_death_year': 1922},
		'dedup_queries': ('Wieczory jesienne Morawska', 'Wieczory jesienne Dabrowy'),
		'dedup_categories': ('Books published in Kraków',),
	},
	{
		'pool': 'batch66_books_1851_1930',
		'idx': 20,
		'filename': 'Wlodzimierz Spasowicz — Pisma table of contents page (1892) - Dziarzynava Museum.jpg',
		'description_en': 'Table of contents page ("Spis rzeczy") from a volume of "Pisma" (Collected Writings) by Polish-Belarusian jurist and literary critic Włodzimierz Spasowicz (1829-1906), listing "Życie i polityka margrabiego Wielopolskiego" and "O gminach i sądach gminnych w Królestwie polskiem", published in Saint Petersburg in 1892 (Dziaržynava Estate-Museum).',
		'categories': ('Włodzimierz Spasowicz', 'Polish-language books', '19th-century books', 'Books published in Saint Petersburg'),
		'rights_kwargs': {'author_death_year': 1906},
		'dedup_queries': ('Spasowicz Pisma 1892',),
		'dedup_categories': ('Włodzimierz Spasowicz',),
	},
	{
		'pool': 'batch66_books_1851_1930',
		'idx': 23,
		'filename': 'Uchilishche blagochestiya Vol. 2 title page Saint Petersburg (1893) - Kruhlaje Museum.jpg',
		'description_en': 'Title page spread of Volume II of "Училище благочестія, или примѣры христіанскихъ добродѣтелей, выбранные изъ житій святыхъ" (16th edition, illustrated with drawings by Academician F. G. Solntsev), published in Saint Petersburg by I. L. Tuzov in 1893 (Kruhlaje Regional Museum of History and Local Lore).',
		'categories': ('Russian-language books', '19th-century books', 'Books published in Saint Petersburg'),
		'rights_kwargs': {},
		'dedup_queries': ('Училище благочестия 1893',),
		'dedup_categories': ('Books published in Saint Petersburg',),
	},
	{
		'pool': 'batch66_books_1851_1930',
		'idx': 24,
		'filename': 'Amand von Schweiger-Lerchenfeld — Geografia Powszechna illustrowana Vol. 1 cover Warsaw (1895) - Lida Museum.jpg',
		'description_en': 'Front cover of Volume I of "Geografia Powszechna illustrowana" by Amand von Schweiger-Lerchenfeld (1846-1910), translated and supplemented into Polish by Prof. Karol Jurkiewicz (1822-1908) and published in Warsaw by Maurycy Orgelbrand in 1895, depicting Atlas bearing the globe (Lida Historical and Art Museum).',
		'categories': ('Polish-language books', '19th-century books', 'Books published in Warsaw', 'Books about geography'),
		'rights_kwargs': {'author_death_year': 1910},
		'dedup_queries': ('Geografia Powszechna Schweiger-Lerchenfeld',),
		'dedup_categories': ('Books about geography',),
	},
	{
		'pool': 'batch66_books_1851_1930',
		'idx': 26,
		'filename': 'Pavel Yakushevich — Nedugi shkolnogo klassitsizma title page Vitebsk (1896) - Maksim Bahdanovic Museum.jpg',
		'description_en': 'Title page of "Недуги школьнаго классицизма и мѣры для борьбы съ ними. Дидактическій этюдъ" by educator Pavel Gavrilovich Yakushevich (1861-1911), printed in Vitebsk at the Provincial Printing and Lithography Press in 1896 (Maksim Bahdanovič Literary Museum).',
		'categories': ('Russian-language books', '19th-century books', 'Books published in Viciebsk', 'Viciebsk'),
		'rights_kwargs': {'author_death_year': 1911},
		'dedup_queries': ('Недуги школьного классицизма Якушевич',),
		'dedup_categories': ('Books published in Viciebsk',),
	},
	{
		'pool': 'batch66_books_1851_1930',
		'idx': 27,
		'filename': 'Gustav von Schonberg — Polozhenie truda v promyshlennosti cover (1896) - Dziarzynava Museum.jpg',
		'description_en': 'Front cover of the Russian edition of "Положеніе труда въ промышленности" (Volume V of the series "Библіотека для самообразованія") by German economist Gustav von Schönberg (1839-1908), published in 1896 (Dziaržynava Estate-Museum).',
		'categories': ('Russian-language books', '19th-century books', 'Books about economics'),
		'rights_kwargs': {'author_death_year': 1908},
		'dedup_queries': ('Шенберг Положение труда 1896',),
		'dedup_categories': ('Books about economics',),
	},
	{
		'pool': 'batch66_books_1851_1930',
		'idx': 30,
		'filename': 'Julian Antoni Lukaszkiewicz — Przewodnik po Wloszech Art Nouveau cover (1897) - Dziarzynava Museum.jpg',
		'description_en': 'Red floral Art Nouveau front cover of "Przewodnik po Włoszech ze szczególnijszem uwzględnieniem Rzymu" (Guide to Italy with Particular Attention to Rome) by Fr. Julian Antoni Łukaszkiewicz (1857-1937), published in 1897 (Dziaržynava Estate-Museum).',
		'categories': ('Polish-language books', '19th-century books', 'Books about Italy'),
		'rights_kwargs': {'author_death_year': 1937},
		'dedup_queries': ('Przewodnik po Wloszech Lukaszkiewicz',),
		'dedup_categories': ('Books about Italy',),
	},
	{
		'pool': 'batch66_books_1851_1930',
		'idx': 31,
		'filename': 'Gustav Krahmer — Syberya i znaczenie wielkiej kolei syberyjskiej title page Warsaw (1898) - Maksim Bahdanovic Museum.jpg',
		'description_en': 'Title page spread of "Syberya i znaczenie wielkiej kolei syberyjskiej" (Siberia and the Significance of the Great Siberian Railway) by Gustav Krahmer (1839-1905), translated into Polish with a preface by Włodzimierz Trąmpczyński (1859-1914) and printed in Warsaw by Granowski i Sikorski in 1898 (Maksim Bahdanovič Literary Museum).',
		'categories': ('Polish-language books', '19th-century books', 'Books published in Warsaw', 'Books about Siberia'),
		'rights_kwargs': {'author_death_year': 1914},
		'dedup_queries': ('Syberya Krahmer Trampczynski',),
		'dedup_categories': ('Books about Siberia',),
	},
	{
		'pool': 'batch66_books_1851_1930',
		'idx': 35,
		'filename': 'Franz Mracek — Atlas sifilisa i venericheskikh boleznei Vol. 16 cover Saint Petersburg (1899) - Museum of History of Medicine of Belarus.jpg',
		'description_en': 'Front cover of the Russian edition of "Карманный медицинскій атласъ. Томъ XVI. Атласъ сифилиса и венерическихъ болѣзней" by Austrian dermatologist Prof. Dr. Franz Mracek (1848-1908), published in Saint Petersburg by the journal "Prakticheskaya Meditsina" (V. S. Ettinger) in 1899 (Museum of the History of Medicine of Belarus).',
		'categories': ('Russian-language books', '19th-century books', 'Books published in Saint Petersburg', 'Books about medicine', 'History of medicine', 'Syphilis'),
		'rights_kwargs': {'author_death_year': 1908},
		'dedup_queries': ('Mracek Atlas sifilisa', 'Мрацек Атлас сифилиса'),
		'dedup_categories': ('Syphilis',),
	},
	{
		'pool': 'batch66_books_1851_1930',
		'idx': 43,
		'filename': 'Friedrich Vogt and Max Koch — Istoriya nemetskoi literatury title page Saint Petersburg (1901) - Maksim Bahdanovic Museum.jpg',
		'description_en': 'Title page of "Исторія нѣмецкой литературы отъ древнѣйшихъ временъ до настоящаго времени" by Prof. Friedrich Vogt (1851-1923) and Prof. Max Koch (1855-1931), translated into Russian by Alexander Lvovich Pogodin (1872-1947) and printed in Saint Petersburg by Prosveshcheniye in 1901 (Maksim Bahdanovič Literary Museum).',
		'categories': ('Russian-language books', '20th-century books', 'Books published in Saint Petersburg', 'Books about literature'),
		'rights_kwargs': {'inject_authors': ['Фридрих Фогт / Макс Кох / А. Л. Погодин'], 'author_death_year': 1947},
		'dedup_queries': ('История немецкой литературы Фогт Кох 1901',),
		'dedup_categories': ('Books published in Saint Petersburg',),
	},
	{
		'pool': 'batch66_books_1851_1930',
		'idx': 59,
		'filename': 'Russian Empire New Year greeting postcard S Novym Godom (1901-1912) - Maksim Bahdanovic Museum.jpg',
		'description_en': 'Pre-revolutionary Russian Empire illustrated New Year greeting postcard inscribed "Съ Новымъ Годомъ." showing a couple beside a decorated tree, published between 1901 and 1912 (Maksim Bahdanovič Literary Museum).',
		'categories': ('New Year postcards', 'Postcards of the Russian Empire', 'Postcards of Russia'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Съ Новымъ Годомъ postcard', 'S Novym Godom postcard'),
		'dedup_categories': ('New Year postcards',),
	},
	{
		'pool': 'batch66_books_1851_1930',
		'idx': 61,
		'file_override': 'downloads/batch66_books_1851_1930/061_cropped.jpg',
		'filename': 'Maksim Bahdanovic — Vianok first edition front cover Wilno (1913) - Maksim Bahdanovic Museum.jpg',
		'description_en': 'Front cover of the first edition of "Вянок" (Vianok / Garland), the only lifetime poetry collection by Belarusian poet Maksim Bahdanovič (1891-1917), edited by Vacłaŭ Łastoŭski (1883-1938) and printed at Martin Kukhta Press in Wilno (dated 1913; Maksim Bahdanovič Literary Museum).',
		'categories': ('Maksim Bahdanovich', 'Belarusian-language books', 'Books published in Vilnius', '20th-century books'),
		'rights_kwargs': {'author_death_year': 1917},
		'dedup_queries': ('Vianok 1913', 'Вянок 1913', 'Багдановіч Вянок'),
		'dedup_categories': ('Maksim Bahdanovich', 'Belarusian-language books'),
	},
	{
		'pool': 'batch66_books_1851_1930',
		'idx': 68,
		'filename': 'Alexander Pogodin — Pochemu ne govoryat zhivotnyya title page Saint Petersburg and Moscow (1901-1917) - Maksim Bahdanovic Museum.jpg',
		'description_en': 'Title page spread of "Почему не говорятъ животныя. Къ вопросу о происхожденіи языка" (Why Animals Do Not Speak: On the Origin of Language) by Warsaw University professor Alexander Lvovich Pogodin (1872-1947), published in Saint Petersburg and Moscow by M. O. Wolff (Maksim Bahdanovič Literary Museum).',
		'categories': ('Russian-language books', '20th-century books', 'Books published in Saint Petersburg', 'Books published in Moscow'),
		'rights_kwargs': {'author_death_year': 1947},
		'dedup_queries': ('Почему не говорят животныя Погодин',),
		'dedup_categories': ('Books published in Saint Petersburg',),
	},
	{
		'pool': 'batch66_books_1851_1930',
		'idx': 72,
		'filename': 'Orsha Pushkin Public Library charity postcard reverse by Scherer Nabholz and Co (1901-1917) - Orsha Museum.jpg',
		'description_en': 'Reverse of a pre-revolutionary postcard ("№ 2. Орша. Видъ на Заднѣпровье") printed by Scherer, Nabholz & Co. in benefit of the Orsha Pushkin Public Library ("Изданіе въ пользу Городской Пушкинской библіотеки"), Universal Postal Union — Russia (Museum Complex of the History and Culture of Orsha Region).',
		'categories': ('Orša', 'Postcards of Belarus', 'Postcards of the Russian Empire'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
		'dedup_queries': ('Орша Вид на Заднепровье', 'Шерер Набгольц Орша'),
		'dedup_categories': ('Orša',),
	},
]


def main() -> None:
	'''Run Batch 65 validation, cached higher-res Commons dedup, upload, and live audit.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	pools: dict[str, dict[int, dict[str, Any]]] = {}
	for pool_name in sorted({item['pool'] for item in ITEMS}):
		meta_path = Path('downloads') / pool_name / 'candidates_meta.json'
		pools[pool_name] = {m['idx']: m for m in json.loads(meta_path.read_text(encoding='utf-8'))}

	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	# Pre-verify every target category exists and is not a redirect on Commons.
	all_cats = sorted({c for item in ITEMS for c in item['categories']} | {DKMF_COMMON_CATEGORY})
	missing_cats: list[str] = []
	redir_cats: list[str] = []
	for cat_name in all_cats:
		cat_page = pywikibot.Category(commons_site, f'Category:{cat_name}')
		if not cat_page.exists():
			missing_cats.append(cat_name)
		else:
			txt_low = cat_page.text.lower()
			if cat_page.isCategoryRedirect() or '{{catredir' in txt_low or '{{category redirect' in txt_low:
				redir_cats.append(cat_name)
	if missing_cats or redir_cats:
		raise RuntimeError(f'Category check failed: missing={missing_cats}, redir={redir_cats}')

	receipts_path = Path('batch65_receipts.json')
	receipts: list[dict[str, Any]] = (
		json.loads(receipts_path.read_text(encoding='utf-8')) if receipts_path.exists() else []
	)
	done_keys = {
		(r.get('pool'), r.get('idx'))
		for r in receipts
		if r.get('status') in ('uploaded', 'duplicate_sha1', 'commons_higher_res_exists')
	}

	dedup_cache: dict[str, Any] = {}
	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for pos, item in enumerate(ITEMS, 1):
		fname = item['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate target filename in ITEMS: {fname}')
		seen_filenames.add(fname)

		item_key = (item['pool'], item['idx'])
		if not dry_run and item_key in done_keys:
			print(f'[{pos}/{total}] Already done: {item_key} {fname}', flush=True)
			continue

		m = pools[item['pool']][item['idx']]
		raw_copy = dict(m['raw'])
		rkwargs = dict(item['rights_kwargs'])
		inject_authors = rkwargs.pop('inject_authors', None)
		if inject_authors:
			raw_copy['Authors'] = inject_authors
		rec = parse_exhibit_json(raw_copy)
		death_yr = rkwargs.pop('author_death_year', None)
		if death_yr is not None and rec.authors:
			rkwargs['author_death_years'] = {a: death_yr for a in rec.authors}

		dec = rights.evaluate_rights(
			rec,
			visual_2d_verified=True,
			current_year=2026,
			**rkwargs,
		)
		if not dec.eligible:
			raise RuntimeError(f'Item {item_key} ({fname}) rejected by rights gate: {dec.reason}')

		img_path = Path(item['file_override']) if item.get('file_override') else Path(m['file'])
		if not img_path.exists():
			raise FileNotFoundError(f'Missing image file: {img_path}')
		img_bytes = img_path.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()
		with Image.open(img_path) as im:
			img_w, img_h = im.size
		dims_tag = f'{img_w}x{img_h} px'

		wt = build_commons_wikitext(
			rec,
			dec,
			description_en=item['description_en'],
			categories=item['categories'],
			use_artwork_template=False,
			image_url=rec.image_urls[0],
		)

		if dry_run:
			tag = dec.license_wikitext.replace('\n', ' + ')
			print(f'[{pos}/{total}] DRY-RUN OK: {item_key} ({dims_tag}) {fname} | {tag}', flush=True)
			continue

		if item.get('dedup_queries') or item.get('dedup_categories'):
			matches = find_commons_higher_res_matches(
				commons_site,
				img_path,
				search_queries=item.get('dedup_queries', ()),
				categories=item.get('dedup_categories', ()),
				max_hamming=10,
				cache=dedup_cache,
			)
			if matches:
				top = matches[0]
				print(
					f'[{pos}/{total}] SKIP higher/equal-res exists {item_key}: '
					f'{top["title"]} ({top["width"]}x{top["height"]}, d={top["hamming"]})',
					flush=True,
				)
				receipts.append({
					'slug': rec.slug,
					'pool': item['pool'],
					'idx': item['idx'],
					'status': 'commons_higher_res_exists',
					'existing_title': top['title'],
					'existing_width': top['width'],
					'existing_height': top['height'],
					'hamming': top['hamming'],
					'local_width': img_w,
					'local_height': img_h,
					'source_url': rec.detail_url,
				})
				receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
				continue

		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{pos}/{total}] SKIP dup SHA-1 {item_key}: {dups}', flush=True)
			receipts.append({
				'slug': rec.slug,
				'pool': item['pool'],
				'idx': item['idx'],
				'status': 'duplicate_sha1',
				'existing': dups,
				'sha1': sha1_hex,
				'source_url': rec.detail_url,
			})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			continue

		summary = f'Upload public domain 2D rare book/postcard ({dims_tag}) from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
		result = upload_to_commons(
			local_path=img_path,
			target_filename=fname,
			wikitext=wt,
			summary=summary,
		)
		if result['sha1'].lower() != sha1_hex.lower() or result['size'] != len(img_bytes):
			raise RuntimeError(f'Post-upload verification mismatch for {item_key}: {result}')

		receipts.append({
			'slug': rec.slug,
			'pool': item['pool'],
			'idx': item['idx'],
			'status': 'uploaded',
			'commons_title': result['title'],
			'commons_url': result['url'],
			'sha1': sha1_hex,
			'bytes': len(img_bytes),
			'width': img_w,
			'height': img_h,
			'license': dec.license_wikitext,
			'source_url': rec.detail_url,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{pos}/{total}] UPLOADED {result["title"]}', flush=True)
		time.sleep(0.5)

	if dry_run:
		print(f'BATCH 65 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
		return

	uploaded_titles = [r['commons_title'] for r in receipts if r.get('status') == 'uploaded']
	all_used_cats: set[str] = set()
	bad: list[tuple[str, str]] = []
	for i in range(0, len(uploaded_titles), 20):
		params: dict[str, str] = {
			'action': 'query',
			'titles': '|'.join(uploaded_titles[i:i + 20]),
			'prop': 'categories',
			'cllimit': 'max',
		}
		while True:
			res = commons_site.simple_request(**params).submit()
			for p in res['query']['pages'].values():
				t = p['title']
				for c in p.get('categories', []):
					ct = c['title']
					all_used_cats.add(ct)
					low = ct.lower()
					if any(k in low for k in ('error', 'incorrect', 'unknown (other)', 'problem', 'untagged', 'no license', 'deletion')):
						bad.append((t, ct))
			if 'continue' not in res:
				break
			params.update(res['continue'])

	redlinks: list[str] = []
	cat_list = sorted(all_used_cats)
	for i in range(0, len(cat_list), 40):
		res = commons_site.simple_request(action='query', titles='|'.join(cat_list[i:i + 40])).submit()
		for p in res['query']['pages'].values():
			if 'missing' in p:
				redlinks.append(p['title'])
	print(
		f'BATCH 65 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, '
		f'redlinks={len(redlinks)} {redlinks}, '
		f'dedup_cache=(cats={len(dedup_cache.get("categories", {}))}, '
		f'info={len(dedup_cache.get("imageinfo", {}))}, '
		f'hashes={len(dedup_cache.get("dhashes", {}))})',
		flush=True,
	)


if __name__ == '__main__':
	main()
