'''Upload curated, visually & legally verified Batch 11 (51 flat 2D museum icons).

Covers frameless 17th-19th-century Orthodox and Uniate icons from five Belarusian
museums (all visually verified on contact sheets, SHA-1 checked against Commons):
- 13 Old Believer & regional icons from the Vetka Museum of Old Believers and
  Belarusian Traditions
- 12 high-resolution icons (up to 1523x1920) from the Hrodna State Museum of the
  History of Religion
- 4 17th-19th-century Belarusian-school icons from the National Historical Museum
  of the Republic of Belarus
- 7 18th-19th-century icons (including Saint Euphrosyne of Polotsk) from the
  National Polotsk Historical and Cultural Museum-Reserve
- 15 19th-century icons from the Gomel Palace and Park Ensemble.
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
	# --- A. Vetka Museum of Old Believers and Belarusian Traditions (13) ---
	{
		'slug': 'ikona-bogomater-pochaevskaja-2',
		'filename': 'Icon of the Theotokos of Pochaiv (19th century) - Vetka Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': 'Half-length Orthodox icon of the Theotokos of Pochaiv (Eleusa / Tenderness type), holding the Christ Child on her right arm (19th century). Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Абраз «Маці Божая Пачаеўская» (XIX ст.). Паясны малюнак Маці Божай з Немаўлём Хрыстом на правай руцэ (тып «Замілаванне»). Са збору Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Икона «Богоматерь Почаевская» (XIX в.). Поясное изображение Богоматери с Младенцем Христом на правой руке (тип «Умиление»). Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Theotokos of Pochaiv', 'Icons of Virgin Mary', 'Old Believers', 'Vietka'),
	},
	{
		'slug': 'ikona-pokrov-presvjatoji-bogorodici-3',
		'filename': 'Icon of the Intercession of the Theotokos from Borba village (18th century) - Vetka Museum.jpg',
		'date_wikitext': '{{other date|century|18}}',
		'description_en': 'Multi-figure church icon of the Intercession of the Theotokos (18th century), originating from Borba village in Vetka District (Gomel Region). Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Храмавы шматфігурны абраз «Пакроў Прасвятой Багародзіцы» (XVIII ст.), паходзіць з в. Барацьба Веткаўскага раёна. Са збору Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Храмовая многофигурная икона «Покров Пресвятой Богородицы» (XVIII в.), бытовала в д. Борьба Ветковского района. Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('Icons in Belarus', '18th-century icons', 'Intercession of the Theotokos', 'Icons of Virgin Mary', 'Old Believers', 'Vietka'),
	},
	{
		'slug': 'ikona-bogojavlenie',
		'filename': 'Icon of the Baptism of Christ (late 19th century) - Vetka Museum.jpg',
		'date_wikitext': '{{other date|between|1881|1899}}',
		'description_en': 'Orthodox icon of the Theophany / Baptism of Christ in the Jordan River with Saint John the Baptist on the left and three angels on the right (late 19th century). Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Абраз «Богаяўленне» (канец XIX ст.): сцэна Хрышчэння Хрыста ў рацэ Іардан з Янам Хрысціцелем злева і трыма анёламі справа. Са збору Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Икона «Богоявление» (конец XIX в.): сцена Крещения Христа в реке Иордан с Иоанном Предтечей слева и тремя ангелами справа. Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Baptism of Christ', 'Orthodox icons', 'Old Believers', 'Vietka'),
	},
	{
		'slug': 'ikona-nikolaji-chudotvorec-12',
		'filename': 'Icon of Saint Nicholas the Wonderworker with open Gospel (19th century) - Vetka Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': 'Half-length Orthodox icon of Saint Nicholas the Wonderworker blessing with his right hand and holding an open Gospel book, flanked by Christ and the Theotokos on clouds (19th century). Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Абраз «Мікалай Цудатворац» (XIX ст.): паясная выява свяціцеля Мікалая з расчыненым Евангеллем, абапал на аблоках Хрыстос і Багародзіца. Са збору Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Икона «Николай Чудотворец» (XIX в.): поясное изображение свт. Николая с раскрытым Евангелием, по обе стороны на облаках Христос и Богородица. Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Nicholas', 'Old Believers', 'Vietka'),
	},
	{
		'slug': 'ikona-pokrov-presvjatoji-bogorodici-8',
		'filename': 'Icon of the Intercession of the Theotokos in Hagia Sophia (19th century) - Vetka Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': 'Multi-figure Orthodox icon of the Intercession of the Theotokos set inside an architectural interior of Hagia Sophia in Constantinople, with four tiers of figures (19th century). Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Абраз «Пакроў Прасвятой Багародзіцы» (XIX ст.): шматфігурная кампазіцыя ў інтэр’еры храма Сафіі ў Канстанцінопалі. Са збору Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Икона «Покров Пресвятой Богородицы» (XIX в.): многофигурная композиция в интерьере храма Софии в Константинополе. Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Intercession of the Theotokos', 'Icons of Virgin Mary', 'Old Believers', 'Vietka'),
	},
	{
		'slug': 'ikona-uspenie-presvjatoji-bogorodici-2',
		'filename': 'Icon of the Dormition of the Theotokos, multi-figure composition (19th century) - Vetka Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': 'Complex multi-figure Orthodox icon of the Dormition of the Theotokos comprising roughly 60 figures in crimson, cherry, and cinnabar tones (19th century). Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Абраз «Успенне Прасвятой Багародзіцы» (XIX ст.): складаная шматфігурная кампазіцыя (каля 60 фігур). Са збору Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Икона «Успение Пресвятой Богородицы» (XIX в.): сложная многофигурная композиция (около 60 фигур). Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Orthodox icons', 'Old Believers', 'Vietka'),
	},
	{
		'slug': 'ikona-sretenie-gospodne-2',
		'filename': 'Icon of the Presentation of Jesus at the Temple (1880-1899) - Vetka Museum.jpg',
		'date_wikitext': '{{other date|between|1880|1899}}',
		'description_en': 'Orthodox icon of the Presentation of Jesus at the Temple (Meeting of the Lord), depicting the Theotokos before Saint Simeon holding the Christ Child, with Prophetess Anna and Saint Joseph (1880-1899). Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Абраз «Стрэчанне Гасподняе» (1880–1899): у цэнтры Багародзіца перад Сімяонам Богапрыімцам з Немаўлём Хрыстом, злева Ганна прарочыца і Іосіф. Са збору Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Икона «Сретение Господне» (1880–1899): в центре Богородица перед Симеоном Богоприимцем с Младенцем Христом, слева Анна пророчица и Иосиф. Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Orthodox icons', 'Old Believers', 'Vietka'),
	},
	{
		'slug': 'ikona-nikolaji-chudotvorec-4',
		'filename': 'Icon of Saint Nicholas the Wonderworker with closed Gospel (late 19th century) - Vetka Museum.jpg',
		'date_wikitext': '{{other date|between|1851|1901}}',
		'description_en': 'Canonical half-length icon of Saint Nicholas the Wonderworker holding a closed Gospel book, flanked by round gilded medallions of Christ and the Theotokos holding the omophorion (second half of the 19th century). Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Абраз «Мікалай Цудатворац» (другая палова XIX ст.): паясная выява свяціцеля Мікалая з зачыненым Евангеллем і круглымі клеймамі з Хрыстом і Багародзіцай. Са збору Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Икона «Николай Чудотворец» (вторая половина XIX в.): поясное изображение свт. Николая с закрытым Евангелием и круглыми клеймами с Христом и Богородицей. Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Nicholas', 'Old Believers', 'Vietka'),
	},
	{
		'slug': 'ikona-troica-vethozavetnaja-7',
		'filename': 'Icon of the Old Testament Trinity (1790-1810) - Vetka Museum.jpg',
		'date_wikitext': '{{other date|between|1790|1810}}',
		'description_en': 'Icon of the Old Testament Trinity (Hospitality of Abraham) showing three angels seated around a round table in Rublev-inspired composition, with Abraham holding a golden ewer in the foreground (circa 1790-1810). Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Абраз «Троіца старазапаветная» (каля 1790–1810): тры анёлы вакол круглага стала і Абрагам з залатым кумганам на пярэднім плане. Са збору Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Икона «Троица ветхозаветная» (ок. 1790–1810): три ангела вокруг круглого стола и Авраам с золотым кумганом на переднем плане. Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('Icons in Belarus', '18th-century icons', '19th-century icons', 'Icons of the Trinity', 'Old Believers', 'Vietka'),
	},
	{
		'slug': 'ikona-bogomater-vsem-skorbjazchim-radost-3',
		'filename': 'Icon of the Theotokos Joy of All Who Sorrow (19th century) - Vetka Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': 'Orthodox icon of the Theotokos "Joy of All Who Sorrow", showing the full-length Virgin with the Christ Child inside a central oval glory surrounded by supplicants and angels (19th century). Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Абраз «Маці Божая ўсім смуткуючым радасць» (XIX ст.): Багародзіца ў поўны рост з Немаўлём у цэнтральным авале славы. Са збору Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Икона «Богоматерь Всем скорбящим радость» (XIX в.): Богородица в полный рост с Младенцем в центральном овале славы. Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Joy of All Who Sorrow', 'Icons of Virgin Mary', 'Old Believers', 'Vietka'),
	},
	{
		'slug': 'ikona-chudo-georgija-o-zmie-2',
		'filename': 'Icon of Saint George and the Dragon (19th century) - Vetka Museum.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': 'Orthodox icon of the Miracle of Saint George and the Dragon: Saint George on a white horse riding across a blue lake to strike a winged green dragon, with hills and a two-story building in the background (19th century). Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Абраз «Цуд Георгія аб змеі» (XIX ст.): св. Георгій на белым кані паражае зялёнага змея. Са збору Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Икона «Чудо Георгия о змие» (XIX в.): св. Георгий на белом коне поражает зеленого змия. Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint George', 'Old Believers', 'Vietka'),
	},
	{
		'slug': 'ikona-chudo-javlenija-svjatih-borisa-i-gleba-prepodobnomu-aleksandru-nevskomu',
		'filename': 'Icon of the Apparition of Saints Boris and Gleb to Alexander Nevsky (19th century) - Vetka Museum.jpg',
		'date_wikitext': '{{other date|between|1790|1899}}',
		'description_en': 'Orthodox icon depicting the Miraculous Apparition of Saints Boris and Gleb in a boat on the river before the Battle of the Neva, with a battle scene, people on the shore, a white-stone church, and blessing Christ above (1790-1899). Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Абраз «Цуд з’яўлення святых Барыса і Глеба прападобнаму Аляксандру Неўскаму» (1790–1899): святыя Барыс і Глеб у лодцы на рацэ, фрагмент бітвы, белакаменны храм і благаслаўляючы Хрыстос уверсе. Са збору Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Икона «Чудо явления святых Бориса и Глеба преподобному Александру Невскому» (1790–1899): святые Борис и Глеб в лодке на реке, фрагмент битвы, белокаменный храм и благословляющий Христос вверху. Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Boris and Gleb', 'Old Believers', 'Vietka'),
	},
	{
		'slug': 'ikona-uspenie-presvjatoji-bogorodici-3',
		'filename': 'Icon of the Dormition of the Theotokos with border saints (1880-1899) - Vetka Museum.jpg',
		'date_wikitext': '{{other date|between|1880|1899}}',
		'description_en': 'Orthodox icon of the Dormition of the Theotokos (25-figure composition) with olive-green margins bearing border saints Joseph, Martha, Raphael, and Mavra (1880-1899). Collection of the F. R. Shklyarov Vetka Museum of Old Believers and Belarusian Traditions.',
		'description_be': 'Абраз «Успенне Прасвятой Багародзіцы» (1880–1899): кампазіцыя з 25 фігур, на палях — святыя Іосіф, Марфа, Рафаіл і Маўра. Са збору Веткаўскага музея стараабрадніцтва і беларускіх традыцый імя Ф. Р. Шклярава.',
		'description_ru': 'Икона «Успение Пресвятой Богородицы» (1880–1899): композиция из 25 фигур, на полях — святые Иосиф, Марфа, Рафаил и Мавра. Из собрания Ветковского музея старообрядчества и белорусских традиций имени Ф. Р. Шклярова.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Orthodox icons', 'Old Believers', 'Vietka'),
	},
	# --- B. Hrodna State Museum of the History of Religion (12 high-resolution icons) ---
	{
		'slug': 'abraz-sviatyia-apostaly-petr-i-pavel',
		'filename': 'Icon of Saints Peter and Paul (19th century) - Hrodna Museum of the History of Religion.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': 'Full-length icon of the Holy Apostles Peter (holding keys) and Paul (holding a sword) (19th century). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Абраз «Святыя апосталы Пётр і Павел» (XIX ст.): выява святых апосталаў у рост з ключамі і мячом. Са збору Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Икона «Святые апостолы Петр и Павел» (XIX в.): изображение святых апостолов в рост с ключами и мечом. Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Saints Peter and Paul', 'Hrodna State Museum of the History of Religion'),
	},
	{
		'slug': 'abraz-dabraveshchanne-1',
		'filename': 'Icon of the Annunciation (19th century) - Hrodna Museum of the History of Religion.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': 'Icon of the Annunciation showing Archangel Gabriel holding a lily on the left, the kneeling Virgin Mary on the right, and the Holy Spirit as a dove above (19th century). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Абраз «Дабравешчанне» (XIX ст.): злева арханёл Гаўрыіл з лілеяй, справа ўкленчаная Дзева Марыя, уверсе голуб Святога Духа. Са збору Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Икона «Благовещение» (XIX в.): слева архангел Гавриил с лилией, справа коленопреклоненная Дева Мария, вверху голубь Святого Духа. Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of the Annunciation', 'Hrodna State Museum of the History of Religion'),
	},
	{
		'slug': 'abraz-sviataia-radnia',
		'filename': 'Icon of the Virgin and Child with Saint Anne (19th century) - Hrodna Museum of the History of Religion.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': 'Icon of the Holy Kinship depicting the Virgin Mary, Saint Anne, and the Christ Child beneath the dove of the Holy Spirit among clouds (19th century). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Абраз «Святая Радня» (XIX ст.): выява Дзевы Марыі, Святой Ганны і Немаўляці Хрыста пад голубам Святога Духа. Са збору Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Икона «Святая Родня» (XIX в.): изображение Девы Марии, Святой Анны и Младенца Христа под голубем Святого Духа. Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Icons in Belarus', '19th-century icons', '19th-century religious paintings', 'Holy Family in art', 'Hrodna State Museum of the History of Religion'),
	},
	{
		'slug': 'abraz-khrystos-usedziarzhytcel-1',
		'filename': 'Icon of Christ Pantocrator with sceptre and orb (19th century) - Hrodna Museum of the History of Religion.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': 'Half-length frontal icon of Christ Pantocrator blessing with his right hand while holding a sceptre resting on an orb in his left hand (19th century). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Абраз «Хрыстос Уседзяржыцель» (XIX ст.): паясная выява Ісуса Хрыста, які правай рукой бласлаўляе, а левай трымае скіпетр на дзяржаве. Са збору Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Икона «Христос Вседержитель» (XIX в.): поясное изображение Иисуса Христа, благословляющего правой рукой и держащего скипетр на державе. Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Christ Pantocrator', 'Hrodna State Museum of the History of Religion'),
	},
	{
		'slug': 'abraz-bichavanne-khrysta',
		'filename': 'Icon of the Flagellation of Christ (19th century) - Hrodna Museum of the History of Religion.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': 'Icon of the Flagellation of Christ showing Jesus with hands bound behind his back being scourged by two guards (19th century). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Абраз «Бічаванне Хрыста» (XIX ст.): выява Ісуса Хрыста са звязанымі рукамі, якога бічуюць два стражнікі. Са збору Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Икона «Бичевание Христа» (XIX в.): изображение Иисуса Христа со связанными руками, которого бичуют двое стражников. Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Jesus Christ', '19th-century religious paintings', 'Hrodna State Museum of the History of Religion'),
	},
	{
		'slug': 'abraz-galgofa',
		'filename': 'Icon of the Crucifixion on Golgotha (19th century) - Hrodna Museum of the History of Religion.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': 'Multi-figure icon of Golgotha showing the Crucifixion of Jesus flanked by the two thieves, a mounted Roman soldier piercing Christ’s side with a lance, and the Virgin Mary swooning at the foot of the cross (19th century). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Шматфігурны абраз «Галгофа» (XIX ст.): у цэнтры Укрыжаванне Ісуса Хрыста і два разбойнікі, воін-вершнік з кап’ём і Маці Божая каля падножжа крыжа. Са збору Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Многофигурная икона «Голгофа» (XIX в.): в центре Распятие Иисуса Христа и два разбойника, воин-всадник с копьем и Богоматерь у подножия креста. Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Crucifixion of Jesus', '19th-century religious paintings', 'Hrodna State Museum of the History of Religion'),
	},
	{
		'slug': 'abraz-sviaty-iaan-bagaslou-1',
		'filename': 'Icon of Saint John the Evangelist (1701-1710) - Hrodna Museum of the History of Religion.jpg',
		'date_wikitext': '{{other date|between|1701|1710}}',
		'description_en': 'Early 18th-century Belarusian icon of Saint John the Evangelist standing full-length with quill and Gospel book, an eagle beside his left foot, and a cauldron over fire in the background (1701-1710). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Абраз «Святы Іаан Багаслоў» (1701–1710): выява святога ў рост з пяром і кнігай, каля нагі арол, на другім плане кацёл на вогнішчы. Са збору Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Икона «Святой Иоанн Богослов» (1701–1710): изображение святого в рост с пером и книгой, у ноги орел, на втором плане котел на костре. Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Icons in Belarus', '18th-century icons', '18th-century religious paintings', 'Saint John the Evangelist in art', 'Hrodna State Museum of the History of Religion'),
	},
	{
		'slug': 'abraz-patcalunak-iudy',
		'filename': 'Icon of the Kiss of Judas donated by Vasily Stankevich (1871) - Hrodna Museum of the History of Religion.jpg',
		'date_wikitext': '1871',
		'description_en': 'Dated icon of the Kiss of Judas (1871) showing Judas kissing Jesus surrounded by Roman soldiers, with donor inscription at bottom: "Жертва Василія Станкевича съ д. Лядокъ в 1871 году" (Gift of Vasily Stankevich from Lyadok village in 1871). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Абраз «Пацалунак Іуды» (1871) з фундатарскім надпісам унізе: «Жертва Василія Станкевича съ д. Лядокъ в 1871 году». Са збору Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Икона «Поцелуй Иуды» (1871) с вкладной надписью внизу: «Жертва Василія Станкевича съ д. Лядокъ в 1871 году». Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Jesus Christ', '19th-century religious paintings', 'Hrodna State Museum of the History of Religion'),
	},
	{
		'slug': 'abraz-cud-georgja-jurja-ab-zmeju-4',
		'filename': 'Round icon of Saint George slaying the Dragon (19th century) - Hrodna Museum of the History of Religion.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': 'Circular icon depicting Saint George (Yury) in plumed helmet and armor on a rearing white horse piercing the dragon’s jaws with a cross-tipped lance against mountains (19th century). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Круглы абраз «Цуд Георгія (Юр’я) аб змею» (XIX ст.): святы Юрый на белым уздыбленым кані працінае пашчу змея кап’ём. Са збору Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Круглая икона «Чудо Георгия (Юрия) о змее» (XIX в.): святой Юрий на белом вздыбленном коне пронизывает пасть змия копьем. Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint George', 'Hrodna State Museum of the History of Religion'),
	},
	{
		'slug': 'abraz-mac-bozhaja-nezagannaja-3',
		'filename': 'Icon of the Immaculate Conception of the Virgin Mary (18th century) - Hrodna Museum of the History of Religion.jpg',
		'date_wikitext': '{{other date|century|18}}',
		'description_en': '18th-century icon of the Immaculate Virgin Mary standing on a globe, trampling a serpent and crescent moon while holding a lily branch (1701-1795). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Абраз «Маці Божая Незаганная» (XVIII ст.): Панна Марыя на сферы, пад нагамі змяя і паўмесяц, у руках галінка лілеі. Са збору Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Икона «Богоматерь непорочная» (XVIII в.): Дева Мария на сфере, под ногами змея и полумесяц, в руках ветка лилии. Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Icons in Belarus', '18th-century icons', 'Immaculate Conception in art', 'Hrodna State Museum of the History of Religion'),
	},
	{
		'slug': 'abraz-mac-bozhaja-traeruchica',
		'filename': 'Icon of the Three-handed Theotokos Trojerucica (19th century) - Hrodna Museum of the History of Religion.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': 'Belarusian folk icon of the Three-handed Theotokos (Trojeručica) with two large blossoms flanking the halos and polychrome geometric lozenge ornament along the borders (19th century). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Абраз «Маці Божая Траеручыца» (XIX ст.) з дзвюма буйнымі кветкамі абапал німбаў і геаметрычным арнаментам на палях. Са збору Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Икона «Богоматерь Троеручица» (XIX в.) с двумя крупными цветами по сторонам нимбов и геометрическим орнаментом на полях. Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Hrodna State Museum of the History of Religion'),
	},
	{
		'slug': 'abraz-hristos-z-palajuchim-sercam',
		'filename': 'Icon of the Sacred Heart of Jesus Christ (1790-1810) - Hrodna Museum of the History of Religion.jpg',
		'date_wikitext': '{{other date|between|1790|1810}}',
		'description_en': 'Half-length icon of Jesus Christ with the flaming Sacred Heart on his chest (circa 1790-1810). Collection of the Hrodna State Museum of the History of Religion.',
		'description_be': 'Абраз «Хрыстос з палаючым сэрцам» (каля 1790–1810): паясная выява Ісуса Хрыста з палаючым сэрцам на грудзях. Са збору Гродзенскага дзяржаўнага музея гісторыі рэлігіі.',
		'description_ru': 'Икона «Христос с пылающим сердцем» (ок. 1790–1810): поясное изображение Иисуса Христа с горящим сердцем на груди. Из собрания Гродненского государственного музея истории религии.',
		'categories': ('Icons in Belarus', '18th-century icons', '19th-century icons', 'Sacred Heart', 'Icons of Jesus Christ', 'Hrodna State Museum of the History of Religion'),
	},
	# --- C. National Historical Museum of the Republic of Belarus (4) ---
	{
		'slug': 'abraz-karanavanne-mac-bozhaji-2',
		'filename': 'Icon of the Coronation of the Virgin Mary, Belarusian school I (19th century) - National Historical Museum of Belarus.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': 'Belarusian-school icon of the Coronation of the Virgin Mary (19th century). Collection of the National Historical Museum of the Republic of Belarus.',
		'description_be': 'Абраз «Каранаванне Маці Божай» (XIX ст.), твор беларускай іканапіснай школы. З фондаў Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'description_ru': 'Икона «Коронование Богоматери» (XIX в.), произведение белорусской школы. Из фондов Национального исторического музея Республики Беларусь.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Coronation of the Virgin', 'National Historical Museum of Belarus'),
	},
	{
		'slug': 'abraz-karanavanne-mac-bozhaji-3',
		'filename': 'Icon of the Coronation of the Virgin Mary, Belarusian school II (19th century) - National Historical Museum of Belarus.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': 'Belarusian-school icon of the Coronation of the Virgin Mary (19th century, variant composition). Collection of the National Historical Museum of the Republic of Belarus.',
		'description_be': 'Абраз «Каранаванне Маці Божай» (XIX ст., варыянт кампазіцыі), твор беларускай школы. З фондаў Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'description_ru': 'Икона «Коронование Богоматери» (XIX в., вариант композиции), произведение белорусской школы. Из фондов Национального исторического музея Республики Беларусь.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Coronation of the Virgin', 'National Historical Museum of Belarus'),
	},
	{
		'slug': 'abraz-uspenne-mac-bozhaji-6',
		'filename': 'Icon of the Dormition of the Theotokos (1690-1710) - National Historical Museum of Belarus.jpg',
		'date_wikitext': '{{other date|between|1690|1710}}',
		'description_en': 'Turn-of-the-18th-century icon of the Dormition of the Theotokos (1690-1710). Collection of the National Historical Museum of the Republic of Belarus.',
		'description_be': 'Абраз «Успенне Маці Божай» (каля 1690–1710). З фондаў Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'description_ru': 'Икона «Успение Богоматери» (ок. 1690–1710). Из фондов Национального исторического музея Республики Беларусь.',
		'categories': ('Icons in Belarus', '17th-century icons', '18th-century icons', 'Icons of Virgin Mary', 'National Historical Museum of Belarus'),
	},
	{
		'slug': 'abraz-karanavanne-mac-bozhaji',
		'filename': 'Icon of the Coronation of the Virgin Mary (17th century) - National Historical Museum of Belarus.jpg',
		'date_wikitext': '{{other date|century|17}}',
		'description_en': '17th-century icon of the Coronation of the Virgin Mary. Collection of the National Historical Museum of the Republic of Belarus.',
		'description_be': 'Абраз «Каранаванне Маці Божай» (XVII ст.). З фондаў Нацыянальнага гістарычнага музея Рэспублікі Беларусь.',
		'description_ru': 'Икона «Коронация Богоматери» (XVII в.). Из фондов Национального исторического музея Республики Беларусь.',
		'categories': ('Icons in Belarus', '17th-century icons', '17th-century religious paintings', 'Coronation of the Virgin', 'National Historical Museum of Belarus'),
	},
	# --- D. National Polotsk Historical and Cultural Museum-Reserve (7) ---
	{
		'slug': 'abraz-mac-bozhaja-kazanskaja-33',
		'filename': 'Icon of Our Lady of Kazan (1780-1850) - Polotsk Museum-Reserve.jpg',
		'date_wikitext': '{{other date|between|1780|1850}}',
		'description_en': 'Half-length Orthodox icon of Our Lady of Kazan in a dark tunic with yellow ornament and red maphorion, with the Christ Child at her right (1780-1850). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Абраз «Маці Божая Казанская» (1780–1850): паясная выява Маці Божай з Дзіцем Ісусам справа. Са збору Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Икона «Богоматерь Казанская» (1780–1850): поясное изображение Богоматери с Младенцем Иисусом справа. Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Our Lady of Kazan', 'Icons of Virgin Mary', 'Polack'),
	},
	{
		'slug': 'abraz-mac-bozhaja-znamenne-12',
		'filename': 'Icon of Our Lady of the Sign with border saints (19th century) - Polotsk Museum-Reserve.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': 'Orthodox icon of Our Lady of the Sign (Theotokos Orans with Christ Emmanuel in a medallion on her chest), flanked in the lower margins by Archangel Gabriel and Venerable Eudokia (19th century). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Абраз «Маці Божая Знаменне» (XIX ст.) са Спасам Эмануілам на грудзях і выявамі святых на палях. Са збору Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Икона «Богоматерь Знамение» (XIX в.) со Спасом Эммануилом на груди и изображениями святых на полях. Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Theotokos of the Sign', 'Icons of Virgin Mary', 'Polack'),
	},
	{
		'slug': 'abraz-gaspodz-usedzjarzhicel-51',
		'filename': 'Icon of Christ Pantocrator with four border saints (19th century) - Polotsk Museum-Reserve.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': 'Half-length Orthodox icon of Christ Pantocrator in a red chiton and green himation holding an open Gospel book, with four border saints on the margins (19th century). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Абраз «Гасподзь Уседзяржыцель» (XIX ст.) з разгорнутым Евангеллем і чатырма святымі на палях. Са збору Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Икона «Господь Вседержитель» (XIX в.) с раскрытым Евангелием и четырьмя святыми на полях. Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Christ Pantocrator', 'Polack'),
	},
	{
		'slug': 'abraz-svjati-vjalkapakutnk-pancjalejiman',
		'filename': 'Icon of Saint Great Martyr Pantaleon (1870-1899) - Polotsk Museum-Reserve.jpg',
		'date_wikitext': '{{other date|between|1870|1899}}',
		'description_en': 'Half-length Orthodox icon of Saint Great Martyr Pantaleon holding a medical spoon and medicine box, with Christ appearing in the upper-left corner (1870-1899). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Абраз «Святы вялікапакутнік Панцялейман» (1870–1899) з ілжыцай і шкатулкай у руках. Са збору Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Икона «Святой великомученик Пантелеймон» (1870–1899) с лжицей и шкатулкой в руках. Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Pantaleon', 'Polack'),
	},
	{
		'slug': 'abraz-svjataja-efrasnnja-polackaja-2',
		'filename': 'Icon of Saint Euphrosyne of Polotsk (1870-1899) - Polotsk Museum-Reserve.jpg',
		'date_wikitext': '{{other date|between|1870|1899}}',
		'description_en': 'Full-length Orthodox icon of Saint Euphrosyne of Polotsk holding an eight-pointed cross and lily against monastery buildings, with two angels bearing a crown above her head (1870-1899). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Абраз «Святая Еўфрасіння Полацкая» (1870–1899): выява святой у поўны рост з васьміканцовым крыжом і лілеяй на фоне манастырскіх пабудоў, над галавой два анёлы з каронай. Са збору Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Икона «Святая Евфросиния Полоцкая» (1870–1899): изображение святой в полный рост с восьмиконечным крестом и лилией на фоне монастырских построек, над головой два ангела с короной. Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Predslava Sviatoslavna of Vitebsk', 'Polack'),
	},
	{
		'slug': 'abraz-uznjasenne-gaspodne',
		'filename': 'Icon of the Ascension of Christ (19th century) - Polotsk Museum-Reserve.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': 'Multi-figure Orthodox icon of the Ascension of Christ depicting Jesus ascending in a pink chiton and blue himation above the Virgin Mary and apostles (19th century). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Абраз «Узнясенне Гасподняе» (XIX ст.): шматфігурная кампазіцыя з выявай Ісуса Хрыста ў цэнтры. Са збору Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Икона «Вознесение Господне» (XIX в.): многофигурная композиция с изображением Иисуса Христа по центру. Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Ascension of Christ', 'Orthodox icons', 'Polack'),
	},
	{
		'slug': 'abraz-mac-bozhaja-kazanskaja-3',
		'filename': 'Icon of Our Lady of Kazan (1850-1899) - Polotsk Museum-Reserve.jpg',
		'date_wikitext': '{{other date|between|1850|1899}}',
		'description_en': 'Half-length Orthodox icon of Our Lady of Kazan in dark-green tunic and red maphorion turned three-quarters right toward the Christ Child (second half of the 19th century). Collection of the National Polotsk Historical and Cultural Museum-Reserve.',
		'description_be': 'Абраз «Маці Божая Казанская» (другая палова XIX ст.): паясная выява Маці Божай з Дзіцем Ісусам. Са збору Нацыянальнага Полацкага гісторыка-культурнага музея-запаведніка.',
		'description_ru': 'Икона «Богоматерь Казанская» (вторая половина XIX в.): поясное изображение Богоматери с Младенцем Иисусом. Из собрания Национального Полоцкого историко-культурного музея-заповедника.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Our Lady of Kazan', 'Icons of Virgin Mary', 'Polack'),
	},
	# --- E. Gomel Palace and Park Ensemble (15) ---
	{
		'slug': 'ikona-mineja-prazdnichnaja',
		'filename': 'Festal Menaion icon (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox Festal Menaion icon transferred to the museum in 1995. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Мінея святочная» (XIX ст.). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Минея праздничная» (XIX в.). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Menaion', 'Orthodox icons', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-mineja-nojabr',
		'filename': 'November Menaion icon (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox Menaion icon for November transferred to the museum in 1999. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Мінея. Лістапад» (XIX ст.). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Минея. Ноябрь» (XIX в.). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Menaion', 'Orthodox icons', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-trehchastnaja-2',
		'filename': 'Three-part Orthodox icon (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century three-part (tripartite) Orthodox devotional icon. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Трохчасткавы абраз (XIX ст.). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона трехчастная (XIX в.). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Orthodox icons', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-georgiji-pobedonosec-7',
		'filename': 'Icon of Saint George the Victorious from Gomel (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of Saint George the Victorious formerly kept in Gomel. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Георгій Пераможца» (XIX ст.), бытаваў у Гомелі. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Георгий Победоносец» (XIX в.), бытовала в Гомеле. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint George', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-bogomater-troeruchica-3',
		'filename': 'Icon of the Three-handed Theotokos Trojerucica (1881-1899) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1881|1899}}',
		'description_en': 'Late 19th-century Orthodox icon of the Three-handed Theotokos (Trojeručica) (1881-1899). Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Маці Божая Траяручыца» (1881–1899). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Богоматерь Троеручица» (1881–1899). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Orthodox icons', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-voskresenie',
		'filename': 'Icon of the Resurrection of Christ (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of the Resurrection of Christ (Descent into Hell). Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Уваскрэсенне Хрыстова» (XIX ст.). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Воскресение» (XIX в.). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Resurrection of Christ in art', 'Orthodox icons', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-bogomater-znamenie-2',
		'filename': 'Icon of Our Lady of the Sign (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of Our Lady of the Sign (Theotokos Znamenie). Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз Маці Божай «Знаменне» (XIX ст.). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона Богоматерь «Знамение» (XIX в.). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Theotokos of the Sign', 'Icons of Virgin Mary', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-chudo-georgija-o-zmie-23',
		'filename': 'Icon of the Miracle of Saint George and the Dragon (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of the Miracle of Saint George and the Dragon. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Цуд Георгія аб змеі» (XIX ст.). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Чудо Георгия о змие» (XIX в.). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint George', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-bogomater-zhivonosniji-istochnik-2',
		'filename': 'Icon of the Theotokos Life-Giving Font (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of the Theotokos "Life-Giving Font". Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз Маці Божай «Жываносная крыніца» (XIX ст.). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона Богоматерь «Живоносный источник» (XIX в.). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Life-Giving Font', 'Icons of Virgin Mary', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-nikolaji-chudotvorec',
		'filename': 'Icon of Saint Nicholas the Wonderworker from Chachersk (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of Saint Nicholas the Wonderworker originating from Chachersk, Gomel Region. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Мікалай Цудатворац» (XIX ст.), паходзіць з г. Чачэрск Гомельскай вобласці. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Николай Чудотворец» (XIX в.), бытовала в г. Чечерск Гомельской области. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Nicholas', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-georgiji-pobedonosec-9',
		'filename': 'Icon of Saint George the Victorious from Gomel Region (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of Saint George the Victorious originating from Gomel Region. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Георгій Пераможца» (XIX ст.), бытаваў на тэрыторыі Гомельскай вобласці. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Георгий Победоносец» (XIX в.), бытовала на территории Гомельской области. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint George', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-bogomater-3',
		'filename': 'Icon of the Theotokos from Vetka District (19th century) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|century|19}}',
		'description_en': '19th-century Orthodox icon of the Theotokos originating from Vetka District, Gomel Region. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Маці Божая» (XIX ст.), паходзіць з Веткаўскага раёна Гомельскай вобласці. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Богоматерь» (XIX в.), бытовала в Ветковском районе Гомельской области. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Orthodox icons', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-voskresenie-iisusa-hrista',
		'filename': 'Icon of the Resurrection of Jesus Christ from Gomel (1850-1901) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1850|1901}}',
		'description_en': 'Late 19th-century Orthodox icon of the Resurrection of Jesus Christ formerly kept in Gomel (1850-1901). Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Уваскрасенне Ісуса Хрыста» (1850–1901), бытаваў у Гомелі. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Воскресение Иисуса Христа» (1850–1901), бытовала в Гомеле. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Resurrection of Christ in art', 'Orthodox icons', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-bogomater-troeruchica-2',
		'filename': 'Icon of the Three-handed Theotokos from Buda-Kashalyova District (1850-1899) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1850|1899}}',
		'description_en': 'Second half of the 19th-century Orthodox icon of the Three-handed Theotokos (Trojeručica) originating from Buda-Kashalyova District, Gomel Region. Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Маці Божая Траяручыца» (1850–1899), паходзіць з Буда-Кашалёўскага раёна Гомельскай вобласці. Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Богоматерь Троеручица» (1850–1899), бытовала в Буда-Кошелевском районе Гомельской области. Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Virgin Mary', 'Orthodox icons', 'Gomel Palace complex'),
	},
	{
		'slug': 'ikona-svjatoji-nikolaji-19',
		'filename': 'Icon of Saint Nicholas (1891-1899) - Gomel Palace and Park Ensemble.jpg',
		'date_wikitext': '{{other date|between|1891|1899}}',
		'description_en': 'Late 19th-century Orthodox icon of Saint Nicholas (1891-1899). Collection of the Gomel Palace and Park Ensemble.',
		'description_be': 'Абраз «Святы Мікалай» (1891–1899). Са збору Гомельскага палацава-паркавага ансамбля.',
		'description_ru': 'Икона «Святой Николай» (1891–1899). Из собрания Гомельского дворцово-паркового ансамбля.',
		'categories': ('Icons in Belarus', '19th-century icons', 'Icons of Saint Nicholas', 'Gomel Palace complex'),
	},
]


def main() -> None:
	'''Upload all 51 verified Batch 11 icons to Commons and audit categories.'''
	os.environ['PYWIKIBOT_DIR'] = DEFAULT_PYWIKIBOT_DIR
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	base_dir = Path('downloads/batch11')
	receipts_path = Path('batch11_receipts.json')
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
			author_death_years={},
			allow_anonymous_override=False,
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
			author_wikitext='{{unknown|artist}}',
			date_wikitext=spec['date_wikitext'],
			categories=spec['categories'],
			image_url=rec.image_urls[0],
			use_artwork_template=True,
		)

		summary = f'Upload public domain Belarusian museum icon from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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

	print(f'BATCH 11 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
