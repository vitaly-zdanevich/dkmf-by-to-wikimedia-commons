'''Embed curated Batch 4 and Batch 5 museum paintings into directly related Wikipedia articles.'''

import os

from commons_ops import DEFAULT_PYWIKIBOT_DIR


def apply_edits() -> None:
	'''Apply idempotent Wikipedia embeds for Batch 4 and Batch 5 paintings.'''
	os.environ['PYWIKIBOT_DIR'] = DEFAULT_PYWIKIBOT_DIR
	import pywikibot

	pywikibot.config.put_throttle = 2.5

	edits = [
		(
			'be',
			'Леў Абрамавіч Альпяровіч',
			'Lev Alperovich - Laundress (1907-1910) - National Art Museum of Belarus.jpg',
			lambda txt: txt.replace(
				'</gallery>',
				'File:Lev Alperovich - Laundress (1907-1910) - National Art Museum of Belarus.jpg|Прачка (1907—1910), Нацыянальны мастацкі музей Рэспублікі Беларусь\n'
				'File:Lev Alperovich - On the Bench (1901-1905) - National Art Museum of Belarus.jpg|На лаўцы (1901—1905), Нацыянальны мастацкі музей Рэспублікі Беларусь\n'
				'File:Lev Alperovich - Seated Man (1905) - National Art Museum of Belarus.jpg|Мужчына, які сядзіць (1905), Нацыянальны мастацкі музей Рэспублікі Беларусь\n'
				'</gallery>',
				1,
			),
			'Дададзены працы Льва Альпяровіча з Нацыянальнага мастацкага музея Беларусі (dkmf.by)',
		),
		(
			'ru',
			'Вишняков, Иван Яковлевич',
			'Ivan Vishnyakov - Portrait of Ivan Nikolaevich Kotsarev (1757-1759) - National Art Museum of Belarus.jpg',
			lambda txt: txt.replace(
				'</gallery>',
				'Ivan Vishnyakov - Portrait of Ivan Nikolaevich Kotsarev (1757-1759) - National Art Museum of Belarus.jpg|Портрет Ивана Николаевича Коцарева. 1757—1759. Холст, масло. [[Национальный художественный музей Республики Беларусь]], [[Минск]]\n'
				'</gallery>',
				1,
			),
			'Добавлен «Портрет Ивана Николаевича Коцарева» (1757—1759) из Национального художественного музея Республики Беларусь (dkmf.by)',
		),
		(
			'pl',
			'Teodor Buchholz',
			'Fyodor Buchholz - Unemployment. Grief (1906) - National Art Museum of Belarus.jpg',
			lambda txt: txt.replace(
				'[[Plik:Fyodor Buchholz Village fire 1901.jpg|thumb|\'\'Pożar\'\' (1901)]]',
				'[[Plik:Fyodor Buchholz Village fire 1901.jpg|thumb|\'\'Pożar\'\' (1901)]]\n'
				'[[Plik:Fyodor Buchholz - Unemployment. Grief (1906) - National Art Museum of Belarus.jpg|thumb|\'\'Bezrobocie. Żal\'\' (1906), Narodowe Muzeum Sztuki Republiki Białorusi]]',
				1,
			),
			'Dodano obraz «Bezrobocie. Żal» (1906) ze zbiorów Narodowego Muzeum Sztuki Republiki Białorusi (dkmf.by)',
		),
		(
			'ru',
			'Матвеев, Фёдор Михайлович',
			'Fyodor Matveyev - Italian Landscape (1786) - National Art Museum of Belarus.jpg',
			lambda txt: txt.replace(
				'</gallery>',
				'Fyodor Matveyev - Italian Landscape (1786) - National Art Museum of Belarus.jpg|<small>Итальянский пейзаж. 1786. [[Национальный художественный музей Республики Беларусь]]</small>\n'
				'Fyodor Matveyev - Italian Landscape (1805) - National Art Museum of Belarus.jpg|<small>Итальянский пейзаж. 1805. Национальный художественный музей Республики Беларусь</small>\n'
				'</gallery>',
				1,
			),
			'Добавлены итальянские пейзажи Ф. М. Матвеева (1786, 1805) из Национального художественного музея Республики Беларусь (dkmf.by)',
		),
	]

	for lang, title, marker, transform, summary in edits:
		site = pywikibot.Site(lang, 'wikipedia')
		site.login()
		page = pywikibot.Page(site, title)
		if not page.exists():
			print(f'MISSING: {lang}:{title}')
			continue
		old_text = page.text
		if marker in old_text:
			print(f'ALREADY PRESENT: {lang}:{title}')
			continue
		new_text = transform(old_text)
		if new_text == old_text:
			print(f'ANCHOR NOT FOUND: {lang}:{title}')
			continue
		page.text = new_text
		page.save(summary=summary)
		print(f'UPDATED: {lang}:{title}', flush=True)


if __name__ == '__main__':
	apply_edits()
