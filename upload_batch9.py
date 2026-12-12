'''Upload curated, visually & legally verified Batch 9 (14 works from 1906-1930).

All 14 works are pre-1931 (public domain in the United States) by authors with
verified death years <= 1973 (Belarus public domain, including Belarus
pre-November 2024 grandfathering for Jazep Drazdovič d. 1954 and Konstantin
Yuon d. 1958, and <= 1946 URAA-safe for all other authors).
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
		'slug': 'zhivopis-oblepeshinskaja-na-loshadi',
		'filename': 'Panteleimon Lepeshinsky - Olga Borisovna Lepeshinskaya on Horseback (1919) - Karma Memorial Museum.jpg',
		'author_wikitext': 'Panteleimon Nikolaevich Lepeshinsky (1868–1944)',
		'author_death_years': {'Лепяшынскі Панцеляймон Мікалаевіч': 1944},
		'date_wikitext': '1919',
		'institution': '',
		'description_en': 'Oil painting "O. B. Lepeshinskaya on Horseback" (1919, oil on canvas mounted on wood, 51 × 42 cm) by Panteleimon Lepeshinsky. Collection of the P. N. Lepeshinsky Karma District Memorial Museum.',
		'description_be': 'Панцеляймон Лепяшынскі. «В. Б. Лепяшынская на кані» (1919, палатно на дрэве, алей, 51 × 42 см). Са збору Кармянскага раённага мемарыяльнага музея П. М. Лепяшынскага.',
		'description_ru': 'Пантелеймон Лепешинский. «О. Б. Лепешинская на лошади» (1919, холст на дереве, масло, 51 × 42 см). Из собрания Кормянского районного мемориального музея П. Н. Лепешинского.',
		'categories': (
			'Olga Lepeshinskaya',
			'Paintings in Belarus',
		),
	},
	{
		'slug': 'zhivopis-stolovaja-nikolaja-ii-v-stavke',
		'filename': 'Ivan Drapachenko - Dining Room of Nicholas II at the Stavka in Mogilev (1917) - Mogilev Regional Museum.jpg',
		'author_wikitext': 'Ivan Kirillovich Drapachenko (1882–1920)',
		'author_death_years': {'Драпачанка Іван Кірылавіч': 1920},
		'date_wikitext': '1917',
		'institution': '',
		'description_en': 'Oil painting "Dining Room of Nicholas II at the Stavka" in Mogilev (1917, oil on plywood, 44 × 63 cm) by Ivan Drapachenko. Collection of the E. R. Romanov Mogilev Regional Museum of Local Lore.',
		'description_be': 'Іван Драпачанка. «Сталовая Мікалая II у Стаўцы» ў Магілёве (1917, фанера, алей, 44 × 63 см). Са збору Магілёўскага абласнога краязнаўчага музея імя Е. Р. Раманава.',
		'description_ru': 'Иван Драпаченко. «Столовая Николая II в Ставке» в Могилёве (1917, фанера, масло, 44 × 63 см). Из собрания Могилёвского областного краеведческого музея имени Е. Р. Романова.',
		'categories': (
			'Mahilioŭ',
			'Paintings in Belarus',
		),
	},
	{
		'slug': 'zhivopis-sobor-v-stavke-nikolaja-ii',
		'filename': 'Ivan Drapachenko - Interior of Transfiguration Church at the Stavka of Nicholas II in Mogilev (1916) - Mogilev Regional Museum.jpg',
		'author_wikitext': 'Ivan Kirillovich Drapachenko (1882–1920)',
		'author_death_years': {'Драпачанка Іван Кірылавіч': 1920},
		'date_wikitext': '1916',
		'institution': '',
		'description_en': 'Oil painting "Cathedral at the Stavka of Nicholas II" showing the interior and northern iconostasis of the Transfiguration (Spasskaya) Church in Mogilev (1916, oil on canvas mounted on wood, 59 × 44 cm) by Ivan Drapachenko. Collection of the E. R. Romanov Mogilev Regional Museum of Local Lore.',
		'description_be': 'Іван Драпачанка. «Сабор у Стаўцы Мікалая II» — інтэр’ер Спаскай царквы ў Магілёве (1916, палатно на дрэве, алей, 59 × 44 см). Са збору Магілёўскага абласнога краязнаўчага музея імя Е. Р. Раманава.',
		'description_ru': 'Иван Драпаченко. «Собор в Ставке Николая II» — интерьер Спасской церкви в Могилёве (1916, холст на дереве, масло, 59 × 44 см). Из собрания Могилёвского областного краеведческого музея имени Е. Р. Романова.',
		'categories': (
			'Mahilioŭ',
			'Paintings in Belarus',
		),
	},
	{
		'slug': 'zhivopis-cerkov-v-mogileve',
		'filename': 'Ivan Drapachenko - Transfiguration Church in Mogilev (1916) - Mogilev Regional Museum.jpg',
		'author_wikitext': 'Ivan Kirillovich Drapachenko (1882–1920)',
		'author_death_years': {'Драпачанка Іван Кірылавіч': 1920},
		'date_wikitext': '1916',
		'institution': '',
		'description_en': 'Oil painting "Church in Mogilev" depicting the Vilna Baroque Transfiguration (Spasskaya) Church from the southwest (1916, oil on canvas mounted on wood, 58 × 44 cm) by Ivan Drapachenko. Collection of the E. R. Romanov Mogilev Regional Museum of Local Lore.',
		'description_be': 'Іван Драпачанка. «Царква ў Магілёве» — выява Спаскай царквы ў стылі віленскага барока з паўднёва-заходняга боку (1916, палатно на дрэве, алей, 58 × 44 см). Са збору Магілёўскага абласнога краязнаўчага музея імя Е. Р. Раманава.',
		'description_ru': 'Иван Драпаченко. «Церковь в Могилёве» — вид Спасской церкви в стиле виленского барокко с юго-западной стороны (1916, холст на дереве, масло, 58 × 44 см). Из собрания Могилёвского областного краеведческого музея имени Е. Р. Романова.',
		'categories': (
			'Mahilioŭ',
			'Paintings in Belarus',
		),
	},
	{
		'slug': 'graficheskiji-list-la-priere',
		'filename': 'Jacob Balgley - La Priere (1920-1930) - Museum of the History of Brest.jpg',
		'author_wikitext': '{{Creator:Jacob Balgley}}',
		'author_death_years': {'Балглей Яков': 1934},
		'date_wikitext': '{{other date|between|1920|1930}}',
		'institution': '',
		'description_en': 'Charcoal pencil drawing on paper "La Prière" (Prayer, 1920–1930, 28 × 19 cm) by Brest-born École de Paris artist Jacob Balgley (1891–1934). Collection of the Museum of the History of the City of Brest.',
		'description_be': 'Якаў Балглей. «La priere» («Малітва», 1920—1930, папера, вугальны аловак, 28 × 19 см). Са збору Музея гісторыі горада Брэста.',
		'description_ru': 'Яков Балглей. «La priere» («Мольба», 1920—1930, бумага, угольный карандаш, 28 × 19 см). Из собрания Музея истории города Бреста.',
		'categories': (
			'Jacob Balgley',
			'Brest, Belarus',
		),
	},
	{
		'slug': 'graficheskiji-list-beremennaja-rabotnica-etjud-k-kartine-ataka-zavoda-rabotnica',
		'filename': 'Nikolai Kasatkin - Pregnant Factory Worker, study (1906) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Nikolai Kasatkin}}',
		'author_death_years': {'Касаткин Н.А. Николай Алексеевич': 1930},
		'date_wikitext': '1906',
		'institution': '{{Institution:National Art Museum of the Republic of Belarus}}',
		'description_en': 'Watercolor and gouache study "Pregnant Factory Worker" (1906, paper, 46 × 23.3 cm) by Nikolai Kasatkin. Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Мікалай Касаткін. «Цяжарная работніца». Эцюд да карціны «Атака завода» (1906, папера, акварэль, гуаш, бялілы, 46 × 23,3 см). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Николай Касаткин. «Беременная работница». Этюд к картине «Атака завода» (1906, бумага, акварель, гуашь, белила, 46 × 23,3 см). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': (
			'Nikolai Kasatkin',
			'Drawings in the National Arts Museum of the Republic of Belarus',
		),
	},
	{
		'slug': 'graficheskiji-list-krestjanskaja-devushka',
		'filename': 'Abram Arkhipov - Peasant Girl (1917 pastel) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Abram Arkhipov}}',
		'author_death_years': {'Архипов А.Е. Абрам Ефимович': 1930},
		'date_wikitext': '1917',
		'institution': '{{Institution:National Art Museum of the Republic of Belarus}}',
		'description_en': 'Pastel on cardboard "Peasant Girl" (1917, 99 × 69.7 cm) by Abram Arkhipov. Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Абрам Архіпаў. «Сялянская дзяўчына» (1917, кардон, пастэль, 99 × 69,7 см). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Абрам Архипов. «Крестьянская девушка» (1917, картон, пастель, 99 × 69,7 см). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': (
			'Abram Arkhipov',
			'Drawings in the National Arts Museum of the Republic of Belarus',
		),
	},
	{
		'slug': 'graficheskiji-list-zarisovki-g-vilnjusa',
		'filename': 'Jazep Drazdovic - Sketches of Vilnius, Gediminas Hill (1924) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Jazep Drazdovič}}',
		'author_death_years': {'Драздовіч Язэп Нарцызавіч': 1954},
		'date_wikitext': '1924',
		'institution': '{{Institution:National Art Museum of the Republic of Belarus}}',
		'description_en': 'Pen and ink drawing "Sketches of Vilnius" showing a panoramic view toward Gediminas Hill and the Upper Castle (1924, paper, 16.5 × 25 cm) by Jazep Drazdovič. Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Язэп Драздовіч. «Замалёўкі г. Вільні» (1924, папера, пяро, туш, 16,5 × 25 см). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Язэп Дроздович. «Зарисовки г. Вильнюса» (1924, бумага, перо, тушь, 16,5 × 25 см). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': (
			'Drawings by Jazep Drazdovič',
			'Vilnius in art',
			'Drawings in the National Arts Museum of the Republic of Belarus',
		),
	},
	{
		'slug': 'graficheskiji-list-molodezhniji-hor',
		'filename': 'Jazep Drazdovic - Youth Choir (1927) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Jazep Drazdovič}}',
		'author_death_years': {'Драздовіч Язэп Нарцызавіч': 1954},
		'date_wikitext': '1927',
		'institution': '{{Institution:National Art Museum of the Republic of Belarus}}',
		'description_en': 'Pen and ink drawing "Youth Choir" depicting young singers gathered around a grand piano (1927, paper, 17.7 × 27.6 cm) by Jazep Drazdovič. Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Язэп Драздовіч. «Маладзёжны хор» (1927, папера, пяро, туш, 17,7 × 27,6 см). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Язэп Дроздович. «Молодёжный хор» (1927, бумага, перо, тушь, 17,7 × 27,6 см). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': (
			'Drawings by Jazep Drazdovič',
			'Drawings in the National Arts Museum of the Republic of Belarus',
		),
	},
	{
		'slug': 'graficheskiji-list-zarisovki-gor-vilnjusa',
		'filename': 'Jazep Drazdovic - Sketches of Vilnius, Old Town courtyard (1924) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Jazep Drazdovič}}',
		'author_death_years': {'Драздовіч Язэп Нарцызавіч': 1954},
		'date_wikitext': '1924',
		'institution': '{{Institution:National Art Museum of the Republic of Belarus}}',
		'description_en': 'Pen and ink drawing "Sketches of Vilnius" showing historic courtyards and a baroque church tower in Vilnius Old Town (1924, paper, 16.5 × 23.5 cm) by Jazep Drazdovič. Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Язэп Драздовіч. «Замалёўкі г. Вільні» (1924, папера, пяро, туш, 16,5 × 23,5 см). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Язэп Дроздович. «Зарисовки гор. Вильнюса» (1924, бумага, перо, тушь, 16,5 × 23,5 см). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': (
			'Drawings by Jazep Drazdovič',
			'Vilnius in art',
			'Drawings in the National Arts Museum of the Republic of Belarus',
		),
	},
	{
		'slug': 'grafchni-arkush-kaplca--kachanovchah-na-pnshchine',
		'filename': 'Jazep Drazdovic - Chapel in Kachanavichy in Pinsk Region (1926) - Navahrudak Museum.jpg',
		'author_wikitext': '{{Creator:Jazep Drazdovič}}',
		'author_death_years': {'Драздовіч Язэп Нарцызавіч': 1954},
		'date_wikitext': '1926',
		'institution': '',
		'description_en': 'Ink drawing "Chapel in Kachanavichy in the Pinsk Region" (1926, paper, 20.5 × 27 cm) by Jazep Drazdovič, gifted by the artist to Roman Letska, a student of the Navahrudak Belarusian Gymnasium. Collection of the Navahrudak Historical and Local Lore Museum.',
		'description_be': 'Язэп Драздовіч. «Капліца ў Качановічах на Піншчыне» (1926, папера, туш, 20,5 × 27 см). Падарунак аўтара Раману Лецку, вучню Навагрудскай беларускай гімназіі. З фондаў Навагрудскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Язэп Дроздович. «Часовня в Кочановичах в Пинском районе» (1926, бумага, тушь, 20,5 × 27 см). Подарок автора Роману Лецко, ученику Новогрудской белорусской гимназии. Из фондов Новогрудского историко-краеведческого музея.',
		'categories': (
			'Drawings by Jazep Drazdovič',
			'Pinsk District',
			'Navahrudak',
		),
	},
	{
		'slug': 'graficheskiji-list-portret-alekseja-vikulovicha-morozova',
		'filename': 'Valentin Serov - Portrait of Alexey Vikulovich Morozov (1909) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Valentin Serov}}',
		'author_death_years': {'Серов В.А. Валентин Александрович': 1911},
		'date_wikitext': '1909',
		'institution': '{{Institution:National Art Museum of the Republic of Belarus}}',
		'description_en': 'Colored pencil, sanguine, and white chalk portrait of Russian art collector Alexey Vikulovich Morozov (1909, paper on cardboard, 93.4 × 59.8 cm) by Valentin Serov. Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Валянцін Сяроў. «Партрэт Аляксея Вікулавіча Марозава» (1909, папера на кардоне, каляровы аловак, сангіна, бялілы, 93,4 × 59,8 см). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Валентин Серов. «Портрет Алексея Викуловича Морозова» (1909, бумага на картоне, цветной карандаш, сангина, белила, 93,4 × 59,8 см). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': (
			'Valentin Serov',
			'Drawings in the National Arts Museum of the Republic of Belarus',
		),
	},
	{
		'slug': 'graficheskiji-list-zimniji-pejizazh-ligachevo',
		'filename': 'Konstantin Yuon - Winter Landscape, Ligachevo (1918) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Konstantin Yuon}}',
		'author_death_years': {'Юон Канстанцін Фёдаравіч': 1958},
		'date_wikitext': '1918',
		'institution': '{{Institution:National Art Museum of the Republic of Belarus}}',
		'description_en': 'Gouache and tempera painting "Winter Landscape. Ligachevo" (1918, laid paper on cardboard, 46.8 × 62.2 cm) by Konstantin Yuon. Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Канстанцін Юон. «Зімовы пейзаж. Лігачова» (1918, папера вержэ на кардоне, гуаш, тэмпера, бялілы, 46,8 × 62,2 см). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Константин Юон. «Зимний пейзаж. Лигачёво» (1918, бумага верже на картоне, гуашь, темпера, белила, 46,8 × 62,2 см). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': (
			'Paintings by Konstantin Yuon',
			'Drawings in the National Arts Museum of the Republic of Belarus',
		),
	},
	{
		'slug': 'graficheskiji-list-zima-13',
		'filename': 'Arkadz Astapovic - Winter (1927 ink drawing) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Arkadz Astapovič (Аркадзь Астаповіч, 1896–1941)',
		'author_death_years': {'Астаповіч Аркадзь Антонавіч': 1941},
		'date_wikitext': '1927',
		'institution': '{{Institution:National Art Museum of the Republic of Belarus}}',
		'description_en': 'Panoramic ink drawing "Winter" (1927, ink on paper) by Belarusian graphic artist Arkadz Astapovič (1896–1941). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Аркадзь Астаповіч. «Зіма» (1927, папера, туш). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Аркадий Астапович. «Зима» (1927, бумага, тушь). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': (
			'Arkady Astapovich',
			'Drawings in the National Arts Museum of the Republic of Belarus',
		),
	},
]


def main() -> None:
	'''Upload Batch 9 (1906-1930) works and run built-in Commons audit.'''
	os.environ['PYWIKIBOT_DIR'] = DEFAULT_PYWIKIBOT_DIR
	import pywikibot

	pywikibot.config.put_throttle = 2.5
	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	receipts_path = Path('batch9_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists():
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_slugs = {r['slug'] for r in receipts if r.get('status') in ('uploaded', 'duplicate_sha1')}

	base_dir = Path('downloads/batch9')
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
			institution_template=spec['institution'],
		)

		summary = f'Upload public domain work from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
		time.sleep(1.0)

	# Built-in Commons audit
	uploaded_titles = [r['commons_title'] for r in receipts if r.get('status') == 'uploaded']
	res = commons_site.simple_request(
		action='query',
		titles='|'.join(uploaded_titles),
		prop='categories',
		cllimit='max',
	).submit()
	all_cats: set[str] = set()
	bad: list[tuple[str, str]] = []
	for p in res['query']['pages'].values():
		t = p['title']
		for c in p.get('categories', []):
			ct = c['title']
			all_cats.add(ct)
			low = ct.lower()
			if any(k in low for k in ['error', 'incorrect', 'unknown (other)', 'problem', 'invalid', 'untagged', 'no license']):
				bad.append((t, ct))

	cat_list = sorted(all_cats)
	redlinks: list[str] = []
	for i in range(0, len(cat_list), 50):
		cres = commons_site.simple_request(action='query', titles='|'.join(cat_list[i:i + 50])).submit()
		for p in cres['query']['pages'].values():
			if 'missing' in p:
				redlinks.append(p['title'])

	print(f'BATCH 9 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
