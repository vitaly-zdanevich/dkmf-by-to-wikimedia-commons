'''Upload curated, visually & legally verified Batch 18 (13 Gomel Palace paintings & high-res icons).

Covers frameless 19th-century historical paintings, Paskevich family portraits, and
high-resolution (up to 1080x1355) Orthodox icons from the Gomel Palace and Park Ensemble:
- Adam Idźkowski (1798-1879): View of Gomel Palace and Park
- January Suchodolski (1797-1875): Storming of Akhaltsikhe Fortress (1837)
- Alfred Schouppé (1812-1899): Receiving the 20-Million-Ruble War Indemnity in Tabriz (1845)
- 3 Paskevich/Volkonsky family portraits (1801-1853)
- 7 high-resolution 19th-century Gomel Palace icons (720x811 to 1080x1355).
'''

import hashlib
import json
import os
from pathlib import Path
import time
from typing import Any

from commons_ops import (
	DEFAULT_PYWIKIBOT_DIR,
	build_commons_wikitext,
	check_commons_sha1,
	upload_to_commons,
)
from dkmf_client import parse_exhibit_json
from rights import evaluate_rights


ITEMS: list[dict[str, Any]] = [
	{
		'slug': 'zhivopis-vid-gomelskogo-dvorca',
		'filename': 'Adam Idzkowski - View of Gomel Palace and Park (19th century) - Gomel Palace and Park Ensemble.jpg',
		'author_wikitext': '{{Creator:Adam Idźkowski}}',
		'author_death_years': {'Ідзкоўскі Адам': 1879},
		'date_wikitext': '{{other date|between|1834|1879}}',
		'description_en': 'Oil painting "View of Gomel Palace and Park" (1834–1879) by Polish architect and painter Adam Idźkowski (1798–1879), who redesigned the Gomel Palace complex for Field Marshal Ivan Paskevich. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Адам Ідзкоўскі (1798–1879). «Від Гомельскага палаца і парка» (1834–1879). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Адам Идзковский (1798–1879). «Вид Гомельского дворца и парка» (1834–1879). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Adam Idźkowski', 'Gomel Palace complex', 'Gomel'),
	},
	{
		'slug': 'zhivopis-shturm-kreposti-ahalcih',
		'filename': 'January Suchodolski - Storming of Akhaltsikhe Fortress (1837) - Gomel Palace and Park Ensemble.jpg',
		'author_wikitext': '{{Creator:January Suchodolski}}',
		'author_death_years': {'Сухадольскі Януарый': 1875},
		'date_wikitext': '1837',
		'description_en': 'Battle painting "Storming of Akhaltsikhe Fortress" (1837) by Polish-Belarusian painter January Suchodolski (1797–1875), from the Paskevich family collection at Gomel Palace, depicting the August 1828 Russo-Turkish War assault. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Януарый Сухадольскі (1797–1875). «Штурм крэпасці Ахалцых» (1837) са збору Паскевічаў. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Януарий Суходольский (1797–1875). «Штурм крепости Ахалцих» (1837) из коллекции Паскевичей. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('January Suchodolski', 'Akhaltsikhe', 'Russo-Turkish War (1828–1829)', 'Gomel Palace complex'),
	},
	{
		'slug': 'zhivopis-poluchenie-kontribucii',
		'filename': 'Alfred Schouppe - Receiving the 20-Million-Ruble War Indemnity in Tabriz (1845) - Gomel Palace and Park Ensemble.jpg',
		'author_wikitext': '{{Creator:Alfred Schouppé}}',
		'author_death_years': {'Шуппе Альфрэд': 1899},
		'date_wikitext': '1845',
		'description_en': 'Historical painting "Receiving the 20-Million-Ruble Indemnity in Tabriz" (1845) by Alfred Schouppé (1812–1899), from the Paskevich collection, depicting the Persian war indemnity payment following the 1828 Treaty of Turkmenchay. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Альфрэд Шупэ (1812–1899). «Атрыманне кантрыбуцыі ў Таўрызе» (1845) са збору Паскевічаў. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Альфред Шуппе (1812–1899). «Получение 20 миллионов рублей контрибуции в Тавризе» (1845) из коллекции Паскевичей. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Alfred Schouppé', 'Ivan Paskevich', 'Gomel Palace complex'),
	},
	{
		'slug': 'portret-balashova-aleksandra-ivanovna',
		'filename': 'Portrait of Aleksandra Ivanovna Balashova nee Paskevich (1834-1851) - Gomel Palace and Park Ensemble.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|between|1834|1851}}',
		'description_en': '19th-century portrait of Aleksandra Ivanovna Balashova (née Paskevich, 1820–1844), eldest daughter of Field Marshal Ivan Paskevich (1834–1851). Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Партрэт Аляксандры Іванаўны Балашовай (народжанай Паскевіч, 1820–1844), старэйшай дачкі І. Ф. Паскевіча (1834–1851). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Портрет Александры Ивановны Балашовой (урожд. Паскевич, 1820–1844), старшей дочери И. Ф. Паскевича (1834–1851). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Ivan Paskevich', 'Gomel Palace complex'),
	},
	{
		'slug': 'portret-kurakina-elizaveta-mihajilovna',
		'filename': 'Portrait of Elizaveta Mikhailovna Kurakina nee Volkonskaya as a child (1853) - Gomel Palace and Park Ensemble.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '1853',
		'description_en': '1853 childhood portrait of Elizaveta Mikhailovna Kurakina (née Princess Volkonskaya, 1843–1921). Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Дзіцячы партрэт Лізаветы Міхайлаўны Куракінай (народжанай Валконскай, 1843–1921) (1853). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Детский портрет Елизаветы Михайловны Куракиной (урожд. Волконской, 1843–1921) (1853). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Gomel Palace complex',),
	},
	{
		'slug': 'zhivopis-paskevich-anna-osipovna',
		'filename': 'Portrait of Anna Osipovna Paskevich, mother of Ivan Paskevich (1801-1820) - Gomel Palace and Park Ensemble.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|between|1801|1820}}',
		'description_en': 'Early 19th-century portrait of Anna Osipovna Paskevich (née Korobanka / Karabankova, 1766–1829), mother of Field Marshal Ivan Paskevich (1801–1820). Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Партрэт Ганны Восіпаўны Паскевіч (1766–1829), маці І. Ф. Паскевіча (1801–1820). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Портрет Анны Осиповны Паскевич (1766–1829), матери И. Ф. Паскевича (1801–1820). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Ivan Paskevich', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-savaof-2',
		'filename': 'Icon of God the Father Sabaoth from Rechytsa and Dobrush Districts (1850-1900) - Gomel Palace and Park Ensemble.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|between|1850|1900}}',
		'description_en': 'Second half of the 19th-century Belarusian icon of God the Father (Lord Sabaoth) with the dove of the Holy Spirit, originating from Rechytsa and Dobrush Districts. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Саваоф» (1850–1900), паходзіць з Рэчыцкага і Добрушскага раёнаў. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Саваоф» (1850–1900), бытовала в Речицком и Добрушском районах. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'God the Father in art', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-rozhdestvo-hristovo-7',
		'filename': 'Icon of the Nativity of Christ with Adoration of the Shepherds (1850-1900) - Gomel Palace and Park Ensemble.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|between|1850|1900}}',
		'description_en': 'Second half of the 19th-century oil-on-wood icon of the Nativity of Christ and Adoration of the Shepherds. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Нараджэнне Хрыстова» (1850–1900). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Рождество Христово» (1850–1900). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', '19th-century religious paintings', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-gospod-vsederzhitel-4',
		'filename': 'Folk icon of Christ Pantocrator in crown with painted flowers (1850-1900) - Gomel Palace and Park Ensemble.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|between|1850|1900}}',
		'description_en': 'Second half of the 19th-century Belarusian folk icon of crowned Christ Pantocrator holding an open Gospel book flanked by decorative blossoms, originating from Gomel. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Народны абраз «Гасподзь Уседзяржыцель» у кароне з кветкамі (1850–1900), бытаваў у Гомелі. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Народная икона «Господь Вседержитель» в короне с цветами (1850–1900), бытовала в Гомеле. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Christ Pantocrator', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-preobrazhenie',
		'filename': 'Icon of the Transfiguration of Christ from Gomel (1801-1850) - Gomel Palace and Park Ensemble.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|between|1801|1850}}',
		'description_en': 'First half of the 19th-century icon of the Transfiguration of Jesus on Mount Tabor formerly kept in Gomel (1801–1850). Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Праабражэнне Гасподняе» (1801–1850), бытаваў у Гомелі. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Преображение Господне» (1801–1850), бытовала в Гомеле. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Jesus Christ', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-bogomater-kazanskaja-27',
		'filename': 'Folk icon of Our Lady of Kazan with floral corners (1850-1900) - Gomel Palace and Park Ensemble.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|between|1850|1900}}',
		'description_en': 'Second half of the 19th-century Belarusian folk icon of Our Lady of Kazan with painted flowers in the upper corners, originating from Gomel Region. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Народны абраз «Маці Божая Казанская» (1850–1900), паходзіць з Гомельскай вобласці. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Народная икона «Богоматерь Казанская» (1850–1900), бытовала в Гомельской области. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Our Lady of Kazan', 'Icons of Virgin Mary', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-trinadcatiklejimovaja-2',
		'filename': 'Thirteen-compartment Orthodox icon with Resurrection and Twelve Great Feasts (1790-1810) - Gomel Palace and Park Ensemble.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '{{other date|between|1790|1810}}',
		'description_en': 'Turn-of-the-19th-century thirteen-compartment Orthodox icon centering on the Resurrection and Descent into Hell surrounded by the Twelve Great Feasts (1790–1810). Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Трынаццацікляймовы абраз «Уваскрэсенне Хрыстова з дванаццаццю святамі» (1790–1810). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Тринадцатиклеймовая икона «Воскресение Христово с двунадесятыми праздниками» (1790–1810). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '18th-century icons', '19th-century icons', 'Resurrection of Christ in art', 'Orthodox icons', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-sobor-arhistratiga-mihaila',
		'filename': 'Icon of the Synaxis of Archangel Michael from Skitok village, Gomel District (1880) - Gomel Palace and Park Ensemble.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'date_wikitext': '1880',
		'description_en': '1880 multi-figure Orthodox icon of the Synaxis of Archangel Michael and the Bodiless Powers, originating from Skitok village in Gomel District. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Сабор Архістратыга Міхаіла» (1880), паходзіць з в. Скіток Гомельскага раёна. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Собор Архистратига Михаила» (1880), бытовала в д. Скиток Гомельского района. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Michael', 'Orthodox icons', 'Gomel Palace complex'),
	},
]


