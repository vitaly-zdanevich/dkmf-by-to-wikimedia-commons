'''Embed Batch 35 & Batch 38 Belarusian literary classics, periodicals (Kryvic, Sacha, Rodnyja honi), and authors across 6 Wikipedia languages.

Covers 36 articles across `be` (12), `be-tarask` (10), `ru` (7), `pl` (4),
`en` (2), and `uk` (1). Includes `--dry-run` anchor verification and idempotency
via `wikipedia_wave7_receipts.json`.
'''

import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR


EDITS: list[dict[str, Any]] = [
	# --- 1. Kryvic (1923, 1924) ---
	{
		'lang': 'be',
		'title': 'Крывіч (часопіс)',
		'anchor': '== Гісторыя ==',
		'section_title': '',
		'files': [
			(
				'Vaclau Lastouski - Kryvic Belarusian cultural monthly No. 4 cover (Kaunas, 1923) - Minsk Regional Museum.jpg',
				'Вокладка часопіса «Крывіч» № 4 (Коўна, 1923)',
			),
			(
				'Vaclau Lastouski - Kryvic Belarusian cultural monthly No. 2(8) cover (Kaunas, 1924) - Minsk Regional Museum.jpg',
				'Вокладка часопіса «Крывіч» № 2 (8) (Коўна, 1924)',
			),
		],
		'summary': 'Дададзены вокладкі часопіса «Крывіч» 1923 і 1924 гадоў (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Крывіч (часопіс)',
		'anchor': '== Крыніцы ==',
		'section_title': '',
		'files': [
			(
				'Vaclau Lastouski - Kryvic Belarusian cultural monthly No. 4 cover (Kaunas, 1923) - Minsk Regional Museum.jpg',
				'Вокладка часопіса «Крывіч» № 4 (Коўна, 1923)',
			),
			(
				'Vaclau Lastouski - Kryvic Belarusian cultural monthly No. 2(8) cover (Kaunas, 1924) - Minsk Regional Museum.jpg',
				'Вокладка часопіса «Крывіч» № 2 (8) (Коўна, 1924)',
			),
		],
		'summary': 'Дададзены вокладкі часопіса «Крывіч» 1923 і 1924 гадоў (dkmf.by)',
	},
	# --- 2. Sacha (1913, 1929) & Aliaksandr Ulasau ---
	{
		'lang': 'be',
		'title': 'Саха (часопіс)',
		'anchor': '== Гісторыя ==',
		'section_title': '',
		'files': [
			(
				'Sacha Belarusian agricultural journal spread edited by Aliaksandr Ulasau (February 1913) - Maksim Bahdanovich Museum.jpg',
				'Разгортка лютаўскага нумара часопіса «Саха» 1913 года (рэдактар Аляксандр Уласаў)',
			),
			(
				'Sacha West Belarusian agricultural monthly illustrated cover (Wilno, 1929) - Minsk Regional Museum.jpg',
				'Вокладка віленскага часопіса «Саха» (1929)',
			),
		],
		'summary': 'Дададзены выданні часопіса «Саха» 1913 і 1929 гадоў (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Аляксандр Мікітавіч Уласаў',
		'anchor': '== Асветніцкая дзейнасць, публіцыстыка ==',
		'section_title': '',
		'files': [
			(
				'Sacha Belarusian agricultural journal spread edited by Aliaksandr Ulasau (February 1913) - Maksim Bahdanovich Museum.jpg',
				'Беларускі сельскагаспадарчы часопіс «Саха» (люты 1913), які выдаваў Аляксандр Уласаў',
			),
		],
		'summary': 'Дададзена разгортка часопіса «Саха» 1913 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Аляксандар Уласаў',
		'anchor': '== Жыцьцяпіс ==',
		'section_title': '',
		'files': [
			(
				'Sacha Belarusian agricultural journal spread edited by Aliaksandr Ulasau (February 1913) - Maksim Bahdanovich Museum.jpg',
				'Разгортка часопіса «Саха» (люты 1913), выдаўцом якога быў Аляксандар Уласаў',
			),
		],
		'summary': 'Дададзена разгортка часопіса «Саха» 1913 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Власов, Александр Никитович',
		'anchor': '== Биография ==',
		'section_title': '',
		'files': [
			(
				'Sacha Belarusian agricultural journal spread edited by Aliaksandr Ulasau (February 1913) - Maksim Bahdanovich Museum.jpg',
				'Разворот белорусского журнала «Саха» (февраль 1913), издаваемого А. Власовым',
			),
		],
		'summary': 'Добавлен разворот журнала «Саха» 1913 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Aleksander Własow',
		'anchor': '== Życiorys ==',
		'section_title': '',
		'files': [
			(
				'Sacha Belarusian agricultural journal spread edited by Aliaksandr Ulasau (February 1913) - Maksim Bahdanovich Museum.jpg',
				'Rozkładówka białoruskiego czasopisma rolniczego „Sacha” z lutego 1913 r. wydawanego przez Aleksandra Własowa',
			),
		],
		'summary': 'Dodano skan czasopisma „Sacha” z 1913 r. (dkmf.by)',
	},
	# --- 3. Rodnyja honi (1927) ---
	{
		'lang': 'be',
		'title': 'Родныя гоні',
		'anchor': '== Тэматыка ==',
		'section_title': '',
		'files': [
			(
				'Rodnyja honi West Belarusian literary and cultural monthly Book 1 cover (Wilno, 1927) - Hudzievichy Museum.jpg',
				'Вокладка першай кнігі заходнебеларускага часопіса «Родныя гоні» (Вільня, 1927)',
			),
		],
		'summary': 'Дададзена вокладка першай кнігі часопіса «Родныя гоні» 1927 года (dkmf.by)',
	},
	# --- 4. Uladzimir Zylka (1924 Na rostani) ---
	{
		'lang': 'be',
		'title': 'Уладзімір Адамавіч Жылка',
		'anchor': '== Творчасць ==',
		'section_title': '',
		'files': [
			(
				'Uladzimir Zylka - Na rostani poetry spread Backauscyna (Wilno, 1924) - Maksim Bahdanovich Museum.jpg',
				'Разгортка зборніка Уладзіміра Жылкі «На ростані» (1924) з вершам «Бацькаўшчына»',
			),
		],
		'summary': 'Дададзена разгортка зборніка Уладзіміра Жылкі «На ростані» 1924 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Уладзімер Жылка',
		'anchor': '== Творчасьць ==',
		'section_title': '',
		'files': [
			(
				'Uladzimir Zylka - Na rostani poetry spread Backauscyna (Wilno, 1924) - Maksim Bahdanovich Museum.jpg',
				'Разгортка зборніка Уладзімера Жылкі «На ростані» (1924) зь вершам «Бацькаўшчына»',
			),
		],
		'summary': 'Дададзена разгортка зборніка Уладзімера Жылкі «На ростані» 1924 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Жилка, Владимир Адамович',
		'anchor': '== Творчество ==',
		'section_title': '',
		'files': [
			(
				'Uladzimir Zylka - Na rostani poetry spread Backauscyna (Wilno, 1924) - Maksim Bahdanovich Museum.jpg',
				'Разворот сборника Владимира Жилки «На ростані» (1924, Музей Максима Богдановича)',
			),
		],
		'summary': 'Добавлен разворот сборника В. Жилки «На ростані» 1924 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Uładzimir Żyłka',
		'anchor': '== Przypisy ==',
		'section_title': '',
		'files': [
			(
				'Uladzimir Zylka - Na rostani poetry spread Backauscyna (Wilno, 1924) - Maksim Bahdanovich Museum.jpg',
				'Rozkładówka tomiku wierszy Uładzimira Żyłki „Na rostani” (1924)',
			),
		],
		'summary': 'Dodano skan tomiku Uładzimira Żyłki z 1924 r. (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Uładzimir Žyłka',
		'anchor': '== Biography ==',
		'section_title': '',
		'files': [
			(
				'Uladzimir Zylka - Na rostani poetry spread Backauscyna (Wilno, 1924) - Maksim Bahdanovich Museum.jpg',
				'Open spread of Uładzimir Žyłka\'s 1924 poetry collection "Na rostani" showing the poem "Baćkaŭščyna"',
			),
		],
		'summary': 'Add 1924 poetry spread from Uladzimir Zylka Na rostani (dkmf.by)',
	},
	# --- 5. Leapold Rodzievic (1922 Bielarus) ---
	{
		'lang': 'be',
		'title': 'Леапольд Іванавіч Родзевіч',
		'anchor': '== Творчасць ==',
		'section_title': '',
		'files': [
			(
				'Leapold Rodzievic - Bielarus poetry spread Rospac (Wilno, 1922) - Maksim Bahdanovich Museum.jpg',
				'Разгортка паэтычнага зборніка Леапольда Родзевіча «Беларусь» (1922)',
			),
		],
		'summary': 'Дададзена разгортка зборніка Леапольда Родзевіча «Беларусь» 1922 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Леапольд Родзевіч',
		'anchor': '== Творчасьць ==',
		'section_title': '',
		'files': [
			(
				'Leapold Rodzievic - Bielarus poetry spread Rospac (Wilno, 1922) - Maksim Bahdanovich Museum.jpg',
				'Разгортка зборніка вершаў Леапольда Родзевіча «Беларусь» (1922)',
			),
		],
		'summary': 'Дададзена разгортка зборніка Леапольда Родзевіча «Беларусь» 1922 году (dkmf.by)',
	},
	# --- 6. Makar Kraucou (1928 Slapy muzyka translation) ---
	{
		'lang': 'be',
		'title': 'Макар Краўцоў',
		'anchor': '== Творчасць ==',
		'section_title': '',
		'files': [
			(
				'Vladimir Korolenko translated by Makar Kraucou - Slapy muzyka cover (Wilno, B. Kleckin, 1928) - Hudzievichy Museum.jpg',
				'Вокладка выдання «Сьляпы музыка» У. Караленкі ў перакладзе Макара Краўцова (Вільня, 1928)',
			),
		],
		'summary': 'Дададзена вокладка перакладу Макара Краўцова 1928 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Макар Краўцоў',
		'anchor': '=== У міжваеннай Польшчы ===',
		'section_title': '',
		'files': [
			(
				'Vladimir Korolenko translated by Makar Kraucou - Slapy muzyka cover (Wilno, B. Kleckin, 1928) - Hudzievichy Museum.jpg',
				'Вокладка кнігі «Сьляпы музыка» У. Караленкі ў беларускім перакладзе Макара Краўцова (Вільня, 1928)',
			),
		],
		'summary': 'Дададзена вокладка перакладу Макара Краўцова 1928 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Кравцов, Макар',
		'anchor': '=== В межвоенной Польше ===',
		'section_title': '',
		'files': [
			(
				'Vladimir Korolenko translated by Makar Kraucou - Slapy muzyka cover (Wilno, B. Kleckin, 1928) - Hudzievichy Museum.jpg',
				'Обложка белорусского перевода повести В. Г. Короленко «Слепой музыкант», выполненного Макаром Кравцовым (Вильно, 1928)',
			),
		],
		'summary': 'Добавлена обложка перевода Макара Кравцова 1928 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Makar Kraucou',
		'anchor': '=== Przekłady na język białoruski ===',
		'section_title': '',
		'files': [
			(
				'Vladimir Korolenko translated by Makar Kraucou - Slapy muzyka cover (Wilno, B. Kleckin, 1928) - Hudzievichy Museum.jpg',
				'Okładka przekładu „Ślepego muzyka” W. Korolenki na język białoruski autorstwa Makara Kraucowa (Wilno, 1928)',
			),
		],
		'summary': 'Dodano okładkę białoruskiego przekładu Makara Kraucowa z 1928 r. (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Makar Kraŭcoŭ',
		'anchor': '== Life in exile ==',
		'section_title': '',
		'files': [
			(
				'Vladimir Korolenko translated by Makar Kraucou - Slapy muzyka cover (Wilno, B. Kleckin, 1928) - Hudzievichy Museum.jpg',
				'Cover of Makar Kraŭcoŭ\'s 1928 Belarusian translation of Vladimir Korolenko\'s "The Blind Musician" (Vilna, B. Kleckin)',
			),
		],
		'summary': 'Add 1928 Vilna book translation cover by Makar Kraucou (dkmf.by)',
	},
	# --- 7. Albert Paulovic (1927 & 1929 Snapok) ---
	{
		'lang': 'be',
		'title': 'Альберт Францавіч Паўловіч',
		'anchor': '== Творчасць ==',
		'section_title': '',
		'files': [
			(
				'Albert Paulovich - Snapok 3rd edition cover (Wilno, 1929) - Maksim Bahdanovich Museum.jpg',
				'Вокладка трэцяга выдання зборніка Альберта Паўловіча «Снапок» (Вільня, 1929)',
			),
			(
				'Albert Paulovic - Snapok poetry spread Tryvoha (Wilno, 1927) - Maksim Bahdanovich Museum.jpg',
				'Разгортка зборніка Альберта Паўловіча «Снапок» (1927)',
			),
		],
		'summary': 'Дададзены выданні зборніка Альберта Паўловіча «Снапок» 1927 і 1929 гадоў (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Альбэрт Паўловіч',
		'anchor': '== Творчасьць ==',
		'section_title': '',
		'files': [
			(
				'Albert Paulovich - Snapok 3rd edition cover (Wilno, 1929) - Maksim Bahdanovich Museum.jpg',
				'Вокладка трэцяга выданьня зборніка Альбэрта Паўловіча «Снапок» (Вільня, 1929)',
			),
			(
				'Albert Paulovic - Snapok poetry spread Tryvoha (Wilno, 1927) - Maksim Bahdanovich Museum.jpg',
				'Разгортка зборніка Альбэрта Паўловіча «Снапок» (1927)',
			),
		],
		'summary': 'Дададзены выданьні зборніка Альбэрта Паўловіча «Снапок» 1927 і 1929 гадоў (dkmf.by)',
	},
	# --- 8. Yadvihin Sh., Kazimir Svajak, Haljas Leucyk, Mikhas Charot (Batch 35) ---
	{
		'lang': 'be',
		'title': 'Ядвігін Ш.',
		'anchor': '=== Сталая літаратурная дзейнасць ===',
		'section_title': '',
		'files': [
			(
				'Yadvihin Sh. - Dzied Zavala first edition cover (Wilno, Nasaj Niwy, 1910) - Maksim Bahdanovich Museum.jpg',
				'Вокладка першага выдання «Дзеда Завалы» Ядвігіна Ш. (Вільня, 1910)',
			),
			(
				'Yadvihin Sh. - Dzied Zavala 2nd edition cover (Wilno, 1927) - Minsk Regional Museum.jpg',
				'Вокладка другога выдання «Дзеда Завалы» (Вільня, 1927)',
			),
		],
		'summary': 'Дададзены вокладкі выданняў «Дзеда Завалы» 1910 і 1927 гадоў (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Ядвігін Ш.',
		'anchor': '=== Сталая літаратурная дзейнасьць ===',
		'section_title': '',
		'files': [
			(
				'Yadvihin Sh. - Dzied Zavala first edition cover (Wilno, Nasaj Niwy, 1910) - Maksim Bahdanovich Museum.jpg',
				'Вокладка першага выданьня «Дзеда Завалы» Ядвігіна Ш. (Вільня, 1910)',
			),
			(
				'Yadvihin Sh. - Dzied Zavala 2nd edition cover (Wilno, 1927) - Minsk Regional Museum.jpg',
				'Вокладка другога выданьня «Дзеда Завалы» (Вільня, 1927)',
			),
		],
		'summary': 'Дададзены вокладкі выданьняў «Дзеда Завалы» 1910 і 1927 гадоў (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Ядвигин Ш.',
		'anchor': '== Биография ==',
		'section_title': '',
		'files': [
			(
				'Yadvihin Sh. - Dzied Zavala first edition cover (Wilno, Nasaj Niwy, 1910) - Maksim Bahdanovich Museum.jpg',
				'Обложка первого издания книги Ядвигина Ш. «Дзед Завала» (Вильно, 1910)',
			),
		],
		'summary': 'Добавлена обложка издания Ядвигина Ш. 1910 года (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Казімір Сваяк',
		'anchor': '== Творчасць ==',
		'section_title': '',
		'files': [
			(
				'Kazimir Svajak - Maja lira poetry collection cover (Wilno, 1924) - Maksim Bahdanovich Museum.jpg',
				'Вокладка зборніка вершаў Казіміра Сваяка «Мая ліра» (Вільня, 1924)',
			),
		],
		'summary': 'Дададзена вокладка зборніка Казіміра Сваяка «Мая ліра» 1924 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Казімер Сваяк',
		'anchor': '== Памяць ==',
		'section_title': '',
		'files': [
			(
				'Kazimir Svajak - Maja lira poetry collection cover (Wilno, 1924) - Maksim Bahdanovich Museum.jpg',
				'Вокладка зборніка вершаў Казімера Сваяка «Мая ліра» (Вільня, 1924)',
			),
		],
		'summary': 'Дададзена вокладка зборніка Казімера Сваяка «Мая ліра» 1924 году (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Гальяш Леўчык',
		'anchor': '== Біяграфія ==',
		'section_title': '',
		'files': [
			(
				'Haljas Leucyk - Cyzyk Bielaruski title page (Wilno, 1912) - Maksim Bahdanovich Museum.jpg',
				'Тытульны аркуш зборніка Гальяша Леўчыка «Чыжык Беларускі» (Вільня, 1912)',
			),
		],
		'summary': 'Дададзены тытульны аркуш зборніка Гальяша Леўчыка 1912 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Гальяш Леўчык',
		'anchor': '== Крыніцы ==',
		'section_title': '',
		'files': [
			(
				'Haljas Leucyk - Cyzyk Bielaruski title page (Wilno, 1912) - Maksim Bahdanovich Museum.jpg',
				'Тытульны аркуш зборніка Гальяша Леўчыка «Чыжык Беларускі» (Вільня, 1912)',
			),
		],
		'summary': 'Дададзены тытульны аркуш зборніка Гальяша Леўчыка 1912 году (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Міхась Чарот',
		'anchor': '== Творчасць ==',
		'section_title': '',
		'files': [
			(
				'Mikhas Charot - Viesnachod poetry collection cover (Minsk, 1926) - Hudzievichy Museum.jpg',
				'Вокладка зборніка Міхася Чарота «Веснаход» (Мінск, 1926)',
			),
		],
		'summary': 'Дададзена вокладка зборніка Міхася Чарота «Веснаход» 1926 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Міхась Чарот',
		'anchor': '=== Арышт ===',
		'section_title': '',
		'files': [
			(
				'Mikhas Charot - Viesnachod poetry collection cover (Minsk, 1926) - Hudzievichy Museum.jpg',
				'Вокладка зборніка Міхася Чарота «Веснаход» (Менск, 1926)',
			),
		],
		'summary': 'Дададзена вокладка зборніка Міхася Чарота «Веснаход» 1926 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Михась Чарот',
		'anchor': '== Творчество ==',
		'section_title': '',
		'files': [
			(
				'Mikhas Charot - Viesnachod poetry collection cover (Minsk, 1926) - Hudzievichy Museum.jpg',
				'Обложка сборника Михася Чарота «Веснаход» (Минск, 1926)',
			),
		],
		'summary': 'Добавлена обложка сборника Михася Чарота «Веснаход» 1926 года (dkmf.by)',
	},
	# --- 9. Nikolai Glubokovsky, Waclaw Sobieski, Ivan Naumovich (Batch 38) ---
	{
		'lang': 'ru',
		'title': 'Глубоковский, Николай Никанорович',
		'anchor': '== Библиография ==',
		'section_title': '',
		'files': [
			(
				'Nikolai Glubokovsky - Russian Theological Science in its Historical Development cover (Warsaw, 1928) - Hudzievichy Museum.jpg',
				'Обложка труда Н. Н. Глубоковского «Русская богословская наука в её историческом развитии и новейшем состоянии» (Варшава, 1928)',
			),
		],
		'summary': 'Добавлена обложка варшавского издания труда Н. Н. Глубоковского 1928 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Wacław Sobieski',
		'anchor': '== Publikacje ==',
		'section_title': '',
		'files': [
			(
				'Waclaw Sobieski - Boleslaw Chrobry historical monograph cover (Krakow, 1925) - Hudzievichy Museum.jpg',
				'Okładka rozprawy Wacława Sobieskiego „Bolesław Chrobry” (Kraków, 1925)',
			),
		],
		'summary': 'Dodano okładkę pracy Wacława Sobieskiego z 1925 r. (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Наумович, Иван Григорьевич',
		'anchor': '== Сочинения ==',
		'section_title': '',
		'files': [
			(
				'Ivan Naumovich - Collected Works Vol. 2 title page (Lviv, 1927) - Maksim Bahdanovich Museum.jpg',
				'Титульный лист второго тома Собрания сочинений И. Г. Наумовича (Львов, 1927)',
			),
		],
		'summary': 'Добавлен титульный лист львовского издания сочинений И. Г. Наумовича 1927 года (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Наумович Іван Григорович',
		'anchor': '== Громадська та політична діяльність ==',
		'section_title': '',
		'files': [
			(
				'Ivan Naumovich - Collected Works Vol. 2 title page (Lviv, 1927) - Maksim Bahdanovich Museum.jpg',
				'Титульний аркуш другого тому Зібрання творів Івана Наумовича (Львів, 1927)',
			),
		],
		'summary': 'Додано титульний аркуш львівського видання творів Івана Наумовича 1927 року (dkmf.by)',
	},
]


def _format_block(lang: str, files: list[tuple[str, str]]) -> str:
	'''Format one thumb or packed gallery block with localized file namespace.'''
	prefix = {
		'be': 'Файл',
		'be-tarask': 'Файл',
		'ru': 'Файл',
		'uk': 'Файл',
		'pl': 'Plik',
		'en': 'File',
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
	'''Verify anchors (with --dry-run) or embed Batch 35 & 38 images across 6 Wikipedia languages.'''
	dry_run = '--dry-run' in sys.argv
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	sites: dict[str, Any] = {}
	receipts_path = Path('wikipedia_wave7_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists() and not dry_run:
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_keys = {(r['lang'], r['title']) for r in receipts if r.get('status') in ('updated', 'already_present')}

	before_anchors = {
		'== Крыніцы ==',
		'== Літаратура ==',
		'== Przypisy ==',
	}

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
		elif anchor in before_anchors:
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

	print(f'WIKIPEDIA WAVE 7 {"DRY-RUN" if dry_run else "LIVE"} COMPLETE: {ok}/{len(EDITS)}', flush=True)


if __name__ == '__main__':
	main()
