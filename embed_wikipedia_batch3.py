'''Embed curated Batch 3 regional museum artifacts into directly related Wikipedia articles.'''

import os

from commons_ops import DEFAULT_PYWIKIBOT_DIR


def apply_edits() -> None:
	'''Apply idempotent Wikipedia embeds for Batch 3 artifacts.'''
	os.environ['PYWIKIBOT_DIR'] = DEFAULT_PYWIKIBOT_DIR
	import pywikibot

	pywikibot.config.put_throttle = 2.5

	edits = [
		(
			'en',
			'Maksim Bahdanovich',
			'Bahdanovich family - Adam, Maria, Vadzim, Maksim, and Leu Bahdanovich (1895) - Maksim Bahdanovich Museum.jpg',
			lambda txt: txt.replace(
				'== Life ==\n',
				'== Life ==\n[[File:Bahdanovich family - Adam, Maria, Vadzim, Maksim, and Leu Bahdanovich (1895) - Maksim Bahdanovich Museum.jpg|thumb|left|The Bahdanovich family in 1895: Adam and Maria with their sons Vadzim, Maksim, and Leu (Maksim Bahdanovich Literary Museum)]]\n',
				1,
			),
			'Added 1895 family photograph from the Maksim Bahdanovich Literary Museum (dkmf.by)',
		),
		(
			'en',
			'Francišak Bahuševič',
			'Frantsishak Bahushevich amateur portrait photograph (1898) - National Historical Museum of Belarus.jpg',
			lambda txt: txt.replace(
				'<gallery>\n',
				'<gallery>\nFile:Frantsishak Bahushevich amateur portrait photograph (1898) - National Historical Museum of Belarus.jpg|Amateur portrait photograph of Francišak Bahuševič (1898), National Historical Museum of Belarus\n',
				1,
			),
			'Added 1898 portrait photograph of Francišak Bahuševič from the National Historical Museum of Belarus (dkmf.by)',
		),
		(
			'be',
			'Ваўкавыскі ваенна-гістарычны музей імя Пятра Іванавіча Баграціёна',
			'Nadezhda Durova (Alexandrov) lithograph portrait (1839) - Vawkavysk Bagration Museum.jpg',
			lambda txt: txt.replace(
				'{{зноскі}}',
				'<gallery>\n'
				'Файл:Engraved portrait of Michael Andreas Barclay de Tolly (1801-1818) - Vawkavysk Bagration Museum.jpg|Партрэт [[Міхаіл Багданавіч Барклай-дэ-Толі|М. Б. Барклая-дэ-Толі]] (1801—1818), гравюра з фондаў музея\n'
				'Файл:Nadezhda Durova (Alexandrov) lithograph portrait (1839) - Vawkavysk Bagration Museum.jpg|Літаграфічны партрэт [[Надзея Андрэеўна Дурава|Надзеі Дуравай]] (1839)\n'
				'Файл:Peasant Pavel Prokhorov in Cossack dress forcing French soldiers to shout pardon (1813 engraving) - Vawkavysk Bagration Museum.jpg|Гравюра 1813 года пра селяніна Паўла Прохарава (Айчынная вайна 1812 года)\n'
				'Файл:Kornyushka Chikhirin 1812 Patriotic War broadside engraving (1812-1813) - Vawkavysk Bagration Museum.jpg|Лубочная гравюра «Карнюшка Чыхірын» (1812—1813)\n'
				'</gallery>\n\n'
				'{{зноскі}}',
				1,
			),
			'Дададзена галерэя гравюр па Айчыннай вайне 1812 года з фондаў Ваўкавыскага музея (dkmf.by)',
		),
		(
			'be',
			'Кобрынскі ваенна-гістарычны музей імя А. В. Суворава',
			'Kosciuszko Uprising 4 Polish zloty treasury note (1794) - Kobryn Suvorov Museum.jpg',
			lambda txt: txt.replace(
				'</gallery></center>',
				'Выява:Kosciuszko Uprising 4 Polish zloty treasury note (1794) - Kobryn Suvorov Museum.jpg|Казначэйскі білет паўстання 1794 года на 4 польскія злотыя з фондаў музея\n'
				'Выява:French Republic 50-livre assignat Series 3766 No. 51 (1792) - Kobryn Suvorov Museum.jpg|Французскі асігнат 50 ліўраў (1792) з фондаў музея\n'
				'</gallery></center>',
				1,
			),
			'Дададзены грашовыя знакі XVIII ст. з фондаў Кобрынскага музея (dkmf.by)',
		),
		(
			'be',
			'Паўстанне 1794 года',
			'Kosciuszko Uprising 4 Polish zloty treasury note (1794) - Kobryn Suvorov Museum.jpg',
			lambda txt: txt.replace(
				'== Паўстанне ==\n',
				'== Паўстанне ==\n[[Файл:Kosciuszko Uprising 4 Polish zloty treasury note (1794) - Kobryn Suvorov Museum.jpg|міні|Казначэйскі білет паўстання 1794 года ў 4 польскія злотыя ([[Кобрынскі ваенна-гістарычны музей імя А. В. Суворава]])]]\n',
				1,
			),
			'Дададзена выява казначэйскага білета паўстання 1794 года з Кобрынскага музея (dkmf.by)',
		),
		(
			'be',
			'Любанскі дзяржаўны музей народнай славы',
			'Semyon Halai among fellow hussars of the Life Guards (c. 1901) - Lyuban Museum.jpg',
			lambda txt: txt.replace(
				'Збор музейных прадметаў вядзецца па калекцыях:',
				'[[Файл:Semyon Halai among fellow hussars of the Life Guards (c. 1901) - Lyuban Museum.jpg|міні|Фотаздымак Сямёна Галая сярод таварышаў па службе (каля 1901) з фондаў Любанскага музея]]\nЗбор музейных прадметаў вядзецца па калекцыях:',
				1,
			),
			'Дададзены архіўны фотаздымак каля 1901 года з фондаў Любанскага музея (dkmf.by)',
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
