'''Upload Batch 32: 64 distinct visually verified pre-1931 historical banknotes and stamp-money.

Covers Imperial Russian paper currency (1898-1915, 1 kopek to 100 rubles, plus
1914 4% Treasury Bond and 1915 Romanov stamp-money), 1917-1918 Russian
Provisional Government ("Kerenki", American Bank Note Co. 100 rubles, Freedom
Loan coupons), Russian Civil War regional issues (Don Republic Rostov-on-Don,
Armed Forces of South Russia, Kuban Yekaterinodar, Transcaucasian Commissariat,
Siberian Provisional Government, Chita Ataman Semyonov 100 rubles, Yermak 20
kopeks stamp-money, Ukrainian 250 karbovantsiv), RSFSR and early USSR sovznaki
and treasury notes (1918-1925), 1922-1923 Soviet revenue and war-invalids
charity stamps, German Empire 1910 1000 Mark & 1914 2 Mark notes, and 1919
Bank Polski 500 Złotych.

Every item was visually verified as a flat 2D scan on contact sheets, SHA-1
deduplicated against Wikimedia Commons, and verified public domain as an official
state currency/revenue sign exempt in its issuing jurisdiction and expired in
the United States (`PD-US-expired`).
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


# Compact spec rows: (slug, filename, official_tag, date_wt, en_desc, be_desc, ru_desc, categories)
SPECS: list[tuple[str, str, str, str, str, str, str, tuple[str, ...]]] = [
	# --- Imperial Russian Currency, Bonds & Stamp-Money (14) ---
	(
		'null-1-3-1-1',
		'Russian Empire 1 ruble State Credit Note 1898 issue (1914) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1914',
		'Imperial Russian 1 ruble State Credit Note (1898 type, 1914 print). Collection of the Lyuban Museum of People\'s Glory.',
		'Дзяржаўны крэдытны білет Расійскай імперыі 1 рубель (узору 1898 г.). Зборы Любанскага музея народнай славы.',
		'Государственный кредитный билет Российской империи 1 рубль (образца 1898 г.). Из собрания Любанского музея народной славы.',
		('Banknotes of the Russian Empire',),
	),
	(
		'banknot-5-rubleji',
		'Russian Empire 5 rubles State Credit Note 1909 issue - Maksim Bahdanovich Museum.jpg',
		'PD-RU-exempt', '1909',
		'Imperial Russian 5 rubles State Credit Note (1909 issue). Collection of the Maksim Bahdanovich Literary Museum.',
		'Дзяржаўны крэдытны білет Расійскай імперыі 5 рублёў (1909). Зборы Літаратурнага музея Максіма Багдановіча.',
		'Государственный кредитный билет Российской империи 5 рублей (1909). Из собрания Литературного музея Максима Богдановича.',
		('Banknotes of the Russian Empire',),
	),
	(
		'znak-denezhnyi-gosudarstvennyi-kreditnyi-bilet-10-desiat-rublei',
		'Russian Empire 10 rubles State Credit Note 1909 issue - Klichau Museum.jpg',
		'PD-RU-exempt', '1909',
		'Imperial Russian 10 rubles State Credit Note (1909 issue). Collection of the Klichau Museum of Local Lore.',
		'Дзяржаўны крэдытны білет Расійскай імперыі 10 рублёў (1909). Зборы Клічаўскага краязнаўчага музея.',
		'Государственный кредитный билет Российской империи 10 рублей (1909). Из собрания Кличевского краеведческого музея.',
		('Banknotes of the Russian Empire',),
	),
	(
		'banknot-25-rubleji',
		'Russian Empire 25 rubles State Credit Note Tsar Alexander III portrait (1909) - Maksim Bahdanovich Museum.jpg',
		'PD-RU-exempt', '1909',
		'Imperial Russian 25 rubles State Credit Note featuring portrait of Emperor Alexander III (1909 issue). Collection of the Maksim Bahdanovich Literary Museum.',
		'Дзяржаўны крэдытны білет Расійскай імперыі 25 рублёў з партрэтам Аляксандра III (1909). Зборы Літаратурнага музея Максіма Багдановіча.',
		'Государственный кредитный билет Российской империи 25 рублей с портретом Александра III (1909). Из собрания Литературного музея Максима Богдановича.',
		('Banknotes of the Russian Empire',),
	),
	(
		'bilet-kreditnyi-gosudarstvennyi-sto-rublei',
		'Russian Empire 100 rubles State Credit Note Katenka (1910) - Orsha Museum.jpg',
		'PD-RU-exempt', '1910',
		'Imperial Russian 100 rubles State Credit Note ("Katenka", 1910 issue). Collection of the Museum Complex of History and Culture of Orshanshchyna.',
		'Дзяржаўны крэдытны білет Расійскай імперыі 100 рублёў (1910). Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'Государственный кредитный билет Российской империи 100 рублей (1910). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		('Banknotes of the Russian Empire',),
	),
	(
		'bilet-gosudarstvennyi-piatdesiat-rublei',
		'Russian Empire 50 rubles 4 percent State Treasury Bond with coupon (1914) - Orsha Museum.jpg',
		'PD-RU-exempt', '1914',
		'Imperial Russian 50 rubles State Treasury short-term bond with attached interest coupon (1914). Collection of the Museum Complex of History and Culture of Orshanshchyna.',
		'Білет Дзяржаўнага казначэйства Расійскай імперыі 50 рублёў з купонам (1914). Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'Билет Государственного казначейства Российской империи 50 рублей с купоном (1914). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		('Banknotes of the Russian Empire',),
	),
	(
		'znak-gosudarstvennyi-kaznacheiskii-odna-kopeika',
		'Russian Empire 1 kopek WWI Treasury emergency small-change note (1915) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1915',
		'Imperial Russian World War I 1 kopek Treasury small-change paper note (1915). Collection of the Lyuban Museum of People\'s Glory.',
		'Дзяржаўны казначэйскі знак Расійскай імперыі 1 капейка (1915). Зборы Любанскага музея народнай славы.',
		'Государственный казначейский знак Российской империи 1 копейка (1915). Из собрания Любанского музея народной славы.',
		('Banknotes of the Russian Empire', 'Emergency currency'),
	),
	(
		'znak-gosudarstvennyi-kaznacheiskii-dve-kopeiki',
		'Russian Empire 2 kopeks WWI Treasury emergency small-change note (1915) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1915',
		'Imperial Russian World War I 2 kopeks Treasury small-change paper note (1915). Collection of the Lyuban Museum of People\'s Glory.',
		'Дзяржаўны казначэйскі знак Расійскай імперыі 2 капейкі (1915). Зборы Любанскага музея народнай славы.',
		'Государственный казначейский знак Российской империи 2 копейки (1915). Из собрания Любанского музея народной славы.',
		('Banknotes of the Russian Empire', 'Emergency currency'),
	),
	(
		'znak-gosudarstvennyi-kaznacheiskii-tri-kopeiki',
		'Russian Empire 3 kopeks WWI Treasury emergency small-change note (1915) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1915',
		'Imperial Russian World War I 3 kopeks Treasury small-change paper note (1915). Collection of the Lyuban Museum of People\'s Glory.',
		'Дзяржаўны казначэйскі знак Расійскай імперыі 3 капейкі (1915). Зборы Любанскага музея народнай славы.',
		'Государственный казначейский знак Российской империи 3 копейки (1915). Из собрания Любанского музея народной славы.',
		('Banknotes of the Russian Empire', 'Emergency currency'),
	),
	(
		'znak-gosudarstvennyi-kaznacheiskii-piat-kopeek',
		'Russian Empire 5 kopeks WWI Treasury emergency small-change note (1915) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1915',
		'Imperial Russian World War I 5 kopeks Treasury small-change paper note (1915). Collection of the Lyuban Museum of People\'s Glory.',
		'Дзяржаўны казначэйскі знак Расійскай імперыі 5 капеек (1915). Зборы Любанскага музея народнай славы.',
		'Государственный казначейский знак Российской империи 5 копеек (1915). Из собрания Любанского музея народной славы.',
		('Banknotes of the Russian Empire', 'Emergency currency'),
	),
	(
		'znak-denezhnyi-piatdesiat-kopeek',
		'Russian Empire 50 kopeks WWI Treasury emergency small-change note (1915) - Orsha Museum.jpg',
		'PD-RU-exempt', '1915',
		'Imperial Russian World War I 50 kopeks Treasury paper note circulating at par with silver coin (1915). Collection of the Museum Complex of History and Culture of Orshanshchyna.',
		'Дзяржаўны казначэйскі знак Расійскай імперыі 50 капеек (1915). Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'Государственный казначейский знак Российской империи 50 копеек (1915). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		('Banknotes of the Russian Empire', 'Emergency currency'),
	),
	(
		'marka-dengi-1-kopeika',
		'Russian Empire 1 kopek Romanov postage stamp-money (1915) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1915',
		'Imperial Russian World War I 1 kopek Romanov tercentenary stamp-money overprinted "1" (1915). Collection of the Lyuban Museum of People\'s Glory.',
		'Марка-грошы Расійскай імперыі 1 капейка (1915). Зборы Любанскага музея народнай славы.',
		'Марка-деньги Российской империи 1 копейка (1915). Из собрания Любанского музея народной славы.',
		('Banknotes of the Russian Empire', 'Emergency currency'),
	),
	(
		'marka-dengi-3-kopeiki',
		'Russian Empire 3 kopeks Romanov postage stamp-money (1915) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1915',
		'Imperial Russian World War I 3 kopeks Romanov tercentenary stamp-money (1915). Collection of the Lyuban Museum of People\'s Glory.',
		'Марка-грошы Расійскай імперыі 3 капейкі (1915). Зборы Любанскага музея народнай славы.',
		'Марка-деньги Российской империи 3 копейки (1915). Из собрания Любанского музея народной славы.',
		('Banknotes of the Russian Empire', 'Emergency currency'),
	),
	(
		'marka-kaznachejiskaja-15-kopeek',
		'Russian Empire 15 kopeks Romanov postage stamp-money Nicholas I (1915) - Hrodna Museum.jpg',
		'PD-RU-exempt', '1915',
		'Imperial Russian World War I 15 kopeks Treasury stamp-money depicting Nicholas I (1915). Collection of the Hrodna State Historical and Archaeological Museum.',
		'Казначэйская марка-грошы Расійскай імперыі 15 капеек (1915). Зборы Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'Казначейская марка-деньги Российской империи 15 копеек (1915). Из собрания Гродненского государственного историко-археологического музея.',
		('Banknotes of the Russian Empire', 'Emergency currency'),
	),
	# --- Russian Provisional Government 1917-1918 (7) ---
	(
		'znak-kaznacheiskii-dvadtcat-rublei-1-1',
		'Russian Provisional Government 20 rubles Kerenka treasury note (1917) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1917',
		'Russian Provisional Government 20 rubles treasury note ("Kerenka", 1917). Collection of the Lyuban Museum of People\'s Glory.',
		'Казначэйскі знак Часовага ўрада Расіі 20 рублёў («керанка», 1917). Зборы Любанскага музея народнай славы.',
		'Казначейский знак Временного правительства России 20 рублей («керенка», 1917). Из собрания Любанского музея народной славы.',
		('1917 banknotes',),
	),
	(
		'bilet-obmennyi-kaznacheiskii-kaznacheiskii-znak-40-rublei',
		'Russian Provisional Government 40 rubles Kerenka treasury note (1917) - Klichau Museum.jpg',
		'PD-RU-exempt', '1917',
		'Russian Provisional Government 40 rubles treasury note ("Kerenka", 1917). Collection of the Klichau Museum of Local Lore.',
		'Казначэйскі знак Часовага ўрада Расіі 40 рублёў («керанка», 1917). Зборы Клічаўскага краязнаўчага музея.',
		'Казначейский знак Временного правительства России 40 рублей («керенка», 1917). Из собрания Кличевского краеведческого музея.',
		('1917 banknotes',),
	),
	(
		'znak-kaznacheiskii-sto-rublei',
		'Russian Provisional Government 100 rubles American Bank Note Co. banknote (1917) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1917',
		'Russian Provisional Government 100 rubles State Credit Note printed in the United States by the American Bank Note Company (1917). Collection of the Lyuban Museum of People\'s Glory.',
		'Дзяржаўны крэдытны білет Часовага ўрада Расіі 100 рублёў, надрукаваны ў ЗША (1917). Зборы Любанскага музея народнай славы.',
		'Государственный кредитный билет Временного правительства 100 рублей, отпечатанный в США (1917). Из собрания Любанского музея народной славы.',
		('1917 banknotes',),
	),
	(
		'bilet-kreditnyi-dvesti-piatdesiat-rublei',
		'Russian Provisional Government 250 rubles State Credit Note reverse (1917) - Orsha Museum.jpg',
		'PD-RU-exempt', '1917',
		'Reverse of the Russian Provisional Government 250 rubles State Credit Note ("Duma note", 1917). Collection of the Museum Complex of History and Culture of Orshanshchyna.',
		'Адваротны бок дзяржаўнага крэдытнага білета Часовага ўрада Расіі 250 рублёў (1917). Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'Оборотная сторона государственного кредитного билета Временного правительства 250 рублей (1917). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		('1917 banknotes',),
	),
	(
		'denezhnyi-znak-piatsot-rublei',
		'Russian Provisional Government 500 rubles State Credit Note 1918 issue - Orsha Museum.jpg',
		'PD-RU-exempt', '1918',
		'Russian Provisional Government / 1918 pattern 500 rubles State Credit Note. Collection of the Museum Complex of History and Culture of Orshanshchyna.',
		'Дзяржаўны крэдытны білет 500 рублёў (1918). Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'Государственный кредитный билет 500 рублей (1918). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		('1918 banknotes',),
	),
	(
		'bilet-kreditnyi-tysiacha-rublei',
		'Russian Provisional Government 1000 rubles State Credit Note 1918 issue - Orsha Museum.jpg',
		'PD-RU-exempt', '1918',
		'1918 pattern 1000 rubles State Credit Note bearing the uncrowned double-headed eagle. Collection of the Museum Complex of History and Culture of Orshanshchyna.',
		'Дзяржаўны крэдытны білет 1000 рублёў (1918). Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'Государственный кредитный билет 1000 рублей (1918). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		('1918 banknotes',),
	),
	(
		'kupony-ot-5-obligatcii-zaima-svobody',
		'Russian Provisional Government 1917 5 percent Freedom Loan bond coupons (1918) - Orsha Museum.jpg',
		'PD-RU-exempt', '1918',
		'Sheet of five interest coupons from a 1917 5% Freedom Loan ("Заём Свободы") bond of the Russian Provisional Government. Collection of the Museum Complex of History and Culture of Orshanshchyna.',
		'Купоны ад 5% аблігацыі «Пазыкі Свабоды» 1917 года. Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'Купоны от 5% облигации «Займа Свободы» 1917 года. Из собрания Музейного комплекса истории и культуры Оршанщины.',
		('1917 banknotes', '1918 banknotes'),
	),
	# --- Russian Civil War, Ukraine, Transcaucasia, Don, Kuban, Siberia, Chita (13) ---
	(
		'znak-denezhnyi-dvesti-piatdesiat-rublei',
		'Ukrainian Peoples Republic 250 karbovantsiv banknote reverse (1918) - Lyuban Museum.jpg',
		'PD-UA-exempt', '1918',
		'1918 Ukrainian People\'s Republic 250 karbovantsiv banknote. Collection of the Lyuban Museum of People\'s Glory.',
		'Банкнота Украінскай Народнай Рэспублікі 250 карбованцаў (1918). Зборы Любанскага музея народнай славы.',
		'Банкнота Украинской Народной Республики 250 карбованцев (1918). Из собрания Любанского музея народной славы.',
		("Banknotes of Ukrainian People's Republic", 'Banknotes of Ukraine', '1918 banknotes'),
	),
	(
		'bony-zakavkazskogo-komissariata-piat-rublei',
		'Transcaucasian Commissariat 3 rubles banknote reverse (1918) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1918',
		'1918 Transcaucasian Commissariat 3 rubles banknote with multilingual Russian, Armenian, Georgian, and Azerbaijani text. Collection of the Lyuban Museum of People\'s Glory.',
		'Бона Закаўказскага камісарыята 3 рублі (1918). Зборы Любанскага музея народнай славы.',
		'Бона Закавказского комиссариата 3 рубля (1918). Из собрания Любанского музея народной славы.',
		('Banknotes of the Transcaucasian Commissariat', '1918 banknotes'),
	),
	(
		'bony-zakavkazskogo-komissariata-piatdesiat-rublei',
		'Transcaucasian Commissariat 50 rubles banknote (1918) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1918',
		'1918 Transcaucasian Commissariat 50 rubles banknote. Collection of the Lyuban Museum of People\'s Glory.',
		'Бона Закаўказскага камісарыята 50 рублёў (1918). Зборы Любанскага музея народнай славы.',
		'Бона Закавказского комиссариата 50 рублей (1918). Из собрания Любанского музея народной славы.',
		('Banknotes of the Transcaucasian Commissariat', '1918 banknotes'),
	),
	(
		'znak-denezhnyi-odin-rubl',
		'Don Republic Rostov-on-Don State Bank Branch 1 ruble banknote (1919) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1919',
		'1919 Don Republic 1 ruble banknote issued by the Rostov-on-Don Branch of the State Bank. Collection of the Lyuban Museum of People\'s Glory.',
		'Грашовы знак Растоўскай-на-Доне канторы Дзяржаўнага банка 1 рубель (1919). Зборы Любанскага музея народнай славы.',
		'Денежный знак Ростовской-на-Дону конторы Государственного банка 1 рубль (1919). Из собрания Любанского музея народной славы.',
		('Don Republic', '1919 banknotes'),
	),
	(
		'znak-denezhnyi-tri-rublia-1',
		'Don Republic Rostov-on-Don State Bank Branch 3 rubles banknote (1918) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1918',
		'1918 Don Republic 3 rubles banknote issued by the Rostov-on-Don Branch of the State Bank. Collection of the Lyuban Museum of People\'s Glory.',
		'Грашовы знак Растоўскай-на-Доне канторы Дзяржаўнага банка 3 рублі (1918). Зборы Любанскага музея народнай славы.',
		'Денежный знак Ростовской-на-Дону конторы Государственного банка 3 рубля (1918). Из собрания Любанского музея народной славы.',
		('Banknotes of Don, 1918', 'Don Republic', '1918 banknotes'),
	),
	(
		'znak-denezhnyi-piat-rublei',
		'Don Republic Rostov-on-Don State Bank Branch 5 rubles banknote (1918) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1918',
		'1918 Don Republic 5 rubles banknote issued by the Rostov-on-Don Branch of the State Bank. Collection of the Lyuban Museum of People\'s Glory.',
		'Грашовы знак Растоўскай-на-Доне канторы Дзяржаўнага банка 5 рублёў (1918). Зборы Любанскага музея народнай славы.',
		'Денежный знак Ростовской-на-Дону конторы Государственного банка 5 рублей (1918). Из собрания Любанского музея народной славы.',
		('Banknotes of Don, 1918', 'Don Republic', '1918 banknotes'),
	),
	(
		'marka-dengi-dvadtcat-kop',
		'Don Republic Yermak 20 kopeks emergency stamp-money (1918) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1918',
		'1918 Don Republic emergency 20 kopeks stamp-money depicting Cossack leader Yermak ("ЕРМАКЪ 20 коп."). Collection of the Lyuban Museum of People\'s Glory.',
		'Марка-грошы «Ярмак» 20 капеек (Данская вобласць, 1918). Зборы Любанскага музея народнай славы.',
		'Марка-деньги «Ермакъ» 20 копеек (Всевеликое войско Донское, 1918). Из собрания Любанского музея народной славы.',
		('Banknotes of Don, 1918', 'Don Republic', 'Emergency currency'),
	),
	(
		'znak-denezhnyi-piatdesiat-kopeek-1',
		'Kuban Yekaterinodar Regional State Bank Branch 50 kopeks emergency note (1918) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1918',
		'1918 Kuban People\'s Republic 50 kopeks emergency note issued by the Yekaterinodar Regional Branch of the State Bank. Collection of the Lyuban Museum of People\'s Glory.',
		'Грашовы знак Екацярынадарскай краявой канторы Дзяржаўнага банка 50 капеек (1918). Зборы Любанскага музея народнай славы.',
		'Денежный знак Екатеринодарской краевой конторы Государственного банка 50 копеек (1918). Из собрания Любанского музея народной славы.',
		("Kuban People's Republic", 'Emergency currency', '1918 banknotes'),
	),
	(
		'znak-denezhnyi-piat-tysiach-rublei',
		'Don Republic and South Russia 5000 rubles banknote (1919) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1919',
		'1919 Armed Forces of South Russia / Don 5000 rubles banknote. Collection of the Lyuban Museum of People\'s Glory.',
		'Грашовы знак Поўдня Расіі 5000 рублёў (1919). Зборы Любанскага музея народнай славы.',
		'Денежный знак Вооружённых сил Юга России 5000 рублей (1919). Из собрания Любанского музея народной славы.',
		('Banknotes of the Armed Forces of South Russia', '1919 banknotes'),
	),
	(
		'bilet-gosudarstvennyi-kaznacheiskii-sto-rublei',
		'Armed Forces of South Russia General Wrangel 100 rubles Treasury note (1920) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1920',
		'1920 100 rubles State Treasury note of the Commander-in-Chief of the Armed Forces of South Russia. Collection of the Lyuban Museum of People\'s Glory.',
		'Білет Дзяржаўнага казначэйства Галоўнага камандавання Узброенымі сіламі на Поўдні Расіі 100 рублёў (1920). Зборы Любанскага музея народнай славы.',
		'Билет Государственного казначейства Главного командования Вооружёнными силами на Юге России 100 рублей (1920). Из собрания Любанского музея народной славы.',
		('Banknotes of the Armed Forces of South Russia', '1920s banknotes'),
	),
	(
		'znak-kaznacheiskogo-sibirskogo-vremennogo-pravitelstva-tri-rublia',
		'Siberian Provisional Government 3 rubles treasury note (1919) - Orsha Museum.jpg',
		'PD-RU-exempt', '1919',
		'1919 3 rubles treasury note of the Siberian Provisional Government (Omsk). Collection of the Museum Complex of History and Culture of Orshanshchyna.',
		'Казначэйскі знак Сібірскага Часовага ўрада 3 рублі (1919). Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'Казначейский знак Сибирского Временного правительства 3 рубля (1919). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		('Banknotes of Siberian Provisional Government', '1919 banknotes'),
	),
	(
		'bona-sto-rublei',
		'Chita State Bank Branch Ataman Semyonov 100 rubles emergency note (1920) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1920',
		'1920 100 rubles emergency banknote issued by the Chita Branch of the State Bank during the Russian Civil War in Transbaikalia. Collection of the Lyuban Museum of People\'s Glory.',
		'Бона Чыцінскага аддзялення Дзяржаўнага банка 100 рублёў (1920). Зборы Любанскага музея народнай славы.',
		'Бона Читинского отделения Государственного банка 100 рублей (1920). Из собрания Любанского музея народной славы.',
		('Banknotes of the Far Eastern Republic', 'Emergency currency', '1920s banknotes'),
	),
	# --- RSFSR & Early USSR Banknotes & Stamps 1918-1925 (28) ---
	(
		'null-1-8-1',
		'RSFSR 500 rubles State Credit Note Pyatakovka (1918) - Orsha Museum.jpg',
		'PD-RU-exempt', '1918',
		'1918 RSFSR 500 rubles State Credit Note ("Pyatakovka"). Collection of the Museum Complex of History and Culture of Orshanshchyna.',
		'Дзяржаўны крэдытны білет РСФСР 500 рублёў («пятакоўка», 1918). Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'Государственный кредитный билет РСФСР 500 рублей («пятаковка», 1918). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		('Banknotes of the Russian Socialist Federative Soviet Republic, 1918', '1918 banknotes'),
	),
	(
		'bilet-kreditnyi-gosudarstvennyi-desiat-rublei-1',
		'RSFSR 10 rubles State Credit Note 1918 type (1919) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1919',
		'1918-series RSFSR 10 rubles State Credit Note ("Pyatakovka", issued 1919). Collection of the Lyuban Museum of People\'s Glory.',
		'Дзяржаўны крэдытны білет РСФСР 10 рублёў узору 1918 года. Зборы Любанскага музея народнай славы.',
		'Государственный кредитный билет РСФСР 10 рублей образца 1918 года. Из собрания Любанского музея народной славы.',
		('Banknotes of the Russian Socialist Federative Soviet Republic, 1918', '1919 banknotes'),
	),
	(
		'bilet-kreditnyi-gosudarstvennyi-piatdesiat-rublei',
		'RSFSR 50 rubles State Credit Note 1918 type (1919) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1919',
		'1918-series RSFSR 50 rubles State Credit Note ("Pyatakovka", issued 1919). Collection of the Lyuban Museum of People\'s Glory.',
		'Дзяржаўны крэдытны білет РСФСР 50 рублёў узору 1918 года. Зборы Любанскага музея народнай славы.',
		'Государственный кредитный билет РСФСР 50 рублей образца 1918 года. Из собрания Любанского музея народной славы.',
		('Banknotes of the Russian Socialist Federative Soviet Republic, 1918', '1919 banknotes'),
	),
	(
		'bilet-kreditnyi-gosudarstvennyi-desiat-tysiach-rublei',
		'RSFSR 10000 rubles State Credit Note 1918 type (1919) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1919',
		'1918-series RSFSR 10,000 rubles State Credit Note (issued 1919). Collection of the Lyuban Museum of People\'s Glory.',
		'Дзяржаўны крэдытны білет РСФСР 10 000 рублёў узору 1918 года. Зборы Любанскага музея народнай славы.',
		'Государственный кредитный билет РСФСР 10 000 рублей образца 1918 года. Из собрания Любанского музея народной славы.',
		('Banknotes of the Russian Socialist Federative Soviet Republic, 1918', '1919 banknotes'),
	),
	(
		'znak-raschetnyi-dva-rublia',
		'RSFSR 2 rubles Sovznak currency note (1919) - Orsha Museum.jpg',
		'PD-RU-exempt', '1919',
		'1919 RSFSR 2 rubles settlement note ("Sovznak"). Collection of the Museum Complex of History and Culture of Orshanshchyna.',
		'Разліковы знак РСФСР 2 рублі (1919). Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'Расчётный знак РСФСР 2 рубля (1919). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		('Banknotes of the Russian Socialist Federative Soviet Republic, 1919', '1919 banknotes'),
	),
	(
		'znak-raschetnyi-tri-rublia',
		'RSFSR 3 rubles Sovznak currency note (1919) - Orsha Museum.jpg',
		'PD-RU-exempt', '1919',
		'1919 RSFSR 3 rubles settlement note ("Sovznak"). Collection of the Museum Complex of History and Culture of Orshanshchyna.',
		'Разліковы знак РСФСР 3 рублі (1919). Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'Расчётный знак РСФСР 3 рубля (1919). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		('Banknotes of the Russian Socialist Federative Soviet Republic, 1919', '1919 banknotes'),
	),
	(
		'znak-raschetnyi-piatnadtcat-rublei',
		'RSFSR 15 rubles Sovznak currency note (1919) - Orsha Museum.jpg',
		'PD-RU-exempt', '1919',
		'1919 RSFSR 15 rubles settlement note ("Sovznak"). Collection of the Museum Complex of History and Culture of Orshanshchyna.',
		'Разліковы знак РСФСР 15 рублёў (1919). Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'Расчётный знак РСФСР 15 рублей (1919). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		('Banknotes of the Russian Socialist Federative Soviet Republic, 1919', '1919 banknotes'),
	),
	(
		'znak-denezhnyi-tridtcat-rublei',
		'RSFSR 30 rubles Sovznak currency note (1919) - Orsha Museum.jpg',
		'PD-RU-exempt', '1919',
		'1919 RSFSR 30 rubles settlement note ("Sovznak"). Collection of the Museum Complex of History and Culture of Orshanshchyna.',
		'Разліковы знак РСФСР 30 рублёў (1919). Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'Расчётный знак РСФСР 30 рублей (1919). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		('Banknotes of the Russian Socialist Federative Soviet Republic, 1919', '1919 banknotes'),
	),
	(
		'znak-raschetnyi-shestdesiat-rublei',
		'RSFSR 60 rubles Sovznak currency note (1919) - Orsha Museum.jpg',
		'PD-RU-exempt', '1919',
		'1919 RSFSR 60 rubles settlement note ("Sovznak"). Collection of the Museum Complex of History and Culture of Orshanshchyna.',
		'Разліковы знак РСФСР 60 рублёў (1919). Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'Расчётный знак РСФСР 60 рублей (1919). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		('Banknotes of the Russian Socialist Federative Soviet Republic, 1919', '1919 banknotes'),
	),
	(
		'znak-denezhnyi-raschetnyi-znak-rossiiskoi-sotcialisticheskoi-federativnoi-sovetskoi-respubliki-1000-rublei',
		'RSFSR 1000 rubles Sovznak currency note (1919) - Klichau Museum.jpg',
		'PD-RU-exempt', '1919',
		'1919 RSFSR 1000 rubles settlement note ("Sovznak"). Collection of the Klichau Museum of Local Lore.',
		'Разліковы знак РСФСР 1000 рублёў (1919). Зборы Клічаўскага краязнаўчага музея.',
		'Расчётный знак РСФСР 1000 рублей (1919). Из собрания Кличевского краеведческого музея.',
		('Banknotes of the Russian Socialist Federative Soviet Republic, 1919', '1919 banknotes'),
	),
	(
		'kupjura-grashovaja-5000-ruble',
		'RSFSR 5000 rubles Sovznak reverse multilingual motto (1919) - Svislach Museum.jpg',
		'PD-RU-exempt', '1919',
		'Reverse of the 1919 RSFSR 5000 rubles settlement note bearing "Workers of the World, Unite!" in seven languages. Collection of the Svislach Historical and Local Lore Museum.',
		'Адваротны бок разліковага знака РСФСР 5000 рублёў з дэвізам на сямі мовах (1919). Зборы Свіслацкага гісторыка-краязнаўчага музея.',
		'Оборотная сторона расчётного знака РСФСР 5000 рублей с девизом на семи языках (1919). Из собрания Свислочского историко-краеведческого музея.',
		('Banknotes of the Russian Socialist Federative Soviet Republic, 1919', '1919 banknotes'),
	),
	(
		'znak-raschetnyi-rsfsr-dvdtcat-piat-tysiach-rublei',
		'RSFSR 25000 rubles Sovznak hyperinflation note (1921) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1921',
		'1921 RSFSR 25,000 rubles settlement note ("Sovznak"). Collection of the Lyuban Museum of People\'s Glory.',
		'Разліковы знак РСФСР 25 000 рублёў (1921). Зборы Любанскага музея народнай славы.',
		'Расчётный знак РСФСР 25 000 рублей (1921). Из собрания Любанского музея народной славы.',
		('Banknotes of the Soviet Union', '1920s banknotes'),
	),
	(
		'znak-denezhnyi-gosudarstvennyi-odin-rubl-2',
		'RSFSR 1 ruble State Currency Note 1922 issue - Lyuban Museum.jpg',
		'PD-RU-exempt', '1922',
		'1922 RSFSR 1 ruble State Currency Note (post-redenomination issue). Collection of the Lyuban Museum of People\'s Glory.',
		'Дзяржаўны грашовы знак РСФСР 1 рубель (1922). Зборы Любанскага музея народнай славы.',
		'Государственный денежный знак РСФСР 1 рубль (1922). Из собрания Любанского музея народной славы.',
		('Banknotes of the Soviet Union', '1920s banknotes'),
	),
	(
		'znak-denezhnyi-gosudarstvennyi-dvdtcat-piat-rublei-1',
		'RSFSR 25 rubles stamp-format currency note (1922) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1922',
		'1922 RSFSR 25 rubles small vertical stamp-format currency note. Collection of the Lyuban Museum of People\'s Glory.',
		'Дзяржаўны грашовы знак РСФСР 25 рублёў тыпу маркі (1922). Зборы Любанскага музея народнай славы.',
		'Государственный денежный знак РСФСР 25 рублей марочного типа (1922). Из собрания Любанского музея народной славы.',
		('Banknotes of the Soviet Union', '1920s banknotes'),
	),
	(
		'znak-denezhnyi-gosudarstvennyi-dvadtcat-piat-rublei',
		'RSFSR 25 rubles State Currency Note horizontal issue (1922) - Orsha Museum.jpg',
		'PD-RU-exempt', '1922',
		'1922 RSFSR 25 rubles State Currency Note. Collection of the Museum Complex of History and Culture of Orshanshchyna.',
		'Дзяржаўны грашовы знак РСФСР 25 рублёў (1922). Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'Государственный денежный знак РСФСР 25 рублей (1922). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		('Banknotes of the Soviet Union', '1920s banknotes'),
	),
	(
		'null-1-85',
		'RSFSR 50 rubles State Currency Note horizontal issue (1922) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1922',
		'1922 RSFSR 50 rubles State Currency Note. Collection of the Lyuban Museum of People\'s Glory.',
		'Дзяржаўны грашовы знак РСФСР 50 рублёў (1922). Зборы Любанскага музея народнай славы.',
		'Государственный денежный знак РСФСР 50 рублей (1922). Из собрания Любанского музея народной славы.',
		('Banknotes of the Soviet Union', '1920s banknotes'),
	),
	(
		'null-1-2-2',
		'RSFSR 50 rubles vertical stamp-format currency note (1922) - Orsha Museum.jpg',
		'PD-RU-exempt', '1922',
		'1922 RSFSR 50 rubles vertical stamp-format currency note. Collection of the Museum Complex of History and Culture of Orshanshchyna.',
		'Дзяржаўны грашовы знак РСФСР 50 рублёў тыпу маркі (1922). Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'Государственный денежный знак РСФСР 50 рублей марочного типа (1922). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		('Banknotes of the Soviet Union', '1920s banknotes'),
	),
	(
		'znak-denezhnyi-gosudarstvennyi-sto-rublei',
		'RSFSR 100 rubles State Currency Note reverse (1922) - Orsha Museum.jpg',
		'PD-RU-exempt', '1922',
		'Reverse of the 1922 RSFSR 100 rubles State Currency Note. Collection of the Museum Complex of History and Culture of Orshanshchyna.',
		'Адваротны бок дзяржаўнага грашовага знака РСФСР 100 рублёў (1922). Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'Оборотная сторона государственного денежного знака РСФСР 100 рублей (1922). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		('Banknotes of the Soviet Union', '1920s banknotes'),
	),
	(
		'marka-gerbovaia-odin-rubl',
		'RSFSR 1 ruble official revenue stamp Gerbovaya marka (1922) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1922',
		'1922 RSFSR 1 ruble official state revenue stamp ("Гербовая марка 1 рубль"). Collection of the Lyuban Museum of People\'s Glory.',
		'Дзяржаўная гербавая марка РСФСР 1 рубель (1922). Зборы Любанскага музея народнай славы.',
		'Государственная гербовая марка РСФСР 1 рубль (1922). Из собрания Любанского музея народной славы.',
		('Revenue stamps of the Soviet Union',),
	),
	(
		'marka-25-r-vserossijiskiji-komitet-pomozchi-invalidam-vojini-pri-vcik-sovetov',
		'RSFSR 25 rubles charity stamp All-Russian Committee for Aid to War Invalids (1923) - Brest Fortress Museum.jpg',
		'PD-RU-exempt', '1923',
		'1923 RSFSR 25 rubles official charity revenue stamp of the All-Russian Committee for Aid to War Invalids under the VTsIK. Collection of the Memorial Complex "Brest Hero-Fortress".',
		'Марка 25 рублёў Усерасійскага камітэта дапамогі інвалідам вайны пры УЦВК (1923). Зборы Мемарыяльнага комплексу «Брэсцкая крэпасць-герой».',
		'Марка 25 рублей Всероссийского комитета помощи инвалидам войны при ВЦИК (1923). Из собрания Мемориального комплекса «Брестская крепость-герой».',
		('Revenue stamps of the Soviet Union',),
	),
	(
		'piatdesiat-kopeek',
		'USSR 50 kopeks small-change currency note (1923) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1923',
		'1923 Soviet 50 kopeks small-change paper note. Collection of the Lyuban Museum of People\'s Glory.',
		'Грашовы знак СССР 50 капеек (1923). Зборы Любанскага музея народнай славы.',
		'Денежный знак СССР 50 копеек (1923). Из собрания Любанского музея народной славы.',
		('Banknotes of the Soviet Union', '1920s banknotes'),
	),
	(
		'znak-raschetnyi-gosudarstvennyi-piat-rublei',
		'USSR 5 rubles State Currency Note (1923) - Orsha Museum.jpg',
		'PD-RU-exempt', '1923',
		'1923 Soviet 5 rubles State Currency Note. Collection of the Museum Complex of History and Culture of Orshanshchyna.',
		'Дзяржаўны грашовы знак 5 рублёў (1923). Зборы Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'Государственный денежный знак 5 рублей (1923). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		('Banknotes of the Soviet Union', '1920s banknotes'),
	),
	(
		'znak-denezhnyi-gosudarstvennyi-dvdtcat-piat-rublei',
		'USSR 25 rubles State Currency Note (1923) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1923',
		'1923 Soviet 25 rubles State Currency Note. Collection of the Lyuban Museum of People\'s Glory.',
		'Дзяржаўны грашовы знак 25 рублёў (1923). Зборы Любанскага музея народнай славы.',
		'Государственный денежный знак 25 рублей (1923). Из собрания Любанского музея народной славы.',
		('Banknotes of the Soviet Union', '1920s banknotes'),
	),
	(
		'znak-denezhnyi-gosudarstvennyi-piatdesiat-rublei-1',
		'USSR 50 rubles State Currency Note (1923) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1923',
		'1923 Soviet 50 rubles State Currency Note. Collection of the Lyuban Museum of People\'s Glory.',
		'Дзяржаўны грашовы знак 50 рублёў (1923). Зборы Любанскага музея народнай славы.',
		'Государственный денежный знак 50 рублей (1923). Из собрания Любанского музея народной славы.',
		('Banknotes of the Soviet Union', '1920s banknotes'),
	),
	(
		'znak-denezhnyi-gosudarstvennyi-dvesti-piatdesiat-rublei',
		'USSR 250 rubles State Currency Note (1923) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1923',
		'1923 Soviet 250 rubles State Currency Note. Collection of the Lyuban Museum of People\'s Glory.',
		'Дзяржаўны грашовы знак 250 рублёў (1923). Зборы Любанскага музея народнай славы.',
		'Государственный денежный знак 250 рублей (1923). Из собрания Любанского музея народной славы.',
		('Banknotes of the Soviet Union', '1920s banknotes'),
	),
	(
		'znak-denezhnyi-gosudarstvennyi-piatsot-rublei-1',
		'USSR 500 rubles State Currency Note (1923) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1923',
		'1923 Soviet 500 rubles State Currency Note. Collection of the Lyuban Museum of People\'s Glory.',
		'Дзяржаўны грашовы знак 500 рублёў (1923). Зборы Любанскага музея народнай славы.',
		'Государственный денежный знак 500 рублей (1923). Из собрания Любанского музея народной славы.',
		('Banknotes of the Soviet Union', '1920s banknotes'),
	),
	(
		'znak-denezhnyi-gosudarstvennyi-tysiacha-rublei',
		'USSR 1000 rubles State Currency Note (1923) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1923',
		'1923 Soviet 1000 rubles State Currency Note. Collection of the Lyuban Museum of People\'s Glory.',
		'Дзяржаўны грашовы знак 1000 рублёў (1923). Зборы Любанскага музея народнай славы.',
		'Государственный денежный знак 1000 рублей (1923). Из собрания Любанского музея народной славы.',
		('Banknotes of the Soviet Union', '1920s banknotes'),
	),
	(
		'bilet-gosudarstvennyi-kaznacheiskii-piat-rublei-1',
		'USSR 5 rubles State Treasury Note worker portrait (1925) - Lyuban Museum.jpg',
		'PD-RU-exempt', '1925',
		'1925 USSR 5 rubles State Treasury Note featuring portrait of a worker. Collection of the Lyuban Museum of People\'s Glory.',
		'Дзяржаўны казначэйскі білет СССР 5 рублёў з партрэтам рабочага (1925). Зборы Любанскага музея народнай славы.',
		'Государственный казначейский билет СССР 5 рублей с портретом рабочего (1925). Из собрания Любанского музея народной славы.',
		('Banknotes of the Soviet Union', '1920s banknotes'),
	),
	# --- German Empire & Second Polish Republic Banknotes (3) ---
	(
		'bilet-imperskogo-banka-ein-tausend-mark',
		'German Empire 1000 Mark Reichsbanknote (21 April 1910) - Lyuban Museum.jpg',
		'PD-GermanGov', '1910-04-21',
		'German Empire 1000 Mark Reichsbanknote dated Berlin, 21 April 1910. Collection of the Lyuban Museum of People\'s Glory.',
		'Банкнота Германскай імперыі 1000 марак (21 красавіка 1910). Зборы Любанскага музея народнай славы.',
		'Банкнота Германской империи 1000 марок (21 апреля 1910). Из собрания Любанского музея народной славы.',
		('Banknotes of the German Empire',),
	),
	(
		'bilet-kreditnyi-gosudarstvennyi-zwei-mark',
		'German Empire 2 Mark Darlehnskassenschein wartime banknote (12 August 1914) - Lyuban Museum.jpg',
		'PD-GermanGov', '1914-08-12',
		'German Empire 2 Mark Darlehnskassenschein wartime banknote dated Berlin, 12 August 1914. Collection of the Lyuban Museum of People\'s Glory.',
		'Ваенная банкнота Германскай імперыі 2 маркі (12 жніўня 1914). Зборы Любанскага музея народнай славы.',
		'Военная банкнота Германской империи 2 марки (12 августа 1914). Из собрания Любанского музея народной славы.',
		('Banknotes of the German Empire',),
	),
	(
		'banknota-500-zlotih',
		'Bank Polski 500 zlotys banknote obverse and reverse (1919) - Kosciuszko Museum.jpg',
		'PD-Poland-exempt', '1919',
		'1919 Bank Polski 500 złotych banknote (obverse and reverse) featuring Tadeusz Kościuszko. Collection of the Tadeusz Kościuszko Memorial Museum-Estate in Meraczouszczyna.',
		'Банкнота Польскага банка 500 злотых з партрэтам Тадэвуша Касцюшкі (1919). Зборы Мемарыяльнага музея-сядзібы імя Т. Касцюшкі.',
		'Банкнота Польского банка 500 злотых с портретом Тадеуша Костюшко (1919). Из собрания Мемориального музея-усадьбы им. Т. Костюшко.',
		('Banknotes of Poland', '1919 banknotes'),
	),
]


def main() -> None:
	'''Dry-run verify or upload all 64 Batch 32 pre-1931 historical banknotes and stamps.'''
	dry_run = '--dry-run' in sys.argv
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		commons_site.login()

	base_dir = Path('downloads/batch32_boni')
	receipts_path = Path('batch32_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists() and not dry_run:
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_slugs = {r['slug'] for r in receipts if r.get('status') in ('uploaded', 'duplicate_sha1')}

	all_cats = sorted({f'Category:{c}' for spec in SPECS for c in spec[7]})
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
		raise RuntimeError(f'Invalid categories in Batch 32: {bad_cats}')

	seen_filenames: set[str] = set()
	total = len(SPECS)
	for idx, (slug, fname, tag, date_wt, desc_en, desc_be, desc_ru, cats) in enumerate(SPECS, start=1):
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate filename in Batch 32: {fname}')
		seen_filenames.add(fname)

		if not dry_run and slug in done_slugs:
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
			is_belarus_official_exempt=True,
			official_exempt_tag=tag,
			current_year=2026,
		)
		if not decision.eligible:
			raise RuntimeError(f'Legal check failed for {slug}: {decision.reason}')

		wikitext = build_commons_wikitext(
			rec,
			decision,
			description_en=desc_en,
			description_be=desc_be,
			description_ru=desc_ru,
			author_wikitext='Official issuing authority',
			date_wikitext=date_wt,
			categories=cats,
			image_url=rec.image_urls[0],
			use_artwork_template=False,
		)

		if dry_run:
			print(f'[{idx}/{total}] DRY-RUN OK: {fname} | {tag}', flush=True)
			continue

		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{idx}/{total}] SKIP dup SHA-1 {slug}: {dups}', flush=True)
			receipts.append({'slug': slug, 'status': 'duplicate_sha1', 'existing': dups, 'sha1': sha1_hex})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding='utf-8')
			continue

		summary = f'Upload public domain pre-1931 banknote/currency from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
		print(f'BATCH 32 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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

	print(f'BATCH 32 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)
	if bad or redlinks:
		raise SystemExit(1)


if __name__ == '__main__':
	main()
