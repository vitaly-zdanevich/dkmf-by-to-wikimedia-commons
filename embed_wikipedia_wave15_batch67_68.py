'''Embed high-resolution (>=800px) Batches 67-68 Commons artifacts across 8 Wikipedia languages (Wave 15).

Strict quality gates enforced in code:
1. Every embedded file is verified live on Commons to exist AND have `max(width, height) >= 800` px.
2. Every embed uses universal `|thumb|` markup (never Latin `|mini|` on Cyrillic wikis).
3. Targets 53 low-image-count articles across `be`, `be-tarask`, `ru`, `pl`, `uk`, `en`, `de`, and `lt`,
   illustrating Skha River, Barysaŭ & Borisovsky Uyezd, Ivianiec & St. Michael Church, Kars Fortress &
   Kars Oblast, St. Francis Xavier Cathedral in Hrodna, First Communion, Catholic Church in Belarus,
   Łapienki & Grodno County, Viliejka County & Museum, and Rahačoŭ State Teachers' Institute.

Supports `--dry-run` (checks live Commons dimensions + page anchors) and incremental receipts in
`wikipedia_wave15_receipts.json`.
'''

import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR


MIN_LONG_EDGE_PX = 800

SKHA_FILE = 'Barysau street descent to the Skha River (c. 1910) - Barysau United Museum.jpg'
BARYSAU_BRIDGE_FILE = 'Barysau wooden drawbridge across the Berezina River (c. 1910) - Barysau United Museum.jpg'
IVIANIEC_FILE = 'Ivianiec market square and St. Michael Church (1913) - Ivianiec Museum of Traditional Culture.jpg'
KARS_FILE = 'Kars Fortress hillside garrison buildings and tunnel road (1916) - Gomel Palace and Park Ensemble.jpg'
HRODNA_COMM_1925_FILE = 'First Communion in St. Francis Xavier Cathedral Hrodna by Dominik Aneryk (1925) - Hrodna Museum of History of Religion.jpg'
HRODNA_COMM_1929_FILE = 'First Communion before the high altar of St. Francis Xavier Cathedral Hrodna by Dominik Aneryk (1929) - Hrodna Museum of History of Religion.jpg'
HRODNA_PROC_1929_FILE = 'Festive liturgical procession inside St. Francis Xavier Cathedral Hrodna by Dominik Aneryk (1929) - Hrodna Museum of History of Religion.jpg'
LAPIENKI_FILE = 'Lapienki primary school pupils near Hrodna by Dominik Aneryk (1926) - Hrodna Museum of History of Religion.jpg'
CYZY_SCHOOL_FILE = 'Cyzy primary school 4th-grade classes Viliejka County (1934) - Viliejka Museum.jpg'
RAHACHOU_INST_FILE = 'Rahachou State Teachers Institute BSSR Belarusian-language enrollment notice (15 July 1939) - Luban Museum.jpg'

