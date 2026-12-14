'''Upload Batch 54 (67 visually verified flat 2D early prints and historical books, 1558-1926, from dkmf.by).

Covers:
- 16th-18th century flat overhead book spreads and title pages: 1558 Aldus Manutius Venice
  edition of Girolamo Falletti "Orationes XII" (Polotsk Museum-Reserve), 1574 Ivan Fedorov
  Lviv "Apostol" (Vetka Museum), 1580-1705 Cyrillic early prints (incl. 1920px 1609 "Mineya"
  and 1633 Hrodna "Apostol"), 1595 & 1694 Statutes of the Grand Duchy of Lithuania, 1762 & 1764
  Nesvizh Radziwill Jesuit Press Latin imprints, 1785 Edinburgh "The Spectator", 1786 Mir Castle
  crucifixion engraving spread, and 1799 Suvorov campaign frontispiece.
- 19th-century historical editions: 1806 polychrome illuminated Old Believer "Pomorskie otvety",
  1815 St. Petersburg War of 1812 history, 1828-1860 lifetime and early editions of Adam Mickiewicz
  (Navahrudak Museum), 1829 Voltaire, 1882-1884 Jozef Ignacy Kraszewski, 1886-1900 "Slownik
  geograficzny Krolestwa Polskiego" Vols. VII, VIII, IX & XV, 1896-1898 Henryk Sienkiewicz,
  1897 Leo Tolstoy, 1898 Eliza Orzeszkowa "Iskry".
- Early 20th-century landmark editions (1900-1926): 1900 Haacke/Kuhnert color lithograph spread,
  1902 Arabic Quran (Iwye Museum of National Cultures), 1910 Yanka Kupala "Adviechnaya Piesnia"
  first edition (St. Petersburg), 1917 Franciszak Bahuszewicz "Smyk Bielaruski" (Wilno),
  1925 Yakub Kolas "Symon-Muzyka" first edition with Jazep Drazdovich cover (Minsk), and
  1926 Vatslaw Lastowski "Historyia Bielaruskaj (Kryuskaj) Knihi" (Kaunas).

Supports `--dry-run`, SHA-1 deduplication, incremental receipts in `batch54_receipts.json`,
and a post-upload live Commons audit.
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
	DKMF_COMMON_CATEGORY,
	build_commons_wikitext,
	check_commons_sha1,
	upload_to_commons,
)
from dkmf_client import parse_exhibit_json
import rights


ITEMS: list[dict[str, Any]] = [
	# --- 1. 16th-17th Century Early Prints (19) ---
	{
		'idx': 1,
		'filename': 'Girolamo Falletti - Orationes XII (Venice, Aldus Manutius, 1558) title page spread - Polotsk Museum-Reserve.jpg',
		'description_en': 'Title page spread of Girolamo Falletti\'s "Orationes XII" printed in Venice in 1558 by the Aldine Press with the anchor-and-dolphin printer\'s device and Fürstensteiner Bibliothek stamp (Polotsk National Historical and Cultural Museum-Reserve).',
		'categories': ('Aldine Press', '16th-century books', 'Latin-language books', 'Polotsk'),
		'rights_kwargs': {'author_death_year': 1564},
	},
	{
		'idx': 2,
		'filename': 'Ivan Fedorov - Lviv Apostol (1574) Saint Luke woodcut and opening spread - Vetka Museum.jpg',
		'description_en': 'Open spread of Ivan Fedorov\'s 1574 Lviv "Apostol" showing the full-page woodcut of Saint Luke the Evangelist and the rubricated headpiece opening the Acts of the Apostles (Vetka Museum of Old Believers and Belarusian Traditions).',
		'categories': ('Ivan Fyodorov', 'Apostol (book)', '16th-century books', 'Church Slavonic-language books'),
		'rights_kwargs': {'author_death_year': 1583},
	},
	{
		'idx': 3,
		'filename': 'Evangelie uchitelnoe printed by Vasily Mikhailovich (1580) open spread - Vetka Museum.jpg',
		'description_en': 'Open spread of the 1580 Church Slavonic "Evangelie uchitelnoe" (Teaching Gospel) printed by Vasily Mikhailovich in the Polish-Lithuanian Commonwealth (Vetka Museum of Old Believers and Belarusian Traditions).',
		'categories': ('16th-century books', 'Church Slavonic-language books', 'Gospels'),
		'rights_kwargs': {'author_death_year': 1600},
	},
	{
		'idx': 4,
		'filename': 'Andronik Nevezha - Triod tsvetnaya (Moscow, 1591) decorated headpiece spread - Vetka Museum.jpg',
		'description_en': 'Open spread with ornamental woodcut headpiece from the 1591 Moscow "Triod tsvetnaya" (Flowery Triodion) printed by Andronik Timofeev Nevezha (Vetka Museum of Old Believers and Belarusian Traditions).',
		'categories': ('16th-century books', 'Church Slavonic-language books', 'Old Believers'),
		'rights_kwargs': {'author_death_year': 1602},
	},
	{
		'idx': 5,
		'filename': 'Andronik Nevezha - Triod tsvetnaya (Moscow, 1591) rubricated text spread - Vetka Museum.jpg',
		'description_en': 'Two-color rubricated text spread from the 1591 Moscow "Triod tsvetnaya" printed by Andronik Timofeev Nevezha (Vetka Museum of Old Believers and Belarusian Traditions).',
		'categories': ('16th-century books', 'Church Slavonic-language books', 'Old Believers'),
		'rights_kwargs': {'author_death_year': 1602},
	},
	{
		'idx': 7,
		'filename': 'Church Slavonic Apostol (1592) open spread - Vetka Museum.jpg',
		'description_en': 'Open spread of a 1592 Church Slavonic "Apostol" printed in two colors in the Polish-Lithuanian Commonwealth (Vetka Museum of Old Believers and Belarusian Traditions).',
		'categories': ('Apostol (book)', '16th-century books', 'Church Slavonic-language books'),
		'rights_kwargs': {'allow_anonymous_override': True},
	},
	{
		'idx': 8,
		'filename': 'Evangelle vuchytcelnae (1595 reprint of 1569 Zabludow Gospel) spread - Polotsk Museum-Reserve.jpg',
		'description_en': 'Open spread of the 1595 "Evangelle vuchytcelnae" (Teaching Gospel, reprint of the 1569 Zabłudów Gospel) with ornamental headpiece and rubrication (Polotsk National Historical and Cultural Museum-Reserve).',
		'categories': ('16th-century books', 'Church Slavonic-language books', 'Gospels', 'Polotsk'),
		'rights_kwargs': {'allow_anonymous_override': True},
	},
	{
		'idx': 9,
		'crop': True,
		'filename': 'Statute of the Grand Duchy of Lithuania (1595) open Chancery Belarusian spread - Mogilev History Museum.jpg',
		'description_en': 'Open spread of the 1595 edition of the Third Statute of the Grand Duchy of Lithuania printed in Chancery Belarusian (Ruthenian), showing articles of Chapter Six on Guardianship (Museum of the History of Mogilev).',
		'categories': ('Statutes of Lithuania', '16th-century books', 'Belarusian-language books', 'Mogilev'),
		'rights_kwargs': {'allow_anonymous_override': True},
	},
	{
		'idx': 13,
		'filename': 'Nikita Fofanov - Mineya obshchaya (1609) open spread - Vetka Museum.jpg',
		'description_en': 'High-resolution open spread of the 1609 Church Slavonic "Mineya obshchaya" (General Menaion) printed by Nikita Fedorovich Fofanov (Vetka Museum of Old Believers and Belarusian Traditions).',
		'categories': ('17th-century books', 'Church Slavonic-language books', 'Old Believers'),
		'rights_kwargs': {'author_death_year': 1620},
	},
	{
		'idx': 15,
		'filename': 'Church Slavonic Anfologion (1619) open spread - Vetka Museum.jpg',
		'description_en': 'Open spread of the 1619 Church Slavonic "Anfologion" printed in the Polish-Lithuanian Commonwealth using five different Cyrillic typefaces (Vetka Museum of Old Believers and Belarusian Traditions).',
		'categories': ('17th-century books', 'Church Slavonic-language books'),
		'rights_kwargs': {'allow_anonymous_override': True},
	},
	{
		'idx': 16,
		'filename': 'Church Slavonic Mineya January (1622) open spread - Vetka Museum.jpg',
		'description_en': 'Open spread of the 1622 Moscow Church Slavonic "Mineya" for January (Vetka Museum of Old Believers and Belarusian Traditions).',
		'categories': ('17th-century books', 'Church Slavonic-language books', 'Old Believers'),
		'rights_kwargs': {'allow_anonymous_override': True},
	},
	{
		'idx': 17,
		'filename': 'Moscow Apostol (1632) Saint Luke engraving and opening spread - Vetka Museum.jpg',
		'description_en': 'Open spread of the 1632 Moscow Church Slavonic "Apostol" showing the engraving of Saint Luke the Evangelist and ornamental headpiece (Vetka Museum of Old Believers and Belarusian Traditions).',
		'categories': ('Apostol (book)', '17th-century books', 'Church Slavonic-language books'),
		'rights_kwargs': {'allow_anonymous_override': True},
	},
	{
		'idx': 18,
		'filename': 'Moscow Sluzhebnik (1633) open spread - Vetka Museum.jpg',
		'description_en': 'Open spread of the 1633 Moscow Church Slavonic "Sluzhebnik" (Liturgikon) with woodcut headpiece (Vetka Museum of Old Believers and Belarusian Traditions).',
		'categories': ('17th-century books', 'Church Slavonic-language books', 'Old Believers'),
		'rights_kwargs': {'allow_anonymous_override': True},
	},
	{
		'idx': 19,
		'filename': 'Church Slavonic Apostol (1633) high-resolution open spread - Hrodna Museum of History of Religion.jpg',
		'description_en': 'High-resolution open spread of a 1633 Church Slavonic "Apostol" printed in the Tsardom of Russia (Hrodna State Museum of the History of Religion).',
		'categories': ('Apostol (book)', '17th-century books', 'Church Slavonic-language books', 'Hrodna'),
		'rights_kwargs': {'allow_anonymous_override': True},
	},
	{
		'idx': 20,
		'filename': 'Moscow Apostol (1635) Saint Luke engraving spread - Vetka Museum.jpg',
		'description_en': 'Open spread of the 1635 Moscow Church Slavonic "Apostol" with Saint Luke engraving and ornate headpiece (Vetka Museum of Old Believers and Belarusian Traditions).',
		'categories': ('Apostol (book)', '17th-century books', 'Church Slavonic-language books'),
		'rights_kwargs': {'allow_anonymous_override': True},
	},
	{
		'idx': 23,
		'filename': 'Statute of the Grand Duchy of Lithuania Polish edition (1694) Artykul XXVI spread - Baranavichy Museum.jpg',
		'description_en': 'Open spread of the 1694 Polish-language edition of the 1588 Statute of the Grand Duchy of Lithuania showing "Artykuł XXVI" (Baranavichy Local Lore Museum).',
		'categories': ('Statutes of Lithuania', '17th-century books', 'Polish-language books'),
		'rights_kwargs': {'allow_anonymous_override': True},
	},
	{
		'idx': 24,
		'filename': 'Evangelie uchitelnoe (1699) evangelist engraving spread - Vetka Museum.jpg',
		'description_en': 'Open spread of the 1699 Church Slavonic "Evangelie uchitelnoe" showing an evangelist woodcut engraving and rubricated title page (Vetka Museum of Old Believers and Belarusian Traditions).',
		'categories': ('17th-century books', 'Church Slavonic-language books', 'Gospels'),
		'rights_kwargs': {'allow_anonymous_override': True},
	},
	{
		'idx': 25,
		'filename': 'Polnoe deyanie svyatykh apostolov (1699) engraved frontispiece spread - Rahachou Museum.jpg',
		'description_en': 'Open spread of the 1699 "Polnoe deyanie svyatykh apostolov" printed in the Polish-Lithuanian Commonwealth with engraved frontispiece (Rahachou Museum of People\'s Glory).',
		'categories': ('Apostol (book)', '17th-century books', 'Church Slavonic-language books'),
		'rights_kwargs': {'allow_anonymous_override': True},
	},

	# --- 2. 18th-Century Prints & Nesvizh Radziwill Jesuit Press (9) ---
	{
		'idx': 29,
		'filename': 'Church Slavonic Psalter (1705) open spread - Vetka Museum.jpg',
		'description_en': 'Open spread of a 1705 Church Slavonic Psalter printed in the Polish-Lithuanian Commonwealth (Vetka Museum of Old Believers and Belarusian Traditions).',
		'categories': ('Psalters', '18th-century books', 'Church Slavonic-language books'),
		'rights_kwargs': {'allow_anonymous_override': True},
	},
	{
		'idx': 35,
		'filename': 'Church Slavonic Rozysk (1755) framed text spread - Vetka Museum.jpg',
		'description_en': 'Open spread of the 1755 Church Slavonic "Rozysk" with ornamental borders (Vetka Museum of Old Believers and Belarusian Traditions).',
		'categories': ('18th-century books', 'Church Slavonic-language books', 'Old Believers'),
		'rights_kwargs': {'allow_anonymous_override': True},
	},
	{
		'idx': 37,
		'filename': 'Benedykt Herbest - M. Tullii Ciceronis ad Quirites post reditum oratio (Nesvizh Jesuit Press, 1762) title page.jpg',
		'description_en': 'Title page of Benedykt Herbest\'s commentary on Cicero ("PraeLectio Ciceroniana ... M. Tullii Ciceronis ad Quirites post reditum Oratio"), printed in 1762 at the Radziwiłł Jesuit Printing House in Nesvizh ("NESVISII, Typis Radivilianis in Collegio Societatis JESU") (State Museum of the History of Belarusian Literature).',
		'categories': ('18th-century books', 'Latin-language books', 'Niasviž', 'Printing in Belarus', 'State Museum of the History of Belarusian Literature'),
		'rights_kwargs': {'author_death_year': 1598},
	},
	{
		'idx': 39,
		'filename': 'Cypriano Soarez - Rhetoricae e Societate Jesu (1764) open spread - Vileyka Museum.jpg',
		'description_en': 'Open spread of the 1764 Latin edition of Cypriano Soarez\'s Jesuit rhetoric textbook "Rhetoricae" printed in the Polish-Lithuanian Commonwealth (Vileyka Local Lore Museum).',
		'categories': ('18th-century books', 'Latin-language books'),
		'rights_kwargs': {'allow_anonymous_override': True},
	},
	{
		'idx': 40,
		'filename': 'Cypriano Soarez - Rhetoricae Explanatio (Nesvizh Jesuit Press, 1764) title page.jpg',
		'description_en': 'Title page of "Rhetoricae Cypriani Soarii e Societate Jesu Explanatio" printed in 1764 at the Radziwiłł Jesuit Printing House in Nesvizh ("NESVISII, Typis RADIVILIANIS Coll. Soc. JESU, Anno 1764") with 1766 Latin ownership inscription (State Museum of the History of Belarusian Literature).',
		'categories': ('18th-century books', 'Latin-language books', 'Niasviž', 'Printing in Belarus', 'State Museum of the History of Belarusian Literature'),
		'rights_kwargs': {'author_death_year': 1593},
	},
	{
		'idx': 44,
		'filename': 'Church Slavonic Gospel (1783) evangelist engraving spread - Vetka Museum.jpg',
		'description_en': 'Open spread of a 1783 Church Slavonic Gospel showing an evangelist engraving and ornamental headpiece (Vetka Museum of Old Believers and Belarusian Traditions).',
		'categories': ('18th-century books', 'Church Slavonic-language books', 'Gospels'),
		'rights_kwargs': {'allow_anonymous_override': True},
	},
	{
		'idx': 46,
		'filename': 'The Spectator Vol. III (Edinburgh, D. Paterson, 1785) title page - Hrodna Museum.jpg',
		'description_en': 'Title page of "The Spectator", Volume III, published in 1785 by D. Paterson in Great Britain (Hrodna State Historical and Archaeological Museum).',
		'categories': ('18th-century books', 'English-language books', 'Hrodna'),
		'rights_kwargs': {'allow_anonymous_override': True},
	},
	{
		'idx': 47,
		'filename': 'Latin Missal and Psalter (1786) Crucifixion engraving spread - Mir Castle Museum.jpg',
		'description_en': 'Open spread of a 1786 Latin liturgical volume printed in the Polish-Lithuanian Commonwealth showing a full-page Crucifixion engraving facing the Canon Missae (Mir Castle Complex Museum).',
		'categories': ('18th-century books', 'Latin-language books', 'Mir Castle Complex'),
		'rights_kwargs': {'allow_anonymous_override': True},
	},
	{
		'idx': 53,
		'filename': 'Church Slavonic Lestvitsa (1799) open spread - Vetka Museum.jpg',
		'description_en': 'Open spread of a 1799 Church Slavonic "Lestvitsa" (The Ladder of Divine Ascent) (Vetka Museum of Old Believers and Belarusian Traditions).',
		'categories': ('18th-century books', 'Church Slavonic-language books', 'Old Believers'),
		'rights_kwargs': {'allow_anonymous_override': True},
	},
	{
		'idx': 55,
		'filename': 'Johann Friedrich Anthing - Les Campagnes du Feldmarechal Comte de Souworow-Rymnikski Vol. 3 (1799) frontispiece - Kobryn Museum.jpg',
		'description_en': 'Frontispiece portrait and title page spread of Johann Friedrich Anthing\'s 1799 lifetime biography of Alexander Suvorov, "Les Campagnes du Feldmaréchal Comte de Souworow-Rymnikski", Part 3 (Kobryn A. V. Suvorov Military History Museum).',
		'categories': ('18th-century books', 'French-language books', 'Alexander Suvorov', 'Kobryn'),
		'rights_kwargs': {'author_death_year': 1805},
	},

	# --- 3. 19th-Century Illuminated Manuscripts & Literary Classics (19) ---
	{
		'idx': 59,
		'filename': 'Strasti Khristovy Old Believer collection (1801) open spread - Mazyr Museum.jpg',
		'description_en': 'High-resolution open spread of the 1801 Old Believer apocryphal collection "Strasti Khristovy" (Passion of Christ) (Mazyr United Local Lore Museum).',
		'categories': ('19th-century books', 'Church Slavonic-language books', 'Old Believers', 'Mazyr'),
		'rights_kwargs': {'allow_anonymous_override': True},
	},
	{
		'idx': 62,
		'filename': 'Andrey Denisov - Pomorskie otvety illuminated Old Believer manuscript book (1806) spread - Belarusian Museum of Folk Architecture.jpg',
		'description_en': 'Richly illuminated polychrome and gilt spread of the 1806 Old Believer "Pomorskie otvety" (Pomorian Answers) authored by Andrey Denisov (1674-1730), showing a portrait miniature of Denisov facing the ornate architectural headpiece (Belarusian State Museum of Folk Architecture and Rural Lifestyle).',
		'categories': ('Illuminated manuscripts', 'Old Believers', '19th-century books', 'Church Slavonic-language books'),
		'rights_kwargs': {'author_death_year': 1730},
	},
	{
		'idx': 66,
		'filename': 'Istoricheskoe opisanie voyny 1812-go goda (St. Petersburg Imperial Academy of Sciences, 1815) title spread.jpg',
		'description_en': 'Title page spread of "Istoricheskoe opisanie voyny 1812-go goda" (Historical Description of the War of 1812), printed in 1815 at the Imperial Academy of Sciences Press in St. Petersburg (State Museum of the History of Belarusian Literature).',
		'categories': ('19th-century books', 'Russian-language books', 'State Museum of the History of Belarusian Literature'),
		'rights_kwargs': {'allow_anonymous_override': True},
	},
	{
		'idx': 70,
		'filename': 'Istoriya o razorenii Troi (4th ed., 1824) title page spread - Navahrudak Museum.jpg',
		'description_en': 'Title page spread of the 1824 fourth Russian edition of "Istoriya o razorenii Troi" (History of the Destruction of Troy), translated by Ivan Mikhailov (Navahrudak Museum of History and Local Lore).',
		'categories': ('19th-century books', 'Russian-language books', 'Navahrudak'),
		'rights_kwargs': {'allow_anonymous_override': True},
	},
	{
		'idx': 73,
		'filename': 'Adam Mickiewicz - Poezye Vol. III (Poznan, 1828) title page spread - Navahrudak Museum.jpg',
		'description_en': 'Title page spread of the 1828 Poznań lifetime edition of "Poezye Adama Mickiewicza", Volume III (Adam Mickiewicz House-Museum in Navahrudak).',
		'categories': ('Books by Adam Mickiewicz', 'Adam Mickiewicz', '19th-century books', 'Polish-language books', 'Navahrudak'),
		'rights_kwargs': {'author_death_year': 1855},
	},
	{
		'idx': 74,
		'filename': 'Adam Mickiewicz - Poezje Vol. II (Paris, A. Jelowicki, 1838) title page spread - Navahrudak Museum.jpg',
		'description_en': 'Title page spread of the 1838 Paris lifetime edition of "Poezje Adama Mickiewicza", Volume II, revised by the author and published by Aleksander Jełowicki i Spółka (Adam Mickiewicz House-Museum in Navahrudak).',
		'categories': ('Books by Adam Mickiewicz', 'Adam Mickiewicz', '19th-century books', 'Polish-language books', 'Navahrudak'),
		'rights_kwargs': {'author_death_year': 1855, 'force_year': 1838},
	},
	{
		'idx': 76,
		'filename': 'Voltaire - Essai sur les moeurs et l esprit des nations Vols. 7-8 (Paris, 1829) title page spread.jpg',
		'description_en': 'Title page spread of Voltaire\'s "Essai sur les moeurs et l\'esprit des nations", Volumes 7-8, published in Paris in 1829 by Librairie de Lecointe (State Museum of the History of Belarusian Literature).',
		'categories': ('Voltaire', '19th-century books', 'French-language books', 'State Museum of the History of Belarusian Literature'),
		'rights_kwargs': {'author_death_year': 1778},
	},
	{
		'idx': 77,
		'filename': 'Adam Mickiewicz - Oeuvres poetiques completes Vol. I (Paris, 1849) title page - Navahrudak Museum.jpg',
		'description_en': 'Title page of the 1849 Paris lifetime French edition of Adam Mickiewicz\'s "Oeuvres poétiques complètes" (424 pp.) (Adam Mickiewicz House-Museum in Navahrudak).',
		'categories': ('Books by Adam Mickiewicz', 'Adam Mickiewicz', '19th-century books', 'French-language books', 'Navahrudak'),
		'rights_kwargs': {'author_death_year': 1855},
	},
	{
		'idx': 80,
		'filename': 'Adam Mickiewicz - Rzecz o literaturze slowianskiej (Poznan, 1851) title page - Navahrudak Museum.jpg',
		'description_en': 'Title page of the 1851 lifetime Polish edition of Adam Mickiewicz\'s Collège de France lectures "Rzecz o literaturze słowiańskiej" (Adam Mickiewicz House-Museum in Navahrudak).',
		'categories': ('Books by Adam Mickiewicz', 'Adam Mickiewicz', '19th-century books', 'Polish-language books', 'Navahrudak'),
		'rights_kwargs': {'author_death_year': 1855},
	},
	{
		'idx': 82,
		'filename': 'Adam Mickiewicz - Pisma Vol. V Pan Tadeusz Part II (Paris, 1860) title page spread.jpg',
		'description_en': 'Title page spread of "Pisma Adama Mickiewicza", Volume V (containing Part II of "Pan Tadeusz"), published in Paris in 1860 (State Museum of the History of Belarusian Literature).',
		'categories': ('Books by Adam Mickiewicz', 'Adam Mickiewicz', '19th-century books', 'Polish-language books', 'State Museum of the History of Belarusian Literature'),
		'rights_kwargs': {'author_death_year': 1855},
	},
	{
		'idx': 89,
		'filename': 'F. V. Otto - Julius Caesar Commentarii de Bello Gallico Russian gymnasium textbook (1877) spread - Dzerzhinovo Museum.jpg',
		'description_en': 'High-resolution spread of F. V. Otto\'s 1877 Russian classical gymnasium textbook on Julius Caesar\'s "Commentarii de Bello Gallico" (Dzerzhinovo Estate Museum).',
		'categories': ('19th-century books', 'Russian-language books', 'Latin-language books'),
		'rights_kwargs': {'author_death_year': 1877},
	},
	{
		'idx': 92,
		'filename': 'Jozef Ignacy Kraszewski - Semko Vol. I (Krakow-Warsaw, 1882) title page spread - Bahdanovich Museum.jpg',
		'description_en': 'Title page spread of Józef Ignacy Kraszewski\'s historical novel "Semko", Volume I, published in Kraków and Warsaw in 1882 by Gebethner i Wolff (Maksim Bahdanovich Museum).',
		'categories': ('Books by Józef Ignacy Kraszewski', 'Józef Ignacy Kraszewski', '19th-century books', 'Polish-language books'),
		'rights_kwargs': {'author_death_year': 1887},
	},
	{
		'idx': 93,
		'filename': 'Jozef Ignacy Kraszewski - Semko Vol. II (Krakow-Warsaw, 1882) title page spread - Bahdanovich Museum.jpg',
		'description_en': 'Title page spread of Józef Ignacy Kraszewski\'s historical novel "Semko", Volume II, published in Kraków and Warsaw in 1882 (Maksim Bahdanovich Museum).',
		'categories': ('Books by Józef Ignacy Kraszewski', 'Józef Ignacy Kraszewski', '19th-century books', 'Polish-language books'),
		'rights_kwargs': {'author_death_year': 1887},
	},
	{
		'idx': 97,
		'filename': 'Jozef Ignacy Kraszewski - Mozajka (1884) open spread - Lahoysk Museum.jpg',
		'description_en': 'Open spread of Józef Ignacy Kraszewski\'s 1884 two-volume short-story collection "Mozajka" (Lahoysk Museum of History and Local Lore named after K. and J. Tyszkiewicz).',
		'categories': ('Books by Józef Ignacy Kraszewski', 'Józef Ignacy Kraszewski', '19th-century books', 'Polish-language books'),
		'rights_kwargs': {'author_death_year': 1887},
	},
	{
		'idx': 102,
		'filename': 'Slownik geograficzny Krolestwa Polskiego Vol. VII (Warsaw, 1886) title page - Hudzevichy Museum.jpg',
		'description_en': 'Title page of Volume VII (1886) of the "Słownik geograficzny Królestwa Polskiego i innych krajów słowiańskich" (Geographical Dictionary of the Kingdom of Poland), published in Warsaw (Hudzevichy State Literary and Local Lore Museum).',
		'categories': ('Słownik geograficzny Królestwa Polskiego i innych krajów słowiańskich', '19th-century books', 'Polish-language books'),
		'rights_kwargs': {'allow_anonymous_override': True},
	},
	{
		'idx': 104,
		'filename': 'Slownik geograficzny Krolestwa Polskiego Vol. VIII (Warsaw, 1887) title page - Hudzevichy Museum.jpg',
		'description_en': 'Title page of Volume VIII (1887) of the "Słownik geograficzny Królestwa Polskiego i innych krajów słowiańskich", published in Warsaw (Hudzevichy State Literary and Local Lore Museum).',
		'categories': ('Słownik geograficzny Królestwa Polskiego i innych krajów słowiańskich', '19th-century books', 'Polish-language books'),
		'rights_kwargs': {'allow_anonymous_override': True},
	},
	{
		'idx': 106,
		'filename': 'Slownik geograficzny Krolestwa Polskiego Vol. IX (Warsaw, 1888) title page - Hudzevichy Museum.jpg',
		'description_en': 'Title page of Volume IX (1888) of the "Słownik geograficzny Królestwa Polskiego i innych krajów słowiańskich", published in Warsaw (Hudzevichy State Literary and Local Lore Museum).',
		'categories': ('Słownik geograficzny Królestwa Polskiego i innych krajów słowiańskich', '19th-century books', 'Polish-language books'),
		'rights_kwargs': {'allow_anonymous_override': True},
	},
	{
		'idx': 116,
		'filename': 'Henryk Sienkiewicz - Ogniem i mieczem Jubilee Edition Vol. I (Warsaw, 1896) title page spread - Bahdanovich Museum.jpg',
		'description_en': 'Title page spread of the 1896 Warsaw Jubilee Edition of Henryk Sienkiewicz\'s "Ogniem i mieczem", Volume I, published by Hipolit Wawelberg (Maksim Bahdanovich Museum).',
		'categories': ('Books by Henryk Sienkiewicz', 'Henryk Sienkiewicz', '19th-century books', 'Polish-language books'),
		'rights_kwargs': {'author_death_year': 1916},
	},
	{
		'idx': 119,
		'filename': 'Leo Tolstoy - Sochineniya Part I (Moscow, 1897) title page spread - Bahdanovich Museum.jpg',
		'description_en': 'Title page spread of Leo Tolstoy\'s Collected Works ("Sochineniya"), Part I ("Childhood, Boyhood, and Youth"), 10th edition, published in Moscow in 1897 by I. N. Kushnerev & Co. (Maksim Bahdanovich Museum).',
		'categories': ('Books by Leo Tolstoy', 'Leo Tolstoy', '19th-century books', 'Russian-language books'),
		'rights_kwargs': {'author_death_year': 1910},
	},
	{
		'idx': 123,
		'filename': 'Henryk Sienkiewicz - Krestonostsy Russian edition (St. Petersburg, 1898) title page - Bahdanovich Museum.jpg',
		'description_en': 'Title page of the 1898 St. Petersburg Russian edition of Henryk Sienkiewicz\'s "The Knights of the Cross" ("Krestonostsy"), translated by F. V. Dombrovsky (Maksim Bahdanovich Museum).',
		'categories': ('Books by Henryk Sienkiewicz', 'Henryk Sienkiewicz', '19th-century books', 'Russian-language books'),
		'rights_kwargs': {'author_death_year': 1916},
	},
	{
		'idx': 125,
		'filename': 'Eliza Orzeszkowa - Iskry (Warsaw-Krakow, Gebethner i Wolff, 1898) title page spread - Bahdanovich Museum.jpg',
		'description_en': 'Title page spread of Eliza Orzeszkowa\'s short-story collection "Iskry" published in Warsaw and Kraków in 1898 by Gebethner i Wolff (Maksim Bahdanovich Museum).',
		'categories': ('Books by Eliza Orzeszkowa', 'Eliza Orzeszkowa', '19th-century books', 'Polish-language books'),
		'rights_kwargs': {'author_death_year': 1910},
	},
	{
		'idx': 127,
		'filename': 'Anonymous hectographed Russian political essay replying to F. Martens (1899) open spread - Rahachou Museum.jpg',
		'description_en': 'Open spread of an anonymous 1899 Russian hectographed political essay replying to Fyodor Martens\'s article "Modern Civilization and Regicide" (Rahachou Museum of People\'s Glory).',
		'categories': ('19th-century books', 'Russian-language books'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},

	# --- 4. Early 20th-Century Editions & Landmark Belarusian First Editions (16) ---
	{
		'idx': 134,
		'filename': 'Wilhelm Haacke - Proiskhozhdenie zhivotnogo mira (1900) parrot chromolithograph spread - Svetlahorsk Museum.jpg',
		'description_en': 'Open spread of the 1900 Russian edition of Wilhelm Haacke\'s "Proiskhozhdenie zhivotnogo mira" (Origin of the Animal World) featuring a color chromolithograph plate of parrots by Wilhelm Kuhnert (Svetlahorsk Museum of History and Local Lore).',
		'categories': ('19th-century books', 'Russian-language books'),
		'rights_kwargs': {'author_death_year': 1926},
	},
	{
		'idx': 136,
		'filename': 'Slownik geograficzny Krolestwa Polskiego Vol. XV (Warsaw, 1900) title page - Hudzevichy Museum.jpg',
		'description_en': 'Title page of Volume XV (1900) of the "Słownik geograficzny Królestwa Polskiego i innych krajów słowiańskich", published in Warsaw (Hudzevichy State Literary and Local Lore Museum).',
		'categories': ('Słownik geograficzny Królestwa Polskiego i innych krajów słowiańskich', '19th-century books', 'Polish-language books'),
		'rights_kwargs': {'allow_anonymous_override': True},
	},
	{
		'idx': 137,
		'filename': 'Church Slavonic Gospel (1900) Saint Mark engraving spread - Zhodzina Museum.jpg',
		'description_en': 'High-resolution open spread of a 1900 Church Slavonic Gospel showing an engraved portrait of Saint Mark the Evangelist (Zhodzina Local Lore Museum).',
		'categories': ('19th-century books', 'Church Slavonic-language books', 'Gospels'),
		'rights_kwargs': {'allow_anonymous_override': True},
	},
	{
		'idx': 140,
		'filename': 'Rudyard Kipling - Od morza do morza Vol. II (Warsaw, 1901) title page spread - Bahdanovich Museum.jpg',
		'description_en': 'Title page spread of the 1901 Warsaw Polish edition of Rudyard Kipling\'s "From Sea to Sea" ("Od morza do morza"), Volume II (Maksim Bahdanovich Museum).',
		'categories': ('Books by Rudyard Kipling', 'Rudyard Kipling', '20th-century books', 'Polish-language books'),
		'rights_kwargs': {'author_death_year': 1936},
	},
	{
		'idx': 142,
		'filename': 'Printed Arabic Quran (1902) open spread - Iwye Museum of National Cultures.jpg',
		'description_en': 'Open spread of a 1902 printed Arabic Quran from the heritage collection of Belarusian Tatars (Iwye Museum of National Cultures).',
		'categories': ("Qur'an", 'Arabic-language books', '20th-century books'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 144,
		'filename': 'Vissarion Belinsky - Sochineniya Vol. I (1902) title page - Bahdanovich Museum.jpg',
		'description_en': 'Title page of Vissarion Belinsky\'s Collected Works in Four Volumes ("Sochineniya"), Volume I (1834-1840), published in 1902 by the South-Russian Publishing House (Maksim Bahdanovich Museum).',
		'categories': ('Vissarion Belinsky', '20th-century books', 'Russian-language books'),
		'rights_kwargs': {'author_death_year': 1848},
	},
	{
		'idx': 145,
		'filename': 'Vissarion Belinsky - Sochineniya Vol. III (1902) title page - Bahdanovich Museum.jpg',
		'description_en': 'Title page of Vissarion Belinsky\'s Collected Works in Four Volumes ("Sochineniya"), Volume III (1842-1844), published in 1902 (Maksim Bahdanovich Museum).',
		'categories': ('Vissarion Belinsky', '20th-century books', 'Russian-language books'),
		'rights_kwargs': {'author_death_year': 1848},
	},
	{
		'idx': 148,
		'filename': 'Johannes Ranke - Chelovek Vol. I Russian edition (St. Petersburg, 1903) title spread - Svetlahorsk Museum.jpg',
		'description_en': 'Title spread of the 1903 Russian edition of Johannes Ranke\'s "Der Mensch" ("Chelovek"), Volume I (Svetlahorsk Museum of History and Local Lore).',
		'categories': ('20th-century books', 'Russian-language books'),
		'rights_kwargs': {'author_death_year': 1916},
	},
	{
		'idx': 149,
		'filename': 'Uchebnik russkoy grammatiki Part I Etymology 17th edition (1903) title page - Hudzevichy Museum.jpg',
		'description_en': 'Title page of the 1903 17th edition of "Uchebnik russkoy grammatiki" (Textbook of Russian Grammar), Part I: Etymology (Hudzevichy State Literary and Local Lore Museum).',
		'categories': ('20th-century books', 'Russian-language books'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 151,
		'filename': 'Fyodor Buslaev - Russkaya khrestomatiya (Moscow, 1904) title page - Bahdanovich Museum.jpg',
		'description_en': 'Title page of Fyodor Buslaev\'s "Russkaya khrestomatiya" (Anthology of Old Russian Literature and Folklore), published in 1904 (Maksim Bahdanovich Museum).',
		'categories': ('20th-century books', 'Russian-language books'),
		'rights_kwargs': {'author_death_year': 1897},
	},
	{
		'idx': 159,
		'filename': 'Yanka Kupala - Adviechnaya Piesnia (St. Petersburg, 1910 first edition) cover - Yanka Kupala Museum.jpg',
		'description_en': 'Cover of the 1910 St. Petersburg first edition of Yanka Kupala\'s dramatic poem "Adviechnaya Piesnia" ("Адвечная песьня", published by A. Hrynievich, inscribed by Kupala to Valery Bryusov) (Yanka Kupala State Literary Museum).',
		'categories': ('Books by Yanka Kupala', 'Yanka Kupala', 'Belarusian-language books', 'Belarusian books', 'Belarusian literature', '20th-century books'),
		'rights_kwargs': {'author_death_year': 1942},
	},
	{
		'idx': 165,
		'filename': 'Russian Synodal Bible 13th edition (1917) open spread - Mazyr Museum.jpg',
		'description_en': 'High-resolution open spread of the 1917 13th edition of the Russian Synodal Bible (Mazyr United Local Lore Museum).',
		'categories': ('Russian Bibles', '20th-century books', 'Russian-language books', 'Mazyr'),
		'rights_kwargs': {'anonymous_published_country': 'RU'},
	},
	{
		'idx': 168,
		'filename': 'Nikolai Gogol - Polnoe sobranie sochineniy Vol. III ed. N. I. Korobka (1917) title page spread - Bahdanovich Museum.jpg',
		'description_en': 'Title page spread of Nikolai Gogol\'s Complete Collected Works, Volume III ("Arabesques"), edited by N. I. Korobka (1872-1921), 1917 (Maksim Bahdanovich Museum).',
		'categories': ('Books by Nikolai Gogol', 'Nikolai Gogol', '20th-century books', 'Russian-language books'),
		'rights_kwargs': {'author_death_year': 1921},
	},
	{
		'idx': 172,
		'filename': 'Franciszak Bahuszewicz - Smyk Bielaruski (Wilno, 1917 edition) cover - Hudzevichy Museum.jpg',
		'description_en': 'Cover of the 1917 Wilno edition of Franciszak Bahuszewicz\'s Belarusian poetry collection "Smyk Bielaruski" ("Смык беларускі", Drukarnia "Druk", published by V. Znamierowski) (Hudzevichy State Literary and Local Lore Museum).',
		'categories': ('Francišak Bahuševič', 'Belarusian-language books', 'Belarusian books', 'Belarusian literature', '20th-century books'),
		'rights_kwargs': {'author_death_year': 1900},
	},
	{
		'idx': 176,
		'filename': 'Kazimierz Przerwa-Tetmajer - Na skalnem Podhalu Vol. I (Warsaw, 1920) title page spread - Bahdanovich Museum.jpg',
		'description_en': 'Title page spread of the 1920 Warsaw edition of Kazimierz Przerwa-Tetmajer\'s "Na skalnem Podhalu", Volume I, published by Instytut Wydawniczy "Bibljoteka Polska" (Maksim Bahdanovich Museum).',
		'categories': ('Kazimierz Przerwa-Tetmajer', '20th-century books', 'Polish-language books'),
		'rights_kwargs': {'author_death_year': 1940},
	},
	{
		'idx': 185,
		'filename': 'Yakub Kolas - Symon-Muzyka (Minsk, 1925 first edition, cover by Jazep Drazdovich) - Yakub Kolas Museum.jpg',
		'description_en': 'Cover of the 1925 Minsk first edition of Yakub Kolas\'s epic poem "Symon-Muzyka" ("Сымон-музыка", State Publishing House of Belarus), designed by Belarusian artist Jazep Drazdovich (1888-1954), copy inscribed by Kolas to linguist Piotr Buzuk (Yakub Kolas State Literary-Memorial Museum).',
		'categories': ('Books by Yakub Kolas', 'Yakub Kolas', 'Jazep Drazdovič', 'Belarusian-language books', 'Belarusian books', 'Belarusian literature', '20th-century books'),
		'rights_kwargs': {'author_death_year': 1956},
	},
	{
		'idx': 186,
		'crop': True,
		'filename': 'Vatslaw Lastowski - Historyia Bielaruskaj (Kryuskaj) Knihi (Kaunas, 1926) title spread - Hlybokaye Museum.jpg',
		'description_en': 'High-resolution title page spread of Vatslaw Lastowski\'s monumental bibliography "Historyia Bielaruskaj (Kryŭskaj) Knihi" ("Гісторыя беларускай (крыўскай) кнігі"), published in Kaunas in 1926 (Hlybokaye Historical and Ethnographic Museum).',
		'categories': ('Books by Vaclaŭ Lastoŭski', 'Vaclaŭ Lastoŭski', 'Belarusian-language books', 'Belarusian books', 'Printing in Belarus', 'Hlybokaje', '20th-century books'),
		'rights_kwargs': {'author_death_year': 1938},
	},
]


def main() -> None:
	'''Dry-run or execute Batch 54 uploads to Wikimedia Commons.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	pool_path = Path('downloads/batch54_books_early/candidates_meta.json')
	pool_by_idx = {m['idx']: m for m in json.loads(pool_path.read_text(encoding='utf-8'))}

	receipts_path = Path('batch54_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists() and not dry_run:
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_titles = {r.get('commons_title', '').removeprefix('File:') for r in receipts}

	commons_site = pywikibot.Site('commons', 'commons')
	all_cats = sorted({c for item in ITEMS for c in item['categories']} | {DKMF_COMMON_CATEGORY})
	bad_cats: list[tuple[str, str]] = []
	for i in range(0, len(all_cats), 40):
		chunk = [f'Category:{c}' for c in all_cats[i:i + 40]]
		res = commons_site.simple_request(
			action='query',
			titles='|'.join(chunk),
			prop='templates',
			tltemplates='Template:Category redirect',
			tllimit='max',
		).submit()
		for p in res['query']['pages'].values():
			if 'missing' in p:
				bad_cats.append(('MISSING', p['title']))
			elif p.get('templates') or 'redirect' in p:
				bad_cats.append(('REDIR', p['title']))
	if bad_cats:
		raise RuntimeError(f'Invalid categories in Batch 54: {bad_cats}')

	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for pos, item in enumerate(ITEMS, start=1):
		fname = item['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate filename in Batch 54: {fname}')
		seen_filenames.add(fname)

		if not dry_run and fname in done_titles:
			print(f'[{pos}/{total}] Already done: {fname}', flush=True)
			continue

		m = pool_by_idx[item['idx']]
		raw_copy = dict(m['raw'])
		rkwargs = dict(item['rights_kwargs'])
		force_year = rkwargs.pop('force_year', None)
		if force_year is not None:
			raw_copy['CreatingTimes'] = [{'StartYear': force_year, 'EndYear': force_year, 'IsSupposably': False, 'PeriodString': f'{force_year} г.'}]
		rec = parse_exhibit_json(raw_copy)
		death_yr = rkwargs.pop('author_death_year', None)
		if death_yr is not None:
			if rec.authors:
				rkwargs['author_death_years'] = {a: death_yr for a in rec.authors}
			else:
				rkwargs['allow_anonymous_override'] = True
		dec = rights.evaluate_rights(
			rec,
			visual_2d_verified=True,
			current_year=2026,
			**rkwargs,
		)
		if not dec.eligible:
			raise RuntimeError(f"Item #{item['idx']} ({fname}) rejected by rights gate: {dec.reason}")

		orig_path = Path(m['file'])
		img_path = (orig_path.parent / 'cropped' / orig_path.name) if item.get('crop') else orig_path
		if not img_path.exists():
			raise FileNotFoundError(f'Missing image file: {img_path}')
		img_bytes = img_path.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()

		wt = build_commons_wikitext(
			rec,
			dec,
			description_en=item['description_en'],
			categories=item['categories'],
			use_artwork_template=False,
			image_url=rec.image_urls[0],
		)

		if dry_run:
			tag = dec.license_wikitext.replace('\n', ' + ')
			print(f'[{pos}/{total}] DRY-RUN OK: {fname} | {tag}', flush=True)
			continue

		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{pos}/{total}] SKIP dup SHA-1 #{item["idx"]}: {dups}', flush=True)
			receipts.append({
				'slug': rec.slug,
				'idx': item['idx'],
				'status': 'duplicate_sha1',
				'existing': dups,
				'sha1': sha1_hex,
				'source_url': rec.detail_url,
			})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			continue

		summary = f'Upload public domain 2D historical book/early print from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
		result = upload_to_commons(
			local_path=img_path,
			target_filename=fname,
			wikitext=wt,
			summary=summary,
		)
		if result['sha1'].lower() != sha1_hex.lower() or result['size'] != len(img_bytes):
			raise RuntimeError(f'Post-upload verification mismatch for #{item["idx"]}: {result}')

		receipts.append({
			'slug': rec.slug,
			'idx': item['idx'],
			'status': 'uploaded',
			'commons_title': result['title'],
			'commons_url': result['url'],
			'sha1': sha1_hex,
			'bytes': len(img_bytes),
			'license': dec.license_wikitext,
			'source_url': rec.detail_url,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{pos}/{total}] UPLOADED {result["title"]}', flush=True)
		time.sleep(0.5)

	if dry_run:
		print(f'BATCH 54 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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

	redlinks: list[str] = []
	cat_list = sorted(all_used_cats)
	for i in range(0, len(cat_list), 40):
		res = commons_site.simple_request(action='query', titles='|'.join(cat_list[i:i + 40])).submit()
		for p in res['query']['pages'].values():
			if 'missing' in p:
				redlinks.append(p['title'])
	print(f'BATCH 54 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, redlinks={len(redlinks)} {redlinks}', flush=True)


if __name__ == '__main__':
	main()
