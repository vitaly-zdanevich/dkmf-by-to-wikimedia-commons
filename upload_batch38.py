'''Upload Batch 38: 42 visually verified pre-1931 Belarusian press (Nasha Niva, Kryvic, Sacha), Belarusian classics & 1858-1930 books.

Combines:
- 33 flat 2D 1906-1930 Belarusian and European press & book scans from
  downloads/batch35_press_books: 1906 Nasha Niva, Vaclau Lastouski's Kryvic
  (1923, 1924), Sacha (1913, 1929), 1916 Belarusian Calendar, Zycio Bielarusa
  (1926), Uladzimir Zylka Na rostani (1924), Leapold Rodzievic Bielarus (1922),
  1918 Nowy lementar Lacinka primer, 1930 Anton Luckievic Bielaruski pravapis,
  1927 Rodnyja honi, Camille Flammarion Nieba i zory (1922), Korolenko/Kraucou
  Slapy muzyka (1928), Albert Paulovic Snapok (1927), Ivan Franko (1913),
  Stefan Zeromski (1928 x2), Miguel de Unamuno Mgla (1928), August Strindberg
  (1910), Gerhart Hauptmann (1911-1912 x3), Nikolai Gogol (1921 Berlin), Horace
  (1908), Ivan Naumovich (1927), Sergey Miropolsky (1910), Dmitry Sokolov (1911),
  Waclaw Sobieski (1925), Nikolai Glubokovsky (1928), Anton Kerner (1906),
  Priroda i Lyudi (1914), and 1917 Gieografja poczatkowa
- 9 flat 2D pre-1906 early printed books from downloads/batch33_extra: 1858 Adam
  Mickiewicz Pisma, 1877 Moscow Naturalists Arachnid Fauna, 1882 & 1902 Litovskie
  Eparkhialnye Vedomosti, 1885 Albert Wilczynski, 1891 Maksymilian Heilpern,
  1898 Mlyn na pokusie (858x1258), 1903 Sacred History, and 1903 Tserkovnye
  Vedomosti (640x853)

Every item was visually verified as a flat 2D scan on contact sheets, SHA-1
deduplicated against Wikimedia Commons, and passed rights.evaluate_rights().
'''

import hashlib
import json
import os
from pathlib import Path
import sys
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
	'Уласаў А.р. Аляксандр/ рэдактар-выдавец': 1941,
	'Жылка Уладзімір': 1933,
	'Родзевіч Леапольд': 1938,
	'Паўловіч А.Ф. Альберт Францавіч': 1951,
	'Франко Іван': 1916,
	'Жэромскі Стэфан': 1925,
	'Дэ У.М. Унамуно Мігель': 1936,
	'Стрындберг Ю.А. Юхан Аўгуст': 1912,
	'Гаўптман Гергарт': 1946,
	'Гаўптман Герхарт': 1946,
	'Гогаль М.В. Мікалай Васільевіч': 1852,
	'Наумовіч І.Г.': 1891,
	'Мірапольскі С.': 1907,
	'Сакалоў Дзмітрый': 1896,
	'А. Кернер': 1898,
	'Міцкевіч Адам Бернард': 1855,
	'Вільчынскі Альберт': 1900,
	'Гэйльперн М.': 1924,
	'Грабніцкі М.': 1923,
	'Рэйнгард У.': 1912,
	'Крычагін М.': 1912,
}


