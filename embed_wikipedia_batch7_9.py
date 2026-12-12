'''Embed curated Batch 7, 8, and 9 museum artifacts into directly related Wikipedia articles.'''

import os

from commons_ops import DEFAULT_PYWIKIBOT_DIR


def apply_edits() -> None:
	'''Apply idempotent Wikipedia embeds for Batches 7-9.'''
	os.environ['PYWIKIBOT_DIR'] = DEFAULT_PYWIKIBOT_DIR
	import pywikibot

	pywikibot.config.put_throttle = 2.5

	edits = [
		(
			'be',
			'Слонімскі павет (Расійская імперыя)',
			'Manuscript map of Slonim County, Lithuanian-Hrodna Governorate (1825) - Hrodna Museum.jpg',
			lambda txt: txt.replace(
				'== Гісторыя ==\n',
				'== Гісторыя ==\n[[Файл:Manuscript map of Slonim County, Lithuanian-Hrodna Governorate (1825) - Hrodna Museum.jpg|міні|злева|Рукапісная карта Слонімскага павета Літоўска-Гродзенскай губерні (1825), [[Гродзенскі дзяржаўны гісторыка-археалагічны музей]]]]\n',
				1,
			),
			'Дададзена рукапісная карта Слонімскага павета 1825 года з Гродзенскага музея (dkmf.by)',
		),
		(
			'be',
			'Спаса-Праабражэнская царква (Магілёў)',
			'Ivan Drapachenko - Transfiguration Church in Mogilev (1916) - Mogilev Regional Museum.jpg',
			lambda txt: txt.replace(
				'</gallery></center>',
				'Файл:Ivan Drapachenko - Transfiguration Church in Mogilev (1916) - Mogilev Regional Museum.jpg|[[Іван Кірылавіч Драпачанка|І. Драпачанка]]. Спаская царква ў Магілёве (1916), Магілёўскі абласны краязнаўчы музей\n'
				'Файл:Ivan Drapachenko - Interior of Transfiguration Church at the Stavka of Nicholas II in Mogilev (1916) - Mogilev Regional Museum.jpg|І. Драпачанка. Інтэр’ер Спаскай царквы ў Стаўцы Мікалая II (1916)\n'
				'</gallery></center>',
				1,
			),
			'Дададзены працы Івана Драпачанкі 1916 года з выявай Спаскай царквы ў Магілёве (dkmf.by)',
		),
		(
			'be',
			'Стаўка Вярхоўнага Галоўнакамандуючага',
			'Ivan Drapachenko - Dining Room of Nicholas II at the Stavka in Mogilev (1917) - Mogilev Regional Museum.jpg',
			lambda txt: txt.replace(
				'== Літаратура ==',
				'[[Файл:Ivan Drapachenko - Dining Room of Nicholas II at the Stavka in Mogilev (1917) - Mogilev Regional Museum.jpg|міні|Іван Драпачанка. «Сталовая Мікалая II у Стаўцы» (Магілёў, 1917), Магілёўскі абласны краязнаўчы музей]]\n\n== Літаратура ==',
				1,
			),
			'Дададзена карціна Івана Драпачанкі «Сталовая Мікалая II у Стаўцы» (1917) з dkmf.by',
		),
		(
			'be',
			'Аркадзь Антонавіч Астаповіч',
			'Arkadz Astapovic - Winter (1927 ink drawing) - National Art Museum of Belarus.jpg',
			lambda txt: txt.replace(
				'</gallery>',
				'Файл:Arkadz Astapovic - Winter (1927 ink drawing) - National Art Museum of Belarus.jpg|Зіма (1927, туш, Нацыянальны мастацкі музей Рэспублікі Беларусь)\n'
				'</gallery>',
				1,
			),
			'Дададзены графічны твор Аркадзя Астаповіча «Зіма» (1927) з dkmf.by',
		),
		(
			'be',
			'Якаў Балглей',
			'Jacob Balgley - La Priere (1920-1930) - Museum of the History of Brest.jpg',
			lambda txt: txt.replace(
				'{{зноскі}}',
				'[[Файл:Jacob Balgley - La Priere (1920-1930) - Museum of the History of Brest.jpg|міні|Якаў Балглей. «La priere» («Малітва», 1920—1930), Музей гісторыі горада Брэста]]\n\n{{зноскі}}',
				1,
			),
			'Дададзены малюнак Якава Балглея «La priere» з Музея гісторыі горада Брэста (dkmf.by)',
		),
		(
			'be',
			'Вуліца Вялікая Траецкая (Гродна)',
			'Manuscript street plan of central Hrodna around Troitskaya and Zamkovaya streets (1830) - Hrodna Museum.jpg',
			lambda txt: txt.replace(
				'== Цікавыя аб’екты ==',
				'[[Файл:Manuscript street plan of central Hrodna around Troitskaya and Zamkovaya streets (1830) - Hrodna Museum.jpg|міні|Рукапісны план раёна вуліц Троіцкай і Замкавай у Гродне (1830), [[Гродзенскі дзяржаўны гісторыка-археалагічны музей]]]]\n\n== Цікавыя аб’екты ==',
				1,
			),
			'Дададзены рукапісны план раёна вуліц Троіцкай і Замкавай 1830 года з Гродзенскага музея (dkmf.by)',
		),
		(
			'ru',
			'Чернецов, Никанор Григорьевич',
			'Nikanor Chernetsov - View of Tiflis (1837) - Gomel Palace and Park Ensemble.jpg',
			lambda txt: txt.replace(
				'</gallery></center>',
				'Nikanor Chernetsov - View of Tiflis (1837) - Gomel Palace and Park Ensemble.jpg|Вид Тифлиса (1837), [[Гомельский дворцово-парковый ансамбль]]\n'
				'</gallery></center>',
				1,
			),
			'Добавлена картина Н. Г. Чернецова «Вид Тифлиса» (1837) из Гомельского дворцово-паркового ансамбля (dkmf.by)',
		),
		(
			'ru',
			'Поленова, Елена Дмитриевна',
			'Yelena Polenova - Icon Painter (1894) - National Art Museum of Belarus.jpg',
			lambda txt: txt.replace(
				'</gallery>',
				'Yelena Polenova - Icon Painter (1894) - National Art Museum of Belarus.jpg|Иконописец (1894, акварель), [[Национальный художественный музей Республики Беларусь]]\n'
				'</gallery>',
				1,
			),
			'Добавлена акварель Е. Д. Поленовой «Иконописец» (1894) из Национального художественного музея Республики Беларусь (dkmf.by)',
		),
	]

	for lang, title, marker, transform, summary in edits:
		site = pywikibot.Site(lang, 'wikipedia')
		site.login()
		page = pywikibot.Page(site, title)
		if page.isRedirectPage():
			page = page.getRedirectTarget()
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
