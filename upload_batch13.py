'''Upload curated, visually & legally verified Batch 13 (31 pre-1906 photographs, banknotes & postcard).

Covers flat 2D archival cabinet photographs, banknotes, and postal history (1792-1905):
- 24 pre-1906 historical photographs from Belarusian museums, including:
  * Yakub Kolas (1901, Nesvizh Teachers' Seminary with autograph)
  * Yanka Kupala (1904, photo studio of Ivan Nedyoshev, d. 1914)
  * Franciszak Bahushevich (late 19th-century cabinet portrait from Indura Church)
  * Eliza Orzeszkowa (Hrodna cabinet portrait by Sadowski & Kozłowski)
  * Baby Maksim Bahdanovich with mother Maria (1892), Adam Bahdanovich (1892 & 1899
    by Maksim Dmitriyev, d. 1948), and Bahdanovich family cabinet portraits (1892-1902)
  * Architect Stanislau Shabuneuski (1901, V. Sryvkin studio)
  * Baranavichy Volunteer Fire Brigade (1894, G. F. Baron studio)
  * Bronislava Miklaszewska with children (1880-1889, Hrodna) and regional portraits
- 6 crisp flat 2D historic banknotes (1792 French Revolution 50 Livres assignat,
  1898 Russian Empire 1-ruble and 1905 3-ruble State Credit Notes)
- 1892 Polish open postcard to Nesvizh estate architect Franciszek Wencel.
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


ITEMS: list[dict[str, Any]] = [
	# --- A. Belarusian Literary & Cultural Icons (13) ---
	{
		'slug': 'fatagrafja-jakub-kolas-128',
		'filename': 'Yakub Kolas at Nesvizh Teachers Seminary with autograph (1901) - Yakub Kolas Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1901',
		'description_en': 'Original 1901 portrait photograph of Belarusian poet Yakub Kolas (Kanstantsin Mitskevich) taken during his studies at the Nesvizh Teachers’ Seminary, signed at the bottom with the poet’s autograph ("Якуб Колас фота 1901 г."). Collection of the State Literary Memorial Museum of Yakub Kolas.',
		'description_be': 'Арыгінальны фотапартрэт Якуба Коласа часоў вучобы ў Нясвіжскай настаўніцкай семінарыі з аўтографам паэта (1901). Са збору Дзяржаўнага літаратурна-мемарыяльнага музея Якуба Коласа.',
		'description_ru': 'Оригинальный фотопортрет Якуба Коласа времён учёбы в Несвижской учительской семинарии с автографом поэта (1901). Из собрания Государственного литературно-мемориального музея Якуба Коласа.',
		'categories': ('Yakub Kolas', 'Niasviž', '1901 photographs', '1900s portrait photographs'),
	},
	{
		'slug': 'janka-kupala-2',
		'filename': 'Yanka Kupala sepia studio portrait by Ivan Nedyoshev (1904) - Yanka Kupala Museum.jpg',
		'author_wikitext': 'Ivan Ivanovich Nedyoshev (d. 1914)',
		'author_death_years': {'Нядзёшаў Iван Іванавіч': 1914},
		'allow_anonymous_override': False,
		'date_wikitext': '1904',
		'description_en': 'Original 1904 sepia studio cabinet portrait of Belarusian poet Yanka Kupala (Ivan Lutsevich) mounted on passe-partout, photographed by Ivan Ivanovich Nedyoshev (d. 1914). Collection of the State Literary Museum of Yanka Kupala.',
		'description_be': 'Арыгінальны фотапартрэт Янкі Купалы ў паспарту (1904, фатограф Іван Іванавіч Нядзёшаў). Са збору Дзяржаўнага літаратурнага музея Янкі Купалы.',
		'description_ru': 'Оригинальный фотопортрет Янки Купалы в паспарту (1904, фотограф Иван Иванович Недёшев). Из собрания Государственного литературного музея Янки Купалы.',
		'categories': ('Yanka Kupala', 'Cabinet cards', '1904 photographs', '1900s portrait photographs'),
	},
	{
		'slug': 'fatagrafja-214',
		'filename': 'Franciszak Bahushevich late 19th-century original cabinet photograph - Hudzevichy Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1881|1900}}',
		'description_en': 'Original late 19th-century cabinet portrait photograph of Belarusian poet Franciszak Bahushevich (1840–1900), preserved by the priest of Indura Catholic Church and donated to the Hudzevichy State Literary and Local Lore Museum.',
		'description_be': 'Арыгінальны фотаздымак Францішка Багушэвіча канца XIX стагоддзя, перададзены ў музей святаром Індурскага касцёла. Са збору Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Оригинальный снимок Франтишка Богушевича конца XIX века, переданный в музей священником Индурского костёла. Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('Francišak Bahuševič', 'Cabinet cards', '1890s portrait photographs'),
	},
	{
		'slug': 'fatagrafja-elza-azheshka-6',
		'filename': 'Eliza Orzeszkowa cabinet portrait by Sadowski and Kozlowski in Hrodna (1891-1900) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Sadowski & Kozłowski photo studio (Hrodna)',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '{{other date|between|1891|1900}}',
		'description_en': 'Late 19th-century cabinet portrait photograph of Polish writer Eliza Orzeszkowa (1841–1910), photographed at the Sadowski & Kozłowski studio in Hrodna. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Кабінетны фотапартрэт Элізы Ажэшкі (1891–1900, фотаатэлье Садоўскага і Казлоўскага, Гродна). Са збору Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Кабинетный фотопортрет Элизы Ожешко (1891–1900, фотоателье Садовского и Козловского, Гродно). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Eliza Orzeszkowa', 'Hrodna', 'Cabinet cards', '1890s portrait photographs'),
	},
	{
		'slug': 'maksim-bogdanovich-i-marija-afanasevna-bogdanovich',
		'filename': 'Infant Maksim Bahdanovich with mother Maria Bahdanovich in Hrodna (1892) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Sadowski & Kozłowski photo studio (Hrodna)',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '1892',
		'description_en': 'First known photograph of Belarusian poet Maksim Bahdanovich (1891–1917) as an infant with his mother Maria Afanasyevna Bahdanovich (née Myakota, 1869–1896), taken at Sadowski & Kozłowski studio in Hrodna in 1892. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Першы фотаздымак Максіма Багдановіча з маці Марыяй Апанасаўнай Багдановіч (1892, фотаатэлье Садоўскага і Казлоўскага, Гродна). Са збору Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Первая фотография Максима Богдановича с матерью Марией Афанасьевной Богданович (1892, фотоателье Садовского и Козловского, Гродно). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Maksim Bahdanovich', 'Hrodna', 'Cabinet cards', '1892 photographs', '1890s portrait photographs'),
	},
	{
		'slug': 'adam-egorovich-bogdanovich',
		'filename': 'Adam Bahdanovich cabinet portrait by Sadowski and Kozlowski in Hrodna (1892) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Sadowski & Kozłowski photo studio (Hrodna)',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '1892',
		'description_en': 'Cabinet portrait photograph of Belarusian ethnographer and folklorist Adam Egorovich Bahdanovich (1862–1940), father of Maksim Bahdanovich, photographed at Sadowski & Kozłowski studio in Hrodna in 1892. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Кабінетны фотапартрэт Адама Ягоравіча Багдановіча (1892, фотаатэлье Садоўскага і Казлоўскага, Гродна). Са збору Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Кабинетный фотопортрет Адама Егоровича Богдановича (1892, фотоателье Садовского и Козловского, Гродно). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Adam Bahdanovich', 'Hrodna', 'Cabinet cards', '1892 photographs', '1890s portrait photographs'),
	},
	{
		'slug': 'fatagrafja-bagdanovch-adam-jagoravch-volzhina-aljaksandra-palana',
		'filename': 'Adam Bahdanovich and Aleksandra Volzhina by Maxim Dmitriev in Nizhny Novgorod (1899) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Maxim Petrovich Dmitriev (1858–1948)',
		'author_death_years': {'Дзмітрыеў Максім Пятровіч': 1948},
		'allow_anonymous_override': False,
		'date_wikitext': '1899',
		'description_en': 'Cabinet portrait photograph of Adam Egorovich Bahdanovich and his second wife Aleksandra Pavlovna Volzhina (1899, Nizhny Novgorod), photographed by Maxim Petrovich Dmitriev (1858–1948). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Адам Ягоравіч Багдановіч і Аляксандра Паўлаўна Волжына (1899, Ніжні Ноўгарад, фота Максіма Дзмітрыева). Са збору Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Адам Егорович Богданович и Александра Павловна Волжина (1899, Нижний Новгород, фото Максима Дмитриева). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Adam Bahdanovich', 'Maxim Dmitriev', 'Cabinet cards', '1899 photographs', '1890s portrait photographs'),
	},
	{
		'slug': 'fatagrafja-pavel-adamavch-bagdanovch',
		'filename': 'Pavel Adamovich Bahdanovich by Maxim Dmitriev in Nizhny Novgorod (1902) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Maxim Petrovich Dmitriev (1858–1948)',
		'author_death_years': {'Дзмітрыеў Максім Пятровіч': 1948},
		'allow_anonymous_override': False,
		'date_wikitext': '1902',
		'description_en': 'Original studio portrait of young Pavel Adamovich Bahdanovich (half-brother of Maksim Bahdanovich, 1902, Nizhny Novgorod) by Maxim Petrovich Dmitriev (1858–1948). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Павел Адамавіч Багдановіч у дзяцінстве (1902, Ніжні Ноўгарад, фота Максіма Дзмітрыева). Са збору Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Павел Адамович Богданович в детстве (1902, Нижний Новгород, фото Максима Дмитриева). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Maksim Bahdanovich', 'Maxim Dmitriev', 'Cabinet cards', '1902 photographs', '1900s portrait photographs'),
	},
	{
		'slug': 'aleksandra-afanasevna-mjakota',
		'filename': 'Aleksandra Afanasyevna Myakota by Sadowski and Kozlowski in Hrodna (1895) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Sadowski & Kozłowski photo studio (Hrodna)',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '1895',
		'description_en': 'Cabinet portrait photograph of Aleksandra Afanasyevna Myakota (aunt of Maksim Bahdanovich, 1895), photographed at Sadowski & Kozłowski studio in Hrodna. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Кабінетны фотапартрэт Аляксандры Апанасаўны Мякоты (1895, фотаатэлье Садоўскага і Казлоўскага, Гродна). Са збору Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Кабинетный фотопортрет Александры Афанасьевны Мякоты (1895, фотоателье Садовского и Козловского, Гродно). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Maksim Bahdanovich', 'Hrodna', 'Cabinet cards', '1895 photographs', '1890s portrait photographs'),
	},
	{
		'slug': 'pavlina-egorovna-bogdanovich',
		'filename': 'Pavlina Egorovna Bahdanovich by M. V. Straszuner studio in Minsk (1893) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'M. V. Straszuner photo studio (Minsk)',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '1893',
		'description_en': 'Cabinet portrait photograph of Pavlina Egorovna Bahdanovich (sister of Adam Bahdanovich, 1893), photographed at the M. V. Straszuner studio in Minsk. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Кабінетны фотапартрэт Паўліны Ягораўны Багдановіч (1893, фотаатэлье М. В. Страшунера, Мінск). Са збору Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Кабинетный фотопортрет Павлины Егоровны Богданович (1893, фотоателье М. В. Страшунера, Минск). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Maksim Bahdanovich', 'Minsk', 'Cabinet cards', '1893 photographs', '1890s portrait photographs'),
	},
	{
		'slug': 'marija-egorovna-bogdanovich',
		'filename': 'Maria Egorovna Bahdanovich by Sh. Lichtenberg studio in Odesa (1894) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Sh. Lichtenberg photo studio (Odesa)',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '1894',
		'description_en': 'Cabinet portrait photograph of Maria Egorovna Bahdanovich (sister of Adam Bahdanovich, 1894), photographed at the Sh. Lichtenberg studio in Odesa. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Кабінетны фотапартрэт Марыі Ягораўны Багдановіч (1894, фотаатэлье Ш. Ліхтэнберга, Адэса). Са збору Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Кабинетный фотопортрет Марии Егоровны Богданович (1894, фотоателье Ш. Лихтенберга, Одесса). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Maksim Bahdanovich', 'Cabinet cards', '1894 photographs', '1890s portrait photographs'),
	},
	{
		'slug': 'fotografija-fotoportret-shabunevskogo-stanislava-danilovicha',
		'filename': 'Architect Stanislau Shabuneuski studio portrait by V. Sryvkin (1901) - Gomel Palace and Park Ensemble.jpg',
		'author_wikitext': 'V. Sryvkin photo studio (Ryazan)',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '1901',
		'description_en': 'Original 1901 studio portrait photograph of Belarusian architect Stanislau Danilavich Shabuneuski (Stanisław Szabuniewski, 1868–1937), chief architect of Gomel, photographed at V. Sryvkin studio in Ryazan. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Фотапартрэт беларускага архітэктара Станіслава Данілавіча Шабунеўскага (1901, фотаатэлье В. Срыўкіна). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Фотопортрет белорусского архитектора Станислава Даниловича Шабуневского (1901, фотоателье В. Срывкина). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Gomel', 'Gomel Palace complex', 'Cabinet cards', '1901 photographs', '1900s portrait photographs'),
	},
	{
		'slug': 'fotografija-dobrovolnaja-pozharnaja-druzhina',
		'filename': 'Baranavichy Volunteer Fire Brigade group portrait by G. F. Baron studio (1894) - Baranavichy Museum.jpg',
		'author_wikitext': 'G. F. Baron photo studio (Baranavichy Station)',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '1894',
		'description_en': 'Group portrait photograph of members of the Baranavichy Volunteer Fire Brigade (1894), taken at the G. F. Baron photo studio at Baranavichy railway station. Collection of the Baranavichy Local Lore Museum.',
		'description_be': 'Групавы фотаздымак членаў Добраахвотнай пажарнай дружыны Баранавічаў (1894, фотаатэлье Г. Ф. Барона пры станцыі Баранавічы). Са збору Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Групповая фотография членов Добровольной пожарной дружины Барановичей (1894, фотоателье Г. Ф. Барона при станции Барановичи). Из собрания Барановичского краеведческого музея.',
		'categories': ('Baranavičy', 'Firefighters of Belarus', '1894 photographs', 'Photographs of Belarus'),
	},
	# --- B. Pre-1906 Regional & Family Studio Photographs (11) ---
	{
		'slug': 'fatagrafja-mklasheskaja-branslava-z-dzecm',
		'filename': 'Bronislava Miklaszewska with five children in Hrodna (1880-1889) - Hrodna Historical Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1880|1889}}',
		'description_en': '1880s mounted family portrait photograph of Bronislava Miklaszewska with five children (1880–1889). Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Сямейны фотаздымак Браніславы Міклашэўскай з пяццю дзецьмі (1880–1889). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Семейная фотография Брониславы Миклашевской с пятью детьми (1880–1889). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Hrodna', 'Cabinet cards', '1880s portrait photographs', 'Photographs of Belarus'),
	},
	{
		'slug': 'fotografiia-kuntysh-filimon-trofimovich',
		'filename': 'Filimon Trofimovich Kuntysh of Lyuban in military uniform (1901) - Lyuban Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1901',
		'description_en': '1901 portrait photograph of Filimon Trofimovich Kuntysh, native of Lyuban (Minsk Governorate), seated in Imperial Russian military uniform. Collection of the Lyuban Museum of People’s Glory.',
		'description_be': 'Фотапартрэт ураджэнца мястэчка Любань Філімона Трафімавіча Кунтыша ў вайсковай форме (1901). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Фотопортрет уроженца местечка Любань Филимона Трофимовича Кунтыша в военной форме (1901). Из собрания Любанского музея народной славы.',
		'categories': ('Liubań', '1901 photographs', '1900s portrait photographs', 'Photographs of Belarus'),
	},
	{
		'slug': 'fatagrafja-charvjakosk-aljaksandr',
		'filename': 'Alexander Chervyakovsky by M. Zablud studio in Hrodna (1902) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'M. Zablud photo studio (Hrodna)',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '1902',
		'description_en': 'Cabinet portrait photograph of Alexander Chervyakovsky (1902), photographed at M. Zablud studio in Hrodna. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Кабінетны фотапартрэт Аляксандра Чарвякоўскага (1902, фотаатэлье М. Заблуда, Гродна). Са збору Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Кабинетный фотопортрет Александра Червяковского (1902, фотоателье М. Заблуда, Гродно). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Hrodna', 'Cabinet cards', '1902 photographs', '1900s portrait photographs'),
	},
	{
		'slug': 'fatagrafja-vera-njuta--petr-gapanovchi',
		'filename': 'Vera, Nyuta, and Pyotr Hapanovich children by M. V. Straszuner studio in Minsk (1891-1900) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'M. V. Straszuner photo studio (Minsk)',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '{{other date|between|1891|1900}}',
		'description_en': 'Late 19th-century cabinet portrait of three children — Vera, Nyuta, and Pyotr Hapanovich — photographed at the M. V. Straszuner studio in Minsk. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Фотаздымак дзяцей Веры, Нюты і Пятра Гапановічаў (1891–1900, фотаатэлье М. В. Страшунера, Мінск). Са збору Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Фотография детей Веры, Нюты и Петра Гапановичей (1891–1900, фотоателье М. В. Страшунера, Минск). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Minsk', 'Cabinet cards', '1890s portrait photographs', 'Photographs of Belarus'),
	},
	{
		'slug': 'fatagrafja-137',
		'filename': 'Portrait of a woman with dark bow tie by G. Brodovsky studio in Moscow (1897) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'G. Brodovsky photo studio (Moscow)',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '1897',
		'description_en': '1897 cabinet portrait photograph of a woman with a dark bow tie from the Bahdanovich archive, taken at G. Brodovsky studio in Moscow. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Кабінетны фотапартрэт жанчыны з цёмнай бабачкай з архіва Багдановічаў (1897, фотаатэлье Г. Брадоўскага, Масква). Са збору Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Кабинетный фотопортрет женщины с тёмной бабочкой из архива Богдановичей (1897, фотоателье Г. Бродовского, Москва). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Cabinet cards', '1897 photographs', '1890s portrait photographs'),
	},
	{
		'slug': 'fatagrafja-282',
		'filename': 'Woman with young child by N. Okolov studio (1881-1900) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'N. Okolov photo studio',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '{{other date|between|1881|1900}}',
		'description_en': 'Late 19th-century cabinet photograph of a woman with a young child from the Bahdanovich family archive, taken at N. Okolov photo studio. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Кабінетны фотаздымак жанчыны з дзіцем (1881–1900, фотаатэлье Н. Окалава). Са збору Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Кабинетная фотография женщины с ребёнком (1881–1900, фотоателье Н. Околова). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Cabinet cards', '1890s portrait photographs'),
	},
	{
		'slug': 'fatagrafja-65',
		'filename': 'Ivan Konstantinovich Semakin in military officer uniform by J. Arnson studio in Siauliai (1881-1900) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'J. Arnson photo studio (Šiauliai)',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '{{other date|between|1881|1900}}',
		'description_en': 'Late 19th-century cabinet portrait of Russian military officer Ivan Konstantinovich Semakin, photographed at J. Arnson studio in Šiauliai (Shavli). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Кабінетны фотапартрэт афіцэра Івана Канстанцінавіча Сямакіна (1881–1900, фотаатэлье Я. Арнсона, Шаўлі). Са збору Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Кабинетный фотопортрет офицера Ивана Константиновича Семакина (1881–1900, фотоателье Я. Арнсона, Шавли). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Cabinet cards', '1890s portrait photographs'),
	},
	{
		'slug': 'fatagrafja-619',
		'filename': 'Portrait of an Imperial Russian officer by N. Okolov studio (1881-1900) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'N. Okolov photo studio',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '{{other date|between|1881|1900}}',
		'description_en': 'Late 19th-century cabinet portrait of a bearded Imperial Russian officer from the Bahdanovich family archive, photographed at N. Okolov studio. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Кабінетны фотапартрэт вайскоўца з архіва Багдановічаў (1881–1900, фотаатэлье Н. Окалава). Са збору Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Кабинетный фотопортрет военнослужащего из архива Богдановичей (1881–1900, фотоателье Н. Околова). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Cabinet cards', '1890s portrait photographs'),
	},
	{
		'slug': 'fatagrafja-164',
		'filename': 'Portrait of a young woman from the Bahdanovich archive by V. Yasvoin studio (1881-1900) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'V. Yasvoin photo studio (Saint Petersburg)',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '{{other date|between|1881|1900}}',
		'description_en': 'Late 19th-century oval cabinet portrait of a young woman from the Bahdanovich family archive, photographed at V. Yasvoin studio (Bolshaya Morskaya St., Saint Petersburg). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Авальны кабінетны партрэт маладой жанчыны з архіва Багдановічаў (1881–1900, фотаатэлье В. Ясвоіна). Са збору Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Овальный кабинетный портрет молодой женщины из архива Богдановичей (1881–1900, фотоателье В. Ясвоина). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Cabinet cards', '1890s portrait photographs'),
	},
	{
		'slug': 'fatagrafja-288',
		'filename': 'Portrait of a young man by Sadowski and Kozlowski studio in Hrodna (1891-1900) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Sadowski & Kozłowski photo studio (Hrodna)',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1891|1900}}',
		'description_en': 'Late 19th-century oval cabinet portrait of a young man from the Bahdanovich family archive, photographed at Sadowski & Kozłowski studio in Hrodna. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Авальны кабінетны партрэт маладога мужчыны (1891–1900, фотаатэлье Садоўскага і Казлоўскага, Гродна). Са збору Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Овальный кабинетный портрет молодого мужчины (1891–1900, фотоателье Садовского и Козловского, Гродно). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Hrodna', 'Cabinet cards', '1890s portrait photographs'),
	},
	{
		'slug': 'fatagrafja-542',
		'filename': 'Portrait of a young man by K. Gronhagen studio in Kaunas (1881-1900) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'K. Grönhagen photo studio (Kaunas)',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '{{other date|between|1881|1900}}',
		'description_en': 'Late 19th-century cabinet portrait of a young man from the Bahdanovich family archive, photographed at K. Grönhagen studio in Kaunas (Kowno). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Кабінетны фотапартрэт маладога мужчыны з архіва Багдановічаў (1881–1900, фотаатэлье К. Грэнгагена, Коўна). Са збору Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Кабинетный фотопортрет молодого мужчины из архива Богдановичей (1881–1900, фотоателье К. Гренгагена, Ковно). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Cabinet cards', '1890s portrait photographs'),
	},
	# --- C. Pre-1906 Banknotes & Postal History (7) ---
	{
		'slug': 'assignat-50-livrov-2',
		'filename': 'French Republic 50 livres assignat banknote, series 4295 No. 769 (1792) - Kobryn Suvorov Museum.jpg',
		'author_wikitext': 'French First Republic',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1792-12-14',
		'description_en': 'French Revolutionary assignat banknote of 50 livres ("République Française. Assignat de cinquante livres", decree of 14 December 1792, series 4295, No. 769). Collection of the A. V. Suvorov Kobryn Military Historical Museum.',
		'description_be': 'Французскі рэвалюцыйны асігнат 50 ліўраў (1792, серыя 4295, № 769). Са збору Кобрынскага ваенна-гістарычнага музея імя А. В. Суворава.',
		'description_ru': 'Французский революционный ассигнат 50 ливров (1792, серия 4295, № 769). Из собрания Кобринского военно-исторического музея имени А. В. Суворова.',
		'categories': ('Assignat', '1792 banknotes', 'Kobryn'),
	},
	{
		'slug': 'null-1-1',
		'filename': 'Russian Empire 1 ruble State Credit Note, series NB-386 (1898) - Orsha Museum.jpg',
		'author_wikitext': 'State Bank of the Russian Empire',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1898',
		'description_en': 'Obverse of a Russian Empire 1 ruble State Credit Note (1898 issue, series НБ-386). Collection of the Orsha Museum Complex of History and Culture.',
		'description_be': 'Дзяржаўны крэдытны білет Расійскай імперыі «Адзін рубель» (1898, серыя НБ-386). Са збору Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Государственный кредитный билет Российской империи «Один рубль» (1898, серия НБ-386). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Banknotes of the Russian Empire', 'Orša'),
	},
	{
		'slug': 'bilet-kreditnyi-gosudarstvennyi-odin-rubl-1-1',
		'filename': 'Russian Empire 1 ruble State Credit Note, series NV-453 (1898) - Orsha Museum.jpg',
		'author_wikitext': 'State Bank of the Russian Empire',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1898',
		'description_en': 'Obverse of a Russian Empire 1 ruble State Credit Note (1898 issue, series НВ-453). Collection of the Orsha Museum Complex of History and Culture.',
		'description_be': 'Дзяржаўны крэдытны білет Расійскай імперыі «Адзін рубель» (1898, серыя НВ-453). Са збору Музейнага комплексу гісторыі і культуры Аршаншчыны.',
		'description_ru': 'Государственный кредитный билет Российской империи «Один рубль» (1898, серия НВ-453). Из собрания Музейного комплекса истории и культуры Оршанщины.',
		'categories': ('Banknotes of the Russian Empire', 'Orša'),
	},
	{
		'slug': 'banknot-1-rubl',
		'filename': 'Russian Empire 1 ruble State Credit Note reverse (1898) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'State Bank of the Russian Empire',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1898',
		'description_en': 'Reverse of a Russian Empire 1 ruble State Credit Note (1898 issue, series НА-20). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Адваротны бок дзяржаўнага крэдытнага білета Расійскай імперыі 1 рубель (1898). Са збору Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Оборотная сторона государственного кредитного билета Российской империи 1 рубль (1898). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Banknotes of the Russian Empire',),
	},
	{
		'slug': 'banknot-odin-rubl-2',
		'filename': 'Russian Empire 1 ruble State Credit Note obverse, series NA-20 (1898) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'State Bank of the Russian Empire',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1898',
		'description_en': 'Obverse of a Russian Empire 1 ruble State Credit Note (1898 issue, series НА-20). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Аверс дзяржаўнага крэдытнага білета Расійскай імперыі «Адзін рубель» (1898, серыя НА-20). Са збору Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Аверс государственного кредитного билета Российской империи «Один рубль» (1898, серия НА-20). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Banknotes of the Russian Empire',),
	},
	{
		'slug': 'znak-denezhnyi-gosudarstvennyi-kreditnyi-bilet-3-tri-rublia',
		'filename': 'Russian Empire 3 rubles State Credit Note, series GV 785492 (1905) - Klichaw Museum.jpg',
		'author_wikitext': 'State Bank of the Russian Empire',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1905',
		'description_en': 'Obverse of a Russian Empire 3 rubles State Credit Note (1905 issue, series ГВ 785492). Collection of the Klichaw Local Lore Museum.',
		'description_be': 'Дзяржаўны крэдытны білет Расійскай імперыі «Тры рублі» (1905, серыя ГВ 785492). Са збору Клічаўскага краязнаўчага музея.',
		'description_ru': 'Государственный кредитный билет Российской империи «Три рубля» (1905, серия ГВ 785492). Из собрания Кличевского краеведческого музея.',
		'categories': ('Banknotes of the Russian Empire', 'Kličaŭ'),
	},
	{
		'slug': 'lst-adkriti-arhtektaru-francshku-vencelju',
		'filename': 'Polish postal card addressed to Nesvizh estate architect Franciszek Wencel (1892) - Nesvizh Museum.jpg',
		'author_wikitext': 'Kazimierz K. (1892)',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '1892',
		'description_en': 'Imperial Russian postal stationery card ("Открытое письмо", 1892) addressed in Polish to Franciszek Wencel, architect of Prince Antoni Radziwiłł’s Nesvizh estate ("Architekt Dóbr Nieśwież"). Collection of the Nesvizh Historical and Local Lore Museum.',
		'description_be': 'Паштовая картка на польскай мове, адрасаваная архітэктару маёнтка «Нясвіж» князя Антонія Радзівіла Францішку Венцэлю (1892). Са збору Нясвіжскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Открытое письмо на польском языке, адресованное архитектору имения «Несвиж» князя Антония Радзивилла Франтишку Венцелю (1892). Из собрания Несвижского историко-краеведческого музея.',
		'categories': ('Niasviž', 'Postcards of Belarus', '1892 in Belarus'),
	},
]


def main() -> None:
	'''Upload all 31 verified Batch 13 photographs, banknotes, and postcard to Commons.'''
	os.environ['PYWIKIBOT_DIR'] = DEFAULT_PYWIKIBOT_DIR
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	base_dir = Path('downloads/batch13')
	receipts_path = Path('batch13_receipts.json')
	receipts: list[dict[str, Any]] = json.loads(receipts_path.read_text(encoding='utf-8')) if receipts_path.exists() else []
	done_slugs = {r['slug'] for r in receipts if r.get('status') in ('uploaded', 'duplicate_sha1')}
	total = len(ITEMS)

	for idx, spec in enumerate(ITEMS, start=1):
		slug = spec['slug']
		if slug in done_slugs:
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
			author_death_years=spec['author_death_years'],
			allow_anonymous_override=spec['allow_anonymous_override'],
			current_year=2026,
		)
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
			description_en=spec['description_en'],
			description_be=spec['description_be'],
			description_ru=spec['description_ru'],
			author_wikitext=spec['author_wikitext'],
			date_wikitext=spec['date_wikitext'],
			categories=spec['categories'],
			image_url=rec.image_urls[0],
			use_artwork_template=False,
		)

		summary = f'Upload public domain pre-1906 historical photograph / banknote from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
		result = upload_to_commons(
			local_path=local_img,
			target_filename=spec['filename'],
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
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding='utf-8')
		print(f'[{idx}/{total}] UPLOADED {result["title"]}', flush=True)
		time.sleep(0.8)

	# Built-in Commons audit
	uploaded_titles = [r['commons_title'] for r in receipts if r.get('status') == 'uploaded']
	all_cats: set[str] = set()
	bad: list[tuple[str, str]] = []
	for i in range(0, len(uploaded_titles), 40):
		res = commons_site.simple_request(
			action='query',
			titles='|'.join(uploaded_titles[i:i + 40]),
			prop='categories',
			cllimit='max',
		).submit()
		for p in res['query']['pages'].values():
			t = p['title']
			for c in p.get('categories', []):
				ct = c['title']
				all_cats.add(ct)
				low = ct.lower()
				if any(k in low for k in ['error', 'incorrect', 'unknown (other)', 'problem', 'invalid', 'untagged', 'no license']):
					bad.append((t, ct))

	cat_list = sorted(all_cats)
	redlinks: list[str] = []
	for i in range(0, len(cat_list), 50):
		cres = commons_site.simple_request(action='query', titles='|'.join(cat_list[i:i + 50])).submit()
		for p in cres['query']['pages'].values():
			if 'missing' in p:
				redlinks.append(p['title'])

	print(f'BATCH 13 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
