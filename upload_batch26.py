'''Upload curated, visually & legally verified Batch 26 (19 official 1910-1928 documents & Yanka Kupala petition).

Covers official Belarus-related state/municipal/consular/railway/military certificates
(Belarus Law Art. 7(2) official exemption + published <= 1930 US PD) and Yanka Kupala's
1913 official censorship petition (d. 1942, PD in Belarus & US).
'''

import hashlib
import json
import os
from pathlib import Path
import time
from typing import Any

from commons_ops import (
	DEFAULT_PYWIKIBOT_DIR,
	build_commons_wikitext,
	check_commons_sha1,
	upload_to_commons,
)
from dkmf_client import parse_exhibit_json
from rights import evaluate_rights


DEATH_YEARS: dict[str, int] = {
	'Луцэвіч Іван Дамінікавіч': 1942,
}

ITEMS: list[dict[str, Any]] = [
	{
		'slug': 'dakument--fotakopja-proshene',
		'filename': 'Yanka Kupala - Petition to Chief Administration for Press Affairs to stage Belarusian plays (1913) - Yanka Kupala Museum.jpg',
		'author_wikitext': '{{Creator:Janka Kupala}}',
		'date_wikitext': '1913',
		'official_exempt': False,
		'description_en': '1913 petition submitted by Yanka Kupala (Ivan Daminikavich Lutsevich, 1882–1942) to the Russian Imperial Chief Administration for Press Affairs requesting theatrical censorship approval to stage twelve Belarusian plays. Collection of the Yanka Kupala State Literary Museum.',
		'description_be': 'Янка Купала (Іван Дамінікавіч Луцэвіч). Прашэнне ў Галоўнае ўпраўленне па справах друку аб дазволе пастаноўкі беларускіх п’ес (1913). Са збору Дзяржаўнага літаратурнага музея Янкі Купалы.',
		'description_ru': 'Янка Купала (Иван Доминикович Луцевич). Прошение в Главное управление по делам печати о разрешении постановки белорусских пьес (1913). Из собрания Государственного литературного музея Янки Купалы.',
		'categories': ('Yanka Kupala', 'Documents of the Russian Empire'),
	},
	{
		'slug': 'dokument-bilet-131na-pravo-ezdi-na-velosipede',
		'filename': 'Mogilev City Administration bicycle riding license No. 131 (20 June 1916) - Mogilev Regional Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1916-06-20',
		'official_exempt': True,
		'description_en': 'Official bicycle riding permit No. 131 issued by the Mogilev City Administration on 20 June 1916 to Leonid Fedorovich Andreyev pursuant to the Mogilev City Duma ordinance of 21 August 1901. Collection of the Mogilev Regional Museum of Local Lore named after E. R. Romanov.',
		'description_be': 'Білет № 131, выдадзены Магілёўскай гарадской управай на права язды на веласіпедзе (20 чэрвеня 1916 г.). Са збору Магілёўскага абласнога краязнаўчага музея імя Е. Р. Раманава.',
		'description_ru': 'Билет № 131, выданный Могилёвской городской управой на право езды на велосипеде (20 июня 1916 г.). Из собрания Могилёвского областного краеведческого музея имени Е. Р. Романова.',
		'categories': ('Documents of the Russian Empire', 'Mogilev'),
	},
	{
		'slug': 'udostoverenie-lichnosti-sertifikat-imperskogo-rossiiskogo-konsulstva-v-g-chikago',
		'filename': 'Imperial Russian Consulate in Chicago return certificate for Belarusian emigrant from Babruysk Uyezd (1913) - Lyuban Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1913',
		'official_exempt': True,
		'description_en': '1913 bilingual Russian–English official identity and return certificate No. 1683 issued by the Imperial Russian Consulate in Chicago for Anton Ivanovich Sheshko, peasant of Zabaloccie Volost, Babruysk Uyezd, Minsk Governorate, returning to Belarus. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Сертыфікат Імперскага Расійскага консульства ў Чыкага на імя селяніна Бабруйскага павета Мінскай губерні А. І. Шэшкі (1913). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Сертификат Имперского Российского консульства в Чикаго крестьянину Бобруйского уезда Минской губернии А. И. Шешко (1913). Из собрания Любанского музея народной славы.',
		'categories': ('Documents of the Russian Empire', 'Babrujsk', 'Liubań'),
	},
	{
		'slug': 'udostoverenie-lichnosti-certificate-of-competency',
		'filename': 'State of Illinois Miners Examining Board Certificate of Competency for Joe Swick (1910) - Lyuban Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1910',
		'official_exempt': True,
		'description_en': '1910 official Certificate of Competency issued by the Miners\' Examining Board of Franklin County, State of Illinois, to Belarusian immigrant coal miner Joe Swick. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Пасведчанне кампетэнтнасці шахцёра штата Ілінойс (ЗША) на імя беларускага эмігранта (1910). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Официальное свидетельство шахтёра штата Иллинойс (США) на имя белорусского эмигранта (1910). Из собрания Любанского музея народной славы.',
		'categories': ('Documents of Belarus', 'Liubań'),
	},
	{
		'slug': 'pasvedchanne-asobi-united-mine-workers-of-america-transfer-card',
		'filename': 'United Mine Workers of America Transfer Card for Belarusian immigrant miner (1914) - Lyuban Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1914',
		'official_exempt': True,
		'description_en': '1914 United Mine Workers of America union transfer card issued in Illinois to a Belarusian immigrant coal miner. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Пераводная картка прафсаюза United Mine Workers of America (1914). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Переводная карточка профсоюза United Mine Workers of America (1914). Из собрания Любанского музея народной славы.',
		'categories': ('Documents of Belarus', 'Liubań'),
	},
	{
		'slug': 'pasvedchanne-asobi-gramadzjanna-rechi-paspaltaji-barbashevcha-karalja-ljudvka',
		'filename': 'Second Polish Republic Dowod Osobisty identity card (1928) - Myadzyel Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1928',
		'official_exempt': True,
		'description_en': '1928 official identity card ("Dowód Osobisty dla obywatela Rzeczypospolitej Polskiej") issued in Western Belarus to Karol Ludwik Barbaszewicz. Collection of the Myadzyel Museum of People\'s Glory.',
		'description_be': 'Пасведчанне асобы грамадзяніна Другой Рэчы Паспалітай (Dowód Osobisty, 1928). Са збору Мядзельскага музея народнай славы.',
		'description_ru': 'Удостоверение личности гражданина Второй Речи Посполитой (Dowód Osobisty, 1928). Из собрания Мядельского музея народной славы.',
		'categories': ('Documents of Belarus', 'Miadziel'),
	},
	{
		'slug': 'bilet-lesorubochnyi-56571',
		'filename': 'Belarusian-language BSSR forestry logging permit No. 56571 (1928) - Klichau Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1928',
		'official_exempt': True,
		'description_en': '1928 Belarusian-language official forestry logging permit ("Lesarubachny bilet No. 56571") issued in the Byelorussian SSR. Collection of the Klichau Local History Museum.',
		'description_be': 'Лесарубачны білет № 56571 на беларускай мове (1928). Са збору Клічаўскага краязнаўчага музея.',
		'description_ru': 'Лесорубочный билет № 56571 на белорусском языке (1928). Из собрания Кличевского краеведческого музея.',
		'categories': ('Documents of Belarus', 'Kličaŭ'),
	},
	{
		'slug': 'dokument-svidetelstvo-ob-unichtozhenii-posevov-i-postroek',
		'filename': 'Antopal Volost WWI official certificate of crop and building destruction (1915) - Kobryn Suvorov Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1915',
		'official_exempt': True,
		'description_en': '1915 official Antopal Volost certificate documenting the destruction of peasant crops and buildings during the World War I Great Retreat in Kobryn Uyezd. Collection of the Kobryn Military History Museum named after A. V. Suvorov.',
		'description_be': 'Пасведчанне Антопальскага валаснога праўлення аб знішчэнні пасеваў і пабудоў у часы Першай сусветнай вайны (1915). Са збору Кобрынскага ваенна-гістарычнага музея імя А. В. Суворава.',
		'description_ru': 'Свидетельство Антопольского волостного правления об уничтожении посевов и построек в период Первой мировой войны (1915). Из собрания Кобринского военно-исторического музея имени А. В. Суворова.',
		'categories': ('Documents of the Russian Empire', 'Eastern Front theatre of World War I', 'Antopaĺ'),
	},
	{
		'slug': 'spis-imennoi-spisok-litc-rodivshikhsia-v-1897-godu-i-priniatykh-na-voennuiu-sluzhbu-na-osnovanii-imennogo-vysochaishago-ukaza-20-noiabria-1915-goda-otpravlennykh-s-sbornogo-punkta-borisovskago-uezdnogo-voinska',
		'filename': 'Borisov Uyezd WWI military conscription roll for 1897 birth cohort (1915) - Barysaw Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1915',
		'official_exempt': True,
		'description_en': '1915 official nominal conscription roll of men born in 1897 drafted into military service under the Imperial Decree of 20 November 1915 from the Borisov Uyezd assembly point. Collection of the Barysaw United Museum.',
		'description_be': 'Імянны спіс асоб 1897 г. нар., прызваных на ваенную службу з Барысаўскага павятовага зборнага пункта (1915). Са збору Барысаўскага аб’яднанага музея.',
		'description_ru': 'Именной список лиц 1897 г. р., призванных на военную службу с Борисовского уездного сборного пункта по указу от 20 ноября 1915 г. Из собрания Борисовского объединённого музея.',
		'categories': ('Documents of the Russian Empire', 'Eastern Front theatre of World War I', 'Barysaŭ'),
	},
	{
		'slug': 'platezhnoe-svidetelstvo',
		'filename': 'Minsk branch Peasant Land Bank official payment certificate (1911) - Lyuban Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1911',
		'official_exempt': True,
		'description_en': '1911 official payment certificate issued by the Minsk Branch of the State Peasant Land Bank for land purchase in Babruysk Uyezd. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Плацежнае пасведчанне Мінскага аддзялення Сялянскага пазямельнага банка (1911). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Платёжное свидетельство Минского отделения Крестьянского поземельного банка (1911). Из собрания Любанского музея народной славы.',
		'categories': ('Documents of the Russian Empire', 'Liubań'),
	},
	{
		'slug': 'dokument-svidetelstvo--gorbacha-mja-slesarja-vtorogo-uchastka-tjagi-dano-v-tom-chto-on-viderzhal-ispitanie-i-priznan-sposobnim-ispolnjat-dolzhnost-pomozchnika-mashinista-ii-klassa-bez-prava-upravlenija-parovozom',
		'filename': 'Polesia Railways assistant locomotive driver certificate for M. Ya. Gorbach (1914) - Brest Regional Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1914',
		'official_exempt': True,
		'description_en': '1914 official Polesia Railways qualification certificate for assistant steam locomotive driver M. Ya. Gorbach. Collection of the Brest Regional Homeland Museum.',
		'description_be': 'Пасведчанне Палескіх чыгунак памочніка машыніста паравоза М. Я. Горбача (1914). Са збору Брэсцкага абласнога краязнаўчага музея.',
		'description_ru': 'Свидетельство Полесских железных дорог помощника паровозного машиниста М. Я. Горбача (1914). Из собрания Брестского областного краеведческого музея.',
		'categories': ('Documents of the Russian Empire', 'Rail transport in Belarus', 'Brest Regional Homeland Museum'),
	},
	{
		'slug': 'dokument-svidetelstvo-gorbacha-mja-pomozchnika-parovoznogo-mashinista-2-go-uchastka-tjagi-v-tom-chto-on-imeet-pravo-samostojatelno-upravljat-poezdnim-parovozom',
		'filename': 'Polesia Railways independent steam locomotive operator license for M. Ya. Gorbach (1914) - Brest Regional Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1914',
		'official_exempt': True,
		'description_en': '1914 official Polesia Railways license certifying M. Ya. Gorbach\'s right to independently operate a train steam locomotive. Collection of the Brest Regional Homeland Museum.',
		'description_be': 'Пасведчанне Палескіх чыгунак на права самастойнага кіравання цягніковым паравозам (1914). Са збору Брэсцкага абласнога краязнаўчага музея.',
		'description_ru': 'Свидетельство Полесских железных дорог на право самостоятельного управления поездным паровозом (1914). Из собрания Брестского областного краеведческого музея.',
		'categories': ('Documents of the Russian Empire', 'Rail transport in Belarus', 'Brest Regional Homeland Museum'),
	},
	{
		'slug': 'udostoverenie-pavla-guzovskogo-vremennogo--telegrafista-aleksandrovskoji-zheleznoji-dorogi-o-predostavlenii-otsrochki-priziva-do-okonchanija-vojini-vidannoe-nachalnikom-chasti-elektrosignalizacii-i-telegrafa',
		'filename': 'Alexander Railway WWI draft deferment certificate for telegraphist Pavel Huzouski (1917) - Minsk Regional Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1917',
		'official_exempt': True,
		'description_en': '1917 official World War I military conscription deferment certificate issued by the Alexander Railway Electrical Signalling and Telegraph Department for telegraphist Pavel Huzouski of Svyerzhan, Minsk Governorate. Collection of the Minsk Regional Museum of Local Lore.',
		'description_be': 'Пасведчанне Аляксандраўскай чыгункі аб адтэрміноўцы прызыву тэлеграфісту П. Гузоўскаму (1917). Са збору Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Удостоверение Александровской железной дороги об отсрочке призыва телеграфисту П. Гузовскому (1917). Из собрания Минского областного краеведческого музея.',
		'categories': ('Documents of the Russian Empire', 'Rail transport in Belarus', 'Eastern Front theatre of World War I'),
	},
	{
		'slug': 'dokument-svidetelstvo-svjazchennika-chuchevichskoji-cerkvi--a-zhuka-o-vivoze-za-schet-kazni-kazennogo-imuzchestva-sluzhazchih-i-ih-semeji-besplatnogo-proezda-po-zheleznim-dorogam-i-provoza-bagazha-v-period-voennogo-vremeni',
		'filename': 'WWI official railway evacuation order for priest A. Zhuk of Chuchevichy, Mozyr Uyezd (1915) - Brest Regional Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1915',
		'official_exempt': True,
		'description_en': '1915 World War I official evacuation travel certificate issued to priest A. Zhuk of Chuchevichy parish, Mozyr Uyezd, granting state-funded railway evacuation of church property and family. Collection of the Brest Regional Homeland Museum.',
		'description_be': 'Пасведчанне святару Чучэвіцкай царквы Мазырскага павета А. Жуку аб эвакуацыі па чыгунцы ў перыяд Першай сусветнай вайны (1915). Са збору Брэсцкага абласнога краязнаўчага музея.',
		'description_ru': 'Свидетельство священнику Чучевичской церкви Мозырского уезда А. Жуку о бесплатной эвакуации по железным дорогам в период Первой мировой войны (1915). Из собрания Брестского областного краеведческого музея.',
		'categories': ('Documents of the Russian Empire', 'Eastern Front theatre of World War I', 'Brest Regional Homeland Museum'),
	},
	{
		'slug': 'udostoverenie-lichnosti-bilet-evakuiravanaga-nizhniaga-chynu',
		'filename': 'WWI wounded soldier evacuation medical card (1916) - Lyuban Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1916',
		'official_exempt': True,
		'description_en': '1916 World War I official Russian Imperial Army medical evacuation card recording a shrapnel wound to the left heel. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Білет эвакуіраванага ніжняга чыну са звесткамі аб раненні (1916). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Билет эвакуированного нижнего чина со сведениями о ранении (1916). Из собрания Любанского музея народной славы.',
		'categories': ('Documents of the Russian Empire', 'Eastern Front theatre of World War I', 'Liubań'),
	},
	{
		'slug': 'svidetelstvo-o-bolezni-3420-na-imia-venzhika-a-s',
		'filename': 'Official medical military discharge certificate No. 3420 (1918) - Slutsk Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1918',
		'official_exempt': True,
		'description_en': '1918 official military medical discharge certificate No. 3420 issued to A. S. Venzhik. Collection of the Slutsk Local History Museum.',
		'description_be': 'Пасведчанне аб хваробе № 3420 на імя А. С. Венжыка (1918). Са збору Слуцкага краязнаўчага музея.',
		'description_ru': 'Свидетельство о болезни № 3420 на имя А. С. Венжика (1918). Из собрания Слуцкого краеведческого музея.',
		'categories': ('Official documents of Russia', 'Sluck'),
	},
	{
		'slug': 'dakument-svidetelstvo-vypolnennoi-voinskoi-povinnosti-dlia-uvolniaemykh-s-deistvitelnoi-voennoi-sluzhby',
		'filename': 'Official certificate of completed military service (1917) - Slutsk Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1917',
		'official_exempt': True,
		'description_en': '1917 official certificate of fulfilled military service for soldiers discharged from active duty. Collection of the Slutsk Local History Museum.',
		'description_be': 'Пасведчанне аб выкананні воінскай павіннасці (1917). Са збору Слуцкага краязнаўчага музея.',
		'description_ru': 'Свидетельство выполненной воинской повинности для увольняемых с действительной военной службы (1917). Из собрания Слуцкого краеведческого музея.',
		'categories': ('Documents of the Russian Empire', 'Sluck'),
	},
	{
		'slug': 'svidetelstvo-svidtelstvo-ob-uspekhakh-i-povedenii-uchenika-2-klassa-koidanovskago-chetyrekhklassnago-gorodskogo-uchilishcha-soroko-vladimira',
		'filename': 'Koydanava Four-Class City School progress certificate for Vladimir Soroko (1912) - Dzyarzhynsk Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1912',
		'official_exempt': True,
		'description_en': '1912 official school academic and conduct certificate issued by the Koydanava (modern Dzyarzhynsk) Four-Class City School for second-grade pupil Vladimir Soroko. Collection of the Dzyarzhynsk District Museum of Local Lore.',
		'description_be': 'Пасведчанне аб поспехах і паводзінах вучня 2-га класа Койданаўскага чатырохкласнага гарадскога вучылішча Уладзіміра Сарокі (1912). Са збору Дзяржынскага раённага гісторыка-краязнаўчага музея.',
		'description_ru': 'Свидетельство об успехах и поведении ученика 2-го класса Койдановского четырёхклассного городского училища Владимира Сороко (1912). Из собрания Дзержинского районного историко-краеведческого музея.',
		'categories': ('Documents of the Russian Empire', 'Dziaržynsk'),
	},
	{
		'slug': 'pasvedchanne-metricheskoe-svidtelstvo-4',
		'filename': 'Nizhny Novgorod Consistory birth certificate of Vyacheslav Myakota, cousin of Maksim Bahdanovich (1914) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1914-10-18',
		'official_exempt': True,
		'description_en': 'Official birth and baptismal certificate issued on 18 October 1914 by the Nizhny Novgorod Spiritual Consistory for Vyacheslav, son of Alexandra Afanasyevna Myakota (maternal aunt of Belarusian poet Maksim Bahdanovich). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Метрычнае пасведчанне Ніжагародскай духоўнай кансісторыі аб нараджэнні Вячаслава, сына Аляксандры Апанасаўны Мякоты (18 кастрычніка 1914 г.). Са збору Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Метрическое свидетельство Нижегородской духовной консистории о рождении Вячеслава, сына Александры Афанасьевны Мякото (18 октября 1914 г.). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Documents of the Russian Empire', 'Maksim Bahdanovich Museum, Minsk'),
	},
]


