'''Upload Batch 80 (24 visually verified flat 2D new dkmf.by additions, interwar Belarusian/Polish periodicals, URAA-safe artworks & interwar documents).

Includes:
- Newly added dkmf.by exhibits (Dec 15-21, 2026) & classic editions (4 items):
  Nasha Zarya No. 4 (1912) and No. 7-8 (1913, St. Petersburg), 1897 Warsaw
  title page of H. T. Buckle's Historya cywilizacyi w Anglii (833x1272 px,
  trans. Adam Dobrowolski d. 1921, Baku library stamps), and 1948 BSSR
  Government House Administration housing order No. 17 for National Poet
  Piatrus Brouka (PD-BY-exempt).
- Interwar Vilnia Belarusian periodicals & Nowogrodek Mickiewicz edition (6 items):
  1931 Nowogrodek Mickiewicz Committee Poezje title page (1500x2065 px, ed.
  Tadeusz Pini d. 1937), Nioman No. 1 (1932), Samapomach No. 1 (Oct 1932),
  and Kalossie issues 1936, 1937, 1938 (PL_URAA_1996, all in dedicated
  Wikidata-linked periodical categories).
- Interwar Second Polish Republic official/institutional documents & calendars (10 items):
  1937 pocket calendar & world time-zone map, 1931 certified Baranavicy house
  register, 1933 Polish military service book (Baranavicy county), 1936 Lida
  Ardal factory Chemical Workers Union card, 1936/37 Zabinka school register,
  1937 Brest-on-the-Bug Russian Elementary School diary, three 1936-1939
  Czerechowski Pharmacy prescriptions from Dziatlava (Zdzieciol, cleanly
  cropped to paper edges), and 1942 Polish Red Cross Kalendarzyk P. C. K. 1943.
- URAA-safe Belarusian drawings, photography & literature (4 items):
  two signed drawings by Kanstancin Bylyc (1906-1944, including 10 Feb 1943
  Corner of Tomsk in colored pencil and Art Deco ink drawing), 1901-1917
  photograph by Hryhoryj Miranski (1875-1942), and 1928 Yakub Kolas Niomnau
  dar i insyja raskazy cover (Vilnia, B. Kleckin).

Supports `--dry-run`, SHA-1 deduplication, cached perceptual Commons higher-res
deduplication, incremental receipts in `batch80_receipts.json`, and a post-upload
live Commons audit.
'''

import hashlib
import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from PIL import Image

from commons_dedup import find_commons_higher_res_matches
from commons_ops import (
	DEFAULT_PYWIKIBOT_DIR,
	DKMF_COMMON_CATEGORY,
	build_commons_wikitext,
	check_commons_sha1,
	upload_to_commons,
)
from dkmf_client import parse_exhibit_json
import rights


