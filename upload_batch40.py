'''Upload Batch 40: 61 visually verified flat 2D historical maps, prints, Soviet/WWI posters, pre-1931 official Belarusian archival documents, and 1937-1955 USSR banknotes and state bonds.

Combines:
- 3 pre-1906 historical maps & engraving (rotated upright 1803 Alexey Osipov engraving
  of Field Marshal Pyotr Rumyantsev-Zadunaisky, cropped 1884 General Plan of Brest-Litovsk
  Fortress, cropped 1841 James Wyld Jr. Map of the Kingdom of Poland)
- 3 pre-1931 published posters (1914-1917 WWI satirical lubok, 1921 Third International
  poster, 1920s Soviet cooperative poster)
- 7 pre-1906 parish visitation, confession, and metric registers (1781-1896)
- 38 pre-1931 official Imperial Russian, BSSR, and Second Polish Republic documents
  (1906-1913 172nd Lida Infantry Regiment clerical registers, 1907-1930 Baranavichy
  notarial & cross-border BSSR-Poland deeds, 1909-1918 civil metric extracts, 1909-1921
  school & official certificates, Peasants' Land Bank & State Savings Bank passbooks,
  1916 Yaroslavl katorga prison pass)
- 10 official 1937-1955 USSR banknotes (1, 3, 5, 10 chervontsev; 1938 1 ruble) and
  State Reconstruction/Development Loan bonds (1946 200r, 1954 50r, 1955 10r & 50r)
  under PD-RU-exempt

Every item was visually inspected on contact sheets, SHA-1 deduplicated, and verified
legally eligible for Wikimedia Commons.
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
	'Алексей А.О. Агапиевич Осипов': 1847,
	'Уайлд Джэймс (малодшы)': 1887,
}


ITEMS: list[dict[str, Any]] = [
	# --- 1. Historical Engraving, Maps & Pre-1931 Published Posters (6) ---
	{
		'fname': '011_gravjura-graf-petr-aleksandrovich-rumjancev-zadunajiskji_86a7a0a2-1c77-4298-941d-02d9bc2ce882',
		'prepped': True,
		'filename': 'Alexey Osipov - Portrait engraving of Count Pyotr Alexandrovich Rumyantsev-Zadunaisky (1803) - Gomel Palace and Park Ensemble.jpg',
		'author_wikitext': 'Alexey Agapievich Osipov (1770–1847)',
		'date_wikitext': '1803',
		'description_en': 'Copperplate portrait engraving of Field Marshal Count Pyotr Alexandrovich Rumyantsev-Zadunaisky (1725-1796), owner of the Gomel estate and builder of Gomel Palace, engraved by Alexey Osipov (1803). Collection of the Gomel Palace and Park Ensemble. Rotated upright from the catalog photograph.',
		'description_be': 'Гравюра Аляксея Осіпава «Граф Пётр Аляксандравіч Румянцаў-Задунайскі» (1803). Зборы Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Гравюра Алексея Осипова «Граф Петр Александрович Румянцев-Задунайский» (1803). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Pyotr Alexandrovich Rumyantsev-Zadunaisky', '1803 prints', 'Gomel Palace and Park Ensemble (museum)'),
		'use_artwork': True,
	},
	{
		'fname': '017_plan-chertezh-generalniji-plan-brest-litovskoji-kreposti_69708ca7-614c-4854-bc48-fd22110ae61c',
		'prepped': True,
		'filename': 'General Plan of Brest-Litovsk Fortress showing works completed in 1884 (1884) - Brest Fortress Memorial Complex.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1884',
		'description_en': 'General engineering plan of the Brest-Litovsk Fortress showing fortification works completed in 1884 ("Генеральный планъ Брестъ-Литовской крѣпости съ показаніемъ произведенныхъ работъ въ 1884 году"). Collection of the Brest Hero-Fortress Memorial Complex. Cropped from the catalog photograph to remove the outer display frame.',
		'description_be': 'Генеральны план Брэст-Літоўскай крэпасці з паказаннем выкананых работ у 1884 годзе (1884). Зборы Мемарыяльнага комплексу «Брэсцкая крэпасць-герой».',
		'description_ru': 'Генеральный план Брест-Литовской крепости с показанием произведённых работ в 1884 году (1884). Из собрания Мемориального комплекса «Брестская крепость-герой».',
		'categories': ('Brest Fortress', 'Maps of Brest (Belarus)', '1884 maps', 'Old maps of Belarus'),
		'use_artwork': False,
	},
	{
		'fname': '019_karta-7_30bba75e-0dd1-4a17-9e3a-8eb0ee2801d6',
		'prepped': True,
		'filename': 'James Wyld - A Map of the Kingdom of Poland Describing its Ancient Limits with the Dismemberments (1841) - Smarhon Museum.jpg',
		'author_wikitext': 'James Wyld the Younger (1812–1887)',
		'date_wikitext': '1841',
		'description_en': 'English map by royal geographer James Wyld the Younger titled "A Map of the Kingdom of Poland, Describing its Ancient Limits with the Dismemberments, Showing its Present Boundary as Settled by Act of Congress at Vienna" (London, 1841). Collection of the Smarhon Historical and Local Lore Museum. Cropped from the catalog photograph to remove the outer frame.',
		'description_be': 'Карта Каралеўства Польскага і падзелаў Рэчы Паспалітай Джэймса Уайлда малодшага (Лондан, 1841). Зборы Смаргонскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Карта Королевства Польского и разделов Речи Посполитой Джеймса Уайлда младшего (Лондон, 1841). Из собрания Сморгонского историко-краеведческого музея.',
		'categories': ('Maps by James Wyld', '1841 maps', '19th-century maps of Poland', 'Old maps of Belarus'),
		'use_artwork': False,
	},
	{
		'fname': '013_plakat-eh-vi-mobilizovannie_5ec53fea-8270-4e5e-a30f-de91fdeefecd',
		'filename': 'World War I satirical lubok poster Eh vy mobilizovannye (1914-1917) - Minsk Regional Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1914|1917}}',
		'description_en': 'Russian Empire World War I color satirical lubok poster titled "Эхъ вы!.. мобилизованные!" (1914-1917). Collection of the Minsk Regional Local Lore Museum (Maladziečna).',
		'description_be': 'Плакат-лубок Першай сусветнай вайны «Эх вы!.. мабілізаваныя!» (1914—1917). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Сатирический лубочный плакат Первой мировой войны «Эхъ вы!.. мобилизованные!» (1914—1917). Из собрания Минского областного краеведческого музея.',
		'categories': ('World War I posters of Russia', 'Posters of Russia'),
		'anon_country': 'RU',
		'use_artwork': True,
	},
	{
		'fname': '001_plakat--internacional_d9e52f85-b710-43b6-af4d-32936960d509',
		'filename': 'Soviet propaganda poster III-y Internatsional (1921) - Minsk Regional Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1921',
		'description_en': 'Early Soviet propaganda poster "III-й Интернационал" (Third International / Comintern, 1921). Collection of the Minsk Regional Local Lore Museum.',
		'description_be': 'Савецкі агітацыйны плакат «III-ці Інтэрнацыянал» (1921). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Советский агитационный плакат «III-й Интернационал» (1921). Из собрания Минского областного краеведческого музея.',
		'categories': ('1920s posters of the Soviet Union', '1921 posters', 'Posters of the Soviet Union'),
		'anon_country': 'RU',
		'use_artwork': True,
	},
	{
		'fname': '009_plakat-kooperacija-snabzhaet-deshevimi-i-dobrokachestvennimi_53b00778-57aa-4983-993d-7cce8411e1d2',
		'filename': 'Soviet cooperative poster Kooperatsiya snabzhaet deshevymi i dobrokachestvennymi tovarami (1920s) - Minsk Regional Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1920|1930}}',
		'description_en': '1920s Soviet cooperative poster "Кооперация снабжает дешёвыми и доброкачественными товарами" ("Cooperation supplies cheap and high-quality goods"). Collection of the Minsk Regional Local Lore Museum.',
		'description_be': 'Савецкі плакат 1920-х гадоў «Кааперацыя забяспечвае таннымі і добраякаснымі таварамі». Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Советский плакат 1920-х годов «Кооперация снабжает дешёвыми и доброкачественными товарами». Из собрания Минского областного краеведческого музея.',
		'categories': ('1920s posters of the Soviet Union', 'Posters of the Soviet Union'),
		'anon_country': 'RU',
		'use_artwork': True,
	},

	# --- 2. Pre-1906 Parish Visitation, Confession & Metric Registers (7) ---
	{
		'fname': '020_knga-ksiega-zawierajaca-cztery-wizyty-kosciola-pafialnego-st_07f2030c-06d9-47fe-8a88-56913132c89b',
		'filename': 'Starayelnya Catholic Parish Church four visitation book cover 1786-1830 (1781-1831) - Navahrudak Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1786|1830}}',
		'description_en': 'Marbled front cover with manuscript title label of the parish visitation book "Księga zawierająca cztery wizyty kościoła parafialnego Starojelenskiego z roku 1786, 1818, 1821 i 1830". Collection of the Navahrudak Historical and Local Lore Museum.',
		'description_be': 'Вокладка рукапіснай кнігі візітацый Стараельненскага парафіяльнага касцёла за 1786, 1818, 1821 і 1830 гг. Зборы Навагрудскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Обложка рукописной книги визитаций Староельненского приходского костёла за 1786, 1818, 1821 и 1830 гг. Из собрания Новогрудского историко-краеведческого музея.',
		'categories': ('18th-century manuscripts', '19th-century manuscripts', 'Parish registers', 'Navahrudak'),
	},
	{
		'fname': '021_knga-ispovdnaji-spis-za-1844-1845-i-1846-godi-eremickoji-voz_2ef88650-7ee5-403a-9cb6-a60ce9ab4b04',
		'filename': 'Yeremichy Ascension Church confession register cover for 1844-1846 (1844-1846) - Navahrudak Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1844|1846}}',
		'description_en': 'Front cover of the manuscript confession register of Yeremichy Ascension Church for 1844, 1845, and 1846 ("Исповѣдная роспись за 1844, 1845 и 1846 годы Еремичской Вознесенской церкви"). Collection of the Navahrudak Historical and Local Lore Museum.',
		'description_be': 'Вокладка рукапіснай спавядальнай кнігі Ярэміцкай Узнясенскай царквы за 1844—1846 гг. Зборы Навагрудскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Обложка рукописной исповедной росписи Еремичской Вознесенской церкви за 1844—1846 гг. Из собрания Новогрудского историко-краеведческого музея.',
		'categories': ('19th-century manuscripts', 'Parish registers', 'Navahrudak'),
	},
	{
		'fname': '034_knga-kniga-ucheta-krepostnih-krestjan-o-posezchenii-cerkvi-i_2822d760-16a2-4b66-a34e-8b515add1b1f',
		'filename': 'Parish register of serf church attendance and confession cover (1848-1853) - Navahrudak Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '{{other date|between|1848|1853}}',
		'description_en': 'Front cover of a mid-19th-century parish register recording serf attendance at church and confession (1848-1853). Collection of the Navahrudak Historical and Local Lore Museum.',
		'description_be': 'Вокладка рукапіснай кнігі ўліку наведвання царквы і споведзі прыгонных сялян (1848—1853). Зборы Навагрудскага гісторыка-краязнаўчага музея.',
		'description_ru': 'Обложка рукописной книги учёта посещения церкви и исповеди крепостных крестьян (1848—1853). Из собрания Новогрудского историко-краеведческого музея.',
		'categories': ('19th-century manuscripts', 'Parish registers', 'Navahrudak'),
	},
	{
		'fname': '042_o-rodivshihsja-brakosochetavshihsja-i-umershih-4_8209dd25-e8d3-4174-927e-4e6a8b2cb0bf',
		'filename': 'Orthodox church metric book of births, marriages, and deaths spread (1874) - Miory Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1874',
		'description_en': 'Open spread of an 1874 Imperial Russian church metric book recording births, marriages, and deaths. Collection of the Miory Historical and Ethnographic Museum.',
		'description_be': 'Разгортка царкоўнай метрычнай кнігі аб народжаных, шлюбах і памерлых (1874). Зборы Міёрскага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Разворот церковной метрической книги о родившихся, бракосочетавшихся и умерших (1874). Из собрания Миорского историко-этнографического музея.',
		'categories': ('Parish registers', 'Vital records of Belarus', 'Documents of the Russian Empire', 'Miory'),
	},
	{
		'fname': '045_o-rodivshihsja-brakosochetavshihsja-umershih_10135b84-f300-49f5-adee-a48d5eda87a7',
		'filename': 'Orthodox church metric book of births, marriages, and deaths spread (1885) - Miory Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1885',
		'description_en': 'Open spread of an 1885 Imperial Russian church metric book recording births, marriages, and deaths. Collection of the Miory Historical and Ethnographic Museum.',
		'description_be': 'Разгортка царкоўнай метрычнай кнігі аб народжаных, шлюбах і памерлых (1885). Зборы Міёрскага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Разворот церковной метрической книги о родившихся, бракосочетавшихся и умерших (1885). Из собрания Миорского историко-этнографического музея.',
		'categories': ('Parish registers', 'Vital records of Belarus', 'Documents of the Russian Empire', 'Miory'),
	},
	{
		'fname': '043_o-rodivshihsja-brakosochetavshihsja-i-umershih-5_9671fc87-0785-48c8-a0b7-76984d75584e',
		'filename': 'Orthodox church metric book of births, marriages, and deaths spread (1886) - Miory Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1886',
		'description_en': 'Open spread of an 1886 Imperial Russian church metric book recording births, marriages, and deaths. Collection of the Miory Historical and Ethnographic Museum.',
		'description_be': 'Разгортка царкоўнай метрычнай кнігі аб народжаных, шлюбах і памерлых (1886). Зборы Міёрскага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Разворот церковной метрической книги о родившихся, бракосочетавшихся и умерших (1886). Из собрания Миорского историко-этнографического музея.',
		'categories': ('Parish registers', 'Vital records of Belarus', 'Documents of the Russian Empire', 'Miory'),
	},
	{
		'fname': '044_o-rodivshihsja-brakosochetavshihsja-i-umershih_b237a161-0342-4610-888d-788e6aa0c6b9',
		'filename': 'Orthodox church metric book of births, marriages, and deaths spread (1896) - Miory Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1896',
		'description_en': 'Open spread of an 1896 Imperial Russian church metric book recording births, marriages, and deaths. Collection of the Miory Historical and Ethnographic Museum.',
		'description_be': 'Разгортка царкоўнай метрычнай кнігі аб народжаных, шлюбах і памерлых (1896). Зборы Міёрскага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Разворот церковной метрической книги о родившихся, бракосочетавшихся и умерших (1896). Из собрания Миорского историко-этнографического музея.',
		'categories': ('Parish registers', 'Vital records of Belarus', 'Documents of the Russian Empire', 'Miory'),
	},

	# --- 3. Pre-1931 Official State, Civil Registry, Military & Notarial Documents (38) ---
	{
		'fname': '040_o-rodivshihsja-i-brakosochetavshihsja_28e52227-a31a-4d7f-8767-eb1f6bd6421c',
		'filename': 'Official church metric book of births and marriages spread (1907) - Miory Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1907',
		'description_en': 'Open spread of a 1907 official civil-status church metric book recording births and marriages in the Russian Empire. Collection of the Miory Historical and Ethnographic Museum.',
		'description_be': 'Разгортка царкоўнай метрычнай кнігі аб народжаных і шлюбах (1907). Зборы Міёрскага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Разворот церковной метрической книги о родившихся и бракосочетавшихся (1907). Из собрания Миорского историко-этнографического музея.',
		'categories': ('Parish registers', 'Vital records of Belarus', 'Documents of the Russian Empire', 'Miory'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '041_ob-umershih_87387b73-657d-462e-a97e-1c6f2ba78285',
		'filename': 'Official church metric book of deaths spread in Second Polish Republic (1930) - Miory Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1930',
		'description_en': 'Open spread of a 1930 official civil-status parish metric book of deaths from the Miory region (Second Polish Republic). Collection of the Miory Historical and Ethnographic Museum.',
		'description_be': 'Разгортка афіцыйнай метрычнай кнігі аб памерлых (1930). Зборы Міёрскага гісторыка-этнаграфічнага музея.',
		'description_ru': 'Разворот официальной метрической книги об умерших (1930). Из собрания Миорского историко-этнографического музея.',
		'categories': ('Parish registers', 'Vital records of Belarus', 'Documents of the Second Polish Republic', 'Miory'),
		'exempt_tag': 'PD-Polishsymbol',
	},
	{
		'fname': '079_dakument-klirovaja-vedomost-cerkvi-172-go-pehotnogo-lidskogo_fba8d43a-1cbd-4b27-83b7-7da0c9a45143',
		'filename': 'Clerical register cover of the 172nd Lida Infantry Regiment church (1906) - Lida Museum.jpg',
		'author_wikitext': '172nd Lida Infantry Regiment',
		'date_wikitext': '1906',
		'description_en': 'Official clerical register (Klirovaya vedomost) cover of the regimental church of the 172nd Lida Infantry Regiment of the Imperial Russian Army for 1906. Collection of the Lida Historical and Art Museum.',
		'description_be': 'Кліравая ведамасць царквы 172-га пяхотнага Лідскага палка за 1906 год. Зборы Лідскага гісторыка-мастацкага музея.',
		'description_ru': 'Клировая ведомость церкви 172-го пехотного Лидского полка за 1906 год. Из собрания Лидского историко-художественного музея.',
		'categories': ('Documents of the Russian Empire', 'Imperial Russian Army', 'Lida'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '078_dakument-klirovaja-vedomost-cerkvi-172-go-pehotnogo-lidskogo_9b7b9f35-ddf8-4b3e-ad84-cbd5232a0735',
		'filename': 'Clerical register cover of the 172nd Lida Infantry Regiment church (1908) - Lida Museum.jpg',
		'author_wikitext': '172nd Lida Infantry Regiment',
		'date_wikitext': '1908',
		'description_en': 'Official clerical register (Klirovaya vedomost) cover of the regimental church of the 172nd Lida Infantry Regiment of the Imperial Russian Army for 1908. Collection of the Lida Historical and Art Museum.',
		'description_be': 'Кліравая ведамасць царквы 172-га пяхотнага Лідскага палка за 1908 год. Зборы Лідскага гісторыка-мастацкага музея.',
		'description_ru': 'Клировая ведомость церкви 172-го пехотного Лидского полка за 1908 год. Из собрания Лидского историко-художественного музея.',
		'categories': ('Documents of the Russian Empire', 'Imperial Russian Army', 'Lida'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '077_dakument-klirovaja-vedomost-cerkvi-172-go-pehotnogo-lidskogo_f2255c53-8368-4717-8ce7-59b2d3068e3b',
		'filename': 'Clerical register title page of the 172nd Lida Infantry Regiment church (1910) - Lida Museum.jpg',
		'author_wikitext': '172nd Lida Infantry Regiment',
		'date_wikitext': '1910',
		'description_en': 'High-resolution title page of the official clerical register (Klirovaya vedomost) of the regimental church of the 172nd Lida Infantry Regiment for 1910. Collection of the Lida Historical and Art Museum.',
		'description_be': 'Тытульны аркуш кліравой ведамасці царквы 172-га пяхотнага Лідскага палка за 1910 год. Зборы Лідскага гісторыка-мастацкага музея.',
		'description_ru': 'Титульный лист клировой ведомости церкви 172-го пехотного Лидского полка за 1910 год. Из собрания Лидского историко-художественного музея.',
		'categories': ('Documents of the Russian Empire', 'Imperial Russian Army', 'Lida'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '076_dakument-klirovaja-vedomost-cerkvi-172-go-pehotnogo-lidskogo_ba65b00d-b4d0-4b16-ba56-e033e4ebd5ed',
		'filename': 'Clerical register title page of the 172nd Lida Infantry Regiment church (1913) - Lida Museum.jpg',
		'author_wikitext': '172nd Lida Infantry Regiment',
		'date_wikitext': '1913',
		'description_en': 'High-resolution title page of the official clerical register (Klirovaya vedomost) of the regimental church of the 172nd Lida Infantry Regiment for 1913. Collection of the Lida Historical and Art Museum.',
		'description_be': 'Тытульны аркуш кліравой ведамасці царквы 172-га пяхотнага Лідскага палка за 1913 год. Зборы Лідскага гісторыка-мастацкага музея.',
		'description_ru': 'Титульный лист клировой ведомости церкви 172-го пехотного Лидского полка за 1913 год. Из собрания Лидского историко-художественного музея.',
		'categories': ('Documents of the Russian Empire', 'Imperial Russian Army', 'Lida'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '049_svidetelstvo-ob-okonchanii-liubanskoi-tcerkovno-prikhodskoi-_45002d1b-5249-4083-9517-7038d2671915',
		'filename': 'Graduation certificate of Lyuban Parish School, Bobruisk Uyezd (25 September 1909) - Lyuban Museum.jpg',
		'author_wikitext': 'Minsk Diocesan School Council',
		'date_wikitext': '1909-09-25',
		'description_en': 'Official Imperial Russian graduation certificate issued by the Lyuban church-parish school, Bobruisk Uyezd, Minsk Governorate (25 September 1909). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Пасведчанне аб заканчэнні Любанскай царкоўна-прыходскай школы Бабруйскага павета (25 верасня 1909). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Свидетельство об окончании Любанской церковно-приходской школы Бобруйского уезда (25 сентября 1909). Из собрания Любанского музея народной славы.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus', 'Liubań'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '047_svidetelstvo-ob-okonchanii-liubanskogo-2-kh-klassnogo-s-reme_4edbadb8-7c35-461e-83db-1801ea467732',
		'filename': 'Graduation certificate of Lyuban two-class craft school (1912) - Lyuban Museum.jpg',
		'author_wikitext': 'Ministry of National Education of the Russian Empire',
		'date_wikitext': '1912',
		'description_en': 'Official Imperial Russian graduation certificate issued by the Lyuban two-class school with craft department (1912). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Пасведчанне аб заканчэнні Любанскага двухкласнага вучылішча з рамесным аддзяленнем (1912). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Свидетельство об окончании Любанского двухклассного с ремесленным отделением училища (1912). Из собрания Любанского музея народной славы.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus', 'Liubań'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '051_pasvedchanne-asobi-udostoverenie_86ad602b-2175-4f4b-bed0-e9d9fad08c24',
		'filename': 'Official student certificate of Ozarichi Agricultural School, Bobruisk Uyezd (6 November 1914) - Lyuban Museum.jpg',
		'author_wikitext': 'Ozarichi People\'s Agricultural School',
		'date_wikitext': '1914-11-06',
		'description_en': 'Official certificate with round school seal issued by the Ozarichi People\'s Agricultural School, Bobruisk Uyezd, Minsk Governorate (6 November 1914). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Афіцыйнае пасведчанне Азарыцкай народнай сельскагаспадарчай школы Бабруйскага павета (6 лістапада 1914). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Официальное удостоверение Озаричской народной сельскохозяйственной школы Бобруйского уезда (6 ноября 1914). Из собрания Любанского музея народной славы.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus', 'Liubań'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '054_udostoverenie-1-1_ad263178-bc7a-429a-91c9-68ec99fc67ca',
		'filename': 'Official leave certificate of Ozarichi People\'s Agricultural School (1914) - Lyuban Museum.jpg',
		'author_wikitext': 'Ozarichi People\'s Agricultural School',
		'date_wikitext': '1914',
		'description_en': 'Official stamped certificate issued by the Ozarichi People\'s Agricultural School to student Andrei Lahun granting leave to Minsk Governorate (1914). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Афіцыйнае пасведчанне Азарыцкай народнай сельскагаспадарчай школы (1914). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Официальное удостоверение Озаричской народной сельскохозяйственной школы (1914). Из собрания Любанского музея народной славы.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus', 'Liubań'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '050_dakument-asabsti-udostoverenie-5-1_48650f31-6191-4123-9e05-4ff4eb65d055',
		'filename': 'Official administrative certificate and travel record (18 November 1921) - Lyuban Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1921-11-18',
		'description_en': 'Official administrative certificate dated 18 November 1921 from the Lyuban area. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Афіцыйнае пасведчанне ад 18 лістапада 1921 года. Зборы Любанскага музея народнай славы.',
		'description_ru': 'Официальное удостоверение от 18 ноября 1921 года. Из собрания Любанского музея народной славы.',
		'categories': ('Documents of the Byelorussian Soviet Socialist Republic', 'Documents of Belarus', 'Liubań'),
		'exempt_tag': 'PD-BY-exempt',
	},
	{
		'fname': '053_dokument-kwit-za-wywozke-drzewa_624550b6-858e-ee11-9465-005056010ebe',
		'filename': 'Official forestry receipt Kwit za wywozke drzewa No. 3300 (20 February 1908) - Nesvizh Museum-Reserve.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1908-02-20',
		'description_en': 'Printed Polish-language forestry hauling voucher "Kwit za wywozkę drzewa № 3300" dated 20 February 1908 from the Nesvizh estate archive. Collection of the National Historical and Cultural Museum-Reserve "Nesvizh".',
		'description_be': 'Квітанцыя «Kwit za wywozke drzewa № 3300» (20 лютага 1908). Зборы Нацыянальнага гісторыка-культурнага музея-запаведніка «Нясвіж».',
		'description_ru': 'Квитанция «Kwit za wywozke drzewa № 3300» (20 февраля 1908). Из собрания Национального историко-культурного музея-заповедника «Несвиж».',
		'categories': ('Documents of the Russian Empire', 'Niasviž'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '055_kvitantciia-t-96592_4fe14b19-d47b-478e-a4b0-1eac12901e95',
		'filename': 'Peasants Land Bank Minsk Branch official receipt No. T.96592 (21 June 1911) - Lyuban Museum.jpg',
		'author_wikitext': 'Peasants\' Land Bank (Russian Empire)',
		'date_wikitext': '1911-06-21',
		'description_en': 'Official receipt No. T.96592 issued by the Minsk Branch of the Imperial Peasants\' Land Bank (21 June 1911). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Афіцыйная квітанцыя № Т.96592 Мінскага аддзялення Сялянскага пазямельнага банка (21 чэрвеня 1911). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Официальная квитанция № Т.96592 Минского отделения Крестьянского поземельного банка (21 июня 1911). Из собрания Любанского музея народной славы.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus', 'Liubań'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '072_dakument-bankask-raschet-po-ssud_da5cb8b1-f250-4e13-8e0c-5c1bb0e7a72f',
		'filename': 'Peasants Land Bank official loan settlement sheet Raschet po ssude (10 September 1914) - Lyuban Museum.jpg',
		'author_wikitext': 'Peasants\' Land Bank (Russian Empire)',
		'date_wikitext': '1914-09-10',
		'description_en': 'Official loan settlement statement ("Расчетъ по ссудѣ") issued by the Imperial Peasants\' Land Bank (10 September 1914). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Афіцыйны разлік па пазыцы Сялянскага пазямельнага банка (10 верасня 1914). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Официальный расчёт по ссуде Крестьянского поземельного банка (10 сентября 1914). Из собрания Любанского музея народной славы.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus', 'Liubań'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '058_akt-o-sostavleni-opisi-i-ocnki-dvizhimago-i-nedvizhimago-imu_10372382-6129-49c2-8373-cf76d6e3f1e5',
		'filename': 'Official Imperial Russian act of property inventory and appraisal (1915) - Nesvizh Museum-Reserve.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1915',
		'description_en': 'Official 1915 Imperial Russian act on compiling an inventory and appraisal of movable and immovable property. Collection of the National Historical and Cultural Museum-Reserve "Nesvizh".',
		'description_be': 'Афіцыйны акт аб складанні вопісу і ацэнкі рухомай і нерухомай маёмасці (1915). Зборы Нацыянальнага гісторыка-культурнага музея-запаведніка «Нясвіж».',
		'description_ru': 'Официальный акт о составлении описи и оценки движимого и недвижимого имущества (1915). Из собрания Национального историко-культурного музея-заповедника «Несвиж».',
		'categories': ('Documents of the Russian Empire', 'Niasviž'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '060_doverennost_8a8fb7bf-b72f-41dc-8723-18e926073fc1',
		'filename': 'Official notarized power of attorney certified by notary Yafim Ilyashevich (1913) - Kapyl Museum.jpg',
		'author_wikitext': 'Imperial Russian Notary Yafim Ilyashevich',
		'date_wikitext': '1913',
		'description_en': 'Official Imperial Russian notarized power of attorney drawn up in 1913 before notary Yafim Ilyashevich. Collection of the Kapyl District Local Lore Museum.',
		'description_be': 'Афіцыйная натарыяльная даверанасць, завераная натарыусам Яфімам Ільяшэвічам (1913). Зборы Капыльскага раённага краязнаўчага музея.',
		'description_ru': 'Официальная нотариальная доверенность, заверенная нотариусом Ефимом Ильяшевичем (1913). Из собрания Копыльского районного краеведческого музея.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus', 'Kapyĺ'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '081_doverennost-2_acc9ef71-29df-457b-ae03-70f5ba15f843',
		'filename': 'Official notarized power of attorney with Minsk District notary stamp (1913) - Kapyl Museum.jpg',
		'author_wikitext': 'Imperial Russian Notary Yafim Ilyashevich',
		'date_wikitext': '1913',
		'description_en': 'Official Imperial Russian notarized power of attorney with notary stamp, certified by notary Yafim Ilyashevich (1913). Collection of the Kapyl District Local Lore Museum.',
		'description_be': 'Афіцыйная натарыяльная даверанасць з пячаткай (1913). Зборы Капыльскага раённага краязнаўчага музея.',
		'description_ru': 'Официальная нотариальная доверенность с печатью (1913). Из собрания Копыльского районного краеведческого музея.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus', 'Kapyĺ'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '071_doverennost-1_e696d7f6-b4f8-4fcf-a525-9101fa97bb1f',
		'filename': 'Official Minsk Governorate power of attorney (25 July 1914) - Lyuban Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1914-07-25',
		'description_en': 'Official Minsk Governorate power of attorney issued on 25 July 1914. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Афіцыйная даверанасць па Мінскай губерні (25 ліпеня 1914). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Официальная доверенность по Минской губернии (25 июля 1914). Из собрания Любанского музея народной славы.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus', 'Liubań'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '067_dogovor-kopiia-zaverennaia-notariusom-na-arendu-zemelnogo-uc_b4442cd3-5d53-ed11-a336-0cc47af88a7d',
		'filename': 'Notarized copy of land lease agreement near Baranovichi, Novomyshskaya Volost (15 April 1907) - Baranavichy Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1907-04-15',
		'description_en': 'Official notarized copy of a land lease contract for the Luh tract near Baranovichi, Novomyshskaya Volost (15 April 1907). Collection of the Baranavichy Local Lore Museum.',
		'description_be': 'Завераная натарыусам копія дагавора арэнды зямельнага ўчастка ва ўрочышчы Луг каля Баранавічаў (15 красавіка 1907). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Заверенная нотариусом копия договора аренды земельного участка урочища Луг близ Барановичей (15 апреля 1907). Из собрания Барановичского краеведческого музея.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus', 'Baranavičy'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '074_dogovor-arendy_c901468a-aad6-4fd2-888c-f714b35b589d',
		'filename': 'Official stamped land lease contract Uslovie (16 April 1911) - Lyuban Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1911-04-16',
		'description_en': 'Official stamped land lease contract ("Условіе") bearing Imperial Russian revenue stamp (16 April 1911). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Афіцыйны дагавор арэнды з гербавай маркай (16 красавіка 1911). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Официальный договор аренды с гербовой маркой (16 апреля 1911). Из собрания Любанского музея народной славы.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus', 'Liubań'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '062_kopiia-akta-135-o-rozhdenii-iz-knigi-zapisei-aktov-grazhdans_d698c714-4351-ed11-a336-0cc47af88a7d',
		'filename': 'Official civil registry birth act copy No. 135 issued by magistrate (22 June 1909) - Baranavichy Museum.jpg',
		'author_wikitext': 'Justice of the Peace (Russian Empire)',
		'date_wikitext': '1909-06-22',
		'description_en': 'High-resolution official copy of birth act No. 135 from the civil-status register of Kozienice Roman Catholic Parish, certified by a magistrate on 22 June 1909. Collection of the Baranavichy Local Lore Museum.',
		'description_be': 'Афіцыйная копія акта аб нараджэнні № 135, выдадзеная міравым суддзёй (22 чэрвеня 1909). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Официальная копия акта о рождении № 135, выданная мировым судьёй (22 июня 1909). Из собрания Барановичского краеведческого музея.',
		'categories': ('Vital records of Belarus', 'Documents of the Russian Empire', 'Baranavičy'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '073_vypiska-iz-metricheskoi-knigi-1_baff2e1d-3886-4e57-8dcf-e52edf32d1d1',
		'filename': 'Official extract from Lyuban Transfiguration Church birth metric book (14 January 1910) - Lyuban Museum.jpg',
		'author_wikitext': 'Lyuban Transfiguration Church',
		'date_wikitext': '1910-01-14',
		'description_en': 'Official stamped birth extract from the metric book of Lyuban Church of the Transfiguration (14 January 1910). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Афіцыйная выпіска з метрычнай кнігі Любанскай Спаса-Праабражэнскай царквы (14 студзеня 1910). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Официальная выписка из метрической книги Любанской Спасо-Преображенской церкви (14 января 1910). Из собрания Любанского музея народной славы.',
		'categories': ('Vital records of Belarus', 'Documents of the Russian Empire', 'Liubań'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '087_pasvedchanne-metricheskoe-svidetelstvo_1e90ffe3-d5a8-4543-a66b-8ded240e8e31',
		'filename': 'Official Minsk Consistory birth metric certificate issued by archpriest Ivan Kazanski (30 January 1914) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Minsk Orthodox Spiritual Consistory',
		'date_wikitext': '1914-01-30',
		'description_en': 'Official birth metric certificate issued by the Minsk Spiritual Consistory (30 January 1914). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Афіцыйнае метрычнае пасведчанне Мінскай духоўнай кансісторыі (30 студзеня 1914). Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Официальное метрическое свидетельство Минской духовной консистории (30 января 1914). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Vital records of Belarus', 'Documents of the Russian Empire'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '089_pasvedchanne-metricheskoe-svidetelstvo-2_468470eb-e541-47e1-ac84-7cb24294482d',
		'filename': 'Official Minsk Consistory birth metric certificate copy B (30 January 1914) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': 'Minsk Orthodox Spiritual Consistory',
		'date_wikitext': '1914-01-30',
		'description_en': 'Official birth metric certificate issued by the Minsk Spiritual Consistory (30 January 1914, second specimen). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Афіцыйнае метрычнае пасведчанне Мінскай духоўнай кансісторыі (30 студзеня 1914). Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Официальное метрическое свидетельство Минской духовной консистории (30 января 1914). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Vital records of Belarus', 'Documents of the Russian Empire'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '094_pasvedchanne-ab-naradzhenn_c67ef0d2-1683-4775-804c-fb9eec2f7197',
		'filename': 'Official birth metric book extract from Frolov Parish (13 October 1915) - Hudzievichy Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1915-10-13',
		'description_en': 'Official birth metric book extract issued on 13 October 1915. Collection of the Hudzievichy State Literary and Local Lore Museum.',
		'description_be': 'Афіцыйная выпіска з метрычнай кнігі аб нараджэнні (13 кастрычніка 1915). Зборы Гудзевіцкага дзяржаўнага літаратурна-краязнаўчага музея.',
		'description_ru': 'Официальная выписка из метрической книги о рождении (13 октября 1915). Из собрания Гудевичского государственного литературно-краеведческого музея.',
		'categories': ('Vital records of Belarus', 'Documents of the Russian Empire'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '088_vipska-vipis-iz-metricheskoji-knigi-2_b556d63c-c7ae-412f-b290-80da5b6ebd72',
		'filename': 'Official death metric book extract with Imperial revenue stamp (29 January 1917) - Maksim Bahdanovich Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1917-01-29',
		'description_en': 'Official death metric book extract bearing an Imperial Russian revenue stamp (29 January 1917). Collection of the Maksim Bahdanovich Literary Museum.',
		'description_be': 'Афіцыйная выпіска з метрычнай кнігі аб памерлых з гербавай маркай (29 студзеня 1917). Зборы Літаратурнага музея Максіма Багдановіча.',
		'description_ru': 'Официальная выписка из метрической книги об умерших с гербовой маркой (29 января 1917). Из собрания Литературного музея Максима Богдановича.',
		'categories': ('Vital records of Belarus', 'Documents of the Russian Empire'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '070_vypiska-vypis-iz-metricheskoi-knigi-chast-pervaia-o-rodivshi_d221eb02-c432-4701-9621-b995c37ed550',
		'filename': 'Official birth metric book extract for 1902 issued in July 1918 (30 July 1918) - Pukhavichy Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1918-07-30',
		'description_en': 'Official birth extract from Part I of a 1902 church metric book, issued on 30 July 1918. Collection of the Pukhavichy District Local Lore Museum.',
		'description_be': 'Афіцыйная выпіска з метрычнай кнігі аб народжаных за 1902 год (выдадзена 30 ліпеня 1918). Зборы Пухавіцкага раённага краязнаўчага музея.',
		'description_ru': 'Официальная выписка из метрической книги о родившихся за 1902 год (выдана 30 июля 1918). Из собрания Пуховичского районного краеведческого музея.',
		'categories': ('Vital records of Belarus', 'Documents of Belarus'),
		'exempt_tag': 'PD-BY-exempt',
	},
	{
		'fname': '064_vedamastc-pamiatnaia-vedomost_05b3f100-b089-f111-947e-005056010ebe',
		'filename': 'Official Imperial Russian ledger sheet Pamyatnaya vedomost (3 July 1913) - Minsk Regional Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1913-07-03',
		'description_en': 'High-resolution official Imperial Russian memorandum ledger ("Памятная ведомость") dated 3 July 1913. Collection of the Minsk Regional Local Lore Museum.',
		'description_be': 'Афіцыйная «Памятная ведамасць» (3 ліпеня 1913). Зборы Мінскага абласнога краязнаўчага музея.',
		'description_ru': 'Официальная «Памятная ведомость» (3 июля 1913). Из собрания Минского областного краеведческого музея.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '095_knzhka-ashchadnaja_d70cac60-6d75-4db9-820b-39f7aceb74ab',
		'filename': 'Imperial State Savings Bank passbook issued in Slutsk, Minsk Governorate (1914) - Kapyl Museum.jpg',
		'author_wikitext': 'State Savings Bank of the Russian Empire',
		'date_wikitext': '1914',
		'description_en': 'Official passbook cover of the Imperial Russian State Savings Bank issued at Slutsk, Minsk Governorate (1914). Collection of the Kapyl District Local Lore Museum.',
		'description_be': 'Ашчадная кніжка Дзяржаўнай ашчаднай касы ў Слуцку Мінскай губерні (1914). Зборы Капыльскага раённага краязнаўчага музея.',
		'description_ru': 'Сберегательная книжка Государственной сберегательной кассы в Слуцке Минской губернии (1914). Из собрания Копыльского районного краеведческого музея.',
		'categories': ('Documents of the Russian Empire', 'Passbooks', 'Sluck'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '080_knizhka-denezhnogo-scheta-vkladchika_660f7890-0101-4e7c-abcc-6871184e0f7b',
		'filename': 'Imperial State Savings Bank securities passbook issued in Uzda (1916) - Kapyl Museum.jpg',
		'author_wikitext': 'State Savings Bank of the Russian Empire',
		'date_wikitext': '1916',
		'description_en': 'Official securities settlement passbook of the Imperial Russian State Savings Bank at Uzda (1916). Collection of the Kapyl District Local Lore Museum.',
		'description_be': 'Разліковая кніжка па працэнтных паперах Дзяржаўнай ашчаднай касы пры Уздзе (1916). Зборы Капыльскага раённага краязнаўчага музея.',
		'description_ru': 'Расчётная книжка по процентным бумагам Государственной сберегательной кассы при Узде (1916). Из собрания Копыльского районного краеведческого музея.',
		'categories': ('Documents of the Russian Empire', 'Passbooks', 'Uzda'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '082_akt-opisi-imushchestva_292952ea-879a-417a-8fef-c7882529ea9c',
		'filename': 'Official estate appraisal Act No. 415 of Adam Zhdanovich property (11 September 1915) - Kapyl Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1915-09-11',
		'description_en': 'Official stamped estate appraisal Act No. 415 dated 11 September 1915 assessing the property of nobleman Adam Zhdanovich at 5,185 rubles 50 kopeks. Collection of the Kapyl District Local Lore Museum.',
		'description_be': 'Афіцыйны акт № 415 вопісу і ацэнкі маёмасці двараніна Адама Ждановіча (11 верасня 1915). Зборы Капыльскага раённага краязнаўчага музея.',
		'description_ru': 'Официальный акт № 415 описи и оценки имущества дворянина Адама Ждановича (11 сентября 1915). Из собрания Копыльского районного краеведческого музея.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus', 'Kapyĺ'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '084_opis-imushchestva-dvorianina-adama-zhdanovicha_8e06bc64-c8aa-4b89-9059-14261656d0ea',
		'filename': 'Official stamped property inventory table of nobleman Adam Zhdanovich (1915) - Kapyl Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'date_wikitext': '1915',
		'description_en': 'Official stamped property inventory schedule of nobleman Adam Zhdanovich (1915). Collection of the Kapyl District Local Lore Museum.',
		'description_be': 'Афіцыйны вопіс маёмасці двараніна Адама Ждановіча з пячаткай (1915). Зборы Капыльскага раённага краязнаўчага музея.',
		'description_ru': 'Официальная опись имущества дворянина Адама Ждановича с печатью (1915). Из собрания Копыльского районного краеведческого музея.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus', 'Kapyĺ'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '075_bilet-politzakliuchennogo_1f2809c5-f999-4b63-9d72-641812a581a3',
		'filename': 'Yaroslavl katorga prison pass No. 1116 issued to political prisoner I. S. Hadytski-Tsvirka (13 February 1916) - Lyuban Museum.jpg',
		'author_wikitext': 'Yaroslavl Katorga Prison Administration',
		'date_wikitext': '1916-02-13',
		'description_en': 'Official Imperial Russian prison pass No. 1116 issued to political prisoner I. S. Hadytski-Tsvirka at Yaroslavl Katorga Prison (13 February 1916). Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Афіцыйны білет № 1116 палітзняволенага Яраслаўскай катаржнай турмы І. С. Гадыцкага-Цвірка (13 лютага 1916). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Официальный билет № 1116 политзаключённого Ярославской каторжной тюрьмы И. С. Годыцкого-Цвирко (13 февраля 1916). Из собрания Любанского музея народной славы.',
		'categories': ('Documents of the Russian Empire', 'Documents of Belarus', 'Liubań'),
		'exempt_tag': 'PD-RU-exempt',
	},
	{
		'fname': '057_vypiska-iz-akta-kupli-prodazhi-zemli-sostavlennym-karolem-ru_7dd4038c-5049-ed11-a335-0cc47af88a7b',
		'filename': 'Official notarial extract No. 2769 of land sale deed by notary Karol Russocki in Baranavichy (27 June 1927) - Baranavichy Museum.jpg',
		'author_wikitext': 'Notary Karol Russocki (Baranavichy)',
		'date_wikitext': '1927-06-27',
		'description_en': 'Official Polish-language notarial extract No. 2769 of a land sale deed executed by notary Karol Russocki in Baranavichy (27 June 1927, Second Polish Republic). Collection of the Baranavichy Local Lore Museum.',
		'description_be': 'Афіцыйная натарыяльная выпіска № 2769 з акта куплі-продажу зямлі ў Баранавічах (27 чэрвеня 1927). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Официальная нотариальная выписка № 2769 из акта купли-продажи земли в Барановичах (27 июня 1927). Из собрания Барановичского краеведческого музея.',
		'categories': ('Documents of the Second Polish Republic', 'Documents of Belarus', 'Baranavičy'),
		'exempt_tag': 'PD-Polishsymbol',
	},
	{
		'fname': '061_akt-kupli-prodazhi-4442-ot-1929-g-pervaia-kopiia-sostavlenna_4a4a58e6-6053-ed11-a336-0cc47af88a7d',
		'filename': 'First notarial copy cover No. 4442 by notary Karol Russocki in Baranavichy (1929) - Baranavichy Museum.jpg',
		'author_wikitext': 'Notary Karol Russocki (Baranavichy)',
		'date_wikitext': '1929',
		'description_en': 'Title cover with official round seal of notary Karol Russocki in Baranavichy for First Copy of Sale Act No. 4442 (1929, Second Polish Republic). Collection of the Baranavichy Local Lore Museum.',
		'description_be': 'Тытульны аркуш з афіцыйнай пячаткай баранавіцкага натарыуса Караля Русоцкага (акт № 4442, 1929). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Титульный лист с официальной печатью барановичского нотариуса Кароля Руссоцкого (акт № 4442, 1929). Из собрания Барановичского краеведческого музея.',
		'categories': ('Documents of the Second Polish Republic', 'Documents of Belarus', 'Baranavičy'),
		'exempt_tag': 'PD-Polishsymbol',
	},
	{
		'fname': '065_pervaia-kopiia-vypiska-iz-akta-kupli-prodazhi-a-kurus-ia-kar_250dbc5f-114a-ed11-a335-0cc47af88a7b',
		'filename': 'High-resolution notarial extract of real estate sale deed in Baranavichy (23 December 1929) - Baranavichy Museum.jpg',
		'author_wikitext': 'Notary Karol Russocki (Baranavichy)',
		'date_wikitext': '1929-12-23',
		'description_en': 'High-resolution official notarial first extract of a real estate sale deed in Baranavichy certified by notary Karol Russocki (23 December 1929, Second Polish Republic). Collection of the Baranavichy Local Lore Museum.',
		'description_be': 'Афіцыйная натарыяльная выпіска з акта куплі-продажу нерухомасці ў Баранавічах (23 снежня 1929). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Официальная нотариальная выписка из акта купли-продажи недвижимости в Барановичах (23 декабря 1929). Из собрания Барановичского краеведческого музея.',
		'categories': ('Documents of the Second Polish Republic', 'Documents of Belarus', 'Baranavičy'),
		'exempt_tag': 'PD-Polishsymbol',
	},
	{
		'fname': '066_doverennost-na-osnovanii-kotoroi-grazhdanin-n-l-iankovskii-z_3a0afa12-134a-ed11-a335-0cc47af88a7b',
		'filename': 'Cross-border BSSR notarized power of attorney in Belarusian from Minsk to Baranavichy, Poland (15 May 1929) - Baranavichy Museum.jpg',
		'author_wikitext': 'Minsk State Notary Office (BSSR)',
		'date_wikitext': '1929-05-15',
		'description_en': 'High-resolution official cross-border BSSR notarized power of attorney ("Другі асобнік / Даверанасць") with Belarusian-language notarial stamps and revenue stamps, authorizing a resident of Baranavichy (Second Polish Republic) to manage property on behalf of a resident of Minsk (BSSR), dated 15 May 1929. Collection of the Baranavichy Local Lore Museum.',
		'description_be': 'Афіцыйная натарыяльная даверанасць БССР на беларускай мове («Другі асобнік»), выдадзеная ў Мінску для прадстаўніцтва ў Баранавічах (15 мая 1929). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Официальная нотариальная доверенность БССР на белорусском языке («Другі асобнік»), выданная в Минске для представительства в Барановичах (15 мая 1929). Из собрания Барановичского краеведческого музея.',
		'categories': ('Documents of the Byelorussian Soviet Socialist Republic', 'Documents of Belarus', 'Baranavičy'),
		'exempt_tag': 'PD-BY-exempt',
	},
	{
		'fname': '063_akt-podtverzhdaiushchii-pravo-sobstvennosti-ia-karaima-na-ne_6892b40f-214a-ed11-a335-0cc47af88a7b',
		'filename': 'High-resolution official property title confirmation act in Baranavichy (1930) - Baranavichy Museum.jpg',
		'author_wikitext': 'Notarial Office (Baranavichy)',
		'date_wikitext': '1930',
		'description_en': 'High-resolution official Polish-language notarial copy (Odpis) confirming property ownership in Baranavichy (1930, Second Polish Republic). Collection of the Baranavichy Local Lore Museum.',
		'description_be': 'Афіцыйная копія натарыяльнага акта пацвярджэння права ўласнасці на нерухомасць у Баранавічах (1930). Зборы Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Официальная копия нотариального акта подтверждения права собственности на недвижимость в Барановичах (1930). Из собрания Барановичского краеведческого музея.',
		'categories': ('Documents of the Second Polish Republic', 'Documents of Belarus', 'Baranavičy'),
		'exempt_tag': 'PD-Polishsymbol',
	},

	# --- 4. Official 1937-1955 USSR Banknotes & State Loan Bonds (10) ---
	{
		'fname': '113_bilet-gosudarstvennogo-banka-sssr-odin-chervonetc-1_44aa80f0-e713-41bc-8728-2f319d5fc707',
		'filename': 'USSR State Bank 1 Chervonets banknote obverse (1937) - Lyuban Museum.jpg',
		'author_wikitext': 'State Bank of the USSR (Gosbank)',
		'date_wikitext': '1937',
		'description_en': 'Official 1937 USSR State Bank 1 Chervonets banknote obverse with portrait of Vladimir Lenin. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Білет Дзяржаўнага банка СССР «Адзін чырвонец» (1937). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Билет Государственного банка СССР «Один червонец» (1937). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of the Soviet Union, 1937',),
		'exempt_tag': 'PD-RU-exempt',
		'exempt_type': 'banknotes',
		'post_cutoff': True,
	},
	{
		'fname': '120_znak-denezhnyi-bilet-gosudarstvennogo-banka-soiuza-ssr-3-tri_729b1f36-a555-4192-a355-acb0179da2cd',
		'filename': 'USSR State Bank 3 Chervontsa banknote obverse (1937) - Klichau Museum.jpg',
		'author_wikitext': 'State Bank of the USSR (Gosbank)',
		'date_wikitext': '1937',
		'description_en': 'Official 1937 USSR State Bank 3 Chervontsa banknote obverse with portrait of Vladimir Lenin. Collection of the Klichau Local Lore Museum.',
		'description_be': 'Білет Дзяржаўнага банка СССР «Тры чырвонцы» (1937). Зборы Клічаўскага краязнаўчага музея.',
		'description_ru': 'Билет Государственного банка СССР «Три червонца» (1937). Из собрания Кличевского краеведческого музея.',
		'categories': ('Banknotes of the Soviet Union, 1937',),
		'exempt_tag': 'PD-RU-exempt',
		'exempt_type': 'banknotes',
		'post_cutoff': True,
	},
	{
		'fname': '096_blet-dzjarzhanaga-banka-sssr-pjat-chervoncev-2_3427619c-2e0f-4027-9f5d-043bd034e64f',
		'filename': 'USSR State Bank 5 Chervontsev banknote obverse (1937) - Lyuban Museum.jpg',
		'author_wikitext': 'State Bank of the USSR (Gosbank)',
		'date_wikitext': '1937',
		'description_en': 'Official 1937 USSR State Bank 5 Chervontsev banknote obverse with portrait of Vladimir Lenin. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Білет Дзяржаўнага банка СССР «Пяць чырвонцаў» (1937). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Билет Государственного банка СССР «Пять червонцев» (1937). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of the Soviet Union, 1937',),
		'exempt_tag': 'PD-RU-exempt',
		'exempt_type': 'banknotes',
		'post_cutoff': True,
	},
	{
		'fname': '100_bilet-gosudarstvennogo-banka-sssr-desiat-chervontcev-1_da769bda-9e73-4239-b9d3-1fddc92bcfca',
		'filename': 'USSR State Bank 10 Chervontsev banknote obverse (1937) - Lyuban Museum.jpg',
		'author_wikitext': 'State Bank of the USSR (Gosbank)',
		'date_wikitext': '1937',
		'description_en': 'Official 1937 USSR State Bank 10 Chervontsev banknote obverse with portrait of Vladimir Lenin. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Білет Дзяржаўнага банка СССР «Дзесяць чырвонцаў» (1937). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Билет Государственного банка СССР «Десять червонцев» (1937). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of the Soviet Union, 1937',),
		'exempt_tag': 'PD-RU-exempt',
		'exempt_type': 'banknotes',
		'post_cutoff': True,
	},
	{
		'fname': '098_blet-dzjarzhani-kaznachejisk-odin-rubl-2_53832f64-fe6a-4524-a60d-c18a0f015b52',
		'filename': 'USSR State Treasury 1 Ruble banknote obverse (1938) - Lyuban Museum.jpg',
		'author_wikitext': 'State Treasury of the USSR',
		'date_wikitext': '1938',
		'description_en': 'Official 1938 USSR State Treasury 1 Ruble banknote obverse depicting a miner with a jackhammer. Collection of the Lyuban Museum of People\'s Glory.',
		'description_be': 'Дзяржаўны казначэйскі білет СССР «Адзін рубель» (1938). Зборы Любанскага музея народнай славы.',
		'description_ru': 'Государственный казначейский билет СССР «Один рубль» (1938). Из собрания Любанского музея народной славы.',
		'categories': ('Banknotes of the Soviet Union, 1938',),
		'exempt_tag': 'PD-RU-exempt',
		'exempt_type': 'banknotes',
		'post_cutoff': True,
	},
	{
		'fname': '105_obligacija-dvesti-rubleji_2af09a18-baf9-42e1-946f-7173f00e541e',
		'filename': 'USSR State Loan for Reconstruction and Development of the National Economy 200 Rubles bond obverse (1946) - Hantsavichy Museum.jpg',
		'author_wikitext': 'Ministry of Finance of the USSR',
		'date_wikitext': '1946',
		'description_en': 'Official 1946 USSR State Loan for the Reconstruction and Development of the National Economy 200 Rubles bond obverse. Collection of the Hantsavichy District Local Lore Museum.',
		'description_be': 'Аблігацыя Дзяржаўнай пазыкі аднаўлення і развіцця народнай гаспадаркі СССР на 200 рублёў (1946). Зборы Ганцавіцкага раённага краязнаўчага музея.',
		'description_ru': 'Облигация Государственного займа восстановления и развития народного хозяйства СССР на сумму 200 рублей (1946). Из собрания Ганцевичского районного краеведческого музея.',
		'categories': ('Bonds of the Soviet Union', '1946 in the Soviet Union'),
		'exempt_tag': 'PD-RU-exempt',
		'post_cutoff': True,
	},
	{
		'fname': '118_znak-denezhnyi-obligatciia-na-summu-50-piatdesiat-rublei_27fca9b8-4741-434c-af58-2f9735adf37f',
		'filename': 'USSR State Loan for Development of the National Economy 50 Rubles bond obverse (1954) - Klichau Museum.jpg',
		'author_wikitext': 'Ministry of Finance of the USSR',
		'date_wikitext': '1954',
		'description_en': 'Official 1954 USSR State Loan for the Development of the National Economy 50 Rubles bond obverse. Collection of the Klichau Local Lore Museum.',
		'description_be': 'Аблігацыя Дзяржаўнай пазыкі развіцця народнай гаспадаркі СССР на 50 рублёў (1954). Зборы Клічаўскага краязнаўчага музея.',
		'description_ru': 'Облигация Государственного займа развития народного хозяйства СССР на сумму 50 рублей (1954). Из собрания Кличевского краеведческого музея.',
		'categories': ('Bonds of the Soviet Union', '1954 in the Soviet Union'),
		'exempt_tag': 'PD-RU-exempt',
		'post_cutoff': True,
	},
	{
		'fname': '119_znak-denezhnyi-obligatciia-na-summu10-rublei_54de4140-1fb1-4af7-a3ea-0b1651f258e3',
		'filename': 'USSR State Loan for Development of the National Economy 10 Rubles bond obverse (1955) - Klichau Museum.jpg',
		'author_wikitext': 'Ministry of Finance of the USSR',
		'date_wikitext': '1955',
		'description_en': 'Official 1955 USSR State Loan for the Development of the National Economy 10 Rubles bond obverse. Collection of the Klichau Local Lore Museum.',
		'description_be': 'Аблігацыя Дзяржаўнай пазыкі развіцця народнай гаспадаркі СССР на 10 рублёў (1955). Зборы Клічаўскага краязнаўчага музея.',
		'description_ru': 'Облигация Государственного займа развития народного хозяйства СССР на сумму 10 рублей (1955). Из собрания Кличевского краеведческого музея.',
		'categories': ('Bonds of the Soviet Union', '1955 in the Soviet Union'),
		'exempt_tag': 'PD-RU-exempt',
		'post_cutoff': True,
	},
	{
		'fname': '104_obligacija-desjat-rubleji_06a851d6-626c-41f8-99d8-d6563b5af1e6',
		'filename': 'USSR State Loan for Development of the National Economy 10 Rubles bond reverse (1955) - Hantsavichy Museum.jpg',
		'author_wikitext': 'Ministry of Finance of the USSR',
		'date_wikitext': '1955',
		'description_en': 'Official 1955 USSR State Loan for the Development of the National Economy 10 Rubles bond reverse showing official loan terms. Collection of the Hantsavichy District Local Lore Museum.',
		'description_be': 'Адваротны бок аблігацыі Дзяржаўнай пазыкі развіцця народнай гаспадаркі СССР на 10 рублёў (1955). Зборы Ганцавіцкага раённага краязнаўчага музея.',
		'description_ru': 'Оборотная сторона облигации Государственного займа развития народного хозяйства СССР на 10 рублей (1955). Из собрания Ганцевичского районного краеведческого музея.',
		'categories': ('Bonds of the Soviet Union', '1955 in the Soviet Union'),
		'exempt_tag': 'PD-RU-exempt',
		'post_cutoff': True,
	},
	{
		'fname': '106_obligacija-pjatdesjat-rubleji_4e594ab3-0a9d-456f-b399-a439f6877501',
		'filename': 'USSR State Loan for Development of the National Economy 50 Rubles bond reverse (1955) - Hantsavichy Museum.jpg',
		'author_wikitext': 'Ministry of Finance of the USSR',
		'date_wikitext': '1955',
		'description_en': 'Official 1955 USSR State Loan for the Development of the National Economy 50 Rubles bond reverse showing official loan terms. Collection of the Hantsavichy District Local Lore Museum.',
		'description_be': 'Адваротны бок аблігацыі Дзяржаўнай пазыкі развіцця народнай гаспадаркі СССР на 50 рублёў (1955). Зборы Ганцавіцкага раённага краязнаўчага музея.',
		'description_ru': 'Оборотная сторона облигации Государственного займа развития народного хозяйства СССР на 50 рублей (1955). Из собрания Ганцевичского районного краеведческого музея.',
		'categories': ('Bonds of the Soviet Union', '1955 in the Soviet Union'),
		'exempt_tag': 'PD-RU-exempt',
		'post_cutoff': True,
	},
]


def main() -> None:
	'''Dry-run verify or upload Batch 40 (61 maps, prints, posters, archival documents, and USSR currency/bonds).'''
	dry_run = '--dry-run' in sys.argv
	os.environ['PYWIKIBOT_DIR'] = str(DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	if not dry_run:
		commons_site.login()

	receipts_path = Path('batch40_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists() and not dry_run:
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_keys = {r.get('fname') or r.get('slug') for r in receipts if r.get('status') in ('uploaded', 'duplicate_sha1')}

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
		raise RuntimeError(f'Invalid categories in Batch 40: {bad_cats}')

	base_dir = Path('downloads/batch40_maps_prints_docs')
	prep_dir = Path('downloads/batch40_prepped')
	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for idx, spec in enumerate(ITEMS, start=1):
		key = spec['fname']
		fname = spec['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate filename in Batch 40: {fname}')
		seen_filenames.add(fname)

		if not dry_run and key in done_keys:
			print(f'[{idx}/{total}] Already done: {key}', flush=True)
			continue

		raw = json.loads((base_dir / f'{key}.json').read_text(encoding='utf-8'))
		rec = parse_exhibit_json(raw)
		local_img = (prep_dir / f'{key}.jpg') if spec.get('prepped') else (base_dir / f'{key}.jpg')
		img_bytes = local_img.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()

		exempt_tag = spec.get('exempt_tag', '')
		decision = evaluate_rights(
			rec,
			visual_2d_verified=True,
			author_death_years=DEATH_YEARS,
			allow_anonymous_override=bool(spec.get('allow_anon', False)),
			is_belarus_official_exempt=bool(exempt_tag),
			official_exempt_tag=exempt_tag or 'PD-BY-exempt',
			official_exempt_type=spec.get('exempt_type', ''),
			allow_post_cutoff_exempt=bool(spec.get('post_cutoff', False)),
			anonymous_published_country=spec.get('anon_country', ''),
			current_year=2026,
		)
		if not decision.eligible:
			raise RuntimeError(f'Legal check failed for {key}: {decision.reason}')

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
			use_artwork_template=bool(spec.get('use_artwork', False)),
		)

		if dry_run:
			tag = decision.license_wikitext.replace('\n', ' + ')
			print(f'[{idx}/{total}] DRY-RUN OK: {fname} | {tag}', flush=True)
			continue

		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{idx}/{total}] SKIP dup SHA-1 {key}: {dups}', flush=True)
			receipts.append({'slug': rec.url_slug, 'fname': key, 'status': 'duplicate_sha1', 'existing': dups, 'sha1': sha1_hex})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			continue

		summary = f'Upload public domain 2D historical museum document/map/currency from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
		result = upload_to_commons(
			local_path=local_img,
			target_filename=fname,
			wikitext=wikitext,
			summary=summary,
		)
		if result['sha1'].lower() != sha1_hex.lower() or result['size'] != len(img_bytes):
			raise RuntimeError(f'Post-upload verification mismatch for {key}: {result}')

		receipts.append({
			'slug': rec.url_slug,
			'fname': key,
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
		print(f'BATCH 40 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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

	print(f'BATCH 40 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)
	if bad or redlinks:
		raise SystemExit(1)


if __name__ == '__main__':
	main()
