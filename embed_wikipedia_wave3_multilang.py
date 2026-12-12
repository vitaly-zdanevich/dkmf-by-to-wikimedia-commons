'''Embed Batches 18-27 Wikimedia Commons uploads into 23 multi-language Wikipedia articles.

Covers Belarusian Classical Orthography (be-tarask: 14 articles), Ukrainian (uk: 1),
Polish (pl: 4), English (en: 3), and German (de: 1) Wikipedias. Supports `--dry-run`
to verify exact anchors and prevent duplicate embeddings before live edits.
'''

import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR


EDITS: list[dict[str, Any]] = [
	# --- be-tarask (14 articles) ---
	{
		'lang': 'be-tarask',
		'title': 'Слонімскі краязнаўчы музэй',
		'anchor': '== Зборы ==',
		'mode': 'after_heading',
		'files': [
			(
				'Coffin portrait medallion of Aleksander Pociej (1750-1800) - Slonim Regional Museum.jpg',
				'Пахавальны мэдальён Аляксандра Пацея (другая палова XVIII ст.) са збору музэю',
			),
		],
		'summary': 'Дададзены пахавальны мэдальён Аляксандра Пацея са Слонімскага краязнаўчага музэю',
	},
	{
		'lang': 'be-tarask',
		'title': 'Аляксандар Пацей',
		'anchor': '== Крыніцы ==',
		'mode': 'before',
		'files': [
			(
				'Coffin portrait medallion of Aleksander Pociej (1750-1800) - Slonim Regional Museum.jpg',
				'Пахавальны мэдальён Аляксандра Пацея (другая палова XVIII ст., Слонімскі краязнаўчы музэй)',
			),
		],
		'summary': 'Дададзены пахавальны мэдальён Аляксандра Пацея са Слонімскага краязнаўчага музэю',
	},
	{
		'lang': 'be-tarask',
		'title': 'Вянок (зборнік)',
		'anchor': '== Крыніцы ==',
		'mode': 'before',
		'files': [
			(
				'Maksim Bahdanovich - Vianok second edition cover designed by Jazep Horyd (Wilno, 1927) - Maksim Bahdanovich Museum.jpg',
				'Вокладка другога віленскага выданьня «Вянка» (1927, мастак Язэп Горыд)',
			),
		],
		'summary': 'Дададзена вокладка віленскага выданьня «Вянка» 1927 году працы Язэпа Горыда',
	},
	{
		'lang': 'be-tarask',
		'title': 'Януар Сухадольскі',
		'anchor': '== Крыніцы ==',
		'mode': 'before',
		'files': [
			(
				'January Suchodolski - Storming of Akhaltsikhe Fortress (1837) - Gomel Palace and Park Ensemble.jpg',
				'«Штурм крэпасьці Ахалцыхе» (1837), Гомельскі палацава-паркавы ансамбль',
			),
		],
		'summary': 'Дададзена карціна Януара Сухадольскага «Штурм крэпасьці Ахалцыхе» (1837)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Юзэф Ядкоўскі',
		'anchor': '== Крыніцы ==',
		'mode': 'before',
		'files': [
			(
				'Jozef Jodkowski - Batorowka and Post-Jesuit Church in Hrodna in the early 19th century (1920) - Hrodna Museum.jpg',
				'Юзэф Ядкоўскі. Батораўка і паезуіцкі касьцёл у Горадні (1920, Гарадзенскі гісторыка-археалягічны музэй)',
			),
			(
				'Jozef Jodkowski - New Castle in Hrodna from across the Neman (1926) - Hrodna Museum.jpg',
				'Юзэф Ядкоўскі. Новы замак у Горадні (здымак 1926 году)',
			),
		],
		'summary': 'Дададзены графічны аркуш і фотаздымак Юзэфа Ядкоўскага з Гарадзенскага музэю',
	},
	{
		'lang': 'be-tarask',
		'title': 'Нарачанская апэрацыя',
		'anchor': '[[Катэгорыя:Беларусь у Першай сусьветнай вайне]]',
		'mode': 'before',
		'files': [
			(
				'Roman Salavei - Soldier writing in trench on Ksendzovskoye Lake near Pastavy (1916-1917) - Hrodna Museum.jpg',
				'Салдат у акопе на беразе Ксяндзоўскага возера каля Паставаў (здымак Рамана Салаўя, 1916)',
			),
			(
				'Roman Salavei - 11th Company moving up for attack in snowy forest (1916-1917) - Hrodna Museum.jpg',
				'11-я рота 85-га Выбаргскага палка падцягваецца да атакі (здымак Рамана Салаўя, 1916)',
			),
		],
		'summary': 'Дададзены франтавыя фотаздымкі Рамана Салаўя 1916 году з пастаўскага ўчастку фронту',
	},
	{
		'lang': 'be-tarask',
		'title': 'Крывіч (часопіс)',
		'anchor': '== Крыніцы ==',
		'mode': 'before',
		'files': [
			(
				'Kryvic Belarusian literary journal No. 1(7) edited by Vaclau Lastouski (Jan-Mar 1924) - Maksim Bahdanovich Museum Hrodna.jpg',
				'Вокладка часопіса «Крывіч» № 1 (7), студзень–сакавік 1924 году',
			),
		],
		'summary': 'Дададзена вокладка часопіса «Крывіч» № 1 (7) за 1924 год',
	},
	{
		'lang': 'be-tarask',
		'title': 'Юдэль Пэн',
		'anchor': '</gallery>',
		'mode': 'gallery_append',
		'files': [
			(
				'Yury Pen - Portrait of Marc Chagall (1914) - National Art Museum of Belarus.jpg',
				'«Партрэт Марка Шагала» (1914), Нацыянальны мастацкі музэй Рэспублікі Беларусь',
			),
			(
				'Yury Pen - Breakfast, Self-Portrait (1932) - National Art Museum of Belarus.jpg',
				'«Сьняданак. Аўтапартрэт» (1932), Нацыянальны мастацкі музэй Рэспублікі Беларусь',
			),
		],
		'summary': 'Дададзены карціны Юдэля Пэна (1914 і 1932) у галерэю зь Вікісховішча',
	},
	{
		'lang': 'be-tarask',
		'title': 'Спадчына (зборнік)',
		'anchor': '== Крыніцы ==',
		'mode': 'before',
		'files': [
			(
				'Yanka Kupala - Autograph manuscript of poems Spadchyna, Siaviec, Run, Pershy snieh (1918) - Yanka Kupala Museum.jpg',
				'Аўтограф вершаў Янкі Купалы «Спадчына», «Сявец», «Рунь», «Першы сьнег» (лістапад 1918 году, Музэй Янкі Купалы)',
			),
		],
		'summary': 'Дададзены аўтограф Янкі Купалы 1918 году з Музэю Янкі Купалы',
	},
	{
		'lang': 'be-tarask',
		'title': 'Паўлінка (п’еса)',
		'anchor': '== Крыніцы ==',
		'mode': 'before',
		'files': [
			(
				'Yanka Kupala - Paulinka first edition title page (Saint Petersburg, 1913) - Yanka Kupala Museum.jpg',
				'Тытульны аркуш першага выданьня «Паўлінкі» (Пецярбург, 1913, Музэй Янкі Купалы)',
			),
		],
		'summary': 'Дададзены тытульны аркуш першага выданьня «Паўлінкі» (1913)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Гудзевіцкі дзяржаўны літаратурна-краязнаўчы музэй',
		'anchor': '== Вонкавыя спасылкі ==',
		'mode': 'before',
		'files': [
			(
				'Icon of the Sorrowing Most Holy Theotokos (1675-1699) - Hudzievichy Museum.jpg',
				'Абраз «Журботная Найсьвяцейшая Багародзіца» (канец XVII ст.) са збору музэю',
			),
			(
				'Icon of the Burning Bush (1541-1570) - Hudzievichy Museum.jpg',
				'Абраз «Неапалімая Купіна» (сярэдзіна XVI ст.) са збору музэю',
			),
		],
		'summary': 'Дададзены старажытныя абразы XVI–XVII стст. са збору Гудзевіцкага музэю',
	},
	{
		'lang': 'be-tarask',
		'title': 'Слуцкі краязнаўчы музэй',
		'anchor': '== Крыніцы ==',
		'mode': 'before',
		'files': [
			(
				'Slutsk Uyezd Zemstvo short-term emergency note 3 rubles (1918) - Slutsk Museum.jpg',
				'Кроткатэрміновая бона Слуцкага павятовага земства на 3 рублі (1918) са збору музэю',
			),
			(
				'Somir Yukhnin - Slutsk Motorcar Traffic postcard (1920s) - Slutsk Museum.jpg',
				'Фотапаштоўка Саміра Юхніна «Слуцак. Аўтамабільны рух» (1920-я гг.) са збору музэю',
			),
		],
		'summary': 'Дададзены гістарычныя экспанаты са збору Слуцкага краязнаўчага музэю',
	},
	{
		'lang': 'be-tarask',
		'title': 'Вацлаў Ластоўскі',
		'anchor': '== Сьветапогляд ==',
		'mode': 'before',
		'files': [
			(
				'Kryvic Belarusian literary journal No. 1(7) edited by Vaclau Lastouski (Jan-Mar 1924) - Maksim Bahdanovich Museum Hrodna.jpg',
				'Вокладка часопіса «Крывіч» № 1 (7) за 1924 год пад рэдакцыяй Вацлава Ластоўскага',
			),
		],
		'summary': 'Дададзена вокладка часопіса «Крывіч» пад рэдакцыяй Вацлава Ластоўскага (1924)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Вітольд Бялыніцкі-Біруля',
		'anchor': '</gallery>',
		'mode': 'gallery_append',
		'files': [
			(
				'Vitold Byalynitsky-Birulya - The Blue Chapel (1912) - National Art Museum of Belarus.jpg',
				'«Блакітная капліца» (1912), Нацыянальны мастацкі музэй Рэспублікі Беларусь',
			),
			(
				'Vitold Byalynitsky-Birulya - Winter Dream (1911) - National Art Museum of Belarus.jpg',
				'«Зімовы сон» (1911), Нацыянальны мастацкі музэй Рэспублікі Беларусь',
			),
			(
				'Vitold Byalynitsky-Birulya - Early Spring (1912) - National Art Museum of Belarus.jpg',
				'«Раньняя вясна» (1912), Нацыянальны мастацкі музэй Рэспублікі Беларусь',
			),
		],
		'summary': 'Дададзены арыгінальныя карціны Вітольда Бялыніцкага-Бірулі з Нацыянальнага мастацкага музэю',
	},
	# --- uk (1 article) ---
	{
		'lang': 'uk',
		'title': 'Дряпаченко Іван Кирилович',
		'anchor': '== Примітки ==',
		'mode': 'before',
		'files': [
			(
				'Ivan Dryapachenko - Study of Tsar Nicholas II at the Imperial Stavka in Mogilev (1917) - Mogilev Regional Museum.jpg',
				'Іван Дряпаченко. «Кабінет Миколи II у Царській Ставці в Могильові» (1917, Могильовський обласний краєзнавчий музей)',
			),
		],
		'summary': 'Додано картину Івана Дряпаченка 1917 року з Могильовського обласного краєзнавчого музею',
	},
	# --- pl (4 articles) ---
	{
		'lang': 'pl',
		'title': 'Jazep Drazdowicz',
		'anchor': '== Przypisy ==',
		'mode': 'before',
		'files': [
			(
				'Jazep Drazdovich - Vseslav of Polotsk in the Dungeon (1923) - National Art Museum of Belarus.jpg',
				'Jazep Drazdowicz, «Wsiesław Połocki w lochu» (1923, Narodowe Muzeum Sztuki Republiki Białorusi)',
			),
			(
				'Jazep Drazdovich - The Past (1927) - National Art Museum of Belarus.jpg',
				'Jazep Drazdowicz, «Przeszłość» (1927, Narodowe Muzeum Sztuki Republiki Białorusi)',
			),
		],
		'summary': 'Dodano obrazy Jazepa Drazdowicza z Narodowego Muzeum Sztuki Republiki Białorusi',
	},
	{
		'lang': 'pl',
		'title': 'Józef Jodkowski',
		'anchor': '== Odznaczenia ==',
		'mode': 'before',
		'files': [
			(
				'Jozef Jodkowski - Batorowka and Post-Jesuit Church in Hrodna in the early 19th century (1920) - Hrodna Museum.jpg',
				'Józef Jodkowski, «Batorówka i kościół po-jezuicki w pierwszej ćwierci XIX wieku» (1920, Muzeum Historyczno-Archeologiczne w Grodnie)',
			),
			(
				'Jozef Jodkowski - New Castle in Hrodna from across the Neman (1926) - Hrodna Museum.jpg',
				'Józef Jodkowski, Nowy Zamek w Grodnie (fotografia z 1926 r.)',
			),
		],
		'summary': 'Dodano grafikę i fotografię Józefa Jodkowskiego ze zbiorów muzeum w Grodnie',
	},
	{
		'lang': 'pl',
		'title': 'Witold Białynicki-Birula',
		'anchor': '== Przypisy ==',
		'mode': 'before',
		'files': [
			(
				'Vitold Byalynitsky-Birulya - The Blue Chapel (1912) - National Art Museum of Belarus.jpg',
				'Witold Białynicki-Birula, «Błękitna kaplica» (1912, Narodowe Muzeum Sztuki Republiki Białorusi)',
			),
			(
				'Vitold Byalynitsky-Birulya - Hour of Silence, Lake Udomlya (1911) - National Art Museum of Belarus.jpg',
				'Witold Białynicki-Birula, «Godzina ciszy. Jezioro Udomla» (1911)',
			),
		],
		'summary': 'Dodano obrazy Witolda Białynickiego-Biruli z Narodowego Muzeum Sztuki Republiki Białorusi',
	},
	{
		'lang': 'pl',
		'title': 'Bitwa nad jeziorem Narocz',
		'anchor': '</gallery>',
		'mode': 'gallery_append',
		'files': [
			(
				'Roman Salavei - Soldier writing in trench on Ksendzovskoye Lake near Pastavy (1916-1917) - Hrodna Museum.jpg',
				'Żołnierz rosyjski w okopie pod Postawami (fot. Roman Saławiej, 1916)',
			),
			(
				'Roman Salavei - 11th Company moving up for attack in snowy forest (1916-1917) - Hrodna Museum.jpg',
				'Piechota rosyjska przed atakiem w zaśnieżonym lesie pod Postawami (fot. Roman Saławiej, 1916)',
			),
		],
		'summary': 'Dodano archiwalne fotografie frontowe Romana Saławieja z 1916 roku',
	},
	# --- en (3 articles) ---
	{
		'lang': 'en',
		'title': 'Adam Idźkowski',
		'anchor': '== Commemoration ==',
		'mode': 'before',
		'files': [
			(
				'Adam Idzkowski - View of Gomel Palace and Park (19th century) - Gomel Palace and Park Ensemble.jpg',
				'View of Gomel Palace and Park by Adam Idźkowski (19th century, Gomel Palace and Park Ensemble)',
			),
		],
		'summary': 'Add public domain painting of Gomel Palace and Park by Adam Idźkowski from Wikimedia Commons',
	},
	{
		'lang': 'en',
		'title': 'Vitold Byalynitsky-Birulya',
		'anchor': '==References==',
		'mode': 'before',
		'files': [
			(
				'Vitold Byalynitsky-Birulya - The Blue Chapel (1912) - National Art Museum of Belarus.jpg',
				"''The Blue Chapel'' (1912), National Art Museum of the Republic of Belarus",
			),
			(
				'Vitold Byalynitsky-Birulya - Winter Dream (1911) - National Art Museum of Belarus.jpg',
				"''Winter Dream'' (1911), National Art Museum of the Republic of Belarus",
			),
		],
		'summary': 'Add public domain landscape paintings by Vitold Byalynitsky-Birulya from the National Art Museum of Belarus',
	},
	{
		'lang': 'en',
		'title': 'Alfred Schouppé',
		'anchor': '</gallery>',
		'mode': 'gallery_append',
		'files': [
			(
				'Alfred Schouppe - Receiving the 20-Million-Ruble War Indemnity in Tabriz (1845) - Gomel Palace and Park Ensemble.jpg',
				"''Receiving the 20-Million-Ruble War Indemnity in Tabriz'' (1845)",
			),
		],
		'summary': 'Add 1845 historical painting by Alfred Schouppé from the Gomel Palace and Park Ensemble',
	},
	# --- de (1 article) ---
	{
		'lang': 'de',
		'title': 'Schlacht am Naratsch-See',
		'anchor': '== Folgen ==',
		'mode': 'before',
		'files': [
			(
				'Roman Salavei - Soldier writing in trench on Ksendzovskoye Lake near Pastavy (1916-1917) - Hrodna Museum.jpg',
				'Russischer Soldat im Schützengraben am Ksendzovskoje-See bei Pastawy (Foto von Roman Salawej, 1916)',
			),
			(
				'Roman Salavei - 11th Company moving up for attack in snowy forest (1916-1917) - Hrodna Museum.jpg',
				'11. Kompanie des 85. Wyborger Infanterieregiments beim Vormarsch im verschneiten Wald (Foto von Roman Salawej, 1916)',
			),
		],
		'summary': 'Zeitgenössische Frontfotografien von Roman Salawej (1916) von Wikimedia Commons ergänzt',
	},
]


