'''Embed Batches 17-27 Wikimedia Commons uploads into 26 relevant Wikipedia articles.

Targets sparse and zero-image articles across Belarusian (be), Russian (ru), Polish (pl),
and English (en) Wikipedias. Supports `--dry-run` to verify exact section anchors and
duplicate-file guards before performing live edits.
'''

import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR


EDITS: list[dict[str, Any]] = [
	{
		'lang': 'pl',
		'title': 'Adam Idźkowski',
		'anchor': '== Upamiętnienie ==',
		'mode': 'before',
		'files': [
			(
				'Adam Idzkowski - View of Gomel Palace and Park (19th century) - Gomel Palace and Park Ensemble.jpg',
				'Widok pałacu i parku w Homlu (XIX w., ze zbiorów kompleksu pałacowo-parkowego w Homlu)',
			),
		],
		'summary': 'Add public domain painting of Gomel Palace and Park by Adam Idźkowski from Wikimedia Commons',
	},
	{
		'lang': 'be',
		'title': 'Януар Іванавіч Сухадольскі',
		'anchor': '== Літаратура ==',
		'mode': 'before',
		'files': [
			(
				'January Suchodolski - Storming of Akhaltsikhe Fortress (1837) - Gomel Palace and Park Ensemble.jpg',
				'«Штурм крэпасці Ахалцыхе» (1837), Гомельскі палацава-паркавы ансамбль',
			),
		],
		'summary': 'Дададзена карціна Януара Сухадольскага «Штурм крэпасці Ахалцыхе» (1837) з Вікісховішча',
	},
	{
		'lang': 'ru',
		'title': 'Братья Байковы',
		'anchor': '== Источники ==',
		'mode': 'before',
		'files': [
			(
				'Fyodor Baykov - Group of Uhlans of the Era of Nicholas I (1850-1890) - Hrodna Historical and Archaeological Museum.jpg',
				'Ф. И. Байков. «Группа улан времён Николая I» (вторая половина XIX в., Гродненский государственный историко-археологический музей)',
			),
		],
		'summary': 'Добавлена картина Ф. И. Байкова из собрания Гродненского историко-археологического музея',
	},
	{
		'lang': 'ru',
		'title': 'Дряпаченко, Иван Кириллович',
		'anchor': '== Примечания ==',
		'mode': 'before',
		'files': [
			(
				'Ivan Dryapachenko - Study of Tsar Nicholas II at the Imperial Stavka in Mogilev (1917) - Mogilev Regional Museum.jpg',
				'И. К. Дряпаченко. «Кабинет Николая II в Царской Ставке в Могилёве» (1917), Могилёвский областной краеведческий музей',
			),
		],
		'summary': 'Добавлена картина И. К. Дряпаченко «Кабинет Николая II в Царской Ставке в Могилёве» (1917)',
	},
	{
		'lang': 'be',
		'title': 'Стаўка Вярхоўнага Галоўнакамандуючага',
		'anchor': '== Літаратура ==',
		'mode': 'before',
		'files': [
			(
				'Ivan Dryapachenko - Study of Tsar Nicholas II at the Imperial Stavka in Mogilev (1917) - Mogilev Regional Museum.jpg',
				'Іван Драпачанка. «Кабінет Мікалая II у Царскай Стаўцы ў Магілёве» (1917), Магілёўскі абласны краязнаўчы музей',
			),
		],
		'summary': 'Дададзена карціна І. Драпачанкі «Кабінет Мікалая II у Царскай Стаўцы ў Магілёве» (1917)',
	},
	{
		'lang': 'be',
		'title': 'Аляксандр Пацей',
		'anchor': '== Літаратура ==',
		'mode': 'before',
		'files': [
			(
				'Coffin portrait medallion of Aleksander Pociej (1750-1800) - Slonim Regional Museum.jpg',
				'Пахавальны медальён Аляксандра Пацея (другая палова XVIII ст., Слонімскі краязнаўчы музей)',
			),
		],
		'summary': 'Дададзены пахавальны медальён Аляксандра Пацея са Слонімскага краязнаўчага музея',
	},
	{
		'lang': 'en',
		'title': 'Lake Naroch offensive',
		'anchor': '==Results==',
		'mode': 'before',
		'gallery_heading': None,
		'files': [
			(
				'Roman Salavei - Soldier writing in trench on Ksendzovskoye Lake near Pastavy (1916-1917) - Hrodna Museum.jpg',
				'Russian soldier writing a letter in a trench on the shore of Ksendzovskoye Lake near Pastavy (photo by Roman Salavei, 85th Vyborg Infantry Regiment, 1916)',
			),
			(
				'Roman Salavei - 11th Company moving up for attack in snowy forest (1916-1917) - Hrodna Museum.jpg',
				'11th Company of the 85th Vyborg Infantry Regiment advancing through a snowy forest near Pastavy (photo by Roman Salavei, 1916)',
			),
		],
		'summary': 'Add contemporary 1916 frontline photographs of the Lake Naroch / Pastavy sector by Roman Salavei from Wikimedia Commons',
	},
	{
		'lang': 'be',
		'title': 'Раман Якаўлевіч Салавей',
		'anchor': '== Сям’я ==',
		'mode': 'before',
		'files': [
			(
				'Roman Salavei - Photographic equipment cart of the 85th Vyborg Infantry Regiment (1914-1918) - Hrodna Museum.jpg',
				'Двуколка, на якой вазілася фотамаёмасць 85-га пяхотнага Выбаргскага палка (здымак Р. Салаўя, 1914–1918)',
			),
			(
				'Roman Salavei - Forward outpost near Mikulishki (1916-1917) - Hrodna Museum.jpg',
				'Перадавая застава ля в. Мікулішкі (здымак Р. Салаўя, 1916–1917)',
			),
		],
		'summary': 'Дададзены франтавыя фотаздымкі Рамана Салаўя са збору Гродзенскага гісторыка-археалагічнага музея',
	},
	{
		'lang': 'ru',
		'title': 'Дашкевич, Лев Урбанович',
		'anchor': '== Арест и научная деятельность ==',
		'mode': 'before',
		'files': [
			(
				'Leu Dashkievich - In Lewandowski artisanal nickel-plating workshop (1920-1929) - National Historical Museum of Belarus.jpg',
				'В кустарной никелировочной мастерской Левандовского (1920-е гг., фото Л. У. Дашкевича)',
			),
			(
				'Leu Dashkievich - Winter Forest near Minsk (1925-1927) - National Historical Museum of Belarus.jpg',
				'Зимний лес под Минском (1925–1927, фото Л. У. Дашкевича)',
			),
		],
		'summary': 'Добавлены исторические фотографии Л. У. Дашкевича из собрания Национального исторического музея Беларуси',
	},
	{
		'lang': 'be',
		'title': 'Спадчына (зборнік)',
		'anchor': '== Літаратура ==',
		'mode': 'before',
		'files': [
			(
				'Yanka Kupala - Autograph manuscript of poems Spadchyna, Siaviec, Run, Pershy snieh (1918) - Yanka Kupala Museum.jpg',
				'Аўтограф вершаў Янкі Купалы «Спадчына», «Сявец», «Рунь», «Першы сьнег» (лістапад 1918 г., Музей Янкі Купалы)',
			),
		],
		'summary': 'Дададзены аўтограф Янкі Купалы 1918 года з Дзяржаўнага літаратурнага музея Янкі Купалы',
	},
	{
		'lang': 'be',
		'title': 'Крывіч (часопіс)',
		'anchor': '== Гл. таксама ==',
		'mode': 'before',
		'files': [
			(
				'Kryvic Belarusian literary journal No. 1(7) edited by Vaclau Lastouski (Jan-Mar 1924) - Maksim Bahdanovich Museum Hrodna.jpg',
				'Вокладка часопіса «Крывіч» № 1 (7), студзень–сакавік 1924 г.',
			),
		],
		'summary': 'Дададзена вокладка часопіса «Крывіч» № 1 (7) за 1924 год',
	},
	{
		'lang': 'be',
		'title': 'Мядзельскі музей народнай славы',
		'anchor': '== Спасылкі ==',
		'mode': 'before',
		'files': [
			(
				'Icon of Saint Nicholas the Wonderworker on gold ground (19th century) - Myadzyel Museum.jpg',
				'Абраз «Святы Мікалай» (XIX ст.) са збору музея',
			),
			(
				'Minskiya Eparkhialnyya Vedomosti No. 20, Minsk Diocesan Gazette cover (15 September 1891) - Myadzyel Museum.jpg',
				'«Мінскія епархіяльныя ведамасці» № 20 (1891) са збору музея',
			),
		],
		'summary': 'Дададзены экспанаты са збору Мядзельскага музея народнай славы',
	},
	{
		'lang': 'be',
		'title': 'Навагрудскі гісторыка-краязнаўчы музей',
		'anchor': '== Спасылкі ==',
		'mode': 'before',
		'files': [
			(
				'Icon of Saint George the Victorious slaying the Dragon (1881-1900) - Navahrudak Museum.jpg',
				'Абраз «Святы Георгій Пераможца» (канец XIX ст.) са збору музея',
			),
			(
				'Icon of the Theotokos of the Burning Bush (19th century) - Navahrudak Museum.jpg',
				'Абраз «Маці Божая Неапалімая Купіна» (XIX ст.) са збору музея',
			),
		],
		'summary': 'Дададзены абразы XIX стагоддзя са збору Навагрудскага гісторыка-краязнаўчага музея',
	},
	{
		'lang': 'be',
		'title': 'Клічаўскі краязнаўчы музей',
		'anchor': '== Экспазіцыя ==',
		'mode': 'before',
		'files': [
			(
				'Icon of the Theotokos Unexpected Joy (19th century) - Klichau Museum.jpg',
				'Абраз «Маці Божая Неспадзяваная Радасць» (XIX ст.) са збору музея',
			),
			(
				'Belarusian-language BSSR forestry logging permit No. 56571 (1928) - Klichau Museum.jpg',
				'Лесарубачны білет № 56571 (1928) са збору музея',
			),
		],
		'summary': 'Дададзены экспанаты са збору Клічаўскага краязнаўчага музея',
	},
	{
		'lang': 'be',
		'title': 'Салігорскі краязнаўчы музей',
		'anchor': '== Крыніцы ==',
		'mode': 'before',
		'files': [
			(
				'Icon of Saint Alexander Nevsky and Saint Anna (1890-1899) - Salihorsk Museum.jpg',
				'Абраз «Святы Аляксандр Неўскі і Святая Ганна» (1890–1899) са збору музея',
			),
			(
				'Icon of Saint Nicholas the Wonderworker with open Gospel (1850-1855) - Salihorsk Museum.jpg',
				'Абраз «Мікалай Цудатворац» (сярэдзіна XIX ст.) са збору музея',
			),
		],
		'summary': 'Дададзены абразы XIX стагоддзя са збору Салігорскага краязнаўчага музея',
	},
	{
		'lang': 'be',
		'title': 'Музейны комплекс гісторыі і культуры Аршаншчыны',
		'anchor': '== Літаратура ==',
		'mode': 'before',
		'files': [
			(
				'Postcard Orsha, Steamboat Piers, Saint Elijah Church and Catholic Church (1901) - Orsha Museum Complex.jpg',
				'Паштоўка «Орша. Параходныя прыстані, Ільінская царква і касцёл» (1901) са збору музея',
			),
			(
				'Postcard Orsha No. 8, Railway Station (1904) - Orsha Museum Complex.jpg',
				'Паштоўка «Орша. № 8. Вакзал» (1904) са збору музея',
			),
		],
		'summary': 'Дададзены гістарычныя паштоўкі Оршы пачатку XX стагоддзя са збору музея',
	},
	{
		'lang': 'be',
		'title': 'Бабруйскі краязнаўчы музей',
		'anchor': '== Літаратура ==',
		'mode': 'before',
		'files': [
			(
				'Icon of the Resurrection of Christ with Twelve Great Feasts (1790-1812) - Babruysk Museum.jpg',
				'Абраз «Уваскрасенне Хрыстова» з дванаццаццю святамі (1790–1812) са збору музея',
			),
			(
				'Icon of the Intercession of the Most Holy Theotokos (19th century) - Babruysk Museum.jpg',
				'Абраз «Пакроў Прасвятой Багародзіцы» (XIX ст.) са збору музея',
			),
		],
		'summary': 'Дададзены абразы са збору Бабруйскага краязнаўчага музея',
	},
	{
		'lang': 'be',
		'title': 'Карэліцкі раённы краязнаўчы музей',
		'anchor': '== Крыніцы ==',
		'mode': 'before',
		'files': [
			(
				'Icon of the Resurrection of Christ with Twelve Great Feasts on dark border (19th century) - Karelichy Museum.jpg',
				'Абраз «Уваскрэсенне Хрыстова» з 12 клеймамі (XIX ст.) са збору музея',
			),
			(
				'Icon of the Burning Bush with ochre border (1881-1900) - Karelichy Museum.jpg',
				'Абраз «Маці Божая Неапалімая Купіна» (канец XIX ст.) са збору музея',
			),
		],
		'summary': 'Дададзены абразы XIX стагоддзя са збору Карэліцкага раённага краязнаўчага музея',
	},
	{
		'lang': 'be',
		'title': 'Свіслацкі гісторыка-краязнаўчы музей',
		'anchor': '== Спасылкі ==',
		'mode': 'before',
		'files': [
			(
				'Icon of Christ Pantocrator with open Gospel (1801-1830) - Svislach Museum.jpg',
				'Абраз «Хрыстос» (пачатак XIX ст.) са збору музея',
			),
			(
				'Icon of Our Lady of Vladimir (1801-1830) - Svislach Museum.jpg',
				'Абраз «Маці Божая Уладзімірская» (пачатак XIX ст.) са збору музея',
			),
		],
		'summary': 'Дададзены абразы пачатку XIX стагоддзя са збору Свіслацкага гісторыка-краязнаўчага музея',
	},
	{
		'lang': 'be',
		'title': 'Калінкавіцкі дзяржаўны краязнаўчы музей',
		'anchor': '== Літаратура ==',
		'mode': 'before',
		'files': [
			(
				'Folk icon of the Three-handed Theotokos with floral borders (19th century) - Kalinkavichy Museum.jpg',
				'Абраз «Багародзіца Траеручыца» (XIX ст.) са збору музея',
			),
			(
				'Icon of the Resurrection of Christ with Twelve Great Feasts (19th century) - Kalinkavichy Museum.jpg',
				'Абраз «Уваскрасенне з 12-ю святамі» (XIX ст.) са збору музея',
			),
		],
		'summary': 'Дададзены абразы XIX стагоддзя са збору Калінкавіцкага краязнаўчага музея',
	},
	{
		'lang': 'be',
		'title': 'Горацкі раённы гісторыка-этнаграфічны музей',
		'anchor': '== Калекцыі ==',
		'mode': 'after_heading',
		'files': [
			(
				'Plan of the Town of Horki, Mogilev Governorate (1918 copy of 1887 survey) - Horki Museum.jpg',
				'План горада Горак Магілёўскай губерніі (1918, копія плана 1887 г.) са збору музея',
			),
		],
		'summary': 'Дададзены гістарычны план горада Горак са збору Горацкага раённага гісторыка-этнаграфічнага музея',
	},
	{
		'lang': 'be',
		'title': 'Чачэрскі гісторыка-этнаграфічны музей',
		'anchor': '== Літаратура ==',
		'mode': 'before',
		'files': [
			(
				'Icon of Saint Basil the Great (19th century) - Chachersk Museum.jpg',
				'Абраз «Святы Васіль» (XIX ст.) са збору музея',
			),
			(
				'Icon of Saint Nicholas the Wonderworker in mitre (19th century) - Chachersk Museum.jpg',
				'Абраз «Мікалай Цудатворац» (XIX ст.) са збору музея',
			),
		],
		'summary': 'Дададзены абразы XIX стагоддзя са збору Чачэрскага гісторыка-этнаграфічнага музея',
	},
	{
		'lang': 'be',
		'title': 'Слонімскі раённы краязнаўчы музей імя І. І. Стаброўскага',
		'anchor': '== Крыніцы ==',
		'mode': 'before',
		'files': [
			(
				'Coffin portrait medallion of Aleksander Pociej (1750-1800) - Slonim Regional Museum.jpg',
				'Пахавальны медальён Аляксандра Пацея (другая палова XVIII ст.) са збору музея',
			),
		],
		'summary': 'Дададзены пахавальны медальён Аляксандра Пацея са збору Слонімскага краязнаўчага музея',
	},
	{
		'lang': 'be',
		'title': 'Слуцкі краязнаўчы музей',
		'anchor': '== Гл. таксама ==',
		'mode': 'before',
		'files': [
			(
				'Slutsk Uyezd Zemstvo short-term emergency note 3 rubles (1918) - Slutsk Museum.jpg',
				'Кроткатэрміновая бона Слуцкага павятовага земства наміналам 3 рублі (1918) са збору музея',
			),
			(
				'Somir Yukhnin - Slutsk Motorcar Traffic postcard (1920s) - Slutsk Museum.jpg',
				'Фотапаштоўка Саміра Юхніна «Слуцк. Аўтамабільны рух» (1920-я гг.) са збору музея',
			),
		],
		'summary': 'Дададзены гістарычныя экспанаты са збору Слуцкага краязнаўчага музея',
	},
	{
		'lang': 'be',
		'title': 'Івянецкі музей традыцыйнай культуры',
		'anchor': '== Спасылкі ==',
		'mode': 'before',
		'files': [
			(
				'Icon of Saint Nicholas of Mozhaysk (1880-1899) - Ivyanets Museum.jpg',
				'Абраз «Мікола Мажайскі» (канец XIX ст.) са збору музея',
			),
			(
				'Icon of Our Lady of Smolensk Hodegetria (1880-1899) - Ivyanets Museum.jpg',
				'Абраз «Маці Божая Смаленская» (канец XIX ст.) са збору музея',
			),
		],
		'summary': 'Дададзены абразы канца XIX стагоддзя са збору Івянецкага музея традыцыйнай культуры',
	},
	{
		'lang': 'be',
		'title': 'Гудзевіцкі дзяржаўны літаратурна-краязнаўчы музей',
		'anchor': '== Гл. таксама ==',
		'mode': 'before',
		'files': [
			(
				'Icon of the Sorrowing Most Holy Theotokos (1675-1699) - Hudzievichy Museum.jpg',
				'Абраз «Журботная Найсвяцейшая Багародзіца» (канец XVII ст.) са збору музея',
			),
			(
				'Icon of the Burning Bush (1541-1570) - Hudzievichy Museum.jpg',
				'Абраз «Неапалімая Купіна» (сярэдзіна XVI ст.) са збору музея',
			),
		],
		'summary': 'Дададзены старажытныя абразы XVI–XVII стагоддзяў са збору Гудзевіцкага музея',
	},
]


