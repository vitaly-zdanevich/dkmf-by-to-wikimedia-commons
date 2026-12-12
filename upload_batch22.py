'''Upload curated, visually & legally verified Batch 22 (55 works, 1906-1930 masters & manuscripts).

Includes 44 frameless 2D paintings by verified deceased masters (Mashkov, Malyutin,
Kustodiev, Bryullov, Drazdovich, Repin, Serov, Yehuda Pen, Konstantin Korovin,
Vitold Byalynitsky-Birulya, Stanislaw Zukowski, Ivan Dryapachenko), 4 official
1909-1918 Belarusian land/city plans, 3 graphic sheets (Gromov, Yeliseyev, Jodkowski),
and 4 autograph manuscripts by Yanka Kupala, Maksim Bahdanovich, and Leu Bahdanovich.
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


DEATH_YEARS: dict[str, int] = {
	'Машков И.И. Илья Иванович': 1944,
	'Малютин С.В. Сергей Васильевич': 1937,
	'Кустодиев Б.М. Борис Михайлович': 1927,
	'Драпачанка Іван Кірылавіч': 1936,
	'Брюллов К.П. Карл Павлович': 1852,
	'Драздовіч Язэп Нарцызавіч': 1954,
	'Репин И.Е. Илья Ефимович': 1930,
	'Серов В.А. Валентин Александрович': 1911,
	'Пэн Юдаль Мойшавіч': 1937,
	'Каровін Канстанцін Аляксеевіч': 1939,
	'Бялыніцкі-Біруля Вітольд Каэтанавіч': 1957,
	'Жукоўскі Станіслаў Юльянавіч': 1944,
	'Громаў Аляксандр Аляксандравіч': 1956,
	'Елісееў Канстанцін Сцяпанавіч': 1968,
	'Ядкоўскі Ю.': 1950,
	'Янка Купала': 1942,
	'Багдановіч Леў Адамавіч': 1918,
	'Багдановіч Максім Адамавіч': 1917,
}

ITEMS: list[dict[str, Any]] = [
	# --- Paintings by major 19th-early 20th century masters (44) ---
	{
		'slug': 'zhivopis-zhenskiji-portret-14',
		'filename': 'Ilya Mashkov - Female Portrait with Poppies (1908) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Ilya Mashkov}}',
		'date_wikitext': '1908',
		'description_en': 'Ilya Mashkov (1881–1944), "Female Portrait" (1908). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Ілья Іванавіч Машкоў (1881–1944). «Жаночы партрэт» (1908). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Илья Иванович Машков (1881–1944). «Женский портрет» (1908). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Paintings by Ilya Mashkov', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-more-alushta',
		'filename': 'Sergey Malyutin - Sea. Alushta (1906) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Sergey Malyutin}}',
		'date_wikitext': '1906',
		'description_en': 'Sergey Malyutin (1859–1937), "Sea. Alushta" (1906). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Сяргей Васільевіч Малюцін (1859–1937). «Мора. Алушта» (1906). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Сергей Васильевич Малютин (1859–1937). «Море. Алушта» (1906). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Sergey Malyutin', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-v-tereme-moji-dom',
		'filename': 'Boris Kustodiev - In the Terem, My House (1914-1918) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Boris Kustodiev}}',
		'date_wikitext': '{{other date|between|1914|1918}}',
		'description_en': 'Boris Kustodiev (1878–1927), "In the Terem (My House)" (1914–1918). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Барыс Міхайлавіч Кустодзіеў (1878–1927). «У “цераме” (мой дом)» (1914–1918). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Борис Михайлович Кустодиев (1878–1927). «В “тереме” (мой дом)» (1914–1918). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Paintings by Boris Kustodiev', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-polozhenie-vo-grob-hristos-v-grobu-spasitel-vo-grobe-eskiz',
		'filename': 'Karl Bryullov - Entombment of Christ sketch - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Karl Bryullov}}',
		'date_wikitext': '{{other date|before|1852}}',
		'description_en': 'Karl Bryullov (1799–1852), "Entombment of Christ (Christ in the Tomb)" oil sketch. Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Карл Паўлавіч Брулоў (1799–1852). «Пакладанне ў труну (Хрыстос у труне)», эскіз. Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Карл Павлович Брюллов (1799–1852). «Положение во гроб (Христос в гробу)», эскиз. Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Paintings by Karl Briullov', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-vseslav-polockiji-sidit-v-porube',
		'filename': 'Jazep Drazdovich - Vseslav of Polotsk in the Dungeon (1923) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Jazep Drazdovich (1888–1954)',
		'date_wikitext': '1923',
		'description_en': 'Jazep Drazdovich (1888–1954), "Vseslav of Polotsk Sitting in the Dungeon" (1923). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Язэп Нарцызавіч Драздовіч (1888–1954). «Усяслаў Полацкі сядзіць у порубе» (1923). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Язеп Нарцизович Дроздович (1888–1954). «Всеслав Полоцкий сидит в порубе» (1923). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Paintings by Jazep Drazdovič', 'Vseslav II, Prince of Polotsk', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-proshloe',
		'filename': 'Jazep Drazdovich - The Past (1927) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Jazep Drazdovich (1888–1954)',
		'date_wikitext': '1927',
		'description_en': 'Jazep Drazdovich (1888–1954), "The Past" (1927). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Язэп Нарцызавіч Драздовіч (1888–1954). «Мінулае» (1927). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Язеп Нарцизович Дроздович (1888–1954). «Прошлое» (1927). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Paintings by Jazep Drazdovič', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-portret--vasilija-semenovicha-svaroga',
		'filename': 'Ilya Repin - Portrait of Vasily Semyonovich Svarog (1915) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Ilya Yefimovich Repin}}',
		'date_wikitext': '1915',
		'description_en': 'Ilya Repin (1844–1930), "Portrait of Vasily Semyonovich Svarog" playing a double-necked guitar (1915). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Ілья Яфімавіч Рэпін (1844–1930). «Партрэт Васіля Сямёнавіча Сварога» (1915). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Илья Ефимович Репин (1844–1930). «Портрет Василия Семёновича Сварога» (1915). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Paintings by Ilya Yefimovich Repin', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-portret-gindus-anni-grigorevni',
		'filename': 'Valentin Serov - Portrait of Anna Grigoryevna Gindus (1910) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Valentin Serov}}',
		'date_wikitext': '1910',
		'description_en': 'Valentin Serov (1865–1911), "Portrait of Anna Grigoryevna Gindus" (1910). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Валянцін Аляксандравіч Сяроў (1865–1911). «Партрэт Ганны Рыгораўны Гіндус» (1910). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Валентин Александрович Серов (1865–1911). «Портрет Анны Григорьевны Гиндус» (1910). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Paintings by Valentin Serov', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-kabinet-nikolaja-ii-v-carskoji-stavke-v-mogileve',
		'filename': 'Ivan Dryapachenko - Study of Tsar Nicholas II at the Imperial Stavka in Mogilev (1917) - Mogilev Regional Museum.jpg',
		'author_wikitext': 'Ivan Kirillovich Dryapachenko (1881–1936)',
		'date_wikitext': '1917',
		'description_en': 'Ivan Dryapachenko (1881–1936), "Study of Tsar Nicholas II at the Imperial Stavka in Mogilev" (1917). Collection of the Mogilev Regional Museum of Local Lore named after E. R. Romanov.',
		'description_be': 'Іван Кірылавіч Драпачанка (1881–1936). «Кабінет Мікалая II у Царскай Стаўцы ў Магілёве» (1917). Са збору Магілёўскага абласнога краязнаўчага музея імя Е. Р. Раманава.',
		'description_ru': 'Иван Кириллович Дряпаченко (1881–1936). «Кабинет Николая II в Царской Ставке в Могилёве» (1917). Из собрания Могилёвского областного краеведческого музея имени Е. Р. Романова.',
		'categories': ('Ivan Dryapachenko', 'Nicholas II of Russia', 'Mogilev', 'Paintings in Belarus'),
	},
	# --- Yehuda (Yury) Pen (5) ---
	{
		'slug': 'zhivopis-portret-marka-shagala',
		'filename': 'Yury Pen - Portrait of Marc Chagall (1914) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Yury Pen}}',
		'date_wikitext': '1914',
		'description_en': 'Yehuda (Yury) Pen (1854–1937), "Portrait of Marc Chagall" (1914). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Юдаль (Юрый) Мойшавіч Пэн (1854–1937). «Партрэт Марка Шагала» (1914). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Юдель (Юрий) Моисеевич Пэн (1854–1937). «Портрет Марка Шагала» (1914). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Paintings by Yury Pen', 'Marc Chagall', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-portnoji',
		'filename': 'Yury Pen - The Tailor (1923) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Yury Pen}}',
		'date_wikitext': '1923',
		'description_en': 'Yehuda (Yury) Pen (1854–1937), "The Tailor" (1923). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Юдаль (Юрый) Мойшавіч Пэн (1854–1937). «Кравец» (1923). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Юдель (Юрий) Моисеевич Пэн (1854–1937). «Портной» (1923). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Paintings by Yury Pen', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-kupanie-loshadi',
		'filename': 'Yury Pen - Bathing a Horse (1910-1919) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Yury Pen}}',
		'date_wikitext': '{{other date|between|1910|1919}}',
		'description_en': 'Yehuda (Yury) Pen (1854–1937), "Bathing a Horse" (1910s). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Юдаль (Юрый) Мойшавіч Пэн (1854–1937). «Купанне каня» (1910-я гг.). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Юдель (Юрий) Моисеевич Пэн (1854–1937). «Купание лошади» (1910-е гг.). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Paintings by Yury Pen', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-domik-s-kozochkoji',
		'filename': 'Yury Pen - Little House with a Goat (1920-1929) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Yury Pen}}',
		'date_wikitext': '{{other date|between|1920|1929}}',
		'description_en': 'Yehuda (Yury) Pen (1854–1937), "Little House with a Goat" (1920s). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Юдаль (Юрый) Мойшавіч Пэн (1854–1937). «Домік з козачкай» (1920-я гг.). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Юдель (Юрий) Моисеевич Пэн (1854–1937). «Домик с козочкой» (1920-е гг.). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Paintings by Yury Pen', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-vecher-12',
		'filename': 'Yury Pen - Evening (1925-1929) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Yury Pen}}',
		'date_wikitext': '{{other date|between|1925|1929}}',
		'description_en': 'Yehuda (Yury) Pen (1854–1937), "Evening" depicting a Vitebsk church at dusk (1925–1929). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Юдаль (Юрый) Мойшавіч Пэн (1854–1937). «Вечар» (1925–1929). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Юдель (Юрий) Моисеевич Пэн (1854–1937). «Вечер» (1925–1929). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Paintings by Yury Pen', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	# --- Konstantin Korovin (4) ---
	{
		'slug': 'zhivopis-gurzuf',
		'filename': 'Konstantin Korovin - Gurzuf (1906) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Konstantin Korovin}}',
		'date_wikitext': '1906',
		'description_en': 'Konstantin Korovin (1861–1939), "Gurzuf" (1906). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Канстанцін Аляксеевіч Каровін (1861–1939). «Гурзуф» (1906). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Константин Алексеевич Коровин (1861–1939). «Гурзуф» (1906). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Paintings by Konstantin Korovin', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-portret-ni-komarovskoji',
		'filename': 'Konstantin Korovin - Portrait of N. I. Komarovskaya (1922) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Konstantin Korovin}}',
		'date_wikitext': '1922',
		'description_en': 'Konstantin Korovin (1861–1939), "Portrait of Nadezhda Ivanovna Komarovskaya" (1922). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Канстанцін Аляксеевіч Каровін (1861–1939). «Партрэт Н. І. Камароўскай» (1922). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Константин Алексеевич Коровин (1861–1939). «Портрет Н. И. Комаровской» (1922). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Paintings by Konstantin Korovin', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-na-verande-vecherom-fi-shaljapin-s-semeji',
		'filename': 'Konstantin Korovin - On the Veranda in the Evening, Feodor Chaliapin with Family (1920) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Konstantin Korovin}}',
		'date_wikitext': '1920',
		'description_en': 'Konstantin Korovin (1861–1939), "On the Veranda in the Evening (Feodor Chaliapin with Family)" (1920). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Канстанцін Аляксеевіч Каровін (1861–1939). «На верандзе ўвечары (Ф. І. Шаляпін з сям’ёй)» (1920). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Константин Алексеевич Коровин (1861–1939). «На веранде вечером (Ф. И. Шаляпин с семьёй)» (1920). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Paintings by Konstantin Korovin', 'Feodor Chaliapin', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-parizh-kafe-nochju',
		'filename': 'Konstantin Korovin - Paris, Cafe at Night (1912) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Konstantin Korovin}}',
		'date_wikitext': '1912',
		'description_en': 'Konstantin Korovin (1861–1939), "Paris. Cafe at Night" (1912). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Канстанцін Аляксеевіч Каровін (1861–1939). «Парыж. Кавярня ноччу» (1912). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Константин Алексеевич Коровин (1861–1939). «Париж. Кафе ночью» (1912). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Paintings by Konstantin Korovin', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	# --- Stanislaw Zukowski (15) ---
	{
		'slug': 'zhivopis-pejizazh-s-rechkoji-4',
		'filename': 'Stanislaw Zukowski - Landscape with a Stream (1910) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Stanisław Żukowski (1875–1944)',
		'date_wikitext': '1910',
		'description_en': 'Stanisław Żukowski (1875–1944), "Landscape with a Stream" (1910). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Станіслаў Юльянавіч Жукоўскі (1875–1944). «Пейзаж з рэчкай» (1910). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Станислав Юлианович Жуковский (1875–1944). «Пейзаж с речкой» (1910). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Stanislaw Żukowski', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-natjurmort-28',
		'filename': 'Stanislaw Zukowski - Still Life with Jug and Porcelain (1916-1917) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Stanisław Żukowski (1875–1944)',
		'date_wikitext': '{{other date|between|1916|1917}}',
		'description_en': 'Stanisław Żukowski (1875–1944), "Still Life" (1916–1917). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Станіслаў Юльянавіч Жукоўскі (1875–1944). «Нацюрморт» (1916–1917). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Станислав Юлианович Жуковский (1875–1944). «Натюрморт» (1916–1917). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Stanislaw Żukowski', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-polovode-2',
		'filename': 'Stanislaw Zukowski - Spring Flood (1916) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Stanisław Żukowski (1875–1944)',
		'date_wikitext': '1916',
		'description_en': 'Stanisław Żukowski (1875–1944), "Spring Flood" (1916). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Станіслаў Юльянавіч Жукоўскі (1875–1944). «Разводдзе» (1916). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Станислав Юлианович Жуковский (1875–1944). «Половодье» (1916). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Stanislaw Żukowski', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-zimniji-pejizazh-vjatka-rotonda-v-aleksandrovskom-sadu',
		'filename': 'Stanislaw Zukowski - Winter Landscape, Vyatka, Rotunda in Alexander Garden (1921) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Stanisław Żukowski (1875–1944)',
		'date_wikitext': '1921',
		'description_en': 'Stanisław Żukowski (1875–1944), "Winter Landscape. Vyatka (Rotunda in Alexander Garden)" (1921). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Станіслаў Юльянавіч Жукоўскі (1875–1944). «Зімовы пейзаж. Вятка (Ратонда ў Аляксандраўскім садзе)» (1921). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Станислав Юлианович Жуковский (1875–1944). «Зимний пейзаж. Вятка (Ротонда в Александровском саду)» (1921). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Stanislaw Żukowski', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-prud-2',
		'filename': 'Stanislaw Zukowski - Pond (1912) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Stanisław Żukowski (1875–1944)',
		'date_wikitext': '1912',
		'description_en': 'Stanisław Żukowski (1875–1944), "Pond" (1912). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Станіслаў Юльянавіч Жукоўскі (1875–1944). «Сажалка» (1912). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Станислав Юлианович Жуковский (1875–1944). «Пруд» (1912). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Stanislaw Żukowski', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-veranda',
		'filename': 'Stanislaw Zukowski - Veranda overlooking Lake (1913) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Stanisław Żukowski (1875–1944)',
		'date_wikitext': '1913',
		'description_en': 'Stanisław Żukowski (1875–1944), "Veranda" (1913). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Станіслаў Юльянавіч Жукоўскі (1875–1944). «Веранда» (1913). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Станислав Юлианович Жуковский (1875–1944). «Веранда» (1913). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Stanislaw Żukowski', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-vesna-idet-3',
		'filename': 'Stanislaw Zukowski - Spring is Coming (1924) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Stanisław Żukowski (1875–1944)',
		'date_wikitext': '1924',
		'description_en': 'Stanisław Żukowski (1875–1944), "Spring is Coming" (1924). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Станіслаў Юльянавіч Жукоўскі (1875–1944). «Вясна ідзе» (1924). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Станислав Юлианович Жуковский (1875–1944). «Весна идёт» (1924). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Stanislaw Żukowski', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-staraja-usadba',
		'filename': 'Stanislaw Zukowski - Old Estate (1910) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Stanisław Żukowski (1875–1944)',
		'date_wikitext': '1910',
		'description_en': 'Stanisław Żukowski (1875–1944), "Old Estate" (1910). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Станіслаў Юльянавіч Жукоўскі (1875–1944). «Старая сядзіба» (1910). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Станислав Юлианович Жуковский (1875–1944). «Старая усадьба» (1910). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Stanislaw Żukowski', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-osinovie-drova',
		'filename': 'Stanislaw Zukowski - Aspen Firewood (1914) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Stanisław Żukowski (1875–1944)',
		'date_wikitext': '1914',
		'description_en': 'Stanisław Żukowski (1875–1944), "Aspen Firewood" (1914). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Станіслаў Юльянавіч Жукоўскі (1875–1944). «Асінавыя дровы» (1914). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Станислав Юлианович Жуковский (1875–1944). «Осиновые дрова» (1914). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Stanislaw Żukowski', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-plotina',
		'filename': 'Stanislaw Zukowski - The Dam (1906) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Stanisław Żukowski (1875–1944)',
		'date_wikitext': '1906',
		'description_en': 'Stanisław Żukowski (1875–1944), "The Dam" (1906). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Станіслаў Юльянавіч Жукоўскі (1875–1944). «Плаціна» (1906). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Станислав Юлианович Жуковский (1875–1944). «Плотина» (1906). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Stanislaw Żukowski', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-veranda-2',
		'filename': 'Stanislaw Zukowski - Veranda in Summer Garden (1911) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Stanisław Żukowski (1875–1944)',
		'date_wikitext': '1911',
		'description_en': 'Stanisław Żukowski (1875–1944), "Veranda" (1911). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Станіслаў Юльянавіч Жукоўскі (1875–1944). «Веранда» (1911). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Станислав Юлианович Жуковский (1875–1944). «Веранда» (1911). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Stanislaw Żukowski', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-osen-v-usadbe',
		'filename': 'Stanislaw Zukowski - Autumn at the Estate (1906) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Stanisław Żukowski (1875–1944)',
		'date_wikitext': '1906',
		'description_en': 'Stanisław Żukowski (1875–1944), "Autumn at the Estate" (1906). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Станіслаў Юльянавіч Жукоўскі (1875–1944). «Восень у сядзібе» (1906). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Станислав Юлианович Жуковский (1875–1944). «Осень в усадьбе» (1906). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Stanislaw Żukowski', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-pervie-predvesniki-vesni-podsnezhniki',
		'filename': 'Stanislaw Zukowski - First Harbingers of Spring, Snowdrops (1910) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Stanisław Żukowski (1875–1944)',
		'date_wikitext': '1910',
		'description_en': 'Stanisław Żukowski (1875–1944), "First Harbingers of Spring. Snowdrops" (1910). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Станіслаў Юльянавіч Жукоўскі (1875–1944). «Першыя прадвеснікі вясны. Пралескі» (1910). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Станислав Юлианович Жуковский (1875–1944). «Первые предвестники весны. Подснежники» (1910). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Stanislaw Żukowski', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-nasturcii',
		'filename': 'Stanislaw Zukowski - Nasturtiums (1915) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Stanisław Żukowski (1875–1944)',
		'date_wikitext': '1915',
		'description_en': 'Stanisław Żukowski (1875–1944), "Nasturtiums" (1915). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Станіслаў Юльянавіч Жукоўскі (1875–1944). «Настурцыі» (1915). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Станислав Юлианович Жуковский (1875–1944). «Настурции» (1915). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Stanislaw Żukowski', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-osendacha',
		'filename': 'Stanislaw Zukowski - Autumn. Dacha (1910) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Stanisław Żukowski (1875–1944)',
		'date_wikitext': '1910',
		'description_en': 'Stanisław Żukowski (1875–1944), "Autumn. Dacha" (1910). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Станіслаў Юльянавіч Жукоўскі (1875–1944). «Восень. Дача» (1910). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Станислав Юлианович Жуковский (1875–1944). «Осень. Дача» (1910). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Stanislaw Żukowski', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	# --- Vitold Byalynitsky-Birulya (11) ---
	{
		'slug': 'zhivopis-pejizazh-s-rechkoji-3',
		'filename': 'Vitold Byalynitsky-Birulya - Landscape with a Stream (1911) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Vitold Byalynitsky-Birulya (1872–1957)',
		'date_wikitext': '1911',
		'description_en': 'Vitold Byalynitsky-Birulya (1872–1957), "Landscape with a Stream" (1911). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Вітольд Каэтанавіч Бялыніцкі-Біруля (1872–1957). «Пейзаж з рэчкай» (1911). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Витольд Каэтанович Бялыницкий-Бируля (1872–1957). «Пейзаж с речкой» (1911). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Vitold Białynicki-Birula', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-golubaja-chasovnja',
		'filename': 'Vitold Byalynitsky-Birulya - The Blue Chapel (1912) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Vitold Byalynitsky-Birulya (1872–1957)',
		'date_wikitext': '1912',
		'description_en': 'Vitold Byalynitsky-Birulya (1872–1957), "The Blue Chapel" (1912). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Вітольд Каэтанавіч Бялыніцкі-Біруля (1872–1957). «Блакітная капліца» (1912). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Витольд Каэтанович Бялыницкий-Бируля (1872–1957). «Голубая часовня» (1912). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Vitold Białynicki-Birula', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-chas-tishini-ozero-udomlja',
		'filename': 'Vitold Byalynitsky-Birulya - Hour of Silence, Lake Udomlya (1911) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Vitold Byalynitsky-Birulya (1872–1957)',
		'date_wikitext': '1911',
		'description_en': 'Vitold Byalynitsky-Birulya (1872–1957), "Hour of Silence. Lake Udomlya" (1911). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Вітольд Каэтанавіч Бялыніцкі-Біруля (1872–1957). «Час цішыні. Возера Удомля» (1911). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Витольд Каэтанович Бялыницкий-Бируля (1872–1957). «Час тишины. Озеро Удомля» (1911). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Vitold Białynicki-Birula', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-u-melnici-2',
		'filename': 'Vitold Byalynitsky-Birulya - At the Mill (1910) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Vitold Byalynitsky-Birulya (1872–1957)',
		'date_wikitext': '1910',
		'description_en': 'Vitold Byalynitsky-Birulya (1872–1957), "At the Mill" (1910). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Вітольд Каэтанавіч Бялыніцкі-Біруля (1872–1957). «Ля млына» (1910). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Витольд Каэтанович Бялыницкий-Бируля (1872–1957). «У мельницы» (1910). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Vitold Białynicki-Birula', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-rechka-vesnoji-etjud-k-odnoimennoji-kartine',
		'filename': 'Vitold Byalynitsky-Birulya - Stream in Spring study (1911) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Vitold Byalynitsky-Birulya (1872–1957)',
		'date_wikitext': '1911',
		'description_en': 'Vitold Byalynitsky-Birulya (1872–1957), "Stream in Spring" study for the painting of the same title (1911). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Вітольд Каэтанавіч Бялыніцкі-Біруля (1872–1957). «Рэчка вясной», эцюд да аднайменнай карціны (1911). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Витольд Каэтанович Бялыницкий-Бируля (1872–1957). «Речка весной», этюд к одноимённой картине (1911). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Vitold Białynicki-Birula', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-tihaja-osen',
		'filename': 'Vitold Byalynitsky-Birulya - Quiet Autumn (1916-1917) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Vitold Byalynitsky-Birulya (1872–1957)',
		'date_wikitext': '{{other date|between|1916|1917}}',
		'description_en': 'Vitold Byalynitsky-Birulya (1872–1957), "Quiet Autumn" (1916–1917). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Вітольд Каэтанавіч Бялыніцкі-Біруля (1872–1957). «Ціхая восень» (1916–1917). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Витольд Каэтанович Бялыницкий-Бируля (1872–1957). «Тихая осень» (1916–1917). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Vitold Białynicki-Birula', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-bistraja-reka',
		'filename': 'Vitold Byalynitsky-Birulya - Fast River (1908) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Vitold Byalynitsky-Birulya (1872–1957)',
		'date_wikitext': '1908',
		'description_en': 'Vitold Byalynitsky-Birulya (1872–1957), "Fast River" (1908). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Вітольд Каэтанавіч Бялыніцкі-Біруля (1872–1957). «Хуткая рака» (1908). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Витольд Каэтанович Бялыницкий-Бируля (1872–1957). «Быстрая река» (1908). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Vitold Białynicki-Birula', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-zimniji-son',
		'filename': 'Vitold Byalynitsky-Birulya - Winter Dream (1911) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Vitold Byalynitsky-Birulya (1872–1957)',
		'date_wikitext': '1911',
		'description_en': 'Vitold Byalynitsky-Birulya (1872–1957), "Winter Dream" (1911). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Вітольд Каэтанавіч Бялыніцкі-Біруля (1872–1957). «Зімовы сон» (1911). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Витольд Каэтанович Бялыницкий-Бируля (1872–1957). «Зимний сон» (1911). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Vitold Białynicki-Birula', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-vesna-idet-4',
		'filename': 'Vitold Byalynitsky-Birulya - Spring is Coming (1913) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Vitold Byalynitsky-Birulya (1872–1957)',
		'date_wikitext': '1913',
		'description_en': 'Vitold Byalynitsky-Birulya (1872–1957), "Spring is Coming" (1913). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Вітольд Каэтанавіч Бялыніцкі-Біруля (1872–1957). «Вясна ідзе» (1913). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Витольд Каэтанович Бялыницкий-Бируля (1872–1957). «Весна идёт» (1913). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Vitold Białynicki-Birula', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-nachalo-vesni-3',
		'filename': 'Vitold Byalynitsky-Birulya - Beginning of Spring (1912) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Vitold Byalynitsky-Birulya (1872–1957)',
		'date_wikitext': '1912',
		'description_en': 'Vitold Byalynitsky-Birulya (1872–1957), "Beginning of Spring" (1912). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Вітольд Каэтанавіч Бялыніцкі-Біруля (1872–1957). «Пачатак вясны» (1912). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Витольд Каэтанович Бялыницкий-Бируля (1872–1957). «Начало весны» (1912). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Vitold Białynicki-Birula', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'zhivopis-rannjaja-vesna-6',
		'filename': 'Vitold Byalynitsky-Birulya - Early Spring (1912) - National Art Museum of Belarus.jpg',
		'author_wikitext': 'Vitold Byalynitsky-Birulya (1872–1957)',
		'date_wikitext': '1912',
		'description_en': 'Vitold Byalynitsky-Birulya (1872–1957), "Early Spring" (1912). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Вітольд Каэтанавіч Бялыніцкі-Біруля (1872–1957). «Ранняя вясна» (1912). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Витольд Каэтанович Бялыницкий-Бируля (1872–1957). «Ранняя весна» (1912). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Vitold Białynicki-Birula', 'Paintings in the National Arts Museum of the Republic of Belarus'),
	},
	# --- Official cadastral land & city plans (4) ---
	{
		'slug': 'plan-zjamelni-plan-nareznoji-zastenka-krasniji-borok',
		'filename': 'Official land survey plan of Krasny Borok settlement (1909) - Lyuban Museum.jpg',
		'author_wikitext': 'R. Shishkovsky (surveyor)',
		'date_wikitext': '1909',
		'official_exempt': True,
		'description_en': 'Official cadastral land allotment plan of the Krasny Borok settlement (zastenak) drafted by surveyor R. Shishkovsky (1909). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Зямельны план нарэзкі засценка Красны Барок (1909), землямер Р. Шышкоўскі. Са збору Любанскага музея народнай славы.',
		'description_ru': 'План земельный «План нарезной застенка Красный Борок» (1909), землемер Р. Шишковский. Из собрания Любанского музея народной славы.',
		'categories': ('Old maps of Belarus', 'Liubań'),
	},
	{
		'slug': 'plan-chast-zemelnykh-nadelov-derevni-mashuki',
		'filename': 'Stolypin land reform cadastral plan of Mashuki village (1910) - Klieck Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1910',
		'official_exempt': True,
		'description_en': 'Official cadastral plan of peasant farmstead allotments in Mashuki village prepared during the Stolypin agrarian reform (1910). Collection of the Museum of History of Klieck Region.',
		'description_be': 'Зямельны план надзелаў вёскі Машукі перыяду Сталыпінскай аграрнай рэформы (1910). Са збору Музея гісторыі Клеччыны.',
		'description_ru': 'План части земельных наделов деревни Машуки периода Столыпинской аграрной реформы (1910). Из собрания Музея истории Клетчины.',
		'categories': ('Old maps of Belarus', 'Klieck'),
	},
	{
		'slug': 'plan-zjamelni-geometricheskji-specalniji-plan',
		'filename': 'Geometrical Special Plan of Peasant Land Bank plot 105 in Yaskovichi (1911) - Lyuban Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1911',
		'official_exempt': True,
		'description_en': 'Official Geometrical Special Plan of land plot No. 105 from the Minsk branch of the Peasant Land Bank estate Yaskovichi (1911). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Геаметрычны спецыяльны план зямельнага ўчастка № 105 маёнтка Яскавічы Мінскага аддзялення Сялянскага пазямельнага банка (1911). Са збору Любанскага музея народнай славы.',
		'description_ru': 'Геометрический специальный план земельного участка № 105 имения Ясковичи Минского отделения Крестьянского поземельного банка (1911). Из собрания Любанского музея народной славы.',
		'categories': ('Old maps of Belarus', 'Liubań'),
	},
	{
		'slug': 'plan--goroda-gorok-mogilevskoji-gubernii',
		'filename': 'Plan of the Town of Horki, Mogilev Governorate (1918 copy of 1887 survey) - Horki Museum.jpg',
		'author_wikitext': 'M. Charnou (copyist, after 1887 official survey)',
		'date_wikitext': '1918',
		'official_exempt': True,
		'description_en': 'Official town plan of Horki (Gorki), Mogilev Governorate, scaled 1 inch to 100 sazhens, copied in 1918 from the 1887 municipal survey with street names, Sloboda and Zarechye districts, rivers, and ponds. Collection of the Horki District Historical and Ethnographic Museum.',
		'description_be': 'План горада Горак Магілёўскай губерніі (1918, копія з плана 1887 г. з дапаўненнямі). Са збору Горацкага раённага гісторыка-этнаграфічнага музея.',
		'description_ru': 'План города Горок Могилёвской губернии (1918, копия с плана 1887 г. с изменениями и дополнениями). Из собрания Горецкого районного историко-этнографического музея.',
		'categories': ('Old maps of Belarus', 'Horki'),
	},
	# --- Graphic works by verified deceased artists (3) ---
	{
		'slug': 'grafchni-arkush-balerina-v-zerkale',
		'filename': 'Alexander Gromov - Ballerina in the Mirror (1921) - State Museum of History of Belarusian Literature.jpg',
		'author_wikitext': 'Alexander Alexandrovich Gromov (1886–1956)',
		'date_wikitext': '1921',
		'description_en': 'Alexander Gromov (1886–1956), "Ballerina in the Mirror" (1921), signed "А. Громов - 21." in the lower right. Collection of the State Museum of the History of Belarusian Literature.',
		'description_be': 'Аляксандр Аляксандравіч Громаў (1886–1956). Графічны аркуш «Балерына ў люстэрку» (1921). Са збору Дзяржаўнага музея гісторыі беларускай літаратуры.',
		'description_ru': 'Александр Александрович Громов (1886–1956). Графический лист «Балерина в зеркале» (1921). Из собрания Государственного музея истории белорусской литературы.',
		'categories': ('Alexander Gromov', 'State Museum of the History of Belarusian Literature'),
	},
	{
		'slug': 'grafchni-lst-bjada',
		'filename': 'Konstantin Yeliseyev - Costume design Biada for Yanka Kupala play Eternal Song (1921) - Yanka Kupala Museum.jpg',
		'author_wikitext': 'Konstantin Stepanovich Yeliseyev (1890–1968)',
		'date_wikitext': '1921',
		'description_en': 'Konstantin Yeliseyev (1890–1968), theatrical costume sketch "Biada" (Misfortune) for the stage production of Yanka Kupala\'s dramatic poem "Eternal Song" (1921), pencil on paper. Collection of the Yanka Kupala State Literary Museum.',
		'description_be': 'Канстанцін Сцяпанавіч Елісееў (1890–1968). Эскіз тэатральнага касцюма «Бяда» да спектакля паводле паэмы Янкі Купалы «Адвечная песня» (1921). Са збору Дзяржаўнага літаратурнага музея Янкі Купалы.',
		'description_ru': 'Константин Степанович Елисеев (1890–1968). Эскиз театрального костюма «Беда» к спектаклю по поэме Янки Купалы «Извечная песня» (1921). Из собрания Государственного литературного музея Янки Купалы.',
		'categories': ('Kostiantyn Yelisieiev', 'Yanka Kupala'),
	},
	{
		'slug': 'grafchni-arkush-atorowka-i-kosciol-po-jezuicki-w-perwszej-cwierci-xix-wieku',
		'filename': 'Jozef Jodkowski - Batorowka and Post-Jesuit Church in Hrodna in the early 19th century (1920) - Hrodna Museum.jpg',
		'author_wikitext': 'Józef Jodkowski (1890–1950)',
		'date_wikitext': '1920',
		'description_en': 'Józef Jodkowski (1890–1950), graphic view "Batorówka i kościół po-jezuicki w pierwszej ćwierci XIX wieku" (Batorówka and the former Jesuit church in Hrodna in the first quarter of the 19th century, 1920), executed after Napoleon Orda and signed by Jodkowski. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Юзаф Ядкоўскі (1890–1950). Графічны аркуш «Batorówka i kościół po-jezuicki w pierwszej ćwierci XIX wieku» (1920). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Юзеф Ядковский (1890–1950). Графический лист «Batorówka i kościół po-jezuicki w pierwszej ćwierci XIX wieku» (1920). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('Józef Jodkowski', 'Hrodna'),
	},
	# --- Autograph manuscripts by Yanka Kupala, Maksim & Leu Bahdanovich (4) ---
	{
		'slug': 'rukaps-spadchina-sjavec-run-pershi-sneg',
		'filename': 'Yanka Kupala - Autograph manuscript of poems Spadchyna, Siaviec, Run, Pershy snieh (1918) - Yanka Kupala Museum.jpg',
		'author_wikitext': '{{Creator:Janka Kupala}}',
		'date_wikitext': '1918-11',
		'use_artwork': False,
		'description_en': 'Autograph Belarusian-language poetry manuscript by Yanka Kupala (1882–1942) containing the poems "Spadchyna" (Heritage, Orsha, 19 November 1918), "Siaviec" (Sower), "Run" (Young Shoots, shown), and "Pershy snieh" (First Snow, Smolensk, 20 November 1918). Collection of the Yanka Kupala State Literary Museum.',
		'description_be': 'Аўтограф вершаў Янкі Купалы «Спадчына» (Орша, 19.11.1918), «Сявец», «Рунь», «Першы сьнег» (Смаленск, 20.11.1918). Са збору Дзяржаўнага літаратурнага музея Янкі Купалы.',
		'description_ru': 'Автограф стихотворений Янки Купалы «Спадчына», «Сявец», «Рунь», «Першы сьнег» (ноябрь 1918 г.). Из собрания Государственного литературного музея Янки Купалы.',
		'categories': ('Yanka Kupala', 'Belarusian-language manuscripts'),
	},
	{
		'slug': 'rukaps-dokazatelstvo-geometricheskih-teorem-2',
		'filename': 'Leu Bahdanovich - Autograph notebook Proofs of Geometrical Theorems (1909) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Leu Adamavich Bahdanovich (1894–1918)',
		'date_wikitext': '1909',
		'use_artwork': False,
		'description_en': 'Autograph mathematics notebook "Proofs of Geometrical Theorems" written by Leu Bahdanovich (1894–1918), younger brother of Belarusian poet Maksim Bahdanovich (1909). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Рукапісны сшытак Льва Адамавіча Багдановіча (1894–1918) «Доказательство геометрических теорем» (1909). Са збору Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Рукописная тетрадь Льва Адамовича Богдановича (1894–1918) «Доказательство геометрических теорем» (1909). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Maksim Bahdanovich Museum, Minsk', 'Russian-language manuscripts'),
	},
	{
		'slug': 'rukaps-sbornik-reshenji-geometricheskih-zadach-na-postroene',
		'filename': 'Leu Bahdanovich - Autograph notebook Collection of Solutions to Geometric Construction Problems (1909) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Leu Adamavich Bahdanovich (1894–1918)',
		'date_wikitext': '1909-07-21',
		'use_artwork': False,
		'description_en': 'Autograph mathematics notebook "Collection of Solutions to Geometric Construction Problems" by Leu Bahdanovich (1894–1918), started 21 July 1909. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Рукапісны сшытак Льва Адамавіча Багдановіча (1894–1918) «Сборник решеній геометрических задач на построеніе» (1909). Са збору Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Рукописная тетрадь Льва Адамовича Богдановича (1894–1918) «Сборник решений геометрических задач на построение» (1909). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Maksim Bahdanovich Museum, Minsk', 'Russian-language manuscripts'),
	},
	{
		'slug': 'rukaps-zelenja',
		'filename': 'Maksim Bahdanovich - Autograph poetry notebook Zelenia (1914) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': '{{Creator:Maksim Bahdanovič}}',
		'date_wikitext': '1914',
		'use_artwork': False,
		'description_en': 'Autograph poetry manuscript notebook "Zelenia" (1914) by Belarusian classic poet Maksim Bahdanovich (1891–1917), containing 22 poems in his own Russian translations. Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Аўтограф сшытка вершаў Максіма Багдановіча (1891–1917) «Зеленя» (1914) — 22 вершы ва ўласных перакладах аўтара на рускую мову. Са збору Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Автограф тетради стихотворений Максима Богдановича (1891–1917) «Зеленя» (1914) — 22 стихотворения в собственных переводах автора на русский язык. Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Maksim Bahdanovich', 'Maksim Bahdanovich Museum, Minsk', 'Russian-language manuscripts'),
	},
]


def main() -> None:
	'''Upload all 55 curated Batch 22 items to Wikimedia Commons and audit.'''
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	base_dir = Path('downloads/batch22_art_1906_1930')
	receipts_path = Path('batch22_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists():
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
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
			author_death_years=DEATH_YEARS,
			allow_anonymous_override=False,
			is_belarus_official_exempt=bool(spec.get('official_exempt', False)),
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
			use_artwork_template=spec.get('use_artwork', True),
		)

		summary = f'Upload public domain museum work from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
				if any(k in low for k in ['error', 'incorrect', 'unknown (other)', 'problem', 'untagged', 'no license']):
					bad.append((t, ct))

	cat_list = sorted(all_cats)
	redlinks: list[str] = []
	for i in range(0, len(cat_list), 50):
		cres = commons_site.simple_request(action='query', titles='|'.join(cat_list[i:i + 50])).submit()
		for p in cres['query']['pages'].values():
			if 'missing' in p:
				redlinks.append(p['title'])

	print(f'BATCH 22 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
