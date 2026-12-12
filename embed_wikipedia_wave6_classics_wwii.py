'''Embed Batches 34-37 Belarusian literary classics, Tatar Kitabs, Znamenny manuscripts, NAMB art & WWII artifacts across 7 Wikipedia languages.

Covers 83 articles across `be` (22), `be-tarask` (18), `ru` (18), `en` (10),
`pl` (9), `uk` (4), and `de` (2) — the majority of which previously had zero
illustrations. Includes `--dry-run` anchor verification and idempotency via
`wikipedia_wave6_receipts.json`.
'''

import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR


EDITS: list[dict[str, Any]] = [
	# --- 1. Maksim Bahdanovich "Vianok" (1913 & 1927) ---
	{
		'lang': 'be',
		'title': 'Вянок (зборнік)',
		'anchor': '== Першае выданне ==',
		'section_title': '',
		'files': [
			(
				'Maksim Bahdanovich - Vianok 1913 first edition ornamented cover (Vilna, Martin Kukhta press) - Maksim Bahdanovich Museum.jpg',
				'Вокладка першага выдання зборніка Максіма Багдановіча «Вянок» (Вільня, друкарня Марціна Кухты, 1913)',
			),
			(
				'Maksim Bahdanovich - Vianok 1913 first edition title page (Vilna, Martin Kukhta press) - Dziatlava Museum.jpg',
				'Тытульны аркуш першага выдання «Вянка» (Вільня, 1913)',
			),
			(
				'Maksim Bahdanovich - Vianok second edition color cover (Wilno, B. Kleckin press, 1927) - Hudzievichy Museum.jpg',
				'Вокладка другога выдання «Вянка» (Вільня, выдавецтва Б. Клецкіна, 1927)',
			),
		],
		'summary': 'Дададзена галерэя першага (1913) і другога (1927) выданняў «Вянка» Максіма Багдановіча (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Вянок (зборнік)',
		'anchor': '== Крыніцы ==',
		'section_title': '',
		'files': [
			(
				'Maksim Bahdanovich - Vianok 1913 first edition ornamented cover (Vilna, Martin Kukhta press) - Maksim Bahdanovich Museum.jpg',
				'Вокладка першага выданьня «Вянка» Максіма Багдановіча (Вільня, друкарня Марціна Кухты, 1913)',
			),
			(
				'Maksim Bahdanovich - Vianok 1913 first edition title page (Vilna, Martin Kukhta press) - Dziatlava Museum.jpg',
				'Тытульны аркуш першага выданьня «Вянка» (Вільня, 1913)',
			),
			(
				'Maksim Bahdanovich - Vianok second edition color cover (Wilno, B. Kleckin press, 1927) - Hudzievichy Museum.jpg',
				'Вокладка другога выданьня «Вянка» (Вільня, 1927)',
			),
		],
		'summary': 'Дададзена галерэя выданьняў «Вянка» 1913 і 1927 гадоў з музэяў Беларусі (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Maksim Bahdanovich',
		'anchor': '== Literary work ==',
		'section_title': '',
		'files': [
			(
				'Maksim Bahdanovich - Vianok 1913 first edition ornamented cover (Vilna, Martin Kukhta press) - Maksim Bahdanovich Museum.jpg',
				'Cover of the 1913 first edition of Maksim Bahdanovich\'s poetry collection "Vianok" (Vilna, Martin Kukhta press)',
			),
			(
				'Maksim Bahdanovich - Tvory Vol. 1 Academic Library of Belarusian Writers title page (Minsk, Inbelkult, 1927) - Maksim Bahdanovich Museum.jpg',
				'Title page of the 1927 Inbelkult collected works of Maksim Bahdanovich (Minsk)',
			),
		],
		'summary': 'Add 1913 first edition of Vianok and 1927 Inbelkult edition from Belarusian museums (dkmf.by)',
	},
	# --- 2. Branislau Taraskievic "Bielaruskaja hramatyka dla skol" & Taraskievica ---
	{
		'lang': 'be',
		'title': 'Беларуская граматыка для школ',
		'anchor': '== Выданні ==',
		'section_title': '',
		'files': [
			(
				'Branislau Taraskievic - Bielaruskaja hramatyka dla skol cover (Wilno, 1919) - Hudzievichy Museum.jpg',
				'Вокладка «Беларускай граматыкі для школ» Браніслава Тарашкевіча (Вільня, 1919)',
			),
			(
				'Branislau Taraskievic - Bielaruskaja hramatyka dla skol 5th edition lesson page (Wilno, 1929) - Maksim Bahdanovich Museum.jpg',
				'Старонка пятага выдання «Беларускай граматыкі для школ» (Вільня, 1929)',
			),
		],
		'summary': 'Дададзены вокладка выдання 1919 года і старонка пятага выдання 1929 года (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Тарашкевіца',
		'anchor': '== Гісторыя ==',
		'section_title': '',
		'files': [
			(
				'Branislau Taraskievic - Bielaruskaja hramatyka dla skol cover (Wilno, 1919) - Hudzievichy Museum.jpg',
				'«Беларуская граматыка для школ» Браніслава Тарашкевіча (Вільня, 1919)',
			),
		],
		'summary': 'Дададзена вокладка «Беларускай граматыкі для школ» 1919 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Беларускі клясычны правапіс',
		'anchor': '== Гісторыя ==',
		'section_title': '',
		'files': [
			(
				'Branislau Taraskievic - Bielaruskaja hramatyka dla skol cover (Wilno, 1919) - Hudzievichy Museum.jpg',
				'Вокладка «Беларускай граматыкі для школ» Браніслава Тарашкевіча (Вільня, 1919)',
			),
		],
		'summary': 'Дададзена вокладка «Беларускай граматыкі для школ» Браніслава Тарашкевіча 1919 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Тарашкевица',
		'anchor': '== История ==',
		'section_title': '',
		'files': [
			(
				'Branislau Taraskievic - Bielaruskaja hramatyka dla skol cover (Wilno, 1919) - Hudzievichy Museum.jpg',
				'Обложка «Белорусской грамматики для школ» Бронислава Тарашкевича (Вильно, 1919)',
			),
		],
		'summary': 'Добавлена обложка «Белорусской грамматики для школ» Бронислава Тарашкевича 1919 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Taraszkiewica',
		'anchor': '== Taraszkiewica a inne warianty ==',
		'section_title': '',
		'files': [
			(
				'Branislau Taraskievic - Bielaruskaja hramatyka dla skol cover (Wilno, 1919) - Hudzievichy Museum.jpg',
				'Okładka „Biełaruskiej hramatyki dla škoł” Bronisława Taraszkiewicza (Wilno, 1919)',
			),
		],
		'summary': 'Dodano okładkę gramatyki białoruskiej Bronisława Taraszkiewicza z 1919 r. (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Taraškievica',
		'anchor': '==History==',
		'section_title': '',
		'files': [
			(
				'Branislau Taraskievic - Bielaruskaja hramatyka dla skol cover (Wilno, 1919) - Hudzievichy Museum.jpg',
				'Cover of Branisłaŭ Taraškievič\'s "Biełaruskaja hramatyka dla škoł" (Vilna, 1919)',
			),
		],
		'summary': 'Add 1919 cover of Branislau Taraskievic Belarusian Grammar for Schools (dkmf.by)',
	},
	# --- 3. Yanka Kupala: "Zalejka" (1908) & "Paulinka" (1927) ---
	{
		'lang': 'be',
		'title': 'Жалейка (зборнік)',
		'anchor': '== Выданне ==',
		'section_title': '',
		'files': [
			(
				'Yanka Kupala - Zalejka first edition cover (St. Petersburg, Zahlanie sonca i u nasa vakonca, 1908) - Minsk Regional Museum.jpg',
				'Вокладка першага выдання зборніка Янкі Купалы «Жалейка» (Санкт-Пецярбург, суполка «Загляне сонца і ў наша ваконца», 1908)',
			),
		],
		'summary': 'Дададзена вокладка першага выдання «Жалейкі» Янкі Купалы 1908 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Жалейка (зборнік)',
		'anchor': '== Крытычныя водгукі ==',
		'section_title': '',
		'files': [
			(
				'Yanka Kupala - Zalejka first edition cover (St. Petersburg, Zahlanie sonca i u nasa vakonca, 1908) - Minsk Regional Museum.jpg',
				'Вокладка першага выданьня зборніка Янкі Купалы «Жалейка» (Санкт-Пецярбург, 1908)',
			),
		],
		'summary': 'Дададзена вокладка першага выданьня «Жалейкі» 1908 году (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Żalejka',
		'anchor': '== Charakterystyka ==',
		'section_title': '',
		'files': [
			(
				'Yanka Kupala - Zalejka first edition cover (St. Petersburg, Zahlanie sonca i u nasa vakonca, 1908) - Minsk Regional Museum.jpg',
				'Okładka pierwszego wydania tomiku „Żalejka” Janki Kupały (Petersburg, 1908)',
			),
		],
		'summary': 'Dodano okładkę pierwszego wydania tomiku Żalejka z 1908 r. (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Паўлінка',
		'anchor': '== Гісторыя стварэння ==',
		'section_title': '',
		'files': [
			(
				'Yanka Kupala - Paulinka 2nd edition cover (Wilno, P. Miatla, 1927) - Minsk Regional Museum.jpg',
				'Вокладка віленскага выдання камедыі Янкі Купалы «Паўлінка» (1927)',
			),
		],
		'summary': 'Дададзена вокладка віленскага выдання «Паўлінкі» 1927 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Паўлінка (п’еса)',
		'anchor': '== Сцэнічная гісторыя ==',
		'section_title': '',
		'files': [
			(
				'Yanka Kupala - Paulinka 2nd edition cover (Wilno, P. Miatla, 1927) - Minsk Regional Museum.jpg',
				'Вокладка віленскага выданьня «Паўлінкі» Янкі Купалы (1927)',
			),
		],
		'summary': 'Дададзена вокладка віленскага выданьня «Паўлінкі» 1927 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Павлинка (пьеса)',
		'anchor': '== История создания ==',
		'section_title': '',
		'files': [
			(
				'Yanka Kupala - Paulinka 2nd edition cover (Wilno, P. Miatla, 1927) - Minsk Regional Museum.jpg',
				'Обложка виленского издания комедии Янки Купалы «Павлинка» (1927)',
			),
		],
		'summary': 'Добавлена обложка виленского издания «Павлинки» 1927 года (dkmf.by)',
	},
	# --- 4. Francisak Bahusevic "Dudka bielaruskaja" & "Smyk Bielaruski" ---
	{
		'lang': 'be',
		'title': 'Дудка беларуская',
		'anchor': '== Гісторыя выдання ==',
		'section_title': '',
		'files': [
			(
				'Francisak Bahusevic - Dudka bielaruskaja cover (Wilno, 1921) - Hudzievichy Museum.jpg',
				'Вокладка віленскага выдання «Дудкі беларускай» Францішка Багушэвіча (1921)',
			),
		],
		'summary': 'Дададзена вокладка віленскага выдання «Дудкі беларускай» 1921 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Дудка беларуская',
		'anchor': '== Значэньне ў беларускай літаратуры ==',
		'section_title': '',
		'files': [
			(
				'Francisak Bahusevic - Dudka bielaruskaja cover (Wilno, 1921) - Hudzievichy Museum.jpg',
				'Вокладка віленскага выданьня «Дудкі беларускай» Францішка Багушэвіча (1921)',
			),
		],
		'summary': 'Дададзена вокладка віленскага выданьня «Дудкі беларускай» 1921 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Дудка белорусская',
		'anchor': '== Публикация ==',
		'section_title': '',
		'files': [
			(
				'Francisak Bahusevic - Dudka bielaruskaja cover (Wilno, 1921) - Hudzievichy Museum.jpg',
				'Обложка виленского издания «Дудки белорусской» Францишка Богушевича (1921)',
			),
		],
		'summary': 'Добавлена обложка виленского издания «Дудки белорусской» 1921 года (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Смык беларускі',
		'anchor': '== Прадмова да зборніка ==',
		'section_title': '',
		'files': [
			(
				'Francisak Bahusevic - Smyk Bielaruski Lacinka edition cover (1918) - Hudzievichy Museum.jpg',
				'Вокладка выдання «Смыка беларускага» лацінкай (1918)',
			),
			(
				'Francisak Bahusevic - Smyk Bielaruski with portrait by Jazep Drazdovic cover (Wilno, 1930) - Maksim Bahdanovich Museum.jpg',
				'Вокладка віленскага выдання «Смыка беларускага» з партрэтам Францішка Багушэвіча працы Язэпа Драздовіча (1930)',
			),
		],
		'summary': 'Дададзены вокладкі выданняў «Смыка беларускага» 1918 і 1930 гадоў (dkmf.by)',
	},
	# --- 5. Vintsent Dunin-Martsinkyevich "Hapon" & "Pan Tadeusz" ---
	{
		'lang': 'be',
		'title': 'Гапон (паэма)',
		'anchor': '== Кароткі змест ==',
		'section_title': '',
		'files': [
			(
				'Vintsent Dunin-Martsinkyevich - Hapon Belarusian Lacinka edition cover (St. Petersburg, 1908) - Maksim Bahdanovich Museum.jpg',
				'Вокладка пецярбургскага выдання паэмы «Гапон» Вінцэнта Дуніна-Марцінкевіча лацінкай (1908)',
			),
		],
		'summary': 'Дададзена вокладка выдання паэмы «Гапон» 1908 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Гапон',
		'anchor': '== Выданьні ==',
		'section_title': '',
		'files': [
			(
				'Vintsent Dunin-Martsinkyevich - Hapon Belarusian Lacinka edition cover (St. Petersburg, 1908) - Maksim Bahdanovich Museum.jpg',
				'Вокладка выданьня паэмы «Гапон» Вінцэнта Дуніна-Марцінкевіча лацінкай (Санкт-Пецярбург, 1908)',
			),
		],
		'summary': 'Дададзена вокладка выданьня паэмы «Гапон» 1908 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Дунин-Марцинкевич, Викентий Иванович',
		'anchor': '== Творчество ==',
		'section_title': '',
		'files': [
			(
				'Vintsent Dunin-Martsinkyevich - Hapon Belarusian Lacinka edition cover (St. Petersburg, 1908) - Maksim Bahdanovich Museum.jpg',
				'Обложка издания поэмы В. Дунина-Марцинкевича «Гапон» (Санкт-Петербург, 1908)',
			),
			(
				'Adam Mickiewicz translated by Vintsent Dunin-Martsinkyevich - Pan Tadeusz in Belarusian Lacinka title page (St. Petersburg, 1908) - Maksim Bahdanovich Museum.jpg',
				'Титульный лист перевода «Пана Тадеуша» В. Дуниным-Марцинкевичем на белорусский язык (1908)',
			),
		],
		'summary': 'Добавлены обложки изданий В. Дунина-Марцинкевича 1908 года (dkmf.by)',
	},
	# --- 6. Vaclau Lastouski "Historyja bielaruskaj (kryuskaj) knihi" (1926) ---
	{
		'lang': 'be',
		'title': 'Гісторыя беларускай (крыўскай) кнігі',
		'anchor': '== Афармленне ==',
		'section_title': '',
		'files': [
			(
				'Vaclau Lastouski - Historyja bielaruskaj kryuskaj knihi ornamented cover (Kaunas, 1926) - Miadziel Museum.jpg',
				'Вокладка выдання «Гісторыя беларускай (крыўскай) кнігі» Вацлава Ластоўскага (Коўна, 1926)',
			),
		],
		'summary': 'Дададзена вокладка «Гісторыі беларускай (крыўскай) кнігі» 1926 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Гісторыя беларускай (крыўскай) кнігі',
		'anchor': '== Афармленьне ==',
		'section_title': '',
		'files': [
			(
				'Vaclau Lastouski - Historyja bielaruskaj kryuskaj knihi ornamented cover (Kaunas, 1926) - Miadziel Museum.jpg',
				'Вокладка выданьня «Гісторыя беларускай (крыўскай) кнігі» Вацлава Ластоўскага (Коўна, 1926)',
			),
		],
		'summary': 'Дададзена вокладка «Гісторыі беларускай (крыўскай) кнігі» 1926 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Ластовский, Вацлав Устинович',
		'anchor': '=== Белорусское национальное движение ===',
		'section_title': '',
		'files': [
			(
				'Vaclau Lastouski - Historyja bielaruskaj kryuskaj knihi ornamented cover (Kaunas, 1926) - Miadziel Museum.jpg',
				'Обложка фундаментального труда В. Ластовского «История белорусской (кривской) книги» (Каунас, 1926)',
			),
		],
		'summary': 'Добавлена обложка «Истории белорусской (кривской) книги» В. Ластовского 1926 года (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Vatslaw Lastowski',
		'anchor': '== Life in Lithuania and relocation to Soviet Belarus ==',
		'section_title': '',
		'files': [
			(
				'Vaclau Lastouski - Historyja bielaruskaj kryuskaj knihi ornamented cover (Kaunas, 1926) - Miadziel Museum.jpg',
				'Cover of Vacłaŭ Łastoŭski\'s "History of the Belarusian (Kryvian) Book" (Kaunas, 1926)',
			),
		],
		'summary': 'Add 1926 cover of History of the Belarusian Book by Vaclau Lastouski (dkmf.by)',
	},
	# --- 7. Arkadz Smolic "Hieahrafija Bielarusi" (1922) ---
	{
		'lang': 'be-tarask',
		'title': 'Аркадзь Смоліч',
		'anchor': '== Дзейнасьць палітычная ==',
		'section_title': '',
		'files': [
			(
				'Arkadz Smolic - Hieahrafija Bielarusi 2nd edition cover (Wilno, 1922) - Klichau Museum.jpg',
				'Вокладка другога выданьня «Геаграфіі Беларусі» Аркадзя Смоліча (Вільня, 1922)',
			),
		],
		'summary': 'Дададзена вокладка «Геаграфіі Беларусі» Аркадзя Смоліча 1922 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Смолич, Аркадий Антонович',
		'anchor': '== Научные труды ==',
		'section_title': '',
		'files': [
			(
				'Arkadz Smolic - Hieahrafija Bielarusi 2nd edition cover (Wilno, 1922) - Klichau Museum.jpg',
				'Обложка второго издания «Географии Беларуси» Аркадия Смолича (Вильно, 1922)',
			),
		],
		'summary': 'Добавлена обложка «Географии Беларуси» А. Смолича 1922 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Arkadź Smolicz',
		'anchor': '== Publikacje ==',
		'section_title': '',
		'files': [
			(
				'Arkadz Smolic - Hieahrafija Bielarusi 2nd edition cover (Wilno, 1922) - Klichau Museum.jpg',
				'Okładka drugiego wydania „Geografii Białorusi” Arkadzia Smolicza (Wilno, 1922)',
			),
		],
		'summary': 'Dodano okładkę Geografii Białorusi A. Smolicza z 1922 r. (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Arkadź Smolič',
		'anchor': '== Involvement in the Belarusian independence movement ==',
		'section_title': '',
		'files': [
			(
				'Arkadz Smolic - Hieahrafija Bielarusi 2nd edition cover (Wilno, 1922) - Klichau Museum.jpg',
				'Cover of the second edition of Arkadź Smolič\'s "Geography of Belarus" (Vilna, 1922)',
			),
		],
		'summary': 'Add 1922 cover of Geography of Belarus by Arkadz Smolic (dkmf.by)',
	},
	# --- 8. Abram Efros & Yakov Tugendkhold "The Art of Marc Chagall" (1918) ---
	{
		'lang': 'ru',
		'title': 'Эфрос, Абрам Маркович',
		'anchor': '== Труды ==',
		'section_title': '',
		'files': [
			(
				'Abram Efros and Yakov Tugendkhold - The Art of Marc Chagall first monograph title page (Moscow, Helicon, 1918) - Vitebsk Museum.jpg',
				'Титульный лист первой монографии о Марке Шагале — «Искусство Марка Шагала» А. Эфроса и Я. Тугендхольда (Москва, «Геликон», 1918)',
			),
		],
		'summary': 'Добавлен титульный лист книги «Искусство Марка Шагала» 1918 года (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Тугендхольд, Яков Александрович',
		'anchor': '== Библиография ==',
		'section_title': '',
		'files': [
			(
				'Abram Efros and Yakov Tugendkhold - The Art of Marc Chagall first monograph title page (Moscow, Helicon, 1918) - Vitebsk Museum.jpg',
				'Титульный лист книги А. Эфроса и Я. Тугендхольда «Искусство Марка Шагала» (Москва, 1918)',
			),
		],
		'summary': 'Добавлен титульный лист монографии «Искусство Марка Шагала» 1918 года (dkmf.by)',
	},
	# --- 9. Belarusian Lipka Tatar Kitabs & Illuminated Hamail (Batch 34) ---
	{
		'lang': 'be',
		'title': 'Кітабы',
		'anchor': '== Змест і форма ==',
		'section_title': '',
		'files': [
			(
				'Belarusian Lipka Tatar manuscript Kitab in Belarusian Arabic script (c. 1830) - Navahrudak Museum.jpg',
				'Разгортка беларуска-татарскага рукапіснага Кітаба (каля 1830, Навагрудскі гісторыка-краязнаўчы музей)',
			),
			(
				'Belarusian Lipka Tatar manuscript Kitab open spread (c. 1850) - Hrodna Museum of the History of Religion.jpg',
				'Разгортка рукапіснага Кітаба сярэдзіны XIX ст. (Гродзенскі дзяржаўны музей гісторыі рэлігіі)',
			),
		],
		'summary': 'Дададзена галерэя рукапісных беларуска-татарскіх Кітабаў XIX ст. (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Кітабы',
		'anchor': '== Зьмест і форма ==',
		'section_title': '',
		'files': [
			(
				'Belarusian Lipka Tatar manuscript Kitab in Belarusian Arabic script (c. 1830) - Navahrudak Museum.jpg',
				'Разгортка беларуска-татарскага рукапіснага Кітабу (каля 1830, Наваградзкі музэй)',
			),
			(
				'Belarusian Lipka Tatar manuscript Kitab open spread (c. 1850) - Hrodna Museum of the History of Religion.jpg',
				'Разгортка рукапіснага Кітабу сярэдзіны XIX ст. (Гарадзенскі музэй гісторыі рэлігіі)',
			),
		],
		'summary': 'Дададзена галерэя беларуска-татарскіх рукапісных Кітабаў XIX ст. (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Китабы',
		'anchor': '== Содержание и форма ==',
		'section_title': '',
		'files': [
			(
				'Belarusian Lipka Tatar manuscript Kitab in Belarusian Arabic script (c. 1830) - Navahrudak Museum.jpg',
				'Разворот белорусско-татарского рукописного китаба (ок. 1830, Новогрудский историко-краеведческий музей)',
			),
			(
				'Belarusian Lipka Tatar manuscript Kitab open spread (c. 1850) - Hrodna Museum of the History of Religion.jpg',
				'Разворот рукописного китаба середины XIX века (Гродненский государственный музей истории религии)',
			),
		],
		'summary': 'Добавлены развороты рукописных белорусско-татарских китабов XIX века (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Кітаби',
		'anchor': '== Особливості ==',
		'section_title': '',
		'files': [
			(
				'Belarusian Lipka Tatar manuscript Kitab in Belarusian Arabic script (c. 1830) - Navahrudak Museum.jpg',
				'Розворот білорусько-татарського рукописного кітаба (бл. 1830, Новогрудський музей)',
			),
		],
		'summary': 'Додано розворот рукописного білорусько-татарського кітаба XIX ст. (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Kitaby',
		'anchor': '== Zobacz też ==',
		'section_title': '',
		'files': [
			(
				'Belarusian Lipka Tatar manuscript Kitab in Belarusian Arabic script (c. 1830) - Navahrudak Museum.jpg',
				'Rękopiśmienny kitab tatarski z ok. 1830 r. (Muzeum w Nowogródku)',
			),
			(
				'Belarusian Lipka Tatar manuscript Kitab open spread (c. 1850) - Hrodna Museum of the History of Religion.jpg',
				'Karta rękopiśmiennego kitabu z połowy XIX w. (Muzeum Historii Religii w Grodnie)',
			),
		],
		'summary': 'Dodano skany XIX-wiecznych rękopiśmiennych kitabów tatarskich z muzeów Białorusi (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Belarusian Arabic alphabet',
		'anchor': '==Additional graphemes==',
		'section_title': '',
		'files': [
			(
				'Belarusian Lipka Tatar manuscript Kitab in Belarusian Arabic script (c. 1830) - Navahrudak Museum.jpg',
				'Belarusian Lipka Tatar Kitab manuscript written in Belarusian Arabic script (c. 1830, Navahrudak Museum)',
			),
			(
				'Belarusian Lipka Tatar illuminated manuscript Hamail with geometric star and floral ornament (c. 1900) - Hrodna Museum of the History of Religion.jpg',
				'Illuminated Belarusian Lipka Tatar Hamail devotional manuscript (c. 1900, Hrodna Museum of the History of Religion)',
			),
		],
		'summary': 'Add 19th-century Belarusian Lipka Tatar Kitab and illuminated Hamail manuscripts (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Belarussisches arabisches Alphabet',
		'anchor': '== Tabelle ==',
		'section_title': '',
		'files': [
			(
				'Belarusian Lipka Tatar manuscript Kitab in Belarusian Arabic script (c. 1830) - Navahrudak Museum.jpg',
				'Handschriftlicher belarussisch-tatarischer Kitab in belarussischer arabischer Schrift (um 1830, Museum Nawahrudak)',
			),
		],
		'summary': 'Handschriftlichen belarussisch-tatarischen Kitab (um 1830) ergänzt (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Хамаілы',
		'anchor': '== Літаратура ==',
		'section_title': '',
		'files': [
			(
				'Belarusian Lipka Tatar illuminated manuscript Hamail with geometric star and floral ornament (c. 1900) - Hrodna Museum of the History of Religion.jpg',
				'Ілюмінаваная разгортка беларуска-татарскага рукапіснага Хамаіла (каля 1900, Гродзенскі музей гісторыі рэлігіі)',
			),
		],
		'summary': 'Дададзена ілюмінаваная разгортка рукапіснага Хамаіла каля 1900 года (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Хамаил',
		'anchor': '== Литература ==',
		'section_title': '',
		'files': [
			(
				'Belarusian Lipka Tatar illuminated manuscript Hamail with geometric star and floral ornament (c. 1900) - Hrodna Museum of the History of Religion.jpg',
				'Иллюминированный разворот белорусско-татарского рукописного хамаила (ок. 1900, Гродненский музей истории религии)',
			),
		],
		'summary': 'Добавлен иллюминированный разворот рукописного хамаила (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Chamaił',
		'anchor': '== Opis ==',
		'section_title': '',
		'files': [
			(
				'Belarusian Lipka Tatar illuminated manuscript Hamail with geometric star and floral ornament (c. 1900) - Hrodna Museum of the History of Religion.jpg',
				'Iluminowana karta rękopiśmiennego chamaiłu tatarskiego z ok. 1900 r. (Muzeum Historii Religii w Grodnie)',
			),
		],
		'summary': 'Dodano iluminowaną kartę rękopiśmiennego chamaiłu z ok. 1900 r. (dkmf.by)',
	},
	# --- 10. Old Believer Znamenny Chant Illuminated Manuscripts (Batches 34 & 37) ---
	{
		'lang': 'ru',
		'title': 'Знаменное пение',
		'anchor': '== Типы распевов ==',
		'section_title': '',
		'files': [
			(
				'Monk Fedinort - Illuminated Old Believer Znamenny chant Irmosy manuscript spread (1777) - Vetka Museum.jpg',
				'Иллюминированный разворот старообрядческой певческой рукописи «Ирмосы» с крюковой нотацией (1777, Ветковский музей)',
			),
			(
				'Old Believer Znamenny chant hook-notation manuscript Raspevy spread (c. 1800) - Polotsk Museum-Reserve.jpg',
				'Рукописный сборник «Распевы» со знаменной крюковой нотацией (ок. 1800, Полоцкий музей-заповедник)',
			),
		],
		'summary': 'Добавлены развороты старообрядческих рукописей со знаменной крюковой нотацией XVIII–XIX вв. (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Знаменний спів',
		'anchor': '== Нотація  ==',
		'section_title': '',
		'files': [
			(
				'Monk Fedinort - Illuminated Old Believer Znamenny chant Irmosy manuscript spread (1777) - Vetka Museum.jpg',
				'Ілюмінований розворот рукописного «Ірмолога» з крюковою нотацією (1777, Ветківський музей)',
			),
		],
		'summary': 'Додано розворот рукопису зі знаменною крюковою нотацією 1777 року (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Znamenny chant',
		'anchor': '==Notation==',
		'section_title': '',
		'files': [
			(
				'Monk Fedinort - Illuminated Old Believer Znamenny chant Irmosy manuscript spread (1777) - Vetka Museum.jpg',
				'Illuminated 1777 Old Believer Irmosy manuscript showing red-and-black Znamenny hook notation (Vetka Museum, Belarus)',
			),
			(
				'Old Believer Znamenny chant hook-notation manuscript Raspevy spread (c. 1800) - Polotsk Museum-Reserve.jpg',
				'Znamenny chant hook-notation manuscript anthology "Raspevy" (c. 1800, Polotsk Museum-Reserve)',
			),
		],
		'summary': 'Add illuminated 1777 and c. 1800 Znamenny chant hook-notation manuscripts from Belarus (dkmf.by)',
	},
	# --- 11. Hipolit Horawski, Lev Alperovich, Arseny Shurygin, Semyon Nikiforov (Batch 34) ---
	{
		'lang': 'be',
		'title': 'Іпаліт Гіляравіч Гараўскі',
		'anchor': '== Біяграфія ==',
		'section_title': '',
		'files': [
			(
				'Hipolit Horawski - At the Cross Death of an Insurgent (1863) - National Art Museum of Belarus.jpg',
				'Іпаліт Гараўскі. «Каля крыжа. Смерць паўстанца» (1863, Нацыянальны мастацкі музей Рэспублікі Беларусь)',
			),
		],
		'summary': 'Дададзена карціна Іпаліта Гараўскага «Каля крыжа. Смерць паўстанца» 1863 года (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Леў Абрамавіч Альпяровіч',
		'anchor': '== Творчасць ==',
		'section_title': '',
		'files': [
			(
				'Lev Alperovich - The Nanny (1910) - National Art Museum of Belarus.jpg',
				'Леў Альпяровіч. «Няня» (1910, НММ РБ)',
			),
			(
				'Lev Alperovich - Steamer by the Shore (1905) - National Art Museum of Belarus.jpg',
				'Леў Альпяровіч. «Параход каля берага» (1905, НММ РБ)',
			),
		],
		'summary': 'Дададзены творы Льва Альпяровіча са збораў Нацыянальнага мастацкага музея Беларусі (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Альперович, Лев Абрамович',
		'anchor': '== Биография ==',
		'section_title': '',
		'files': [
			(
				'Lev Alperovich - The Nanny (1910) - National Art Museum of Belarus.jpg',
				'Лев Альперович. «Няня» (1910, Национальный художественный музей Республики Беларусь)',
			),
		],
		'summary': 'Добавлена картина Льва Альперовича «Няня» 1910 года из собрания НХМ РБ (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Шурыгин, Арсений Николаевич',
		'anchor': '== Работы ==',
		'section_title': '',
		'files': [
			(
				'Arseny Shurygin - The Music Lesson (1860s) - National Art Museum of Belarus.jpg',
				'Арсений Шурыгин. «Урок музыки» (1860-е, Национальный художественный музей Республики Беларусь)',
			),
		],
		'summary': 'Добавлена картина Арсения Шурыгина «Урок музыки» из собрания НХМ РБ (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Никифоров, Семён Гаврилович',
		'anchor': '== Творчество ==',
		'section_title': '',
		'files': [
			(
				'Semyon Nikiforov - Portrait of Vladimir and Sofia Trubetskoy Children of Prince Pyotr Trubetskoy (1903) - National Art Museum of Belarus.jpg',
				'Семён Никифоров. «Портрет детей князя П. Н. Трубецкого» (1903, Национальный художественный музей Республики Беларусь)',
			),
		],
		'summary': 'Добавлен портрет работы Семёна Никифорова 1903 года из собрания НХМ РБ (dkmf.by)',
	},
	# --- 12. Andrey Kizhevatov 1940 Hand-Drawn Brest Fortress 9th Outpost Map (Batch 36) ---
	{
		'lang': 'be',
		'title': 'Андрэй Мітрафанавіч Кіжаватаў',
		'anchor': '== Крыніцы ==',
		'section_title': '',
		'files': [
			(
				'Andrey Kizhevatov - Hand-drawn USSR border violation map at Brest Fortress 9th Outpost (26 August 1940) - Brest Fortress Memorial.jpg',
				'Рукапісная карта-схема парушэння мяжы СССР на 9-й заставе Брэсцкай крэпасці, складзеная лейтэнантам Андрэем Кіжаватавым 26 жніўня 1940 года',
			),
		],
		'summary': 'Дададзена рукапісная карта-схема Андрэя Кіжаватава ад 26 жніўня 1940 года (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Кижеватов, Андрей Митрофанович',
		'anchor': '== Биография ==',
		'section_title': '',
		'files': [
			(
				'Andrey Kizhevatov - Hand-drawn USSR border violation map at Brest Fortress 9th Outpost (26 August 1940) - Brest Fortress Memorial.jpg',
				'Рукописная карта-схема нарушения границы СССР 26 августа 1940 года, составленная и подписанная лейтенантом А. М. Кижеватовым (Мемориальный комплекс «Брестская крепость-герой»)',
			),
		],
		'summary': 'Добавлена рукописная карта-схема А. М. Кижеватова от 26 августа 1940 года (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Кижеватов Андрій Митрофанович',
		'anchor': '== Біографія ==',
		'section_title': '',
		'files': [
			(
				'Andrey Kizhevatov - Hand-drawn USSR border violation map at Brest Fortress 9th Outpost (26 August 1940) - Brest Fortress Memorial.jpg',
				'Рукописна карта-схема порушення кордону СРСР 26 серпня 1940 року, складена лейтенантом А. М. Кижеватовим',
			),
		],
		'summary': 'Додано рукописну карту-схему А. М. Кижеватова від 26 серпня 1940 року (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Andriej Kiżewatow',
		'anchor': '== Życiorys ==',
		'section_title': '',
		'files': [
			(
				'Andrey Kizhevatov - Hand-drawn USSR border violation map at Brest Fortress 9th Outpost (26 August 1940) - Brest Fortress Memorial.jpg',
				'Odręczna mapa naruszenia granicy sporządzona przez por. Andrieja Kiżewatowa w rejonie Twierdzy Brzeskiej 26 sierpnia 1940 r.',
			),
		],
		'summary': 'Dodano odręczną mapę sporządzoną przez Andrieja Kiżewatowa w 1940 r. (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Andrey Kizhevatov',
		'anchor': '== Biography ==',
		'section_title': '',
		'files': [
			(
				'Andrey Kizhevatov - Hand-drawn USSR border violation map at Brest Fortress 9th Outpost (26 August 1940) - Brest Fortress Memorial.jpg',
				'Hand-drawn 26 August 1940 border-violation sketch map signed by Lieutenant Andrey Kizhevatov at the 9th Outpost of Brest Fortress (Brest Hero-Fortress Memorial)',
			),
		],
		'summary': 'Add 1940 hand-drawn Brest Fortress border map by Andrey Kizhevatov (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Andrei Mitrofanowitsch Kischewatow',
		'anchor': '== Leben ==',
		'section_title': '',
		'files': [
			(
				'Andrey Kizhevatov - Hand-drawn USSR border violation map at Brest Fortress 9th Outpost (26 August 1940) - Brest Fortress Memorial.jpg',
				'Handgezeichnete Skizze einer Grenzverletzung vom 26. August 1940, unterzeichnet von Leutnant Andrei Kischewatow (Gedenkstätte Brester Festung)',
			),
		],
		'summary': 'Handgezeichnete Grenzskizze von A. M. Kischewatow (26. August 1940) ergänzt (dkmf.by)',
	},
	# --- 13. Konstantin Zaslonov 1941-1942 Wartime Handwritten Letters (Batch 36) ---
	{
		'lang': 'be',
		'title': 'Канстанцін Сяргеевіч Заслонаў',
		'anchor': '=== Другая сусветная вайна ===',
		'section_title': '',
		'files': [
			(
				'Konstantin Zaslonov - Wartime handwritten letter to his wife and daughters (1941) - Orsha Museum.jpg',
				'Рукапісная запіска Канстанціна Заслонава жонцы і дочкам (1941, Аршанскі музейны комплекс)',
			),
			(
				'Konstantin Zaslonov - Wartime handwritten letter to his wife R. A. Zaslonova (1942) - Orsha Museum.jpg',
				'Франтавы ліст Канстанціна Заслонава жонцы Р. А. Заслонавай (1942, Аршанскі музейны комплекс)',
			),
		],
		'summary': 'Дададзены ваенныя рукапісныя лісты Канстанціна Заслонава 1941–1942 гадоў (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Канстанцін Заслонаў',
		'anchor': '== Жыцьцяпіс ==',
		'section_title': '',
		'files': [
			(
				'Konstantin Zaslonov - Wartime handwritten letter to his wife and daughters (1941) - Orsha Museum.jpg',
				'Рукапісная запіска Канстанціна Заслонава жонцы і дочкам (1941, Аршанскі музэй)',
			),
		],
		'summary': 'Дададзена рукапісная запіска Канстанціна Заслонава 1941 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Заслонов, Константин Сергеевич',
		'anchor': '=== Семья ===',
		'section_title': '',
		'files': [
			(
				'Konstantin Zaslonov - Wartime handwritten letter to his wife and daughters (1941) - Orsha Museum.jpg',
				'Рукописная записка Константина Заслонова жене и дочерям (1941, Оршанский музейный комплекс)',
			),
			(
				'Konstantin Zaslonov - Wartime handwritten letter to his wife R. A. Zaslonova (1942) - Orsha Museum.jpg',
				'Фронтовое письмо Константина Заслонова жене Р. А. Заслоновой (1942, Оршанский музейный комплекс)',
			),
		],
		'summary': 'Добавлены рукописные письма К. С. Заслонова семье 1941–1942 годов (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Заслонов Костянтин Сергійович',
		'anchor': '=== Німецько-радянська війна ===',
		'section_title': '',
		'files': [
			(
				'Konstantin Zaslonov - Wartime handwritten letter to his wife and daughters (1941) - Orsha Museum.jpg',
				'Рукописна записка Костянтина Заслонова дружині та донькам (1941, Оршанський музей)',
			),
		],
		'summary': 'Додано воєнний рукописний лист К. С. Заслонова 1941 року (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Konstantin Zasłonow',
		'anchor': '== Życiorys ==',
		'section_title': '',
		'files': [
			(
				'Konstantin Zaslonov - Wartime handwritten letter to his wife and daughters (1941) - Orsha Museum.jpg',
				'Odręczny list wojenny Konstantina Zasłonowa do żony i córek z 1941 r. (Muzeum w Orszy)',
			),
		],
		'summary': 'Dodano wojenny rękopis Konstantina Zasłonowa z 1941 r. (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Konstantin Zaslonov',
		'anchor': '==World War II==',
		'section_title': '',
		'files': [
			(
				'Konstantin Zaslonov - Wartime handwritten letter to his wife and daughters (1941) - Orsha Museum.jpg',
				'1941 wartime handwritten note by Konstantin Zaslonov to his wife and daughters (Orsha Museum)',
			),
		],
		'summary': 'Add 1941 wartime handwritten letter by Konstantin Zaslonov (dkmf.by)',
	},
	# --- 14. Otton Hedemann "Glebokie" (1935) (Batch 36) ---
	{
		'lang': 'be',
		'title': 'Отан Гедэман',
		'anchor': '== Творы ==',
		'section_title': '',
		'files': [
			(
				'Otton Hedemann - Glebokie historical monograph open spread with monastery views (Wilno, 1935) - Hlybokaye Museum.jpg',
				'Разгортка манаграфіі Отана Гедэмана «Głębokie» (Вільня, 1935, Глыбоцкі гісторыка-этнаграфічны музей)',
			),
		],
		'summary': 'Дададзена разгортка манаграфіі Отана Гедэмана «Głębokie» 1935 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Отан Гедэман',
		'anchor': '== Творы ==',
		'section_title': '',
		'files': [
			(
				'Otton Hedemann - Glebokie historical monograph open spread with monastery views (Wilno, 1935) - Hlybokaye Museum.jpg',
				'Разгортка манаграфіі Отана Гедэмана «Głębokie» (Вільня, 1935, Глыбоцкі музэй)',
			),
		],
		'summary': 'Дададзена разгортка манаграфіі Отана Гедэмана «Głębokie» 1935 году (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Otton Hedemann',
		'anchor': '== Publikacje ==',
		'section_title': '',
		'files': [
			(
				'Otton Hedemann - Glebokie historical monograph open spread with monastery views (Wilno, 1935) - Hlybokaye Museum.jpg',
				'Rozkładówka monografii historycznej Ottona Hedemanna „Głębokie” (Wilno, 1935)',
			),
		],
		'summary': 'Dodano skan monografii Ottona Hedemanna „Głębokie” z 1935 r. (dkmf.by)',
	},
	# --- 15. Anton Luckievic (1932 monograph & 1922 Belarusian algebra) (Batches 35-36) ---
	{
		'lang': 'be',
		'title': 'Антон Луцкевіч',
		'anchor': '== Біяграфія ==',
		'section_title': '',
		'files': [
			(
				'Anton Luckievic (Anton Navina) - Janka Kupala jak prarok adradzennia cover (Wilno, 1932) - Maksim Bahdanovich Museum.jpg',
				'Вокладка кнігі Антона Луцкевіча (Ант. Навіны) «Янка Купала як прарок адраджэньня» (Вільня, 1932)',
			),
			(
				'Andrey Kiselev translated by Anton Luckievic - Elemientarnaja alhiebra Part II cover (Wilno, 1922) - Minsk Regional Museum.jpg',
				'Вокладка падручніка «Элементарная алгебра» ў беларускім перакладзе Антона Луцкевіча (Вільня, 1922)',
			),
		],
		'summary': 'Дададзены вокладкі кніг Антона Луцкевіча 1922 і 1932 гадоў (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Антон Луцкевіч',
		'anchor': '== Жыцьцяпіс ==',
		'section_title': '',
		'files': [
			(
				'Anton Luckievic (Anton Navina) - Janka Kupala jak prarok adradzennia cover (Wilno, 1932) - Maksim Bahdanovich Museum.jpg',
				'Вокладка кнігі Антона Луцкевіча (Ант. Навіны) «Янка Купала як прарок адраджэньня» (Вільня, 1932)',
			),
			(
				'Andrey Kiselev translated by Anton Luckievic - Elemientarnaja alhiebra Part II cover (Wilno, 1922) - Minsk Regional Museum.jpg',
				'Вокладка падручніка «Элементарная алгебра» ў перакладзе Антона Луцкевіча (Вільня, 1922)',
			),
		],
		'summary': 'Дададзены вокладкі кніг Антона Луцкевіча 1922 і 1932 гадоў (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Луцкевич, Антон Иванович',
		'anchor': '== Научная деятельность ==',
		'section_title': '',
		'files': [
			(
				'Anton Luckievic (Anton Navina) - Janka Kupala jak prarok adradzennia cover (Wilno, 1932) - Maksim Bahdanovich Museum.jpg',
				'Обложка книги Антона Луцкевича (Ант. Навины) «Янка Купала как пророк возрождения» (Вильно, 1932)',
			),
		],
		'summary': 'Добавлена обложка книги Антона Луцкевича 1932 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Anton Łuckiewicz',
		'anchor': '== Twórczość ==',
		'section_title': '',
		'files': [
			(
				'Anton Luckievic (Anton Navina) - Janka Kupala jak prarok adradzennia cover (Wilno, 1932) - Maksim Bahdanovich Museum.jpg',
				'Okładka książki Antona Łuckiewicza (Ant. Nawiny) „Janka Kupała jak prarok adradżeńnia” (Wilno, 1932)',
			),
		],
		'summary': 'Dodano okładkę książki Antona Łuckiewicza z 1932 r. (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Anton Luckievich',
		'anchor': '== Early life ==',
		'section_title': '',
		'files': [
			(
				'Anton Luckievic (Anton Navina) - Janka Kupala jak prarok adradzennia cover (Wilno, 1932) - Maksim Bahdanovich Museum.jpg',
				'Cover of Anton Łuckievič\'s 1932 literary monograph on Yanka Kupala (Vilna, published under pen name Anton Navina)',
			),
		],
		'summary': 'Add 1932 monograph cover by Anton Luckievic (dkmf.by)',
	},
	# --- 16. 1929 Founding Charter of the Slonim Regional Museum (Batch 36) ---
	{
		'lang': 'be',
		'title': 'Слонімскі раённы краязнаўчы музей імя І. І. Стаброўскага',
		'anchor': '=== Заснаванне і дзейнасць у міжваенны перыяд ===',
		'section_title': '',
		'files': [
			(
				'Founding Charter of the Slonim Regional Museum with painted Slonim coat of arms (1929) - Slonim Museum.jpg',
				'Афіцыйны акт аб адкрыцці Слонімскага краязнаўчага музея з выявай герба Слоніма (1929)',
			),
		],
		'summary': 'Дададзены акт аб заснаванні Слонімскага краязнаўчага музея 1929 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Слонімскі краязнаўчы музэй',
		'anchor': '== Мінуўшчына ==',
		'section_title': '',
		'files': [
			(
				'Founding Charter of the Slonim Regional Museum with painted Slonim coat of arms (1929) - Slonim Museum.jpg',
				'Афіцыйны акт аб адкрыцьці Слонімскага краязнаўчага музэю з гербам Слоніму (1929)',
			),
		],
		'summary': 'Дададзены акт аб заснаваньні Слонімскага музэю 1929 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Слонимский районный краеведческий музей',
		'anchor': '== История и описание ==',
		'section_title': '',
		'files': [
			(
				'Founding Charter of the Slonim Regional Museum with painted Slonim coat of arms (1929) - Slonim Museum.jpg',
				'Акт об открытии Слонимского краеведческого музея с изображением герба Слонима (1929)',
			),
		],
		'summary': 'Добавлен акт об основании Слонимского краеведческого музея 1929 года (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Іосіф Іосіфавіч Стаброўскі',
		'anchor': '== Жыццё і дзейнасць ==',
		'section_title': '',
		'files': [
			(
				'Founding Charter of the Slonim Regional Museum with painted Slonim coat of arms (1929) - Slonim Museum.jpg',
				'Акт аб адкрыцці заснаванага Іосіфам Стаброўскім Слонімскага краязнаўчага музея (1929)',
			),
		],
		'summary': 'Дададзены акт аб заснаванні Слонімскага краязнаўчага музея 1929 года (dkmf.by)',
	},
	# --- 17. West Belarusian Press (1926), Belarusian Calendars & Maksim Harecki (Batch 35) ---
	{
		'lang': 'be-tarask',
		'title': 'Беларускі каляндар',
		'anchor': '== Крыніцы ==',
		'section_title': '',
		'files': [
			(
				'Bielaruski Kalendar na 1913 hod cover (Wilno, 1913) - Hudzievichy Museum.jpg',
				'Вокладка «Беларускага календара на 1913 год» (Вільня)',
			),
			(
				'Bielaruski Kalendar na 1917 hod red cover with Pahonia coat of arms (Wilno, 1916) - Minsk Regional Museum.jpg',
				'Вокладка «Беларускага календара на 1917 год» з Пагоняй (Вільня)',
			),
			(
				'Bielaruski Kalendar na 1927 hod avant-garde color cover (Wilno, 1926) - Minsk Regional Museum.jpg',
				'Вокладка «Беларускага календара на 1927 год» (Вільня)',
			),
		],
		'summary': 'Дададзена галерэя вокладак «Беларускага календара» 1913, 1917 і 1927 гадоў (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Беларуская справа',
		'anchor': '== Крыніцы ==',
		'section_title': '',
		'files': [
			(
				'Bielaruskaja Sprava Hramada newspaper No. 2 front page (15 April 1926) - Minsk Regional Museum.jpg',
				'Першая паласа газэты «Беларуская справа» № 2 ад 15 красавіка 1926 году',
			),
		],
		'summary': 'Дададзена першая паласа газэты «Беларуская справа» 1926 году (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Народная справа',
		'anchor': '== Літаратура ==',
		'section_title': '',
		'files': [
			(
				'Narodnaja Sprava West Belarusian newspaper No. 2 front page (2 July 1926) - Minsk Regional Museum.jpg',
				'Першая паласа газеты «Народная справа» № 2 ад 2 ліпеня 1926 года',
			),
		],
		'summary': 'Дададзена першая паласа газеты «Народная справа» 1926 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Народная справа',
		'anchor': '== Вонкавыя спасылкі ==',
		'section_title': '',
		'files': [
			(
				'Narodnaja Sprava West Belarusian newspaper No. 2 front page (2 July 1926) - Minsk Regional Museum.jpg',
				'Першая паласа газэты «Народная справа» № 2 ад 2 ліпеня 1926 году',
			),
		],
		'summary': 'Дададзена першая паласа газэты «Народная справа» 1926 году (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Maksim Haretski',
		'anchor': '== References ==',
		'section_title': '',
		'files': [
			(
				'Maksim Harecki - Nievialicki bielaruska-maskouski slounik title page (Wilno, 1919) - Minsk Regional Museum.jpg',
				'Title page of Maksim Harecki\'s "Small Belarusian–Russian Dictionary" (Vilna, 1919)',
			),
		],
		'summary': 'Add 1919 title page of Maksim Harecki Belarusian-Russian dictionary (dkmf.by)',
	},
	# --- 18. First Stamp of Belarus (1992) & Polotsk 1916 Spaso-Euphrosyne Monastery (Batch 37) ---
	{
		'lang': 'be',
		'title': 'Крыж Ефрасінні Полацкай',
		'anchor': '== У філатэліі і нумізматыцы ==',
		'section_title': '',
		'files': [
			(
				'Belarus 1992 first postage stamp Cross of Saint Euphrosyne of Polotsk 1 ruble - Krupki Museum.jpg',
				'Першая паштовая марка незалежнай Рэспублікі Беларусь з выявай Крыжа Ефрасінні Полацкай (20 сакавіка 1992)',
			),
		],
		'summary': 'Дададзена першая паштовая марка Рэспублікі Беларусь 1992 года з Крыжам Ефрасінні Полацкай (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Крыж Эўфрасіньні Полацкай',
		'anchor': '== Дадатковыя зьвесткі ==',
		'section_title': '',
		'files': [
			(
				'Belarus 1992 first postage stamp Cross of Saint Euphrosyne of Polotsk 1 ruble - Krupki Museum.jpg',
				'Першая паштовая марка незалежнай Рэспублікі Беларусь з выявай Крыжа Эўфрасіньні Полацкай (1992)',
			),
		],
		'summary': 'Дададзена першая паштовая марка Беларусі 1992 году з Крыжам Эўфрасіньні Полацкай (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Спаса-Ефрасіннеўскі манастыр',
		'anchor': '== Літаратура ==',
		'section_title': '',
		'files': [
			(
				'Polotsk Spaso-Euphrosyne Monastery ancient church religious procession postcard (1916) - Polotsk Museum-Reserve.jpg',
				'Хрэсны ход у двары Спаса-Ефрасіннеўскага манастыра на паштоўцы 1916 года',
			),
			(
				'Polotsk Spaso-Euphrosyne Monastery across Polota River postcard (1916) - Minsk Regional Museum.jpg',
				'Від на Спаса-Ефрасіннеўскі манастыр з боку Палаты (паштоўка 1916 года)',
			),
		],
		'summary': 'Дададзены гістарычныя паштоўкі Спаса-Ефрасіннеўскага манастыра 1916 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Полацкі Спаса-Эўфрасіньнеўскі манастыр',
		'anchor': '=== Гістарычная графіка ===',
		'section_title': '',
		'files': [
			(
				'Polotsk Spaso-Euphrosyne Monastery ancient church religious procession postcard (1916) - Polotsk Museum-Reserve.jpg',
				'Хрэсны ход у двары Спаса-Эўфрасіньнеўскага манастыра на паштоўцы 1916 году',
			),
			(
				'Polotsk Spaso-Euphrosyne Monastery across Polota River postcard (1916) - Minsk Regional Museum.jpg',
				'Від на Спаса-Эўфрасіньнеўскі манастыр з боку Палаты (паштоўка 1916 году)',
			),
		],
		'summary': 'Дададзены гістарычныя паштоўкі Спаса-Эўфрасіньнеўскага манастыра 1916 году (dkmf.by)',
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
	'''Verify anchors (with --dry-run) or embed Batches 34-37 images across 7 Wikipedia languages.'''
	dry_run = '--dry-run' in sys.argv
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	sites: dict[str, Any] = {}
	receipts_path = Path('wikipedia_wave6_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists() and not dry_run:
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_keys = {(r['lang'], r['title']) for r in receipts if r.get('status') in ('updated', 'already_present')}

	before_anchors = {
		'== Крыніцы ==',
		'== Літаратура ==',
		'== Вонкавыя спасылкі ==',
		'== References ==',
		'== Zobacz też ==',
		'== Гл. таксама ==',
		'== Глядзіце таксама ==',
		'== Литература ==',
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

	print(f'WIKIPEDIA WAVE 6 {"DRY-RUN" if dry_run else "LIVE"} COMPLETE: {ok}/{len(EDITS)}', flush=True)


if __name__ == '__main__':
	main()
