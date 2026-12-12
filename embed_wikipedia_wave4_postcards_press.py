'''Embed Batch 28-31 pre-1931 postcards, Belarusian press, Ober Ost passports, and WWI posters across 7 Wikipedia languages.

Covers 43 articles across `be` (19), `be-tarask` (12), `en` (5), `pl` (3),
`de` (2), `uk` (1), and `lt` (1). Includes `--dry-run` anchor verification and
idempotency via `wikipedia_wave4_receipts.json`.
'''

import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR


EDITS: list[dict[str, Any]] = [
	# --- Ober Ost (be, be-tarask, en, de) ---
	{
		'lang': 'be',
		'title': 'Обер-Ост',
		'anchor': '== Зносіны з мясцовым насельніцтвам і адукацыя ==',
		'section_title': '',
		'files': [
			(
				'Ober Ost German-Belarusian Lacinka passport cover Pass Paspart (Lida, 23 June 1916) - Lida Museum.jpg',
				'Вокладка нямецка-беларускага пашпарта Обер-Оста «Paß / Pašpart» (Ліда, 1916)',
			),
			(
				'Ober Ost Personal-Ausweis interior with portrait photo and thumbprint (Iuye, 2 May 1917) - Iuye Museum.jpg',
				'Пасведчанне асобы «Personal-Ausweis» Обер-Оста з фотаздымкам і адбіткам пальца (Іўе, 1917)',
			),
			(
				'Ober Ost Darlehnskasse Ost 1 Ostrubel banknote (1916) - Lyuban Museum.jpg',
				'Острубель — грашовая адзінка Обер-Оста (1916)',
			),
		],
		'summary': 'Дададзена галерэя арыгінальных дакументаў і острубля Обер-Оста (1916—1917, Дзяржкаталог Музейнага фонду Беларусі)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Обэр-Ост',
		'anchor': '== Зносіны зь мясцовым насельніцтвам ==',
		'section_title': '',
		'files': [
			(
				'Ober Ost German-Belarusian Lacinka passport cover Pass Paspart (Lida, 23 June 1916) - Lida Museum.jpg',
				'Вокладка нямецка-беларускага пашпарта Обэр-Оста «Paß / Pašpart» (Ліда, 1916)',
			),
			(
				'Ober Ost Personal-Ausweis interior with portrait photo and thumbprint (Iuye, 2 May 1917) - Iuye Museum.jpg',
				'Пасьведчаньне асобы «Personal-Ausweis» Обэр-Оста (Іўе, 1917)',
			),
			(
				'Ober Ost Darlehnskasse Ost 1 Ostrubel banknote (1916) - Lyuban Museum.jpg',
				'Острубель — грашовая адзінка Обэр-Оста (1916)',
			),
		],
		'summary': 'Дададзена галерэя арыгінальных дакумэнтаў і острубля Обэр-Оста (1916—1917, dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Ober Ost',
		'anchor': '== Communication with locals ==',
		'section_title': '',
		'files': [
			(
				'Ober Ost German-Belarusian Lacinka passport cover Pass Paspart (Lida, 23 June 1916) - Lida Museum.jpg',
				'Bilingual German–Belarusian Ober Ost passport cover ("Paß / Pašpart") issued in Lida, June 1916 (Lida Historical and Art Museum)',
			),
		],
		'summary': 'Add archival 1916 bilingual German-Belarusian Ober Ost passport cover from Lida Museum (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Ober Ost',
		'anchor': '== Besatzungspolitik ==',
		'section_title': '',
		'files': [
			(
				'Ober Ost German-Belarusian Lacinka passport cover Pass Paspart (Lida, 23 June 1916) - Lida Museum.jpg',
				'Zweisprachiger deutsch-belarussischer Ober-Ost-Pass („Paß / Pašpart“) aus Lida, Juni 1916',
			),
		],
		'summary': 'Historischen zweisprachigen Ober-Ost-Pass (1916, Museum Lida / dkmf.by) ergänzt',
	},
	# --- West Belarusian Press, TBS & Hramada (be, be-tarask, pl, en) ---
	{
		'lang': 'pl',
		'title': 'Towarzystwo Szkoły Białoruskiej',
		'anchor': '== Przypisy ==',
		'section_title': '== Galeria ==',
		'files': [
			(
				'Statut Towarzystwa Szkoly Bialoruskiej Belarusian School Society statute cover (Wilno, 1926) - Hudzievichy Museum.jpg',
				'Okładka statutu Towarzystwa Szkoły Białoruskiej (Wilno, 1926)',
			),
			(
				'Rodnyja Honi Belarusian journal No. 2 color cover by Jazep Horyd (Wilno, 1927) - Hudzievichy Museum.jpg',
				'Okładka czasopisma TBS „Rodnyja honi” nr 2 autorstwa Jazepa Horyda (Wilno, 1927)',
			),
		],
		'summary': 'Dodano historyczne wydania Towarzystwa Szkoły Białoruskiej (Wilno, 1926–1927, zbiory muzeum w Hudziewiczach)',
	},
	{
		'lang': 'pl',
		'title': 'Białoruska Włościańsko-Robotnicza Hromada',
		'anchor': '== Przypisy ==',
		'section_title': '== Prasa Hromady ==',
		'files': [
			(
				'Bielaruskaja Sprava Hramada newspaper No. 8 front page (15 May 1926) - Minsk Regional Museum.jpg',
				'Pierwsza strona organu BWRH „Biełaruskaja sprawa” nr 8 (Wilno, 15 maja 1926)',
			),
			(
				'Narodnaja Sprava West Belarusian newspaper No. 1 front page (19 June 1926) - Minsk Regional Museum.jpg',
				'Pierwsza strona gazety „Narodnaja sprawa” nr 1 (Wilno, 19 czerwca 1926)',
			),
		],
		'summary': 'Dodano archiwalne pierwsze strony organów prasowych BWRH z 1926 roku (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': "Belarusian Peasants' and Workers' Union",
		'anchor': '==Radicalization and dissolution==',
		'section_title': '',
		'files': [
			(
				'Bielaruskaja Sprava Hramada newspaper No. 8 front page (15 May 1926) - Minsk Regional Museum.jpg',
				'Front page of "Biełaruskaja sprava" No. 8 (15 May 1926), newspaper of the Belarusian Peasants\' and Workers\' Union in Wilno',
			),
		],
		'summary': 'Add archival 1926 front page of Hramada newspaper Bielaruskaja Sprava (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Таварыства беларускай школы',
		'anchor': '== Выданні ТБШ ==',
		'section_title': '',
		'files': [
			(
				'Statut Towarzystwa Szkoly Bialoruskiej Belarusian School Society statute cover (Wilno, 1926) - Hudzievichy Museum.jpg',
				'Статут Таварыства беларускай школы (Вільня, 1926)',
			),
			(
				'Rodnyja Honi Belarusian journal No. 2 color cover by Jazep Horyd (Wilno, 1927) - Hudzievichy Museum.jpg',
				'Вокладка часопіса ТБШ «Родныя гоні» № 2 (мастак Язэп Горыд, Вільня, 1927)',
			),
		],
		'summary': 'Дададзены архіўныя вокладкі Статута ТБШ (1926) і часопіса «Родныя гоні» (1927)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Таварыства беларускай школы',
		'anchor': '== Выданьні ТБШ ==',
		'section_title': '',
		'files': [
			(
				'Statut Towarzystwa Szkoly Bialoruskiej Belarusian School Society statute cover (Wilno, 1926) - Hudzievichy Museum.jpg',
				'Статут Таварыства беларускай школы (Вільня, 1926)',
			),
			(
				'Rodnyja Honi Belarusian journal No. 2 color cover by Jazep Horyd (Wilno, 1927) - Hudzievichy Museum.jpg',
				'Вокладка часопіса ТБШ «Родныя гоні» № 2 (мастак Язэп Горыд, Вільня, 1927)',
			),
		],
		'summary': 'Дададзены архіўныя вокладкі Статута ТБШ (1926) і часопіса «Родныя гоні» (1927)',
	},
	{
		'lang': 'be',
		'title': 'Беларуская справа',
		'anchor': '== Крыніцы ==',
		'section_title': '',
		'files': [
			(
				'Bielaruskaja Sprava Hramada newspaper No. 8 front page (15 May 1926) - Minsk Regional Museum.jpg',
				'Першая старонка газеты «Беларуская справа» № 8 ад 15 мая 1926 года (Мінскі абласны краязнаўчы музей)',
			),
		],
		'summary': 'Дададзена архіўная першая старонка газеты «Беларуская справа» № 8 (1926, dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Беларуская справа',
		'anchor': '== Крыніцы ==',
		'section_title': '',
		'files': [
			(
				'Bielaruskaja Sprava Hramada newspaper No. 8 front page (15 May 1926) - Minsk Regional Museum.jpg',
				'Першая старонка газэты «Беларуская справа» № 8 ад 15 траўня 1926 году',
			),
		],
		'summary': 'Дададзена архіўная першая старонка газэты «Беларуская справа» № 8 (1926, dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Сялянская ніва',
		'anchor': '== Літаратура ==',
		'section_title': '',
		'files': [
			(
				'Sialianskaja Niva Belarusian Peasant Union newspaper masthead (21 September 1927) - Biaroza Museum.jpg',
				'Загаловачная частка газеты «Сялянская ніва» № 94 (145) ад 21 верасня 1927 года',
			),
		],
		'summary': 'Дададзены архіўны нумар газеты «Сялянская ніва» за 21 верасня 1927 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Сялянская Ніва',
		'anchor': '== Літаратура ==',
		'section_title': '',
		'files': [
			(
				'Sialianskaja Niva Belarusian Peasant Union newspaper masthead (21 September 1927) - Biaroza Museum.jpg',
				'Загаловачная частка газэты «Сялянская ніва» № 94 (145) ад 21 верасьня 1927 году',
			),
		],
		'summary': 'Дададзены архіўны нумар газэты «Сялянская ніва» за 1927 год (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Родныя гоні',
		'anchor': '== Тэматыка ==',
		'section_title': '',
		'files': [
			(
				'Rodnyja Honi Belarusian journal No. 2 color cover by Jazep Horyd (Wilno, 1927) - Hudzievichy Museum.jpg',
				'Каляровая вокладка часопіса «Родныя гоні» № 2 (мастак Язэп Горыд, Вільня, 1927)',
			),
		],
		'summary': 'Дададзена каляровая вокладка часопіса «Родныя гоні» № 2 працы Язэпа Горыда (1927, dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Язэп Міхайлавіч Горыд',
		'anchor': '== Працы ==',
		'section_title': '',
		'files': [
			(
				'Rodnyja Honi Belarusian journal No. 2 color cover by Jazep Horyd (Wilno, 1927) - Hudzievichy Museum.jpg',
				'Вокладка часопіса «Родныя гоні» № 2 (Вільня, 1927)',
			),
			(
				'Maksim Bahdanovich - Vianok second edition cover designed by Jazep Horyd (Wilno, 1927) - Maksim Bahdanovich Museum.jpg',
				'Вокладка другога выдання «Вянка» Максіма Багдановіча (Вільня, 1927)',
			),
		],
		'summary': 'Дададзены кніжна-часопісныя вокладкі Язэпа Горыда 1927 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Язэп Горыд',
		'anchor': '== Працы ==',
		'section_title': '',
		'files': [
			(
				'Rodnyja Honi Belarusian journal No. 2 color cover by Jazep Horyd (Wilno, 1927) - Hudzievichy Museum.jpg',
				'Вокладка часопіса «Родныя гоні» № 2 (Вільня, 1927)',
			),
			(
				'Maksim Bahdanovich - Vianok second edition cover designed by Jazep Horyd (Wilno, 1927) - Maksim Bahdanovich Museum.jpg',
				'Вокладка другога выданьня «Вянка» Максіма Багдановіча (Вільня, 1927)',
			),
		],
		'summary': 'Дададзены кніжна-часопісныя вокладкі Язэпа Горыда 1927 году (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Маланка (часопіс)',
		'anchor': '== Літаратура ==',
		'section_title': '',
		'files': [
			(
				'Malanka West Belarusian satirical magazine cover (Wilno, 1928) - Minsk Regional Museum.jpg',
				'Вокладка часопіса гумару і сатыры «Маланка» (Вільня, 1928)',
			),
		],
		'summary': 'Дададзена архіўная вокладка часопіса «Маланка» за 1928 год (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Маланка (часопіс)',
		'anchor': '== Крыніцы ==',
		'section_title': '',
		'files': [
			(
				'Malanka West Belarusian satirical magazine cover (Wilno, 1928) - Minsk Regional Museum.jpg',
				'Вокладка часопіса гумару і сатыры «Маланка» (Вільня, 1928)',
			),
		],
		'summary': 'Дададзена архіўная вокладка часопіса «Маланка» за 1928 год (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Беларуская крыніца',
		'anchor': '== Гісторыя выдання ==',
		'section_title': '',
		'files': [
			(
				'Bielaruskaja Krynica newspaper No. 7 with Konfiskata censorship notice (17 February 1930) - Minsk Regional Museum.jpg',
				'Нумар газеты «Biełaruskaja krynica» № 7 ад 17 лютага 1930 года з пазнакай цэнзурнай канфіскацыі',
			),
		],
		'summary': 'Дададзены архіўны нумар «Biełaruskaja krynica» са слядамі цэнзурнай канфіскацыі (1930, dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Крыніца (газэта)',
		'anchor': '== Крыніцы ==',
		'section_title': '',
		'files': [
			(
				'Bielaruskaja Krynica newspaper No. 7 with Konfiskata censorship notice (17 February 1930) - Minsk Regional Museum.jpg',
				'Нумар газэты «Biełaruskaja krynica» № 7 ад 17 лютага 1930 году з пазнакай цэнзурнай канфіскацыі',
			),
		],
		'summary': 'Дададзены архіўны нумар «Biełaruskaja krynica» за 1930 год (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Змаганне (газета)',
		'anchor': '== Літаратура ==',
		'section_title': '',
		'files': [
			(
				'Zmahannie West Belarusian newspaper No. 5(26) front page (13 January 1924) - Minsk Regional Museum.jpg',
				'Першая старонка газеты «Змаганьне» № 5 (26) ад 13 студзеня 1924 года (Вільня)',
			),
		],
		'summary': 'Дададзена архіўная першая старонка газеты «Змаганьне» № 5 (26) за 1924 год (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Студэнцкая думка (1924)',
		'anchor': '== Літаратура ==',
		'section_title': '',
		'files': [
			(
				'Studenckaja Dumka Belarusian Student Union journal No. 1(7) spread (Wilno, 1926) - Minsk Regional Museum.jpg',
				'Разварот часопіса «Студэнцкая думка» № 1 (7) за 1926 год (Вільня)',
			),
		],
		'summary': 'Дададзены архіўны разварот часопіса «Студэнцкая думка» за 1926 год (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Nasha Niva',
		'anchor': '==History==',
		'section_title': '',
		'files': [
			(
				'Nasza Niwa Belarusian Lacinka newspaper No. 2 front page (17 November 1906) - Yakub Kolas Museum.jpg',
				'Front page of "Nasza Niwa" No. 2 (17 November 1906, Lacinka edition), collection of the Yakub Kolas Museum',
			),
		],
		'summary': 'Add archival 17 November 1906 Lacinka front page of Nasza Niwa No. 2 (dkmf.by)',
	},
	# --- Literary, Governorate, Academy & Museum Articles (be, be-tarask) ---
	{
		'lang': 'be',
		'title': 'Янка Лучына',
		'anchor': '== Спадчына ==',
		'section_title': '',
		'files': [
			(
				'Janka Lucyna portrait and poem Rodnaj staroncy postcard (1921-1930) - Maksim Bahdanovich Museum.jpg',
				'Міжваенная паштоўка з партрэтам Янкі Лучыны і вершам «Роднай старонцы» (1920-я гг.)',
			),
		],
		'summary': 'Дададзена архіўная міжваенная паштоўка з партрэтам Янкі Лучыны і вершам «Роднай старонцы» (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Янка Лучына',
		'anchor': '== Ушанаваньне памяці ==',
		'section_title': '',
		'files': [
			(
				'Janka Lucyna portrait and poem Rodnaj staroncy postcard (1921-1930) - Maksim Bahdanovich Museum.jpg',
				'Міжваенная паштоўка з партрэтам Янкі Лучыны і вершам «Роднай старонцы» (1920-я гг.)',
			),
		],
		'summary': 'Дададзена архіўная міжваенная паштоўка з партрэтам Янкі Лучыны (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Магілёўская губерня',
		'anchor': '== Гісторыя ==',
		'section_title': '',
		'files': [
			(
				'Map of Mogilev Governorate with coat of arms and uyezd statistics postcard (1901) - Orsha Museum.jpg',
				'Картаграфічная паштоўка «Магілёўская губерня» з гербам і статыстыкай паветаў (1901)',
			),
		],
		'summary': 'Дададзена каляровая картаграфічная паштоўка Магілёўскай губерні 1901 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Магілёўская губэрня',
		'anchor': '== Гісторыя ==',
		'section_title': '',
		'files': [
			(
				'Map of Mogilev Governorate with coat of arms and uyezd statistics postcard (1901) - Orsha Museum.jpg',
				'Картаграфічная паштоўка «Магілёўская губэрня» з гербам і статыстыкай паветаў (1901)',
			),
		],
		'summary': 'Дададзена каляровая картаграфічная паштоўка Магілёўскай губэрні 1901 году (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Беларуская дзяржаўная сельскагаспадарчая акадэмія',
		'anchor': '== Гісторыя ==',
		'section_title': '',
		'files': [
			(
				'Belarusian State Agriculture Academy student gradebook Zalikovaja knizhka (Horki, 1920-1929) - Horki Museum.jpg',
				'Беларускамоўная «Заліковая кніжка» студэнта Беларускай дзяржаўнай акадэміі сельскай гаспадаркі (1920-я гг., Горацкі музей)',
			),
		],
		'summary': 'Дададзена архіўная беларускамоўная заліковая кніжка БДСГА 1920-х гг. (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Беларуская дзяржаўная сельскагаспадарчая акадэмія',
		'anchor': '== Студэнты і выкладчыкі ==',
		'section_title': '',
		'files': [
			(
				'Belarusian State Agriculture Academy student gradebook Zalikovaja knizhka (Horki, 1920-1929) - Horki Museum.jpg',
				'Беларускамоўная «Заліковая кніжка» студэнта Беларускай дзяржаўнай акадэміі сельскай гаспадаркі (1920-я гг.)',
			),
		],
		'summary': 'Дададзена архіўная заліковая кніжка БДСГА 1920-х гг. (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Баранавіцкі краязнаўчы музей',
		'anchor': '== Кіраўніцтва ==',
		'section_title': '== З архіўных фондаў музея ==',
		'files': [
			(
				'Baranavichy - Polesia Railway Station main building postcard (1910-1917) - Baranavichy Museum.jpg',
				'Баранавічы. Палескі вакзал (паштоўка, 1910—1917)',
			),
			(
				'Baranavichy - Ruins of the former Russian Imperial Stavka Headquarters WWI postcard (1916) - Baranavichy Museum.jpg',
				'Рэшткі былой расійскай Стаўкі ў Баранавічах (1916)',
			),
			(
				'Baranavichy - Prezydent Gabriel Narutowicz Street postcard (1921-1929) - Baranavichy Museum.jpg',
				'Баранавічы. Вуліца прэзідэнта Г. Нарутовіча (1920-я гг.)',
			),
			(
				'Official land plot plan of Rozvadovo estate sold by Count Ivan Rozvadovsky (Baranavichy, 21 March 1906) - Baranavichy Museum.jpg',
				'План зямельнага ўчастка ў мястэчку Развадова (1906)',
			),
		],
		'summary': 'Дададзена галерэя архіўных паштовак і дакументаў з фондаў Баранавіцкага краязнаўчага музея (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Вілейскі краязнаўчы музей',
		'anchor': '== Навуковая, выставачная і асветніцкая дзейнасць ==',
		'section_title': '== Архіўныя паштоўкі Вілейкі са збораў ==',
		'files': [
			(
				'Vileyka - Church of the Exaltation of the Holy Cross postcard (1918) - Vileyka Museum.jpg',
				'Вілейка. Касцёл Узвіжання Святога Крыжа (1918)',
			),
			(
				'Vileyka - Church of Saint Mary of Egypt postcard (1918) - Vileyka Museum.jpg',
				'Вілейка. Марыінская царква (1918)',
			),
			(
				'Vileyka - Railway Station and water tower postcard (9 September 1918) - Vileyka Museum.jpg',
				'Чыгуначная станцыя Вілейка (9 верасня 1918)',
			),
		],
		'summary': 'Дададзена галерэя гістарычных паштовак Вілейкі 1918 года са збораў музея (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Глыбоцкі гісторыка-этнаграфічны музей',
		'anchor': '== Спасылкі ==',
		'section_title': '',
		'files': [
			(
				'Hlybokaye - Church Square reflected in lake hand-colored postcard (1908-1915) - Hlybokaye Museum.jpg',
				'Расфарбаваная паштоўка «Царкоўная плошча. Мястэчка Глыбокае» (1908—1915, зборы музея)',
			),
		],
		'summary': 'Дададзена гістарычная паштоўка Глыбокага 1908—1915 гг. са збораў музея (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Лідскі гісторыка-мастацкі музей',
		'anchor': '== Крыніцы ==',
		'section_title': '== З архіўных фондаў ==',
		'files': [
			(
				'Lida Castle ruins Schloss Koenig Gedimin hand-colored WWI postcard (1915-1917) - Lida Museum.jpg',
				'Ліда. Руіны замка князя Гедыміна (паштоўка, 1915—1917)',
			),
			(
				'Ober Ost German-Belarusian Lacinka passport cover Pass Paspart (Lida, 23 June 1916) - Lida Museum.jpg',
				'Нямецка-беларускі пашпарт Обер-Оста «Paß / Pašpart» (Ліда, 1916)',
			),
			(
				'Official clerical inventory of Archangel Michael Cathedral in Lida Vedomost o tserkvi (1909) - Lida Museum.jpg',
				'Кліравая ведамасць Міхайла-Архангельскага сабора ў Лідзе (1909)',
			),
		],
		'summary': 'Дададзена галерэя архіўных экспанатаў Лідскага гісторыка-мастацкага музея (dkmf.by)',
	},
	# --- Polotsk Landmarks (be, be-tarask) ---
	{
		'lang': 'be',
		'title': 'Полацкі езуіцкі калегіум',
		'anchor': '== Архітэктура ==',
		'section_title': '',
		'files': [
			(
				'Polotsk - Ruins of the Jesuit College postcard (1916) - Polotsk Museum-Reserve.jpg',
				'Полацкі езуіцкі калегіум на гістарычнай паштоўцы 1916 года',
			),
			(
				'Polotsk - View of Saint Nicholas Cathedral and Jesuit College across the Dvina postcard (1916) - Polotsk Museum-Reserve.jpg',
				'Від на Мікалаеўскі сабор і Полацкі езуіцкі калегіум з-за Дзвіны (1916)',
			),
		],
		'summary': 'Дададзены гістарычныя паштоўкі Полацкага езуіцкага калегіума 1916 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Полацкі езуіцкі калегіюм',
		'anchor': '== Гісторыя ==',
		'section_title': '',
		'files': [
			(
				'Polotsk - Ruins of the Jesuit College postcard (1916) - Polotsk Museum-Reserve.jpg',
				'Полацкі езуіцкі калегіюм на гістарычнай паштоўцы 1916 году',
			),
			(
				'Polotsk - View of Saint Nicholas Cathedral and Jesuit College across the Dvina postcard (1916) - Polotsk Museum-Reserve.jpg',
				'Від на Мікалаеўскі сабор і езуіцкі калегіюм з-за Дзьвіны (1916)',
			),
		],
		'summary': 'Дададзены гістарычныя паштоўкі Полацкага езуіцкага калегіюму 1916 году (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Спаса-Ефрасіннеўскі манастыр',
		'anchor': '== Архітэктура ==',
		'section_title': '',
		'files': [
			(
				'Polotsk - Saviour-Euphrosyne Convent hand-colored postcard (1914) - Polotsk Museum-Reserve.jpg',
				'Спаса-Ефрасіннеўскі манастыр на расфарбаванай паштоўцы 1914 года',
			),
			(
				'Polotsk - Holy Gates of Saviour-Euphrosyne Convent postcard No. 10 (1916) - Polotsk Museum-Reserve.jpg',
				'Святая брама Спаса-Ефрасіннеўскага манастыра (паштоўка, 1916)',
			),
		],
		'summary': 'Дададзены гістарычныя паштоўкі Спаса-Ефрасіннеўскага манастыра 1914—1916 гг. (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Полацкі Спаса-Эўфрасіньнеўскі манастыр',
		'anchor': '== Галерэя ==',
		'section_title': '',
		'files': [
			(
				'Polotsk - Saviour-Euphrosyne Convent hand-colored postcard (1914) - Polotsk Museum-Reserve.jpg',
				'Спаса-Эўфрасіньнеўскі манастыр на расфарбаванай паштоўцы 1914 году',
			),
			(
				'Polotsk - Holy Gates of Saviour-Euphrosyne Convent postcard No. 10 (1916) - Polotsk Museum-Reserve.jpg',
				'Сьвятая брама Спаса-Эўфрасіньнеўскага манастыра (паштоўка, 1916)',
			),
		],
		'summary': 'Дададзены гістарычныя паштоўкі Спаса-Эўфрасіньнеўскага манастыра 1914—1916 гг. (dkmf.by)',
	},
	# --- Pyotr Nesterov, Sarikamish, Jan Bulhak (en, uk, de, pl, lt) ---
	{
		'lang': 'en',
		'title': 'Pyotr Nesterov',
		'anchor': '==Legacy==',
		'section_title': '',
		'files': [
			(
				'Heroic Feat of Staff Captain Pyotr Nesterov aerial ramming WWI Russian poster (1914-1917) - Hrodna Museum.jpg',
				'World War I Russian color lubok poster commemorating Pyotr Nesterov\'s aerial ramming (Moscow, 1914–1917; Hrodna Museum)',
			),
		],
		'summary': 'Add archival WWI Russian poster depicting Pyotr Nesterov aerial ramming (Hrodna Museum / dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Нестеров Петро Миколайович',
		'anchor': '== Додаткові факти ==',
		'section_title': '',
		'files': [
			(
				'Heroic Feat of Staff Captain Pyotr Nesterov aerial ramming WWI Russian poster (1914-1917) - Hrodna Museum.jpg',
				'Плакат часів Першої світової війни, присвячений повітряному тарану Петра Нестерова (1914—1917)',
			),
		],
		'summary': 'Додано архівний плакат Першої світової війни про повітряний таран Петра Нестерова (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Pjotr Nikolajewitsch Nesterow',
		'anchor': '== Ehrungen ==',
		'section_title': '',
		'files': [
			(
				'Heroic Feat of Staff Captain Pyotr Nesterov aerial ramming WWI Russian poster (1914-1917) - Hrodna Museum.jpg',
				'Russisches Plakat aus dem Ersten Weltkrieg zum Luftkampf und Rammstoß von Pjotr Nesterow (1914–1917)',
			),
		],
		'summary': 'Historisches Plakat aus dem Ersten Weltkrieg zu Nesterows Rammstoß (Museum Hrodna / dkmf.by) ergänzt',
	},
	{
		'lang': 'en',
		'title': 'Battle of Sarikamish',
		'anchor': '==Cultural references==',
		'section_title': '',
		'files': [
			(
				'War of Russia with Turkey Victory at Sarikamish WWI Russian poster (1915) - Hrodna Museum.jpg',
				'1915 Russian World War I lubok poster celebrating the victory at Sarikamish (Moscow, 1915; Hrodna Historical Museum)',
			),
		],
		'summary': 'Add archival 1915 Russian WWI lubok poster depicting the Battle of Sarikamish (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Jan Bułhak',
		'anchor': '== Wybrane fotografie ==',
		'section_title': '',
		'files': [
			(
				'Jan Bulhak - Vilnius Church of Saint Catherine side chapel postcard (1911-1920) - Maksim Bahdanovich Museum.jpg',
				'Jan Bułhak, „Wilno. Fragment kościoła św. Katarzyny (II)” (pocztówka, 1911–1920)',
			),
		],
		'summary': 'Dodano archiwalną pocztówkę fotograficzną Jana Bułhaka z Wilna (1911–1920, dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Jan Bułhak',
		'anchor': '== Vilniaus kraštas nuotraukose ==',
		'section_title': '',
		'files': [
			(
				'Jan Bulhak - Vilnius Church of Saint Catherine side chapel postcard (1911-1920) - Maksim Bahdanovich Museum.jpg',
				'Jano Bułhako atvirukas: Vilniaus Šv. Kotrynos bažnyčios šoninė koplyčia (1911–1920)',
			),
		],
		'summary': 'Pridėtas archyvinis Jano Bułhako Vilniaus Šv. Kotrynos bažnyčios atvirukas (1911–1920, dkmf.by)',
	},
]