ITEMS: list[dict[str, Any]] = [
	# --- 1. Periodicals & Classic Editions (9) ---
	{
		'slug': 'chasops-nasha-zarja',
		'file': 'downloads/batch80_pl_and_new/03_chasops-nasha-zarja.jpg',
		'filename': 'Nasha Zarya journal No. 4 (St. Petersburg, 1912) - Miadziel Museum.jpg',
		'description_en': 'Front cover of the Russian Empire monthly journal "Nasha Zarya" ("Our Dawn"), Issue No. 4, published in St. Petersburg in 1912 (Miadziel Museum of People\'s Glory).',
		'categories': ('Nasha zarya', '1912 in Russia', 'Russian-language magazines', 'Magazines of the Russian Empire'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'RU'},
		'dedup_queries': ('Наша заря 1912 4',),
		'dedup_categories': ('Nasha zarya',),
	},
	{
		'slug': 'chasops-nasha-zarja-2',
		'file': 'downloads/batch80_pl_and_new/04_chasops-nasha-zarja-2.jpg',
		'filename': 'Nasha Zarya journal No. 7-8 (St. Petersburg, 1913) - Miadziel Museum.jpg',
		'description_en': 'Front cover of the Russian Empire monthly journal "Nasha Zarya" ("Our Dawn"), Double Issue No. 7-8, published in St. Petersburg in 1913 (Miadziel Museum of People\'s Glory).',
		'categories': ('Nasha zarya', '1913 in Russia', 'Russian-language magazines', 'Magazines of the Russian Empire'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'RU'},
		'dedup_queries': ('Наша заря 1913 7-8',),
		'dedup_categories': ('Nasha zarya',),
	},
	{
		'slug': 'kniga-historya-cywilizacyi-w-anglii',
		'file': 'downloads/batch80_pl_and_new/06_kniga-historya-cywilizacyi-w-anglii_p2.jpg',
		'filename': 'H. T. Buckle Historya cywilizacyi w Anglii Polish title page with Baku library stamps (Warsaw, 1897) - Dziarzynava Museum.jpg',
		'description_en': 'Title page of the 1897 Warsaw Polish edition of Henry Thomas Buckle\'s (1821-1862) "History of Civilization in England" ("Historya cywilizacyi w Anglii"), popular abridgment by Osip Notovich (1849-1914) translated into Polish by Adam Dobrowolski (1860-1921), published by Gebethner i Wolff, bearing historical Baku society and Azerbaijan Central State Library ownership stamps (Dziarzynava Estate Museum).',
		'categories': ('Henry Thomas Buckle', '1897 books', 'Polish-language books', 'Libraries in Baku', 'Baku'),
		'rights_kwargs': {'published_pre_cutoff': True, 'author_death_years': {'Buckle H.T.': 1921}},
		'dedup_queries': ('Historya cywilizacyi w Anglii 1897 Gebethner',),
		'dedup_categories': ('Henry Thomas Buckle',),
	},
	{
		'slug': 'kniga-poezje-poeziia',
		'file': 'downloads/batch80_pl_and_new/25_kniga-poezje-poeziia_p2.jpg',
		'filename': 'Adam Mickiewicz Poezje complete illustrated edition edited by Tadeusz Pini title page (Navahrudak, 1931) - Baranavicy Museum.jpg',
		'description_en': 'Title page of the 1931 Navahrudak (Nowogrodek) complete illustrated edition of Adam Mickiewicz\'s (1798-1855) "Poezje" and "Books of the Polish People and of the Polish Pilgrimage", edited by Tadeusz Pini (1872-1937) and published by the Navahrudak Mickiewicz Committee on the 75th anniversary of the poet\'s death (Baranavicy Local History Museum).',
		'categories': ('Adam Mickiewicz', 'Navahrudak', '1931 books', '1931 in Poland', 'Polish-language books', 'Second Polish Republic'),
		'rights_kwargs': {'author_death_years': {'Адам Мицкевич': 1937}},
		'dedup_queries': ('Mickiewicz Poezje Nowogrodek 1931 Pini',),
		'dedup_categories': ('Adam Mickiewicz', 'Navahrudak'),
	},
	{
		'slug': 'chasops-neman',
		'file': 'downloads/batch80_pl_and_new/10_chasops-neman_p2.jpg',
		'filename': 'Nioman Belarusian literary-artistic-scientific monthly No. 1 title page (Vilnia, 1932) - Minsk Regional Museum.jpg',
		'description_en': 'Title page of the Belarusian literary, artistic, and scientific monthly journal "Nioman" (No. 1, 1932), published in Vilnia in the Second Polish Republic (Minsk Regional Local History Museum).',
		'categories': ('Nioman (1931–1932)', 'Belarusian-language magazines', 'Magazines of Poland', '1932 in Poland', 'Vilnius in the 1930s'),
		'rights_kwargs': {'published_pre_cutoff': True, 'allow_anonymous_override': True, 'anonymous_published_country': 'PL_URAA_1996'},
		'dedup_queries': ('Нёман 1932 Вільня',),
		'dedup_categories': ('Nioman (1931–1932)',),
	},
	{
		'slug': 'chasops-samapomach-28',
		'file': 'downloads/batch80_pl_and_new/11_chasops-samapomach-28_p2.jpg',
		'filename': 'Samapomach Belarusian cooperative-economic journal No. 1 title page (Vilnia, Oct 1932) - Minsk Regional Museum.jpg',
		'description_en': 'Title page of the Belarusian cooperative and economic periodical "Samapomach" (Year I, No. 1, October 1932), published in Vilnia in the Second Polish Republic (Minsk Regional Local History Museum).',
		'categories': ('Samapomach (1932–1933)', 'Belarusian-language magazines', 'Magazines of Poland', '1932 in Poland', 'Vilnius in the 1930s'),
		'rights_kwargs': {'published_pre_cutoff': True, 'allow_anonymous_override': True, 'anonymous_published_country': 'PL_URAA_1996'},
		'dedup_queries': ('Самапомач 1932 Вільня',),
		'dedup_categories': ('Samapomach (1932–1933)',),
	},
	{
		'slug': 'chasops-kalosse-3',
		'file': 'downloads/batch80_pl_and_new/13_chasops-kalosse-3_p2.jpg',
		'filename': 'Kalossie Belarusian literary-scientific journal Book 1 (5) title page (Vilnia, 1936) - Minsk Regional Museum.jpg',
		'description_en': 'Typographic title page of the Belarusian literary and scientific journal "Kalossie", Book 1 (5), Year II (1936), published in Vilnia in the Second Polish Republic (Minsk Regional Local History Museum).',
		'categories': ('Kałośsie (1935–1939)', 'Belarusian-language magazines', 'Magazines of Poland', '1936 in Poland', 'Vilnius in the 1930s'),
		'rights_kwargs': {'published_pre_cutoff': True, 'allow_anonymous_override': True, 'anonymous_published_country': 'PL_URAA_1996'},
		'dedup_queries': ('Калосьсе 1936',),
		'dedup_categories': ('Kałośsie (1935–1939)',),
	},
	{
		'slug': 'chasops-kalosse-6',
		'file': 'downloads/batch80_pl_and_new/14_chasops-kalosse-6_p2.jpg',
		'filename': 'Kalossie Belarusian literary-scientific journal Book 1 (10) title page (Vilnia, 1937) - Minsk Regional Museum.jpg',
		'description_en': 'Typographic title page of the Belarusian literary and scientific journal "Kalossie", Book 1 (10), Year III (1937), published in Vilnia in the Second Polish Republic (Minsk Regional Local History Museum).',
		'categories': ('Kałośsie (1935–1939)', 'Belarusian-language magazines', 'Magazines of Poland', '1937 in Poland', 'Vilnius in the 1930s'),
		'rights_kwargs': {'published_pre_cutoff': True, 'allow_anonymous_override': True, 'anonymous_published_country': 'PL_URAA_1996'},
		'dedup_queries': ('Калосьсе 1937',),
		'dedup_categories': ('Kałośsie (1935–1939)',),
	},
	{
		'slug': 'chasops-kalosse',
		'file': 'downloads/batch80_pl_and_new/15_chasops-kalosse_p2.jpg',
		'filename': 'Kalossie Belarusian literary-scientific journal Year IV Books 1-4 title page (Vilnia, 1938) - Minsk Regional Museum.jpg',
		'description_en': 'Typographic title page of the Belarusian literary and scientific journal "Kalossie", Year IV, Books 1 (14) to 4 (17) (1938), published in Vilnia in the Second Polish Republic (Minsk Regional Local History Museum).',
		'categories': ('Kałośsie (1935–1939)', 'Belarusian-language magazines', 'Magazines of Poland', '1938 in Poland', 'Vilnius in the 1930s'),
		'rights_kwargs': {'published_pre_cutoff': True, 'allow_anonymous_override': True, 'anonymous_published_country': 'PL_URAA_1996'},
		'dedup_queries': ('Калосьсе 1938',),
		'dedup_categories': ('Kałośsie (1935–1939)',),
	},
	# --- 2. Official BSSR Document & Interwar Polish Documents/Calendars (11) ---
	{
		'slug': 'order-2',
		'file': 'downloads/batch80_pl_and_new/09_order-2.jpg',
		'filename': 'BSSR Government House Administration housing order No. 17 for poet Piatrus Brouka (15 May 1948) - Piatrus Brouka Museum.jpg',
		'description_en': 'Official housing allocation order No. 17 issued on 15 May 1948 by the Administration of the Government House of the Belarusian SSR granting apartment No. 35 on K. Marx Street in Minsk to Belarusian poet Piatrus Brouka and his family (Literary Museum of Piatrus Brouka).',
		'categories': ('Piatruś Broŭka', 'Documents of Belarus', '1948 in Belarus'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('Бровка ордер 1948',),
		'dedup_categories': ('Piatruś Broŭka',),
	},
	{
		'slug': 'knga-skrocony-kalendarzyc-na-rok-1938',
		'file': 'downloads/batch80_pl_and_new/21_knga-skrocony-kalendarzyc-na-rok-193_p2.jpg',
		'filename': 'Polish pocket calendar Skrocony kalendarzyk na rok 1938 with world time zone map (1937) - Minsk Regional Museum.jpg',
		'description_en': 'Open spread of the interwar Polish pocket reference book "Skrocony kalendarzyk na rok 1938" showing the 1938 calendar, movable feasts for 1936-1950, and a world time zone map (published 1937 in the Second Polish Republic; Minsk Regional Local History Museum).',
		'categories': ('Calendars of Poland', '1938 calendars', '1937 in Poland', 'Second Polish Republic'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'PL_URAA_1996'},
		'dedup_queries': ('Skrocony kalendarzyk 1938',),
		'dedup_categories': ('Calendars of Poland',),
	},
	{
		'slug': 'kniga-domovaia-dlia-registratcii-zhiltcov-prozhivaiushchikh-po-adresu-g-baranovichi-ul-shoseinaia-5a-na-polskom-i-russkom-iazykakh',
		'file': 'downloads/batch80_pl_and_new/29_kniga-domovaia-dlia-registratcii-zhi_p2.jpg',
		'filename': 'Certified municipal house register page with wax seal in Baranavicy (1931) - Baranavicy Museum.jpg',
		'description_en': 'Officially certified Polish municipal house register page ("Domowa ksiazka meldunkowa") with red wax seal and Mayor of Baranavicy signature for 5a Shoseinaya Street in Baranavicy, Second Polish Republic (1931; Baranavicy Local History Museum).',
		'categories': ('Baranavičy', 'History of Baranavičy', 'Documents of the Second Polish Republic', '1931 in Poland'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'PL_URAA_1996'},
		'dedup_queries': ('Барановичи домовая книга 1931',),
		'dedup_categories': ('History of Baranavičy',),
	},
	{
		'slug': 'bilet-voennyi-zeidelia-frantishka-1911-g-rozhd-zhitelia-d-svoiashki-novomyshskoi-gminy-baranovichskogo-poveta-prizvannogo-sluzhit-v-20-polk-legkoi-artillerii-na-polskom-iazyke',
		'file': 'downloads/batch80_pl_and_new/30_bilet-voennyi-zeidelia-frantishka-19_p2.jpg',
		'filename': 'Polish military service book of Franciszek Zejdel from Baranavicy County (1933) - Baranavicy Museum.jpg',
		'description_en': 'Open spread of the 1933 Second Polish Republic military service book (Ksiazeczka wojskowa) issued to Franciszek Zejdel (b. 1911, Novaja Mys gmina, Baranavicy county), recording Belarusian native language, Polish nationality, Roman Catholic faith, and service as artillery gunner in the 20th Light Artillery Regiment (Baranavicy Local History Museum).',
		'categories': ('Baranavičy', 'History of Baranavičy', 'Identity documents of Poland', 'Documents of the Second Polish Republic', '1933 in Poland'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'PL_URAA_1996'},
		'dedup_queries': ('Зейдель военный билет 1933',),
		'dedup_categories': ('Identity documents of Poland',),
	},
	{
		'slug': 'dakument-legitymacia',
		'file': 'downloads/batch80_pl_and_new/31_dakument-legitymacia.jpg',
		'filename': 'Chemical Industry Workers Union membership card of Marta Hryhorjeva at Ardal factory in Lida (5 Jan 1936) - Lida Museum.jpg',
		'description_en': 'Membership card (Legitymacia No. 44616) of the Central Union of Chemical Industry Workers in the Republic of Poland issued on 5 January 1936 to worker Marta Hryhorjeva (b. 1900), employed at the Ardal rubber footwear factory in Lida (Lida Historical and Art Museum).',
		'categories': ('Lida', 'History of Lida', 'Identity documents of Poland', 'Documents of the Second Polish Republic', '1936 in Poland'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'PL_URAA_1996'},
		'dedup_queries': ('Ардаль Лида Legitymacia 1936',),
		'dedup_categories': ('History of Lida',),
	},
	{
		'slug': 'dokument-dziennik',
		'file': 'downloads/batch80_pl_and_new/32_dokument-dziennik.jpg',
		'filename': 'Polish public school register Dziennik na rok szkolny 1936-37 (Lwow, 1936) - Zabinka Museum.jpg',
		'description_en': 'Title page of a 1936/37 Polish public school register ("Dziennik na rok szkolny 1936/37") published by the State School Book Publishing House in Lwow and used in the Brest-Zabinka region (Zabinka District Historical and Local History Museum).',
		'categories': ('Žabinka', 'Documents of the Second Polish Republic', '1936 in Poland'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'PL_URAA_1996'},
		'dedup_queries': ('Dziennik 1936/37 Жабинка',),
		'dedup_categories': ('Žabinka',),
	},
	{
		'slug': 'dokument-dnevnik',
		'file': 'downloads/batch80_pl_and_new/33_dokument-dnevnik.jpg',
		'filename': 'Russian Elementary School student homework diary in Brest-on-the-Bug (1937) - Zabinka Museum.jpg',
		'description_en': 'Front cover of the 1937 student homework diary of 6th-grade pupil Vladimir Bai at the Russian Elementary School of the Russian Charitable Society in Poland, published by Nowy Swiat Bookshop in Brest-on-the-Bug (Zabinka District Historical and Local History Museum).',
		'categories': ('Brest (Belarus)', 'Documents of the Second Polish Republic', '1937 in Poland'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'PL_URAA_1996'},
		'dedup_queries': ('Дневник Русская начальная школа Брест 1937',),
		'dedup_categories': ('Documents of the Second Polish Republic',),
	},
	{
		'slug': 'recept-aptechni-2',
		'file': 'downloads/batch80_pl_and_new/cropped/34_recept-aptechni-2.jpg',
		'filename': 'Czerechowski Pharmacy prescription label No. 1433 in Dziatlava (7 Aug 1936) - Dziatlava Museum.jpg',
		'description_en': 'Printed Polish pharmacy prescription label No. 1433 ("Officina Sanitatis — Mgr. F. B. Czerechowski, Apteka i Laboratorjum Farmaceutyczne w Zdzieciole") dated 7 August 1936 in Dziatlava, Second Polish Republic, cropped cleanly to paper edges (Dziatlava State Historical and Local History Museum).',
		'categories': ('Dziatlava', 'Dziatlava District', 'Medical prescriptions', 'Pharmacies in Poland', '1936 in Poland'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'PL_URAA_1996'},
		'dedup_queries': ('Czerechowski Zdzieciol 1936',),
		'dedup_categories': ('Dziatlava',),
	},
	{
		'slug': 'recept-aptechni',
		'file': 'downloads/batch80_pl_and_new/cropped/35_recept-aptechni_p2.jpg',
		'filename': 'Czerechowski Pharmacy prescription label No. 307 in Dziatlava (4 Mar 1938) - Dziatlava Museum.jpg',
		'description_en': 'Red-ink printed Polish pharmacy prescription label No. 307 ("Officina Sanitatis — Mgr. F. B. Czerechowski, Apteka i Laboratorjum Farmaceutyczne w Zdzieciole") dated 4 March 1938 in Dziatlava, Second Polish Republic, cropped cleanly to paper edges (Dziatlava State Historical and Local History Museum).',
		'categories': ('Dziatlava', 'Dziatlava District', 'Medical prescriptions', 'Pharmacies in Poland', '1938 in Poland'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'PL_URAA_1996'},
		'dedup_queries': ('Czerechowski Zdzieciol 1938',),
		'dedup_categories': ('Dziatlava',),
	},
	{
		'slug': 'recept-aptechni-3',
		'file': 'downloads/batch80_pl_and_new/cropped/36_recept-aptechni-3.jpg',
		'filename': 'Czerechowski Pharmacy prescription label No. 1599 in Dziatlava (4 May 1939) - Dziatlava Museum.jpg',
		'description_en': 'Red-ink printed Polish pharmacy prescription label No. 1599 ("Officina Sanitatis — Mgr. F. B. Czerechowski, Apteka i Laboratorjum Farmaceutyczne w Zdzieciole") dated 4 May 1939 in Dziatlava, Second Polish Republic, cropped cleanly to paper edges (Dziatlava State Historical and Local History Museum).',
		'categories': ('Dziatlava', 'Dziatlava District', 'Medical prescriptions', 'Pharmacies in Poland', '1939 in Poland'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'PL_URAA_1996'},
		'dedup_queries': ('Czerechowski Zdzieciol 1939',),
		'dedup_categories': ('Dziatlava',),
	},
	{
		'slug': 'knizhka-zapisnaia-kalendarzyk-p-c-k-1943',
		'file': 'downloads/batch80_pl_and_new/38_knizhka-zapisnaia-kalendarzyk-p-c-k-.jpg',
		'filename': 'Polish Red Cross pocket calendar Kalendarzyk P. C. K. 1943 cover (1942) - Vileyka Museum.jpg',
		'description_en': 'Front cover of the Polish Red Cross pocket notebook calendar "Kalendarzyk P. C. K. 1943", printed in 1942 (Vileyka Local History Museum).',
		'categories': ('Polish Red Cross', 'Calendars of Poland', '1943 calendars', '1942 in Poland'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'PL_URAA_1996'},
		'dedup_queries': ('Kalendarzyk PCK 1943',),
		'dedup_categories': ('Polish Red Cross',),
	},
	# --- 3. URAA-Safe Belarusian Drawings, Photography & Literature (4) ---
	{
		'slug': 'grafchni-arkush-1914',
		'file': 'downloads/batch80_pl_and_new/bylyc_grafchni-arkush-1914.jpg',
		'filename': 'Corner of Tomsk colored-pencil drawing by Kanstancin Bylyc (10 Feb 1943) - Belarus Theatre Museum.jpg',
		'description_en': 'Signed colored-pencil drawing "Corner of Tomsk" ("Kutok Tomska") depicting wooden Siberian houses, a cylindrical poster kiosk, and a woman in a lighted window, drawn on 10 February 1943 by Belarusian actor and artist Kanstancin Fiodaravic Bylyc (1906-1944) during wartime evacuation in Tomsk (State Museum of the History of Theatre and Musical Culture of the Republic of Belarus).',
		'categories': ('Tomsk in art', 'History of Tomsk', 'Drawings from Belarus', '1943 drawings'),
		'rights_kwargs': {'author_death_years': {'Быліч К.Ф. Канстанцін Фёдаравіч': 1944}},
		'dedup_queries': ('Быліч Томск 1943',),
		'dedup_categories': ('Tomsk in art',),
	},
	{
		'slug': 'maljunak-pod-shoroh-tvoih-resnic',
		'file': 'downloads/batch80_pl_and_new/bylyc_maljunak-pod-shoroh-tvoih-resnic.jpg',
		'filename': 'Under the Rustle of Your Eyelashes ink drawing by Kanstancin Bylyc (pre-1944) - Belarus Theatre Museum.jpg',
		'description_en': 'Signed Art Deco black-ink drawing "Under the Rustle of Your Eyelashes" ("Pod shorokh tvoikh resnits") depicting a stylized seated woman smoking in polka-dot trousers, by Belarusian actor and artist Kanstancin Fiodaravic Bylyc (1906-1944; State Museum of the History of Theatre and Musical Culture of the Republic of Belarus).',
		'categories': ('Drawings from Belarus',),
		'rights_kwargs': {'author_death_years': {'Быліч К.Ф. Канстанцін Фёдаравіч': 1944}},
		'dedup_queries': ('Быліч Под шорох твоих ресниц',),
		'dedup_categories': ('Drawings from Belarus',),
	},
	{
		'slug': 'fatagrafja-326',
		'file': 'downloads/batch80_art_books_maps/05_fatagrafja-326.jpg',
		'filename': 'Mother and two daughters portrait photographed by Hryhoryj Miranski (1901-1917) - Maksim Bahdanovic Museum.jpg',
		'description_en': 'Early 20th-century studio photograph of a mother with two young daughters photographed by Hryhoryj (Grigory) Miranski (1875-1942; Maksim Bahdanovic Literary Museum).',
		'categories': ('1917 in Belarus',),
		'rights_kwargs': {'published_pre_cutoff': True, 'author_death_years': {'Міранскі Г.': 1942}},
		'dedup_queries': ('Миранский мать две девочки',),
		'dedup_categories': ('1917 in Belarus',),
	},
	{
		'slug': 'knga-nemna-dar--nshija-raskazi',
		'file': 'downloads/batch80_art_books_maps/20_knga-nemna-dar--nshija-raskazi.jpg',
		'filename': 'Yakub Kolas Niomnau dar i insyja raskazy cover (Vilnia, 1928) - Hudzievicy Museum.jpg',
		'description_en': 'Front cover of Yakub Kolas\'s (1882-1956) Belarusian short story collection "Niomnau dar i insyja raskazy", published in Vilnia in 1928 by B. Kleckin Publishing House (Hudzievicy State Literary and Local History Museum).',
		'categories': ('Yakub Kolas', 'Belarusian-language books', '1928 books', 'History of Vilnius'),
		'rights_kwargs': {'published_pre_cutoff': True, 'author_death_years': {'Якуб Колас': 1956}},
		'dedup_queries': ('Нёмнаў дар 1928 Колас',),
		'dedup_categories': ('Yakub Kolas',),
	},
]


def _load_meta_by_slug() -> dict[str, dict[str, Any]]:
	'''Load raw exhibit JSON and per-file URLs keyed by slug across Batch 80 metadata pools.'''
	by_slug: dict[str, dict[str, Any]] = {}
	for entry in json.loads(Path('downloads/batch80_pl_and_new/meta.json').read_text(encoding='utf-8')):
		by_slug[entry['slug']] = entry
	for entry in json.loads(Path('downloads/batch80_art_books_maps/candidates_meta.json').read_text(encoding='utf-8')):
		slug = entry.get('slug') or entry.get('raw', {}).get('Url')
		if slug and slug not in by_slug:
			by_slug[slug] = {'slug': slug, 'raw': entry['raw'], 'all_files': []}
	for raw in json.loads(Path('downloads/pools_index/full_2d_scan/grafika_all.json').read_text(encoding='utf-8')):
		slug = raw.get('Url')
		if slug in ('grafchni-arkush-1914', 'maljunak-pod-shoroh-tvoih-resnic'):
			by_slug[slug] = {'slug': slug, 'raw': raw, 'all_files': []}
	return by_slug


def main() -> None:
	'''Dry-run or execute Batch 80 uploads to Wikimedia Commons.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	pywikibot.config.usernames['commons']['commons'] = 'Vitaly Zdanevich'
	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	meta_by_slug = _load_meta_by_slug()

	# Pre-flight: verify every target category exists and is neither redirect nor soft-redirect
	all_cats = sorted({f'Category:{c}' for it in ITEMS for c in it['categories']} | {f'Category:{DKMF_COMMON_CATEGORY}'})
	missing_or_bad: list[str] = []
	for i in range(0, len(all_cats), 40):
		chunk = all_cats[i:i + 40]
		res = commons_site.simple_request(
			action='query',
			titles='|'.join(chunk),
			redirects='1',
			prop='templates',
			tltemplates='Template:Category redirect',
			tllimit='max',
		).submit()
		if res['query'].get('redirects'):
			missing_or_bad.append(f'REDIRECT: {res["query"]["redirects"]}')
		for p in res['query']['pages'].values():
			if 'missing' in p:
				missing_or_bad.append(f'MISSING: {p["title"]}')
			if p.get('templates'):
				missing_or_bad.append(f'SOFT_REDIR: {p["title"]}')
	if missing_or_bad:
		raise RuntimeError('Category validation errors:\n' + '\n'.join(missing_or_bad))

	receipts_path = Path('batch80_receipts.json')
	receipts: list[dict[str, Any]] = (
		json.loads(receipts_path.read_text(encoding='utf-8'))
		if receipts_path.exists() and not dry_run
		else []
	)
	done_slugs = {r['slug'] for r in receipts}
	dedup_cache: dict[str, Any] = {}
	seen_filenames: set[str] = set()
	total = len(ITEMS)

	for pos, item in enumerate(ITEMS, 1):
		slug = item['slug']
		fname = item['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate target filename: {fname}')
		seen_filenames.add(fname)
		if len(fname.encode('utf-8')) > 235:
			raise ValueError(f'Filename too long: {fname}')

		m = meta_by_slug[slug]
		rec = parse_exhibit_json(dict(m['raw']))

		if not dry_run and slug in done_slugs:
			print(f'[{pos}/{total}] SKIP already processed {slug}', flush=True)
			continue

		dec = rights.evaluate_rights(
			rec,
			visual_2d_verified=True,
			current_year=2026,
			**item['rights_kwargs'],
		)
		if not dec.eligible:
			raise RuntimeError(f'Rights blocked {slug}: {dec.reason}')

		fpath = Path(item['file'])
		if not fpath.exists():
			raise FileNotFoundError(f'Missing image file for {slug}: {fpath}')
		img_bytes = fpath.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()
		with Image.open(fpath) as im:
			img_w, img_h = im.size
		dims_tag = f'{img_w}x{img_h} px'

		# Pick exact source image URL matching p2 if applicable
		img_url = rec.image_urls[0] if rec.image_urls else ''
		if '_p2' in fpath.name and len(m.get('all_files', [])) >= 2:
			img_url = m['all_files'][1]['url']

		use_art = slug in ('grafchni-arkush-1914', 'maljunak-pod-shoroh-tvoih-resnic')
		wt = build_commons_wikitext(
			rec,
			dec,
			description_en=item['description_en'],
			categories=item['categories'],
			use_artwork_template=use_art,
			image_url=img_url,
		)
		if f'[[Category:{DKMF_COMMON_CATEGORY}]]' not in wt:
			raise RuntimeError(f'Missing shared category for {slug}')

		if dry_run:
			tag = dec.license_wikitext.replace('\n', ' + ')
			print(f'[{pos}/{total}] DRY-RUN OK: ({dims_tag}) {fname} | {tag}', flush=True)
			continue

		if item.get('dedup_queries') or item.get('dedup_categories'):
			matches = find_commons_higher_res_matches(
				commons_site,
				fpath,
				search_queries=item.get('dedup_queries', ()),
				categories=item.get('dedup_categories', ()),
				max_hamming=10,
				cache=dedup_cache,
			)
			if matches:
				top = matches[0]
				print(
					f'[{pos}/{total}] SKIP higher/equal-res exists {slug}: '
					f'{top["title"]} ({top["width"]}x{top["height"]}, d={top["hamming"]})',
					flush=True,
				)
				receipts.append({
					'slug': slug,
					'status': 'commons_higher_res_exists',
					'existing_title': top['title'],
					'existing_width': top['width'],
					'existing_height': top['height'],
					'hamming': top['hamming'],
					'local_width': img_w,
					'local_height': img_h,
					'source_url': rec.detail_url,
				})
				receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
				continue

		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{pos}/{total}] SKIP dup SHA-1 {slug}: {dups}', flush=True)
			receipts.append({
				'slug': slug,
				'status': 'duplicate_sha1',
				'existing': dups,
				'sha1': sha1_hex,
				'source_url': rec.detail_url,
			})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			continue

		summary = f'Upload public domain 2D museum artifact ({dims_tag}) from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
		result = upload_to_commons(
			local_path=fpath,
			target_filename=fname,
			wikitext=wt,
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
			'width': img_w,
			'height': img_h,
			'license': dec.license_wikitext,
			'source_url': rec.detail_url,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{pos}/{total}] UPLOADED {result["title"]} ({dims_tag})', flush=True)
		time.sleep(0.5)

	if dry_run:
		print(f'BATCH 80 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
		return

	uploaded_titles = [r['commons_title'] for r in receipts if r.get('status') == 'uploaded']
	all_used_cats: set[str] = set()
	bad: list[tuple[str, str]] = []
	for i in range(0, len(uploaded_titles), 20):
		params: dict[str, str] = {
			'action': 'query',
			'titles': '|'.join(uploaded_titles[i:i + 20]),
			'prop': 'categories',
			'cllimit': 'max',
		}
		while True:
			res = commons_site.simple_request(**params).submit()
			for p in res['query']['pages'].values():
				t = p['title']
				for c in p.get('categories', []):
					ct = c['title']
					all_used_cats.add(ct)
					low = ct.lower()
					if any(k in low for k in ('error', 'incorrect', 'unknown (other)', 'problem', 'untagged', 'no license', 'deletion')):
						bad.append((t, ct))
			if 'continue' not in res:
				break
			params.update(res['continue'])
	redlinks: list[str] = []
	cat_list = sorted(all_used_cats)
	for i in range(0, len(cat_list), 40):
		res = commons_site.simple_request(action='query', titles='|'.join(cat_list[i:i + 40])).submit()
		for p in res['query']['pages'].values():
			if 'missing' in p:
				redlinks.append(p['title'])
	print(f'BATCH 80 LIVE AUDIT: uploaded={len(uploaded_titles)}/{total} warnings={len(bad)} redlinks={len(redlinks)}', flush=True)
	if bad or redlinks:
		print('BAD:', bad, 'REDLINKS:', redlinks, flush=True)
		sys.exit(1)


if __name__ == '__main__':
	main()
