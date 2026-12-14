'''Embed Batch 44-47 cultural artifacts across 8 Wikipedia languages.

Covers 78 articles across `be`, `be-tarask`, `ru`, `pl`, `uk`, `en`, `de`, and `lt`:
- Dobrush Paper Mill 19th-century estate plan
- Homiel City Government 1919-1920 5-ruble emergency bona
- 1933 WIG Smorgonie 1:100,000 map & 1930s Plan Miasta Slonima 1:25,000
- Kandrat Liejka Snatworny Mak autograph manuscript
- Yehuda Pen paintings (Pinsk & National Historical Museum)
- Museum of Belarusian Polesie masterpieces (Pen, Aivazovsky, Bogolyubov, Zhuravlev, Bogdanov-Belsky)
- January Suchodolski 1832 Surrender of Abbas-Abad Fortress
- Ruzhany Palace 3K 1701 Still Life with Game
- Tadeusz Maria Rostworowski 1904 Immaculate Conception
- West Belarusian periodicals (Bielaruskaja borc, Praleski, Zaranka, Slach Moladzi, Kraj)
- High-res interwar postcards of Pastavy, Slabodka, Maladziecna
- 1891 Vilna Museum of Antiquities photographic catalog plates
- 1901-1921 architectural plan of Nesvizh Town Hall

Supports `--dry-run` anchor verification and idempotency via `wikipedia_wave9_receipts.json`.
'''

import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR


EDITS: list[dict[str, Any]] = [
	# --- 1. Dobrush Paper Mill 19th c. estate map (Batch 44) ---
	{
		'lang': 'be',
		'title': 'Добрушская папяровая фабрыка',
		'anchor': '== Гісторыя ==',
		'files': [('Plan of the Lands of the Dobrush Paper Mill (19th century) - Dobrush Museum.jpg', 'План зямель Добрушскай папяровай фабрыкі (XIX ст., Добрушскі краязнаўчы музей)')],
		'summary': 'Дададзены гістарычны план зямель Добрушскай папяровай фабрыкі XIX ст. (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Добрушская бумажная фабрика',
		'anchor': '== История ==',
		'files': [('Plan of the Lands of the Dobrush Paper Mill (19th century) - Dobrush Museum.jpg', 'План земель Добрушской писчебумажной фабрики (XIX век, Добрушский краеведческий музей)')],
		'summary': 'Добавлен исторический план земель Добрушской бумажной фабрики XIX века (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Добруш',
		'anchor': '== Гісторыя ==',
		'files': [('Plan of the Lands of the Dobrush Paper Mill (19th century) - Dobrush Museum.jpg', 'Плян земляў Добрускай папяровай фабрыкі (XIX ст.)')],
		'summary': 'Дададзены гістарычны плян земляў Добрускай папяровай фабрыкі (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Dobrusz',
		'anchor': '== Historia ==',
		'files': [('Plan of the Lands of the Dobrush Paper Mill (19th century) - Dobrush Museum.jpg', 'XIX-wieczny plan gruntów papierni w Dobruszu')],
		'summary': 'Dodano XIX-wieczny plan gruntów papierni w Dobruszu (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Добруш',
		'anchor': '== Історія ==',
		'files': [('Plan of the Lands of the Dobrush Paper Mill (19th century) - Dobrush Museum.jpg', 'План земель Добруської паперової фабрики (XIX ст.)')],
		'summary': 'Додано історичний план земель Добруської паперової фабрики XIX ст. (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Dobrush',
		'anchor': '== History ==',
		'files': [('Plan of the Lands of the Dobrush Paper Mill (19th century) - Dobrush Museum.jpg', '19th-century manuscript map of the Dobrush Paper Mill lands (Dobrush Museum)')],
		'summary': 'Added 19th-century Dobrush Paper Mill estate map from dkmf.by',
	},

	# --- 2. Homiel City 1919-1920 5-ruble emergency bona (Batch 44) ---
	{
		'lang': 'be',
		'title': 'Гомель',
		'anchor': '== Гісторыя ==',
		'files': [('Homiel City Government 5 Rubles local emergency banknote with Homiel coat of arms (1919-1920) - Gomel Palace and Park Ensemble.jpg', 'Мясцовая бона Гомельскай гарадской управы наміналам 5 рублёў з гербам Гомеля (1919—1920)')],
		'summary': 'Дададзена мясцовая гомельская бона 1919—1920 гг. з гербам горада (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Гомель',
		'anchor': '== Гісторыя ==',
		'files': [('Homiel City Government 5 Rubles local emergency banknote with Homiel coat of arms (1919-1920) - Gomel Palace and Park Ensemble.jpg', 'Мясцовая бона Гомельскай гарадзкой управы наміналам 5 рублёў з гербам Гомля (1919—1920)')],
		'summary': 'Дададзена мясцовая гомельская бона 1919—1920 гг. з гербам места (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Гомель',
		'anchor': '== История ==',
		'files': [('Homiel City Government 5 Rubles local emergency banknote with Homiel coat of arms (1919-1920) - Gomel Palace and Park Ensemble.jpg', 'Местная бона Гомельской городской управы номиналом 5 рублей с гербом Гомеля (1919—1920)')],
		'summary': 'Добавлена местная гомельская бона 1919—1920 гг. с гербом города (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Гомель',
		'anchor': '== Історія ==',
		'files': [('Homiel City Government 5 Rubles local emergency banknote with Homiel coat of arms (1919-1920) - Gomel Palace and Park Ensemble.jpg', 'Місцева бона Гомельської міської управи номіналом 5 рублів із гербом Гомеля (1919—1920)')],
		'summary': 'Додано місцеву гомельську бону 1919—1920 рр. із гербом міста (dkmf.by)',
	},

	# --- 3. 1933 WIG Topographic Map of Smorgonie (Batch 44) ---
	{
		'lang': 'be',
		'title': 'Смаргонь',
		'anchor': '== Гісторыя ==',
		'files': [('WIG 1-100000 topographic map Pas 31 Slup 43 Smorgonie (Warsaw, 1933) - Smarhon Museum.jpg', 'Тапаграфічная карта WIG «Smorgonie» 1:100 000 (Варшава, 1933)')],
		'summary': 'Дададзена тапаграфічная карта Смаргоні 1933 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Смаргонь',
		'anchor': '== Гісторыя ==',
		'files': [('WIG 1-100000 topographic map Pas 31 Slup 43 Smorgonie (Warsaw, 1933) - Smarhon Museum.jpg', 'Тапаграфічная мапа WIG «Smorgonie» 1:100 000 (Варшава, 1933)')],
		'summary': 'Дададзена тапаграфічная мапа Смаргоні 1933 году (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Сморгонь',
		'anchor': '== История ==',
		'files': [('WIG 1-100000 topographic map Pas 31 Slup 43 Smorgonie (Warsaw, 1933) - Smarhon Museum.jpg', 'Топографическая карта WIG «Smorgonie» 1:100 000 (Варшава, 1933)')],
		'summary': 'Добавлена топографическая карта Сморгони 1933 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Smorgonie',
		'anchor': '== Historia ==',
		'files': [('WIG 1-100000 topographic map Pas 31 Slup 43 Smorgonie (Warsaw, 1933) - Smarhon Museum.jpg', 'Mapa topograficzna WIG 1:100 000 „Smorgonie” (Warszawa, 1933)')],
		'summary': 'Dodano mapę topograficzną WIG Smorgonie z 1933 roku (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Smurgainys',
		'anchor': '== Istorija ==',
		'files': [('WIG 1-100000 topographic map Pas 31 Slup 43 Smorgonie (Warsaw, 1933) - Smarhon Museum.jpg', '1933 m. WIG topografinis žemėlapis „Smorgonie“ (1:100 000)')],
		'summary': 'Pridėtas 1933 m. Smurgainių topografinis žemėlapis (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Сморгонь',
		'anchor': '== Географія ==',
		'files': [('WIG 1-100000 topographic map Pas 31 Slup 43 Smorgonie (Warsaw, 1933) - Smarhon Museum.jpg', 'Топографічна карта WIG «Smorgonie» 1:100 000 (1933)')],
		'summary': 'Додано топографічну карту Сморгоні 1933 року (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Smarhon',
		'anchor': '==History==',
		'files': [('WIG 1-100000 topographic map Pas 31 Slup 43 Smorgonie (Warsaw, 1933) - Smarhon Museum.jpg', '1933 Polish WIG 1:100,000 topographic map of Smarhon and vicinity')],
		'summary': 'Added 1933 topographic map of Smarhon from dkmf.by',
	},
	{
		'lang': 'de',
		'title': 'Smarhon',
		'anchor': '== Geografie ==',
		'files': [('WIG 1-100000 topographic map Pas 31 Slup 43 Smorgonie (Warsaw, 1933) - Smarhon Museum.jpg', 'Topografische Karte von Smarhon (WIG 1:100.000, 1933)')],
		'summary': 'Topografische Karte von Smarhon (1933) aus dkmf.by ergänzt',
	},

	# --- 4. 1930s Plan Miasta Slonima & pre-1917 Slonim postcard (Batches 44 & 46) ---
	{
		'lang': 'be',
		'title': 'Слонім',
		'anchor': '== Гісторыя ==',
		'files': [
			('Plan Miasta Slonima 1-25000 with Shchara river view (J. M. Ryppe bookshop, 1930s) - Slonim Museum.jpg', 'План горада Слоніма 1:25 000 (1930-я гг., Слонімскі краязнаўчы музей)'),
			('Slonim Paradnaya Street Ulica Paradna historical postcard (1901-1917) - Slonim Museum.jpg', 'Парадная вуліца ў Слоніме, паштоўка пачатку XX ст.'),
		],
		'summary': 'Дададзены гістарычны план Слоніма 1930-х гг. і паштоўка пачатку XX ст. (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Слонім',
		'anchor': '== Гісторыя ==',
		'files': [
			('Plan Miasta Slonima 1-25000 with Shchara river view (J. M. Ryppe bookshop, 1930s) - Slonim Museum.jpg', 'Плян места Слоніма 1:25 000 (1930-я гг.)'),
			('Slonim Paradnaya Street Ulica Paradna historical postcard (1901-1917) - Slonim Museum.jpg', 'Парадная вуліца ў Слоніме, паштоўка пачатку XX ст.'),
		],
		'summary': 'Дададзены гістарычны плян Слоніма і паштоўка пачатку XX ст. (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Слоним',
		'anchor': '== История ==',
		'files': [('Plan Miasta Slonima 1-25000 with Shchara river view (J. M. Ryppe bookshop, 1930s) - Slonim Museum.jpg', 'План города Слонима 1:25 000 (1930-е гг., Слонимский краеведческий музей)')],
		'summary': 'Добавлен исторический план города Слонима 1930-х гг. (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Słonim',
		'anchor': '== Historia ==',
		'files': [('Plan Miasta Slonima 1-25000 with Shchara river view (J. M. Ryppe bookshop, 1930s) - Slonim Museum.jpg', 'Plan Miasta Słonima 1:25 000 z lat 30. XX wieku (nakładem księgarni J. M. Ryppa)')],
		'summary': 'Dodano międzywojenny plan miasta Słonima z lat 30. XX w. (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Слонім',
		'anchor': '== Історія ==',
		'files': [('Plan Miasta Slonima 1-25000 with Shchara river view (J. M. Ryppe bookshop, 1930s) - Slonim Museum.jpg', 'План міста Слоніма 1:25 000 (1930-ті рр.)')],
		'summary': 'Додано міжвоєнний план міста Слоніма 1930-х рр. (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Slonim',
		'anchor': '==History==',
		'files': [('Plan Miasta Slonima 1-25000 with Shchara river view (J. M. Ryppe bookshop, 1930s) - Slonim Museum.jpg', '1930s town plan of Slonim (1:25,000) with inset view of the Shchara River')],
		'summary': 'Added 1930s town plan of Slonim from dkmf.by',
	},
	{
		'lang': 'de',
		'title': 'Slonim',
		'anchor': '== Geschichte ==',
		'files': [('Plan Miasta Slonima 1-25000 with Shchara river view (J. M. Ryppe bookshop, 1930s) - Slonim Museum.jpg', 'Stadtplan von Slonim aus den 1930er Jahren (1:25.000)')],
		'summary': 'Historischen Stadtplan von Slonim (1930er Jahre) aus dkmf.by ergänzt',
	},
	{
		'lang': 'lt',
		'title': 'Slanimas',
		'anchor': '== Istorija ==',
		'files': [('Plan Miasta Slonima 1-25000 with Shchara river view (J. M. Ryppe bookshop, 1930s) - Slonim Museum.jpg', 'XX a. 4-ojo dešimtmečio Slanimo miesto planas (1:25 000)')],
		'summary': 'Pridėtas XX a. 4-ojo dešimtmečio Slanimo miesto planas (dkmf.by)',
	},

	# --- 5. Kandrat Liejka autograph manuscript (Batch 44) ---
	{
		'lang': 'be',
		'title': 'Кандрат Лейка',
		'anchor': '== Творчасць ==',
		'files': [('Kandrat Liejka - Snatworny Mak autograph play manuscript (early 20th century) - Hudzievichy Museum.jpg', 'Аўтограф п’есы Кандрата Лейкі «Snatworny Mak» (Гудзевіцкі літаратурна-краязнаўчы музей)')],
		'summary': 'Дададзены рукапіс п’есы Кандрата Лейкі «Snatworny Mak» (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Кандрат Лейка',
		'anchor': '== Творы ==',
		'files': [('Kandrat Liejka - Snatworny Mak autograph play manuscript (early 20th century) - Hudzievichy Museum.jpg', 'Аўтограф п’есы Кандрата Лейкі «Snatworny Mak» (Гудзевіцкі музэй)')],
		'summary': 'Дададзены рукапіс п’есы Кандрата Лейкі «Snatworny Mak» (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Лейка, Кондрат Тодорович',
		'anchor': '== Произведения ==',
		'files': [('Kandrat Liejka - Snatworny Mak autograph play manuscript (early 20th century) - Hudzievichy Museum.jpg', 'Рукопись пьесы Кондрата Лейки «Snatworny Mak» (Гудевичский литературно-краеведческий музей)')],
		'summary': 'Добавлена рукопись пьесы Кондрата Лейки «Snatworny Mak» (dkmf.by)',
	},

	# --- 6. Yehuda Pen & Museum of Belarusian Polesie (Batch 45) ---
	{
		'lang': 'be',
		'title': 'Юдаль Пэн',
		'anchor': '== Творчасць ==',
		'files': [
			('Yehuda Pen - Girl with a Shawl (1890s) - Museum of Belarusian Polesie.jpg', 'Юдаль Пэн. «Дзяўчына з шалем» (1890-я, Музей Беларускага Палесся)'),
			('Yehuda Pen - Portrait of an Old Man - National Historical Museum of Belarus.jpg', 'Юдаль Пэн. «Партрэт старога» (Нацыянальны гістарычны музей Беларусі)'),
		],
		'summary': 'Дададзены творы Юдаля Пэна са збораў беларускіх музеяў (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Юдэль Пэн',
		'anchor': '== Жыцьцяпіс ==',
		'files': [('Yehuda Pen - Girl with a Shawl (1890s) - Museum of Belarusian Polesie.jpg', 'Юдэль Пэн. «Дзяўчына з шалем» (1890-я, Музэй Беларускага Палесься)')],
		'summary': 'Дададзены твор Юдэля Пэна з Музэю Беларускага Палесься (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Пэн, Юдель Моисеевич',
		'anchor': '== Память ==',
		'files': [('Yehuda Pen - Girl with a Shawl (1890s) - Museum of Belarusian Polesie.jpg', 'Юдель Пэн. «Девушка с шалью» (1890-е, Музей Белорусского Полесья)')],
		'summary': 'Добавлена картина Юделя Пэна «Девушка с шалью» из Пинского музея (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Yudel Pen',
		'anchor': '== Career ==',
		'files': [('Yehuda Pen - Girl with a Shawl (1890s) - Museum of Belarusian Polesie.jpg', 'Yehuda Pen, Girl with a Shawl (1890s, Museum of Belarusian Polesie, Pinsk)')],
		'summary': 'Added Yehuda Pen painting Girl with a Shawl from dkmf.by',
	},
	{
		'lang': 'be',
		'title': 'Музей Беларускага Палесся',
		'anchor': '== Экспазіцыя ==',
		'files': [
			('Ivan Aivazovsky - The Sea (1847) - Museum of Belarusian Polesie.jpg', 'Іван Айвазоўскі. «Мора» (1847, са збору Музея Беларускага Палесся)'),
			('Nikolai Bogdanov-Belsky - Beggars (1894) - Museum of Belarusian Polesie.jpg', 'Мікалай Багданаў-Бельскі. «Жабракі» (1894, Музей Беларускага Палесся)'),
		],
		'summary': 'Дададзены творы жывапісу са збору Музея Беларускага Палесся (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Музэй Беларускага Палесься',
		'anchor': '== Гісторыя ==',
		'files': [
			('Ivan Aivazovsky - The Sea (1847) - Museum of Belarusian Polesie.jpg', 'Іван Айвазоўскі. «Мора» (1847, Музэй Беларускага Палесься)'),
			('Firs Zhuravlev - Family Scene (1887) - Museum of Belarusian Polesie.jpg', 'Фірс Жураўлёў. «Сямейная сцэна» (1887, Музэй Беларускага Палесься)'),
		],
		'summary': 'Дададзены творы жывапісу са збору Музэю Беларускага Палесься (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Музей Белорусского Полесья',
		'anchor': '== Описание ==',
		'files': [
			('Ivan Aivazovsky - The Sea (1847) - Museum of Belarusian Polesie.jpg', 'И. К. Айвазовский. «Море» (1847, Музей Белорусского Полесья)'),
			('Alexey Bogolyubov - Parade of the Russian Fleet (1854-1869) - Museum of Belarusian Polesie.jpg', 'А. П. Боголюбов. «Парад русского флота» (Музей Белорусского Полесья)'),
		],
		'summary': 'Добавлены живописные экспонаты из коллекции Музея Белорусского Полесья (dkmf.by)',
	},

	# --- 7. January Suchodolski 1832 Surrender of Abbas-Abad (Batch 45) ---
	{
		'lang': 'be',
		'title': 'Януар Іванавіч Сухадольскі',
		'anchor': '== Творы ==',
		'files': [('January Suchodolski - Surrender of Abbas-Abad Fortress (1832) - Gomel Palace and Park Ensemble.jpg', 'Януар Сухадольскі. «Здача крэпасці Аббас-Аббады» (1832, Гомельскі палацава-паркавы ансамбль)')],
		'summary': 'Дададзена карціна Януара Сухадольскага 1832 года з Гомельскага палаца (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Януар Сухадольскі',
		'anchor': '== Творы ==',
		'files': [('January Suchodolski - Surrender of Abbas-Abad Fortress (1832) - Gomel Palace and Park Ensemble.jpg', 'Януар Сухадольскі. «Здача крэпасьці Абас-Абад» (1832, Гомельскі палацава-паркавы ансамбль)')],
		'summary': 'Дададзена карціна Януара Сухадольскага 1832 году з Гомельскага палацу (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Суходольский, Януарий',
		'anchor': '== Биография ==',
		'files': [('January Suchodolski - Surrender of Abbas-Abad Fortress (1832) - Gomel Palace and Park Ensemble.jpg', 'Януарий Суходольский. «Сдача крепости Аббас-Аббады» (1832, Гомельский дворцово-парковый ансамбль)')],
		'summary': 'Добавлена картина Януария Суходольского 1832 года из коллекции Паскевичей (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'January Suchodolski',
		'anchor': '== Obrazy ==',
		'files': [('January Suchodolski - Surrender of Abbas-Abad Fortress (1832) - Gomel Palace and Park Ensemble.jpg', 'January Suchodolski, Poddanie twierdzy Abbas-Abad (1832, Pałac w Homlu)')],
		'summary': 'Dodano obraz Januarego Suchodolskiego z 1832 r. ze zbiorów w Homlu (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'January Suchodolski',
		'anchor': '==Life==',
		'files': [('January Suchodolski - Surrender of Abbas-Abad Fortress (1832) - Gomel Palace and Park Ensemble.jpg', 'January Suchodolski, Surrender of Abbas-Abad Fortress (1832, Gomel Palace and Park Ensemble)')],
		'summary': 'Added 1832 painting Surrender of Abbas-Abad Fortress by January Suchodolski from dkmf.by',
	},

	# --- 8. Ruzhany Palace 3K 1701 Still Life with Game (Batch 45) ---
	{
		'lang': 'be',
		'title': 'Ружанскі палац',
		'anchor': '== Музей ==',
		'files': [('Still Life with Game, Oysters and Cat (1701) - Ruzhany Palace Complex.jpg', '«Нацюрморт з дзічынай» (1701, са збору Ружанскага палацавага комплексу Сапегаў)')],
		'summary': 'Дададзены нацюрморт 1701 года з экспазіцыі Ружанскага палаца (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Ружанскі палац',
		'anchor': '== Музэй ==',
		'files': [('Still Life with Game, Oysters and Cat (1701) - Ruzhany Palace Complex.jpg', '«Нацюрморт зь дзічынай» (1701, Ружанскі палацавы комплекс роду Сапегаў)')],
		'summary': 'Дададзены нацюрморт 1701 году са збору Ружанскага палацу (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Ружанский дворец',
		'anchor': '== Музей ==',
		'files': [('Still Life with Game, Oysters and Cat (1701) - Ruzhany Palace Complex.jpg', '«Натюрморт с дичью» (1701, экспозиция Ружанского дворцового комплекса Сапег)')],
		'summary': 'Добавлена картина 1701 года из коллекции Ружанского дворца (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Pałac w Różanie',
		'anchor': '== Historia ==',
		'files': [('Still Life with Game, Oysters and Cat (1701) - Ruzhany Palace Complex.jpg', 'Martwa natura z dziczyzną i ostrygami (1701, ze zbiorów pałacu w Różanie)')],
		'summary': 'Dodano obraz z 1701 roku ze zbiorów pałacu w Różanie (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Ружанський палац',
		'anchor': '== Західний флігель. Картинна галерея і бібліотека ==',
		'files': [('Still Life with Game, Oysters and Cat (1701) - Ruzhany Palace Complex.jpg', '«Натюрморт із дичиною» (1701, експозиція Ружанського палацу)')],
		'summary': 'Додано картину 1701 року зі збірки Ружанського палацу (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Ruzhany Palace',
		'anchor': '== History ==',
		'files': [('Still Life with Game, Oysters and Cat (1701) - Ruzhany Palace Complex.jpg', 'Still Life with Game, Oysters and Cat (1701), collection of the Ruzhany Palace Complex Museum')],
		'summary': 'Added 1701 painting from the Ruzhany Palace Complex collection (dkmf.by)',
	},

	# --- 9. Tadeusz Maria Rostworowski 1904 Immaculate Conception (Batch 45) ---
	{
		'lang': 'be',
		'title': 'Тадэвуш Раствароўскі',
		'anchor': '== Творчасць ==',
		'files': [('Tadeusz Maria Rostworowski - Immaculate Conception (1904) - Hrodna Museum of the History of Religion.jpg', 'Тадэвуш Раствароўскі. «Маці Божая Беззаганная» (1904, Гродзенскі музей гісторыі рэлігіі)')],
		'summary': 'Дададзена карціна Тадэвуша Раствароўскага 1904 года (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Ростворовский, Тадеуш',
		'anchor': '== Проекты и постройки ==',
		'files': [('Tadeusz Maria Rostworowski - Immaculate Conception (1904) - Hrodna Museum of the History of Religion.jpg', 'Тадеуш Ростворовский. «Богоматерь Непорочная» (1904, Гродненский музей истории религии)')],
		'summary': 'Добавлена живописная работа Тадеуша Ростворовского 1904 года (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Tadeusz Rostworowski',
		'anchor': '== Życiorys ==',
		'files': [('Tadeusz Maria Rostworowski - Immaculate Conception (1904) - Hrodna Museum of the History of Religion.jpg', 'Tadeusz Maria Rostworowski, Niepokalane Poczęcie (1904, Muzeum Historii Religii w Grodnie)')],
		'summary': 'Dodano obraz Tadeusza Rostworowskiego z 1904 roku (dkmf.by)',
	},

	# --- 10. West Belarusian Periodicals & Kraj (Batch 46) ---
	{
		'lang': 'be',
		'title': 'Беларуская борць',
		'anchor': '== Крыніцы ==',
		'files': [('Bielaruskaja Borc Belarusian beekeeping magazine No. 4-5 cover (Wilno, April-May 1936) - Yakub Kolas Museum.jpg', 'Вокладка часопіса «Беларуская борць» № 4—5 (Вільня, красавік—май 1936)')],
		'summary': 'Дададзена вокладка часопіса «Беларуская борць» 1936 года (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Пралескі (часопіс)',
		'anchor': '== Гл. таксама ==',
		'files': [('Praleski Belarusian childrens magazine Year II No. 1 cover with Franciszak Bahuszewicz (Wilno, January 1935) - Minsk Regional Museum.jpg', 'Вокладка часопіса «Пралескі» № 1 з партрэтам Францішка Багушэвіча (Вільня, студзень 1935)')],
		'summary': 'Дададзена вокладка часопіса «Пралескі» 1935 года (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Заранка (часопіс)',
		'anchor': '== Літаратура ==',
		'files': [('Zaranka Belarusian childrens magazine Year II May 1928 open spread (Wilno, 1928) - Minsk Regional Museum.jpg', 'Разгортка часопіса «Заранка» (Вільня, май 1928)')],
		'summary': 'Дададзена разгортка часопіса «Заранка» 1928 года (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Шлях моладзі',
		'anchor': '== Гісторыя ==',
		'files': [('Slach Moladzi West Belarusian youth magazine No. 1 (100) cover (Wilno, January 1937) - Minsk Regional Museum.jpg', 'Вокладка юбілейнага № 1 (100) часопіса «Шлях моладзі» (Вільня, студзень 1937)')],
		'summary': 'Дададзена вокладка № 1 (100) часопіса «Шлях моладзі» 1937 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Шлях моладзі (1929)',
		'anchor': '== Аўтары ==',
		'files': [('Slach Moladzi West Belarusian youth magazine No. 1 (100) cover (Wilno, January 1937) - Minsk Regional Museum.jpg', 'Вокладка № 1 (100) часопісу «Шлях моладзі» (Вільня, студзень 1937)')],
		'summary': 'Дададзена вокладка № 1 (100) часопісу «Шлях моладзі» 1937 году (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Kraj (tygodnik)',
		'anchor': '== Przypisy ==',
		'files': [('Kraj Polish weekly newspaper Saint Petersburg open spread (1899) - Maksim Bahdanovich Museum.jpg', 'Rozkładówka tygodnika „Kraj” z 1899 roku (Muzeum Literackie Maksima Bahdanowicza)')],
		'summary': 'Dodano rozkładówkę tygodnika Kraj z 1899 roku (dkmf.by)',
	},

	# --- 11. High-Res Postcards of Pastavy, Slabodka, Maladziecna (Batch 46) ---
	{
		'lang': 'be',
		'title': 'Паставы',
		'anchor': '== Гісторыя ==',
		'files': [('Pastavy Rog rynka w Postawach Market Square interwar postcard (1930-1939) - Pastavy Museum.jpg', 'Рыначная плошча ў Паставах на міжваеннай паштоўцы (1930-я гг.)')],
		'summary': 'Дададзена гістарычная паштоўка Пастаў 1930-х гг. (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Паставы',
		'anchor': '== Гісторыя ==',
		'files': [('Pastavy Rog rynka w Postawach Market Square interwar postcard (1930-1939) - Pastavy Museum.jpg', 'Рынак у Паставах на міжваеннай паштоўцы (1930-я гг.)')],
		'summary': 'Дададзена гістарычная паштоўка Паставаў 1930-х гг. (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Поставы',
		'anchor': '== История ==',
		'files': [('Pastavy Rog rynka w Postawach Market Square interwar postcard (1930-1939) - Pastavy Museum.jpg', 'Рыночная площадь в Поставах на межвоенной открытке (1930-е гг.)')],
		'summary': 'Добавлена историческая открытка Постав 1930-х гг. (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Postawy',
		'anchor': '== Historia ==',
		'files': [('Pastavy Rog rynka w Postawach Market Square interwar postcard (1930-1939) - Pastavy Museum.jpg', 'Róg rynku w Postawach na międzywojennej pocztówce (lata 30. XX w.)')],
		'summary': 'Dodano międzywojenną pocztówkę z Postaw (dkmf.by)',
	},
	{
		'lang': 'uk',
		'title': 'Постави',
		'anchor': '== Історія ==',
		'files': [('Pastavy Rog rynka w Postawach Market Square interwar postcard (1930-1939) - Pastavy Museum.jpg', 'Ринкова площа у Поставах на міжвоєнній листівці (1930-ті рр.)')],
		'summary': 'Додано міжвоєнну листівку з Поставів (dkmf.by)',
	},
	{
		'lang': 'en',
		'title': 'Pastavy',
		'anchor': '==History==',
		'files': [('Pastavy Rog rynka w Postawach Market Square interwar postcard (1930-1939) - Pastavy Museum.jpg', 'Market Square in Pastavy on a 1930s postcard (Pastavy Museum)')],
		'summary': 'Added 1930s postcard of Pastavy Market Square from dkmf.by',
	},
	{
		'lang': 'de',
		'title': 'Pastawy',
		'anchor': '== Geschichte ==',
		'files': [('Pastavy Rog rynka w Postawach Market Square interwar postcard (1930-1939) - Pastavy Museum.jpg', 'Marktplatz von Pastawy auf einer Postkarte der 1930er Jahre')],
		'summary': 'Historische Postkarte von Pastawy (1930er Jahre) aus dkmf.by ergänzt',
	},
	{
		'lang': 'lt',
		'title': 'Pastovys',
		'anchor': '== Istorija ==',
		'files': [('Pastavy Rog rynka w Postawach Market Square interwar postcard (1930-1939) - Pastavy Museum.jpg', 'Pastovių turgaus aikštė XX a. 4-ojo dešimtmečio atviruke')],
		'summary': 'Pridėtas XX a. 4-ojo dešimtmečio Pastovių atvirukas (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Слабодка (Браслаўскі раён)',
		'anchor': '== Гісторыя ==',
		'files': [('Slabodka Braslau District main street and church interwar postcard (1930-1939) - Braslau Museum.jpg', 'Галоўная вуліца і касцёл у Слабодцы на міжваеннай паштоўцы (1930-я гг.)')],
		'summary': 'Дададзена міжваенная паштоўка Слабодкі Браслаўскага раёна (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Слабодка (Браслаўскі раён)',
		'anchor': '== Гісторыя ==',
		'files': [('Slabodka Braslau District main street and church interwar postcard (1930-1939) - Braslau Museum.jpg', 'Вуліца і касьцёл у Слабодцы на міжваеннай паштоўцы (1930-я гг.)')],
		'summary': 'Дададзена міжваенная паштоўка Слабодкі Браслаўскага раёну (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Слободка (Браславский район)',
		'anchor': '== История ==',
		'files': [('Slabodka Braslau District main street and church interwar postcard (1930-1939) - Braslau Museum.jpg', 'Улица и костёл в Слободке на межвоенной открытке (1930-е гг.)')],
		'summary': 'Добавлена межвоенная открытка Слободки Браславского района (dkmf.by)',
	},
	{
		'lang': 'be',
		'title': 'Маладзечна',
		'anchor': '== Гісторыя ==',
		'files': [
			('Maladziecna Teachers Seminary historical postcard (1901-1915) - Minsk Regional Museum.jpg', 'Маладзечанская настаўніцкая семінарыя на паштоўцы пачатку XX ст.'),
			('Maladziecna Triumphal Arch City Gate postcard (1921-1939) - Minsk Regional Museum.jpg', 'Трыумфальная арка (Гарадская брама) у Маладзечне (1920—1930-я гг.)'),
		],
		'summary': 'Дададзены гістарычныя паштоўкі Маладзечна (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Маладэчна',
		'anchor': '== Гісторыя ==',
		'files': [
			('Maladziecna Teachers Seminary historical postcard (1901-1915) - Minsk Regional Museum.jpg', 'Маладэчанская настаўніцкая сэмінарыя на паштоўцы пачатку XX ст.'),
			('Maladziecna Triumphal Arch City Gate postcard (1921-1939) - Minsk Regional Museum.jpg', 'Трыюмфальная арка ў Маладэчне (1920—1930-я гг.)'),
		],
		'summary': 'Дададзены гістарычныя паштоўкі Маладэчна (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Молодечно',
		'anchor': '== История ==',
		'files': [('Maladziecna Triumphal Arch City Gate postcard (1921-1939) - Minsk Regional Museum.jpg', 'Городские ворота (Триумфальная арка) в Молодечно на открытке 1920—1930-х гг.')],
		'summary': 'Добавлена историческая открытка с Триумфальной аркой в Молодечно (dkmf.by)',
	},

	# --- 12. 1891 Vilna Museum of Antiquities Plates (Batch 47) ---
	{
		'lang': 'be',
		'title': 'Віленскі музей старажытнасцей',
		'anchor': '== Сучасны лёс экспанатаў ==',
		'files': [
			('Vilna Museum of Antiquities photographic catalog plate Exhibition Halls (1891) - Lahoysk Museum.jpg', 'Залы Віленскага музея старажытнасцей, фоталіст з каталога 1891 года (Лагойскі музей)'),
			('Vilna Museum of Antiquities photographic catalog plate medieval chains and enkolpions Table II (1891) - Lahoysk Museum.jpg', 'Табліца II з каталога Віленскага музея старажытнасцей 1891 года'),
		],
		'summary': 'Дададзены арыгінальныя фоталісты з каталога Віленскага музея старажытнасцей 1891 года (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Віленскі музэй старажытнасьцяў',
		'anchor': '== Гісторыя ==',
		'files': [('Vilna Museum of Antiquities photographic catalog plate Exhibition Halls (1891) - Lahoysk Museum.jpg', 'Залы Віленскага музэю старажытнасьцяў з каталёгу 1891 году (Лагойскі музэй)')],
		'summary': 'Дададзены фоталіст з каталёгу Віленскага музэю старажытнасьцяў 1891 году (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Muzeum Starożytności w Wilnie',
		'anchor': '== Przypisy ==',
		'files': [('Vilna Museum of Antiquities photographic catalog plate Exhibition Halls (1891) - Lahoysk Museum.jpg', 'Sale Muzeum Starożytności w Wilnie, tablica fotograficzna z katalogu z 1891 r.')],
		'summary': 'Dodano tablicę fotograficzną z katalogu Muzeum Starożytności w Wilnie z 1891 r. (dkmf.by)',
	},
	{
		'lang': 'lt',
		'title': 'Vilniaus Senienų muziejus',
		'anchor': '== Nuorodos ==',
		'files': [('Vilna Museum of Antiquities photographic catalog plate Exhibition Halls (1891) - Lahoysk Museum.jpg', 'Vilniaus Senienų muziejaus salės, 1891 m. katalogo nuotrauka')],
		'summary': 'Pridėta 1891 m. Vilniaus Senienų muziejaus katalogo nuotrauka (dkmf.by)',
	},

	# --- 13. Nesvizh Town Hall 1901-1921 Architectural Survey Plan (Batch 47) ---
	{
		'lang': 'be',
		'title': 'Нясвіжская ратуша',
		'anchor': '== Архітэктура ==',
		'files': [('Projekt istniejacego gmachu Magistratu w Nieswiezu architectural plan of Nesvizh Town Hall (1901-1921) - Nesvizh Museum.jpg', 'Абмерны архітэктурны план Нясвіжскай ратушы (1901—1921, Музей-запаведнік «Нясвіж»)')],
		'summary': 'Дададзены гістарычны архітэктурны план Нясвіжскай ратушы 1901—1921 гг. (dkmf.by)',
	},
	{
		'lang': 'be-tarask',
		'title': 'Нясьвіская ратуша',
		'anchor': '== Архітэктура ==',
		'files': [('Projekt istniejacego gmachu Magistratu w Nieswiezu architectural plan of Nesvizh Town Hall (1901-1921) - Nesvizh Museum.jpg', 'Абмерны архітэктурны плян Нясьвіскай ратушы (1901—1921)')],
		'summary': 'Дададзены гістарычны архітэктурны плян Нясьвіскай ратушы (dkmf.by)',
	},
	{
		'lang': 'ru',
		'title': 'Несвижская ратуша',
		'anchor': '== История ==',
		'files': [('Projekt istniejacego gmachu Magistratu w Nieswiezu architectural plan of Nesvizh Town Hall (1901-1921) - Nesvizh Museum.jpg', 'Архитектурный план Несвижской ратуши (1901—1921, музей-заповедник «Несвиж»)')],
		'summary': 'Добавлен исторический архитектурный план Несвижской ратуши 1901—1921 гг. (dkmf.by)',
	},
	{
		'lang': 'pl',
		'title': 'Ratusz w Nieświeżu',
		'anchor': '== Historia ==',
		'files': [('Projekt istniejacego gmachu Magistratu w Nieswiezu architectural plan of Nesvizh Town Hall (1901-1921) - Nesvizh Museum.jpg', 'Projekt istniejącego gmachu Magistratu w Nieświeżu (1901–1921)')],
		'summary': 'Dodano historyczny plan architektoniczny Ratusza w Nieświeżu (dkmf.by)',
	},
]


