'''Create atomic Wikidata items for notable named paintings from Batches 18, 22, and 27.

Links each newly created Wikidata QID back to its Wikimedia Commons Artwork template
via `|wikidata = Q...`. Uses a single atomic `item.editEntity()` call per artwork
to minimize write lag and guarantees idempotency via `wikidata_batch18_22_receipts.json`.
'''

import json
import os
from pathlib import Path
import re
import time
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR
from wikidata_ops import get_wikidata_repo


ITEMS: list[dict[str, Any]] = [
	{
		'slug': 'kartina-vid-gomelskogo-dvorca-i-parka',
		'commons_file': 'Adam Idzkowski - View of Gomel Palace and Park (19th century) - Gomel Palace and Park Ensemble.jpg',
		'label_en': 'View of Gomel Palace and Park',
		'label_be': 'Від Гомельскага палаца і парка',
		'label_ru': 'Вид Гомельского дворца и парка',
		'desc_en': '19th-century painting by Adam Idźkowski',
		'desc_be': 'карціна Адама Ідзькоўскага (XIX ст.)',
		'desc_ru': 'картина Адама Идзьковского (XIX в.)',
		'creator_qid': 'Q4197915',
		'collection_qid': 'Q63114704',
		'year': None,
		'depicts_qids': ['Q2384554'],
		'source_url': 'https://dkmf.by/ru/exhibit/kartina-vid-gomelskogo-dvorca-i-parka',
	},
	{
		'slug': 'kartina-shturm-kreposti-ahalcihe',
		'commons_file': 'January Suchodolski - Storming of Akhaltsikhe Fortress (1837) - Gomel Palace and Park Ensemble.jpg',
		'label_en': 'Storming of Akhaltsikhe Fortress',
		'label_be': 'Штурм крэпасці Ахалцыхе',
		'label_ru': 'Штурм крепости Ахалцихе',
		'desc_en': '1837 battle painting by January Suchodolski',
		'desc_be': 'батальнае палатно Януара Сухадольскага (1837)',
		'desc_ru': 'батальная картина Януария Суходольского (1837)',
		'creator_qid': 'Q1259182',
		'collection_qid': 'Q63114704',
		'year': 1837,
		'depicts_qids': ['Q4072911'],
		'source_url': 'https://dkmf.by/ru/exhibit/kartina-shturm-kreposti-ahalcihe',
	},
	{
		'slug': 'kartina-priem-dvadcatimillionnoji-kontribucii-v-tavrize',
		'commons_file': 'Alfred Schouppe - Receiving the 20-Million-Ruble War Indemnity in Tabriz (1845) - Gomel Palace and Park Ensemble.jpg',
		'label_en': 'Receiving the 20-Million-Ruble War Indemnity in Tabriz',
		'label_be': 'Прыём дваццацімільённай кантрыбуцыі ў Таўрызе',
		'label_ru': 'Приём двадцатимиллионной контрибуции в Тавризе',
		'desc_en': '1845 historical painting by Alfred Schouppé',
		'desc_be': 'гістарычная карціна Альфрэда Шупэ (1845)',
		'desc_ru': 'историческая картина Альфреда Шуппе (1845)',
		'creator_qid': 'Q9147808',
		'collection_qid': 'Q63114704',
		'year': 1845,
		'depicts_qids': ['Q875512'],
		'source_url': 'https://dkmf.by/ru/exhibit/kartina-priem-dvadcatimillionnoji-kontribucii-v-tavrize',
	},
	{
		'slug': 'zhivopis-kabinet-nikolaja-ii-v-carskoji-stavke-v-mogileve',
		'commons_file': 'Ivan Dryapachenko - Study of Tsar Nicholas II at the Imperial Stavka in Mogilev (1917) - Mogilev Regional Museum.jpg',
		'label_en': 'Study of Tsar Nicholas II at the Imperial Stavka in Mogilev',
		'label_be': 'Кабінет Мікалая II у Царскай Стаўцы ў Магілёве',
		'label_ru': 'Кабинет Николая II в Царской Ставке в Могилёве',
		'desc_en': '1917 interior painting by Ivan Dryapachenko',
		'desc_be': 'карціна Івана Драпачанкі (1917)',
		'desc_ru': 'картина Ивана Дряпаченко (1917)',
		'creator_qid': 'Q24846373',
		'collection_qid': 'Q4299215',
		'year': 1917,
		'depicts_qids': [],
		'source_url': 'https://dkmf.by/ru/exhibit/zhivopis-kabinet-nikolaja-ii-v-carskoji-stavke-v-mogileve',
	},
	{
		'slug': 'zhivopis-vseslav-polockiji-sidit-v-porube',
		'commons_file': 'Jazep Drazdovich - Vseslav of Polotsk in the Dungeon (1923) - National Art Museum of Belarus.jpg',
		'label_en': 'Vseslav of Polotsk Sitting in the Dungeon',
		'label_be': 'Усяслаў Полацкі сядзіць у порубе',
		'label_ru': 'Всеслав Полоцкий сидит в порубе',
		'desc_en': '1923 painting by Jazep Drazdovich',
		'desc_be': 'карціна Язэпа Драздовіча (1923)',
		'desc_ru': 'картина Язепа Дроздовича (1923)',
		'creator_qid': 'Q3920081',
		'collection_qid': 'Q2584571',
		'year': 1923,
		'depicts_qids': ['Q497915'],
		'source_url': 'https://dkmf.by/ru/exhibit/zhivopis-vseslav-polockiji-sidit-v-porube',
	},
	{
		'slug': 'zhivopis-proshloe',
		'commons_file': 'Jazep Drazdovich - The Past (1927) - National Art Museum of Belarus.jpg',
		'label_en': 'The Past',
		'label_be': 'Мінулае',
		'label_ru': 'Прошлое',
		'desc_en': '1927 painting by Jazep Drazdovich',
		'desc_be': 'карціна Язэпа Драздовіча (1927)',
		'desc_ru': 'картина Язепа Дроздовича (1927)',
		'creator_qid': 'Q3920081',
		'collection_qid': 'Q2584571',
		'year': 1927,
		'depicts_qids': [],
		'source_url': 'https://dkmf.by/ru/exhibit/zhivopis-proshloe',
	},
	{
		'slug': 'zhivopis-portret-marka-shagala',
		'commons_file': 'Yury Pen - Portrait of Marc Chagall (1914) - National Art Museum of Belarus.jpg',
		'label_en': 'Portrait of Marc Chagall',
		'label_be': 'Партрэт Марка Шагала',
		'label_ru': 'Портрет Марка Шагала',
		'desc_en': '1914 painting by Yehuda Pen',
		'desc_be': 'карціна Юдаля Пэна (1914)',
		'desc_ru': 'картина Юделя Пэна (1914)',
		'creator_qid': 'Q1392303',
		'collection_qid': 'Q2584571',
		'year': 1914,
		'depicts_qids': ['Q93284'],
		'source_url': 'https://dkmf.by/ru/exhibit/zhivopis-portret-marka-shagala',
	},
	{
		'slug': 'zhivopis-zavtrak-avtoportret',
		'commons_file': 'Yury Pen - Breakfast, Self-Portrait (1932) - National Art Museum of Belarus.jpg',
		'label_en': 'Breakfast. Self-Portrait',
		'label_be': 'Сняданак. Аўтапартрэт',
		'label_ru': 'Завтрак. Автопортрет',
		'desc_en': '1932 self-portrait painting by Yehuda Pen',
		'desc_be': 'аўтапартрэт Юдаля Пэна (1932)',
		'desc_ru': 'автопортрет Юделя Пэна (1932)',
		'creator_qid': 'Q1392303',
		'collection_qid': 'Q2584571',
		'year': 1932,
		'depicts_qids': ['Q1392303'],
		'source_url': 'https://dkmf.by/ru/exhibit/zhivopis-zavtrak-avtoportret',
	},
	{
		'slug': 'zhivopis-na-verande-vecherom-fi-shaljapin-s-semeji',
		'commons_file': 'Konstantin Korovin - On the Veranda in the Evening, Feodor Chaliapin with Family (1920) - National Art Museum of Belarus.jpg',
		'label_en': 'On the Veranda in the Evening (Feodor Chaliapin with Family)',
		'label_be': 'На верандзе ўвечары (Ф. І. Шаляпін з сям’ёй)',
		'label_ru': 'На веранде вечером (Ф. И. Шаляпин с семьёй)',
		'desc_en': '1920 painting by Konstantin Korovin',
		'desc_be': 'карціна Канстанціна Каровіна (1920)',
		'desc_ru': 'картина Константина Коровина (1920)',
		'creator_qid': 'Q437792',
		'collection_qid': 'Q2584571',
		'year': 1920,
		'depicts_qids': ['Q189164'],
		'source_url': 'https://dkmf.by/ru/exhibit/zhivopis-na-verande-vecherom-fi-shaljapin-s-semeji',
	},
	{
		'slug': 'zhivopis-portret--vasilija-semenovicha-svaroga',
		'commons_file': 'Ilya Repin - Portrait of Vasily Semyonovich Svarog (1915) - National Art Museum of Belarus.jpg',
		'label_en': 'Portrait of Vasily Semyonovich Svarog',
		'label_be': 'Партрэт Васіля Сямёнавіча Сварога',
		'label_ru': 'Портрет Василия Семёновича Сварога',
		'desc_en': '1915 painting by Ilya Repin',
		'desc_be': 'карціна Ільі Рэпіна (1915)',
		'desc_ru': 'картина Ильи Репина (1915)',
		'creator_qid': 'Q172911',
		'collection_qid': 'Q2584571',
		'year': 1915,
		'depicts_qids': [],
		'source_url': 'https://dkmf.by/ru/exhibit/zhivopis-portret--vasilija-semenovicha-svaroga',
	},
	{
		'slug': 'zhivopis-portret-gindus-anni-grigorevni',
		'commons_file': 'Valentin Serov - Portrait of Anna Grigoryevna Gindus (1910) - National Art Museum of Belarus.jpg',
		'label_en': 'Portrait of Anna Grigoryevna Gindus',
		'label_be': 'Партрэт Ганны Рыгораўны Гіндус',
		'label_ru': 'Портрет Анны Григорьевны Гиндус',
		'desc_en': '1910 portrait painting by Valentin Serov',
		'desc_be': 'партрэт пэндзля Валянціна Сярова (1910)',
		'desc_ru': 'портрет кисти Валентина Серова (1910)',
		'creator_qid': 'Q217128',
		'collection_qid': 'Q2584571',
		'year': 1910,
		'depicts_qids': [],
		'source_url': 'https://dkmf.by/ru/exhibit/zhivopis-portret-gindus-anni-grigorevni',
	},
	{
		'slug': 'zhivopis-zhenskiji-portret-14',
		'commons_file': 'Ilya Mashkov - Female Portrait with Poppies (1908) - National Art Museum of Belarus.jpg',
		'label_en': 'Female Portrait',
		'label_be': 'Жаночы партрэт',
		'label_ru': 'Женский портрет',
		'desc_en': '1908 painting by Ilya Mashkov in the National Art Museum of Belarus',
		'desc_be': 'карціна Ільі Машкова (1908)',
		'desc_ru': 'картина Ильи Машкова (1908)',
		'creator_qid': 'Q2704611',
		'collection_qid': 'Q2584571',
		'year': 1908,
		'depicts_qids': [],
		'source_url': 'https://dkmf.by/ru/exhibit/zhivopis-zhenskiji-portret-14',
	},
	{
		'slug': 'zhivopis-v-tereme-moji-dom',
		'commons_file': 'Boris Kustodiev - In the Terem, My House (1914-1918) - National Art Museum of Belarus.jpg',
		'label_en': 'In the Terem (My House)',
		'label_be': 'У «цераме» (мой дом)',
		'label_ru': 'В «тереме» (мой дом)',
		'desc_en': 'painting by Boris Kustodiev in the National Art Museum of Belarus',
		'desc_be': 'карціна Барыса Кустодзіева (1914–1918)',
		'desc_ru': 'картина Бориса Кустодиева (1914–1918)',
		'creator_qid': 'Q313275',
		'collection_qid': 'Q2584571',
		'year': 1918,
		'depicts_qids': [],
		'source_url': 'https://dkmf.by/ru/exhibit/zhivopis-v-tereme-moji-dom',
	},
	{
		'slug': 'zhivopis-golubaja-chasovnja',
		'commons_file': 'Vitold Byalynitsky-Birulya - The Blue Chapel (1912) - National Art Museum of Belarus.jpg',
		'label_en': 'The Blue Chapel',
		'label_be': 'Блакітная капліца',
		'label_ru': 'Голубая часовня',
		'desc_en': '1912 painting by Vitold Byalynitsky-Birulya',
		'desc_be': 'карціна Вітольда Бялыніцкага-Бірулі (1912)',
		'desc_ru': 'картина Витольда Бялыницкого-Бирули (1912)',
		'creator_qid': 'Q1972194',
		'collection_qid': 'Q2584571',
		'year': 1912,
		'depicts_qids': [],
		'source_url': 'https://dkmf.by/ru/exhibit/zhivopis-golubaja-chasovnja',
	},
	{
		'slug': 'zhivopis-zimniji-pejizazh-vjatka-rotonda-v-aleksandrovskom-sadu',
		'commons_file': 'Stanislaw Zukowski - Winter Landscape, Vyatka, Rotunda in Alexander Garden (1921) - National Art Museum of Belarus.jpg',
		'label_en': 'Winter Landscape. Vyatka (Rotunda in Alexander Garden)',
		'label_be': 'Зімовы пейзаж. Вятка (Ратонда ў Аляксандраўскім садзе)',
		'label_ru': 'Зимний пейзаж. Вятка (Ротонда в Александровском саду)',
		'desc_en': '1921 painting by Stanisław Żukowski',
		'desc_be': 'карціна Станіслава Жукоўскага (1921)',
		'desc_ru': 'картина Станислава Жуковского (1921)',
		'creator_qid': 'Q2498462',
		'collection_qid': 'Q2584571',
		'year': 1921,
		'depicts_qids': [],
		'source_url': 'https://dkmf.by/ru/exhibit/zhivopis-zimniji-pejizazh-vjatka-rotonda-v-aleksandrovskom-sadu',
	},
]