EDITS: list[dict[str, Any]] = [
	# --- 1. Skha River & Barysaŭ c. 1910 (960x689 & 960x652 px, 13 articles) ---
	{
		'lang': 'be',
		'title': 'Сха',
		'anchor': '== Гідраграфія ==',
		'files': [(SKHA_FILE, 'Спуск да ракі Сха ў Барысаве (каля 1910 года, Барысаўскі аб’яднаны музей)')],
		'summary': 'Дададзены гістарычны фотаздымак ракі Сха ў Барысаве каля 1910 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Сха',
		'anchor': '== Агульныя зьвесткі ==',
		'files': [(SKHA_FILE, 'Спуск да ракі Сха ў Барысаве (каля 1910 году, Барысаўскі аб’яднаны музэй)')],
		'summary': 'Дададзены гістарычны фотаздымак ракі Сха каля 1910 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Сха',
		'anchor': '== Примечания ==',
		'position': 'before',
		'files': [(SKHA_FILE, 'Спуск к реке Схе в Борисове (около 1910 года, Борисовский объединённый музей)')],
		'summary': 'Добавлена историческая фотография спуска к реке Схе около 1910 года (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Сха',
		'anchor': '== Опис ==',
		'files': [(SKHA_FILE, 'Спуск до річки Сха в Борисові (близько 1910 року, Борисовський об’єднаний музей)')],
		'summary': 'Додано історичну фотографію річки Сха близько 1910 року (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Барысаўскі аб’яднаны музей',
		'anchor': '== Фонды ==',
		'files': [(BARYSAU_BRIDGE_FILE, 'Разводны мост цераз Бярэзіну ў Барысаве (каля 1910 года, са збору Барысаўскага аб’яднанага музея)')],
		'summary': 'Дададзены архіўны фотаздымак з фондаў Барысаўскага аб’яднанага музея (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Борисовский объединённый музей',
		'anchor': '== Экспозиции ==',
		'files': [(BARYSAU_BRIDGE_FILE, 'Разводной мост через реку Березину в Борисове (около 1910 года, из собрания Борисовского объединённого музея)')],
		'summary': 'Добавлена архивная фотография Борисова около 1910 года из фондов музея (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Барысаўскі павет',
		'anchor': '== Насельніцтва ==',
		'files': [(BARYSAU_BRIDGE_FILE, 'Драўляны разводны мост цераз Бярэзіну ў Барысаве (каля 1910 года)')],
		'summary': 'Дададзены фотаздымак разводнага моста ў Барысаве каля 1910 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Барысаўскі павет',
		'anchor': '== Насельніцтва ==',
		'files': [(BARYSAU_BRIDGE_FILE, 'Драўляны разводны мост празь Бярэзіну ў Барысаве (каля 1910 году)')],
		'summary': 'Дададзены фотаздымак Барысава каля 1910 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Борисовский уезд (Минская губерния)',
		'anchor': '== История ==',
		'files': [(BARYSAU_BRIDGE_FILE, 'Деревянный разводной мост через Березину в Борисове (около 1910 года)')],
		'summary': 'Добавлена фотография деревянного разводного моста через Березину в Борисове около 1910 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Powiat borysowski',
		'anchor': '== Historia ==',
		'files': [(BARYSAU_BRIDGE_FILE, 'Drewniany most zwodzony na Berezynie w Borysowie (ok. 1910)')],
		'summary': 'Dodano archiwalne zdjęcie mostu zwodzonego na Berezynie w Borysowie ok. 1910 r. (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Borisovsky Uyezd',
		'anchor': '==History==',
		'files': [(BARYSAU_BRIDGE_FILE, 'Wooden drawbridge across the Berezina River in Barysaŭ (c. 1910, Barysaŭ United Museum)')],
		'summary': 'Added c. 1910 photograph of the Berezina wooden drawbridge in Barysau (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Barysavo apskritis',
		'anchor': '== Istorija ==',
		'files': [(BARYSAU_BRIDGE_FILE, 'Medinis pakeliamasis tiltas per Bereziną Barysave (apie 1910 m.)')],
		'summary': 'Pridėta apie 1910 m. Barysavo tilto per Bereziną nuotrauka (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Baryssau',
		'anchor': '== Geschichte ==',
		'files': [(BARYSAU_BRIDGE_FILE, 'Hölzerne Zugbrücke über die Beresina in Baryssau (um 1910)')],
		'summary': 'Historische Aufnahme der Beresina-Zugbrücke in Baryssau um 1910 ergänzt (dkmf.by)',
	},

	# --- 2. 1913 Ivianiec market square & St. Michael Church (976x656 px, 5 articles) ---
	{
		'lang': 'be',
		'title': 'Івянецкі музей традыцыйнай культуры',
		'anchor': '== Гісторыя ==',
		'files': [(IVIANIEC_FILE, 'Гандлёвая плошча і касцёл Святога Міхаіла ў Івянцы (1913 год, са збору Івянецкага музея традыцыйнай культуры)')],
		'summary': 'Дададзены архіўны фотаздымак Івянца 1913 года з фондаў музея (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Костёл Святого Михаила Архангела (Ивенец)',
		'anchor': '== История ==',
		'files': [(IVIANIEC_FILE, 'Рыночная площадь Ивенца с башнями костёла Святого Михаила Архангела на заднем плане (1913)')],
		'summary': 'Добавлена фотография Ивенца с башнями костёла 1913 года (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Івенець',
		'anchor': "== Пам'ятки ==",
		'files': [(IVIANIEC_FILE, 'Ринкова площа Івенця та башти костелу Святого Михайла Архангела (1913)')],
		'summary': 'Додано історичну фотографію Івенця 1913 року (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Ivyanyets',
		'anchor': '==History==',
		'files': [(IVIANIEC_FILE, 'Market square and towers of St. Michael\'s Church in Ivianiec (1913, Ivianiec Museum of Traditional Culture)')],
		'summary': 'Added 1913 historical photograph of Ivianiec market square (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Iwjanez',
		'anchor': '== Persönlichkeiten ==',
		'position': 'before',
		'files': [(IVIANIEC_FILE, 'Marktplatz und Türme der Michaelskirche in Iwjanez (1913)')],
		'summary': 'Historische Aufnahme von Iwjanez aus dem Jahr 1913 ergänzt (dkmf.by)',
	},

	# --- 3. 1916 WWI Kars Fortress view (960x598 px, 6 articles) ---
	{
		'lang': 'en',
		'title': 'Castle of Kars',
		'anchor': '==Layout==',
		'files': [(KARS_FILE, 'Hillside garrison buildings, retaining walls, and road tunnel at Kars Fortress during World War I (1916)')],
		'summary': 'Added 1916 World War I photograph of Kars Fortress garrison buildings and road tunnel (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Карская вобласць',
		'anchor': '== Фізіка-геаграфічная характарыстыка ==',
		'files': [(KARS_FILE, 'Крэпасць Карс і гарнізонныя пабудовы ў 1916 годзе (Гомельскі палацава-паркавы ансамбль)')],
		'summary': 'Дададзены гістарычны фотаздымак крэпасці Карс 1916 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Obwód karski',
		'anchor': '== Losy terytorium obwodu ==',
		'files': [(KARS_FILE, 'Twierdza Kars i zabudowania garnizonowe w 1916 roku')],
		'summary': 'Dodano archiwalne zdjęcie twierdzy Kars z 1916 roku (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Карська область',
		'anchor': '== Історія ==',
		'files': [(KARS_FILE, 'Фортеця Карс і гарнізонні будівлі в 1916 році')],
		'summary': 'Додано історичну фотографію фортеці Карс 1916 року (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Kars oblast',
		'anchor': '== History ==',
		'files': [(KARS_FILE, 'Garrison buildings and fortified hillside road at Kars Fortress in 1916')],
		'summary': 'Added 1916 photograph of Kars Fortress in Kars Oblast (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Oblast Kars',
		'anchor': '== Geschichte ==',
		'files': [(KARS_FILE, 'Garnisonsgebäude und Straßenbefestigungen der Festung Kars (1916)')],
		'summary': 'Historische Aufnahme der Festung Kars von 1916 ergänzt (dkmf.by)',
	},

	# --- 4. 1925 & 1929 Hrodna St. Francis Xavier Cathedral by Dominik Aneryk (1920px, 13 articles) ---
	{
		'lang': 'be',
		'title': 'Кафедральны касцёл Святога Францішка Ксаверыя',
		'anchor': '== Інтэр’ер і манументальны жывапіс ==',
		'files': [(HRODNA_PROC_1929_FILE, 'Святочная працэсія ў інтэр’еры гродзенскага Фарнага касцёла, фота Дамініка Анэрыка (1929, Гродзенскі музей гісторыі рэлігіі)')],
		'summary': 'Дададзены архіўны фотаздымак інтэр’ера Фарнага касцёла 1929 года (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Кафедральний костел святого Франциска Ксаверія (Гродно)',
		'anchor': "== Інтер'єр ==",
		'files': [(HRODNA_PROC_1929_FILE, 'Святкова процесія в інтер’єрі Гродненського кафедрального костелу, фото Домініка Анерика (1929)')],
		'summary': 'Додано архівну фотографію інтер’єру костелу 1929 року (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'St. Francis Xavier Cathedral, Grodno',
		'anchor': '== History ==',
		'files': [(HRODNA_PROC_1929_FILE, 'Festive liturgical procession inside St. Francis Xavier Cathedral in Hrodna, photographed by Dominik Aneryk (1929)')],
		'summary': 'Added 1929 interior photograph of St. Francis Xavier Cathedral in Hrodna by Dominik Aneryk (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Franz-Xaver-Kathedrale',
		'anchor': '== Geschichte ==',
		'files': [(HRODNA_PROC_1929_FILE, 'Festliche Prozession im Inneren der Franz-Xaver-Kathedrale in Hrodna, Foto von Dominik Aneryk (1929)')],
		'summary': 'Historische Innenaufnahme der Kathedrale von 1929 ergänzt (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Гродненский государственный музей истории религии',
		'anchor': '== Избранные памятники сакрального искусства из собрания ==',
		'files': [(HRODNA_PROC_1929_FILE, 'Праздничная процессия в Гродненском Фарном костёле, фото Доминика Анерыка (1929, из собрания музея)')],
		'summary': 'Добавлена архивная фотография 1929 года из собрания музея (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Первое Причастие',
		'anchor': '== Учение Католической церкви ==',
		'files': [(HRODNA_COMM_1925_FILE, 'Первое причастие в Гродненском Фарном костёле, фото Доминика Анерыка (1925)')],
		'summary': 'Добавлена историческая фотография Первого причастия в Гродно 1925 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Pierwsza komunia święta',
		'anchor': '== Historia ==',
		'files': [(HRODNA_COMM_1925_FILE, 'Pierwsza Komunia Święta w kościele farnym w Grodnie, fot. Dominik Aneryk (1925)')],
		'summary': 'Dodano archiwalne zdjęcie Pierwszej Komunii Świętej w Grodnie z 1925 r. (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Erstkommunion',
		'anchor': '== Römisch-katholische Kirche ==',
		'files': [(HRODNA_COMM_1929_FILE, 'Erstkommunion vor dem Hochaltar der Franz-Xaver-Kathedrale in Hrodna, Foto von Dominik Aneryk (1929)')],
		'summary': 'Historische Aufnahme einer Erstkommunion von 1929 in Hrodna ergänzt (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Kościół rzymskokatolicki na Białorusi',
		'anchor': '== Historia ==',
		'files': [(HRODNA_PROC_1929_FILE, 'Uroczysta procesja w kościele farnym w Grodnie, fot. Dominik Aneryk (1929)')],
		'summary': 'Dodano archiwalne zdjęcie z grodzieńskiej fary z 1929 roku (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Catholic Church in Belarus',
		'anchor': '==History==',
		'files': [(HRODNA_PROC_1929_FILE, 'Festive Catholic liturgical procession inside St. Francis Xavier Cathedral in Hrodna (1929, photographed by Dominik Aneryk)')],
		'summary': 'Added 1929 photograph of Catholic liturgical procession in Hrodna Cathedral (dkmf.by)',
	},
	{
		'lang': 'de',
		'title': 'Römisch-katholische Kirche in Belarus',
		'anchor': '== Geschichte ==',
		'files': [(HRODNA_PROC_1929_FILE, 'Festliche katholische Prozession in der Franz-Xaver-Kathedrale in Hrodna (1929, Foto: Dominik Aneryk)')],
		'summary': 'Historische Aufnahme aus der Kathedrale von Hrodna (1929) ergänzt (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Рымска-каталіцкі касьцёл у Беларусі',
		'anchor': '== Міжваенны пэрыяд ==',
		'files': [(HRODNA_PROC_1929_FILE, 'Сьвяточная працэсія ў гарадзенскім Фарным касьцёле, фота Дамініка Анэрыка (1929)')],
		'summary': 'Дададзены архіўны фотаздымак з гарадзенскай Фары 1929 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Католицизм в Беларуси',
		'anchor': '== Западная Беларусь ==',
		'files': [(HRODNA_COMM_1929_FILE, 'Первое причастие у главного алтаря Гродненского Фарного костёла, фото Доминика Анерыка (1929)')],
		'summary': 'Добавлена историческая фотография 1929 года из Гродненского Фарного костёла (dkmf.by)',
	},

	# --- 5. 1926 Łapienki school & Grodno County by Dominik Aneryk (1920x1604 px, 8 articles) ---
	{
		'lang': 'be',
		'title': 'Лапенкі',
		'anchor': '== Крыніцы ==',
		'position': 'before',
		'files': [(LAPIENKI_FILE, 'Вучні агульнаадукацыйнай школы ў вёсцы Лапенкі, фота Дамініка Анэрыка (1926, Гродзенскі музей гісторыі рэлігіі)')],
		'summary': 'Дададзены архіўны фотаздымак вучняў школы ў Лапенках 1926 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Лапенкі',
		'anchor': '==Крыніцы==',
		'position': 'before',
		'files': [(LAPIENKI_FILE, 'Вучні школы ў вёсцы Лапенкі, фота Дамініка Анэрыка (1926)')],
		'summary': 'Дададзены архіўны фотаздымак вучняў школы ў Лапенках 1926 году (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Гродзенскі павет (1921—1940)',
		'anchor': '== Адукацыя ==',
		'files': [(LAPIENKI_FILE, 'Вучні пачатковай школы ў в. Лапенкі Гродзенскага павета, фота Дамініка Анэрыка (1926)')],
		'summary': 'Дададзены фотаздымак вучняў пачатковай школы ў Лапенках 1926 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Гарадзенскі павет (1919—1939)',
		'anchor': '== Гміны ==',
		'files': [(LAPIENKI_FILE, 'Вучні пачатковай школы ў в. Лапенкі Гарадзенскага павету, фота Дамініка Анэрыка (1926)')],
		'summary': 'Дададзены фотаздымак вучняў школы ў Лапенках 1926 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Гродненский повет (II Речь Посполитая)',
		'anchor': '== Гмины ==',
		'files': [(LAPIENKI_FILE, 'Ученики начальной школы в д. Лапенки Гродненского повета, фото Доминика Анерыка (1926)')],
		'summary': 'Добавлена архивная фотография учеников школы в д. Лапенки 1926 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Powiat grodzieński (II Rzeczpospolita)',
		'anchor': '== Oświata ==',
		'files': [(LAPIENKI_FILE, 'Uczniowie szkoły powszechnej we wsi Łapienki w powiecie grodzieńskim, fot. Dominik Aneryk (1926)')],
		'summary': 'Dodano archiwalne zdjęcie uczniów szkoły w Łapienkach z 1926 r. (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Гродненський повіт (II Річ Посполита)',
		'anchor': '==Адміністративний поділ повіту==',
		'files': [(LAPIENKI_FILE, 'Учні початкової школи в селі Лапенки Гродненського повіту, фото Домініка Анерика (1926)')],
		'summary': 'Додано архівну фотографію учнів школи в Лапенках 1926 року (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Gardino apskritis (1919–1940)',
		'anchor': '== Istorija ==',
		'files': [(LAPIENKI_FILE, 'Lapienkų pradinės mokyklos mokiniai Gardino apskrityje, Dominiko Aneryko nuotrauka (1926 m.)')],
		'summary': 'Pridėta 1926 m. Lapienkų mokyklos mokinių nuotrauka (dkmf.by)',
	},

	# --- 6. 1934 Čyžy Primary School & Viliejka County/Museum (1609x1161 px, 6 articles) ---
	{
		'lang': 'be',
		'title': 'Вілейскі павет (1920—1940)',
		'anchor': '== Адміністрацыйны падзел ==',
		'files': [(CYZY_SCHOOL_FILE, 'Вучні 4-х класаў Чыжэўскай пачатковай школы Вілейскага павета (1934, Вілейскі краязнаўчы музей)')],
		'summary': 'Дададзены архіўны фотаздымак вучняў пачатковай школы Вілейскага павета 1934 года (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Вилейский повет',
		'anchor': '== Образование ==',
		'files': [(CYZY_SCHOOL_FILE, 'Ученики 4-х классов Чижевской начальной школы Вилейского повета (1934, Вилейский краеведческий музей)')],
		'summary': 'Добавлена архивная фотография начальной школы Вилейского повета 1934 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Powiat wilejski',
		'anchor': '== Oświata ==',
		'files': [(CYZY_SCHOOL_FILE, 'Uczniowie czwartych klas szkoły powszechnej w Czyżewie w powiecie wilejskim (1934)')],
		'summary': 'Dodano archiwalne zdjęcie szkoły powszechnej w powiecie wilejskim z 1934 r. (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Vileikos apskritis (1919–1939)',
		'anchor': '== Istorija ==',
		'files': [(CYZY_SCHOOL_FILE, 'Čyžų pradinės mokyklos 4 klasių mokiniai Vileikos apskrityje (1934 m.)')],
		'summary': 'Pridėta 1934 m. Vileikos apskrities pradinės mokyklos nuotrauka (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Вілейскі краязнаўчы музей',
		'anchor': '== Калекцыі і экспазіцыя ==',
		'files': [(CYZY_SCHOOL_FILE, 'Вучні Чыжэўскай пачатковай школы (1934, з фондаў Вілейскага краязнаўчага музея)')],
		'summary': 'Дададзены архіўны фотаздымак 1934 года з фондаў музея (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Вилейский краеведческий музей',
		'anchor': '== Фонды ==',
		'files': [(CYZY_SCHOOL_FILE, 'Ученики Чижевской начальной школы (1934, из фондов Вилейского краеведческого музея)')],
		'summary': 'Добавлена архивная фотография 1934 года из фондов музея (dkmf.by)',
	},

	# --- 7. 15 July 1939 Rahačoŭ State Teachers' Institute notice (800x568 px, 2 articles) ---
	{
		'lang': 'be',
		'title': 'Рагачоўскі настаўніцкі інстытут',
		'anchor': '== Гісторыя ==',
		'files': [(RAHACHOU_INST_FILE, 'Паведамленне завочнага аддзялення Рагачоўскага дзяржаўнага настаўніцкага інстытута аб залічэнні на літаратурны факультэт (15 ліпеня 1939 года)')],
		'summary': 'Дададзены архіўны дакумент Рагачоўскага настаўніцкага інстытута 1939 года (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Rahačovas',
		'anchor': '== Istorija ==',
		'files': [(RAHACHOU_INST_FILE, '1939 m. liepos 15 d. Rahačovo valstybinio mokytojų instituto priėmimo pranešimas baltarusių kalba')],
		'summary': 'Pridėtas 1939 m. Rahačovo mokytojų instituto dokumentas (dkmf.by)',
	},
]


