'''Embed curated batch 1 images into directly related Wikipedia articles.'''

import os

from commons_ops import DEFAULT_PYWIKIBOT_DIR


def apply_edits() -> None:
	'''Apply idempotent Wikipedia embeds across be, be-tarask, and pl Wikipedias.'''
	os.environ['PYWIKIBOT_DIR'] = DEFAULT_PYWIKIBOT_DIR
	import pywikibot

	pywikibot.config.put_throttle = 2

	edits = [
		(
			'be-tarask',
			'Полацкі кадэцкі корпус',
			'Souvenir de Polotzk - Polotsk Cadet Corps and Dvina River postcard (1904).jpg',
			lambda txt: txt.replace(
				"'''По́лацкі кадэ́цкі ко́рпус'''",
				"[[Файл:Souvenir de Polotzk - Polotsk Cadet Corps and Dvina River postcard (1904).jpg|міні|Панарама Полацкага кадэцкага корпусу і Дзьвіны на паштоўцы 1904 году]]\n'''По́лацкі кадэ́цкі ко́рпус'''",
				1,
			),
			'Дададзена гістарычная паштоўка 1904 году з Дзяржаўнага каталёгу Музэйнага фонду Беларусі (dkmf.by)',
		),
		(
			'be-tarask',
			'Юдэль Пэн',
			'Yehuda Pen - Cliff. Study (1915) - National Art Museum of Belarus.jpg',
			lambda txt: txt.replace(
				'== Крыніцы ==',
				'== Галерэя ==\n'
				'<gallery>\n'
				'Файл:Yehuda Pen - Cliff. Study (1915) - National Art Museum of Belarus.jpg|«Абрыў. Эцюд» (1915), Нацыянальны мастацкі музэй Рэспублікі Беларусь\n'
				'Файл:Yehuda Pen - Outskirts. Study (1925) - National Art Museum of Belarus.jpg|«Ускраіна. Эцюд» (1925), Нацыянальны мастацкі музэй Рэспублікі Беларусь\n'
				'</gallery>\n\n'
				'== Крыніцы ==',
				1,
			),
			'Дададзена галерэя працаў Юдэля Пэна з Нацыянальнага мастацкага музэю Беларусі (dkmf.by)',
		),
		(
			'be',
			'Сяргей Аляксеевіч Каровін',
			'Sergey Korovin - Soldiers (1885-1889) - National Art Museum of Belarus.jpg',
			lambda txt: txt.replace(
				'{{Зноскі}}',
				'[[Файл:Sergey Korovin - Soldiers (1885-1889) - National Art Museum of Belarus.jpg|міні|«Салдаты» (1885—1889), Нацыянальны мастацкі музей Рэспублікі Беларусь]]\n\n{{Зноскі}}',
				1,
			),
			'Дададзена выява карціны «Салдаты» (1885—1889) з Нацыянальнага мастацкага музея Беларусі (dkmf.by)',
		),
		(
			'be',
			'Свята-Мікалаеўскі сабор (Брэст)',
			'Visit of Emperor Alexander III to Brest-Litovsk Fortress (1886).jpg',
			lambda txt: txt.replace(
				'== Гісторыя ==\n',
				'== Гісторыя ==\n[[Файл:Visit of Emperor Alexander III to Brest-Litovsk Fortress (1886).jpg|міні|Прыезд імператара Аляксандра III у Брэст-Літоўскую крэпасць каля сабора (1886)]]\n',
				1,
			),
			'Дададзены гістарычны фотаздымак сабора 1886 года з Дзяржаўнага каталога Музейнага фонду Беларусі (dkmf.by)',
		),
		(
			'pl',
			'Most kolejowy w Grodnie',
			'Railway bridge over the Neman in Hrodna (1879) - Hrodna State Historical and Archaeological Museum.jpg',
			lambda txt: txt.replace(
				'== Historia ==\n',
				'== Historia ==\n[[Plik:Railway bridge over the Neman in Hrodna (1879) - Hrodna State Historical and Archaeological Museum.jpg|thumb|left|Pierwotny most kolejowy nad Niemnem w Grodnie, fotografia z 1879 roku]]\n',
				1,
			),
			'Dodano historyczne zdjęcie mostu kolejowego nad Niemnem w Grodnie z 1879 roku (dkmf.by)',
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
