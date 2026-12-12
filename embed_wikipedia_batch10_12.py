'''Embed verified Batch 10-16 Wikimedia Commons uploads into directly relevant Wikipedia articles.

Adds archival documents, icons, historic maps/prints, pre-1906 photographs,
paintings, manuscripts, and postcards to 27 Belarusian and Russian Wikipedia
articles (15 of which previously had zero images).
'''

import os
import time
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR


EDITS: list[dict[str, Any]] = [
	{
		'lang': 'be',
		'title': 'Пінскі павет (Вялікае Княства Літоўскае)',
		'check': 'Court summons to Samuel Orda',
		'anchor': '== Літаратура ==',
		'position': 'before',
		'insert': (
			'== Дакументы з актавых кніг Пінскага павета ==\n'
			'<gallery>\n'
			'File:Court summons to Samuel Orda on complaint of Pinsk nobleman Stanislaw Szyrma (1615) - Pinsk Museum.jpg|Судовая позва Самуэлю Ордзе па скарзе пінскага шляхціца Станіслава Шырмы (1615)\n'
			'File:Decree of the Pinsk City Council on property dispute (1665) - Pinsk Museum.jpg|Выпіс з бургамістарскіх і ратманскіх кніг г. Пінска (1665)\n'
			'File:Pinsk County court extract granting Khleby estate to scribe Hryhory Szyrma (1677) - Pinsk Museum.jpg|Выпіс з актавых кніг Пінскага павета пісару Рыгору Шырму (1677)\n'
			'</gallery>\n\n'
		),
		'summary': 'Дададзена галерэя архіўных дакументаў Пінскага павета XVII ст. (зборы Музея Беларускага Палесся)',
	},
	{
		'lang': 'ru',
		'title': 'Музей Белорусского Полесья',
		'check': 'Royal charter of King Stanislaw August Poniatowski',
		'anchor': '== Примечания ==',
		'position': 'before',
		'insert': (
			'== Избранные архивные экспонаты ==\n'
			'<gallery>\n'
			'File:Royal charter of King Stanislaw August Poniatowski appointing Zenon Wyslouch Stolnik of Brest (1788) - Pinsk Museum.jpg|Королевская грамота Станислава Августа Понятовского (1788)\n'
			'File:Court summons to Samuel Orda on complaint of Pinsk nobleman Stanislaw Szyrma (1615) - Pinsk Museum.jpg|Судебная повестка Самуэлю Орде по жалобе пинского шляхтича Станислава Ширмы (1615)\n'
			'File:Decree of the Pinsk City Council on property dispute (1665) - Pinsk Museum.jpg|Выпись из бургомистрских и ратманских книг Пинска (1665)\n'
			'</gallery>\n\n'
		),
		'summary': 'Добавлена галерея исторических документов XVII—XVIII вв. из собрания музея',
	},
	{
		'lang': 'ru',
		'title': 'Гродненский государственный музей истории религии',
		'check': 'Icon of Saint John the Evangelist (1701-1710)',
		'anchor': '== Достижения ==',
		'position': 'before',
		'insert': (
			'== Избранные памятники сакрального искусства из собрания ==\n'
			'<gallery>\n'
			'File:Icon of Saint John the Evangelist (1701-1710) - Hrodna Museum of the History of Religion.jpg|Икона «Святой Иоанн Богослов» (1701—1710)\n'
			'File:Hiliary Khayetski - Holy Family (17th century) - Hrodna Museum of the History of Religion.jpg|Иларий Хаецкий. «Святое семейство» (XVII в.)\n'
			'File:Icon of the Kiss of Judas donated by Vasily Stankevich (1871) - Hrodna Museum of the History of Religion.jpg|Икона «Поцелуй Иуды» с вкладной надписью 1871 г.\n'
			'File:Icon of the Virgin and Child with Saint Anne (19th century) - Hrodna Museum of the History of Religion.jpg|Икона «Святая Родня» (XIX в.)\n'
			'</gallery>\n\n'
		),
		'summary': 'Добавлена галерея икон XVII—XIX вв. из собрания музея',
	},
	{
		'lang': 'be',
		'title': 'Гродзенскі дзяржаўны музей гісторыі рэлігіі',
		'check': 'Icon of Saint John the Evangelist (1701-1710)',
		'anchor': '== Час працы ==',
		'position': 'before',
		'insert': (
			'<gallery>\n'
			'File:Icon of Saint John the Evangelist (1701-1710) - Hrodna Museum of the History of Religion.jpg|Абраз «Святы Іаан Багаслоў» (1701—1710)\n'
			'File:Hiliary Khayetski - Holy Family (17th century) - Hrodna Museum of the History of Religion.jpg|Іларый Хаецкі. «Святая сям’я» (XVII ст.)\n'
			'File:Icon of the Kiss of Judas donated by Vasily Stankevich (1871) - Hrodna Museum of the History of Religion.jpg|Абраз «Пацалунак Іуды» (1871)\n'
			'File:Icon of the Virgin and Child with Saint Anne (19th century) - Hrodna Museum of the History of Religion.jpg|Абраз «Святая Радня» (XIX ст.)\n'
			'</gallery>\n\n'
		),
		'summary': 'Дададзена галерэя абразоў XVII—XIX стст. са збору музея',
	},
	{
		'lang': 'ru',
		'title': 'Ветковский музей старообрядчества и белорусских традиций имени Ф. Г. Шклярова',
		'check': 'Icon of the Intercession of the Theotokos from Borba village',
		'anchor': '== Награды ==',
		'position': 'before',
		'insert': (
			'<gallery>\n'
			'File:Icon of the Intercession of the Theotokos from Borba village (18th century) - Vetka Museum.jpg|Икона «Покров Пресвятой Богородицы» из д. Борьба (XVIII в.)\n'
			'File:Icon of the Old Testament Trinity (1790-1810) - Vetka Museum.jpg|Икона «Троица ветхозаветная» (ок. 1790—1810)\n'
			'File:Icon of Saint George and the Dragon (19th century) - Vetka Museum.jpg|Икона «Чудо Георгия о змие» (XIX в.)\n'
			'File:Icon of the Apparition of Saints Boris and Gleb to Alexander Nevsky (19th century) - Vetka Museum.jpg|Икона «Чудо явления святых Бориса и Глеба» (XIX в.)\n'
			'</gallery>\n\n'
		),
		'summary': 'Добавлена галерея старообрядческих икон XVIII—XIX вв. из собрания музея',
	},
	{
		'lang': 'be',
		'title': 'Антоні Вільгельм Радзівіл',
		'check': 'French autograph letter signed by Prince Antoni Wilhelm Radziwill',
		'anchor': '== Біяграфія ==',
		'position': 'after',
		'insert': '\n[[Файл:French autograph letter signed by Prince Antoni Wilhelm Radziwill (1877) - Nesvizh Museum-Reserve.jpg|міні|Аўтограф ліста князя Антонія Вільгельма Радзівіла на французскай мове (1877). [[Нацыянальны гісторыка-культурны музей-запаведнік «Нясвіж»]]]]',
		'summary': 'Дададзены аўтограф ліста Антонія Вільгельма Радзівіла (1877) са збору музея-запаведніка «Нясвіж»',
	},
	{
		'lang': 'be',
		'title': 'Наваельня',
		'check': 'Manuscript fire-planning cadastral map of Navayelnya town',
		'anchor': '=== Расійская імперыя ===',
		'position': 'after',
		'insert': '\n[[Файл:Manuscript fire-planning cadastral map of Navayelnya town, Slonim County (1895) - Dziatlava Museum.jpg|міні|Рукапісны план мястэчка Наваельня (1895). [[Дзятлаўскі дзяржаўны гісторыка-краязнаўчы музей]]]]',
		'summary': 'Дададзены гістарычны рукапісны план мястэчка Наваельня 1895 года',
	},
	{
		'lang': 'be',
		'title': 'Дзятлаўскі дзяржаўны гісторыка-краязнаўчы музей',
		'check': 'Manuscript fire-planning cadastral map of Navayelnya town',
		'anchor': '== Літаратура ==',
		'position': 'before',
		'insert': (
			'<gallery>\n'
			'File:Manuscript fire-planning cadastral map of Navayelnya town, Slonim County (1895) - Dziatlava Museum.jpg|План мястэчка Наваельня (1895) са збору музея\n'
			'File:Manuscript village plan of Petrashi, Dziatlava area (1893) - Dziatlava Museum.jpg|План вёскі Петрашы (1893) са збору музея\n'
			'</gallery>\n'
		),
		'summary': 'Дададзены гістарычныя планы XIX ст. са збору музея',
	},
	{
		'lang': 'be',
		'title': 'Палубачкі',
		'check': 'Manuscript village plan of Palubachki',
		'anchor': '== Крыніцы ==',
		'position': 'before',
		'insert': '[[Файл:Manuscript village plan of Palubachki, Dziatlava area (1895) - Dziatlava Museum.jpg|міні|Рукапісны план вёскі Палубачкі (1895). Дзятлаўскі краязнаўчы музей]]\n',
		'summary': 'Дададзены гістарычны план вёскі Палубачкі 1895 года',
	},
	{
		'lang': 'be',
		'title': 'Рэпкі (Дзятлаўскі раён)',
		'check': 'Manuscript village plan of Repki',
		'anchor': '== Крыніцы ==',
		'position': 'before',
		'insert': '[[Файл:Manuscript village plan of Repki, Dziatlava area (1893) - Dziatlava Museum.jpg|міні|Рукапісны план вёскі Рэпкі (1893). Дзятлаўскі краязнаўчы музей]]\n',
		'summary': 'Дададзены гістарычны план вёскі Рэпкі 1893 года',
	},
	{
		'lang': 'be',
		'title': 'Ведравічы',
		'check': 'Manuscript village plan of Vedravichy',
		'anchor': '== Назва ==',
		'position': 'before',
		'insert': '[[Файл:Manuscript village plan of Vedravichy, Dziatlava area (1895) - Dziatlava Museum.jpg|міні|Рукапісны план вёскі Ведравічы (1895). Дзятлаўскі краязнаўчы музей]]\n\n',
		'summary': 'Дададзены гістарычны план вёскі Ведравічы 1895 года',
	},
	{
		'lang': 'be',
		'title': 'Літаварцы',
		'check': 'Manuscript village plan of Litavartsy',
		'anchor': '== Крыніцы ==',
		'position': 'before',
		'insert': '[[Файл:Manuscript village plan of Litavartsy, Dziatlava area (1895) - Dziatlava Museum.jpg|міні|Рукапісны план вёскі Літаварцы (1895). Дзятлаўскі краязнаўчы музей]]\n\n',
		'summary': 'Дададзены гістарычны план вёскі Літаварцы 1895 года',
	},
	{
		'lang': 'be',
		'title': 'Абелькавічы',
		'check': 'Manuscript village plan of Abelkavichy',
		'anchor': '== Назва ==',
		'position': 'before',
		'insert': '[[Файл:Manuscript village plan of Abelkavichy, Dziatlava area (1893) - Dziatlava Museum.jpg|міні|Рукапісны план вёскі Абелькавічы (1893). Дзятлаўскі краязнаўчы музей]]\n\n',
		'summary': 'Дададзены гістарычны план вёскі Абелькавічы 1893 года',
	},
	{
		'lang': 'ru',
		'title': 'Первое сражение под Полоцком',
		'check': 'Battle of Polotsk, 6 August 1812',
		'anchor': '=== Сражение 18 августа ===',
		'position': 'after',
		'insert': '\n[[Файл:Battle of Polotsk, 6 August 1812 (19th-century print) - Vawkavysk Bagration Museum.jpg|мини|«Полоцк 6 августа 1812 года» (по старому стилю), гравюра XIX века. Волковысский военно-исторический музей имени П. И. Багратиона]]',
		'summary': 'Добавлена гравюра XIX века «Полоцк 6 августа 1812 года» из Волковысского музея им. П. И. Багратиона',
	},
	{
		'lang': 'be',
		'title': 'Баранавіцкі краязнаўчы музей',
		'check': 'Baranavichy Volunteer Fire Brigade group portrait',
		'anchor': '== Кіраўніцтва ==',
		'position': 'before',
		'insert': (
			'<gallery>\n'
			'File:Baranavichy Volunteer Fire Brigade group portrait by G. F. Baron studio (1894) - Baranavichy Museum.jpg|Члены Добраахвотнай пажарнай дружыны Баранавічаў (1894, фотаатэлье Г. Ф. Барона)\n'
			'File:Manuscript cadastral plan of Hrudy farmstead, Novogrudok County, Princess S. I. Dolgorukova estate (1895) - Baranavichy Museum.jpg|Рукапісны план фальварка Груды Навагрудскага павета (1895)\n'
			'File:Military service record of Staff Captain S. O. Venzhik (4 March 1897) - Baranavichy Museum.jpg|Паслужны спіс штабс-капітана С. В. Венжыка (1897)\n'
			'</gallery>\n\n'
		),
		'summary': 'Дададзена галерэя архіўных экспанатаў XIX ст. са збору музея',
	},
	{
		'lang': 'be',
		'title': 'Гудзевіцкі дзяржаўны літаратурна-краязнаўчы музей',
		'check': 'Franciszak Bahushevich late 19th-century original cabinet photograph',
		'anchor': '== Гл. таксама ==',
		'position': 'before',
		'insert': '[[Файл:Franciszak Bahushevich late 19th-century original cabinet photograph - Hudzevichy Museum.jpg|міні|Арыгінальны фотаздымак [[Францішак Багушэвіч|Францішка Багушэвіча]] канца XIX ст. са збору музея]]\n\n',
		'summary': 'Дададзены арыгінальны фотаздымак Францішка Багушэвіча канца XIX ст. са збору музея',
	},
	{
		'lang': 'be',
		'title': 'Магілёўскі абласны мастацкі музей імя Паўла Масленікава',
		'check': 'Yehuda Pen - Portrait of a Young Man (1900)',
		'anchor': '== У культуры ==',
		'position': 'before',
		'insert': (
			'<gallery>\n'
			'File:Yehuda Pen - Portrait of a Young Man (1900) - Mogilev Regional Art Museum.jpg|[[Юдаль Пэн]]. «Партрэт маладога чалавека» (1900)\n'
			'File:Icon of Our Lady of Belynichi (18th century) - Mogilev Regional Art Museum.jpg|Абраз «Маці Божая Бялыніцкая» (XVIII ст.)\n'
			'File:Icon of the Last Supper (19th century) - Mogilev Regional Art Museum.jpg|Абраз «Тайная вячэра» (XIX ст.)\n'
			'</gallery>\n\n'
		),
		'summary': 'Дададзена галерэя твораў XVIII—XIX стст. са збору музея',
	},
	{
		'lang': 'be',
		'title': 'Заслаўе (музей-запаведнік)',
		'check': 'Folk icon of Saint Nicholas with floral medallions',
		'anchor': '== Спасылкі ==',
		'position': 'before',
		'insert': (
			'== Экспанаты са збору ==\n'
			'<gallery>\n'
			'File:Folk icon of Saint Nicholas with floral medallions (1850-1900) - Zaslawye Museum-Reserve.jpg|Народны абраз «Святы Мікола» (другая палова XIX ст.)\n'
			'File:Icon of the Resurrection of Christ surrounded by 26 liturgical feasts (1880-1899) - Zaslawye Museum-Reserve.jpg|Абраз «Уваскрэсенне з 26 святамі» (1880—1899)\n'
			'File:Icon of Saint Matthew the Evangelist with floral arch (1850-1860) - Zaslawye Museum-Reserve.jpg|Абраз «Святы Матфей» (1850—1860)\n'
			'</gallery>\n\n'
		),
		'summary': 'Дададзена галерэя беларускіх абразоў XIX ст. са збору музея-запаведніка',
	},
	{
		'lang': 'ru',
		'title': 'Заславль (музей-заповедник)',
		'check': 'Folk icon of Saint Nicholas with floral medallions',
		'anchor': '== Контакты ==',
		'position': 'before',
		'insert': (
			'== Избранные экспонаты из собрания ==\n'
			'<gallery>\n'
			'File:Folk icon of Saint Nicholas with floral medallions (1850-1900) - Zaslawye Museum-Reserve.jpg|Народная икона «Святой Николай» (вторая половина XIX в.)\n'
			'File:Icon of the Resurrection of Christ surrounded by 26 liturgical feasts (1880-1899) - Zaslawye Museum-Reserve.jpg|Икона «Воскресение с 26 праздниками» (1880—1899)\n'
			'File:Icon of Saint Matthew the Evangelist with floral arch (1850-1860) - Zaslawye Museum-Reserve.jpg|Икона «Святой Матфей» (1850—1860)\n'
			'</gallery>\n\n'
		),
		'summary': 'Добавлена галерея икон XIX века из собрания музея-заповедника',
	},
	{
		'lang': 'ru',
		'title': 'Белыничская икона Божией Матери',
		'check': 'Icon of Our Lady of Belynichi (18th century)',
		'anchor': '== Литература ==',
		'position': 'before',
		'insert': '[[Файл:Icon of Our Lady of Belynichi (18th century) - Mogilev Regional Art Museum.jpg|мини|Икона «Богоматерь Белыничская» (XVIII век). [[Могилёвский областной художественный музей имени П. В. Масленикова]]]]\n\n',
		'summary': 'Добавлено изображение Белыничской иконы XVIII века из Могилёвского областного художественного музея',
	},
	{
		'lang': 'be',
		'title': 'Міхал Фрыдэрык Чартарыйскі',
		'check': 'Autograph letter of Grand Chancellor Prince Michal Fryderyk Czartoryski',
		'anchor': '== Біяграфічныя звесткі ==',
		'position': 'after',
		'insert': '\n[[Файл:Autograph letter of Grand Chancellor Prince Michal Fryderyk Czartoryski to Jozef Holynski from Wolczyn (18 January 1762) - Krychaw Museum.jpg|міні|Аўтограф ліста Міхала Фрыдэрыка Чартарыйскага з Воўчына да Юзафа Галынскага (18 студзеня 1762). Гістарычны музей г. Крычава]]',
		'summary': 'Дададзены аўтограф ліста Міхала Фрыдэрыка Чартарыйскага 1762 года з Гістарычнага музея г. Крычава',
	},
	{
		'lang': 'be',
		'title': 'Кобрынская эканомія',
		'check': 'Revenue calculation sheet of the Kobryn Royal Economy estates',
		'anchor': '== Літаратура ==',
		'position': 'before',
		'insert': '[[Файл:Revenue calculation sheet of the Kobryn Royal Economy estates (1796-1799) - Kobryn Suvorov Museum.jpg|міні|Рукапісная ведамасць ключоў, фальваркаў і вёсак Кобрынскай эканоміі (1796—1799). [[Кобрынскі ваенна-гістарычны музей імя А. В. Суворава]]]]\n\n',
		'summary': 'Дададзена рукапісная ведамасць Кобрынскай эканоміі 1796—1799 гг.',
	},
	{
		'lang': 'ru',
		'title': 'Кобринская экономия',
		'check': 'Revenue calculation sheet of the Kobryn Royal Economy estates',
		'anchor': '== Административное деление и хозяйство ==',
		'position': 'after',
		'insert': '\n[[Файл:Revenue calculation sheet of the Kobryn Royal Economy estates (1796-1799) - Kobryn Suvorov Museum.jpg|мини|Рукописная ведомость ключей, фольварков и деревень Кобринской экономии (1796—1799). [[Музей Суворова (Кобрин)|Кобринский музей им. А. В. Суворова]]]]',
		'summary': 'Добавлена рукописная ведомость Кобринской экономии 1796—1799 гг.',
	},
	{
		'lang': 'be',
		'title': 'Крычаўскі раённы краязнаўчы музей',
		'check': 'Autograph letter of Grand Chancellor Prince Michal Fryderyk Czartoryski',
		'anchor': '{{Бібліяінфармацыя}}',
		'position': 'before',
		'insert': (
			'\n<gallery>\n'
			'File:Autograph letter of Grand Chancellor Prince Michal Fryderyk Czartoryski to Jozef Holynski from Wolczyn (18 January 1762) - Krychaw Museum.jpg|Ліст канцлера Міхала Фрыдэрыка Чартарыйскага (1762)\n'
			'File:Polish manuscript letter by Onufry Menzynski from the Krychaw archival hoard (17 March 1719) - Krychaw Museum.jpg|Ліст Ануфрыя Мянжынскага (1719) — найстарэйшы дакумент крычаўскага скарбу\n'
			'File:Letter with wax seal from the Mstsislaw Carmelite Monastery to Jan and Barbara Holynski (4 June 1795) - Krychaw Museum.jpg|Ліст з Мсціслаўскага кляштара кармелітаў (1795)\n'
			'</gallery>\n'
		),
		'summary': 'Дададзена галерэя архіўных дакументаў XVIII ст. са збору музея',
	},
	{
		'lang': 'ru',
		'title': 'Музей Суворова (Кобрин)',
		'check': 'Autograph letter of Alexander Suvorov addressed to Matveyevich',
		'anchor': '== Награды ==',
		'position': 'before',
		'insert': (
			'<gallery>\n'
			'File:Autograph letter of Alexander Suvorov addressed to Matveyevich (1785) - Kobryn Suvorov Museum.jpg|Автограф письма А. В. Суворова (1785)\n'
			'File:Revenue calculation sheet of the Kobryn Royal Economy estates (1796-1799) - Kobryn Suvorov Museum.jpg|Ведомость доходов Кобринской экономии (1796—1799)\n'
			'File:French Republic 50 livres assignat banknote, series 4295 No. 769 (1792) - Kobryn Suvorov Museum.jpg|Французский ассигнат 50 ливров (1792)\n'
			'</gallery>\n\n'
		),
		'summary': 'Добавлена галерея исторических экспонатов XVIII века из собрания музея',
	},
	{
		'lang': 'be',
		'title': 'Брэст-Цэнтральны',
		'check': 'Brest-Litovsk Central Railway Station postcard (1901-1905)',
		'anchor': '== Спасылкі ==',
		'position': 'before',
		'insert': '[[Файл:Brest-Litovsk Central Railway Station postcard (1901-1905) - Brest Regional Museum.jpg|міні|Паштоўка «Брэст-Літоўск. Цэнтральны вакзал» (1901—1905). Брэсцкі абласны краязнаўчы музей]]\n\n',
		'summary': 'Дададзена гістарычная паштоўка пачатку XX ст. з выявай Брэст-Літоўскага цэнтральнага вакзала',
	},
	{
		'lang': 'be',
		'title': 'Музей гісторыі горада Брэста',
		'check': 'Extract from the court act books of the Brest Starostwo (1638)',
		'anchor': '== Спасылкі ==',
		'position': 'before',
		'insert': (
			'== Архіўныя дакументы са збору ==\n'
			'<gallery>\n'
			'File:Extract from the court act books of the Brest Starostwo (1638) - Museum of the History of Brest.jpg|Выпіс з кнігі актаў Берасцейскага староства (1638)\n'
			'File:Extract from the Brest Land Court protocol on Borshchevo estate for Jan Ostaniewicz (18 August 1779) - Museum of the History of Brest.jpg|Выпіс з пратакола Брэсцкага земскага ваяводства (1779)\n'
			'File:1780 certified copy of a 1696 land sale deed in Brest Voivodeship - Museum of the History of Brest.jpg|Копія 1780 г. акта 1696 г. аб куплі-продажы зямлі ў Берасцейскім ваяводстве\n'
			'</gallery>\n\n'
		),
		'summary': 'Дададзена галерэя архіўных дакументаў XVII—XVIII стст. са збору музея',
	},
]