def _format_thumb(lang: str, filename: str, caption: str) -> str:
	'''Format a localized thumbnail wikilink using universal `|thumb|` syntax.'''
	ns = {
		'be': 'Файл',
		'be-tarask': 'Файл',
		'ru': 'Файл',
		'uk': 'Файл',
		'pl': 'Plik',
		'de': 'Datei',
		'lt': 'Vaizdas',
		'en': 'File',
	}[lang]
	return f'[[{ns}:{filename}|thumb|{caption}]]'


def _verify_commons_resolutions(commons_site: Any, filenames: list[str]) -> dict[str, tuple[int, int]]:
	'''Verify every target file exists on Commons and has max(w, h) >= MIN_LONG_EDGE_PX.'''
	unique = sorted(set(filenames))
	dims: dict[str, tuple[int, int]] = {}
	for i in range(0, len(unique), 25):
		chunk = [f'File:{fn}' for fn in unique[i:i + 25]]
		res = commons_site.simple_request(
			action='query',
			titles='|'.join(chunk),
			prop='imageinfo',
			iiprop='size',
		).submit()
		for p in res['query']['pages'].values():
			title = p.get('title', '').removeprefix('File:')
			if 'missing' in p or not p.get('imageinfo'):
				raise RuntimeError(f'Commons file missing: File:{title}')
			ii = p['imageinfo'][0]
			w, h = int(ii['width']), int(ii['height'])
			if max(w, h) < MIN_LONG_EDGE_PX:
				raise RuntimeError(f'Refusing low-resolution embed: File:{title} ({w}x{h} < {MIN_LONG_EDGE_PX}px)')
			dims[title] = (w, h)
	return dims