def main() -> None:
	'''Upload all 19 curated Batch 26 official documents & Kupala petition and audit.'''
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	base_dir = Path('downloads/batch26_docs')
	receipts_path = Path('batch26_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists():
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_slugs = {r['slug'] for r in receipts if r.get('status') in ('uploaded', 'duplicate_sha1')}

	total = len(ITEMS)
	for idx, spec in enumerate(ITEMS, start=1):
		slug = spec['slug']
		if slug in done_slugs:
			print(f'[{idx}/{total}] Already done: {slug}', flush=True)
			continue

		raw = json.loads((base_dir / f'{slug}.json').read_text(encoding='utf-8'))
		rec = parse_exhibit_json(raw)
		local_img = base_dir / f'{slug}.jpg'
		img_bytes = local_img.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()

		decision = evaluate_rights(
			rec,
			visual_2d_verified=True,
			author_death_years=DEATH_YEARS,
			is_belarus_official_exempt=bool(spec.get('official_exempt', False)),
			current_year=2026,
		)
		if not decision.eligible:
			raise RuntimeError(f'Legal check failed for {slug}: {decision.reason}')

		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{idx}/{total}] SKIP dup SHA-1 {slug}: {dups}', flush=True)
			receipts.append({'slug': slug, 'status': 'duplicate_sha1', 'existing': dups, 'sha1': sha1_hex})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding='utf-8')
			continue

		wikitext = build_commons_wikitext(
			rec,
			decision,
			description_en=spec['description_en'],
			description_be=spec['description_be'],
			description_ru=spec['description_ru'],
			author_wikitext=spec['author_wikitext'],
			date_wikitext=spec['date_wikitext'],
			categories=spec['categories'],
			image_url=rec.image_urls[0],
			use_artwork_template=False,
		)

		summary = f'Upload public domain historical document from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
		result = upload_to_commons(
			local_path=local_img,
			target_filename=spec['filename'],
			wikitext=wikitext,
			summary=summary,
		)
		if result['sha1'].lower() != sha1_hex.lower() or result['size'] != len(img_bytes):
			raise RuntimeError(f'Post-upload verification mismatch for {slug}: {result}')

		receipts.append({
			'slug': slug,
			'status': 'uploaded',
			'commons_title': result['title'],
			'commons_url': result['url'],
			'sha1': sha1_hex,
			'bytes': len(img_bytes),
			'license': decision.license_wikitext,
			'source_url': rec.detail_url,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding='utf-8')
		print(f'[{idx}/{total}] UPLOADED {result["title"]}', flush=True)
		time.sleep(0.8)

	# Built-in Commons audit
	uploaded_titles = [r['commons_title'] for r in receipts if r.get('status') == 'uploaded']
	all_cats: set[str] = set()
	bad: list[tuple[str, str]] = []
	for i in range(0, len(uploaded_titles), 40):
		res = commons_site.simple_request(
			action='query',
			titles='|'.join(uploaded_titles[i:i + 40]),
			prop='categories',
			cllimit='max',
		).submit()
		for p in res['query']['pages'].values():
			t = p['title']
			for c in p.get('categories', []):
				ct = c['title']
				all_cats.add(ct)
				low = ct.lower()
				if any(k in low for k in ['error', 'incorrect', 'unknown (other)', 'problem', 'untagged', 'no license']):
					bad.append((t, ct))

	cat_list = sorted(all_cats)
	redlinks: list[str] = []
	for i in range(0, len(cat_list), 50):
		cres = commons_site.simple_request(action='query', titles='|'.join(cat_list[i:i + 50])).submit()
		for p in cres['query']['pages'].values():
			if 'missing' in p:
				redlinks.append(p['title'])

	print(f'BATCH 26 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