def main() -> None:
	'''Upload all 13 verified Batch 18 Gomel Palace works to Commons and audit.'''
	os.environ['PYWIKIBOT_DIR'] = DEFAULT_PYWIKIBOT_DIR
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	base_dir = Path('downloads/batch18')
	receipts_path = Path('batch18_receipts.json')
	receipts: list[dict[str, Any]] = json.loads(receipts_path.read_text(encoding='utf-8')) if receipts_path.exists() else []
	done_slugs = {r['slug'] for r in receipts if r.get('status') in ('uploaded', 'duplicate_sha1')}
	total = len(ITEMS)

	for idx, spec in enumerate(ITEMS, start=1):
		slug = spec['slug']
		if slug in done_slugs:
			print(f'[{idx}/{total}] Already done: {slug}', flush=True)
			continue

		raw = json.loads((base_dir / f'{slug}.json').read_text(encoding='utf-8'))
		rec = parse_exhibit_json(raw)
		local_img = base_dir / f'{slug}.jpg'
		img_bytes = local_img.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()

		decision = evaluate_rights(
			rec,
			visual_2d_verified=True,
			author_death_years=spec['author_death_years'],
			allow_anonymous_override=False,
			current_year=2026,
		)
		if not decision.eligible:
			raise RuntimeError(f'Legal check failed for {slug}: {decision.reason}')

		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{idx}/{total}] SKIP dup SHA-1 {slug}: {dups}', flush=True)
			receipts.append({'slug': slug, 'status': 'duplicate_sha1', 'existing': dups, 'sha1': sha1_hex})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding='utf-8')
			continue

		wikitext = build_commons_wikitext(
			rec,
			decision,
			description_en=spec['description_en'],
			description_be=spec['description_be'],
			description_ru=spec['description_ru'],
			author_wikitext=spec['author_wikitext'],
			date_wikitext=spec['date_wikitext'],
			categories=spec['categories'],
			image_url=rec.image_urls[0],
			use_artwork_template=True,
		)

		summary = f'Upload public domain Gomel Palace painting/icon from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
		result = upload_to_commons(
			local_path=local_img,
			target_filename=spec['filename'],
			wikitext=wikitext,
			summary=summary,
		)
		if result['sha1'].lower() != sha1_hex.lower() or result['size'] != len(img_bytes):
			raise RuntimeError(f'Post-upload verification mismatch for {slug}: {result}')

		receipts.append({
			'slug': slug,
			'status': 'uploaded',
			'commons_title': result['title'],
			'commons_url': result['url'],
			'sha1': sha1_hex,
			'bytes': len(img_bytes),
			'license': decision.license_wikitext,
			'source_url': rec.detail_url,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding='utf-8')
		print(f'[{idx}/{total}] UPLOADED {result["title"]}', flush=True)
		time.sleep(0.8)

	# Built-in Commons audit
	uploaded_titles = [r['commons_title'] for r in receipts if r.get('status') == 'uploaded']
	all_cats: set[str] = set()
	bad: list[tuple[str, str]] = []
	for i in range(0, len(uploaded_titles), 40):
		res = commons_site.simple_request(
			action='query',
			titles='|'.join(uploaded_titles[i:i + 40]),
			prop='categories',
			cllimit='max',
		).submit()
		for p in res['query']['pages'].values():
			t = p['title']
			for c in p.get('categories', []):
				ct = c['title']
				all_cats.add(ct)
				low = ct.lower()
				if any(k in low for k in ['error', 'incorrect', 'unknown (other)', 'problem', 'untagged', 'no license']):
					bad.append((t, ct))

	cat_list = sorted(all_cats)
	redlinks: list[str] = []
	for i in range(0, len(cat_list), 50):
		cres = commons_site.simple_request(action='query', titles='|'.join(cat_list[i:i + 50])).submit()
		for p in cres['query']['pages'].values():
			if 'missing' in p:
				redlinks.append(p['title'])

	print(f'BATCH 18 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
