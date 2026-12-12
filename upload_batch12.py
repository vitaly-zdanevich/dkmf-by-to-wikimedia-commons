'''Upload curated, visually & legally verified Batch 12 (36 graphic prints, drawings & historic maps).

Covers flat 2D graphic art and cartography (1665-1903) from Belarusian museums:
- 3 master drawings/watercolors from the National Art Museum of the Republic of Belarus
  (Ivan Kramskoi 1882, Ivan Shishkin 1870s, Alexei Stepanov 1888 portrait of Isaac Levitan)
- 1840 tinted lithograph of Great Square in Minsk (NHMB), Napoleon Orda lithograph of Ubiel
  birthplace of Stanisław Moniuszko (State Museum of the History of Belarusian Literature),
  and 1903 pencil drawing of Nesvizh by Franciszek Brozdowicz (Nesvizh Museum-Reserve)
- 3 original 1665-1666 Nicolas Sanson maps of the Grand Duchy of Lithuania (Nesvizh),
  1774 Polish manuscript map of Kundzicze/Nietupa/Plebanowce (Hrodna), 1657 Siege of Brest
  engraving after Erik Dahlbergh (Brest), and 15 19th-century Belarusian village/town/estate
  cadastral plans (Dziatlava, Baranavichy, Hrodna, Babruysk)
- 10 19th-century Napoleonic & military prints (including Battle of Polotsk 6 August 1812,
  1847 Maj. Gen. T. I. Zbiyevsky portrait, Wojciech Kossak, Édouard Detaille) from the
  Vawkavysk P. I. Bagration Military Historical Museum.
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
	# --- A. Master Drawings, Watercolors & Belarusian Historical Views (6) ---
	{
		'slug': 'graficheskiji-list-zemljanki-v-lesu',
		'filename': 'Ivan Kramskoi - Dugouts in the Forest (1882) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Ivan Kramskoi}}',
		'author_death_years': {'Крамской Іван Мікалаевіч': 1887},
		'allow_anonymous_override': False,
		'date_wikitext': '1882',
		'use_artwork': True,
		'institution': '{{Institution:National Art Museum of the Republic of Belarus}}',
		'description_en': 'Gouache, watercolor, and white highlight on paper "Dugouts in the Forest" (1882) by Ivan Kramskoi (1837–1887). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Іван Крамской. «Зямлянкі ў лесе» (1882, папера, гуаш, акварэль, бялілы). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Иван Крамской. «Землянки в лесу» (1882, бумага, гуашь, акварель, белила). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Ivan Kramskoi', 'Drawings by Ivan Nikolaevich Kramskoy', 'Drawings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'graficheskiji-list-chertopoloh',
		'filename': 'Ivan Shishkin - Thistle (1870s graphite drawing) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Ivan Shishkin}}',
		'author_death_years': {'Шишкин И.И. Иван Иванович': 1898},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1870|1879}}',
		'use_artwork': True,
		'institution': '{{Institution:National Art Museum of the Republic of Belarus}}',
		'description_en': 'Graphite pencil botanical drawing "Thistle" (1870–1879) by Ivan Shishkin (1832–1898). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Іван Шышкін. «Чартапалох» (1870–1879, папера, графітны аловак). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Иван Шишкин. «Чертополох» (1870–1879, бумага, графитный карандаш). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Ivan Shishkin', 'Drawings by Ivan Shishkin', 'Drawings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'graficheskiji-list-portret-hudozhnika-ii-levitana',
		'filename': 'Alexei Stepanov - Portrait of the Artist Isaac Levitan (1888) - National Art Museum of Belarus.jpg',
		'author_wikitext': '{{Creator:Alexei Stepanov}}',
		'author_death_years': {'Сцяпанаў Аляксей Сцяпанавіч': 1923},
		'allow_anonymous_override': False,
		'date_wikitext': '1888',
		'use_artwork': True,
		'institution': '{{Institution:National Art Museum of the Republic of Belarus}}',
		'description_en': 'Signed graphite pencil portrait of landscape painter Isaac Levitan (1888, dated 24 July 1888) by Alexei Stepanov (1858–1923). Collection of the National Art Museum of the Republic of Belarus.',
		'description_be': 'Аляксей Сцяпанаў. «Партрэт мастака І. І. Левітана» (1888, папера, графітны аловак). Са збору Нацыянальнага мастацкага музея Рэспублікі Беларусь.',
		'description_ru': 'Алексей Степанов. «Портрет художника И. И. Левитана» (1888, бумага, графитный карандаш). Из собрания Национального художественного музея Республики Беларусь.',
		'categories': ('Alexei Stepanov', 'Isaac Levitan', 'Drawings in the National Arts Museum of the Republic of Belarus'),
	},
	{
		'slug': 'grafchni-arkush-vjalkaja-ploshcha--mnsku',
		'filename': 'Jean-Baptiste Leon Sabatier - Great Square in Minsk (1840 color lithograph) - National Historical Museum of Belarus.jpg',
		'author_wikitext': 'Jean-Baptiste-Léon Sabatier (1827–1887)',
		'author_death_years': {'Леон Ж.Б. Жан Баціст': 1887},
		'allow_anonymous_override': False,
		'date_wikitext': '1840',
		'use_artwork': True,
		'institution': '',
		'description_en': 'Tinted winter lithograph "Great Square in Minsk" (High Market / Svabody Square, 1840, France, 335 × 530 mm) by Jean-Baptiste-Léon Sabatier. Collection of the National Historical Museum of the Republic of Belarus.',
		'description_be': 'Жан-Баціст Леон Сабацье. Каляровая літаграфія «Вялікая плошча ў Мінску» (1840, Францыя, 335 × 530 мм). З фондаў Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'description_ru': 'Жан-Батист Леон Сабатье. Цветная литография «Большая площадь в Минске» (1840, Франция, 335 × 530 мм). Из фондов Национального исторического музея Республики Беларусь.',
		'categories': ('Minsk in the 19th century', 'Svabody Square, Minsk', '1840s prints', '19th-century lithographs', 'National Historical Museum of Belarus'),
	},
	{
		'slug': 'ubel',
		'filename': 'Napoleon Orda - Ubiel Estate, Birthplace of Stanislaw Moniuszko (19th-century lithograph) - Belarusian Literature Museum.jpg',
		'author_wikitext': '{{Creator:Napoleon Orda}}',
		'author_death_years': {'Орда Напалеон': 1883},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1850|1900}}',
		'use_artwork': True,
		'institution': '',
		'description_en': 'Tinted lithograph "Ubiel (Minsk Governorate)" after Napoleon Orda (1807–1883), depicting the Moniuszko family estate where composer Stanisław Moniuszko was born. Collection of the State Museum of the History of Belarusian Literature.',
		'description_be': 'Напалеон Орда. Каляровая літаграфія «Ubiel» (сядзіба роду Манюшкаў у Мінскай губерні, месца нараджэння кампазітара Станіслава Манюшкі). Са збору Дзяржаўнага музея гісторыі беларускай літаратуры.',
		'description_ru': 'Наполеон Орда. Цветная литография «Ubiel» (имение семьи Монюшко в Минской губернии, место рождения композитора Станислава Монюшко). Из собрания Государственного музея истории белорусской литературы.',
		'categories': ('Napoleon Orda', 'Ubiel', 'Stanisław Moniuszko', '19th-century lithographs', 'State Museum of the History of Belarusian Literature'),
	},
	{
		'slug': 'null-1-1-11',
		'filename': 'Franciszek Brozdowicz - Roadside Shrine and Crosses in Nesvizh (1903 pencil drawing) - Nesvizh Museum-Reserve.jpg',
		'author_wikitext': 'Franciszek Brozdowicz (1861–1912)',
		'author_death_years': {'F. Brusdovicz': 1912},
		'allow_anonymous_override': False,
		'date_wikitext': '1903',
		'use_artwork': True,
		'institution': '',
		'description_en': 'Signed pencil drawing of a wooden roadside shrine and crosses near Nesvizh (1903, signed "F. Brusdovicz 1903") from a 10-sheet Nesvizh sketchbook by Polish-Belarusian painter Franciszek Brozdowicz (1861–1912). Collection of the National Historical and Cultural Museum-Reserve "Nesvizh".',
		'description_be': 'Францішак Бруздовіч (1861–1912). Малюнак алоўкам прыдарожнай каплічкі і крыжоў у Нясвіжы (1903, подпіс «F. Brusdovicz 1903») з альбома нясвіжскіх краявідаў. Са збору Нацыянальнага гісторыка-культурнага музея-запаведніка «Нясвіж».',
		'description_ru': 'Франциск Бруздович (1861–1912). Карандашный рисунок придорожной часовни и крестов в Несвиже (1903, подпись «F. Brusdovicz 1903») из альбома несвижских пейзажей. Из собрания Национального историко-культурного музея-заповедника «Несвиж».',
		'categories': ('Niasviž', '1903 in Belarus'),
	},
	# --- B. Historic GDL & Belarusian Maps, Plans & Siege Engraving (20) ---
	{
		'slug': 'graficheskiji-list-osada-berestja-shvedami-v-1657-g',
		'filename': 'Erik Dahlbergh - Siege of Brest by Swedish forces in 1657 (1696-1729 Nuremberg engraving) - Brest Regional Museum.jpg',
		'author_wikitext': '{{Creator:Erik Dahlbergh}}',
		'author_death_years': {'Дальберг Эрык': 1703},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1696|1729}}',
		'use_artwork': True,
		'institution': '',
		'description_en': 'Copperplate engraving depicting the Siege of Brest (Berestye) by Swedish troops in 1657 with an inset plan of the town and Bug/Mukhavets confluence, drawn by Erik Dahlbergh (1625–1703) for Samuel Pufendorf’s "De rebus a Carolo Gustavo Sueciae rege gestis" (Nuremberg, 1696/1729). Collection of the Brest Regional Local Lore Museum.',
		'description_be': 'Эрык Дальберг. Гравюра «Аблога Бярэсця шведамі ў 1657 г.» з планам горада з выдання Самуэля Пуфендорфа (Нюрнберг, 1696/1729). Са збору Брэсцкага абласнога краязнаўчага музея.',
		'description_ru': 'Эрик Дальберг. Гравюра «Осада Берестья шведами в 1657 г.» с планом города из труда Самуэля Пуфендорфа (Нюрнберг, 1696/1729). Из собрания Брестского областного краеведческого музея.',
		'categories': ('Erik Dahlbergh', 'Brest, Belarus', '18th-century engravings'),
	},
	{
		'slug': 'karta-partie-de-lithuanieou-sont-les-palatinats-de--wilna-et-troki-sudivises-en-leurs-chastellenies-et-partie-du-palatinat-de-minsk',
		'filename': 'Nicolas Sanson - Map of Vilnius, Trakai, and Minsk Voivodeships in the Grand Duchy of Lithuania (1665) - Nesvizh Museum-Reserve.jpg',
		'author_wikitext': '{{Creator:Nicolas Sanson}}',
		'author_death_years': {"Д'Абевіль Нікаля Сансон": 1667},
		'allow_anonymous_override': False,
		'date_wikitext': '1665',
		'use_artwork': False,
		'institution': '',
		'description_en': 'Original 17th-century map "Partie de Lithuanie, ou sont les Palatinats de Wilna et Troki, subdivisés en leurs Chastellenies, et Partie du Palatinat de Minsk" (1665, Paris) by royal cartographer Nicolas Sanson d’Abbeville (1600–1667), printed on handmade watermarked laid paper. Collection of the National Historical and Cultural Museum-Reserve "Nesvizh".',
		'description_be': 'Нікаля Сансон д’Абевіль. Карта «Partie de Lithuanie...» (Віленскае, Троцкае і частка Мінскага ваяводстваў ВКЛ, 1665). Са збору Нацыянальнага гісторыка-культурнага музея-запаведніка «Нясвіж».',
		'description_ru': 'Никола Сансон д’Аббевиль. Карта «Partie de Lithuanie...» (Виленское, Трокское и часть Минского воеводств ВКЛ, 1665). Из собрания Национального историко-культурного музея-заповедника «Несвиж».',
		'categories': ('Maps by Nicolas Sanson', 'Old maps of the Grand Duchy of Lithuania', 'Old maps of Belarus', '1660s maps', 'Niasviž'),
	},
	{
		'slug': 'karta-partie-de-lithuanie-ou-sont-en-partie-les-palatinats-de--minsk-et-mseislawet-les-seign-ou-terres-de--rohaczow-rzeczica-zernoelet-parhe-des-duches-de--nowogrodeck-sewierski-et-de-zernihow',
		'filename': 'Nicolas Sanson - Map of Minsk, Mstsislaw, Rahachow, and Rechytsa in the Grand Duchy of Lithuania (1666) - Nesvizh Museum-Reserve.jpg',
		'author_wikitext': '{{Creator:Nicolas Sanson}}',
		'author_death_years': {"Д'Абевіль Нікаля Сансон": 1667},
		'allow_anonymous_override': False,
		'date_wikitext': '1666',
		'use_artwork': False,
		'institution': '',
		'description_en': 'Original 17th-century map "Partie de Lithuanie ou sont en partie les Palatinats de Minsk et Mseislaw et les Seign. ou Terres de Rohaczow, Rzeczica..." (1666, France) by Nicolas Sanson d’Abbeville (1600–1667), printed on handmade watermarked laid paper. Collection of the National Historical and Cultural Museum-Reserve "Nesvizh".',
		'description_be': 'Нікаля Сансон д’Абевіль. Карта «Partie de Lithuanie...» (Мінскае і Мсціслаўскае ваяводствы, Рагачоў і Рэчыца, 1666). Са збору Нацыянальнага гісторыка-культурнага музея-запаведніка «Нясвіж».',
		'description_ru': 'Никола Сансон д’Аббевиль. Карта «Partie de Lithuanie...» (Минское и Мстиславское воеводства, Рогачев и Речица, 1666). Из собрания Национального историко-культурного музея-заповедника «Несвиж».',
		'categories': ('Maps by Nicolas Sanson', 'Old maps of the Grand Duchy of Lithuania', 'Old maps of Belarus', '1660s maps', 'Niasviž'),
	},
	{
		'slug': 'chast-litvi-gde-nahodjatsja-palatinat-polockiji-vitebskiji-mstislavskiji-i-chast-minskogo-chast-knjazhestva-smolenskogo',
		'filename': 'Nicolas Sanson - Map of Polotsk, Vitebsk, Mstsislaw, and Minsk Voivodeships (1665) - Nesvizh Museum-Reserve.jpg',
		'author_wikitext': '{{Creator:Nicolas Sanson}}',
		'author_death_years': {"Д'Абевіль Нікаля Сансон": 1667},
		'allow_anonymous_override': False,
		'date_wikitext': '1665',
		'use_artwork': False,
		'institution': '',
		'description_en': 'Original 17th-century map "Partie de Lithuanie ou sont les Palatinats de Poloczk, Witepsk, Mseislaw, et partie de Minsk, avec le Duché de Smolensko" (1665, France, approx. scale 1:950,000) by Nicolas Sanson d’Abbeville (1600–1667). Collection of the National Historical and Cultural Museum-Reserve "Nesvizh".',
		'description_be': 'Нікаля Сансон д’Абевіль. Карта «Partie de Lithuanie...» (Полацкае, Віцебскае, Мсціслаўскае і частка Мінскага ваяводстваў, 1665). Са збору Нацыянальнага гісторыка-культурнага музея-запаведніка «Нясвіж».',
		'description_ru': 'Никола Сансон д’Аббевиль. Карта «Partie de Lithuanie...» (Полоцкое, Витебское, Мстиславское и часть Минского воеводств, 1665). Из собрания Национального историко-культурного музея-заповедника «Несвиж».',
		'categories': ('Maps by Nicolas Sanson', 'Old maps of the Grand Duchy of Lithuania', 'Old maps of Belarus', '1660s maps', 'Niasviž'),
	},
	{
		'slug': 'karta-mappa-okolicy-kundziczow-nietupy-pleanowcow-od-graniczona-od-dor-ekonomicznych',
		'filename': 'Manuscript land map of Kundzicze, Nietupa, and Plebanowce near Hrodna (10 May 1774) - Hrodna Historical Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1774-05-10',
		'use_artwork': False,
		'institution': '',
		'description_en': 'Hand-drawn Polish-language cadastral map on handmade paper titled "Mappa Okolicy Kundziczow Nietupy Plebanowcow od Graniczona od Dobr Ekonomicznych" (10 May 1774, Grand Duchy of Lithuania), with ornate baroque cartouche and compass rose. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Рукапісная карта ваколіц Кундзічаў, Нятупы і Плябанаўцаў на польскай мове з картушам і розай вятроў (10 мая 1774). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Рукописная карта окрестностей Кундзичей, Нетупы и Плебановцев на польском языке с картушем и розой ветров (10 мая 1774). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('18th-century maps of Belarus', 'Old maps of the Grand Duchy of Lithuania', '1770s maps', 'Cadastral maps', 'Hrodna Region'),
	},
	{
		'slug': 'plan-49',
		'filename': 'Manuscript land plan between Niziany estate and Uladychanski and Bulharyn lands (1861) - Hrodna Historical Museum.jpg',
		'author_wikitext': 'Vasileuski (1861 surveyor)',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '1861',
		'use_artwork': False,
		'institution': '',
		'description_en': 'Hand-drawn manuscript land plan (1861, 38 × 25.2 cm, by surveyor Vasileuski) showing the boundary between the Niziany estate and the properties of landowners Uładychanski and Bulharyn, with valuation and vegetation table. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Рукапісны план зямель паміж маёнткам Нізяны і ўладаннямі памешчыкаў Уладычанскага і Булгарына (1861, 38 × 25,2 см). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Рукописный план земель между имением Низяны и владениями помещиков Владычанского и Булгарина (1861, 38 × 25,2 см). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('19th-century maps of Belarus', '1860s maps', 'Cadastral maps', 'Hrodna Region'),
	},
	{
		'slug': 'plan--zemljam-krestjanskago-uchastka-imenja-poplavi-pomezchici-stefani-jagolkovskoji',
		'filename': 'Manuscript plan of peasant land allotments of Poplavy estate, Kobryn County (1864) - Hrodna Historical Museum.jpg',
		'author_wikitext': 'Dominik Pasledzin, Hurau (1864 surveyors)',
		'author_death_years': {},
		'allow_anonymous_override': True,
		'date_wikitext': '1864',
		'use_artwork': False,
		'institution': '',
		'description_en': 'Hand-drawn cadastral plan (1864, 34 × 51.5 cm, Grodno Governorate, Kobryn County) of peasant land allotments of the Poplavy estate belonging to landowner Stefania Jagolkowska. Collection of the Hrodna State Historical and Archaeological Museum.',
		'description_be': 'Рукапісны план сялянскіх надзелаў маёнтка Паплавы памешчыцы Стэфаніі Ягалкоўскай у Кобрынскім павеце Гродзенскай губерні (1864, 34 × 51,5 см). Са збору Гродзенскага дзяржаўнага гісторыка-археалагічнага музея.',
		'description_ru': 'Рукописный план крестьянских земель имения Поплавы помещицы Стефании Яголковской в Кобринском уезде Гродненской губернии (1864, 34 × 51,5 см). Из собрания Гродненского государственного историко-археологического музея.',
		'categories': ('19th-century maps of Belarus', '1860s maps', 'Cadastral maps', 'Hrodna Region'),
	},
	{
		'slug': 'plan-dfortuna-bobrujiskogo-uezda',
		'filename': 'Manuscript land plan of Fortuna village, Babruysk County, Minsk Governorate (18 June 1882) - Babruysk District Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1882-06-18',
		'use_artwork': False,
		'institution': '',
		'description_en': 'Polychrome ink manuscript land plan of Fortuna village, Horodok Volost, Babruysk County, Minsk Governorate (18 June 1882, paper mounted on cloth). Collection of the Babruysk District Historical and Local Lore Museum.',
		'description_be': 'Рукапісны план вёскі Фартуна Гарадоцкай воласці Бабруйскага павета Мінскай губерні (18 чэрвеня 1882). Са збору Бабруйскага раённага гісторыка-краязнаўчага музея.',
		'description_ru': 'Рукописный план деревни Фортуна Городокской волости Бобруйского уезда Минской губернии (18 июня 1882). Из собрания Бобруйского районного историко-краеведческого музея.',
		'categories': ('19th-century maps of Belarus', '1880s maps', 'Cadastral maps', 'Babrujsk'),
	},
	{
		'slug': 'plan-folvarka-grudi-novogrudskogo-uezda-minskoji-gubernii-folvarok-nahodilsja-vo-vladenii-knjagini-si-dolgorukovoji',
		'filename': 'Manuscript cadastral plan of Hrudy farmstead, Novogrudok County, Princess S. I. Dolgorukova estate (1895) - Baranavichy Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1895',
		'use_artwork': False,
		'institution': '',
		'description_en': 'Manuscript land plan on linen of Hrudy farmstead (414 desyatinas 1200 sq. sazhens) in Novogrudok County, Minsk Governorate, owned by Princess S. I. Dolgorukova (1895). Collection of the Baranavichy Local Lore Museum.',
		'description_be': 'Рукапісны план фальварка Груды Навагрудскага павета Мінскай губерні, уладання княгіні С. І. Далгарукавай (1895). Са збору Баранавіцкага краязнаўчага музея.',
		'description_ru': 'Рукописный план фольварка Груды Новогрудского уезда Минской губернии, владения княгини С. И. Долгоруковой (1895). Из собрания Барановичского краеведческого музея.',
		'categories': ('19th-century maps of Belarus', '1890s maps', 'Cadastral maps', 'Navahrudak', 'Baranavičy'),
	},
	{
		'slug': 'plan-mjastechka-navaelnja',
		'filename': 'Manuscript fire-planning cadastral map of Navayelnya town, Slonim County (1895) - Dziatlava Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1895',
		'use_artwork': False,
		'institution': '',
		'description_en': 'Manuscript cadastral and fire-rebuilding plan of the town of Navayelnya (Navajeĺnia), showing existing buildings and planned replacement lots in case of fire (1895). Collection of the Dziatlava State Historical and Local Lore Museum.',
		'description_be': 'Рукапісны план мястэчка Наваельня з пазначэннем існуючых пабудоў і праектуемых на выпадак пажару (1895). Са збору Дзятлаўскага дзяржаўнага гісторыка-краязнаўчага музея.',
		'description_ru': 'Рукописный план местечка Новоельня с указанием существующих зданий и проектируемых к постройке в случае пожара (1895). Из собрания Дятловского государственного историко-краеведческого музея.',
		'categories': ('19th-century maps of Belarus', '1890s maps', 'Cadastral maps', 'Navajeĺnia', 'Dziatlava District'),
	},
	{
		'slug': 'plan-vesk-palubachk',
		'filename': 'Manuscript village plan of Palubachki, Dziatlava area (1895) - Dziatlava Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1895',
		'use_artwork': False,
		'institution': '',
		'description_en': 'Manuscript cadastral and fire-rebuilding plan of Palubachki village (1895). Collection of the Dziatlava State Historical and Local Lore Museum.',
		'description_be': 'Рукапісны план вёскі Палубачкі з пазначэннем пабудоў на выпадак пажару (1895). Са збору Дзятлаўскага дзяржаўнага гісторыка-краязнаўчага музея.',
		'description_ru': 'Рукописный план деревни Полубочки с указанием существующих зданий и проектируемых на случай пожара (1895). Из собрания Дятловского государственного историко-краеведческого музея.',
		'categories': ('19th-century maps of Belarus', '1890s maps', 'Cadastral maps', 'Dziatlava District'),
	},
	{
		'slug': 'plan-vesk-repk',
		'filename': 'Manuscript village plan of Repki, Dziatlava area (1893) - Dziatlava Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1893',
		'use_artwork': False,
		'institution': '',
		'description_en': 'Manuscript cadastral and fire-rebuilding plan of Repki village (1893). Collection of the Dziatlava State Historical and Local Lore Museum.',
		'description_be': 'Рукапісны план вёскі Рэпкі з пазначэннем пабудоў на выпадак пажару (1893). Са збору Дзятлаўскага дзяржаўнага гісторыка-краязнаўчага музея.',
		'description_ru': 'Рукописный план деревни Репки с указанием существующих зданий и проектируемых на случай пожара (1893). Из собрания Дятловского государственного историко-краеведческого музея.',
		'categories': ('19th-century maps of Belarus', '1890s maps', 'Cadastral maps', 'Dziatlava District'),
	},
	{
		'slug': 'plan-vesk-vedravchi',
		'filename': 'Manuscript village plan of Vedravichy, Dziatlava area (1895) - Dziatlava Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1895',
		'use_artwork': False,
		'institution': '',
		'description_en': 'Manuscript cadastral and fire-rebuilding plan of Vedravichy village (1895). Collection of the Dziatlava State Historical and Local Lore Museum.',
		'description_be': 'Рукапісны план вёскі Ведравічы з пазначэннем пабудоў на выпадак пажару (1895). Са збору Дзятлаўскага дзяржаўнага гісторыка-краязнаўчага музея.',
		'description_ru': 'Рукописный план деревни Ведровичи с указанием существующих зданий и проектируемых на случай пожара (1895). Из собрания Дятловского государственного историко-краеведческого музея.',
		'categories': ('19th-century maps of Belarus', '1890s maps', 'Cadastral maps', 'Dziatlava District'),
	},
	{
		'slug': 'plan-vesk-selvonk',
		'filename': 'Manuscript village plan of Selivonki, Dziatlava area (1895) - Dziatlava Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1895',
		'use_artwork': False,
		'institution': '',
		'description_en': 'Manuscript cadastral and fire-rebuilding plan of Selivonki village (1895). Collection of the Dziatlava State Historical and Local Lore Museum.',
		'description_be': 'Рукапісны план вёскі Селівонкі з пазначэннем пабудоў на выпадак пажару (1895). Са збору Дзятлаўскага дзяржаўнага гісторыка-краязнаўчага музея.',
		'description_ru': 'Рукописный план деревни Селивонки с указанием существующих зданий и проектируемых на случай пожара (1895). Из собрания Дятловского государственного историко-краеведческого музея.',
		'categories': ('19th-century maps of Belarus', '1890s maps', 'Cadastral maps', 'Dziatlava District'),
	},
	{
		'slug': 'plan-vesk-ltavarci',
		'filename': 'Manuscript village plan of Litavartsy, Dziatlava area (1895) - Dziatlava Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1895',
		'use_artwork': False,
		'institution': '',
		'description_en': 'Manuscript cadastral and fire-rebuilding plan of Litavartsy village (1895). Collection of the Dziatlava State Historical and Local Lore Museum.',
		'description_be': 'Рукапісны план вёскі Літаварцы з пазначэннем пабудоў на выпадак пажару (1895). Са збору Дзятлаўскага дзяржаўнага гісторыка-краязнаўчага музея.',
		'description_ru': 'Рукописный план деревни Литаворцы с указанием существующих зданий и проектируемых на случай пожара (1895). Из собрания Дятловского государственного историко-краеведческого музея.',
		'categories': ('19th-century maps of Belarus', '1890s maps', 'Cadastral maps', 'Dziatlava District'),
	},
	{
		'slug': 'plan-vesk-agarodnk',
		'filename': 'Manuscript village plan of Aharodniki, Dziatlava area (1895) - Dziatlava Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1895',
		'use_artwork': False,
		'institution': '',
		'description_en': 'Manuscript cadastral and fire-rebuilding plan of Aharodniki village (1895). Collection of the Dziatlava State Historical and Local Lore Museum.',
		'description_be': 'Рукапісны план вёскі Агароднікі з пазначэннем пабудоў на выпадак пажару (1895). Са збору Дзятлаўскага дзяржаўнага гісторыка-краязнаўчага музея.',
		'description_ru': 'Рукописный план деревни Огородники с указанием существующих зданий и проектируемых на случай пожара (1895). Из собрания Дятловского государственного историко-краеведческого музея.',
		'categories': ('19th-century maps of Belarus', '1890s maps', 'Cadastral maps', 'Dziatlava District'),
	},
	{
		'slug': 'plan-vesk-petrashi',
		'filename': 'Manuscript village plan of Petrashi, Dziatlava area (1893) - Dziatlava Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1893',
		'use_artwork': False,
		'institution': '',
		'description_en': 'Manuscript ink, pencil, and gouache cadastral plan of Petrashi village (1893). Collection of the Dziatlava State Historical and Local Lore Museum.',
		'description_be': 'Рукапісны план вёскі Петрашы з пазначэннем пабудоў на выпадак пажару (1893). Са збору Дзятлаўскага дзяржаўнага гісторыка-краязнаўчага музея.',
		'description_ru': 'Рукописный план деревни Петраши с указанием существующих зданий и проектируемых на случай пожара (1893). Из собрания Дятловского государственного историко-краеведческого музея.',
		'categories': ('19th-century maps of Belarus', '1890s maps', 'Cadastral maps', 'Dziatlava District'),
	},
	{
		'slug': 'plan-vesk-abelkavchi',
		'filename': 'Manuscript village plan of Abelkavichy, Dziatlava area (1893) - Dziatlava Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1893',
		'use_artwork': False,
		'institution': '',
		'description_en': 'Manuscript cadastral and fire-rebuilding plan of Abelkavichy village (1893). Collection of the Dziatlava State Historical and Local Lore Museum.',
		'description_be': 'Рукапісны план вёскі Абелькавічы з пазначэннем пабудоў на выпадак пажару (1893). Са збору Дзятлаўскага дзяржаўнага гісторыка-краязнаўчага музея.',
		'description_ru': 'Рукописный план деревни Абельковичи с указанием существующих зданий и проектируемых на случай пожара (1893). Из собрания Дятловского государственного историко-краеведческого музея.',
		'categories': ('19th-century maps of Belarus', '1890s maps', 'Cadastral maps', 'Dziatlava District'),
	},
	{
		'slug': 'plan-vesk-vjaz-jakushi',
		'filename': 'Manuscript village plan of Ivyaz-Yakushi, Dziatlava area (1893) - Dziatlava Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1893',
		'use_artwork': False,
		'institution': '',
		'description_en': 'Manuscript cadastral and fire-rebuilding plan of Ivyaz-Yakushi village (1893). Collection of the Dziatlava State Historical and Local Lore Museum.',
		'description_be': 'Рукапісны план вёскі Івязь-Якушы з пазначэннем пабудоў на выпадак пажару (1893). Са збору Дзятлаўскага дзяржаўнага гісторыка-краязнаўчага музея.',
		'description_ru': 'Рукописный план деревни Ивязь-Якуши с указанием существующих зданий и проектируемых на случай пожара (1893). Из собрания Дятловского государственного историко-краеведческого музея.',
		'categories': ('19th-century maps of Belarus', '1890s maps', 'Cadastral maps', 'Dziatlava District'),
	},
	{
		'slug': 'plan-vesk-suck',
		'filename': 'Manuscript village plan of Sutski, Dziatlava area (1893) - Dziatlava Museum.jpg',
		'author_wikitext': '{{unknown|author}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1893',
		'use_artwork': False,
		'institution': '',
		'description_en': 'Manuscript ink, pencil, and gouache cadastral plan of Sutski village (1893). Collection of the Dziatlava State Historical and Local Lore Museum.',
		'description_be': 'Рукапісны план вёскі Суцькі з пазначэннем пабудоў на выпадак пажару (1893). Са збору Дзятлаўскага дзяржаўнага гісторыка-краязнаўчага музея.',
		'description_ru': 'Рукописный план деревни Сутьки с указанием существующих зданий и проектируемых на случай пожара (1893). Из собрания Дятловского государственного историко-краеведческого музея.',
		'categories': ('19th-century maps of Belarus', '1890s maps', 'Cadastral maps', 'Dziatlava District'),
	},
	# --- C. Vawkavysk Bagration Museum Military & Napoleonic Prints (10) ---
	{
		'slug': 'grafichekiji-list-polock-6-avgusta-1812-goda',
		'filename': 'Battle of Polotsk, 6 August 1812 (19th-century print) - Vawkavysk Bagration Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1812|1856}}',
		'use_artwork': True,
		'institution': '',
		'description_en': '19th-century military print "Polotsk, 6 August 1812" depicting fighting near the Palata River bridge during the First Battle of Polotsk in the 1812 campaign. Collection of the P. I. Bagration Military Historical Museum in Vawkavysk.',
		'description_be': 'Графічны ліст «Полацк 6 жніўня 1812 года» (XIX ст.): эпізод Полацкай бітвы каля моста праз раку Палата. Са збору Ваўкавыскага ваенна-гістарычнага музея імя П. І. Баграціёна.',
		'description_ru': 'Графический лист «Полоцк 6 августа 1812 года» (XIX в.): эпизод Полоцкого сражения у моста через реку Полота. Из собрания Волковысского военно-исторического музея имени П. И. Багратиона.',
		'categories': ('1812 in Belarus', 'French invasion of Russia', 'Polack', '19th-century lithographs', 'Vawkavysk'),
	},
	{
		'slug': 'graficheskiji-list-general-maor-timofeji-ivanovich-zbevskji',
		'filename': 'Major General Timofey Ivanovich Zbiyevsky (1847 lithograph by Pesotsky) - Vawkavysk Bagration Museum.jpg',
		'author_wikitext': 'Ivan Pesotsky (d. 1849), after George Dawe (1781–1829)',
		'author_death_years': {'Песоцкий': 1849},
		'allow_anonymous_override': False,
		'date_wikitext': '1847',
		'use_artwork': True,
		'institution': '',
		'description_en': 'Lithographed portrait of Russian Major General Timofey Ivanovich Zbiyevsky (1767–1828), hero of the 1812 Napoleonic campaign, from the 1847 Military Gallery lithograph edition by Ivan Pesotsky (d. 1849). Collection of the P. I. Bagration Military Historical Museum in Vawkavysk.',
		'description_be': 'Іван Пясоцкі. Літаграфічны партрэт генерал-маёра Цімафея Іванавіча Збіеўскага (1847). Са збору Ваўкавыскага ваенна-гістарычнага музея імя П. І. Баграціёна.',
		'description_ru': 'Иван Песоцкий. Литографированный портрет генерал-майора Тимофея Ивановича Збиевского (1847). Из собрания Волковысского военно-исторического музея имени П. И. Багратиона.',
		'categories': ('French invasion of Russia', '1840s prints', '19th-century lithographs', 'Vawkavysk'),
	},
	{
		'slug': 'graficheskiji-list-rjadovoji-lejib-gvardii-konnogo-polka-verhom-v-mundire-vremen-aleksandra-i',
		'filename': 'Private of the Life Guard Horse Regiment in Alexander I era uniform (1895 watercolor) - Vawkavysk Bagration Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1895',
		'use_artwork': True,
		'institution': '',
		'description_en': 'Watercolor on paper and cardboard (1895) depicting a mounted trooper of the Imperial Russian Life Guard Horse Regiment in white Alexander I era uniform and cuirass. Collection of the P. I. Bagration Military Historical Museum in Vawkavysk.',
		'description_be': 'Акварэль «Радавы лейб-гвардыі Коннага палка ў мундзіры часоў Аляксандра I» (1895). Са збору Ваўкавыскага ваенна-гістарычнага музея імя П. І. Баграціёна.',
		'description_ru': 'Акварель «Рядовой лейб-гвардии Конного полка верхом в мундире времён Александра I» (1895). Из собрания Волковысского военно-исторического музея имени П. И. Багратиона.',
		'categories': ('Napoleonic Wars', 'Vawkavysk'),
	},
	{
		'slug': 'graficheskiji-list-gardes-du-corps-de-sa-mi-en-grand-uniforme',
		'filename': 'Wojciech Kossak - Gardes du Corps de Sa M.I. en Grand Uniforme (1880-1900 print) - Vawkavysk Bagration Museum.jpg',
		'author_wikitext': '{{Creator:Wojciech Kossak}}',
		'author_death_years': {'Коссак В. Войцех': 1942},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1880|1900}}',
		'use_artwork': True,
		'institution': '',
		'description_en': 'Print "Gardes du Corps de Sa M.I. en Grand Uniforme" (1880–1900) after Polish military painter Wojciech Kossak (1856–1942), showing a mounted hussar in full parade uniform with leopard-skin pelisse. Collection of the P. I. Bagration Military Historical Museum in Vawkavysk.',
		'description_be': 'Войцех Косак. Графічны ліст «Gardes du Corps de Sa M.I. en Grand Uniforme» (1880–1900). Са збору Ваўкавыскага ваенна-гістарычнага музея імя П. І. Баграціёна.',
		'description_ru': 'Войцех Коссак. Графический лист «Gardes du Corps de Sa M.I. en Grand Uniforme» (1880–1900). Из собрания Волковысского военно-исторического музея имени П. И. Багратиона.',
		'categories': ('Wojciech Kossak', 'Napoleonic Wars', 'Vawkavysk'),
	},
	{
		'slug': 'graficheskiji-list-tomeau-de-napoleon',
		'filename': 'Tombeau de Napoleon in Les Invalides, Paris (1850 color lithograph) - Vawkavysk Bagration Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1850',
		'use_artwork': True,
		'institution': '',
		'description_en': 'Hand-colored French lithograph "Tombeau de Napoléon" (1850, Second French Republic) showing the interior of Les Invalides chapel in Paris with Napoleon’s catafalque. Collection of the P. I. Bagration Military Historical Museum in Vawkavysk.',
		'description_be': 'Каляровая літаграфія «Tombeau de Napoléon» (1850, Францыя): інтэр’ер Дома інвалідаў у Парыжы. Са збору Ваўкавыскага ваенна-гістарычнага музея імя П. І. Баграціёна.',
		'description_ru': 'Цветная литография «Tombeau de Napoléon» (1850, Франция): интерьер Собора Дома инвалидов в Париже. Из собрания Волковысского военно-исторического музея имени П. И. Багратиона.',
		'categories': ('Hôtel des Invalides', 'Napoleon Bonaparte', '19th-century lithographs', 'Vawkavysk'),
	},
	{
		'slug': 'graficheskiji-list-couronnement-de-sa-majeste',
		'filename': 'Empress Josephine and Coronation of Napoleon (1805 French engraving) - Vawkavysk Bagration Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1805',
		'use_artwork': True,
		'institution': '',
		'description_en': 'First French Empire engraving "Couronnement de Sa Majesté" (1805) featuring an oval portrait of Empress Joséphine in coronation dress above a view of the coronation ceremony. Collection of the P. I. Bagration Military Historical Museum in Vawkavysk.',
		'description_be': 'Французская гравюра «Couronnement de Sa Majesté» (1805) з партрэтам імператрыцы Жазефіны і сцэнай каранацыі. Са збору Ваўкавыскага ваенна-гістарычнага музея імя П. І. Баграціёна.',
		'description_ru': 'Французская гравюра «Couronnement de Sa Majesté» (1805) с портретом императрицы Жозефины и сценой коронации. Из собрания Волковысского военно-исторического музея имени П. И. Багратиона.',
		'categories': ('Joséphine de Beauharnais', '1805 prints', '19th-century engravings', 'Vawkavysk'),
	},
	{
		'slug': 'graficheskiji-list-prusskiji-kirasir',
		'filename': 'Dismounted Prussian Cuirassier with horse (19th-century lithograph) - Vawkavysk Bagration Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1801|1870}}',
		'use_artwork': True,
		'institution': '',
		'description_en': '19th-century Prussian military lithograph depicting a dismounted cuirassier standing beside his horse beneath a tree (1801–1870). Collection of the P. I. Bagration Military Historical Museum in Vawkavysk.',
		'description_be': 'Пруская літаграфія «Прускі кірасір» (1801–1870). Са збору Ваўкавыскага ваенна-гістарычнага музея імя П. І. Баграціёна.',
		'description_ru': 'Прусская литография «Прусский кирасир» (1801–1870). Из собрания Волковысского военно-исторического музея имени П. И. Багратиона.',
		'categories': ('Napoleonic Wars', '19th-century lithographs', 'Vawkavysk'),
	},
	{
		'slug': 'graficheskiji-list-apres-vous-sire',
		'filename': 'Apres vous, Sire - Napoleon and Grenadier during 1813 campaign (print) - Vawkavysk Bagration Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '1813',
		'use_artwork': True,
		'institution': '',
		'description_en': 'French Napoleonic print "Après vous, Sire!" depicting mounted Emperor Napoleon drinking from an Old Guard grenadier’s canteen during the 1813 campaign. Collection of the P. I. Bagration Military Historical Museum in Vawkavysk.',
		'description_be': 'Графічны ліст «Après vous, Sire!» (эпізод кампаніі 1813 года з Напалеонам і грэнадзёрам). Са збору Ваўкавыскага ваенна-гістарычнага музея імя П. І. Баграціёна.',
		'description_ru': 'Графический лист «Après vous, Sire!» (эпизод кампании 1813 года с Наполеоном и гренадёром). Из собрания Волковысского военно-исторического музея имени П. И. Багратиона.',
		'categories': ('Napoleon Bonaparte', 'Napoleonic Wars', '1813 prints', 'Vawkavysk'),
	},
	{
		'slug': 'graficheskiji-list-reprodukcija-kartini-officier-du-4-eme-hussards-1806',
		'filename': 'Edouard Detaille - Officier du 4e Hussards, 1806 (late 19th-century print) - Vawkavysk Bagration Museum.jpg',
		'author_wikitext': '{{Creator:Édouard Detaille}}',
		'author_death_years': {'Детайль Ж.Б. Жан Батист': 1912},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1871|1900}}',
		'use_artwork': True,
		'institution': '',
		'description_en': 'Late 19th-century color print reproduction "Officier du 4e Hussards, 1806" after French military painter Édouard Detaille (1848–1912). Collection of the P. I. Bagration Military Historical Museum in Vawkavysk.',
		'description_be': 'Эдуар Дэтай. Каляровая рэпрадукцыя «Officier du 4e Hussards, 1806» (1871–1900). Са збору Ваўкавыскага ваенна-гістарычнага музея імя П. І. Баграціёна.',
		'description_ru': 'Эдуар Детай. Цветная репродукция «Officier du 4e Hussards, 1806» (1871–1900). Из собрания Волковысского военно-исторического музея имени П. И. Багратиона.',
		'categories': ('Édouard Detaille', 'Napoleonic Wars', 'Vawkavysk'),
	},
	{
		'slug': 'graficheskiji-list-carl-xii-koenig-v-schweden',
		'filename': 'Carl XII Koenig von Schweden (late 19th-century German engraving) - Vawkavysk Bagration Museum.jpg',
		'author_wikitext': '{{unknown|artist}}',
		'author_death_years': {},
		'allow_anonymous_override': False,
		'date_wikitext': '{{other date|between|1871|1900}}',
		'use_artwork': True,
		'institution': '',
		'description_en': 'Late 19th-century German print "Carl XII Koenig v. Schweden" depicting King Charles XII of Sweden standing full-length on a pedestal beside a cannon and cannonballs (1871–1900). Collection of the P. I. Bagration Military Historical Museum in Vawkavysk.',
		'description_be': 'Нямецкая гравюра «Carl XII Koenig v. Schweden» (1871–1900): кароль Швецыі Карл XII. Са збору Ваўкавыскага ваенна-гістарычнага музея імя П. І. Баграціёна.',
		'description_ru': 'Немецкая гравюра «Carl XII Koenig v. Schweden» (1871–1900): король Швеции Карл XII. Из собрания Волковысского военно-исторического музея имени П. И. Багратиона.',
		'categories': ('Charles XII of Sweden', '19th-century engravings', 'Vawkavysk'),
	},
]


def main() -> None:
	'''Upload all 36 verified Batch 12 prints, drawings, and maps to Commons and audit.'''
	os.environ['PYWIKIBOT_DIR'] = DEFAULT_PYWIKIBOT_DIR
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	base_dir = Path('downloads/batch12')
	receipts_path = Path('batch12_receipts.json')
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
			use_artwork_template=spec['use_artwork'],
			institution_template=spec['institution'],
		)

		summary = f'Upload public domain graphic art / historic map from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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

	print(f'BATCH 12 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
