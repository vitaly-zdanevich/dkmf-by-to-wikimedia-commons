'''Upload Batch 83 (28 visually verified flat 2D undated-field gems & interwar Polish/Belarusian photographs and documents).

Includes:
- Undated-field (`CreatingTimes: []`) dkmf.by historical photographs whose exact
  dates are verified in museum `Additional`/`Summary` metadata or directly on the
  prints (11 files across 8 exhibits):
  - 1928 view of the Konopacki Brothers plywood factory in Masty (`Fabryka Braci
    Konopackich w Mostach`, PD-Poland).
  - 1927 BSU Medical Faculty graduating class with Prof. Mikhail Krol (BSSR).
  - c. 1915 family portrait of young Piatrus Brouka (Russian Empire).
  - Pre-1917 portrait & ornate Minsk studio mount of Kipryjan Valasovic by
    Hryhoryj Miranski (1875-1942, 2 files).
  - 1907 portrait of Maksim Bahdanovic's maternal relatives Valasovicy & Miakota.
  - 1896-1898 studio portrait & ornate Minsk mount of Maksim Bahdanovic's cousin
    Viera Hapanovic by Miranski & Levinman (>120 yr, 2 files).
  - 16 July 1923 portrait of Maksim Bahdanovic's half-brother Mikalaj Bahdanovic
    (Yaroslavl, RSFSR; portrait front only).
  - 1892-1896 Hrodna portrait & ornate Sadowski & Kozlowski studio mount of
    Maksim Bahdanovic's mother Maryja Bahdanovic (1869-1896, >120 yr, 2 files).
  - 24 Jan 1923 Wilno real-photo postcard portrait of Tala Bujnicka, daughter of
    Ihnat Bujnicki (front portrait only, PD-Poland).
- Interwar Second Polish Republic studio & documentary photographs (8 files across
  7 exhibits, PD-Poland without copyright notice):
  - Five Viliejka studio photographs by Berka Berman (1920-1939, 6 files incl.
    ornate Viliejka studio mount verso, tightly cropped scans).
  - 1930-1939 Wilno group portrait of Belarusian public figures incl. Ivan Chvorast.
  - 1931-1939 Hrodna studio portrait by Michal Arcyszewicz (`ul. Orzeszkowej`,
    verso stamp verified free of copyright reservation).
- Official documents & URAA-safe historical booklet (8 files across 3 exhibits):
  - Oct-Nov 1945 BSSR official bread ration card & control stub (rotated 180 deg
    upright from source scan, PD-BY-exempt).
  - 1931 Second Polish Republic military service book (`Ksiazeczka wojskowa`,
    P.K.U. Grodno, Adam Maskiewicz of Daskoucy/Masty, 2 photo-free spreads,
    PL_URAA_1996).
  - 1930s Vilnius booklet `Pamiatka z Zodziszek Wojewodztwa Wilenskiego` by Rev.
    Romuald Dronicz (1897-1942; p. 24 note by Dr. Mieczyslaw Skrudlik, 1887-1941),
    5 scans covering cover, Kurhanskaja chapel, parish church views & interior,
    and Gmina Zodziszki / Belarusian church language text (PD-old-auto-1996).

Excluded during visual, legal, and dedup review (11 exhibits):
- #07 Maryja Jahorauna Bahdanovic & #12 Jazep Drazdovic 1928 (higher-resolution
  crops already on Commons).
- #10 Leu Bahdanovic by Alfred Swiejkowski & #13 R. I. Kaupe (named studio
  photographers with unverified death years, <120 yr).
- #20-#22 Jozef Szymanczyk (d. 2003; reverse stamps not shown / prior publication
  without copyright notice unverified).
- #24 1943 Egypt military photo (photographer nationality/jurisdiction unverified).
- #27 undated parish birth extract; #28 1933 architectural blueprint by unnamed
  private architect; #30 2008 modern map.

Supports `--dry-run`, SHA-1 deduplication, cached perceptual Commons higher-res
deduplication, incremental receipts in `batch83_receipts.json`, and a post-upload
live Commons audit.
'''

import hashlib
import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from PIL import Image

from commons_dedup import find_commons_higher_res_matches
from commons_ops import (
	DEFAULT_PYWIKIBOT_DIR,
	DKMF_COMMON_CATEGORY,
	build_commons_wikitext,
	check_commons_sha1,
	upload_to_commons,
)
from dkmf_client import parse_exhibit_json
import rights


def _ct(start: int, end: int, period: str, supposably: bool = False) -> list[dict[str, Any]]:
	'''Build a CreatingTimes list matching dkmf.by JSON structure.'''
	return [{
		'IsSupposably': supposably,
		'StartYear': start,
		'EndYear': end,
		'StartMonth': None,
		'EndMonth': None,
		'StartDay': None,
		'EndDay': None,
		'PeriodString': period,
	}]