def _format_block(lang: str, files: list[tuple[str, str]]) -> str:
	'''Format either a single thumbnail or a clean packed gallery block.'''
	prefix = {'be': 'Файл', 'ru': 'Файл', 'pl': 'Plik', 'en': 'File'}[lang]
	if len(files) == 1:
		fname, cap = files[0]
		return f'[[{prefix}:{fname}|thumb|{cap}]]\n'
	lines = ['<gallery mode="packed" heights="180">']
	for fname, cap in files:
		lines.append(f'{fname}|{cap}')
	lines.append('</gallery>\n')
	return '\n'.join(lines)


def main() -> None:
	'''Verify anchors (with --dry-run) or embed images into all 26 Wikipedia articles.'''
	dry_run = '--dry-run' in sys.argv
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	sites: dict[str, Any] = {}
	receipts_path = Path('wikipedia_wave2_receipts.json')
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

		# Skip if first file is already embedded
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

		block = _format_block(lang, spec['files'])
		if spec['mode'] == 'before':
			new_text = text.replace(anchor, f'\n{block}\n{anchor}', 1)
		elif spec['mode'] == 'after_heading':
			new_text = text.replace(anchor, f'{anchor}\n{block}', 1)
		else:
			raise ValueError(f'Unknown mode {spec["mode"]}')

		if dry_run:
			print(f'[{idx}/{len(EDITS)}] DRY-RUN OK: {lang}:{title} (anchor={anchor!r}, files={len(spec["files"])})', flush=True)
		else:
			page.text = new_text
			page.save(summary=spec['summary'])
			print(f'[{idx}/{len(EDITS)}] UPDATED: {lang}:{title}', flush=True)
			receipts.append({'lang': lang, 'title': title, 'status': 'updated', 'files': [f[0] for f in spec['files']]})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding='utf-8')
			time.sleep(1.5)
		ok += 1

	print(f'WIKIPEDIA WAVE 2 {"DRY-RUN" if dry_run else "LIVE"} COMPLETE: {ok}/{len(EDITS)}', flush=True)


if __name__ == '__main__':
	main()