ITEMS: list[dict[str, Any]] = [
	# --- 1. Pre-1931 Belarusian Periodicals, Magazines & Classics (15, batch35_press_books) ---
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'gazeta-nasha-nva-116',
		'filename': 'Nasha Niva Belarusian newspaper literary page Dumki u darozi (14 December 1906) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Nasha Niva editorial office (Vilna)',
		'date_wikitext': '1906-12-14',
		'description_en': '14 December 1906 page of the landmark Belarusian newspaper "Naša Niva" ("Наша Ніва", Vilna) featuring the literary column "Dumki ŭ darozi". Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Старонка беларускай газеты «Наша Ніва» ад 14 снежня 1906 года з рубрыкай «Думкі ў дарозе». Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Страница белорусской газеты «Наша Ніва» от 14 декабря 1906 года. Из собрания Музея Максима Богдановича.',
		'categories': ('Nasha Niva', 'Belarusian-language newspapers'),
		'anon_country': 'BY',
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'chasops-krivch-4',
		'filename': 'Vaclau Lastouski - Kryvic Belarusian cultural monthly No. 4 cover (Kaunas, 1923) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Vacłaŭ Łastoŭski (1883–1938), editor',
		'date_wikitext': '1923',
		'description_en': 'Front cover of "Kryvič" ("Крывіч", No. 4, 1923), the influential Belarusian monthly journal of literature, culture, and public life edited by Vacłaŭ Łastoŭski in Kaunas. Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Вокладка часопіса «Крывіч» № 4 (Коўна, 1923) — месячніка літаратуры, культуры і грамадскага жыцця пад рэдакцыяй Вацлава Ластоўскага. Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Обложка журнала «Крывіч» № 4 (Каунас, 1923) под редакцией Вацлава Ластовского. Из собрания Минского областного краеведческого музея.',
		'categories': ('Vaclaŭ Lastoŭski', 'Belarusian-language magazines', '1923 magazines'),
		'anon_country': 'EU',
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'chasops-krivch-17',
		'filename': 'Vaclau Lastouski - Kryvic Belarusian cultural monthly No. 2(8) cover (Kaunas, 1924) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Vacłaŭ Łastoŭski (1883–1938), editor',
		'date_wikitext': '1924',
		'description_en': 'Front cover of "Kryvič" ("Крывіч", No. 2(8), 1924), the Belarusian monthly journal of literature, culture, and public life edited by Vacłaŭ Łastoŭski in Kaunas. Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Вокладка часопіса «Крывіч» № 2 (8) за 1924 год пад рэдакцыяй Вацлава Ластоўскага. Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Обложка журнала «Крывіч» № 2 (8) за 1924 год под редакцией Вацлава Ластовского. Из собрания Минского областного краеведческого музея.',
		'categories': ('Vaclaŭ Lastoŭski', 'Belarusian-language magazines', '1924 magazines'),
		'allow_anon': True,
		'anon_country': 'EU',
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'chasops-saha-4',
		'filename': 'Sacha Belarusian agricultural journal spread edited by Aliaksandr Ulasau (February 1913) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Aliaksandr Ułasaŭ (1874–1941), editor-publisher',
		'date_wikitext': '1913-02',
		'description_en': 'Open spread of the February 1913 issue of "Sacha" ("Саха"), the pioneering Belarusian agricultural magazine edited and published by Aliaksandr Ułasaŭ (1874–1941). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Разгортка лютаўскага нумара беларускага сельскагаспадарчага часопіса «Саха» (1913, рэдактар-выдавец Аляксандр Уласаў). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Разворот февральского номера белорусского сельскохозяйственного журнала «Саха» (1913, редактор-издатель Александр Власов). Из собрания Музея Максима Богдановича.',
		'categories': ('Belarusian-language magazines',),
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'chasops-saha-2',
		'filename': 'Sacha West Belarusian agricultural monthly illustrated cover (Wilno, 1929) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Sacha editorial board (Vilna)',
		'date_wikitext': '1929',
		'description_en': 'Illustrated cover of the 1929 Vilna issue of "Sacha" ("Саха"), Belarusian agricultural monthly journal. Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Ілюстраваная вокладка віленскага беларускага часопіса «Саха» (1929). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Иллюстрированная обложка виленского белорусского журнала «Саха» (1929). Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language magazines', '1929 magazines'),
		'allow_anon': True,
		'anon_country': 'EU',
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'chasops-belarusk-kalendar-na-1916-god',
		'filename': 'Bielaruski Kalendar na 1916 hod open literary spread Staraja Bielarus (1916) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1916',
		'description_en': 'Open spread of "Biełaruski Kalendar na 1916 hod" ("Беларускі каляндар на 1916 год") featuring the poem "Staraja Biełaruś". Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Разгортка выдання «Беларускі каляндар на 1916 год» з вершам «Старая Беларусь». Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Разворот издания «Белорусский календарь на 1916 год» со стихотворением «Старая Беларусь». Из собрания Музея Максима Богдановича.',
		'categories': ('Belarusian-language books', '1916 books'),
		'anon_country': 'BY',
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'chasops-zhicce-belarusa',
		'filename': 'Zyccio Bielarusa Belarusian periodical open spread (1926) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1926',
		'description_en': 'Open spread of the 1926 Belarusian periodical "Žyćcio Biełarusa" ("Жыцьцё беларуса"). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Разгортка беларускага часопіса «Жыцьцё беларуса» (1926). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Разворот белорусского журнала «Жыцьцё беларуса» (1926). Из собрания Музея Максима Богдановича.',
		'categories': ('Belarusian-language magazines', '1926 magazines'),
		'anon_country': 'EU',
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'knga-na-rostan',
		'filename': 'Uladzimir Zylka - Na rostani poetry spread Backauscyna (Wilno, 1924) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Uładzimir Žyłka (1900–1933)',
		'date_wikitext': '1924',
		'description_en': 'Open spread of Belarusian poet Uładzimir Žyłka\'s (1900–1933) 1924 poetry collection "Na rostani" ("На ростані") showing the poem "Baćkaŭščyna" ("Belarus"). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Разгортка зборніка вершаў Уладзіміра Жылкі (1900–1933) «На ростані» (1924) з вершам «Бацькаўшчына». Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Разворот поэтического сборника Владимира Жилки (1900–1933) «На ростані» (1924). Из собрания Музея Максима Богдановича.',
		'categories': ('Uładzimir Žyłka', 'Belarusian-language books', '1924 books'),
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'knga-belarus',
		'filename': 'Leapold Rodzievic - Bielarus poetry spread Rospac (Wilno, 1922) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Leapold Rodzievič (1895–1938)',
		'date_wikitext': '1922',
		'description_en': 'Open spread of Belarusian poet and playwright Leapold Rodzievič\'s (1895–1938) 1922 poetry collection "Biełaruś" ("Беларусь"). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Разгортка паэтычнага зборніка Леапольда Родзевіча (1895–1938) «Беларусь» (1922). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Разворот сборника стихов Леопольда Родевича (1895–1938) «Беларусь» (1922). Из собрания Музея Максима Богдановича.',
		'categories': ('Belarusian-language books', '1922 books'),
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'padruchnk-nowy-lementar-dla-ielaruskich-dzietak',
		'filename': 'Nowy lementar dla bielaruskich dzietak Belarusian Lacinka primer cover (1918) - Hudzievichy Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1918',
		'description_en': 'Front cover of the 1918 Belarusian Latin-alphabet (Łacinka) school primer "Nowy lementar dla biełaruskich dzietak". Collection of the Hudzievichy State Literary and Local History Museum.',
		'description_be': 'Вокладка беларускага буквара лацінкай «Nowy lementar dla biełaruskich dzietak» (1918). Зборы Гудзевіцкага музея.',
		'description_ru': 'Обложка белорусского букваря латиницей «Nowy lementar dla biełaruskich dzietak» (1918). Из собрания Гудевичского музея.',
		'categories': ('Belarusian-language books', '1918 books'),
		'anon_country': 'BY',
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'padruchnk-belarusk-pravaps',
		'filename': 'Anton Luckievic - Bielaruski pravapis 2nd edition cover after Taraskievic and Losik (Wilno, B. Kleckin, 1930) - Hudzievichy Museum.jpg',
		'author_wikitext': 'Anton Łuckievič (1884–1942), after B. Taraškievič (1892–1938) and J. Losik (1883–1940)',
		'date_wikitext': '1930',
		'description_en': 'Front cover of the 2nd revised edition of "Biełaruski pravapis" ("Беларускі правапіс", Vilna, B. Kleckin, 1930), compiled by Anton Łuckievič after Branisłaŭ Taraškievič and Jazep Losik. Collection of the Hudzievichy State Literary and Local History Museum.',
		'description_be': 'Вокладка другога выдання падручніка «Беларускі правапіс» Антона Луцкевіча паводле Б. Тарашкевіча і Я. Лёсіка (Вільня, 1930). Зборы Гудзевіцкага музея.',
		'description_ru': 'Обложка второго издания учебника «Беларускі правапіс» А. Луцкевича по Б. Тарашкевичу и Я. Лёсику (Вильно, 1930). Из собрания Гудевичского музея.',
		'categories': ('Anton Luckievič', 'Belarusian-language books', '1930 books'),
		'anon_country': 'EU',
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'knga-rodnija-gon',
		'filename': 'Rodnyja honi West Belarusian literary and cultural monthly Book 1 cover (Wilno, 1927) - Hudzievichy Museum.jpg',
		'author_wikitext': 'Rodnyja honi editorial board (Vilna)',
		'date_wikitext': '1927',
		'description_en': 'Front cover of Book 1 of "Rodnyja honi" ("Родныя гоні", Vilna, 1927), monthly journal of literature and culture of Western Belarus. Collection of the Hudzievichy State Literary and Local History Museum.',
		'description_be': 'Вокладка першай кнігі літаратурна-культурнага часопіса Заходняй Беларусі «Родныя гоні» (Вільня, 1927). Зборы Гудзевіцкага музея.',
		'description_ru': 'Обложка первой книги западнобелорусского журнала «Родныя гоні» (Вильно, 1927). Из собрания Гудевичского музея.',
		'categories': ('Belarusian-language magazines', '1927 books'),
		'anon_country': 'EU',
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'knga-neba--zori',
		'filename': 'Camille Flammarion - Nieba i zory Belarusian edition cover (Wilno, 1922) - Hudzievichy Museum.jpg',
		'author_wikitext': 'Camille Flammarion (1842–1925)',
		'date_wikitext': '1922',
		'description_en': 'Front cover of the 1922 Belarusian translation of Camille Flammarion\'s popular astronomy book "Nieba i zory" ("Неба і зоры", Vilna). Collection of the Hudzievichy State Literary and Local History Museum.',
		'description_be': 'Вокладка беларускага выдання кнігі Каміля Фламарыёна «Неба і зоры» (Вільня, 1922). Зборы Гудзевіцкага музея.',
		'description_ru': 'Обложка белорусского издания книги Камилла Фламмариона «Неба і зоры» (Вильно, 1922). Из собрания Гудевичского музея.',
		'categories': ('Camille Flammarion', 'Belarusian-language books', '1922 books'),
		'anon_country': 'EU',
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'knga-sljapi-muzika',
		'filename': 'Vladimir Korolenko translated by Makar Kraucou - Slapy muzyka cover (Wilno, B. Kleckin, 1928) - Hudzievichy Museum.jpg',
		'author_wikitext': 'Vladimir Korolenko (1853–1921); translated by Makar Kraŭcoŭ (1891–1939)',
		'date_wikitext': '1928',
		'description_en': 'Front cover of the 1928 Belarusian translation of Vladimir Korolenko\'s "The Blind Musician" ("Сьляпы музыка", Vilna, B. Kleckin), translated by Belarusian poet Makar Kraŭcoŭ (1891–1939). Collection of the Hudzievichy State Literary and Local History Museum.',
		'description_be': 'Вокладка выдання «Сьляпы музыка» У. Караленкі ў перакладзе Макара Краўцова (Вільня, выдавецтва Б. Клецкіна, 1928). Зборы Гудзевіцкага музея.',
		'description_ru': 'Обложка белорусского издания «Слепой музыкант» В. Г. Короленко в переводе Макара Кравцова (Вильно, 1928). Из собрания Гудевичского музея.',
		'categories': ('Vladimir Korolenko', 'Belarusian-language books', '1928 books'),
		'anon_country': 'EU',
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'knga-snapok',
		'filename': 'Albert Paulovic - Snapok poetry spread Tryvoha (Wilno, 1927) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Albert Paŭłovič (1875–1951)',
		'date_wikitext': '1927',
		'description_en': 'Open poetry spread of Albert Paŭłovič\'s (1875–1951) 1927 collection "Snapok" ("Снапок", Vilna). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Разгортка паэтычнага зборніка Альберта Паўловіча (1875–1951) «Снапок» (1927). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Разворот поэтического сборника Альберта Павловича (1875–1951) «Снапок» (1927). Из собрания Музея Максима Богдановича.',
		'categories': ('Belarusian-language books', '1927 books'),
	},
	# --- 2. Pre-1931 European, Ukrainian, Polish & Russian Editions (18, batch35_press_books) ---
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'knga-dantova-druga-ljubov',
		'filename': 'Ivan Franko - Dantova druha liubov cover (1913) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Ivan Franko (1856–1916)',
		'date_wikitext': '1913',
		'description_en': 'Front cover of Ukrainian writer Ivan Franko\'s (1856–1916) 1913 edition "Dantova druha liubov" ("Дантова друга любов", International Library No. 4). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Вокладка выдання Івана Франко (1856–1916) «Дантова друга любов» (1913). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Обложка издания Ивана Франко (1856–1916) «Дантова друга любов» (1913). Из собрания Музея Максима Богдановича.',
		'categories': ('Ivan Franko', 'Ukrainian-language books', '1913 books'),
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'knga-charitas',
		'filename': 'Stefan Zeromski - Charitas 10th Anniversary of Poland Independence edition title page (Warsaw, Mortkowicz, 1928) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Stefan Żeromski (1864–1925)',
		'date_wikitext': '1928',
		'description_en': 'Title page of Stefan Żeromski\'s (1864–1925) novel "Charitas" in the 1928 Warsaw/Kraków Mortkowicz edition marking the 10th anniversary of Poland\'s independence. Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Тытульны аркуш рамана Стэфана Жэромскага (1864–1925) «Charitas» (Варшава, 1928). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Титульный лист романа Стефана Жеромского (1864–1925) «Charitas» (Варшава, 1928). Из собрания Музея Максима Богдановича.',
		'categories': ('Stefan Żeromski', 'Polish-language books', '1928 books'),
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'knga-promien',
		'filename': 'Stefan Zeromski - Promien 10th Anniversary edition title page (Warsaw, Mortkowicz, 1928) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Stefan Żeromski (1864–1925)',
		'date_wikitext': '1928',
		'description_en': 'Title page of Stefan Żeromski\'s (1864–1925) novel "Promień" (Warsaw/Kraków, J. Mortkowicz, 1928). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Тытульны аркуш рамана Стэфана Жэромскага (1864–1925) «Promień» (Варшава, 1928). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Титульный лист романа Стефана Жеромского (1864–1925) «Promień» (Варшава, 1928). Из собрания Музея Максима Богдановича.',
		'categories': ('Stefan Żeromski', 'Polish-language books', '1928 books'),
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'knga-mgla',
		'filename': 'Miguel de Unamuno translated by Edward Boye - Mgla Polish edition title page (Warsaw, 1928) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Miguel de Unamuno (1864–1936); translated by Edward Boyé (1897–1943)',
		'date_wikitext': '1928',
		'description_en': 'Title page of the 1928 Polish edition of Miguel de Unamuno\'s (1864–1936) novel "Mist" ("Mgła", translated by Edward Boyé, 1897–1943, Warsaw). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Тытульны аркуш польскага выдання рамана Мігеля дэ Унамуна (1864–1936) «Mgła» (Варшава, 1928). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Титульный лист польского издания романа Мигеля де Унамуно (1864–1936) «Mgła» (Варшава, 1928). Из собрания Музея Максима Богдановича.',
		'categories': ('Miguel de Unamuno', 'Polish-language books', '1928 books'),
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'knga-dtskaja-skazka--igra-s-ognem--serebrjanoe-ozero--erik-xiv',
		'filename': 'August Strindberg - Complete Works Vol. 13 Russian edition title spread (Moscow, Sablin, 1910) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'August Strindberg (1849–1912)',
		'date_wikitext': '1910',
		'description_en': 'Title spread of Vol. XIII of August Strindberg\'s (1849–1912) Complete Works in Russian (Moscow, V. M. Sablin, 1910). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Тытульная разгортка XIII тома Поўнага збору твораў Аўгуста Стрындберга (Масква, 1910). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Титульный разворот XIII тома Полного собрания сочинений Августа Стриндберга (Москва, В. М. Саблин, 1910). Из собрания Музея Максима Богдановича.',
		'categories': ('August Strindberg', 'Russian-language books', '1910 books'),
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'knga-bobrovaja-shuba-i-pippa-pljashet',
		'filename': 'Gerhart Hauptmann - Complete Works Vol. 7 The Beaver Coat and And Pippa Dances title spread (Moscow, Sablin, 1911) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Gerhart Hauptmann (1862–1946)',
		'date_wikitext': '1911',
		'description_en': 'Title spread of Vol. VII of Gerhart Hauptmann\'s (1862–1946) Complete Works in Russian containing "The Beaver Coat" and "And Pippa Dances" (Moscow, V. M. Sablin, 1911). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Тытульная разгортка VII тома твораў Герхарта Гаўптмана (Масква, 1911). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Титульный разворот VII тома Полного собрания сочинений Герхарта Гауптмана (Москва, В. М. Саблин, 1911). Из собрания Музея Максима Богдановича.',
		'categories': ('Gerhart Hauptmann', 'Russian-language books', '1911 books'),
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'knga-krasnii-ptuh-izvozchik-genshel',
		'filename': 'Gerhart Hauptmann - Complete Works Vol. 12 Drayman Henschel title spread (Moscow, Sablin, 1912) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Gerhart Hauptmann (1862–1946)',
		'date_wikitext': '1912',
		'description_en': 'Title spread of Vol. XII of Gerhart Hauptmann\'s (1862–1946) Complete Works in Russian containing "Der rote Hahn" and "Drayman Henschel" (Moscow, V. M. Sablin, 1912). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Тытульная разгортка XII тома твораў Герхарта Гаўптмана (Масква, 1912). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Титульный разворот XII тома Полного собрания сочинений Герхарта Гауптмана (Москва, В. М. Саблин, 1912). Из собрания Музея Максима Богдановича.',
		'categories': ('Gerhart Hauptmann', 'Russian-language books', '1912 books'),
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'knga-polnoe-sobrane-sochinenji-7',
		'filename': 'Gerhart Hauptmann - Complete Works Vol. 6 Before Sunrise title spread (Moscow, Sablin, 1911) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Gerhart Hauptmann (1862–1946)',
		'date_wikitext': '1911',
		'description_en': 'Title spread of Vol. VI of Gerhart Hauptmann\'s (1862–1946) Complete Works in Russian containing "Before Sunrise" and "The Reconciliation", translated by Maximilian Voloshin and Jurgis Baltrušaitis (Moscow, V. M. Sablin, 1911). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Тытульная разгортка VI тома твораў Герхарта Гаўптмана (Масква, 1911). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Титульный разворот VI тома Полного собрания сочинений Герхарта Гауптмана в переводах М. Волошина и Ю. Балтрушайтиса (Москва, 1911). Из собрания Музея Максима Богдановича.',
		'categories': ('Gerhart Hauptmann', 'Russian-language books', '1911 books'),
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'knga-komedi-i-arabeski',
		'filename': 'Nikolai Gogol - Comedies and Arabesques title page (Berlin, I. P. Ladyzhnikov Press, 1921) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Nikolai Gogol (1809–1852)',
		'date_wikitext': '1921',
		'description_en': 'Title page of Nikolai Gogol\'s (1809–1852) "Comedies and Arabesques" ("Комедіи и арабески", Berlin, I. P. Ladyzhnikov Press, 1921). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Тытульны аркуш берлінскага выдання М. В. Гогаля «Камедыі і арабескі» (1921). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Титульный лист берлинского издания Н. В. Гоголя «Комедіи и арабески» (Издательство И. П. Ладыжникова, 1921). Из собрания Музея Максима Богдановича.',
		'categories': ('Nikolai Gogol', 'Russian-language books', '1921 books'),
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'knga-izbrannija-stihotvorenja-2',
		'filename': 'Horace - Selected Poems Odes and Epodes annotated Russian edition title page (St. Petersburg, 1908) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Horace (65–8 BC)',
		'date_wikitext': '1908',
		'description_en': 'Title page of the 1908 St. Petersburg Russian school edition of Horace\'s "Odes and Epodes" ("Горацій. Избранныя стихотворенія"). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Тытульны аркуш пецярбургскага выдання выбраных вершаў Гарацыя (1908). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Титульный лист петербургского издания «Горацій. Избранныя стихотворенія» (1908). Из собрания Музея Максима Богдановича.',
		'categories': ('Quintus Horatius Flaccus', 'Russian-language books', '1908 books'),
		'allow_anon': True,
		'anon_country': 'RU',
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'knga-sobrane-sochnenji',
		'filename': 'Ivan Naumovich - Collected Works Vol. 2 title page (Lviv, 1927) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Ivan Naumovich (1826–1891)',
		'date_wikitext': '1927',
		'description_en': 'Title page of Vol. 2 of the Collected Works of Galician writer and priest Ivan Naumovich (1826–1891), published in Lviv in 1927. Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Тытульны аркуш другога тома Збору твораў І. Г. Навумовіча (Львоў, 1927). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Титульный лист второго тома Собрания сочинений И. Г. Наумовича (Львов, 1927). Из собрания Музея Максима Богдановича.',
		'categories': ('Russian-language books', '1927 books'),
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'knga-o-muzikalnom-obrazovani-naroda',
		'filename': 'Sergey Miropolsky - On the Musical Education of the People in Russia and Western Europe 3rd ed. title page (St. Petersburg, 1910) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Sergey Irineyevich Miropolsky (1842–1907)',
		'date_wikitext': '1910',
		'description_en': 'Title page of the 3rd edition of Sergey Miropolsky\'s (1842–1907) treatise "On the Musical Education of the People in Russia and Western Europe" (St. Petersburg, 1910). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Тытульны аркуш 3-га выдання кнігі С. Мірапольскага «Аб музычнай адукацыі народа ў Расіі і Заходняй Еўропе» (Санкт-Пецярбург, 1910). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Титульный лист 3-го издания труда С. И. Миропольского «О музыкальномъ образованіи народа въ Россіи и въ Западной Европѣ» (Санкт-Петербург, 1910). Из собрания Музея Максима Богдановича.',
		'categories': ('Russian-language books', '1910 books'),
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'knga-svjazchennaja-istorja-novago-zavta',
		'filename': 'Dmitry Sokolov - Sacred History of the New Testament 35th edition title page (St. Petersburg, 1911) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Protopriest Dmitry Pavlovich Sokolov (1828–1896)',
		'date_wikitext': '1911',
		'description_en': 'Title page of Protopriest Dmitry Sokolov\'s (1828–1896) textbook "Sacred History of the New Testament" (St. Petersburg, 1911). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Тытульны аркуш кнігі Дзмітрыя Сакалова «Свяшчэнная гісторыя Новага Запавету» (Санкт-Пецярбург, 1911). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Титульный лист учебника протоиерея Димитрия Соколова «Священная исторія Новаго Завѣта» (Санкт-Петербург, 1911). Из собрания Музея Максима Богдановича.',
		'categories': ('Russian-language books', '1911 books'),
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'knga--oleslaw-chrory',
		'filename': 'Waclaw Sobieski - Boleslaw Chrobry historical monograph cover (Krakow, 1925) - Hudzievichy Museum.jpg',
		'author_wikitext': 'Wacław Sobieski (1872–1935)',
		'date_wikitext': '1925',
		'description_en': 'Front cover of Polish historian Wacław Sobieski\'s (1872–1935) historical booklet "Bolesław Chrobry" (Kraków, 1925). Collection of the Hudzievichy State Literary and Local History Museum.',
		'description_be': 'Вокладка кнігі польскага гісторыка Вацлава Сабескага (1872–1935) «Bolesław Chrobry» (Кракаў, 1925). Зборы Гудзевіцкага музея.',
		'description_ru': 'Обложка книги польского историка Вацлава Собеского (1872–1935) «Bolesław Chrobry» (Краков, 1925). Из собрания Гудевичского музея.',
		'categories': ('Wacław Sobieski', 'Polish-language books', '1925 books'),
		'anon_country': 'EU',
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'knga-russkaja-bogoslovskaja-nauka-v-eja-istoricheskom-razviti-i-novejishem-sostojani',
		'filename': 'Nikolai Glubokovsky - Russian Theological Science in its Historical Development cover (Warsaw, 1928) - Hudzievichy Museum.jpg',
		'author_wikitext': 'Nikolai Nikanorovich Glubokovsky (1863–1937)',
		'date_wikitext': '1928',
		'description_en': 'Front cover of theologian Nikolai Glubokovsky\'s (1863–1937) "Russian Theological Science in its Historical Development and Latest State" (Warsaw, Voskresnoe Chtenie Press, 1928). Collection of the Hudzievichy State Literary and Local History Museum.',
		'description_be': 'Вокладка працы Мікалая Глубакоўскага (1863–1937) «Руская багаслоўская навука ў яе гістарычным развіцці» (Варшава, 1928). Зборы Гудзевіцкага музея.',
		'description_ru': 'Обложка труда профессора Н. Н. Глубоковского (1863–1937) «Русская богословская наука въ ея историческомъ развитіи и новѣйшемъ состояніи» (Варшава, 1928). Из собрания Гудевичского музея.',
		'categories': ('Russian-language books', '1928 books'),
		'anon_country': 'EU',
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'kniga-zhizn-rasteniji-3',
		'filename': 'Anton Kerner von Marilaun - The Life of Plants Vol. 1 Russian edition title spread (St. Petersburg, 1906) - Svietlahorsk Museum.jpg',
		'author_wikitext': 'Anton Kerner von Marilaun (1831–1898)',
		'date_wikitext': '1906',
		'description_en': 'Title spread of Vol. 1 of botanist Anton Kerner von Marilaun\'s (1831–1898) classic "The Life of Plants" ("Жизнь растеній", St. Petersburg, 1906). Collection of the Svietlahorsk Historical and Local Lore Museum.',
		'description_be': 'Тытульная разгортка 1-га тома класічнай працы Антона Кернера «Жыццё раслін» (Санкт-Пецярбург, 1906). Зборы Светлагорскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Титульный разворот 1-го тома труда Антона Кернера фон Марилауна «Жизнь растеній» (Санкт-Петербург, 1906). Из собрания Светлогорского историко-краеведческого музея.',
		'categories': ('Anton Kerner von Marilaun', 'Russian-language books', '1906 books'),
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'chasops-priroda-i-ljudi-14',
		'filename': 'Priroda i Lyudi Russian illustrated popular science weekly No. 1 cover (St. Petersburg, 1914) - National Historical Museum of Belarus.jpg',
		'author_wikitext': 'P. P. Soikin Publishing House (St. Petersburg)',
		'date_wikitext': '1914',
		'description_en': 'Cover of issue No. 1 (1914) of the Russian illustrated popular science magazine "Priroda i Lyudi" ("Природа и Люди", P. P. Soikin, St. Petersburg) featuring illustrated advertisements including Peugeot automobiles. Collection of the National Historical Museum of the Republic of Belarus.',
		'description_be': 'Вокладка № 1 часопіса «Прырода і людзі» за 1914 год (Санкт-Пецярбург). Зборы Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'description_ru': 'Обложка № 1 иллюстрированного журнала «Природа и Люди» за 1914 год с рекламой автомобилей «Пежо» (Санкт-Петербург, изд. П. П. Сойкина). Из собрания Национального исторического музея Республики Беларусь.',
		'categories': ('1914 magazines',),
		'anon_country': 'RU',
	},
	{
		'dir': 'downloads/batch35_press_books',
		'slug': 'broshiura-gieografia-poczatkowa-w-pytaniach-i-odpowiedziach-uchebnoe-posobie-po-nachalnomu-kursu-geografii-v-voprosakh-i-otvetakh',
		'filename': 'Gieografja poczatkowa w pytaniach i odpowiedziach 7th edition cover (Warsaw, 1917) - Baranavichy Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1917',
		'description_en': 'Front cover of the 7th edition of the Polish elementary geography textbook "Gieografja początkowa w pytaniach i odpowiedziach" (Warsaw, 1917). Collection of the Baranavichy Local History Museum.',
		'description_be': 'Вокладка 7-га выдання польскага падручніка «Gieografja początkowa» (Варшава, 1917). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Обложка 7-го издания польского учебника географии «Gieografja początkowa» (Варшава, 1917). Из собрания Барановичского краеведческого музея.',
		'categories': ('Polish-language books', '1917 books'),
		'anon_country': 'EU',
	},
	# --- 3. Pre-1906 Early Printed Books & Periodicals (9, batch33_extra) ---
	{
		'dir': 'downloads/batch33_extra',
		'slug': 'knga-pisma',
		'filename': 'Adam Mickiewicz - Pisma 1858 Warsaw edition title spread - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Adam Mickiewicz (1798–1855)',
		'date_wikitext': '1858',
		'description_en': 'Open title spread of the 1858 collected works ("Pisma") of Adam Mickiewicz (1798–1855). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Тытульная разгортка выдання твораў Адама Міцкевіча «Pisma» (1858). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Титульный разворот издания сочинений Адама Мицкевича «Pisma» (1858). Из собрания Музея Максима Богдановича.',
		'categories': ('Adam Mickiewicz', 'Polish-language books', '1858 books'),
	},
	{
		'dir': 'downloads/batch33_extra',
		'slug': 'knga-materali-dlja-fauni-paukoobraznih',
		'filename': 'Materials for the Arachnid Fauna of the Russian Empire Imperial Society of Naturalists cover (1877) - Polotsk Museum-Reserve.jpg',
		'author_wikitext': 'N. Grebnitsky (1847–1923), V. Reingard (1850–1912), N. Krichagin (1849–1912)',
		'date_wikitext': '1877',
		'description_en': '1877 scientific monograph "Materials for the Arachnid Fauna" ("Матеріалы для фауны паукообразныхъ...") published in the Russian Empire. Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Навуковае выданне 1877 года «Матэрыялы для фаўны павукападобных». Зборы Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Научное издание 1877 года «Матеріалы для фауны паукообразныхъ...». Из собрания Национального Полоцкого историко-культурного музея-запаведніка.',
		'categories': ('Russian-language books', '1877 books'),
	},
	{
		'dir': 'downloads/batch33_extra',
		'slug': 'kniga-litovskie-eparhialnie-vedomosti-2',
		'filename': 'Litovskie Eparkhialnye Vedomosti Vilna diocese official periodical title page (1882) - Luninets Museum.jpg',
		'author_wikitext': 'Lithuanian Orthodox Diocese (Vilna)',
		'date_wikitext': '1882',
		'description_en': '1882 title page of "Litovskie Eparkhialnye Vedomosti" ("Литовскія Епархіальныя Вѣдомости"), the official periodical of the Lithuanian Diocese published in Vilna covering western Belarus. Collection of the Luninets District Local History Museum.',
		'description_be': 'Тытульны аркуш выдання «Літоўскія епархіяльныя ведамасці» за 1882 год. Зборы Лунінецкага раённага краязнаўчага музея.',
		'description_ru': 'Титульный лист издания «Литовскія Епархіальныя Вѣдомости» за 1882 год. Из собрания Лунинецкого районного краеведческого музея.',
		'categories': ('Russian-language books', '1882 books'),
	},
	{
		'dir': 'downloads/batch33_extra',
		'slug': 'knga-klopoty-starego-komendanta',
		'filename': 'Albert Wilczynski - Klopoty starego komendanta Warsaw edition title spread (1885) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Albert Wilczyński (1829–1900)',
		'date_wikitext': '1885',
		'description_en': 'Title spread of Polish novelist Albert Wilczyński\'s (1829–1900) "Kłopoty starego komendanta" (1885). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Тытульная разгортка кнігі Альберта Вільчынскага (1829–1900) «Kłopoty starego komendanta» (1885). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Титульный разворот книги Альберта Вильчинского (1829–1900) «Kłopoty starego komendanta» (1885). Из собрания Музея Максима Богдановича.',
		'categories': ('Polish-language books', '1885 books'),
	},
	{
		'dir': 'downloads/batch33_extra',
		'slug': 'knga-tajemnice-przyrody',
		'filename': 'Maksymilian Heilpern - Tajemnice przyrody Polish popular science book (1891) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Maksymilian Heilpern (1856–1924)',
		'date_wikitext': '1891',
		'description_en': '1891 Polish popular science book "Tajemnice przyrody" by naturalist Maksymilian Heilpern (1856–1924). Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Навукова-папулярная кніга Максіміліяна Гейльперна (1856–1924) «Tajemnice przyrody» (1891). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Научно-популярная книга Максимилиана Гейльперна (1856–1924) «Tajemnice przyrody» (1891). Из собрания Минского областного краеведческого музея.',
		'categories': ('Polish-language books', '1891 books'),
	},
	{
		'dir': 'downloads/batch33_extra',
		'slug': 'kniga-mlyn-na-pokusie',
		'filename': 'Jan Marczewski - Mlyn na pokusie Polish novel title page (1898) - Dzerzhinovo Museum-Estate.jpg',
		'author_wikitext': 'Jan Marczewski',
		'date_wikitext': '1898',
		'description_en': 'High-resolution (858x1258) title page of the 1898 Polish literary book "Młyn na pokusie" by Jan Marczewski. Collection of the Dzerzhinovo Memorial Museum-Estate.',
		'description_be': 'Тытульны аркуш кнігі Яна Марчэўскага «Młyn na pokusie» (1898). Зборы Музея-сядзібы «Дзяржынава».',
		'description_ru': 'Титульный лист книги Яна Марчевского «Młyn na pokusie» (1898). Из собрания Музея-усадьбы «Дзержиново».',
		'categories': ('Polish-language books', '1898 books'),
		'allow_anon': True,
	},
	{
		'dir': 'downloads/batch33_extra',
		'slug': 'kniga-litovskie-eparhialnie-vedomosti-3',
		'filename': 'Litovskie Eparkhialnye Vedomosti Vilna diocese official periodical title page (1902) - Luninets Museum.jpg',
		'author_wikitext': 'Lithuanian Orthodox Diocese (Vilna)',
		'date_wikitext': '1902',
		'description_en': '1902 title page of "Litovskie Eparkhialnye Vedomosti" ("Литовскія Епархіальныя Вѣдомости", Vilna). Collection of the Luninets District Local History Museum.',
		'description_be': 'Тытульны аркуш выдання «Літоўскія епархіяльныя ведамасці» за 1902 год. Зборы Лунінецкага раённага краязнаўчага музея.',
		'description_ru': 'Титульный лист издания «Литовскія Епархіальныя Вѣдомости» за 1902 год. Из собрания Лунинецкого районного краеведческого музея.',
		'categories': ('Russian-language books', '1902 books'),
	},
	{
		'dir': 'downloads/batch33_extra',
		'slug': 'kniga-sviashchennaia-istoriia-vetkhago-i-novago-zavta',
		'filename': 'Sacred History of the Old and New Testament Russian edition title page (1903) - Uzda Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1903',
		'description_en': '1903 Imperial Russian title page of "Sacred History of the Old and New Testament" ("Священная исторія Ветхаго и Новаго Завѣта"). Collection of the Uzda District Historical and Local Lore Museum.',
		'description_be': 'Тытульны аркуш выдання 1903 года «Свяшчэнная гісторыя Старога і Новага Запавету». Зборы Уздзенскага раённага гісторыка-краязнаўчага музея.',
		'description_ru': 'Титульный лист издания 1903 года «Священная исторія Ветхаго и Новаго Завѣта». Из собрания Узденского районного историко-краеведческого музея.',
		'categories': ('Russian-language books', '1903 books'),
	},
	{
		'dir': 'downloads/batch33_extra',
		'slug': 'kniga-cerkovnija-vdomosti',
		'filename': 'Tserkovnye Vedomosti Holy Synod official periodical title page (St. Petersburg, 1903) - Salihorsk Museum.jpg',
		'author_wikitext': 'Most Holy Governing Synod (Russian Empire)',
		'date_wikitext': '1903',
		'description_en': '1903 title page of "Tserkovnye Vedomosti" ("Церковныя Вѣдомости"), the official periodical of the Most Holy Governing Synod published in St. Petersburg. Collection of the Salihorsk Local History Museum.',
		'description_be': 'Тытульны аркуш афіцыйнага выдання «Царкоўныя ведамасці» за 1903 год (Санкт-Пецярбург). Зборы Салігорскага краязнаўчага музея.',
		'description_ru': 'Титульный лист официального издания «Церковныя Вѣдомости» при Святейшем Синоде за 1903 год (Санкт-Петербург). Из собрания Солигорского краеведческого музея.',
		'categories': ('Russian-language books', '1903 books'),
	},
]