def main() -> None:
	'''Dry-run resolution & anchor checks or execute live Wikipedia Wave 15 edits.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	all_files = [fn for edit in EDITS for fn, _ in edit['files']]
	dims = _verify_commons_resolutions(commons_site, all_files)
	print(f'Verified {len(dims)} unique Commons files (all >= {MIN_LONG_EDGE_PX}px long edge).', flush=True)

	receipts_path = Path('wikipedia_wave15_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists() and not dry_run:
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_keys = {(r['lang'], r['title']) for r in receipts}

	sites: dict[str, Any] = {}
	total = len(EDITS)
	for pos, edit in enumerate(EDITS, start=1):
		lang = edit['lang']
		title = edit['title']
		anchor = edit['anchor']
		position = edit.get('position', 'after')
		if not dry_run and (lang, title) in done_keys:
			print(f'[{pos}/{total}] Already done: {lang}:{title}', flush=True)
			continue

		if lang not in sites:
			s = pywikibot.Site(lang, 'wikipedia')
			if not dry_run:
				s.login()
			sites[lang] = s
		site = sites[lang]
		page = pywikibot.Page(site, title)
		if not page.exists():
			raise RuntimeError(f'Missing page: {lang}:{title}')
		text = page.text
		if anchor not in text:
			raise RuntimeError(f'Anchor not found on {lang}:{title}: {anchor!r}')

		to_add = [
			(fn, cap)
			for fn, cap in edit['files']
			if fn not in text and fn.replace(' ', '_') not in text
		]
		if dry_run:
			res_str = ', '.join(f'{dims[fn][0]}x{dims[fn][1]}' for fn, _ in edit['files'])
			print(f'[{pos}/{total}] DRY-RUN OK: {lang}:{title} | {res_str} | pos={position} | add={len(to_add)}', flush=True)
			continue

		if not to_add:
			print(f'[{pos}/{total}] ALREADY PRESENT: {lang}:{title}', flush=True)
			receipts.append({'lang': lang, 'title': title, 'status': 'already_present', 'files': [fn for fn, _ in edit['files']]})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			continue

		block = '\n'.join(_format_thumb(lang, fn, cap) for fn, cap in to_add)
		if position == 'before':
			page.text = text.replace(anchor, f'{block}\n\n{anchor}', 1)
		else:
			page.text = text.replace(anchor, f'{anchor}\n{block}', 1)
		page.save(summary=edit['summary'], minor=False)
		receipts.append({'lang': lang, 'title': title, 'status': 'updated', 'files': [fn for fn, _ in to_add]})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{pos}/{total}] UPDATED: {lang}:{title}', flush=True)
		time.sleep(0.5)

	mode = 'DRY-RUN' if dry_run else 'LIVE'
	print(f'WIKIPEDIA WAVE 15 {mode} COMPLETE: {total}/{total}', flush=True)


if __name__ == '__main__':
	main()