def _format_block(lang: str, files: list[tuple[str, str]]) -> str:
	'''Format a single thumbnail or compact packed gallery block.'''
	prefix = {
		'be': 'Файл',
		'be-tarask': 'Файл',
		'ru': 'Файл',
		'uk': 'Файл',
		'pl': 'Plik',
		'en': 'File',
		'de': 'Datei',
		'lt': 'Vaizdas',
	}[lang]
	if len(files) == 1:
		fname, cap = files[0]
		return f'[[{prefix}:{fname}|thumb|{cap}]]\n'
	lines = ['<gallery mode="packed" heights="180">']
	for fname, cap in files:
		lines.append(f'{fname}|{cap}')
	lines.append('</gallery>\n')
	return '\n'.join(lines)


def main() -> None:
	'''Verify anchors (with --dry-run) or embed images into 43 multilingual Wikipedia articles.'''
	dry_run = '--dry-run' in sys.argv
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	sites: dict[str, Any] = {}
	receipts_path = Path('wikipedia_wave4_receipts.json')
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

		first_fn = spec['files'][0][0]
		if first_fn in text or first_fn.replace(' ', '_') in text:
			print(f'[{idx}/{len(EDITS)}] ALREADY PRESENT: {lang}:{title}', flush=True)
			if not dry_run:
				receipts.append({'lang': lang, 'title': title, 'status': 'already_present', 'files': [f[0] for f in spec['files']]})
				receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			ok += 1
			continue

		anchor = spec['anchor']
		if anchor not in text:
			raise RuntimeError(f'Anchor not found on {lang}:{title}: {anchor}')

		block = _format_block(lang, spec['files'])
		if spec['section_title']:
			insertion = f'{spec["section_title"]}\n{block}\n'
			new_text = text.replace(anchor, f'{insertion}{anchor}', 1)
		else:
			if anchor in ('== Крыніцы ==', '== Літаратура ==', '== Спасылкі ==', '== Przypisy =='):
				new_text = text.replace(anchor, f'{block}\n{anchor}', 1)
			else:
				new_text = text.replace(anchor, f'{anchor}\n{block}', 1)

		if dry_run:
			print(f'[{idx}/{len(EDITS)}] DRY-RUN OK: {lang}:{title} ({len(spec["files"])} files)', flush=True)
		else:
			page.text = new_text
			page.save(summary=spec['summary'])
			receipts.append({'lang': lang, 'title': title, 'status': 'updated', 'files': [f[0] for f in spec['files']]})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			print(f'[{idx}/{len(EDITS)}] UPDATED: {lang}:{title}', flush=True)
			time.sleep(0.5)
		ok += 1

	print(f'WIKIPEDIA WAVE 4 {"DRY-RUN" if dry_run else "LIVE"} COMPLETE: {ok}/{len(EDITS)}', flush=True)


if __name__ == '__main__':
	main()
