'''Embed high-resolution (>=800px) Batch 80 Commons uploads into strictly direct-subject Wikipedia articles (Wave 20).

Strict quality gates enforced in code:
1. Every embedded file is verified live on Commons to exist AND have `max(width, height) >= 800` px.
2. Every embed uses universal `|thumb|` markup (never localized `|mini|`).
3. Strictly direct-subject matching only:
   - `Adam Mickiewicz Poezje complete illustrated edition edited by Tadeusz Pini title page (Navahrudak, 1931) - Baranavicy Museum.jpg` (1500x2065 px):
     embedded only on articles directly about the Navahrudak Mickiewicz Committee / Museum (`be`, `be-tarask`, `ru`, `pl`), editor `pl:Tadeusz Pini`, and the work printed on the title page (`pl:Księgi narodu polskiego i pielgrzymstwa polskiego`).
   - `H. T. Buckle Historya cywilizacyi w Anglii Polish title page with Baku library stamps (Warsaw, 1897) - Dziarzynava Museum.jpg` (833x1272 px):
     embedded only on articles directly about author Henry Thomas Buckle (`en`, `pl`, `ru`, `uk`), publisher Gebethner i Wolff (`pl`, `ru`), and abridgment author Osip Notovich (`en`, `ru`).
4. Skips `lt.wikipedia.org` and avoids over-illustrated articles.

Supports `--dry-run` and saves incremental receipts to `wikipedia_wave20_receipts.json`.
'''

import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR


MIN_LONG_EDGE_PX = 800

MICKIEWICZ_1931 = 'Adam Mickiewicz Poezje complete illustrated edition edited by Tadeusz Pini title page (Navahrudak, 1931) - Baranavicy Museum.jpg'
BUCKLE_1897 = 'H. T. Buckle Historya cywilizacyi w Anglii Polish title page with Baku library stamps (Warsaw, 1897) - Dziarzynava Museum.jpg'