def main() -> None:
	'''Dry-run verify or upload Batch 38 (42 pre-1931 Belarusian press, classics & early printed books).'''
	dry_run = '--dry-run' in sys.argv
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		commons_site.login()

	receipts_path = Path('batch38_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists() and not dry_run:
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_slugs = {r['slug'] for r in receipts if r.get('status') in ('uploaded', 'duplicate_sha1')}

	all_cats = sorted({f'Category:{c}' for spec in ITEMS for c in spec['categories']})
	bad_cats: list[tuple[str, str]] = []
	for i in range(0, len(all_cats), 40):
		res = commons_site.simple_request(
			action='query',
			titles='|'.join(all_cats[i:i + 40]),
			prop='info|templates',
			tltemplates='Template:Category redirect',
			tllimit='max',
		).submit()
		for p in res['query']['pages'].values():
			if 'missing' in p:
				bad_cats.append(('MISSING', p['title']))
			elif p.get('templates') or 'redirect' in p:
				bad_cats.append(('REDIR', p['title']))
	if bad_cats:
		raise RuntimeError(f'Invalid categories in Batch 38: {bad_cats}')

	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for idx, spec in enumerate(ITEMS, start=1):
		slug = spec['slug']
		fname = spec['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate filename in Batch 38: {fname}')
		seen_filenames.add(fname)

		if not dry_run and slug in done_slugs:
			print(f'[{idx}/{total}] Already done: {slug}', flush=True)
			continue

		base_dir = Path(spec['dir'])
		raw = json.loads((base_dir / f'{slug}.json').read_text(encoding='utf-8'))
		rec = parse_exhibit_json(raw)
		local_img = base_dir / f'{slug}.jpg'
		img_bytes = local_img.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()

		decision = evaluate_rights(
			rec,
			visual_2d_verified=True,
			author_death_years=DEATH_YEARS,
			allow_anonymous_override=bool(spec.get('allow_anon', False)),
			anonymous_published_country=str(spec.get('anon_country', '')),
			current_year=2026,
		)
		if not decision.eligible:
			raise RuntimeError(f'Legal check failed for {slug}: {decision.reason}')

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

		if dry_run:
			tag = decision.license_wikitext.replace('\n', ' + ')
			print(f'[{idx}/{total}] DRY-RUN OK: {fname} | {tag}', flush=True)
			continue

		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{idx}/{total}] SKIP dup SHA-1 {slug}: {dups}', flush=True)
			receipts.append({'slug': slug, 'status': 'duplicate_sha1', 'existing': dups, 'sha1': sha1_hex})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			continue

		summary = f'Upload public domain museum artifact from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
		result = upload_to_commons(
			local_path=local_img,
			target_filename=fname,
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
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{idx}/{total}] UPLOADED {result["title"]}', flush=True)
		time.sleep(0.5)

	if dry_run:
		print(f'BATCH 38 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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

	cat_list = sorted(all_used_cats)
	redlinks: list[str] = []
	for i in range(0, len(cat_list), 40):
		cres = commons_site.simple_request(action='query', titles='|'.join(cat_list[i:i + 40])).submit()
		for p in cres['query']['pages'].values():
			if 'missing' in p:
				redlinks.append(p['title'])

	print(f'BATCH 38 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)
	if bad or redlinks:
		raise SystemExit(1)


if __name__ == '__main__':
	main()