def _file_prefix(lang: str) -> str:
	'''Return localized File namespace prefix for a Wikipedia language.'''
	return {
		'be': 'Файл',
		'be-tarask': 'Файл',
		'ru': 'Файл',
		'uk': 'Файл',
		'pl': 'Plik',
		'de': 'Datei',
		'lt': 'Vaizdas',
		'en': 'File',
	}.get(lang, 'File')


def main() -> None:
	'''Dry-run anchor check or apply live Wikipedia Wave 9 edits.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	receipts_path = Path('wikipedia_wave9_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists() and not dry_run:
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done = {(r['lang'], r['title']) for r in receipts if r.get('status') in ('updated', 'already_embedded')}

	sites: dict[str, Any] = {}
	total = len(EDITS)
	for idx, spec in enumerate(EDITS, start=1):
		lang = spec['lang']
		title = spec['title']
		if not dry_run and (lang, title) in done:
			print(f'[{idx}/{total}] Already done: {lang}:{title}', flush=True)
			continue
		if lang not in sites:
			s = pywikibot.Site(lang, 'wikipedia')
			if not dry_run:
				s.login()
			sites[lang] = s
		page = pywikibot.Page(sites[lang], title)
		if not page.exists():
			raise RuntimeError(f'Missing page: {lang}:{title}')
		text = page.text
		anchor = spec['anchor']
		if anchor not in text:
			raise RuntimeError(f'Anchor {anchor!r} not found on {lang}:{title}')

		missing_files = [
			(fn, cap)
			for fn, cap in spec['files']
			if fn not in text and fn.replace(' ', '_') not in text
		]
		if not missing_files:
			print(f'[{idx}/{total}] Already embedded: {lang}:{title}', flush=True)
			if not dry_run:
				receipts.append({'lang': lang, 'title': title, 'status': 'already_embedded', 'files': [f for f, _ in spec['files']]})
				receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			continue

		if dry_run:
			print(f'[{idx}/{total}] DRY-RUN OK: {lang}:{title} ({len(missing_files)} files)', flush=True)
			continue

		prefix = _file_prefix(lang)
		block = '\n'.join(f'[[{prefix}:{fn}|thumb|{cap}]]' for fn, cap in missing_files)
		# Insert immediately after the anchor heading (or before it if anchor is References/Links)
		ref_anchors = (
			'== Крыніцы ==', '== Літаратура ==', '== Гл. таксама ==',
			'== Аўтары ==', '== Przypisy ==', '== Nuorodos ==',
		)
		if anchor in ref_anchors:
			new_text = text.replace(anchor, f'{block}\n\n{anchor}', 1)
		else:
			new_text = text.replace(anchor, f'{anchor}\n{block}', 1)

		page.text = new_text
		page.save(summary=spec['summary'])
		print(f'[{idx}/{total}] UPDATED: {lang}:{title}', flush=True)
		receipts.append({
			'lang': lang,
			'title': title,
			'status': 'updated',
			'files': [f for f, _ in missing_files],
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		time.sleep(0.5)

	if dry_run:
		print(f'WIKIPEDIA WAVE 9 DRY-RUN COMPLETE: {total}/{total}', flush=True)
	else:
		print(f'WIKIPEDIA WAVE 9 LIVE COMPLETE: {total}/{total}', flush=True)


if __name__ == '__main__':
	main()