EDITS: list[dict[str, Any]] = [
	# --- 1. Adam Mickiewicz Poezje (Navahrudak Mickiewicz Committee, ed. Tadeusz Pini, 1931, 1500x2065 px) ---
	{
		'lang': 'be',
		'title': 'Дом-музей Адама Міцкевіча',
		'anchor': '== Гісторыя ==',
		'files': [(MICKIEWICZ_1931, 'Тытульны аркуш поўнага ілюстраванага выдання «Poezje» Адама Міцкевіча (пад рэд. Тадэвуша Піні), выдадзенага Навагрудскім Міцкевічаўскім камітэтам у 1931 годзе')],
		'summary': 'Дададзены тытульны аркуш выдання Міцкевічаўскага камітэта ў Навагрудку 1931 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Дом-музэй Адама Міцкевіча',
		'anchor': '== Мінуўшчына ==',
		'files': [(MICKIEWICZ_1931, 'Тытульны аркуш поўнага ілюстраванага выданьня «Poezje» Адама Міцкевіча (пад рэд. Тадэвуша Піні), выдадзенага Наваградзкім Міцкевічаўскім камітэтам у 1931 годзе')],
		'summary': 'Дададзены тытульны аркуш выданьня Міцкевічаўскага камітэту ў Наваградку 1931 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Дом-музей Адама Мицкевича',
		'anchor': '== История ==',
		'files': [(MICKIEWICZ_1931, 'Титульный лист полного иллюстрированного издания «Poezje» Адама Мицкевича (под ред. Тадеуша Пини), выпущенного Новогрудским Мицкевичским комитетом в 1931 году')],
		'summary': 'Добавлен титульный лист издания Мицкевичского комитета в Новогрудке 1931 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Muzeum Adama Mickiewicza w Nowogródku',
		'anchor': '== Historia ==',
		'files': [(MICKIEWICZ_1931, 'Strona tytułowa kompletnego ilustrowanego wydania „Poezji” Adama Mickiewicza w opracowaniu Tadeusza Piniego, wydanego staraniem Komitetu Mickiewiczowskiego w Nowogródku w 1931 roku')],
		'summary': 'Dodano stronę tytułową wydania Komitetu Mickiewiczowskiego w Nowogródku z 1931 roku (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Tadeusz Pini',
		'anchor': '== Niektóre publikacje ==',
		'files': [(MICKIEWICZ_1931, 'Strona tytułowa wydania „Poezji” Adama Mickiewicza w opracowaniu Tadeusza Piniego (Nowogródek, 1931)')],
		'summary': 'Dodano stronę tytułową wydania „Poezji” A. Mickiewicza w opracowaniu T. Piniego z 1931 roku (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Księgi narodu polskiego i pielgrzymstwa polskiego',
		'anchor': '== Charakterystyka ==',
		'files': [(MICKIEWICZ_1931, 'Strona tytułowa nowogródzkiego wydania z 1931 roku obejmującego „Poezje” oraz „Księgi narodu i pielgrzymstwa polskiego” Adama Mickiewicza (oprac. Tadeusz Pini)')],
		'summary': 'Dodano stronę tytułową wydania z 1931 roku zawierającego „Księgi narodu i pielgrzymstwa polskiego” (dkmf.by)',
	},
	# --- 2. H. T. Buckle Historya cywilizacyi w Anglii (Notovich / Dobrowolski / Gebethner i Wolff, Warsaw 1897, 833x1272 px) ---
	{
		'lang': 'pl',
		'title': 'Henry Thomas Buckle',
		'anchor': '== Życiorys ==',
		'files': [(BUCKLE_1897, 'Strona tytułowa polskiego wydania popularnego wykładu „Historyi cywilizacyi w Anglii” H. T. Buckle’a w opracowaniu O. K. Notowicza i przekładzie Adama Dobrowolskiego (Warszawa, Gebethner i Wolff, 1897)')],
		'summary': 'Dodano stronę tytułową polskiego wydania „Historyi cywilizacyi w Anglii” z 1897 roku (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Gebethner i Wolff',
		'anchor': '== Historia ==',
		'files': [(BUCKLE_1897, 'Strona tytułowa „Historyi cywilizacyi w Anglii” H. T. Buckle’a wydanej nakładem Gebethnera i Wolffa w Warszawie w 1897 roku')],
		'summary': 'Dodano stronę tytułową książki wydanej przez Gebethnera i Wolffa w 1897 roku (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Гебетнер и Вольф (издательство)',
		'anchor': '== Примечания ==',
		'position': 'before',
		'files': [(BUCKLE_1897, 'Титульный лист польского издания «Истории цивилизации в Англии» Г. Т. Бокля, выпущенного издательством «Гебетнер и Вольф» в Варшаве в 1897 году')],
		'summary': 'Добавлен титульный лист варшавского издания «Гебетнер и Вольф» 1897 года (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Нотович, Осип Константинович',
		'anchor': '== Биография ==',
		'files': [(BUCKLE_1897, 'Титульный лист польского перевода популярного изложения «Истории цивилизации в Англии» Г. Т. Бокля, составленного О. К. Нотовичем (Варшава, 1897)')],
		'summary': 'Добавлен титульный лист польского издания изложения Бокля О. К. Нотовичем 1897 года (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Osip Notovich',
		'anchor': '==Career==',
		'files': [(BUCKLE_1897, 'Title page of the 1897 Warsaw Polish translation of Osip Notovich\'s popular abridgment of Henry Thomas Buckle\'s History of Civilization in England')],
		'summary': 'Added 1897 title page of Polish edition of Osip Notovich\'s abridgment of Buckle (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Бокль, Генри Томас',
		'anchor': '== Избранные труды ==',
		'files': [(BUCKLE_1897, 'Титульный лист варшавского издания «Истории цивилизации в Англии» Г. Т. Бокля (изложение О. К. Нотовича, перевод А. Добровольского, 1897)')],
		'summary': 'Добавлен титульный лист издания «Истории цивилизации в Англии» 1897 года (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Henry Thomas Buckle',
		'anchor': "==''History of Civilization in England''==",
		'files': [(BUCKLE_1897, 'Title page of the 1897 Warsaw Polish edition of Buckle\'s History of Civilization in England (popular abridgment by Osip Notovich, translated by Adam Dobrowolski)')],
		'summary': 'Added 1897 Warsaw Polish edition title page of History of Civilization in England (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Генрі Томас Бокль',
		'anchor': '== Джерела ==',
		'position': 'before',
		'files': [(BUCKLE_1897, 'Титульна сторінка варшавського польського видання «Історії цивілізації в Англії» Г. Т. Бокля 1897 року (виклад О. К. Нотовича, переклад А. Добровольського)')],
		'summary': 'Додано титульну сторінку видання «Історії цивілізації в Англії» 1897 року (dkmf.by)',
	},
]


