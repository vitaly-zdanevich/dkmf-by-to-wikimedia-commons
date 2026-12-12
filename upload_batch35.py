'''Upload Batch 35: 67 visually verified pre-1931 Belarusian literary first editions, calendars, newspapers, and WWI lubok prints.

Includes landmark editions of modern Belarusian literature and scholarship:
- Maksim Bahdanovich "Vianok" 1913 first edition (cover + title page), 1927 Vilna 2nd ed., 1927 Inbelkult "Tvory"
- Branisłaŭ Taraškievič "Biełaruskaja hramatyka dla škoł" (1919 & 1929 editions)
- Yanka Kupala "Žalejka" (1908), "A chto tam idzie?" (1910), "Šlacham žyćcia" (1913), "Paŭlinka" (1927)
- Francišak Bahuševič "Dudka biełaruskaja" (1921), "Smyk biełaruski" (1918 & 1930)
- Vintsent Dunin-Martsinkyevich "Hapon" (1908), "Ščerboŭskije dažynki" (1910), Belarusian "Pan Tadeusz" (1908)
- Vacłaŭ Łastoŭski "Historyja biełaruskaj (kryŭskaj) knihi" (Kaunas, 1926)
- Arkadź Smolič "Hieahrafija Biełarusi" (Vilna, 1922)
- Maksim Harecki "Nievialički biełaruska-maskoŭski słoŭnik" (Vilna, 1919)
- Abram Efros & Yakov Tugendkhold "The Art of Marc Chagall" (Moscow, 1918)
- 8 Historic Belarusian Calendars (1913-1928, including 1917 Pahonia cover and 1927 Art Deco cover)
- 9 1926 West Belarusian newspapers ("Biełaruskaja sprava" & "Narodnaja sprava")
- 5 1916 Russian WWI color satirical lubok prints by Nikolai Shakhovskoy (d. 1923) & Vasily Uspensky (d. 1916)

Every item was visually verified as a flat 2D scan on contact sheets, SHA-1
deduplicated against Wikimedia Commons, and verified public domain in both its
source country and the United States.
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
	'Ядвігін Ш.': 1922,
	'Гарэцкі Максім': 1938,
	'Наумовіч І.Г.': 1891,
	'Паўловіч А.Ф. Альберт Францавіч': 1951,
	'Жыркевіч А.В.': 1927,
	'Янка Купала': 1942,
	'А. Кернер': 1898,
	'Рагоўскі Л.М. Л. М.': 1954,
	'Багдановіч Максім Адамавіч': 1917,
	'Дунін-Марцінкевіч Вікенцій': 1884,
	'Вінцэнт Дунін-Марцінкевіч': 1884,
	'Міцкевіч Адам Бернард': 1855,
	'Гогаль М.В. Мікалай Васільевіч': 1852,
	'Тарашкевіч Браніслаў': 1938,
	'Тарашкевіч Б.А. Браніслаў Адамавіч': 1938,
	'Гаўптман Гергарт': 1946,
	'Стрындберг Ю.А. Юхан Аўгуст': 1912,
	'Дэ У.М. Унамуно Мігель': 1936,
	'Edward Boye': 1943,
	'Жэромскі Стэфан': 1925,
	'Шпатанскі Станіслаў': 1936,
	'Гарацый': -8,
	'Мірапольскі С.': 1907,
	'Багушэвіч Францішак': 1900,
	'Багушэвіч Ф.Б. Францішак Бенядзікт': 1900,
	'Jazep Drazdovic': 1954,
	'Ажэшка Эліза': 1910,
	'Леўчык Гальяш': 1944,
	'Сакалоў Дзмітрый': 1896,
	'Сваяк Казімір': 1926,
	'Смоліч А.А. Аркадзь Антонавіч': 1938,
	'Ластоўскі Вацлаў Юстынавіч': 1938,
	'Чарот Міхась': 1937,
	'Тугендхольд Якаў Аляксандравіч': 1928,
	'Эфрас Абрам Маркавіч': 1954,
	'Nikolai Shakhovskoy': 1923,
	'Vasily Uspensky': 1916,
	'Кубліцкі-Піатух В.Л.': 1920,
	'Anton Luckievic': 1942,
}


ITEMS: list[dict[str, Any]] = [
	# --- 1. Landmark Editions of Modern Belarusian Literature & Linguistics (26) ---
	{
		'slug': 'knga-vjanok-14',
		'filename': 'Maksim Bahdanovich - Vianok 1913 first edition ornamented cover (Vilna, Martin Kukhta press) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Maksim Bahdanovich (1891–1917)',
		'date_wikitext': '1913',
		'description_en': 'Original ornamented front cover of the 1913 first lifetime edition of "Vianok" ("Вянок"), the sole poetry collection published during the life of Belarusian poet Maksim Bahdanovich (1891–1917), printed at Martin Kukhta\'s press in Vilna. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Вокладка першага прыжыццёвага выдання зборніка Максіма Багдановіча «Вянок» (Вільня, друкарня Марціна Кухты, 1913). Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Обложка первого прижизненного издания сборника Максима Богдановича «Вянок» (Вильна, типография Мартина Кухты, 1913). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Maksim Bahdanovich', 'Belarusian-language books', '1913 books', 'Printing in Belarus'),
	},
	{
		'slug': 'knga-vjanok-7',
		'filename': 'Maksim Bahdanovich - Vianok 1913 first edition title page (Vilna, Martin Kukhta press) - Dziatlava Museum.jpg',
		'author_wikitext': 'Maksim Bahdanovich (1891–1917)',
		'date_wikitext': '1913',
		'description_en': 'Title page of the 1913 first edition of Maksim Bahdanovich\'s "Vianok" ("Вянок. Кніжка выбраных вершоў", Vilna: Drukarnia M. Kukhty, 1913). Collection of the Dziatlava State Historical and Local Lore Museum.',
		'description_be': 'Тытульны аркуш першага выдання «Вянка» Максіма Багдановіча (Вільня, 1913). Зборы Дзятлаўскага дзяржаўнага гісторыка-краязнаўчага музея.',
		'description_ru': 'Титульный лист первого издания «Вянка» Максима Богдановича (Вильна, 1913). Из собрания Дятловского государственного историко-краеведческого музея.',
		'categories': ('Maksim Bahdanovich', 'Belarusian-language books', '1913 books'),
	},
	{
		'slug': 'knga-vjanok-11',
		'filename': 'Maksim Bahdanovich - Vianok second edition color cover (Wilno, B. Kleckin press, 1927) - Hudzievichy Museum.jpg',
		'author_wikitext': 'Maksim Bahdanovich (1891–1917)',
		'date_wikitext': '1927',
		'description_en': 'Red-and-blue floral wreath front cover of the second Vilna edition of Maksim Bahdanovich\'s "Vianok" ("Вянок", Vilna: B. Kleckin Belarusian Publishing House, 1927). Collection of the Hudzievichy State Literary and Local History Museum.',
		'description_be': 'Вокладка другога віленскага выдання зборніка Максіма Багдановіча «Вянок» (Вільня, выдавецтва Б. Клецкіна, 1927). Зборы Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Обложка второго виленского издания сборника Максима Богдановича «Вянок» (Вильно, издательство Б. Клецкина, 1927). Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('Maksim Bahdanovich', 'Belarusian-language books', '1927 books', 'Western Belarus'),
	},
	{
		'slug': 'knga-tvori-m-bagdanovcha',
		'filename': 'Maksim Bahdanovich - Tvory Vol. 1 Academic Library of Belarusian Writers title page (Minsk, Inbelkult, 1927) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Maksim Bahdanovich (1891–1917)',
		'date_wikitext': '1927',
		'description_en': 'Title page of Volume 1 of "Works of M. Bahdanovich" ("Творы М. Багдановіча", Academic Library of Belarusian Writers, Book 1, Minsk: Institute of Belarusian Culture / Inbelkult, 1927). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Тытульны аркуш першага тома «Твораў М. Багдановіча» (Акадэмічная бібліятэка беларускіх пісьменнікаў, Інбелкульт, Менск, 1927). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Титульный лист первого тома «Творы М. Багдановіча» (Академическая библиотека белорусских писателей, Инбелкульт, Минск, 1927). Из собрания Музея Максима Богдановича.',
		'categories': ('Maksim Bahdanovich', 'Belarusian-language books', '1927 books', 'Minsk'),
		'anon_country': 'BY',
	},
	{
		'slug': 'knga-blaruskaja-gramatika-dlja-shkol',
		'filename': 'Branislau Taraskievic - Bielaruskaja hramatyka dla skol cover (Wilno, 1919) - Hudzievichy Museum.jpg',
		'author_wikitext': 'Branisłaŭ Taraškievič (1892–1938)',
		'date_wikitext': '1919',
		'description_en': 'Front cover of "Belarusian Grammar for Schools" ("Беларуская граматыка для школ") by linguist Branisłaŭ Taraškievič (1892–1938), printed in Vilna in 1919 — the foundational codification of classical Belarusian orthography (Taraškievica). Collection of the Hudzievichy State Literary and Local History Museum.',
		'description_be': 'Вокладка «Беларускай граматыкі для школ» Браніслава Тарашкевіча (Вільня, 1919) — першай нарматыўнай граматыкі сучаснай беларускай мовы. Зборы Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Обложка «Белорусской грамматики для школ» Бронислава Тарашкевича (Вильно, 1919) — первой нормативной грамматики современного белорусского языка. Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('Branisłaŭ Taraškievič', 'Belarusian-language books', '1919 books', 'Printing in Belarus'),
	},
	{
		'slug': 'knga-belaruskaja-gramatika-dlja-shkol-4',
		'filename': 'Branislau Taraskievic - Bielaruskaja hramatyka dla skol 5th edition lesson page (Wilno, 1929) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Branisłaŭ Taraškievič (1892–1938)',
		'date_wikitext': '1929',
		'description_en': 'Open pages of the fifth revised edition of Branisłaŭ Taraškievič\'s "Belarusian Grammar for Schools" ("Беларуская граматыка для школ", Vilna, 1929). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Разгортка пятага выдання «Беларускай граматыкі для школ» Браніслава Тарашкевіча (Вільня, 1929). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Разворот пятого издания «Белорусской грамматики для школ» Бронислава Тарашкевича (Вильно, 1929). Из собрания Музея Максима Богдановича.',
		'categories': ('Branisłaŭ Taraškievič', 'Belarusian-language books', '1929 books'),
	},
	{
		'slug': 'knga-zhalejika-22',
		'filename': 'Yanka Kupala - Zalejka first edition cover (St. Petersburg, Zahlanie sonca i u nasa vakonca, 1908) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Yanka Kupala (1882–1942)',
		'date_wikitext': '1908',
		'description_en': 'Illustrated front cover of "Žalejka" ("Жалейка", St. Petersburg: Zahlanie sonca i ŭ naša vakonca, 1908), the debut poetry collection of Belarusian national poet Yanka Kupala (1882–1942). Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Вокладка першага зборніка вершаў Янкі Купалы «Жалейка» (Пецярбург, выдавецкая суполка «Загляне сонца і ў наша ваконца», 1908). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Обложка первого сборника стихов Янки Купалы «Жалейка» (Петербург, издательство «Загляне сонца і ў наша ваконца», 1908). Из собрания Минского областного краеведческого музея.',
		'categories': ('Yanka Kupala', 'Belarusian-language books', '1908 books'),
	},
	{
		'slug': 'uletka-a-hto-tam-dze',
		'filename': 'Yanka Kupala and Ludomir Rogowski - A chto tam idzie bilingual Belarusian leaflet (1910) - Dziatlava Museum.jpg',
		'author_wikitext': 'Yanka Kupala (1882–1942); music by Ludomir Michał Rogowski (1881–1954)',
		'date_wikitext': '1910',
		'description_en': 'Bilingual Cyrillic and Latin-alphabet (Łacinka) Belarusian printed leaflet of Yanka Kupala\'s anthem poem "A chto tam idzie?" ("А хто там ідзе? / A chto tam idzie?", 1910) with music by Ludomir Michał Rogowski (1881–1954). Collection of the Dziatlava State Historical and Local Lore Museum.',
		'description_be': 'Двухшрыфтавая (кірыліцай і лацінкай) улётка з вершам Янкі Купалы «А хто там ідзе?» на музыку Людаміра Рагоўскага (1910). Зборы Дзятлаўскага дзяржаўнага гісторыка-краязнаўчага музея.',
		'description_ru': 'Двухшрифтовая листовка со стихотворением Янки Купалы «А хто там ідзе?» на музыку Людомира Роговского (1910). Из собрания Дятловского государственного историко-краеведческого музея.',
		'categories': ('Yanka Kupala', 'Belarusian Latin alphabet', '1910 books'),
	},
	{
		'slug': 'knga-shljaham-zhiccja-34',
		'filename': 'Yanka Kupala - Slacham zyccia first edition cover (St. Petersburg, 1913) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Yanka Kupala (1882–1942)',
		'date_wikitext': '1913',
		'description_en': 'Front cover of the 1913 first edition of Yanka Kupala\'s poetry collection "Šlacham žyćcia" ("Шляхам жыцьця", St. Petersburg, 1913). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Вокладка першага выдання зборніка Янкі Купалы «Шляхам жыцьця» (Пецярбург, 1913). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Обложка первого издания сборника Янки Купалы «Шляхам жыцьця» (Петербург, 1913). Из собрания Музея Максима Богдановича.',
		'categories': ('Yanka Kupala', 'Belarusian-language books', '1913 books'),
	},
	{
		'slug': 'knga-palnka-16',
		'filename': 'Yanka Kupala - Paulinka 2nd edition cover (Wilno, P. Miatla, 1927) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Yanka Kupala (1882–1942)',
		'date_wikitext': '1927',
		'description_en': 'Front cover of the second edition of Yanka Kupala\'s classic Belarusian comedy "Paŭlinka" ("Паўлінка", published by Pyotr Miatla, Vilna, 1927). Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Вокладка другога выдання камедыі Янкі Купалы «Паўлінка» (Вільня, выданне П. Мятлы, 1927). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Обложка второго издания комедии Янки Купалы «Павлинка» (Вильно, издание П. Метлы, 1927). Из собрания Минского областного краеведческого музея.',
		'categories': ('Yanka Kupala', 'Belarusian-language books', '1927 books', 'Western Belarus'),
	},
	{
		'slug': 'knga-dudka-belaruskaja-4',
		'filename': 'Francisak Bahusevic - Dudka bielaruskaja cover (Wilno, 1921) - Hudzievichy Museum.jpg',
		'author_wikitext': 'Francišak Bahuševič (1840–1900)',
		'date_wikitext': '1921',
		'description_en': 'Front cover of the 1921 Vilna edition of "Dudka biełaruskaja" ("Дудка беларуская Мацея Бурачка") by Francišak Bahuševič (1840–1900), founder of modern Belarusian literature. Collection of the Hudzievichy State Literary and Local History Museum.',
		'description_be': 'Вокладка віленскага выдання зборніка Францішка Багушэвіча «Дудка беларуская» (1921). Зборы Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Обложка виленского издания сборника Франциска Богушевича «Дудка беларуская» (1921). Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('Francišak Bahuševič', 'Belarusian-language books', '1921 books'),
	},
	{
		'slug': 'knga-smyk-ielaruski-2',
		'filename': 'Francisak Bahusevic - Smyk Bielaruski Lacinka edition cover (1918) - Hudzievichy Museum.jpg',
		'author_wikitext': 'Francišak Bahuševič (1840–1900)',
		'date_wikitext': '1918',
		'description_en': 'Front cover of the 1918 Belarusian Latin-alphabet (Łacinka) edition of Francišak Bahuševič\'s "Smyk Biełaruski". Collection of the Hudzievichy State Literary and Local History Museum.',
		'description_be': 'Вокладка лацінкавага выдання зборніка Францішка Багушэвіча «Smyk Biełaruski» (1918). Зборы Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Обложка издания сборника Франциска Богушевича «Smyk Biełaruski» латиницей (1918). Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('Francišak Bahuševič', 'Belarusian-language books', 'Belarusian Latin alphabet', '1918 books'),
	},
	{
		'slug': 'knga-smyk-ielaruski',
		'filename': 'Francisak Bahusevic - Smyk Bielaruski with portrait by Jazep Drazdovic cover (Wilno, 1930) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Francišak Bahuševič (1840–1900); cover portrait by Jazep Drazdovič (1888–1954)',
		'date_wikitext': '1930',
		'description_en': 'Front cover of the 1930 Vilna edition of Francišak Bahuševič\'s "Smyk Biełaruski" featuring a portrait drawing of Bahuševič by Jazep Drazdovič (1888–1954). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Вокладка віленскага выдання «Smyk Biełaruski» Францішка Багушэвіча з партрэтам аўтара працы Язэпа Драздовіча (Вільня, 1930). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Обложка виленского издания «Smyk Biełaruski» Франциска Богушевича с портретом автора работы Язепа Дроздовича (Вильно, 1930). Из собрания Музея Максима Богдановича.',
		'categories': ('Francišak Bahuševič', 'Belarusian-language books', 'Belarusian Latin alphabet', '1930 books'),
		'extra_authors': ['Jazep Drazdovic'],
	},
	{
		'slug': 'knga-hapon-4',
		'filename': 'Vintsent Dunin-Martsinkyevich - Hapon Belarusian Lacinka edition cover (St. Petersburg, 1908) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Vintsent Dunin-Martsinkyevich (1808–1884)',
		'date_wikitext': '1908',
		'description_en': 'Front cover of "Hapon. Apowieść biełaruskaja" by Vintsent Dunin-Martsinkyevich (1808–1884), printed in Belarusian Latin alphabet (Łacinka) in St. Petersburg (1908). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Вокладка выдання паэмы Вінцэнта Дуніна-Марцінкевіча «Hapon. Apowieść biełaruskaja» (Пецярбург, 1908). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Обложка издания поэмы Винцента Дунина-Марцинкевича «Hapon. Apowieść biełaruskaja» (Петербург, 1908). Из собрания Музея Максима Богдановича.',
		'categories': ('Vintsent Dunin-Martsinkyevich', 'Belarusian-language books', 'Belarusian Latin alphabet', '1908 books'),
	},
	{
		'slug': 'knga-pan-tadeusz-7',
		'filename': 'Adam Mickiewicz translated by Vintsent Dunin-Martsinkyevich - Pan Tadeusz in Belarusian Lacinka title page (St. Petersburg, 1908) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Adam Mickiewicz (1798–1855); translated by Vintsent Dunin-Martsinkyevich (1808–1884)',
		'date_wikitext': '1908',
		'description_en': 'Title page of the 1908 St. Petersburg edition of Vintsent Dunin-Martsinkyevich\'s Belarusian Latin-alphabet translation of Adam Mickiewicz\'s epic poem "Pan Tadeusz" ("Na biełaruskuju haworku pierawiernuŭ Wincuk Marcinkiewicz"). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Тытульны аркуш пецярбургскага выдання 1908 года беларускага перакладу «Пана Тадэвуша» Адама Міцкевіча, выкананага Вінцэнтам Дуніным-Марцінкевічам. Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Титульный лист петербургского издания 1908 года белорусского перевода «Пана Тадеуша» Адама Мицкевича, выполненного Винцентом Дуниным-Марцинкевичем. Из собрания Музея Максима Богдановича.',
		'categories': ('Adam Mickiewicz', 'Vintsent Dunin-Martsinkyevich', 'Belarusian-language books', 'Belarusian Latin alphabet', '1908 books'),
	},
	{
		'slug': 'knga--scerouskije-dazynki',
		'filename': 'Vintsent Dunin-Martsinkyevich - Scerbouskije dazynki and Kupalla cover (St. Petersburg, 1910) - Hudzievichy Museum.jpg',
		'author_wikitext': 'Vintsent Dunin-Martsinkyevich (1808–1884)',
		'date_wikitext': '1910',
		'description_en': 'Front cover of Vintsent Dunin-Martsinkyevich\'s "Ščerboŭskije dažynki / Kupałła" (St. Petersburg: Zahlanie sonca i ŭ naša vakonca, 1910). Collection of the Hudzievichy State Literary and Local History Museum.',
		'description_be': 'Вокладка выдання Вінцэнта Дуніна-Марцінкевіча «Ščerboŭskije dažynki. Kupałła» (Пецярбург, 1910). Зборы Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Обложка издания Винцента Дунина-Марцинкевича «Ščerboŭskije dažynki. Kupałła» (Петербург, 1910). Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('Vintsent Dunin-Martsinkyevich', 'Belarusian-language books', 'Belarusian Latin alphabet', '1910 books'),
	},
	{
		'slug': 'knga-gstorija-belaruskaji-kriskaji-kng',
		'filename': 'Vaclau Lastouski - Historyja bielaruskaj kryuskaj knihi ornamented cover (Kaunas, 1926) - Miadziel Museum.jpg',
		'author_wikitext': 'Vacłaŭ Łastoŭski (1883–1938)',
		'date_wikitext': '1926',
		'description_en': 'High-resolution ornamented title cover of Vacłaŭ Łastoŭski\'s (1883–1938) monumental bibliography and literary history "History of the Belarusian (Kryvian) Book" ("Гісторыя беларускай (крыўскай) кнігі", Kaunas, 1926). Collection of the Miadziel Museum of People\'s Glory.',
		'description_be': 'Вокладка фундаментальнай працы Вацлава Ластоўскага «Гісторыя беларускай (крыўскай) кнігі» (Коўна, 1926). Зборы Мядзельскага музея народнай славы.',
		'description_ru': 'Обложка фундаментального труда Вацлава Ластовского «История белорусской (кривской) книги» (Каунас, 1926). Из собрания Мядельского музея народной славы.',
		'categories': ('Vaclaŭ Lastoŭski', 'Belarusian-language books', '1926 books', 'Printing in Belarus'),
	},
	{
		'slug': 'kniga-geografiia-belarusi',
		'filename': 'Arkadz Smolic - Hieahrafija Bielarusi 2nd edition cover (Wilno, 1922) - Klichau Museum.jpg',
		'author_wikitext': 'Arkadź Smolič (1891–1938)',
		'date_wikitext': '1922',
		'description_en': 'Front cover of the second revised edition of Belarusian geographer and statesman Arkadź Smolič\'s (1891–1938) landmark textbook "Geography of Belarus" ("Географія Беларусі", Vilna, 1922). Collection of the Klichau Local History Museum.',
		'description_be': 'Вокладка другога выдання знакамітай працы Аркадзя Смоліча «Географія Беларусі» (Вільня, 1922). Зборы Клічаўскага краязнаўчага музея.',
		'description_ru': 'Обложка второго издания знаменитого труда Аркадия Смолича «География Беларуси» (Вильно, 1922). Из собрания Кличевского краеведческого музея.',
		'categories': ('Arkadź Smolič', 'Belarusian-language books', '1922 books'),
	},
	{
		'slug': 'knga-nevjalchk-belaruska---maskosk-slonk',
		'filename': 'Maksim Harecki - Nievialicki bielaruska-maskouski slounik title page (Wilno, 1919) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Maksim Harecki (1893–1938)',
		'date_wikitext': '1919',
		'description_en': 'Title page of Maksim Harecki\'s (1893–1938) "Small Belarusian–Russian Dictionary" ("Невялічкі беларуска-маскоўскі слоўнік", Vilna, 1919). Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Тытульны аркуш «Невялічкага беларуска-маскоўскага слоўніка» Максіма Гарэцкага (Вільня, 1919). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Титульный лист «Небольшого белорусско-московского словаря» Максима Горецкого (Вильно, 1919). Из собрания Минского областного краеведческого музея.',
		'categories': ('Maksim Harecki', 'Belarusian-language books', '1919 books'),
	},
	{
		'slug': 'knga-dzed-zavala-3',
		'filename': 'Yadvihin Sh. - Dzied Zavala first edition cover (Wilno, Nasaj Niwy, 1910) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Yadvihin Sh. / Anton Liavicki (1869–1922)',
		'date_wikitext': '1910',
		'description_en': 'Front cover of the 1910 first edition of "Dzied Zavala" ("Дзед Завала") by Belarusian writer Yadvihin Sh. (Anton Liavicki, 1869–1922), published by "Nasha Niva" in Vilna. Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Вокладка першага выдання кнігі Ядвігіна Ш. «Дзед Завала» (Вільня, выданне «Нашай Нівы», 1910). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Обложка первого издания книги Ядвигина Ш. «Дед Завала» (Вильна, издание «Нашей Нивы», 1910). Из собрания Музея Максима Богдановича.',
		'categories': ('Belarusian-language books', 'Belarusian literature', 'Nasha Niva', '1910 books'),
	},
	{
		'slug': 'knga-dzed-zavala-2',
		'filename': 'Yadvihin Sh. - Dzied Zavala 2nd edition cover (Wilno, 1927) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Yadvihin Sh. / Anton Liavicki (1869–1922)',
		'date_wikitext': '1927',
		'description_en': 'Front cover of the 1927 Vilna second edition of Yadvihin Sh.\'s "Dzied Zavala" ("Дзед Завала"). Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Вокладка віленскага выдання 1927 года кнігі Ядвігіна Ш. «Дзед Завала». Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Обложка виленского издания 1927 года книги Ядвигина Ш. «Дед Завала». Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language books', 'Belarusian literature', '1927 books'),
	},
	{
		'slug': 'knga-vesnahod-2',
		'filename': 'Mikhas Charot - Viesnachod poetry collection cover (Minsk, 1926) - Hudzievichy Museum.jpg',
		'author_wikitext': 'Mikhas Charot (1896–1937)',
		'date_wikitext': '1926',
		'description_en': 'Front cover of Belarusian poet Mikhas Charot\'s (1896–1937) poetry collection "Viesnachod" ("Веснаход", Minsk: Belarusian State Publishing House, 1926). Collection of the Hudzievichy State Literary and Local History Museum.',
		'description_be': 'Вокладка зборніка Міхася Чарота «Веснаход» (Менск, Беларускае дзяржаўнае выдавецтва, 1926). Зборы Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Обложка сборника Михася Чарота «Веснаход» (Минск, Белорусское государственное издательство, 1926). Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('Belarusian-language books', 'Belarusian literature', '1926 books', 'Minsk'),
	},
	{
		'slug': 'knga-snapok-4',
		'filename': 'Albert Paulovich - Snapok 3rd edition cover (Wilno, 1929) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Albert Paulovich (1875–1951)',
		'date_wikitext': '1929',
		'description_en': 'Front cover of the third edition of Belarusian poet Albert Paulovich\'s (1875–1951) poetry collection "Snapok" ("Снапок", Vilna: Uł. Znamierowski Press, 1929). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Вокладка трэцяга выдання зборніка вершаў Альберта Паўловіча «Снапок» (Вільня, 1929). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Обложка третьего издания сборника стихов Альберта Павловича «Снопок» (Вильно, 1929). Из собрания Музея Максима Богдановича.',
		'categories': ('Belarusian-language books', 'Belarusian literature', '1929 books'),
	},
	{
		'slug': 'knga-cyzyk-ielaruski',
		'filename': 'Haljas Leucyk - Cyzyk Bielaruski title page (Wilno, 1912) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Haljaš Leŭčyk / Iłla Łaŭkovič (1880–1944)',
		'date_wikitext': '1912',
		'description_en': 'Title page of Belarusian poet Haljaš Leŭčyk\'s (1880–1944) Latin-alphabet poetry collection "Čyžyk Biełaruski" (Vilna: Drukarnia "Znicz", 1912). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Тытульны аркуш зборніка Гальяша Леўчыка «Čyžyk Biełaruski» (Вільня, 1912). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Титульный лист сборника Гальяша Левчика «Čyžyk Biełaruski» (Вильна, 1912). Из собрания Музея Максима Богдановича.',
		'categories': ('Belarusian-language books', 'Belarusian Latin alphabet', '1912 books'),
	},
	{
		'slug': 'knga-maja-lra',
		'filename': 'Kazimir Svajak - Maja lira poetry collection cover (Wilno, 1924) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Kazimir Svajak / Kanstancin Stapovič (1890–1926)',
		'date_wikitext': '1924',
		'description_en': 'Front cover of "Maja lira" ("Мая ліра", Vilna, 1924), the poetry collection of Belarusian Catholic priest and poet Kazimir Svajak (Kanstancin Stapovič, 1890–1926). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Вокладка зборніка вершаў Казіміра Сваяка (Канстанціна Стаповіча) «Мая ліра» (Вільня, 1924). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Обложка сборника стихов Казимира Сваяка (Константина Стаповича) «Моя лира» (Вильно, 1924). Из собрания Музея Максима Богдановича.',
		'categories': ('Belarusian-language books', 'Belarusian literature', '1924 books'),
	},
	{
		'slug': 'knga-elementarnaja-algebra-chastka--dlja-belaruskh-sjarednh-shkol',
		'filename': 'Andrey Kiselev translated by Anton Luckievic - Elemientarnaja alhiebra Part II cover (Wilno, 1922) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Andrey Kiselev (1852–1940); translated by Anton Łuckievič (1884–1942)',
		'date_wikitext': '1922',
		'description_en': 'Front cover of Part II of "Elementary Algebra for Belarusian Secondary Schools" ("Элемэнтарная альгэбра"), translated into Belarusian by Anton Łuckievič (1884–1942), published in Vilna in 1922. Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Вокладка падручніка «Элемэнтарная альгэбра» А. Кісялёва ў беларускім перакладзе Антона Луцкевіча (Вільня, 1922). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Обложка учебника «Элементарная алгебра» А. Киселёва в белорусском переводе Антона Луцкевича (Вильно, 1922). Из собрания Минского областного краеведческого музея.',
		'categories': ('Anton Luckievič', 'Belarusian-language books', '1922 books'),
		'anon_country': 'EU',
	},
	# --- 2. Historic Belarusian Calendars, Anthologies, Songbooks & Bibliography (15) ---
	{
		'slug': 'knga-zornik-nasaj-niwy',
		'filename': 'Zbornik Nasaj Niwy No. 1 Belarusian anthology cover (Wilno, 1912) - Hudzievichy Museum.jpg',
		'author_wikitext': 'Editorial office of "Nasha Niva"',
		'date_wikitext': '1912',
		'description_en': 'Front cover of "Zbornik \'Našaj Niwy\' No. 1" (Vilna, 1912), a Belarusian Latin-alphabet literary anthology published by the newspaper "Nasha Niva". Collection of the Hudzievichy State Literary and Local History Museum.',
		'description_be': 'Вокладка «Zbornika “Našaj Niwy” № 1» (Вільня, 1912). Зборы Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Обложка «Сборника “Нашей Нивы” № 1» (Вильна, 1912). Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('Nasha Niva', 'Belarusian-language books', 'Belarusian Latin alphabet', '1912 books'),
		'anon_country': 'BY',
	},
	{
		'slug': 'knga-belarusk-kalendar',
		'filename': 'Bielaruski Kalendar na 1913 hod cover (Wilno, 1913) - Hudzievichy Museum.jpg',
		'author_wikitext': 'Nasha Niva Publishing',
		'date_wikitext': '1913',
		'description_en': 'Illustrated Art Nouveau front cover of "Biełaruski Kalendar na 1913 hod" ("Беларускі каляндар на 1913 год", Vilna). Collection of the Hudzievichy State Literary and Local History Museum.',
		'description_be': 'Вокладка выдання «Беларускі каляндар на 1913 год» (Вільня). Зборы Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Обложка издания «Белорусский календарь на 1913 год» (Вильна). Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('Calendars of Belarus', 'Belarusian-language books', '1913 books'),
		'anon_country': 'BY',
	},
	{
		'slug': 'knga-belarusk-kalendar-3',
		'filename': 'Bielaruski Kalendar na 1914 hod Art Nouveau cover (Wilno, 1914) - Hudzievichy Museum.jpg',
		'author_wikitext': 'Belarusian Publishing Society',
		'date_wikitext': '1914',
		'description_en': 'Stylized pine-forest Art Nouveau cover of "Biełaruski Kalendar na 1914 hod" ("Беларускі каляндар на 1914 год", Vilna). Collection of the Hudzievichy State Literary and Local History Museum.',
		'description_be': 'Вокладка выдання «Беларускі каляндар на 1914 год» (Вільня). Зборы Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Обложка издания «Белорусский календарь на 1914 год» (Вильна). Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('Calendars of Belarus', 'Belarusian-language books', '1914 books'),
		'anon_country': 'BY',
	},
	{
		'slug': 'knga-elaruski-kalendar-hod-1915',
		'filename': 'Bielaruski Kalendar Hod 1915 Lacinka color cover (Wilno, 1914) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Nasha Niva Publishing',
		'date_wikitext': '1914',
		'description_en': 'Color front cover of the Belarusian Latin-alphabet "Biełaruski Kalendar, Hod 1915" (Vilna, 1914). Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Каляровая вокладка выдання «Biełaruski Kalendar, Hod 1915» (Вільня, 1914). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Цветная обложка издания «Biełaruski Kalendar, Hod 1915» (Вильна, 1914). Из собрания Минского областного краеведческого музея.',
		'categories': ('Calendars of Belarus', 'Belarusian Latin alphabet', '1914 books'),
		'anon_country': 'BY',
	},
	{
		'slug': 'knga-belarusk-kalendar-na-1917-god',
		'filename': 'Bielaruski Kalendar na 1917 hod red cover with Pahonia coat of arms (Wilno, 1916) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Belarusian Publishing Society',
		'date_wikitext': '1916',
		'description_en': 'Red front cover of "Biełaruski Kalendar na 1917 hod" ("Беларускі каляндар на 1917 год", Vilna, 1916) emblazoned with the historical Pahonia coat of arms. Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Чырвоная вокладка выдання «Беларускі каляндар на 1917 год» з гербам Пагоня (Вільня, 1916). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Красная обложка издания «Белорусский календарь на 1917 год» с гербом Погоня (Вильна, 1916). Из собрания Минского областного краеведческого музея.',
		'categories': ('Calendars of Belarus', 'Pahonia', 'Belarusian-language books', '1916 books'),
		'anon_country': 'BY',
	},
	{
		'slug': 'knga-kalendar-krynica-na-1921-hod',
		'filename': 'Kalendar Krynica na 1921 hod green cover (Wilno, 1920) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Krynica Publishing',
		'date_wikitext': '1920',
		'description_en': 'Green front cover of the Belarusian Latin-alphabet "Kalendar Krynica na 1921 hod" published in Vilna in 1920. Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Вокладка выдання «Kalendar Krynica na 1921 hod» (Вільня, 1920). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Обложка издания «Kalendar Krynica na 1921 hod» (Вильно, 1920). Из собрания Минского областного краеведческого музея.',
		'categories': ('Calendars of Belarus', 'Belarusian Latin alphabet', '1920 books'),
		'anon_country': 'EU',
	},
	{
		'slug': 'knga-belarusk-kalendar-na-1925-god',
		'filename': 'Bielaruski Kalendar na 1925 hod cover (Wilno, 1925) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Belarusian Publishing Society',
		'date_wikitext': '1925',
		'description_en': 'Front cover of "Biełaruski Kalendar na 1925 hod" ("Беларускі каляндар на 1925 год", Vilna, 1925). Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Вокладка выдання «Беларускі каляндар на 1925 год» (Вільня, 1925). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Обложка издания «Белорусский календарь на 1925 год» (Вильно, 1925). Из собрания Минского областного краеведческого музея.',
		'categories': ('Calendars of Belarus', 'Belarusian-language books', '1925 books'),
		'anon_country': 'EU',
	},
	{
		'slug': 'knga-belarusk-kalendar-na-1927-god',
		'filename': 'Bielaruski Kalendar na 1927 hod avant-garde color cover (Wilno, 1926) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Belarusian Publishing Society',
		'date_wikitext': '1926',
		'description_en': 'Polychrome avant-garde cover of "Biełaruski Kalendar na 1927 hod" ("Беларускі каляндар на 1927 год", Vilna, 1926). Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Каляровая авангардная вокладка выдання «Беларускі каляндар на 1927 год» (Вільня, 1926). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Цветная авангардная обложка издания «Белорусский календарь на 1927 год» (Вильно, 1926). Из собрания Минского областного краеведческого музея.',
		'categories': ('Calendars of Belarus', 'Belarusian-language books', '1926 books', 'Western Belarus'),
		'anon_country': 'EU',
	},
	{
		'slug': 'knga-belarusk-kalendar-na-1928-god',
		'filename': 'Bielaruski Kalendar na 1928 hod Belarusian School Society cover (Wilno, 1928) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Belarusian School Society (Таварыства Беларускай Школы)',
		'date_wikitext': '1928',
		'description_en': 'Front cover of "Biełaruski Kalendar na 1928 hod" ("Беларускі каляндар на 1928 год"), published by the Belarusian School Society (Таварыства Беларускай Школы) in Vilna. Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Вокладка выдання «Беларускі каляндар на 1928 год» Таварыства беларускай школы ў Вільні. Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Обложка издания «Белорусский календарь на 1928 год» Товарищества белорусской школы в Вильно. Из собрания Минского областного краеведческого музея.',
		'categories': ('Calendars of Belarus', 'Belarusian-language books', '1928 books', 'Western Belarus'),
		'anon_country': 'EU',
	},
	{
		'slug': 'knga-run-vesnahodu',
		'filename': 'Run Viesnachodu West Belarusian poets and writers anthology cover (Wilno, 1928) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Belarusian Publishing Society',
		'date_wikitext': '1928',
		'description_en': 'Front cover of "Ruń viesnachodu" ("Рунь веснаходу: зборнік твораў паэтаў і пісьменьнікаў Заходняй Беларусі", Vilna, 1928), an anthology of West Belarusian writers. Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Вокладка калектыўнага зборніка паэтаў і пісьменнікаў Заходняй Беларусі «Рунь веснаходу» (Вільня, 1928). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Обложка коллективного сборника поэтов и писателей Западной Беларуси «Рунь веснаходу» (Вильно, 1928). Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language books', 'Western Belarus', '1928 books'),
		'anon_country': 'EU',
	},
	{
		'slug': 'knga-scenchnija-tvori-boti-mkta-lapac-pakoji-u-najimi-chort--baba',
		'filename': 'Scenicnyja tvory Belarusian folk theatre plays cover (Wilno, 1927) - Minsk Regional Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1927',
		'description_en': 'Illustrated cover of "Belarusian Folk Theatre: Stage Plays" ("Сцэнічныя творы: Боты, Мікітаў Лапаць, Пакой у наймы, Чорт і Баба", Vilna, 1927). Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Вокладка выдання «Беларускі народны тэатр. Сцэнічныя творы» (Вільня, 1927). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Обложка издания «Белорусский народный театр. Сценические произведения» (Вильно, 1927). Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language books', '1927 books', 'Western Belarus'),
		'anon_country': 'EU',
	},
	{
		'slug': 'knga-ilaruski-piesiennik',
		'filename': 'Bielaruski piesiennik sheet music spread (1918) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1918',
		'description_en': 'Open musical score spread of the 1918 Belarusian Latin-alphabet songbook "Biełaruski piesiennik". Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Разгортка з нотамі беларускага спеўніка «Biełaruski piesiennik» (1918). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Разворот с нотами белорусского песенника «Biełaruski piesiennik» (1918). Из собрания Музея Максима Богдановича.',
		'categories': ('Belarusian-language books', 'Belarusian Latin alphabet', '1918 books'),
		'anon_country': 'BY',
	},
	{
		'slug': 'knga-belarusk-spenk-z-notam-vipusk-',
		'filename': 'Bielaruski spieunik z notami Issue 1 cover (Wilno, 1929) - Minsk Regional Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1929',
		'description_en': 'Front cover of "Biełaruski śpieŭnik z notami" ("Беларускі сьпеўнік з нотамі", Issue 1, Vilna, 1929). Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Вокладка выдання «Беларускі сьпеўнік з нотамі», выпуск 1 (Вільня, 1929). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Обложка издания «Белорусский песенник с нотами», выпуск 1 (Вильно, 1929). Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language books', '1929 books', 'Western Belarus'),
		'anon_country': 'EU',
	},
	{
		'slug': 'knga-letaps-belaruskaga-druku',
		'filename': 'Letapis bielaruskaha druku 1835-1916 bibliography cover (Minsk, Belarusian State Library, 1929) - Hudzievichy Museum.jpg',
		'author_wikitext': 'Belarusian State Library (Беларуская дзяржаўная бібліятэка)',
		'date_wikitext': '1929',
		'description_en': 'Front cover of "Chronicle of the Belarusian Press, Part II: Separate Editions in the Belarusian Language 1835–1916" ("Летапіс беларускага друку", Minsk: Belarusian State Library, 1929). Collection of the Hudzievichy State Literary and Local History Museum.',
		'description_be': 'Вокладка бібліяграфічнага выдання «Летапіс беларускага друку. Частка II: Асобныя выданьні на беларускай мове 1835–1916 гг.» (Менск, Беларуская дзяржаўная бібліятэка, 1929). Зборы Гудзевіцкага музея.',
		'description_ru': 'Обложка библиографического издания «Летопись белорусской печати. Часть II: Отдельные издания на белорусском языке 1835–1916 гг.» (Минск, 1929). Из собрания Гудевичского музея.',
		'categories': ('Belarusian-language books', 'Printing in Belarus', '1929 books', 'Minsk'),
		'anon_country': 'BY',
	},
	{
		'slug': 'knga-spravazdacha-ab-dzejalnasc-gomelskaga-garadzkoga-savetu-12-sklkannja',
		'filename': 'Report on the Activities of the Gomel City Council 12th Convocation cover (Gomel, 1930) - Hudzievichy Museum.jpg',
		'author_wikitext': 'Gomel City Council (Гомельскі гарадскі савет)',
		'date_wikitext': '1930',
		'description_en': 'Official BSSR municipal report cover "Report on the Activities of the Gomel City Council of the 12th Convocation" ("Справаздача аб дзеяльнасьці Гомельскага Гарадзкога Савету XII скліканьня", Gomel, 1930). Collection of the Hudzievichy State Literary and Local History Museum.',
		'description_be': 'Вокладка афіцыйнага выдання «Справаздача аб дзеяльнасьці Гомельскага гарадзкога савету XII скліканьня» (Гомель, 1930). Зборы Гудзевіцкага музея.',
		'description_ru': 'Обложка официального издания «Отчёт о деятельности Гомельского городского совета XII созыва» (Гомель, 1930). Из собрания Гудевичского музея.',
		'categories': ('Gomel', '1930 in Belarus', 'Belarusian-language books'),
		'official_exempt': True,
		'official_tag': 'PD-BY-exempt',
	},
	# --- 3. 1926 West Belarusian Newspapers ("Bielaruskaja Sprava" & "Narodnaja Sprava") (9) ---
	{
		'slug': 'gazeta-belaruskaja-sprava-2-ad-15-krasavka-1926-g',
		'filename': 'Bielaruskaja Sprava Hramada newspaper No. 2 front page (15 April 1926) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Editorial board of "Biełaruskaja sprava" (Wilno)',
		'date_wikitext': '1926-04-15',
		'description_en': 'Front page of the West Belarusian newspaper "Biełaruskaja sprava" ("Беларуская справа") No. 2 dated 15 April 1926, organ of the Belarusian Peasants\' and Workers\' Union (Hramada), published in Vilna. Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Першая старонка газеты «Беларуская справа» № 2 ад 15 красавіка 1926 года (Вільня). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Первая страница газеты «Беларуская справа» № 2 от 15 апреля 1926 года (Вильно). Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language newspapers', 'Western Belarus', '1926 in Belarus'),
		'clear_authors': True,
		'anon_country': 'EU',
	},
	{
		'slug': 'gazeta-belaruskaja-sprava-4-ad-23-krasavka-1926-g',
		'filename': 'Bielaruskaja Sprava Hramada newspaper No. 4 front page (23 April 1926) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Editorial board of "Biełaruskaja sprava" (Wilno)',
		'date_wikitext': '1926-04-23',
		'description_en': 'Front page of "Biełaruskaja sprava" ("Беларуская справа") No. 4 dated 23 April 1926, published in Vilna. Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Першая старонка газеты «Беларуская справа» № 4 ад 23 красавіка 1926 года (Вільня). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Первая страница газеты «Беларуская справа» № 4 от 23 апреля 1926 года (Вильно). Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language newspapers', 'Western Belarus', '1926 in Belarus'),
		'clear_authors': True,
		'anon_country': 'EU',
	},
	{
		'slug': 'gazeta-belaruskaja-sprava-5-ad-28-krasavka-1926-g',
		'filename': 'Bielaruskaja Sprava Hramada newspaper No. 5 front page (28 April 1926) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Editorial board of "Biełaruskaja sprava" (Wilno)',
		'date_wikitext': '1926-04-28',
		'description_en': 'Front page of "Biełaruskaja sprava" ("Беларуская справа") No. 5 dated 28 April 1926, published in Vilna. Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Першая старонка газеты «Беларуская справа» № 5 ад 28 красавіка 1926 года (Вільня). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Первая страница газеты «Беларуская справа» № 5 от 28 апреля 1926 года (Вильно). Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language newspapers', 'Western Belarus', '1926 in Belarus'),
		'clear_authors': True,
		'anon_country': 'EU',
	},
	{
		'slug': 'gazeta-belaruskaja-sprava-9-ad-19-maja-1926-g',
		'filename': 'Bielaruskaja Sprava Hramada newspaper No. 9 front page (19 May 1926) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Editorial board of "Biełaruskaja sprava" (Wilno)',
		'date_wikitext': '1926-05-19',
		'description_en': 'Front page of "Biełaruskaja sprava" ("Беларуская справа") No. 9 dated 19 May 1926, published in Vilna. Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Першая старонка газеты «Беларуская справа» № 9 ад 19 мая 1926 года (Вільня). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Первая страница газеты «Беларуская справа» № 9 от 19 мая 1926 года (Вильно). Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language newspapers', 'Western Belarus', '1926 in Belarus'),
		'clear_authors': True,
		'anon_country': 'EU',
	},
	{
		'slug': 'gazeta-belaruskaja-sprava-20-ad-26-chervenja-1926-g',
		'filename': 'Bielaruskaja Sprava Hramada newspaper No. 20 front page (26 June 1926) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Editorial board of "Biełaruskaja sprava" (Wilno)',
		'date_wikitext': '1926-06-26',
		'description_en': 'Front page of "Biełaruskaja sprava" ("Беларуская справа") No. 20 dated 26 June 1926, published in Vilna by Pyotr Miatla (1890–1938). Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Першая старонка газеты «Беларуская справа» № 20 ад 26 чэрвеня 1926 года (Вільня). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Первая страница газеты «Беларуская справа» № 20 от 26 июня 1926 года (Вильно). Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language newspapers', 'Western Belarus', '1926 in Belarus'),
		'clear_authors': True,
		'anon_country': 'EU',
	},
	{
		'slug': 'gazeta-narodnaja-sprava-2-ad-2-lpenja-1926-g',
		'filename': 'Narodnaja Sprava West Belarusian newspaper No. 2 front page (2 July 1926) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Editorial board of "Narodnaja sprava" (Wilno)',
		'date_wikitext': '1926-07-02',
		'description_en': 'Front page of "Narodnaja sprava" ("Народная справа") No. 2 dated 2 July 1926, West Belarusian Hramada newspaper published in Vilna. Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Першая старонка газеты «Народная справа» № 2 ад 2 ліпеня 1926 года (Вільня). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Первая страница газеты «Народная справа» № 2 от 2 июля 1926 года (Вильно). Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language newspapers', 'Western Belarus', '1926 in Belarus'),
		'clear_authors': True,
		'anon_country': 'EU',
	},
	{
		'slug': 'gazeta-narodnaja-sprava-2',
		'filename': 'Narodnaja Sprava West Belarusian newspaper 1926 front page issue A - Minsk Regional Museum.jpg',
		'author_wikitext': 'Editorial board of "Narodnaja sprava" (Wilno)',
		'date_wikitext': '1926',
		'description_en': 'Front page of a 1926 issue of the West Belarusian newspaper "Narodnaja sprava" ("Народная справа") published in Vilna. Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Першая старонка газеты «Народная справа» (Вільня, 1926). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Первая страница газеты «Народная справа» (Вильно, 1926). Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language newspapers', 'Western Belarus', '1926 in Belarus'),
		'clear_authors': True,
		'anon_country': 'EU',
	},
	{
		'slug': 'gazeta-narodnaja-sprava-6',
		'filename': 'Narodnaja Sprava West Belarusian newspaper 1926 front page issue B - Minsk Regional Museum.jpg',
		'author_wikitext': 'Editorial board of "Narodnaja sprava" (Wilno)',
		'date_wikitext': '1926',
		'description_en': 'Front page of a 1926 issue of the West Belarusian newspaper "Narodnaja sprava" ("Народная справа") published in Vilna. Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Першая старонка газеты «Народная справа» (Вільня, 1926). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Первая страница газеты «Народная справа» (Вильно, 1926). Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language newspapers', 'Western Belarus', '1926 in Belarus'),
		'clear_authors': True,
		'anon_country': 'EU',
	},
	{
		'slug': 'gazeta-narodnaja-sprava-7',
		'filename': 'Narodnaja Sprava West Belarusian newspaper 1926 front page issue C - Minsk Regional Museum.jpg',
		'author_wikitext': 'Editorial board of "Narodnaja sprava" (Wilno)',
		'date_wikitext': '1926',
		'description_en': 'Front page of a 1926 issue of the West Belarusian newspaper "Narodnaja sprava" ("Народная справа") published in Vilna. Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Першая старонка газеты «Народная справа» (Вільня, 1926). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Первая страница газеты «Народная справа» (Вильно, 1926). Из собрания Минского областного краеведческого музея.',
		'categories': ('Belarusian-language newspapers', 'Western Belarus', '1926 in Belarus'),
		'clear_authors': True,
		'anon_country': 'EU',
	},
	# --- 4. Art History, Regional History & European Literature Editions (11) ---
	{
		'slug': 'iskusstvo-marka-shagala',
		'filename': 'Abram Efros and Yakov Tugendkhold - The Art of Marc Chagall first monograph title page (Moscow, Helicon, 1918) - Vitebsk Museum.jpg',
		'author_wikitext': 'Abram Efros (1888–1954) and Yakov Tugendkhold (1882–1928)',
		'date_wikitext': '1918',
		'description_en': 'Title page of "The Art of Marc Chagall" ("Искусство Марка Шагала", Moscow: Helicon, 1918) by art critics Abram Efros (1888–1954) and Yakov Tugendkhold (1882–1928) — the first monograph ever published on Marc Chagall. Collection of the Vitebsk Regional Local History Museum.',
		'description_be': 'Тытульны аркуш першай манаграфіі пра Марка Шагала — «Искусство Марка Шагала» А. Эфраса і Я. Тугендхольда (Масква, «Гелікон», 1918). Зборы Віцебскага абласнога краязнаўчага музея.',
		'description_ru': 'Титульный лист первой монографии о Марке Шагале — «Искусство Марка Шагала» А. Эфроса и Я. Тугендхольда (Москва, «Геликон», 1918). Из собрания Витебского областного краеведческого музея.',
		'categories': ('Marc Chagall', '1918 books'),
	},
	{
		'slug': 'knga-muzeum-w-grodnie',
		'filename': 'Muzeum w Grodnie Rocznik II annual museum yearbook title page (Grodno, 1925) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'State Museum in Grodno (ed. Józef Jodkowski, 1890–1950)',
		'date_wikitext': '1925',
		'description_en': 'Title page of "Muzeum w Grodnie: Rocznik II za rok 1924" (Grodno, 1925), annual report of the State Museum in Hrodna. Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Тытульны аркуш штогодніка Гродзенскага дзяржаўнага музея «Muzeum w Grodnie: Rocznik II za rok 1924» (Гродна, 1925). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Титульный лист ежегодника Гродненского государственного музея «Muzeum w Grodnie: Rocznik II za rok 1924» (Гродно, 1925). Из собрания Музея Максима Богдановича.',
		'categories': ('Hrodna', '1925 books'),
		'anon_country': 'EU',
	},
	{
		'slug': 'knga-minskja-starina-trudi-minskago-cerkovnago-istoriko-arheologicheskago-komiteta-vipusk--ji-iz-za-russkago-jazika-chast-1-ja-na-rodine-belorussi',
		'filename': 'Alexander Zhirkevich - Minskaya Starina Issue 3 Part 1 cover (Vilna, 1911) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Alexander Zhirkevich (1857–1927)',
		'date_wikitext': '1911',
		'description_en': 'Front cover of "Minskaya Starina: Proceedings of the Minsk Church Historical and Archaeological Committee", Issue 3, Part 1 ("На родине Белоруссии", Vilna, 1911) by A. V. Zhirkevich (1857–1927). Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Вокладка выдання «Мінская даўніна» (выпуск 3, частка 1, Вільня, 1911) А. В. Жыркевіча. Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Обложка издания «Минская старина» (выпуск 3, часть 1, Вильна, 1911) А. В. Жиркевича. Из собрания Минского областного краеведческого музея.',
		'categories': ('Minsk', '1911 books', 'History of Belarus'),
	},
	{
		'slug': 'knga-minskja-starina-trudi-minskago-cerkovnago-istoriko-arheologicheskago-komiteta-vipusk--ji-iz-za-russkago-jazika-chast-2-ja-v-izgnani',
		'filename': 'Alexander Zhirkevich - Minskaya Starina Issue 3 Part 2 cover (Vilna, 1911) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Alexander Zhirkevich (1857–1927)',
		'date_wikitext': '1911',
		'description_en': 'Front cover of "Minskaya Starina", Issue 3, Part 2 ("В изгнании", Vilna, 1911) by A. V. Zhirkevich (1857–1927). Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Вокладка выдання «Мінская даўніна» (выпуск 3, частка 2, Вільня, 1911) А. В. Жыркевіча. Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Обложка издания «Минская старина» (выпуск 3, часть 2, Вильна, 1911) А. В. Жиркевича. Из собрания Минского областного краеведческого музея.',
		'categories': ('Minsk', '1911 books', 'History of Belarus'),
	},
	{
		'slug': 'knga-gloria-victis',
		'filename': 'Eliza Orzeszkowa - Gloria Victis Rok 1863 cover (Warsaw, 1930) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Eliza Orzeszkowa (1841–1910)',
		'date_wikitext': '1930',
		'description_en': 'Front cover of "Gloria Victis (Rok 1863)" by Eliza Orzeszkowa (1841–1910), Warsaw: Gebethner i Wolff (1930). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Вокладка выдання кнігі Элізы Ажэшкі «Gloria Victis (Rok 1863)» (Варшава, 1930). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Обложка издания книги Элизы Ожешко «Gloria Victis (Rok 1863)» (Варшава, 1930). Из собрания Музея Максима Богдановича.',
		'categories': ('Eliza Orzeszkowa', '1930 books'),
	},
	{
		'slug': 'knga-le-tolstoji-dlja-dzjaceji',
		'filename': 'Leo Tolstoy - Leu Talstoj dla dziaciej Belarusian edition cover (Wilno, 1928) - Minsk Regional Museum.jpg',
		'author_wikitext': 'Leo Tolstoy (1828–1910)',
		'date_wikitext': '1928',
		'description_en': 'Front cover of the Belarusian-language children\'s edition "Leo Tolstoy for Children" ("Леў Толстой для дзяцей", Vilna: B. Kleckin Belarusian Publishing House, 1928). Collection of the Minsk Regional Local History Museum.',
		'description_be': 'Вокладка беларускага выдання «Леў Толстой для дзяцей» (Вільня, 1928). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Обложка белорусского издания «Лев Толстой для детей» (Вильно, 1928). Из собрания Минского областного краеведческого музея.',
		'categories': ('Leo Tolstoy', 'Belarusian-language books', '1928 books'),
		'anon_country': 'EU',
	},
	{
		'slug': 'knga-adam-mickiewicz-i-ego-epoka',
		'filename': 'Stanislaw Szpotanski - Adam Mickiewicz i jego epoka Vol. 1 title page (Warsaw, 1921) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Stanisław Szpotański (1880–1936)',
		'date_wikitext': '1921',
		'description_en': 'Title page of "Adam Mickiewicz i jego epoka", Volume I, by Polish historian Stanisław Szpotański (1880–1936), Warsaw (1921). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Тытульны аркуш манаграфіі Станіслава Шпатанскага «Adam Mickiewicz i jego epoka», том 1 (Варшава, 1921). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Титульный лист монографии Станислава Шпотанского «Adam Mickiewicz i jego epoka», том 1 (Варшава, 1921). Из собрания Музея Максима Богдановича.',
		'categories': ('Adam Mickiewicz', '1921 books'),
	},
	{
		'slug': 'knga-pisma-estetyczno-krytyczne',
		'filename': 'Adam Mickiewicz - Pisma estetyczno-krytyczne title page (Krakow, 1924) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Adam Mickiewicz (1798–1855)',
		'date_wikitext': '1924',
		'description_en': 'Title page of Adam Mickiewicz\'s "Pisma estetyczno-krytyczne" (Kraków: Biblioteka Narodowa, 1924). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Тытульны аркуш выдання Адама Міцкевіча «Pisma estetyczno-krytyczne» (Кракаў, 1924). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Титульный лист издания Адама Мицкевича «Pisma estetyczno-krytyczne» (Краков, 1924). Из собрания Музея Максима Богдановича.',
		'categories': ('Adam Mickiewicz', '1924 books'),
	},
	{
		'slug': 'knga-rukovodstvo-fotografi',
		'filename': 'Guide for Beginners in Photography Art Nouveau title page (St. Petersburg, 1906) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1906',
		'description_en': 'Art Nouveau illustrated title page of "Guide for Beginners in Photography" ("Руководство для начинающихъ заниматься фотографіею", St. Petersburg, 1906). Collection of the Maksim Bahdanovich Museum.',
		'description_be': 'Тытульны аркуш выдання ў стылі мадэрн «Руководство для начинающих заниматься фотографией» (1906). Зборы Музея Максіма Багдановіча.',
		'description_ru': 'Титульный лист издания в стиле модерн «Руководство для начинающих заниматься фотографией» (1906). Из собрания Музея Максима Богдановича.',
		'categories': ('1906 books',),
		'anon_country': 'RU',
	},
	{
		'slug': 'kniga-gimnaziia-na-domu-vypusk-2-i',
		'filename': 'Gimnaziya na domu Issue 2 high-resolution Art Nouveau cover (1916) - Hlybokaye Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1916',
		'description_en': 'High-resolution Art Nouveau front cover of "Gymnasium at Home" ("Гимназія на дому", Issue 2, 1916). Collection of the Hlybokaye Historical and Ethnographic Museum.',
		'description_be': 'Вокладка выдання «Гімназія дома», выпуск 2 (1916). Зборы Глыбоцкага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Обложка издания «Гимназия на дому», выпуск 2 (1916). Из собрания Глубокского историко-этнографического музея.',
		'categories': ('1916 books',),
		'anon_country': 'RU',
	},
	{
		'slug': 'kniga-das-infanterie-regiment-graf-arfuss-17-im-weltkriege-1914-1918',
		'filename': 'Das Infanterie-Regiment Graf Barfuss Nr. 17 Eastern Front Belarus photo plate (1929) - Pastavy Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1929',
		'description_en': 'High-resolution World War I Eastern Front photographic plate from "Das Infanterie-Regiment \'Graf Barfuß\' Nr. 17 im Weltkriege 1914–1918" (Germany, 1929), showing wartime scenes around Pastavy and Lake Narach in Belarus. Collection of the Pastavy District Local History Museum.',
		'description_be': 'Фотаілюстрацыя Усходняга фронту з палкавой гісторыі 17-га пяхотнага палка «Граф Барфус» (Германія, 1929). Зборы Пастаўскага раённага краязнаўчага музея.',
		'description_ru': 'Фотоиллюстрация Восточного фронта из полковой истории 17-го пехотного полка «Граф Барфус» (Германия, 1929). Из собрания Поставского районного краеведческого музея.',
		'categories': ('Belarus in World War I', 'Eastern Front theatre of World War I', '1929 books'),
		'anon_country': 'EU',
	},
	# --- 5. 1916 WWI Russian Satirical Lubok Prints & Album (6) ---
	{
		'slug': 'kartinka-lubochnaja-horoshee-uteshene-posle-porazhenja',
		'filename': 'Nikolai Shakhovskoy - Good Consolation After Defeat WWI Russian color lubok (Petrograd, 1916) - Mogilev Regional Museum.jpg',
		'author_wikitext': 'Nikolai Shakhovskoy (1850–1923); text by Vasily Uspensky (1870–1916)',
		'date_wikitext': '1916',
		'description_en': 'World War I Russian color satirical lubok broadsheet "Good Consolation After Defeat" ("Хорошее утѣшенье послѣ пораженья", Petrograd, 1916) drawn by Nikolai Shakhovskoy (1850–1923) with text by Vasily Uspensky (1870–1916), printed at V. M. Shmigelsky\'s chromolithography. Collection of the E. R. Ramanau Mogilev Regional Museum of Local Lore.',
		'description_be': 'Каляровы сатырычны лубок часоў Першай сусветнай вайны «Хорошее утѣшенье послѣ пораженья» Мікалая Шахоўскага (Петраград, 1916). Зборы Магілёўскага абласнога краязнаўчага музея.',
		'description_ru': 'Цветной сатирический лубок Первой мировой войны «Хорошее утешенье после пораженья» Николая Шаховского и Василия Успенского (Петроград, 1916). Из собрания Могилёвского областного краеведческого музея.',
		'categories': ('Lubok', 'World War I propaganda'),
		'replace_authors': ['Nikolai Shakhovskoy', 'Vasily Uspensky'],
	},
	{
		'slug': 'kartinka-lubochnaja-poslednji-portret-tureckago-sultana',
		'filename': 'Nikolai Shakhovskoy - Last Portrait of the Turkish Sultan WWI Russian color lubok (Petrograd, 1916) - Mogilev Regional Museum.jpg',
		'author_wikitext': 'Nikolai Shakhovskoy (1850–1923); text by Vasily Uspensky (1870–1916)',
		'date_wikitext': '1916',
		'description_en': 'World War I Russian color satirical lubok broadsheet "The Last Portrait of the Turkish Sultan" ("Послѣдній портретъ турецкаго султана", Petrograd, 1916) by Nikolai Shakhovskoy (1850–1923) and Vasily Uspensky (1870–1916). Collection of the E. R. Ramanau Mogilev Regional Museum of Local Lore.',
		'description_be': 'Каляровы сатырычны лубок Першай сусветнай вайны «Послѣдній портретъ турецкаго султана» (Петраград, 1916). Зборы Магілёўскага абласнога краязнаўчага музея.',
		'description_ru': 'Цветной сатирический лубок Первой мировой войны «Последний портрет турецкого султана» Николая Шаховского и Василия Успенского (Петроград, 1916). Из собрания Могилёвского областного краеведческого музея.',
		'categories': ('Lubok', 'World War I propaganda'),
		'replace_authors': ['Nikolai Shakhovskoy', 'Vasily Uspensky'],
	},
	{
		'slug': 'kartinka-lubochnaja-u-etogo-popugaja-golova-pustaja',
		'filename': 'Nikolai Shakhovskoy - This Parrot Has an Empty Head WWI Russian color lubok (Petrograd, 1916) - Mogilev Regional Museum.jpg',
		'author_wikitext': 'Nikolai Shakhovskoy (1850–1923); text by Vasily Uspensky (1870–1916)',
		'date_wikitext': '1916',
		'description_en': 'World War I Russian color satirical lubok broadsheet "This Parrot Has an Empty Head" ("У этого попугая голова пустая", Petrograd, 1916) by Nikolai Shakhovskoy (1850–1923) and Vasily Uspensky (1870–1916). Collection of the E. R. Ramanau Mogilev Regional Museum of Local Lore.',
		'description_be': 'Каляровы сатырычны лубок Першай сусветнай вайны «У этого попугая голова пустая» (Петраград, 1916). Зборы Магілёўскага абласнога краязнаўчага музея.',
		'description_ru': 'Цветной сатирический лубок Первой мировой войны «У этого попугая голова пустая» Николая Шаховского и Василия Успенского (Петроград, 1916). Из собрания Могилёвского областного краеведческого музея.',
		'categories': ('Lubok', 'World War I propaganda'),
		'replace_authors': ['Nikolai Shakhovskoy', 'Vasily Uspensky'],
	},
	{
		'slug': 'kartinka-lubochnaja-golodnaja-svinja',
		'filename': 'Nikolai Shakhovskoy - Hungry Pig WWI Russian color lubok (Petrograd, 1916) - Mogilev Regional Museum.jpg',
		'author_wikitext': 'Nikolai Shakhovskoy (1850–1923); text by Vasily Uspensky (1870–1916)',
		'date_wikitext': '1916',
		'description_en': 'World War I Russian color satirical lubok broadsheet "Hungry Pig" ("Голодная свинья", Petrograd, 1916) by Nikolai Shakhovskoy (1850–1923) and Vasily Uspensky (1870–1916). Collection of the E. R. Ramanau Mogilev Regional Museum of Local Lore.',
		'description_be': 'Каляровы сатырычны лубок Першай сусветнай вайны «Голодная свинья» (Петраград, 1916). Зборы Магілёўскага абласнога краязнаўчага музея.',
		'description_ru': 'Цветной сатирический лубок Первой мировой войны «Голодная свинья» Николая Шаховского и Василия Успенского (Петроград, 1916). Из собрания Могилёвского областного краеведческого музея.',
		'categories': ('Lubok', 'World War I propaganda'),
		'replace_authors': ['Nikolai Shakhovskoy', 'Vasily Uspensky'],
	},
	{
		'slug': 'kartinka-lubochnaja-vaska-kot-prusskji---vrag-russkji',
		'filename': 'Nikolai Shakhovskoy - Vaska the Prussian Cat WWI Russian color lubok (Petrograd, 1916) - Mogilev Regional Museum.jpg',
		'author_wikitext': 'Nikolai Shakhovskoy (1850–1923); text by Vasily Uspensky (1870–1916)',
		'date_wikitext': '1916',
		'description_en': 'World War I Russian color satirical lubok broadsheet "Vaska the Prussian Cat — Russian Foe" ("Васька котъ Прусскій — врагъ русскій", Petrograd, 1916) by Nikolai Shakhovskoy (1850–1923) and Vasily Uspensky (1870–1916). Collection of the E. R. Ramanau Mogilev Regional Museum of Local Lore.',
		'description_be': 'Каляровы сатырычны лубок Першай сусветнай вайны «Васька котъ Прусскій — врагъ русскій» (Петраград, 1916). Зборы Магілёўскага абласнога краязнаўчага музея.',
		'description_ru': 'Цветной сатирический лубок Первой мировой войны «Васька кот Прусский — враг русский» Николая Шаховского и Василия Успенского (Петроград, 1916). Из собрания Могилёвского областного краеведческого музея.',
		'categories': ('Lubok', 'World War I propaganda'),
		'replace_authors': ['Nikolai Shakhovskoy', 'Vasily Uspensky'],
	},
	{
		'slug': 'albom-kniga-zverstva-protivnika',
		'filename': 'Frants Kublitsky-Piottukh - Enemy Atrocities WWI illustrated album cover (Petrograd, 1916) - Mogilev Regional Museum.jpg',
		'author_wikitext': 'Frants Kublitsky-Piottukh (1860–1920)',
		'date_wikitext': '1916',
		'description_en': 'Front cover of the 1916 Petrograd World War I documentary album "Atrocities of the Enemy" ("Звѣрства противника", Skobelev Committee, 1916) compiled by Lt. Gen. Frants Kublitsky-Piottukh (1860–1920). Collection of the E. R. Ramanau Mogilev Regional Museum of Local Lore.',
		'description_be': 'Вокладка дакументальнага альбома Першай сусветнай вайны «Зверствы праціўніка» (Петраград, 1916). Зборы Магілёўскага абласнога краязнаўчага музея.',
		'description_ru': 'Обложка документального альбома Первой мировой войны «Зверства противника» Ф. Ф. Кублицкого-Пиоттуха (Петроград, 1916). Из собрания Могилёвского областного краеведческого музея.',
		'categories': ('World War I propaganda', '1916 books'),
	},
]


def main() -> None:
	'''Dry-run verify or upload Batch 35 (67 pre-1931 Belarusian books, calendars, newspapers, and WWI lubok prints).'''
	dry_run = '--dry-run' in sys.argv
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		commons_site.login()

	receipts_path = Path('batch35_receipts.json')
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
		raise RuntimeError(f'Invalid categories in Batch 35: {bad_cats}')

	base_dir = Path('downloads/batch35_press_books')
	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for idx, spec in enumerate(ITEMS, start=1):
		slug = spec['slug']
		fname = spec['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate filename in Batch 35: {fname}')
		seen_filenames.add(fname)

		if not dry_run and slug in done_slugs:
			print(f'[{idx}/{total}] Already done: {slug}', flush=True)
			continue

		raw = dict(json.loads((base_dir / f'{slug}.json').read_text(encoding='utf-8')))
		if spec.get('clear_authors'):
			raw['Authors'] = []
		if spec.get('replace_authors'):
			raw['Authors'] = list(spec['replace_authors'])
		if spec.get('extra_authors'):
			raw['Authors'] = list(raw.get('Authors') or []) + list(spec['extra_authors'])
		rec = parse_exhibit_json(raw)

		local_img = base_dir / f'{slug}.jpg'
		img_bytes = local_img.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()

		decision = evaluate_rights(
			rec,
			visual_2d_verified=True,
			author_death_years=DEATH_YEARS,
			allow_anonymous_override=bool(spec.get('allow_anon', False)),
			is_belarus_official_exempt=bool(spec.get('official_exempt', False)),
			official_exempt_tag=str(spec.get('official_tag', 'PD-BY-exempt')),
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

		summary = f'Upload public domain pre-1931 Belarusian book/press/print from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
		print(f'BATCH 35 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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

	print(f'BATCH 35 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)
	if bad or redlinks:
		raise SystemExit(1)


if __name__ == '__main__':
	main()
