'''Upload Batch 3: 27 visually & legally verified pre-1906 regional Belarusian artifacts from dkmf.by.

Covers archival photographs (Frantsishak Bahushevich & family, Maksim Bahdanovich
& family, Eliza Orzeszkowa, Hrodna & Lyuban historical photos), 1792-1899 historic
banknotes/assignats, and 19th-century historical engravings from Belarusian museums.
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


REGIONAL_SPECS: list[dict[str, Any]] = [
	{
		'slug': 'fotografiia-galai-semen-sredi-sosluzhivtcev',
		'filename': 'Semyon Halai among fellow hussars of the Life Guards (c. 1901) - Lyuban Museum.jpg',
		'date_wt': '{{circa|1901}}',
		'en': 'Historical group photograph (c. 1901) showing Semyon Halai among fellow hussars of the Life Guards Hussar Regiment. Collection of the Lyuban Museum of People\'s Glory.',
		'be': 'Гістарычны групавы фотаздымак (каля 1901): Галай Сямён сярод саслужыўцаў — гусараў лейб-гвардыі Екацярынінскага гусарскага палка. З фондаў Любанскага музея народнай славы.',
		'ru': 'Историческая групповая фотография (ок. 1901): Галай Семён среди сослуживцев — гусаров лейб-гвардии Екатерининского гусарского полка. Из фондов Любанского музея народной славы.',
		'cats': ('Hussars of Russia', '1900s photographs of Belarus', '1901 in Belarus'),
	},
	{
		'slug': 'fotografiia-sulim-s-odnopolchanami',
		'filename': 'Sulim with fellow soldiers by a river (c. 1901) - Lyuban Museum.jpg',
		'date_wt': '{{circa|1901}}',
		'en': 'Historical photograph (c. 1901) depicting Sulim (born 1881, resident of Nezhyn village, Lyuban District; repressed in 1937 and rehabilitated in 1963) with fellow soldiers by a river. Collection of the Lyuban Museum of People\'s Glory.',
		'be': 'Гістарычны фотаздымак (каля 1901): Сулім (1881 г. н., жыхар вёскі Нежын Любанскага раёна, рэпрэсіраваны ў 1937 г., рэабілітаваны ў 1963 г.) з аднапалчанамі. З фондаў Любанскага музея народнай славы.',
		'ru': 'Историческая фотография (ок. 1901): Сулим (1881 г. р., житель деревни Нежин Любанского района, репрессирован в 1937 г., реабилитирован в 1963 г.) с однополчанами. Из фондов Любанского музея народной славы.',
		'cats': ('1900s photographs of Belarus', '1901 in Belarus'),
	},
	{
		'slug': 'fatagrafja-110',
		'filename': 'Frantsishak Bahushevich amateur portrait photograph (1898) - National Historical Museum of Belarus.jpg',
		'date_wt': '1898',
		'en': 'Rare amateur portrait photograph (1898) of Belarusian poet and lawyer Frantsishak Bahushevich (1840–1900). Collection of the National Historical Museum of the Republic of Belarus.',
		'be': 'Аматарскі фотаздымак (1898) беларускага паэта Францішка Багушэвіча (1840—1900). Са збору Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'ru': 'Любительская фотография (1898) белорусского поэта Франтишка Богушевича (1840—1900). Из собрания Национального исторического музея Республики Беларусь.',
		'cats': ('Francišak Bahuševič', 'National Historical Museum of Belarus', '1898 in Belarus', '19th-century photographs of Belarus'),
	},
	{
		'slug': 'fatagrafja-824',
		'filename': 'Valeryan Bahushevich, brother of Frantsishak Bahushevich (1863) - National Historical Museum of Belarus.jpg',
		'date_wt': '1863',
		'en': 'Studio carte-de-visite portrait (1863) of Valeryan Bahushevich, brother of Belarusian poet Frantsishak Bahushevich. Collection of the National Historical Museum of the Republic of Belarus.',
		'be': 'Студыйны фотапартрэт (1863): Валер’ян Багушэвіч, брат беларускага паэта Францішка Багушэвіча. Са збору Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'ru': 'Студийный фотопортрет (1863): Валерьян Богушевич, брат белорусского поэта Франтишка Богушевича. Из собрания Национального исторического музея Республики Беларусь.',
		'cats': ('Francišak Bahuševič', 'National Historical Museum of Belarus', '1863 in Belarus', '19th-century photographs of Belarus'),
	},
	{
		'slug': 'fatagrafja-845',
		'filename': 'Severyin Bahushevich, nephew of Frantsishak Bahushevich (1903-1905) - National Historical Museum of Belarus.jpg',
		'date_wt': '{{other date|between|1903|1905}}',
		'en': 'Studio portrait photograph (1903–1905, Leon & Co., St. Petersburg) of Severyin Bahushevich, nephew of Belarusian poet Frantsishak Bahushevich. Collection of the National Historical Museum of the Republic of Belarus.',
		'be': 'Студыйны фотапартрэт (1903—1905, фотамайстэрня Леон і Ко, Санкт-Пецярбург): Северын Багушэвіч, пляменнік паэта Францішка Багушэвіча. Са збору Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'ru': 'Студийный фотопортрет (1903—1905, фотомастерская Леон и Ко, Санкт-Петербург): Северин Богушевич, племянник поэта Франтишка Богушевича. Из собрания Национального исторического музея Республики Беларусь.',
		'cats': ('Francišak Bahuševič', 'National Historical Museum of Belarus', '1900s photographs of Belarus'),
	},
	{
		'slug': 'fatagrafja-436',
		'filename': 'Uladzislau Markouski, neighbor of Frantsishak Bahushevich (1862-1864) - National Historical Museum of Belarus.jpg',
		'date_wt': '{{other date|between|1862|1864}}',
		'en': 'Studio carte-de-visite portrait (1862–1864) of Uladzislau Markouski, neighbor of Belarusian poet Frantsishak Bahushevich. Collection of the National Historical Museum of the Republic of Belarus.',
		'be': 'Студыйны фотапартрэт (1862—1864): Уладзіслаў Маркоўскі, сусед паэта Францішка Багушэвіча. Са збору Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'ru': 'Студийный фотопортрет (1862—1864): Владислав Марковский, сосед поэта Франтишка Богушевича. Из собрания Национального исторического музея Республики Беларусь.',
		'cats': ('Francišak Bahuševič', 'National Historical Museum of Belarus', '19th-century photographs of Belarus'),
	},
	{
		'slug': 'fatagrafja-22',
		'filename': 'Uladzislau Bahushevich full-length studio portrait (1862-1864) - National Historical Museum of Belarus.jpg',
		'date_wt': '{{other date|between|1862|1864}}',
		'en': 'Full-length studio carte-de-visite portrait (1862–1864) of Uladzislau Bahushevich. Collection of the National Historical Museum of the Republic of Belarus.',
		'be': 'Студыйны фотапартрэт ва ўвесь рост (1862—1864): Уладзіслаў Багушэвіч. Са збору Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'ru': 'Студийный фотопортрет во весь рост (1862—1864): Владислав Богушевич. Из собрания Национального исторического музея Республики Беларусь.',
		'cats': ('Francišak Bahuševič', 'National Historical Museum of Belarus', '19th-century photographs of Belarus'),
	},
	{
		'slug': 'fatagrafja-sjamja-bagdanovcha-adam-jagoravch-marija-apanasana-z-dzecm',
		'filename': 'Bahdanovich family - Adam, Maria, Vadzim, Maksim, and Leu Bahdanovich (1895) - Maksim Bahdanovich Museum.jpg',
		'date_wt': '1895',
		'en': 'Group portrait photograph (1895, mounted on passe-partout) of the Bahdanovich family: Adam Bahdanovich, Maria Bahdanovich (née Myakota), and their sons Vadzim, Maksim (future Belarusian national poet), and Leu. Collection of the Literary Museum of Maksim Bahdanovich.',
		'be': 'Групавы фотаздымак (1895, на паспарту): сям’я Багдановічаў — Адам Ягоравіч, Марыя Апанасаўна (народжаная Мякота) з дзецьмі Вадзімам, Максімам і Львом. З фондаў Літаратурнага музея Максіма Багдановіча.',
		'ru': 'Групповая фотография (1895, на паспарту): семья Богдановичей — Адам Егорович, Мария Афанасьевна (урождённая Мякота) с сыновьями Вадимом, Максимом и Львом. Из фондов Литературного музея Максима Богдановича.',
		'cats': ('Maksim Bahdanovich', 'Maryja Bahdanovič', '1895 in Belarus', '19th-century photographs of Belarus'),
	},
	{
		'slug': 'fatagrafja-bagdanovch-marija-apanasana-z-sinam-maksmam-2',
		'filename': 'Maria Bahdanovich with her young son Maksim Bahdanovich, Hrodna (1892-1893) - Maksim Bahdanovich Museum.jpg',
		'date_wt': '{{other date|between|1892|1893}}',
		'en': 'Studio cabinet portrait (1892–1893, Sadowski & Kozłowski photo studio, Hrodna) of Maria Bahdanovich with her young son Maksim Bahdanovich. Collection of the Literary Museum of Maksim Bahdanovich.',
		'be': 'Студыйны фотаздымак (1892—1893, фотамайстэрня Садоўскага і Казлоўскага, Гродна): Марыя Апанасаўна Багдановіч з маленькім сынам Максімам. З фондаў Літаратурнага музея Максіма Багдановіча.',
		'ru': 'Студийная фотография (1892—1893, фотоателье Садовского и Козловского, Гродно): Мария Афанасьевна Богданович с маленьким сыном Максимом. Из фондов Литературного музея Максима Богдановича.',
		'cats': ('Maksim Bahdanovich', 'Maryja Bahdanovič', 'Hrodna', '19th-century photographs of Belarus'),
	},
	{
		'slug': 'fatagrafja-aktav-telsheskaji-z-dachkoji',
		'filename': 'Oktawia Telszewska née Krzywicka with daughter, Hrodna (1863) - Hrodna Museum.jpg',
		'date_wt': '1863',
		'en': 'Historical portrait photograph (Hrodna, 1863) of Oktawia Telszewska (née Krzywicka) with her daughter; reverse inscribed "Pani Oktawia z Krzywickich Telszewska z Corka, Grodno 1863 roku". Collection of the Hrodna State Historical and Archaeological Museum.',
		'be': 'Гістарычны фотаздымак (Гродна, 1863): Актавія з Крывіцкіх Тэльшэўская з дачкой. З фондаў Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'ru': 'Историческая фотография (Гродно, 1863): Октавия из Кривицких Тельшевская с дочерью. Из фондов Гродненского государственного историко-археологического музея.',
		'cats': ('Hrodna State Historico-Archaeological Museum', 'Hrodna', '1863 in Belarus', '19th-century photographs of Belarus'),
	},
	{
		'slug': 'fatagrafja-muzhchina--zhanchina-5',
		'filename': 'Studio portrait of an officer and woman, Hrodna (1905) - Hrodna Museum.jpg',
		'date_wt': '1905',
		'en': 'Studio cabinet portrait (1905) of a woman and a man in uniform. Collection of the Hrodna State Historical and Archaeological Museum.',
		'be': 'Студыйны фотаздымак (1905): мужчына ў мундзіры і жанчына. З фондаў Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'ru': 'Студийная фотография (1905): мужчина в мундире и женщина. Из фондов Гродненского государственного историко-археологического музея.',
		'cats': ('Hrodna State Historico-Archaeological Museum', 'Hrodna', '1905 in Belarus', '1900s photographs of Belarus'),
	},
	{
		'slug': 'fatagrafja-muzhchina-z-velaspedam',
		'filename': 'Man with a bicycle, Z. Ya. Karasik photo studio in Hrodna (1901) - Hrodna Museum.jpg',
		'date_wt': '1901',
		'en': 'Cabinet studio photograph (1901, Z. Ya. Karasik studio, Hrodna) of a man posing with a bicycle. Collection of the Hrodna State Historical and Archaeological Museum.',
		'be': 'Студыйны фотаздымак (1901, фотаатэлье З. Я. Карасіка ў Гродне): мужчына з веласіпедам. З фондаў Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'ru': 'Студийная фотография (1901, фотоателье З. Я. Карасика в Гродно): мужчина с велосипедом. Из фондов Гродненского государственного историко-археологического музея.',
		'cats': ('Hrodna State Historico-Archaeological Museum', 'Hrodna', 'Bicycles in Belarus', '1901 in Belarus', '1900s photographs of Belarus'),
	},
	{
		'slug': 'fatagrafja-antonavi-aljakseji--ljudmla--dzjacnstve',
		'filename': 'Children Alexey and Lyudmila Antonov, Z. Ya. Karasik studio in Hrodna (1898) - Hrodna Museum.jpg',
		'date_wt': '1898',
		'en': 'Cabinet studio portrait (1898, Z. Ya. Karasik studio, Hrodna) of children Alexey and Lyudmila Antonov. Collection of the Hrodna State Historical and Archaeological Museum.',
		'be': 'Студыйны фотаздымак (1898, фотаатэлье З. Я. Карасіка ў Гродне): Аляксей і Людміла Антонавы ў дзяцінстве. З фондаў Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'ru': 'Студийная фотография (1898, фотоателье З. Я. Карасика в Гродно): Алексей и Людмила Антоновы в детстве. Из фондов Гродненского государственного историко-археологического музея.',
		'cats': ('Hrodna State Historico-Archaeological Museum', 'Hrodna', '1898 in Belarus', '19th-century photographs of Belarus'),
	},
	{
		'slug': 'eliza-ozheshko',
		'filename': 'Eliza Orzeszkowa portrait photograph (c. 1904) - Hrodna Museum.jpg',
		'date_wt': '{{circa|1904}}',
		'en': 'Studio cabinet portrait photograph (c. 1904) of writer Eliza Orzeszkowa (1841–1910). Collection of the Hrodna State Historical and Archaeological Museum.',
		'be': 'Студыйны фотапартрэт (каля 1904) пісьменніцы Элізы Ажэшкі (1841—1910). З фондаў Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'ru': 'Студийный фотопортрет (ок. 1904) писательницы Элизы Ожешко (1841—1910). Из фондов Гродненского государственного историко-археологического музея.',
		'cats': ('Eliza Orzeszkowa', 'Hrodna State Historico-Archaeological Museum', '1904 in Belarus', '1900s photographs of Belarus'),
	},
	{
		'slug': 'gosudarstvennaja-assignacija-desjat-rubleji',
		'filename': 'Russian Empire 10-ruble state assignat No. 6021858 (1819) - Kobryn Suvorov Museum.jpg',
		'date_wt': '1819',
		'en': 'Russian Empire 10-ruble State Assignation Bank note (1819, No. 6021858). Collection of the Kobryn Military-Historical Museum named after A. V. Suvorov.',
		'be': 'Дзяржаўная асігнацыя Расійскай імперыі ў 10 рублёў (1819, № 6021858). З фондаў Кобрынскага ваенна-гістарычнага музея імя А. В. Суворава.',
		'ru': 'Государственная ассигнация Российской империи в 10 рублей (1819, № 6021858). Из фондов Кобринского военно-исторического музея имени А. В. Суворова.',
		'cats': ('Banknotes of the Russian Empire', 'Suvorov Museum (Kobrin)', '1819 in Russia'),
	},
	{
		'slug': 'assignat-50-livrov',
		'filename': 'French Republic 50-livre assignat Series 3766 No. 51 (1792) - Kobryn Suvorov Museum.jpg',
		'date_wt': '1792',
		'en': 'French First Republic 50-livre assignat (14 December 1792 issue, Series 3766, No. 51). Collection of the Kobryn Military-Historical Museum named after A. V. Suvorov.',
		'be': 'Французскі асігнат на 50 ліўраў (1792, серыя 3766, № 51). З фондаў Кобрынскага ваенна-гістарычнага музея імя А. В. Суворава.',
		'ru': 'Французский ассигнат на 50 ливров (1792, серия 3766, № 51). Из фондов Кобринского военно-исторического музея имени А. В. Суворова.',
		'cats': ('Assignat', 'Suvorov Museum (Kobrin)', '1792 in France'),
	},
	{
		'slug': 'bilet-bankovskiji-4-zlotih',
		'filename': 'Kosciuszko Uprising 4 Polish zloty treasury note (1794) - Kobryn Suvorov Museum.jpg',
		'date_wt': '1794',
		'en': 'Polish-Lithuanian Commonwealth 4-zloty treasury note (Bilet skarbowy na cztery złote polskie, 1794, issued during the Kościuszko Uprising). Collection of the Kobryn Military-Historical Museum named after A. V. Suvorov.',
		'be': 'Скарбавы білет на чатыры польскія злотыя часоў паўстання Тадэвуша Касцюшкі (1794). З фондаў Кобрынскага ваенна-гістарычнага музея імя А. В. Суворава.',
		'ru': 'Казначейский билет на четыре польских злотых времён восстания Тадеуша Костюшко (1794). Из фондов Кобринского военно-исторического музея имени А. В. Суворова.',
		'cats': ('Banknotes of Poland', 'Kościuszko Uprising', 'Suvorov Museum (Kobrin)', '1794 in Poland'),
	},
	{
		'slug': 'gosudarstvennaja-assignacija-dvadcat-pjat-rubleji',
		'filename': 'Russian Empire 25-ruble state assignat No. 4478470 (1811) - Kobryn Suvorov Museum.jpg',
		'date_wt': '1811',
		'en': 'Russian Empire 25-ruble State Assignation Bank note (1811, No. 4478470). Collection of the Kobryn Military-Historical Museum named after A. V. Suvorov.',
		'be': 'Дзяржаўная асігнацыя Расійскай імперыі ў 25 рублёў (1811, № 4478470). З фондаў Кобрынскага ваенна-гістарычнага музея імя А. В. Суворава.',
		'ru': 'Государственная ассигнация Российской империи в 25 рублей (1811, № 4478470). Из фондов Кобринского военно-исторического музея имени А. В. Суворова.',
		'cats': ('Banknotes of the Russian Empire', 'Suvorov Museum (Kobrin)', '1811 in Russia'),
	},
	{
		'slug': 'znak-denezhnyi-gosudarstvennyi-kreditnyi-bilet-50-piatdesiat-rublei',
		'filename': 'Russian Empire 50-ruble state credit note (1899) - Klichaw Museum.jpg',
		'date_wt': '1899',
		'en': 'Russian Empire 50-ruble state credit note (1899, portrait of Nicholas I, Series АБ 277153). Collection of the Klichaw Museum of Local Lore.',
		'be': 'Дзяржаўны крэдытны білет Расійскай імперыі вартасцю 50 рублёў (1899). З фондаў Клічаўскага краязнаўчага музея.',
		'ru': 'Государственный кредитный билет Российской империи достоинством 50 рублей (1899). Из фондов Кличевского краеведческого музея.',
		'cats': ('Banknotes of the Russian Empire', '1899 in Russia'),
	},
	{
		'slug': 'graficheskiji-list-general-lejitenant--graf-emmanuil-francevich--sen-priest',
		'filename': 'Engraved portrait of Lieutenant General Count Emmanuel de Saint-Priest (1820-1825) - Vawkavysk Bagration Museum.jpg',
		'date_wt': '{{other date|between|1820|1825}}',
		'en': '19th-century engraved portrait (1820–1825) of Lieutenant General Count Emmanuel de Saint-Priest (1776–1814). Collection of the P. I. Bagration Military-Historical Museum in Vawkavysk.',
		'be': 'Графічны партрэт генерал-лейтэнанта графа Эмануіла Францавіча Сен-Пры (1820—1825). З фондаў Ваўкавыскага ваенна-гістарычнага музея імя П. І. Баграціёна.',
		'ru': 'Гравированный портрет генерал-лейтенанта графа Эммануила Францевича Сен-При (1820—1825). Из фондов Волковысского военно-исторического музея имени П. И. Багратиона.',
		'cats': ('Emmanuel de Saint-Priest', 'Military History Museum “Pyotr Bagration”', 'French invasion of Russia'),
	},
	{
		'slug': 'graficheskiji-list-le-comte-emanuel-de-st-priest',
		'filename': 'Le Comte Emanuel de St. Priest engraved portrait (1815-1848) - Vawkavysk Bagration Museum.jpg',
		'date_wt': '{{other date|between|1815|1848}}',
		'en': 'French-captioned engraved portrait "Le Comte Emanuel de St. Priest" (1815–1848). Collection of the P. I. Bagration Military-Historical Museum in Vawkavysk.',
		'be': 'Графічны партрэт «Le Comte Emanuel de St. Priest» (1815—1848). З фондаў Ваўкавыскага ваенна-гістарычнага музея імя П. І. Баграціёна.',
		'ru': 'Гравированный портрет «Le Comte Emanuel de St. Priest» (1815—1848). Из фондов Волковысского военно-исторического музея имени П. И. Багратиона.',
		'cats': ('Emmanuel de Saint-Priest', 'Military History Museum “Pyotr Bagration”', 'French invasion of Russia'),
	},
	{
		'slug': 'graficheskiji-list-krestjanin-pavel-prohorov-narjadivshis-v-kazackoe-plate-zastavil-francuzov-krichat-pardon',
		'filename': 'Peasant Pavel Prokhorov in Cossack dress forcing French soldiers to shout pardon (1813 engraving) - Vawkavysk Bagration Museum.jpg',
		'date_wt': '1813',
		'en': 'Satirical 1812 Patriotic War engraving (1813) depicting peasant Pavel Prokhorov dressed in Cossack attire forcing French soldiers to surrender. Collection of the P. I. Bagration Military-Historical Museum in Vawkavysk.',
		'be': 'Гравюра (1813) часоў вайны 1812 года: «Крестьянинъ Павелъ Прохоровъ, нарядившись въ казацкое платье, заставил французов кричать пардонъ». З фондаў Ваўкавыскага ваенна-гістарычнага музея імя П. І. Баграціёна.',
		'ru': 'Гравюра (1813) времён Отечественной войны 1812 года: «Крестьянинъ Павелъ Прохоровъ, нарядившись въ казацкое платье, заставил французов кричать пардонъ». Из фондов Волковысского военно-исторического музея имени П. И. Багратиона.',
		'cats': ('French invasion of Russia', 'Military History Museum “Pyotr Bagration”'),
	},
	{
		'slug': 'graficheskiji-list-general---lejitenant--alekseji-petrovich--melisino',
		'filename': 'Engraved portrait of Lieutenant General Alexey Petrovich Melissino (1820-1825) - Vawkavysk Bagration Museum.jpg',
		'date_wt': '{{other date|between|1820|1825}}',
		'en': '19th-century engraved portrait (1820–1825) of Russian cavalry general Alexey Petrovich Melissino (1759–1813) in hussar uniform. Collection of the P. I. Bagration Military-Historical Museum in Vawkavysk.',
		'be': 'Графічны партрэт генерал-лейтэнанта Аляксея Пятровіча Мелісіна ў гусарскім мундзіры (1820—1825). З фондаў Ваўкавыскага ваенна-гістарычнага музея імя П. І. Баграціёна.',
		'ru': 'Гравированный портрет генерал-лейтенанта Алексея Петровича Мелиссино в гусарском мундире (1820—1825). Из фондов Волковысского военно-исторического музея имени П. И. Багратиона.',
		'cats': ('French invasion of Russia', 'Military History Museum “Pyotr Bagration”', 'Hussars of Russia'),
	},
	{
		'slug': 'graficheskiji-list-mb-barklaji-de-tolli',
		'filename': 'Engraved portrait of Michael Andreas Barclay de Tolly (1801-1818) - Vawkavysk Bagration Museum.jpg',
		'date_wt': '{{other date|between|1801|1818}}',
		'en': 'Early 19th-century engraved portrait (1801–1818) of Field Marshal Michael Andreas Barclay de Tolly (1761–1818). Collection of the P. I. Bagration Military-Historical Museum in Vawkavysk.',
		'be': 'Графічны партрэт Міхаіла Багданавіча Барклая-дэ-Толі (1801—1818). З фондаў Ваўкавыскага ваенна-гістарычнага музея імя П. І. Баграціёна.',
		'ru': 'Гравированный портрет Михаила Богдановича Барклая-де-Толли (1801—1818). Из фондов Волковысского военно-исторического музея имени П. И. Багратиона.',
		'cats': ('Michael Andreas Barclay de Tolly', 'Military History Museum “Pyotr Bagration”', 'French invasion of Russia'),
	},
	{
		'slug': 'graficheskiji-list-feldmarschall-lucher',
		'filename': 'Feldmarschall Blucher full-length engraving (1871-1900) - Vawkavysk Bagration Museum.jpg',
		'date_wt': '{{other date|between|1871|1900}}',
		'en': '19th-century engraved full-length portrait "Feldmarschall Blücher" depicting Prussian Field Marshal Gebhard Leberecht von Blücher (1742–1819). Collection of the P. I. Bagration Military-Historical Museum in Vawkavysk.',
		'be': 'Графічны партрэт у поўны рост «Feldmarschall Blücher» (1871—1900). З фондаў Ваўкавыскага ваенна-гістарычнага музея імя П. І. Баграціёна.',
		'ru': 'Гравированный портрет в полный рост «Feldmarschall Blücher» (1871—1900). Из фондов Волковысского военно-исторического музея имени П. И. Багратиона.',
		'cats': ('Gebhard Leberecht von Blücher', 'Military History Museum “Pyotr Bagration”'),
	},
	{
		'slug': 'graficheskiji-list-aleksandrov---nadezhda-durova',
		'filename': 'Nadezhda Durova (Alexandrov) lithograph portrait (1839) - Vawkavysk Bagration Museum.jpg',
		'date_wt': '1839',
		'en': 'Lithograph portrait (1839, after an 1836 portrait) of cavalry officer and writer Nadezhda Durova ("Alexandrov", 1783–1866) wearing the Cross of St. George. Collection of the P. I. Bagration Military-Historical Museum in Vawkavysk.',
		'be': 'Літаграфічны партрэт Надзеі Андрэеўны Дуравай («Александровъ», 1839) з Георгіеўскім крыжам. З фондаў Ваўкавыскага ваенна-гістарычнага музея імя П. І. Баграціёна.',
		'ru': 'Литографический портрет Надежды Андреевны Дуровой («Александровъ», 1839) с Георгиевским крестом. Из фондов Волковысского военно-исторического музея имени П. И. Багратиона.',
		'cats': ('Nadezhda Durova', 'Military History Museum “Pyotr Bagration”', 'French invasion of Russia'),
	},
	{
		'slug': 'graficheskiji-list-karnjushka-chihirin',
		'filename': 'Kornyushka Chikhirin 1812 Patriotic War broadside engraving (1812-1813) - Vawkavysk Bagration Museum.jpg',
		'date_wt': '{{other date|between|1812|1813}}',
		'en': 'Satirical 1812 Patriotic War lubok broadside engraving "Kornyushka Chikhirin" (1812–1813). Collection of the P. I. Bagration Military-Historical Museum in Vawkavysk.',
		'be': 'Сатырычны лубок часоў вайны 1812 года «Корнюшка Чихиринъ» (1812—1813). З фондаў Ваўкавыскага ваенна-гістарычнага музея імя П. І. Баграціёна.',
		'ru': 'Сатирический лубок времён Отечественной войны 1812 года «Корнюшка Чихиринъ» (1812—1813). Из фондов Волковысского военно-исторического музея имени П. И. Багратиона.',
		'cats': ('French invasion of Russia', 'Military History Museum “Pyotr Bagration”'),
	},
	{
		'slug': 'graficheskiji-list-portret-grafa-speranskogo-mm',
		'filename': 'Engraved portrait of Count Mikhail Speransky (1890-1901) - Mogilev Regional Museum.jpg',
		'date_wt': '{{other date|between|1890|1901}}',
		'en': 'Photogravure portrait (1890–1901) of Russian statesman Count Mikhail Speransky (1772–1839) seated at a desk with papers. Collection of the Mogilev Regional Museum of Local Lore.',
		'be': 'Фотатынтагравюра (1890—1901): партрэт графа Міхаіла Міхайлавіча Сперанскага. З фондаў Магілёўскага абласнога краязнаўчага музея.',
		'ru': 'Фототинтогравюра (1890—1901): портрет графа Михаила Михайловича Сперанского. Из фондов Могилёвского областного краеведческого музея.',
		'cats': ('Mikhail Speransky',),
	},
]


def main() -> None:
	'''Upload all 28 visually verified Batch 3 regional Belarusian artifacts.'''
	os.environ['PYWIKIBOT_DIR'] = DEFAULT_PYWIKIBOT_DIR
	import pywikibot

	pywikibot.config.put_throttle = 2.5
	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	receipts_path = Path('batch3_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists():
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_slugs = {r['slug'] for r in receipts if r.get('status') in ('uploaded', 'duplicate_sha1')}

	reg_dir = Path('downloads/regional')
	total = len(REGIONAL_SPECS)

	for idx, spec in enumerate(REGIONAL_SPECS, start=1):
		slug = spec['slug']
		if slug in done_slugs:
			print(f'[{idx}/{total}] Already done: {slug}', flush=True)
			continue

		raw = json.loads((reg_dir / f'{slug}.json').read_text(encoding='utf-8'))
		rec = parse_exhibit_json(raw)
		local_img = reg_dir / f'{slug}.jpg'
		img_bytes = local_img.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()

		decision = evaluate_rights(rec, visual_2d_verified=True, current_year=2026)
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
			description_en=spec['en'],
			description_be=spec['be'],
			description_ru=spec['ru'],
			author_wikitext='{{unknown|author}}',
			date_wikitext=spec['date_wt'],
			categories=spec['cats'],
			image_url=rec.image_urls[0],
			use_artwork_template=False,
		)

		summary = f'Upload public domain artifact from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
		result = upload_to_commons(
			local_path=local_img,
			target_filename=spec['filename'],
			wikitext=wikitext,
			summary=summary,
		)
		if result['sha1'].lower() != sha1_hex.lower() or result['size'] != len(img_bytes):
			raise RuntimeError(f'Post-upload verification mismatch for {slug}: {result}')

		print(f'[{idx}/{total}] UPLOADED {result["title"]}', flush=True)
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
		time.sleep(0.8)


if __name__ == '__main__':
	main()