def _verify_commons_resolutions(commons_site: Any, filenames: set[str]) -> None:
	'''Verify all referenced Commons files exist and satisfy >= MIN_LONG_EDGE_PX.'''
	for fname in sorted(filenames):
		fp = commons_site.simple_request(
			action='query',
			titles=f'File:{fname}',
			prop='imageinfo',
			iiprop='size',
		).submit()
		pages = list(fp['query']['pages'].values())
		if not pages or 'missing' in pages[0] or not pages[0].get('imageinfo'):
			raise RuntimeError(f'Commons file missing: File:{fname}')
		info = pages[0]['imageinfo'][0]
		w, h = int(info['width']), int(info['height'])
		if max(w, h) < MIN_LONG_EDGE_PX:
			raise RuntimeError(f'Resolution too low ({w}x{h} < {MIN_LONG_EDGE_PX}px): File:{fname}')
		print(f'COMMONS OK: {w}x{h} px File:{fname}', flush=True)


def main() -> None:
	'''Dry-run or execute strictly matched Wave 20 Wikipedia embeds.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	pywikibot.config.usernames['commons']['commons'] = 'Vitaly Zdanevich'
	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	all_files = {fn for e in EDITS for fn, _ in e['files']}
	_verify_commons_resolutions(commons_site, all_files)

	receipts_path = Path('wikipedia_wave20_receipts.json')
	receipts: list[dict[str, Any]] = (
		json.loads(receipts_path.read_text(encoding='utf-8'))
		if receipts_path.exists() and not dry_run
		else []
	)
	done_keys = {(r['lang'], r['title']) for r in receipts}

	sites: dict[str, Any] = {}
	total = len(EDITS)
	for idx, edit in enumerate(EDITS, 1):
		lang = edit['lang']
		title = edit['title']
		if not dry_run and (lang, title) in done_keys:
			print(f'[{idx}/{total}] SKIP already done: {lang}:{title}', flush=True)
			continue

		if lang not in sites:
			pywikibot.config.usernames['wikipedia'][lang] = 'Vitaly Zdanevich'
			sites[lang] = pywikibot.Site(lang, 'wikipedia')
			sites[lang].login()

		page = pywikibot.Page(sites[lang], title)
		if not page.exists():
			raise RuntimeError(f'Missing page: {lang}:{title}')
		if page.isRedirectPage():
			raise RuntimeError(f'Redirect page: {lang}:{title}')

		text = page.text
		anchor = edit['anchor']
		if anchor not in text:
			raise RuntimeError(f'Anchor not found in {lang}:{title}: {anchor!r}')

		already_all = all(fn in text or fn.replace(' ', '_') in text for fn, _ in edit['files'])
		if already_all:
			print(f'[{idx}/{total}] ALREADY PRESENT: {lang}:{title}', flush=True)
			continue

		lines = [f'[[File:{fn}|thumb|{cap}]]' for fn, cap in edit['files'] if fn not in text and fn.replace(' ', '_') not in text]
		snippet = '\n'.join(lines)
		if edit.get('position') == 'before':
			new_text = text.replace(anchor, f'{snippet}\n\n{anchor}', 1)
		else:
			new_text = text.replace(anchor, f'{anchor}\n{snippet}', 1)

		if dry_run:
			print(f'[{idx}/{total}] DRY-RUN OK: {lang}:{title} ({len(lines)} img @ {anchor})', flush=True)
			continue

		page.text = new_text
		page.save(summary=edit['summary'])
		receipts.append({
			'lang': lang,
			'title': title,
			'files': [fn for fn, _ in edit['files']],
			'anchor': anchor,
			'status': 'added',
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{idx}/{total}] EMBEDDED {lang}:{title}', flush=True)
		time.sleep(2.0)

	mode = 'DRY-RUN' if dry_run else 'LIVE'
	print(f'WIKIPEDIA WAVE 20 {mode} COMPLETE! ({len(receipts)}/{total})', flush=True)


if __name__ == '__main__':
	main()