def _make_claim(repo: Any, prop: str, target: Any) -> dict[str, Any]:
	'''Build a serialized Wikidata claim dictionary.'''
	import pywikibot

	claim = pywikibot.Claim(repo, prop)
	claim.setTarget(target)
	return claim.toJSON()


def main() -> None:
	'''Create atomic Wikidata artwork items and link them on Wikimedia Commons.'''
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	repo = get_wikidata_repo()
	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	receipts_path = Path('wikidata_batch18_22_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists():
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done = {r['slug']: r for r in receipts if r.get('qid')}

	for idx, spec in enumerate(ITEMS, start=1):
		slug = spec['slug']
		if slug in done and done[slug].get('commons_linked'):
			print(f'[{idx}/{len(ITEMS)}] Already done: {slug} ({done[slug]["qid"]})', flush=True)
			continue

		if slug in done:
			qid = done[slug]['qid']
		else:
			claims: list[dict[str, Any]] = []
			claims.append(_make_claim(repo, 'P31', pywikibot.ItemPage(repo, 'Q3305213')))
			claims.append(_make_claim(repo, 'P170', pywikibot.ItemPage(repo, spec['creator_qid'])))
			claims.append(_make_claim(repo, 'P195', pywikibot.ItemPage(repo, spec['collection_qid'])))
			file_page = pywikibot.FilePage(commons_site, f'File:{spec["commons_file"]}')
			claims.append(_make_claim(repo, 'P18', file_page))
			if spec.get('year'):
				claims.append(_make_claim(repo, 'P571', pywikibot.WbTime(year=spec['year'])))
			for dq in spec.get('depicts_qids', []):
				claims.append(_make_claim(repo, 'P180', pywikibot.ItemPage(repo, dq)))
			claims.append(_make_claim(repo, 'P973', spec['source_url']))

			payload = {
				'labels': {
					'en': {'language': 'en', 'value': spec['label_en']},
					'be': {'language': 'be', 'value': spec['label_be']},
					'ru': {'language': 'ru', 'value': spec['label_ru']},
				},
				'descriptions': {
					'en': {'language': 'en', 'value': spec['desc_en']},
					'be': {'language': 'be', 'value': spec['desc_be']},
					'ru': {'language': 'ru', 'value': spec['desc_ru']},
				},
				'claims': claims,
			}
			for attempt in range(1, 7):
				try:
					new_item = pywikibot.ItemPage(repo)
					new_item.editEntity(
						payload,
						summary=f'Create artwork item from State Catalog of the Museum Fund of the Republic of Belarus ({spec["source_url"]})',
					)
					break
				except Exception as exc:
					if 'maxlag' in str(exc).lower() and attempt < 6:
						wait_s = 30 * attempt
						print(f'[{idx}/{len(ITEMS)}] Wikidata maxlag spike (attempt {attempt}/6); waiting {wait_s}s...', flush=True)
						time.sleep(wait_s)
						continue
					raise
			qid = new_item.getID()
			print(f'[{idx}/{len(ITEMS)}] CREATED {qid} ({spec["label_en"]})', flush=True)
			time.sleep(1.0)

		cpage = pywikibot.Page(commons_site, f'File:{spec["commons_file"]}')
		text = cpage.get()
		if f'|wikidata = {qid}' not in text and f'|wikidata={qid}' not in text:
			if '|wikidata =' in text:
				new_text = re.sub(r'\|wikidata\s*=.*', f'|wikidata = {qid}', text, count=1)
			else:
				new_text = text.replace('{{Artwork\n', f'{{{{Artwork\n |wikidata = {qid}\n', 1)
			cpage.text = new_text
			cpage.save(summary=f'Link Wikidata item [[d:{qid}]]')
			print(f'[{idx}/{len(ITEMS)}] LINKED Commons -> {qid}', flush=True)
			time.sleep(1.0)

		rec_obj = {'slug': slug, 'qid': qid, 'commons_file': spec['commons_file'], 'commons_linked': True}
		receipts = [r for r in receipts if r['slug'] != slug] + [rec_obj]
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding='utf-8')

	print(f'WIKIDATA BATCH 18-27 COMPLETE: {len(receipts)}/{len(ITEMS)} items created & linked!', flush=True)


if __name__ == '__main__':
	main()
