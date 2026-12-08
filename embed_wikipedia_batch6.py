'''Embed curated Batch 6 archival documents and postcards into directly related Wikipedia articles.'''

import os

from commons_ops import DEFAULT_PYWIKIBOT_DIR


def apply_edits() -> None:
	'''Apply idempotent Wikipedia embeds for Batch 6 artifacts.'''
	os.environ['PYWIKIBOT_DIR'] = DEFAULT_PYWIKIBOT_DIR
	import pywikibot

	pywikibot.config.put_throttle = 2.5

	edits = [
		(
			'be',
			'Нясвіжская настаўніцкая семінарыя',
			'Letter of the Director of the Nesvizh Teachers Seminary to the Nesvizh City Duma (1882) - Nesvizh Museum.jpg',
			lambda txt: txt.replace(
				'== Славутыя навучэнцы ==',
				'<gallery>\n'
				'Файл:Letter of the Director of the Nesvizh Teachers Seminary to the Nesvizh City Duma (1882) - Nesvizh Museum.jpg|Ліст дырэктара Нясвіжскай настаўніцкай семінарыі ў Нясвіжскую гарадскую думу (1882)\n'
				'Файл:Appointment certificate of K. K. Shchensnovich as Director of the Nesvizh Teachers Seminary (1904) - Nesvizh Museum-Reserve.jpg|Пасведчанне аб прызначэнні К. К. Счэнсновіча дырэктарам семінарыі (1904)\n'
				'Файл:Imperial patent awarding Order of Saint Anna 3rd Class to Director Shchensnovich of Nesvizh Teachers Seminary (1905).jpg|Імператарская грамата дырэктару семінарыі К. Счэнсновічу да ордэна Святой Ганны III ступені (1905)\n'
				'</gallery>\n\n'
				'== Славутыя навучэнцы ==',
				1,
			),
			'Дададзены архіўныя дакументы Нясвіжскай настаўніцкай семінарыі 1882—1905 гг. з dkmf.by',
		),
		(
			'be',
			'Глыбоцкі гісторыка-этнаграфічны музей',
			'Panoramic view of Hlybokaye with the Carmelite and Holy Trinity churches, postcard (1885-1904) - Hlybokaye Museum.jpg',
			lambda txt: txt.replace(
				'{{зноскі}}',
				'[[Файл:Panoramic view of Hlybokaye with the Carmelite and Holy Trinity churches, postcard (1885-1904) - Hlybokaye Museum.jpg|міні|Панарамная паштоўка Глыбокага (1885—1904) з фондаў музея]]\n\n{{зноскі}}',
				1,
			),
			'Дададзена гістарычная паштоўка Глыбокага (1885—1904) з фондаў музея (dkmf.by)',
		),
		(
			'en',
			'Hlybokaye',
			'Panoramic view of Hlybokaye with the Carmelite and Holy Trinity churches, postcard (1885-1904) - Hlybokaye Museum.jpg',
			lambda txt: txt.replace(
				'[[File:Hłybokaje, Karmelickaja. Глыбокае, Кармэліцкая (1892).jpg|thumb|left|Discalced Carmelites church and monastery in 1892]]',
				'[[File:Hłybokaje, Karmelickaja. Глыбокае, Кармэліцкая (1892).jpg|thumb|left|Discalced Carmelites church and monastery in 1892]]\n'
				'[[File:Panoramic view of Hlybokaye with the Carmelite and Holy Trinity churches, postcard (1885-1904) - Hlybokaye Museum.jpg|thumb|right|Panoramic postcard view of Hlybokaye (1885–1904), Hlybokaye Historical and Ethnographic Museum]]',
				1,
			),
			'Added 1885–1904 panoramic postcard of Hlybokaye from the Hlybokaye Museum (dkmf.by)',
		),
		(
			'be',
			'Гродзенскі дзяржаўны гісторыка-археалагічны музей',
			'Royal privilege of King Stephen Bathory to Andrei Yundzil (1586) - Hrodna Museum.jpg',
			lambda txt: txt.replace(
				'== Фонды ==\n',
				'== Фонды ==\n[[Файл:Royal privilege of King Stephen Bathory to Andrei Yundzil (1586) - Hrodna Museum.jpg|міні|Прывілей караля [[Стафан Баторый|Стафана Баторыя]] Андрэю Юндзілу (1586) з фондаў музея]]\n',
				1,
			),
			'Дададзена выява прывілея Стафана Баторыя 1586 года з фондаў музея (dkmf.by)',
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
