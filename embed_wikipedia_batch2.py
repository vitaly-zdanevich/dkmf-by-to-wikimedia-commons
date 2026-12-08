'''Embed curated Batch 2 images into directly related Wikipedia articles.'''

import os

from commons_ops import DEFAULT_PYWIKIBOT_DIR


def apply_edits() -> None:
	'''Apply idempotent Wikipedia embeds for Batch 2 artifacts.'''
	os.environ['PYWIKIBOT_DIR'] = DEFAULT_PYWIKIBOT_DIR
	import pywikibot

	pywikibot.config.put_throttle = 2

	edits = [
		(
			'pl',
			'Apolinary Horawski',
			'Apollinary Goravsky - Landscape with a River and a Road (1853) - National Art Museum of Belarus.jpg',
			lambda txt: txt.replace(
				'== Przypisy ==',
				'== Galeria ==\n'
				'<gallery>\n'
				'Plik:Apollinary Goravsky - Landscape with a River and a Road (1853) - National Art Museum of Belarus.jpg|Pejzaż z rzeką i drogą (1853), Narodowe Muzeum Sztuki Republiki Białorusi\n'
				'Plik:Apollinary Goravsky - Portrait of a Woman at the Grand Piano (1868) - National Art Museum of Belarus.jpg|Portret kobiety przy fortepianie (1868)\n'
				'Plik:Apollinary Goravsky - Portrait of a Woman at the Easel (1868) - National Art Museum of Belarus.jpg|Portret kobiety przy sztaludze (1868)\n'
				'</gallery>\n\n'
				'== Przypisy ==',
				1,
			),
			'Dodano galerię obrazów Apolinarego Horawskiego ze zbiorów Narodowego Muzeum Sztuki Republiki Białorusi (dkmf.by)',
		),
		(
			'be-tarask',
			'Валянцін Волкаў',
			'Valiancin Volkaŭ - Armenian Gymnasium Student (1902) - National Art Museum of Belarus.jpg',
			lambda txt: txt.replace(
				'== Крыніцы ==',
				'== Галерэя ==\n'
				'<gallery>\n'
				'Файл:Valiancin Volkaŭ - Armenian Gymnasium Student (1902) - National Art Museum of Belarus.jpg|«Армянка-гімназістка» (1902), Нацыянальны мастацкі музэй Рэспублікі Беларусь\n'
				'Файл:Valiancin Volkaŭ - Under a Tree (1929) - National Art Museum of Belarus.jpg|«Пад дрэвам» (1929), Нацыянальны мастацкі музэй Рэспублікі Беларусь\n'
				'</gallery>\n\n'
				'== Крыніцы ==',
				1,
			),
			'Дададзена галерэя працаў Валянціна Волкава з Нацыянальнага мастацкага музэю Беларусі (dkmf.by)',
		),
		(
			'be-tarask',
			'Лучоса',
			'Yehuda Pen - Luchosa River (1923) - National Art Museum of Belarus.jpg',
			lambda txt: txt.replace(
				'== Агульныя зьвесткі ==\n',
				'== Агульныя зьвесткі ==\n[[Файл:Yehuda Pen - Luchosa River (1923) - National Art Museum of Belarus.jpg|міні|Юдаль Пэн. «Лучоса» (1923), Нацыянальны мастацкі музэй Рэспублікі Беларусь]]\n',
				1,
			),
			'Дададзена выява карціны Юдаля Пэна «Лучоса» (1923) з dkmf.by',
		),
		(
			'be-tarask',
			'Віцьба',
			'Yehuda Pen - Bathing on the Vitba River. Study (1908) - National Art Museum of Belarus.jpg',
			lambda txt: txt.replace(
				'== Агульныя зьвесткі ==\n',
				'== Агульныя зьвесткі ==\n[[Файл:Yehuda Pen - Bathing on the Vitba River. Study (1908) - National Art Museum of Belarus.jpg|міні|Юдаль Пэн. «Купаньне на Віцьбе. Эцюд» (1908), Нацыянальны мастацкі музэй Рэспублікі Беларусь]]\n',
				1,
			),
			'Дададзена выява карціны Юдаля Пэна «Купаньне на Віцьбе. Эцюд» (1908) з dkmf.by',
		),
		(
			'be-tarask',
			'Гісторыя Гомля',
			'City of Gomel 100-ruble 5 percent bearer bond No. 186 (1899).jpg',
			lambda txt: txt.replace(
				'== Пад уладай Расейскай імпэрыі ==\n',
				'== Пад уладай Расейскай імпэрыі ==\n[[Файл:City of Gomel 100-ruble 5 percent bearer bond No. 186 (1899).jpg|міні|Аблігацыя гораду Гомля ў 100 рублёў (1899)]]\n',
				1,
			),
			'Дададзена выява аблігацыі гораду Гомля 1899 году з Дзяржаўнага каталёгу Музэйнага фонду Беларусі (dkmf.by)',
		),
		(
			'be',
			'Віленскі ўніверсітэт',
			'Diploma of the Imperial University of Vilnius (1818) - Minsk Regional Museum.jpg',
			lambda txt: txt.replace(
				'=== Універсітэт Стэфана Баторыя ===',
				'[[Файл:Diploma of the Imperial University of Vilnius (1818) - Minsk Regional Museum.jpg|міні|злева|Грамата Імператарскага Віленскага ўніверсітэта (1818), Мінскі абласны краязнаўчы музей]]\n\n=== Універсітэт Стэфана Баторыя ===',
				1,
			),
			'Дададзена выява граматы Імператарскага Віленскага ўніверсітэта 1818 года з dkmf.by',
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