def main() -> None:
	'''Apply idempotent Wikipedia embeds for Batches 10-12.'''
	os.environ['PYWIKIBOT_DIR'] = DEFAULT_PYWIKIBOT_DIR
	import pywikibot

	sites: dict[str, Any] = {}
	updated = 0
	for item in EDITS:
		lang = item['lang']
		if lang not in sites:
			sites[lang] = pywikibot.Site(lang, 'wikipedia')
			sites[lang].login()
		page = pywikibot.Page(sites[lang], item['title'])
		if page.isRedirectPage():
			page = page.getRedirectTarget()
		if not page.exists():
			print(f'SKIP missing: {lang}:{item["title"]}', flush=True)
			continue
		text = page.text
		if item['check'] in text:
			print(f'ALREADY embedded: {lang}:{page.title()}', flush=True)
			continue
		anchor = item['anchor']
		if anchor not in text:
			print(f'ANCHOR NOT FOUND in {lang}:{page.title()}: {anchor!r}', flush=True)
			continue
		if item['position'] == 'before':
			new_text = text.replace(anchor, item['insert'] + anchor, 1)
		else:
			new_text = text.replace(anchor, anchor + item['insert'], 1)
		page.text = new_text
		page.save(summary=item['summary'], minor=False)
		updated += 1
		print(f'UPDATED {lang}:{page.title()}', flush=True)
		time.sleep(1.5)
	print(f'DONE: updated {updated}/{len(EDITS)} Wikipedia articles', flush=True)


if __name__ == '__main__':
	main()