ITEMS: list[dict[str, Any]] = [
	# --- 1. Undated-field historical photographs (12 files across 9 exhibits) ---
	{
		'key': 'fatagrafja-mastoskaga-fanernaga-zavoda#p1',
		'slug': 'fatagrafja-mastoskaga-fanernaga-zavoda',
		'file': 'downloads/batch83_undated_and_pl_gems/01_fatagrafja-mastoskaga-fanernaga-za.jpg',
		'file_index': 0,
		'filename': 'Konopacki Brothers plywood factory in Masty (1928) - Masty Museum.jpg',
		'description_en': 'Horizontal landscape photograph inscribed "Fabryka Braci Konopackich w Mostach" showing the Konopacki Brothers plywood factory and wooden entrance gate in Masty (Mosty, Second Polish Republic) in 1928 (Masty State Museum "Forest and Man").',
		'categories': ('Masty', 'Masty District', 'Factories in Belarus', '1928 in Poland', '1928 in Belarus', '1920s photographs of Poland'),
		'override_creating_times': _ct(1928, 1928, '1928 г.'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Fabryka Braci Konopackich Mosty', 'Масты фанерны завод 1928'),
		'dedup_categories': ('Masty',),
	},
	{
		'key': 'fotografija-360#p1',
		'slug': 'fotografija-360',
		'file': 'downloads/batch83_undated_and_pl_gems/02_fotografija-360.jpg',
		'file_index': 0,
		'filename': 'BSU Medical Faculty students with Professor Mikhail Krol (Minsk, 1927) - Museum of History of Medicine of Belarus.jpg',
		'description_en': 'Group photograph of students of the Medical Faculty of Belarusian State University (Class of 1928) taken in 1927, with neurologist Professor Mikhail Borisovich Krol (1879-1939) seated center in the front row and nervous-diseases clinic assistant Fyodorova second from left (Museum of the History of Medicine of Belarus).',
		'categories': ('Belarusian State University', 'Medical students', '1927 in Belarus'),
		'override_creating_times': _ct(1927, 1927, '1927 г.'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'BY'},
		'dedup_queries': ('Кроль БДУ 1927', 'Mikhail Krol BSU'),
		'dedup_categories': ('Belarusian State University',),
	},
	{
		'key': 'fatagrafja-sjamja-broka#p1',
		'slug': 'fatagrafja-sjamja-broka',
		'file': 'downloads/batch83_undated_and_pl_gems/03_fatagrafja-sjamja-broka.jpg',
		'file_index': 0,
		'filename': 'Family of Piatrus Brouka including young Piatrus Brouka (ca. 1915) - Piatrus Brouka Literary Museum.jpg',
		'description_en': 'Full-length family studio photograph of the Brouka family in the Russian Empire (ca. 1915), left to right: A. V. Brouka, A. S. Brouka, V. A. Brouka, young Piatrus Brouka (1905-1980), and grandmother Teklia (Piatrus Brouka Literary Museum).',
		'categories': ('Piatruś Broŭka', '1915 in Belarus'),
		'override_creating_times': _ct(1915, 1915, '1915 г. (?)', True),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'BY'},
		'dedup_queries': ('Сям\'я Броўкаў 1915', 'Piatrus Brouka family 1915'),
		'dedup_categories': ('Piatruś Broŭka',),
	},
	{
		'key': 'fatagrafja-valasovch-kprijan-vanavch-2#p1',
		'slug': 'fatagrafja-valasovch-kprijan-vanavch-2',
		'file': 'downloads/batch83_undated_and_pl_gems/04_fatagrafja-valasovch-kprijan-vanav.jpg',
		'file_index': 0,
		'filename': 'Kipryjan Valasovic in uniform photographed by Ryhor Miranski (Minsk, pre-1917) - Maksim Bahdanovic Museum.jpg',
		'description_en': 'Waist-up studio portrait of Kipryjan Ivanavic Valasovic (husband of Maksim Bahdanovic\'s aunt Hanna Miakota) in uniform, photographed by Ryhor (Hryhoryj) Miranski (1875-1942) in Minsk before 1917 (Maksim Bahdanovic Literary Museum).',
		'categories': ('Maksim Bahdanovich', 'Portrait photographs by Ryhor Miranski', 'Photographic studios in Minsk', 'Minsk in the 1910s', 'Cartes de visite'),
		'override_creating_times': _ct(1900, 1917, 'да 1917 г.'),
		'rights_kwargs': {'published_pre_cutoff': True, 'author_death_years': {'Міранскі Г.А.': 1942}},
		'dedup_queries': ('Валасовіч Кіпрыян Міранскі',),
		'dedup_categories': ('Maksim Bahdanovich', 'Portrait photographs by Ryhor Miranski'),
	},
	{
		'key': 'fatagrafja-valasovch-kprijan-vanavch-2#p2',
		'slug': 'fatagrafja-valasovch-kprijan-vanavch-2',
		'file': 'downloads/batch83_undated_and_pl_gems/04_fatagrafja-valasovch-kprijan-vanav_p2.jpg',
		'file_index': 1,
		'filename': 'Ryhor Miranski Minsk photographic studio mount verso of Kipryjan Valasovic portrait (pre-1917) - Maksim Bahdanovic Museum.jpg',
		'description_en': 'Reverse of the Minsk photographic studio mount of Ryhor (Hryhoryj) Miranski (1875-1942) bearing the lithographed studio emblem for the pre-1917 portrait of Kipryjan Valasovic (Maksim Bahdanovic Literary Museum).',
		'categories': ('Photographs by Ryhor Miranski', 'Photographic studios in Minsk', 'Photographic studios in the Russian Empire', 'Minsk in the 1910s'),
		'override_creating_times': _ct(1900, 1917, 'да 1917 г.'),
		'rights_kwargs': {'published_pre_cutoff': True, 'author_death_years': {'Міранскі Г.А.': 1942}},
		'dedup_queries': ('Миранский Минск оборот паспарту',),
		'dedup_categories': ('Photographic studios in Minsk',),
	},
	{
		'key': 'fatagrafja-valasovchi-ganna-apanasana-mjakota--kprijan-vanavch-dachka-ganna#p1',
		'slug': 'fatagrafja-valasovchi-ganna-apanasana-mjakota--kprijan-vanavch-dachka-ganna',
		'file': 'downloads/batch83_undated_and_pl_gems/05_fatagrafja-valasovchi-ganna-apanas.jpg',
		'file_index': 0,
		'filename': 'Valasovic and Miakota family relatives of Maksim Bahdanovic (1907) - Maksim Bahdanovic Museum.jpg',
		'description_en': 'Cabinet portrait dated 1907 (verified by the 11 June 1907 official railway pass stamp on the verso) showing maternal relatives of Maksim Bahdanovic, left to right: Kipryjan Ivanavic Valasovic, daughter Hanna Valasovic, seated Hanna Apanasauna (Miakota) Valasovic, and grandmother Tacciana Vosipauna Miakota (Malevic) (Maksim Bahdanovic Literary Museum).',
		'categories': ('Maksim Bahdanovich', 'Minsk in the 1900s', 'Cabinet cards'),
		'override_creating_times': _ct(1907, 1907, '1907 г.'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'BY'},
		'dedup_queries': ('Валасовічы Мякота 1907',),
		'dedup_categories': ('Maksim Bahdanovich',),
	},
	{
		'key': 'fatagrafja-gapanovch-vera-vanana-mhnoskaja-jagenja-mhajilana#p1',
		'slug': 'fatagrafja-gapanovch-vera-vanana-mhnoskaja-jagenja-mhajilana',
		'file': 'downloads/batch83_undated_and_pl_gems/06_fatagrafja-gapanovch-vera-vanana-m.jpg',
		'file_index': 0,
		'filename': 'Viera Hapanovic cousin of Maksim Bahdanovic and Jauhienija Michnouskaja by Miranski and Levinman (Minsk, 1896-1898) - Maksim Bahdanovic Museum.jpg',
		'description_en': 'Full-length cabinet portrait from the Minsk studio partnership of Miranski and Levinman (active 1896-1898, Gubiernatorskaja St., Yerokhov House), right to left: Viera Ivanauna Hapanovic (cousin of Maksim Bahdanovic), unidentified girl, and Jauhienija Michajlauna Michnouskaja (Maksim Bahdanovic Literary Museum).',
		'categories': ('Maksim Bahdanovich', 'Portrait photographs by Ryhor Miranski', 'Photographic studios in Minsk', 'Minsk in the 19th century', 'Cabinet cards'),
		'override_creating_times': _ct(1896, 1898, '1896 — 1898 гг.'),
		'rights_kwargs': {'published_pre_cutoff': True, 'allow_anonymous_override': True},
		'dedup_queries': ('Гапановіч Вера Міхноўская Міранскі',),
		'dedup_categories': ('Maksim Bahdanovich',),
	},
	{
		'key': 'fatagrafja-gapanovch-vera-vanana-mhnoskaja-jagenja-mhajilana#p2',
		'slug': 'fatagrafja-gapanovch-vera-vanana-mhnoskaja-jagenja-mhajilana',
		'file': 'downloads/batch83_undated_and_pl_gems/06_fatagrafja-gapanovch-vera-vanana-m_p2.jpg',
		'file_index': 1,
		'filename': 'Miranski and Levinman photographic studio Minsk mount verso (1896-1898) - Maksim Bahdanovic Museum.jpg',
		'description_en': 'Lithographed reverse of the Minsk photographic studio mount of Miranski and Levinman ("Fotografija Miranskago i Levinmana v Minske, Gubernatorskaja ul., d. Yerokhova", active 1896-1898) (Maksim Bahdanovic Literary Museum).',
		'categories': ('Photographs by Ryhor Miranski', 'Photographic studios in Minsk', 'Photographic studios in the Russian Empire', 'Minsk in the 19th century'),
		'override_creating_times': _ct(1896, 1898, '1896 — 1898 гг.'),
		'rights_kwargs': {'published_pre_cutoff': True, 'allow_anonymous_override': True},
		'dedup_queries': ('Миранский Левинман Минск',),
		'dedup_categories': ('Photographic studios in Minsk',),
	},
	{
		'key': 'fatagrafja-bagdanovch-mkalaji-adamavch-7#p1',
		'slug': 'fatagrafja-bagdanovch-mkalaji-adamavch-7',
		'file': 'downloads/batch83_undated_and_pl_gems/08_fatagrafja-bagdanovch-mkalaji-adam.jpg',
		'file_index': 0,
		'filename': 'Mikalaj Adamavic Bahdanovic half-brother of Maksim Bahdanovic (Yaroslavl, 1923) - Maksim Bahdanovic Museum.jpg',
		'description_en': 'Mounted studio portrait of Mikalaj Adamavic Bahdanovic (1903-1965), half-brother of poet Maksim Bahdanovic, taken in Yaroslavl, RSFSR, dated 16 July 1923 on the reverse (Maksim Bahdanovic Literary Museum).',
		'categories': ('Maksim Bahdanovich', 'Yaroslavl', '1923 in Russia', '1920s portrait photographs'),
		'override_creating_times': _ct(1923, 1923, '1923 г.'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'RU'},
		'dedup_queries': ('Мікалай Багдановіч 1923', 'Николай Богданович Ярославль'),
		'dedup_categories': ('Maksim Bahdanovich',),
	},
	{
		'key': 'fatagrafja-bagdanovch-marija-apanasana-4#p1',
		'slug': 'fatagrafja-bagdanovch-marija-apanasana-4',
		'file': 'downloads/batch83_undated_and_pl_gems/09_fatagrafja-bagdanovch-marija-apana.jpg',
		'file_index': 0,
		'filename': 'Maryja Bahdanovic mother of Maksim Bahdanovic by Sadowski and Kozlowski (Hrodna, 1892-1896) - Maksim Bahdanovic Museum.jpg',
		'description_en': 'Carte-de-visite three-quarter portrait of Maryja Apanasauna Bahdanovic (nee Miakota, 1869-1896), mother of Belarusian poet Maksim Bahdanovic, standing beside a table with a book, photographed at the studio of Sadowski & Kozlowski in Hrodna in 1892-1896 (Maksim Bahdanovic Literary Museum).',
		'categories': ('Maryja Bahdanovič', 'Maksim Bahdanovich', 'Photographic studios in Belarus', '1890s portrait photographs of women', 'Cartes de visite'),
		'override_creating_times': _ct(1892, 1896, '1892 — 1896 гг.', True),
		'rights_kwargs': {'published_pre_cutoff': True, 'allow_anonymous_override': True},
		'dedup_queries': ('Maryja Bahdanovič Sadowski Kozlowski',),
		'dedup_categories': ('Maryja Bahdanovič', 'Maksim Bahdanovich'),
	},
	{
		'key': 'fatagrafja-bagdanovch-marija-apanasana-4#p2',
		'slug': 'fatagrafja-bagdanovch-marija-apanasana-4',
		'file': 'downloads/batch83_undated_and_pl_gems/09_fatagrafja-bagdanovch-marija-apana_p2.jpg',
		'file_index': 1,
		'filename': 'Sadowski and Kozlowski Hrodna studio mount verso of Maryja Bahdanovic portrait (1892-1896) - Maksim Bahdanovic Museum.jpg',
		'description_en': 'Lithographed reverse of the Hrodna studio mount "Photographie Sadowski & Kozlowski a Grodno" (1892-1896) from the carte-de-visite portrait of Maryja Apanasauna Bahdanovic, with museum provenance inscription (Maksim Bahdanovic Literary Museum).',
		'categories': ('Maryja Bahdanovič', 'Photographic studios in Belarus', 'Photographic studios in the Russian Empire', 'Cartes de visite'),
		'override_creating_times': _ct(1892, 1896, '1892 — 1896 гг.', True),
		'rights_kwargs': {'published_pre_cutoff': True, 'allow_anonymous_override': True},
		'dedup_queries': ('Sadowski Kozlowski Grodno',),
		'dedup_categories': ('Photographic studios in Belarus',),
	},
	{
		'key': 'fatagrafja-527#p1',
		'slug': 'fatagrafja-527',
		'file': 'downloads/batch83_undated_and_pl_gems/11_fatagrafja-527.jpg',
		'file_index': 0,
		'filename': 'Tala Bujnicka daughter of Ihnat Bujnicki profile portrait (Wilno, 1923) - Theatre and Music Museum of Belarus.jpg',
		'description_en': 'Profile real-photo postcard portrait of Tala Bujnicka (T. Bujnickaja), daughter of Belarusian theatre founder Ihnat Bujnicki, printed by a Wilno studio and dated "Wilno dn. 24/I-23" (24 January 1923) on the reverse without a copyright reservation (State Museum of the History of Theatrical and Musical Culture of Belarus).',
		'categories': ('Ihnat Bujnicki', 'Vilnius in the 1920s', '1923 in Poland', '1920s portrait photographs', 'Real photograph postcards'),
		'override_creating_times': _ct(1923, 1923, '1923 г.'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Буйніцкая 1923', 'Bujnicka Wilno'),
		'dedup_categories': ('Ihnat Bujnicki',),
	},
	# --- 2. Interwar Polish studio & documentary photographs (8 files across 7 exhibits) ---
	{
		'key': 'fotografiia-molodoi-muzhchina-v-kresle#p2',
		'slug': 'fotografiia-molodoi-muzhchina-v-kresle',
		'file': 'downloads/batch83_undated_and_pl_gems/14_fotografiia-molodoi-muzhchina-v-kr_p2.jpg',
		'file_index': 1,
		'filename': 'Young man seated beside studio balustrade by Berka Berman (Viliejka, 1928) - Viliejka Museum.jpg',
		'description_en': 'Sepia studio portrait of a young man seated in a suit beside a decorative studio balustrade with a book, photographed by Berka Berman in Viliejka (Wilejka, Second Polish Republic) in 1928 without copyright reservation (Viliejka Local Lore Museum).',
		'categories': ('Viliejka', '1928 in Poland', '1920s portrait photographs', '1920s photographs of Poland', 'Photographic studios in Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Berman Wilejka 1928',),
		'dedup_categories': ('Viliejka',),
	},
	{
		'key': 'fotografiia-gruppovaia-mat-s-synom#p3',
		'slug': 'fotografiia-gruppovaia-mat-s-synom',
		'file': 'downloads/batch83_undated_and_pl_gems/15_fotografiia-gruppovaia-mat-s-synom_p3.jpg',
		'file_index': 2,
		'filename': 'Mother and young son studio portrait by Berka Berman (Viliejka, 1920-1929) - Viliejka Museum.jpg',
		'description_en': 'Mounted sepia studio portrait of a young mother in a white dress and hat seated beside her young son in suit and cap, photographed by Berka Berman in Viliejka (Wilejka, Second Polish Republic) in 1920-1929 without copyright reservation (Viliejka Local Lore Museum).',
		'categories': ('Viliejka', '1920s in Poland', '1920s portrait photographs', '1920s photographs of Poland', 'Photographic studios in Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Berman Wilejka mother son',),
		'dedup_categories': ('Viliejka',),
	},
	{
		'key': 'fotografiia-gruppovaia-mat-s-synom#p2',
		'slug': 'fotografiia-gruppovaia-mat-s-synom',
		'file': 'downloads/batch83_undated_and_pl_gems/15_fotografiia-gruppovaia-mat-s-synom_p2.jpg',
		'file_index': 1,
		'filename': 'Berka Berman Viliejka photographic studio lithographed mount verso (1920-1929) - Viliejka Museum.jpg',
		'description_en': 'Lithographed reverse of the photographic mount from Berka Berman\'s studio in Viliejka ("Fotografija B. G. Bermana, Vilejka uezd, pri aptek. magaz."), from a 1920-1929 portrait without copyright reservation (Viliejka Local Lore Museum).',
		'categories': ('Viliejka', 'Photographic studios in Belarus', 'Photographic studios in the Russian Empire', '1920s in Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Берман Вилейка оборот',),
		'dedup_categories': ('Viliejka', 'Photographic studios in Belarus'),
	},
	{
		'key': 'fotografiia-devochka-v-palto#p1',
		'slug': 'fotografiia-devochka-v-palto',
		'file': 'downloads/batch83_undated_and_pl_gems/16_fotografiia-devochka-v-palto.jpg',
		'file_index': 0,
		'filename': 'Little girl in winter coat beside wicker chair by Berka Berman (Viliejka, 1920-1939) - Viliejka Museum.jpg',
		'description_en': 'Sepia studio portrait of a small girl in winter coat, knitted hat, and white scarf standing beside a wicker chair, photographed by Berka Berman in Viliejka (Wilejka, Second Polish Republic) in 1920-1939 without copyright reservation (Viliejka Local Lore Museum).',
		'categories': ('Viliejka', 'Second Polish Republic', '1930s portrait photographs', '1930s photographs of Poland', 'Photographic studios in Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Berman Wilejka girl coat',),
		'dedup_categories': ('Viliejka',),
	},
	{
		'key': 'fotografiia-devochka-vozle-balkonchika#p2',
		'slug': 'fotografiia-devochka-vozle-balkonchika',
		'file': 'downloads/batch83_undated_and_pl_gems/17_fotografiia-devochka-vozle-balkonc_p2.jpg',
		'file_index': 1,
		'filename': 'Little girl beside studio balustrade by Berka Berman (Viliejka, 1920-1939) - Viliejka Museum.jpg',
		'description_en': 'Sepia studio portrait of a small girl in a white dress leaning on a decorative balustrade, bearing the studio stamp "Zaklad fotograficzny / B. BERMANA / Wilejka pow" on the reverse without copyright reservation, Second Polish Republic, 1920-1939 (Viliejka Local Lore Museum).',
		'categories': ('Viliejka', 'Second Polish Republic', '1930s portrait photographs', '1930s photographs of Poland', 'Photographic studios in Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Berman Wilejka balustrade',),
		'dedup_categories': ('Viliejka',),
	},
	{
		'key': 'fotografiia-malchik-s-ochkami#p2',
		'slug': 'fotografiia-malchik-s-ochkami',
		'file': 'downloads/batch83_undated_and_pl_gems/18_fotografiia-malchik-s-ochkami_p2.jpg',
		'file_index': 1,
		'filename': 'Little boy holding eyeglasses beside wicker chair by Berka Berman (Viliejka, 1920-1939) - Viliejka Museum.jpg',
		'description_en': 'Sepia full-length studio portrait of a young boy in a white outfit holding eyeglasses beside a wicker chair, photographed by Berka Berman in Viliejka (Wilejka, Second Polish Republic) in 1920-1939 without copyright reservation (Viliejka Local Lore Museum).',
		'categories': ('Viliejka', 'Second Polish Republic', '1930s portrait photographs', '1930s photographs of Poland', 'Photographic studios in Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Berman Wilejka boy',),
		'dedup_categories': ('Viliejka',),
	},
	{
		'key': 'fotografija-belorusskie-dejateli-v-vilno#p1',
		'slug': 'fotografija-belorusskie-dejateli-v-vilno',
		'file': 'downloads/batch83_undated_and_pl_gems/19_fotografija-belorusskie-dejateli-v.jpg',
		'file_index': 0,
		'filename': 'Belarusian public figures in Wilno including Ivan Chvorast (1930-1939) - Pruzany Palacyk Museum.jpg',
		'description_en': 'Mounted studio group photograph of Belarusian cultural and public figures in Wilno (Vilnius, Second Polish Republic, 1930-1939), including choreographer Ivan Chvorast seated first from right in the front row, without copyright reservation (Pruzany Palacyk Estate Museum).',
		'categories': ('Belarusians in Vilnius', 'Vilnius in the 1930s', 'Second Polish Republic', '1930s photographs of Poland'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Беларускія дзеячы ў Вільні Хвораст',),
		'dedup_categories': ('Belarusians in Vilnius', 'Vilnius in the 1930s'),
	},
	{
		'key': 'fatagrafja-323#p1',
		'slug': 'fatagrafja-323',
		'file': 'downloads/batch83_undated_and_pl_gems/23_fatagrafja-323.jpg',
		'file_index': 0,
		'filename': 'Young woman standing beside etagere by Michal Arcyszewicz (Hrodna, 1931-1939) - Maksim Bahdanovic Museum.jpg',
		'description_en': 'Full-length studio portrait of a young woman standing beside a wooden etagere with flowers, stamped on the reverse "MICHAL ARCYSZEWICZ / Grodno, ul. Orzeskowej" without any copyright reservation, Second Polish Republic, 1931-1939 (cataloged as 1931-1940; Maksim Bahdanovic Museum, Hrodna).',
		'categories': ('Hrodna in the 1930s', 'Second Polish Republic', '1930s portrait photographs', '1930s photographs of Poland', 'Photographic studios in Belarus'),
		'rights_kwargs': {'is_polish_photo_no_notice': True},
		'dedup_queries': ('Michal Arcyszewicz Grodno',),
		'dedup_categories': ('Hrodna in the 1930s',),
	},
	# --- 3. Official BSSR & Polish documents + URAA-safe 1930s Zodziszki booklet (8 files across 3 exhibits) ---
	{
		'key': 'kartachka-spazhiveckaja-3#p1',
		'slug': 'kartachka-spazhiveckaja-3',
		'file': 'downloads/batch83_undated_and_pl_gems/25_kartachka-spazhiveckaja-3_upright.jpg',
		'file_index': 0,
		'filename': 'BSSR official bread ration card and control stub (Oct-Nov 1945) - Lida Museum.jpg',
		'description_en': 'Official Byelorussian SSR bread ration card ("Kartochka na khleb, norma 500 g. v den", October 1945) and November 1945 control stub ("BSSR Kontrolny talon standartnoy spravki na noyabr 1945 g.", cataloged as 1946; orientation corrected 180 deg upright from source scan; Lida Historical and Art Museum).',
		'categories': ('Ration stamps of the Soviet Union', '1945 in Belarus', '1945 in the Soviet Union', 'Lida Historical and Art Museum'),
		'override_creating_times': _ct(1945, 1946, '1945 — 1946 гг.'),
		'rights_kwargs': {'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-BY-exempt', 'allow_post_cutoff_exempt': True},
		'dedup_queries': ('БССР карточка на хлеб 1945',),
		'dedup_categories': ('Ration stamps of the Soviet Union',),
	},
	{
		'key': 'blet-vaenni#p1',
		'slug': 'blet-vaenni',
		'file': 'downloads/batch83_undated_and_pl_gems/26_blet-vaenni.jpg',
		'file_index': 0,
		'filename': 'Second Polish Republic military service book of Adam Maskiewicz personal entries (Grodno County, 1931) - Masty Museum.jpg',
		'description_en': 'Photo-free personal-data spread (pp. 2-3) of the 1931 Second Polish Republic military service book ("Ksiazeczka wojskowa") issued to rifleman Adam Maskiewicz (born 1907 in Daskoucy, Mosty gmina, Grodno county) (Masty State Museum "Forest and Man").',
		'categories': ('Military documents of Poland', 'Military of the Second Polish Republic', '1931 in Poland', 'Masty District'),
		'override_creating_times': _ct(1931, 1931, '1931 г.'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'PL_URAA_1996'},
		'dedup_queries': ('Ksiazeczka wojskowa Maskiewicz Grodno',),
		'dedup_categories': ('Military documents of Poland',),
	},
	{
		'key': 'blet-vaenni#p2',
		'slug': 'blet-vaenni',
		'file': 'downloads/batch83_undated_and_pl_gems/26_blet-vaenni_p2.jpg',
		'file_index': 1,
		'filename': 'Second Polish Republic military service book P.K.U. Grodno registration page (1931) - Masty Museum.jpg',
		'description_en': 'Registration and uniform-sizing page of the 1931 Second Polish Republic military service book ("Ksiazeczka wojskowa", P.K.U. Grodno, reg. No. 1612/Gr.) issued to Adam Maskiewicz of Mosty gmina (Masty State Museum "Forest and Man").',
		'categories': ('Military documents of Poland', 'Military of the Second Polish Republic', '1931 in Poland', 'Masty District'),
		'override_creating_times': _ct(1931, 1931, '1931 г.'),
		'rights_kwargs': {'published_pre_cutoff': True, 'anonymous_published_country': 'PL_URAA_1996'},
		'dedup_queries': ('Ksiazeczka wojskowa P.K.U. Grodno',),
		'dedup_categories': ('Military documents of Poland',),
	},
	{
		'key': 'pamjatka-2#p1',
		'slug': 'pamjatka-2',
		'file': 'downloads/batch83_undated_and_pl_gems/29_pamjatka-2.jpg',
		'file_index': 0,
		'filename': 'Rev. Romuald Dronicz Pamiatka z Zodziszek Wojewodztwa Wilenskiego cover (Wilno, 1930s) - Smarhon Museum.jpg',
		'description_en': 'Illustrated cover of the historical parish booklet "Pamiatka z Zodziszek Wojewodztwa Wilenskiego" by Rev. Romuald Dronicz (1897-1942, parish priest of Zodziszki 1927-1938), printed in Wilno (Vilnius, Second Polish Republic) in the 1930s (Smarhon Museum of Local History).',
		'categories': ('Žodziški', 'Historical images of Žodziški', 'Smarhon District', '1930s books from Poland', 'Books published in Vilnius', 'Polish-language books'),
		'override_creating_times': _ct(1930, 1938, '1930-я гг.'),
		'override_authors': ['Ромуальд Дронич'],
		'rights_kwargs': {'author_death_years': {'Ромуальд Дронич': 1942}},
		'dedup_queries': ('Pamiatka z Zodziszek Dronicz',),
		'dedup_categories': ('Žodziški', 'Historical images of Žodziški'),
	},
	{
		'key': 'pamjatka-2#p2',
		'slug': 'pamjatka-2',
		'file': 'downloads/batch83_undated_and_pl_gems/29_pamjatka-2_p2.jpg',
		'file_index': 1,
		'filename': 'Kapliczka Kurhanska in Pamiatka z Zodziszek by Rev. Romuald Dronicz (Wilno, 1930s) - Smarhon Museum.jpg',
		'description_en': 'Opening page of "Pamiatka z Zodziszek Wojewodztwa Wilenskiego" by Rev. Romuald Dronicz (1897-1942), featuring a photograph of the Kurhanska Chapel ("Kapliczka Kurhanska") and early history of Zodziszki (Wilno, 1930s; Smarhon Museum of Local History).',
		'categories': ('Žodziški', 'Historical images of Žodziški', 'Smarhon District', '1930s books from Poland', 'Polish-language books'),
		'override_creating_times': _ct(1930, 1938, '1930-я гг.'),
		'override_authors': ['Ромуальд Дронич'],
		'rights_kwargs': {'author_death_years': {'Ромуальд Дронич': 1942}},
		'dedup_queries': ('Kapliczka Kurhanska Zodziszki',),
		'dedup_categories': ('Historical images of Žodziški',),
	},
	{
		'key': 'pamjatka-2#p3',
		'slug': 'pamjatka-2',
		'file': 'downloads/batch83_undated_and_pl_gems/29_pamjatka-2_p3.jpg',
		'file_index': 2,
		'filename': 'Church of the Holy Trinity in Zodziszki in Pamiatka z Zodziszek pp. 8-9 by Rev. Romuald Dronicz (Wilno, 1930s) - Smarhon Museum.jpg',
		'description_en': 'Pages 8-9 of "Pamiatka z Zodziszek Wojewodztwa Wilenskiego" by Rev. Romuald Dronicz (1897-1942), recounting the Calvinist and Jesuit history of Zodziszki with photographs of an outdoor service and the Holy Trinity Parish Church (Wilno, 1930s; Smarhon Museum of Local History).',
		'categories': ('Church of the Holy Trinity (Žodziški)', 'Historical images of Žodziški', 'Žodziški', '1930s books from Poland', 'Polish-language books'),
		'override_creating_times': _ct(1930, 1938, '1930-я гг.'),
		'override_authors': ['Ромуальд Дронич'],
		'rights_kwargs': {'author_death_years': {'Ромуальд Дронич': 1942}},
		'dedup_queries': ('Kosciol parafjalny w Zodziszkach',),
		'dedup_categories': ('Church of the Holy Trinity (Žodziški)', 'Historical images of Žodziški'),
	},
	{
		'key': 'pamjatka-2#p4',
		'slug': 'pamjatka-2',
		'file': 'downloads/batch83_undated_and_pl_gems/29_pamjatka-2_p4.jpg',
		'file_index': 3,
		'filename': 'Restored interior of Holy Trinity Church in Zodziszki in Pamiatka z Zodziszek pp. 10-11 by Rev. Romuald Dronicz (Wilno, 1930s) - Smarhon Museum.jpg',
		'description_en': 'Pages 10-11 of "Pamiatka z Zodziszek Wojewodztwa Wilenskiego" by Rev. Romuald Dronicz (1897-1942), with a photograph of the restored interior of the Holy Trinity Parish Church in Zodziszki ("Wnetrze odrestaurowanego kosciola parafjalnego w Zodziszkach") (Wilno, 1930s; Smarhon Museum of Local History).',
		'categories': ('Church of the Holy Trinity (Žodziški)', 'Historical images of Žodziški', 'Žodziški', 'Roman Catholic churches in Belarus', '1930s books from Poland'),
		'override_creating_times': _ct(1930, 1938, '1930-я гг.'),
		'override_authors': ['Ромуальд Дронич'],
		'rights_kwargs': {'author_death_years': {'Ромуальд Дронич': 1942}},
		'dedup_queries': ('Wnetrze odrestaurowanego kosciola Zodziszki',),
		'dedup_categories': ('Church of the Holy Trinity (Žodziški)',),
	},
	{
		'key': 'pamjatka-2#p5',
		'slug': 'pamjatka-2',
		'file': 'downloads/batch83_undated_and_pl_gems/29_pamjatka-2_p5.jpg',
		'file_index': 4,
		'filename': 'Gmina Zodziszki statistics and Belarusian language in church in Pamiatka z Zodziszek pp. 24-25 (Wilno, 1930s) - Smarhon Museum.jpg',
		'description_en': 'Pages 24-25 of "Pamiatka z Zodziszek Wojewodztwa Wilenskiego" by Rev. Romuald Dronicz (1897-1942), including the end of art historian Dr. Mieczyslaw Skrudlik\'s (1887-1941) note on the church restoration, demographic statistics of Gmina Zodziszki, and the section "Jezyk bialoruski w kosciele" ("Belarusian language in the church") (Wilno, 1930s; Smarhon Museum of Local History).',
		'categories': ('Žodziški', 'Historical images of Žodziški', 'Smarhon District', '1930s books from Poland', 'Books published in Vilnius', 'Polish-language books'),
		'override_creating_times': _ct(1930, 1938, '1930-я гг.'),
		'override_authors': ['Ромуальд Дронич', 'Mieczysław Skrudlik'],
		'rights_kwargs': {'author_death_years': {'Ромуальд Дронич': 1942, 'Mieczysław Skrudlik': 1941}},
		'dedup_queries': ('Gmina Zodziska Jezyk bialoruski w kosciele',),
		'dedup_categories': ('Historical images of Žodziški',),
	},
]


def main() -> None:
	'''Validate, deduplicate, upload, and live-audit Batch 83 items.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))

	import pywikibot

	pywikibot.config.usernames['commons']['commons'] = 'Vitaly Zdanevich'
	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	meta_list = json.loads(Path('downloads/batch83_undated_and_pl_gems/meta.json').read_text(encoding='utf-8'))
	meta_by_slug = {m['slug']: m for m in meta_list}

	all_cats = sorted({f'Category:{c}' for it in ITEMS for c in it['categories']} | {f'Category:{DKMF_COMMON_CATEGORY}'})
	missing_or_bad: list[str] = []
	for i in range(0, len(all_cats), 40):
		chunk = all_cats[i:i + 40]
		res = commons_site.simple_request(
			action='query',
			titles='|'.join(chunk),
			prop='templates|info',
			tltemplates='Template:Category redirect',
			tllimit='max',
		).submit()
		for p in res.get('query', {}).get('pages', {}).values():
			t = p.get('title', '')
			if 'missing' in p:
				missing_or_bad.append(f'MISSING: {t}')
			elif p.get('templates'):
				missing_or_bad.append(f'SOFT_REDIR: {t}')
			elif 'redirect' in p:
				missing_or_bad.append(f'HARD_REDIR: {t}')
	if missing_or_bad:
		raise RuntimeError('Category validation errors:\n' + '\n'.join(missing_or_bad))

	receipts_path = Path('batch83_receipts.json')
	receipts: list[dict[str, Any]] = (
		json.loads(receipts_path.read_text(encoding='utf-8'))
		if receipts_path.exists() and not dry_run
		else []
	)
	done_keys = {r.get('key', r['slug']) for r in receipts}
	dedup_cache: dict[str, Any] = {}
	seen_filenames: set[str] = set()
	total = len(ITEMS)

	for pos, item in enumerate(ITEMS, 1):
		key = item['key']
		slug = item['slug']
		fname = item['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate target filename: {fname}')
		seen_filenames.add(fname)
		if len(fname.encode('utf-8')) > 235:
			raise ValueError(f'Filename too long: {fname}')

		m = meta_by_slug[slug]
		raw_copy = dict(m['raw'])
		if 'override_creating_times' in item:
			raw_copy['CreatingTimes'] = item['override_creating_times']
		if 'override_authors' in item:
			raw_copy['Authors'] = item['override_authors']
		rec = parse_exhibit_json(raw_copy)

		if not dry_run and key in done_keys:
			print(f'[{pos}/{total}] SKIP already processed {key}', flush=True)
			continue

		dec = rights.evaluate_rights(
			rec,
			visual_2d_verified=True,
			current_year=2026,
			**item['rights_kwargs'],
		)
		if not dec.eligible:
			raise RuntimeError(f'Rights blocked {key}: {dec.reason}')

		fpath = Path(item['file'])
		if not fpath.exists():
			raise FileNotFoundError(f'Missing image file for {key}: {fpath}')
		img_bytes = fpath.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()
		with Image.open(fpath) as im:
			img_w, img_h = im.size
		dims_tag = f'{img_w}x{img_h} px'

		file_idx = int(item.get('file_index', 0))
		all_files = m.get('all_files', [])
		img_url = all_files[file_idx]['url'] if file_idx < len(all_files) else (rec.image_urls[0] if rec.image_urls else '')

		wt = build_commons_wikitext(
			rec,
			dec,
			description_en=item['description_en'],
			categories=item['categories'],
			use_artwork_template=False,
			image_url=img_url,
		)
		if f'[[Category:{DKMF_COMMON_CATEGORY}]]' not in wt:
			raise RuntimeError(f'Missing shared category for {key}')

		if dry_run:
			tag = dec.license_wikitext.replace('\n', ' + ')
			print(f'[{pos}/{total}] DRY-RUN OK: ({dims_tag}) {fname} | {tag}', flush=True)
			continue

		if item.get('dedup_queries') or item.get('dedup_categories'):
			matches = find_commons_higher_res_matches(
				commons_site,
				fpath,
				search_queries=item.get('dedup_queries', ()),
				categories=item.get('dedup_categories', ()),
				max_hamming=10,
				cache=dedup_cache,
			)
			if matches:
				top = matches[0]
				print(
					f'[{pos}/{total}] SKIP higher/equal-res exists {key}: '
					f'{top["title"]} ({top["width"]}x{top["height"]}, d={top["hamming"]})',
					flush=True,
				)
				receipts.append({
					'key': key,
					'slug': slug,
					'status': 'commons_higher_res_exists',
					'existing_title': top['title'],
					'existing_width': top['width'],
					'existing_height': top['height'],
					'hamming': top['hamming'],
					'local_width': img_w,
					'local_height': img_h,
					'source_url': rec.detail_url,
				})
				receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
				continue

		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{pos}/{total}] SKIP dup SHA-1 {key}: {dups}', flush=True)
			receipts.append({
				'key': key,
				'slug': slug,
				'status': 'duplicate_sha1',
				'existing': dups,
				'sha1': sha1_hex,
				'source_url': rec.detail_url,
			})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			continue

		summary = f'Upload public domain 2D museum artifact ({dims_tag}) from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
		result = upload_to_commons(
			local_path=fpath,
			target_filename=fname,
			wikitext=wt,
			summary=summary,
		)
		if result['sha1'].lower() != sha1_hex.lower() or result['size'] != len(img_bytes):
			raise RuntimeError(f'Post-upload verification mismatch for {key}: {result}')

		receipts.append({
			'key': key,
			'slug': slug,
			'status': 'uploaded',
			'commons_title': result['title'],
			'commons_url': result['url'],
			'sha1': sha1_hex,
			'bytes': len(img_bytes),
			'width': img_w,
			'height': img_h,
			'license': dec.license_wikitext,
			'source_url': rec.detail_url,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{pos}/{total}] UPLOADED {result["title"]} ({dims_tag})', flush=True)
		time.sleep(0.5)

	if dry_run:
		print(f'BATCH 83 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
	print(f'BATCH 83 LIVE AUDIT: uploaded={len(uploaded_titles)}/{total} warnings={len(bad)} redlinks={len(redlinks)}', flush=True)
	if bad or redlinks:
		print('BAD:', bad, 'REDLINKS:', redlinks, flush=True)
		sys.exit(1)


if __name__ == '__main__':
	main()