def _format_block(lang: str, files: list[tuple[str, str]]) -> str:
	'''Format either a single thumbnail or a packed gallery block.'''
	prefix = {'be-tarask': 'Файл', 'uk': 'Файл', 'pl': 'Plik', 'en': 'File', 'de': 'Datei'}[lang]
	if len(files) == 1:
		fname, cap = files[0]
		return f'[[{prefix}:{fname}|thumb|{cap}]]\n'
	lines = ['<gallery mode="packed" heights="180">']
	for fname, cap in files:
		lines.append(f'{fname}|{cap}')
	lines.append('</gallery>\n')
	return '\n'.join(lines)


def main() -> None:
	'''Verify anchors (with --dry-run) or embed images into 23 multi-language Wikipedia articles.'''
	dry_run = '--dry-run' in sys.argv
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	sites: dict[str, Any] = {}
	receipts_path = Path('wikipedia_wave3_multilang_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists() and not dry_run:
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_keys = {(r['lang'], r['title']) for r in receipts if r.get('status') in ('updated', 'already_present')}

	ok = 0
	for idx, spec in enumerate(EDITS, start=1):
		lang = spec['lang']
		title = spec['title']
		if not dry_run and (lang, title) in done_keys:
			print(f'[{idx}/{len(EDITS)}] Already done: {lang}:{title}', flush=True)
			ok += 1
			continue

		if lang not in sites:
			site = pywikibot.Site(lang, 'wikipedia')
			if not dry_run:
				site.login()
			sites[lang] = site
		site = sites[lang]
		page = pywikibot.Page(site, title)
		if not page.exists():
			raise RuntimeError(f'Missing page: {lang}:{title}')
		text = page.get()

		first_fn = spec['files'][0][0]
		if first_fn in text or first_fn.replace(' ', '_') in text:
			print(f'[{idx}/{len(EDITS)}] ALREADY PRESENT: {lang}:{title}', flush=True)
			if not dry_run:
				receipts.append({'lang': lang, 'title': title, 'status': 'already_present', 'files': [f[0] for f in spec['files']]})
				receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding='utf-8')
			ok += 1
			continue

		anchor = spec['anchor']
		if anchor not in text:
			raise RuntimeError(f'Anchor {anchor!r} not found in {lang}:{title}')

		mode = spec['mode']
		if mode == 'gallery_append':
			prefix = {'be-tarask': 'Файл', 'uk': 'Файл', 'pl': 'Plik', 'en': 'File', 'de': 'Datei'}[lang]
			gal_lines = '\n'.join(f'{prefix}:{fn}|{cap}' for fn, cap in spec['files'])
			new_text = text.replace(anchor, f'{gal_lines}\n{anchor}', 1)
		elif mode == 'before':
			block = _format_block(lang, spec['files'])
			new_text = text.replace(anchor, f'\n{block}\n{anchor}', 1)
		elif mode == 'after_heading':
			block = _format_block(lang, spec['files'])
			new_text = text.replace(anchor, f'{anchor}\n{block}', 1)
		else:
			raise ValueError(f'Unknown mode {mode}')

		if dry_run:
			print(f'[{idx}/{len(EDITS)}] DRY-RUN OK: {lang}:{title} (mode={mode}, files={len(spec["files"])})', flush=True)
		else:
			page.text = new_text
			page.save(summary=spec['summary'])
			print(f'[{idx}/{len(EDITS)}] UPDATED: {lang}:{title}', flush=True)
			receipts.append({'lang': lang, 'title': title, 'status': 'updated', 'files': [f[0] for f in spec['files']]})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding='utf-8')
			time.sleep(1.5)
		ok += 1

	print(f'WIKIPEDIA WAVE 3 MULTILANG {"DRY-RUN" if dry_run else "LIVE"} COMPLETE: {ok}/{len(EDITS)}', flush=True)


if __name__ == '__main__':
	main()
