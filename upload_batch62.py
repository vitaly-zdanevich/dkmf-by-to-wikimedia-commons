'''Upload Batch 62 (111 visually verified pre-1931 European postage stamps from Baranavichy Museum on dkmf.by).

Covers:
- 34 Hungarian Harvesters ("Aratók", 1916-1924) stamps designed by Ödön Tull (1870-1911; PD-old-auto-expired|deathyear=1911),
  including Hungarian Republic ("Köztársaság"), Hungarian Soviet Republic ("Magyar Tanácsköztársaság"), Baranya 1919,
  Romanian occupation seal ("Regatul României"), Archduke Joseph 1917 war exhibition, and 1923 "Portó 30 korona" overprints
- 23 Hungarian Turul (1906-1916) stamps designed by János Böhm (1860-1944; PD-old-auto-expired|deathyear=1944),
  including 1913-1915 Flood Relief and War Charity ("Hadi segély") overprints
- 8 Kingdom of Bavaria stamps (1911 Prince Regent Luitpold & 1914-1920 King Ludwig III) designed by
  Fritz August von Kaulbach (1850-1920; PD-old-auto-expired|deathyear=1920)
- 2 Kingdom/Free People's State of Württemberg official numeral stamps (1917-1919; anonymous 1875 official design,
  PD-US-expired + PD-anon-70-EU)
- 44 Kingdom of Serbia (1911) and Kingdom of Serbs, Croats and Slovenes / Yugoslavia (1919-1927) stamps
  (King Peter I, 1919 Verigar/Chainbreaker and Allegory of Freedom issues, Prince Regent / King Alexander I, Postage Due;
  PD-US-expired + PD-Yugoslavia)

Excluded from the 119-item download pool:
- #10, #13, #15 (1920 Budapest wheat-sheaf pictorial overprint — unverified engraver death year)
- #18 (1920 Bavaria 40 Pfennig Waterwheel — unverified artist death year)
- #72 (Hungary 5 fillér crown numeral — unverified designer)
- #117, #118 (Latvia 1920/1923 — Commons CRT flags Latvian stamps unless artist died >70 years ago)
- #119 (Uruguay 1919 — unverified designer and punched damage)

Supports `--dry-run`, SHA-1 deduplication, cached denomination-specific Commons higher-res deduplication,
incremental receipts in `batch62_receipts.json`, and a post-upload live Commons audit.
'''

import hashlib
import json
import os
from pathlib import Path
import sys
import time
from typing import Any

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


SKIP_IDXS = frozenset({10, 13, 15, 18, 72, 117, 118, 119})

# Explicit verified metadata per stamp index where denomination/overprint/variant needs exact English phrasing.
STAMP_SPECS: list[tuple[int, str, str, tuple[str, ...], dict[str, Any], tuple[str, ...]]] = [
	# --- Hungarian Soviet Republic / Republic / Baranya / Romanian Occupation Harvesters (Ödön Tull, d. 1911) ---
	(1, 'Hungary 1919 Harvesters 10 filler red stamp (Magyar Posta) - Baranavichy Museum.jpg',
		'1919 Hungarian 10 fillér "Harvesters" (Aratók) definitive postage stamp inscribed "MAGYAR POSTA", designed by Ödön Tull (1870-1911) (Baranavičy Regional Museum).',
		('1919 stamps of Hungary', 'Stamps of the Hungarian Soviet Republic', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary 1919 10 filler',)),
	(2, 'Hungary 1919 Harvesters 2 filler brown-orange stamp (Magyar Posta) - Baranavichy Museum.jpg',
		'1919 Hungarian 2 fillér "Harvesters" (Aratók) definitive postage stamp inscribed "MAGYAR POSTA", designed by Ödön Tull (1870-1911) (Baranavičy Regional Museum).',
		('1919 stamps of Hungary', 'Stamps of the Hungarian Soviet Republic', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary 1919 2 filler',)),
	(3, 'Hungary 1919 Harvesters 2 filler Koztarsasag overprint stamp - Baranavichy Museum.jpg',
		'1919 Hungarian 2 fillér "Harvesters" (Aratók) postage stamp overprinted "KÖZTÁRSASÁG" (Republic), designed by Ödön Tull (1870-1911) (Baranavičy Regional Museum).',
		('1919 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary Koztarsasag 2 filler',)),
	(4, 'Hungary 1919 Harvesters 3 filler Koztarsasag overprint stamp - Baranavichy Museum.jpg',
		'1919 Hungarian 3 fillér "Harvesters" (Aratók) postage stamp overprinted "KÖZTÁRSASÁG" (Republic), designed by Ödön Tull (1870-1911) (Baranavičy Regional Museum).',
		('1919 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary Koztarsasag 3 filler',)),
	(5, 'Hungary 1919 Harvesters 4 filler Koztarsasag overprint stamp - Baranavichy Museum.jpg',
		'1919 Hungarian 4 fillér "Harvesters" (Aratók) postage stamp overprinted "KÖZTÁRSASÁG" (Republic), designed by Ödön Tull (1870-1911) (Baranavičy Regional Museum).',
		('1919 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary Koztarsasag 4 filler',)),
	(6, 'Hungary 1919 Harvesters 5 filler green stamp (Magyar Posta) - Baranavichy Museum.jpg',
		'1919 Hungarian 5 fillér "Harvesters" (Aratók) definitive postage stamp inscribed "MAGYAR POSTA", designed by Ödön Tull (1870-1911) (Baranavičy Regional Museum).',
		('1919 stamps of Hungary', 'Stamps of the Hungarian Soviet Republic', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary 1919 5 filler',)),
	(7, 'Hungary 1919 Harvesters 6 filler blue-green stamp (Magyar Posta) - Baranavichy Museum.jpg',
		'1919 Hungarian 6 fillér "Harvesters" (Aratók) definitive postage stamp inscribed "MAGYAR POSTA", designed by Ödön Tull (1870-1911) (Baranavičy Regional Museum).',
		('1919 stamps of Hungary', 'Stamps of the Hungarian Soviet Republic', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary 1919 6 filler',)),
	(8, 'Hungary 1919 Harvesters 6 filler Koztarsasag overprint stamp - Baranavichy Museum.jpg',
		'1919 Hungarian 6 fillér "Harvesters" (Aratók) postage stamp overprinted "KÖZTÁRSASÁG" (Republic), designed by Ödön Tull (1870-1911) (Baranavičy Regional Museum).',
		('1919 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary Koztarsasag 6 filler',)),
	(9, 'Hungary 1919-1920 Harvesters 10 filler Romanian occupation Bani overprint stamp - Baranavichy Museum.jpg',
		'1919-1920 Hungarian 10 fillér "Harvesters" (Aratók) stamp designed by Ödön Tull (1870-1911) with official Kingdom of Romania occupation seal overprint "REGATUL ROMANIEI / Bani" (Baranavičy Regional Museum).',
		('1919 stamps of Hungary', '1920 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary 1919 10 Bani Romania',)),
	(11, 'Hungary 1919-1920 Harvesters 10 filler Magyar Tanacskoztarsasag overprint stamp - Baranavichy Museum.jpg',
		'1919-1920 Hungarian 10 fillér "Harvesters" (Aratók) stamp designed by Ödön Tull (1870-1911) overprinted "MAGYAR TANÁCS-KÖZTÁRSASÁG" (Hungarian Soviet Republic) (Baranavičy Regional Museum).',
		('1919 stamps of Hungary', '1920 stamps of Hungary', 'Stamps of the Hungarian Soviet Republic', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Magyar Tanacskoztarsasag 10 filler',)),
	(12, 'Hungary 1919-1920 Harvesters 3 filler Romanian occupation Bani overprint stamp - Baranavichy Museum.jpg',
		'1919-1920 Hungarian 3 fillér "Harvesters" (Aratók) stamp designed by Ödön Tull (1870-1911) with official Kingdom of Romania occupation seal overprint "REGATUL ROMANIEI / Bani" (Baranavičy Regional Museum).',
		('1919 stamps of Hungary', '1920 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary 1919 3 Bani Romania',)),
	(14, 'Hungary 1919-1920 Harvesters 3 filler Magyar Tanacskoztarsasag overprint stamp - Baranavichy Museum.jpg',
		'1919-1920 Hungarian 3 fillér "Harvesters" (Aratók) stamp designed by Ödön Tull (1870-1911) overprinted "MAGYAR TANÁCS-KÖZTÁRSASÁG" (Hungarian Soviet Republic) (Baranavičy Regional Museum).',
		('1919 stamps of Hungary', '1920 stamps of Hungary', 'Stamps of the Hungarian Soviet Republic', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Magyar Tanacskoztarsasag 3 filler',)),
	(16, 'Hungary 1919-1920 Harvesters 5 filler overprinted 45 Baranya 1919 stamp - Baranavichy Museum.jpg',
		'1919-1920 Hungarian 5 fillér "Harvesters" (Aratók) stamp designed by Ödön Tull (1870-1911) surcharged "45 / Baranya / 1919" during the Serbian-Hungarian Baranya occupation (Baranavičy Regional Museum).',
		('1919 stamps of Hungary', '1920 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Baranya 1919 45 filler',)),

	# --- Württemberg Official Numeral Stamps (anonymous 1875 design, PD-US-expired + PD-anon-70-EU) ---
	(17, 'Wurttemberg 1919 official 15 Pfennig Volksstaat Wurttemberg overprint stamp - Baranavichy Museum.jpg',
		'1919 Free People\'s State of Württemberg 15 Pfennig official postage stamp (1875 anonymous Kingdom of Württemberg numeral/ornament design overprinted "Volksstaat Württemberg") (Baranavičy Regional Museum).',
		('Stamps of Württemberg',),
		{'anonymous_published_country': 'EU'}, ('Volksstaat Wurttemberg 15 Pfennig',)),
	(26, 'Wurttemberg 1917-1919 official 2.5 Pfennig surcharged 2 Pfennig stamp - Baranavichy Museum.jpg',
		'1917-1919 Kingdom of Württemberg 2 1/2 Pfennig official postage stamp (1875 anonymous numeral/ornament design surcharged with blue "2") (Baranavičy Regional Museum).',
		('Stamps of Württemberg',),
		{'anonymous_published_country': 'EU'}, ('Wurttemberg 2 Pfennig official',)),

	# --- Kingdom of Bavaria Luitpold & Ludwig III (Fritz August von Kaulbach, 1850-1920) ---
	(19, 'Bavaria 1911 Prince Regent Luitpold 90th Birthday 10 Pfennig stamp - Baranavichy Museum.jpg',
		'1911 Kingdom of Bavaria 10 Pfennig postage stamp commemorating the 90th birthday of Prince Regent Luitpold (12 March 1911), designed by Fritz August von Kaulbach (1850-1920) (Baranavičy Regional Museum).',
		('Stamps of Bavaria',),
		{'force_authors': ['Fritz August von Kaulbach'], 'author_death_year': 1920}, ('Bayern 1911 Luitpold 10 Pf',)),
	(20, 'Bavaria 1914 King Ludwig III 25 Pfennig grey stamp - Baranavichy Museum.jpg',
		'1914 Kingdom of Bavaria 25 Pfennig King Ludwig III definitive postage stamp, designed by Fritz August von Kaulbach (1850-1920) (Baranavičy Regional Museum).',
		('Ludwig III of Bavaria on stamps', 'Stamps of Bavaria'),
		{'force_authors': ['Fritz August von Kaulbach'], 'author_death_year': 1920}, ('Bayern 1914 25 Pf Ludwig',)),
	(21, 'Bavaria 1914 King Ludwig III 30 Pfennig orange stamp - Baranavichy Museum.jpg',
		'1914 Kingdom of Bavaria 30 Pfennig King Ludwig III definitive postage stamp, designed by Fritz August von Kaulbach (1850-1920) (Baranavičy Regional Museum).',
		('Ludwig III of Bavaria on stamps', 'Stamps of Bavaria'),
		{'force_authors': ['Fritz August von Kaulbach'], 'author_death_year': 1920}, ('Bayern 1914 30 Pf Ludwig',)),
	(22, 'Bavaria 1914 King Ludwig III 40 Pfennig olive stamp - Baranavichy Museum.jpg',
		'1914 Kingdom of Bavaria 40 Pfennig King Ludwig III definitive postage stamp, designed by Fritz August von Kaulbach (1850-1920) (Baranavičy Regional Museum).',
		('Ludwig III of Bavaria on stamps', 'Stamps of Bavaria'),
		{'force_authors': ['Fritz August von Kaulbach'], 'author_death_year': 1920}, ('Bayern 1914 40 Pf Ludwig',)),
	(23, 'Bavaria 1914 King Ludwig III 60 Pfennig green stamp - Baranavichy Museum.jpg',
		'1914 Kingdom of Bavaria 60 Pfennig King Ludwig III definitive postage stamp, designed by Fritz August von Kaulbach (1850-1920) (Baranavičy Regional Museum).',
		('Ludwig III of Bavaria on stamps', 'Stamps of Bavaria'),
		{'force_authors': ['Fritz August von Kaulbach'], 'author_death_year': 1920}, ('Bayern 1914 60 Pf Ludwig',)),
	(24, 'Bavaria 1914 King Ludwig III 80 Pfennig violet stamp - Baranavichy Museum.jpg',
		'1914 Kingdom of Bavaria 80 Pfennig King Ludwig III definitive postage stamp, designed by Fritz August von Kaulbach (1850-1920) (Baranavičy Regional Museum).',
		('Ludwig III of Bavaria on stamps', 'Stamps of Bavaria'),
		{'force_authors': ['Fritz August von Kaulbach'], 'author_death_year': 1920}, ('Bayern 1914 80 Pf Ludwig',)),
	(25, 'Bavaria 1914 King Ludwig III 20 Pfennig blue stamp - Baranavichy Museum.jpg',
		'1914 Kingdom of Bavaria 20 Pfennig King Ludwig III definitive postage stamp, designed by Fritz August von Kaulbach (1850-1920) (Baranavičy Regional Museum).',
		('Ludwig III of Bavaria on stamps', 'Stamps of Bavaria'),
		{'force_authors': ['Fritz August von Kaulbach'], 'author_death_year': 1920}, ('Bayern 1914 20 Pf Ludwig',)),
	(27, 'Bavaria 1919-1920 King Ludwig III 15 Pfennig Freistaat Bayern war-disabled charity overprint stamp - Baranavichy Museum.jpg',
		'1919-1920 Bavaria 15 Pfennig King Ludwig III stamp designed by Fritz August von Kaulbach (1850-1920), overprinted "5 Pf. für Kriegsbeschädigte / Freistaat Bayern" (Baranavičy Regional Museum).',
		('Ludwig III of Bavaria on stamps', 'Stamps of Bavaria'),
		{'force_authors': ['Fritz August von Kaulbach'], 'author_death_year': 1920}, ('Freistaat Bayern 15 Pf Kriegsbeschadigte',)),

	# --- Kingdom of Hungary Inflation Harvesters 1921-1924 (Ödön Tull, d. 1911) ---
	(28, 'Hungary 1921 Harvesters 2 korona blue-green stamp - Baranavichy Museum.jpg',
		'1921 Kingdom of Hungary 2 korona "Harvesters" (Aratók) definitive postage stamp designed by Ödön Tull (1870-1911) (Baranavičy Regional Museum).',
		('1921 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary 1921 2 korona',)),
	(29, 'Hungary 1921 Harvesters 4 korona red-orange stamp - Baranavichy Museum.jpg',
		'1921 Kingdom of Hungary 4 korona "Harvesters" (Aratók) definitive postage stamp designed by Ödön Tull (1870-1911) (Baranavičy Regional Museum).',
		('1921 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary 1921 4 korona',)),
	(30, 'Hungary 1922 Harvesters 1 korona green stamp - Baranavichy Museum.jpg',
		'1922 Kingdom of Hungary 1 korona "Harvesters" (Aratók) definitive postage stamp designed by Ödön Tull (1870-1911) (Baranavičy Regional Museum).',
		('1922 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary 1922 1 korona',)),
	(31, 'Hungary 1922 Harvesters 25 korona orange stamp - Baranavichy Museum.jpg',
		'1922 Kingdom of Hungary 25 korona "Harvesters" (Aratók) definitive postage stamp designed by Ödön Tull (1870-1911) (Baranavičy Regional Museum).',
		('1922 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary 1922 25 korona',)),
	(32, 'Hungary 1922 Harvesters 4.5 korona violet stamp - Baranavichy Museum.jpg',
		'1922 Kingdom of Hungary 4 1/2 korona "Harvesters" (Aratók) definitive postage stamp designed by Ödön Tull (1870-1911) (Baranavičy Regional Museum).',
		('1922 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary 1922 4.5 korona',)),
	(33, 'Hungary 1922 Harvesters 5 filler orange-brown stamp - Baranavichy Museum.jpg',
		'1922 Kingdom of Hungary 5 fillér orange-brown "Harvesters" (Aratók) definitive postage stamp designed by Ödön Tull (1870-1911) (Baranavičy Regional Museum).',
		('1922 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary 1922 5 filler',)),
	(34, 'Hungary 1922 Harvesters 5 korona brown stamp (postmarked specimen 1) - Baranavichy Museum.jpg',
		'1922 Kingdom of Hungary 5 korona brown "Harvesters" (Aratók) definitive postage stamp designed by Ödön Tull (1870-1911) (Baranavičy Regional Museum).',
		('1922 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary 1922 5 korona',)),
	(35, 'Hungary 1922 Harvesters 5 korona dark brown stamp (specimen 2) - Baranavichy Museum.jpg',
		'1922 Kingdom of Hungary 5 korona dark brown "Harvesters" (Aratók) definitive postage stamp designed by Ödön Tull (1870-1911) (Baranavičy Regional Museum).',
		('1922 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary 1922 5 korona',)),
	(36, 'Hungary 1923 Harvesters 1.5 korona overprinted Porto 30 korona postage due stamp - Baranavichy Museum.jpg',
		'1923 Kingdom of Hungary 1 1/2 korona "Harvesters" (Aratók) stamp designed by Ödön Tull (1870-1911), surcharged in red "PORTÓ / 30 / KORONA" for postage due (Baranavičy Regional Museum).',
		('1923 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary 1923 Porto 30 korona',)),
	(37, 'Hungary 1924 Harvesters 100 korona claret inflation stamp - Baranavichy Museum.jpg',
		'1924 Kingdom of Hungary 100 korona "Harvesters" (Aratók) inflation-era postage stamp designed by Ödön Tull (1870-1911) (Baranavičy Regional Museum).',
		('1924 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary 1924 100 korona',)),
	(38, 'Hungary 1924 Harvesters 200 korona green inflation stamp - Baranavichy Museum.jpg',
		'1924 Kingdom of Hungary 200 korona "Harvesters" (Aratók) inflation-era postage stamp designed by Ödön Tull (1870-1911) (Baranavičy Regional Museum).',
		('1924 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary 1924 200 korona',)),
	(39, 'Hungary 1924 Harvesters 350 korona violet inflation stamp - Baranavichy Museum.jpg',
		'1924 Kingdom of Hungary 350 korona "Harvesters" (Aratók) inflation-era postage stamp designed by Ödön Tull (1870-1911) (Baranavičy Regional Museum).',
		('1924 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary 1924 350 korona',)),
	(40, 'Hungary 1924 Harvesters 500 korona blue inflation stamp - Baranavichy Museum.jpg',
		'1924 Kingdom of Hungary 500 korona "Harvesters" (Aratók) inflation-era postage stamp designed by Ödön Tull (1870-1911) (Baranavičy Regional Museum).',
		('1924 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary 1924 500 korona',)),
	(41, 'Hungary 1924 Harvesters 600 korona olive-brown inflation stamp - Baranavichy Museum.jpg',
		'1924 Kingdom of Hungary 600 korona "Harvesters" (Aratók) inflation-era postage stamp designed by Ödön Tull (1870-1911) (Baranavičy Regional Museum).',
		('1924 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary 1924 600 korona',)),
	(42, 'Hungary 1924 Harvesters 800 korona yellow-orange inflation stamp - Baranavichy Museum.jpg',
		'1924 Kingdom of Hungary 800 korona "Harvesters" (Aratók) inflation-era postage stamp designed by Ödön Tull (1870-1911) (Baranavičy Regional Museum).',
		('1924 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary 1924 800 korona',)),

	# --- Kingdom of Hungary Turul 1906-1916 (János Böhm, 1860-1944) ---
	(43, 'Hungary 1905-1906 Turul 20 filler brown stamp - Baranavichy Museum.jpg',
		'1905-1906 Kingdom of Hungary 20 fillér "Turul" definitive postage stamp depicting the mythical Turul bird and the Holy Crown of Hungary, designed by János Böhm (1860-1944) (Baranavičy Regional Museum).',
		('1906 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['János Böhm'], 'author_death_year': 1944}, ('Hungary Turul 20 filler',)),
	(44, 'Hungary 1905-1906 Turul 50 filler lake-red stamp - Baranavichy Museum.jpg',
		'1905-1906 Kingdom of Hungary 50 fillér "Turul" definitive postage stamp designed by János Böhm (1860-1944) (Baranavičy Regional Museum).',
		('1906 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['János Böhm'], 'author_death_year': 1944}, ('Hungary Turul 50 filler',)),
	(45, 'Hungary 1908 Turul 3 filler orange stamp - Baranavichy Museum.jpg',
		'1908 Kingdom of Hungary 3 fillér "Turul" definitive postage stamp designed by János Böhm (1860-1944) (Baranavičy Regional Museum).',
		('1908 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['János Böhm'], 'author_death_year': 1944}, ('Hungary Turul 3 filler',)),
	(46, 'Hungary 1908 Turul 30 filler orange-brown stamp - Baranavichy Museum.jpg',
		'1908 Kingdom of Hungary 30 fillér "Turul" definitive postage stamp designed by János Böhm (1860-1944) (Baranavičy Regional Museum).',
		('1908 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['János Böhm'], 'author_death_year': 1944}, ('Hungary Turul 30 filler',)),
	(47, 'Hungary 1908 Turul 5 filler green stamp - Baranavichy Museum.jpg',
		'1908 Kingdom of Hungary 5 fillér "Turul" definitive postage stamp designed by János Böhm (1860-1944) (Baranavičy Regional Museum).',
		('1908 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['János Böhm'], 'author_death_year': 1944}, ('Hungary Turul 5 filler',)),
	(48, 'Hungary 1908 Turul 60 filler green stamp - Baranavichy Museum.jpg',
		'1908 Kingdom of Hungary 60 fillér "Turul" definitive postage stamp designed by János Böhm (1860-1944) (Baranavičy Regional Museum).',
		('1908 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['János Böhm'], 'author_death_year': 1944}, ('Hungary Turul 60 filler',)),
	(49, 'Hungary 1913 Turul 10 plus 2 filler Flood Relief charity stamp - Baranavichy Museum.jpg',
		'1913 Kingdom of Hungary 10+2 fillér Flood Relief semi-postal stamp ("Árvízkárosultaknak külön 2 fillér") based on the Turul design by János Böhm (1860-1944) (Baranavičy Regional Museum).',
		('1913 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['János Böhm'], 'author_death_year': 1944}, ('Hungary 1913 10 filler flood charity',)),
	(50, 'Hungary 1913 Turul 2 plus 2 filler Flood Relief charity stamp - Baranavichy Museum.jpg',
		'1913 Kingdom of Hungary 2+2 fillér Flood Relief semi-postal stamp ("Árvízkárosultaknak külön 2 fillér") based on the Turul design by János Böhm (1860-1944) (Baranavičy Regional Museum).',
		('1913 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['János Böhm'], 'author_death_year': 1944}, ('Hungary 1913 2 filler flood charity',)),
	(51, 'Hungary 1913 Turul 5 plus 2 filler Flood Relief charity stamp - Baranavichy Museum.jpg',
		'1913 Kingdom of Hungary 5+2 fillér Flood Relief semi-postal stamp ("Árvízkárosultaknak külön 2 fillér") based on the Turul design by János Böhm (1860-1944) (Baranavičy Regional Museum).',
		('1913 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['János Böhm'], 'author_death_year': 1944}, ('Hungary 1913 5 filler flood charity',)),
	(52, 'Hungary 1913 Turul 12 filler yellow-brown stamp - Baranavichy Museum.jpg',
		'1913 Kingdom of Hungary 12 fillér yellow-brown "Turul" definitive postage stamp designed by János Böhm (1860-1944) (Baranavičy Regional Museum).',
		('1913 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['János Böhm'], 'author_death_year': 1944}, ('Hungary 1913 Turul 12 filler',)),
	(53, 'Hungary 1913 Turul 1 filler slate stamp - Baranavichy Museum.jpg',
		'1913 Kingdom of Hungary 1 fillér slate "Turul" definitive postage stamp designed by János Böhm (1860-1944) (Baranavičy Regional Museum).',
		('1913 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['János Böhm'], 'author_death_year': 1944}, ('Hungary 1913 Turul 1 filler',)),
	(54, 'Hungary 1913 Turul 12 filler violet stamp - Baranavichy Museum.jpg',
		'1913 Kingdom of Hungary 12 fillér violet "Turul" definitive postage stamp designed by János Böhm (1860-1944) (Baranavičy Regional Museum).',
		('1913 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['János Böhm'], 'author_death_year': 1944}, ('Hungary 1913 Turul 12 filler violet',)),
	(55, 'Hungary 1913 Turul 16 filler grey-green stamp - Baranavichy Museum.jpg',
		'1913 Kingdom of Hungary 16 fillér grey-green "Turul" definitive postage stamp designed by János Böhm (1860-1944) (Baranavičy Regional Museum).',
		('1913 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['János Böhm'], 'author_death_year': 1944}, ('Hungary 1913 Turul 16 filler',)),
	(56, 'Hungary 1913 Turul 2 filler olive-yellow stamp - Baranavichy Museum.jpg',
		'1913 Kingdom of Hungary 2 fillér olive-yellow "Turul" definitive postage stamp designed by János Böhm (1860-1944) (Baranavičy Regional Museum).',
		('1913 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['János Böhm'], 'author_death_year': 1944}, ('Hungary 1913 Turul 2 filler',)),
	(57, 'Hungary 1913 Turul 50 filler lake-red on blue paper stamp - Baranavichy Museum.jpg',
		'1913 Kingdom of Hungary 50 fillér lake-red "Turul" definitive postage stamp designed by János Böhm (1860-1944) (Baranavičy Regional Museum).',
		('1913 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['János Böhm'], 'author_death_year': 1944}, ('Hungary 1913 Turul 50 filler',)),
	(58, 'Hungary 1913 Turul 6 filler olive stamp - Baranavichy Museum.jpg',
		'1913 Kingdom of Hungary 6 fillér olive "Turul" definitive postage stamp designed by János Böhm (1860-1944) (Baranavičy Regional Museum).',
		('1913 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['János Böhm'], 'author_death_year': 1944}, ('Hungary 1913 Turul 6 filler',)),
	(59, 'Hungary 1913 Turul 60 filler green on rose paper stamp - Baranavichy Museum.jpg',
		'1913 Kingdom of Hungary 60 fillér green-on-rose "Turul" definitive postage stamp designed by János Böhm (1860-1944) (Baranavičy Regional Museum).',
		('1913 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['János Böhm'], 'author_death_year': 1944}, ('Hungary 1913 Turul 60 filler',)),
	(60, 'Hungary 1914 Turul 10 plus 2 filler War Charity Hadi segely overprint stamp - Baranavichy Museum.jpg',
		'1914 Kingdom of Hungary 10+2 fillér Turul semi-postal stamp designed by János Böhm (1860-1944), overprinted "Hadi segély / Özvegyeknek és árváknak két (2) fillér" (War Aid for Widows and Orphans) (Baranavičy Regional Museum).',
		('1914 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['János Böhm'], 'author_death_year': 1944}, ('Hungary 1914 Hadi segely 10 filler',)),
	(61, 'Hungary 1914 Turul 5 plus 2 filler War Charity Hadi segely overprint stamp - Baranavichy Museum.jpg',
		'1914 Kingdom of Hungary 5+2 fillér Turul semi-postal stamp designed by János Böhm (1860-1944), overprinted "Hadi segély / Özvegyeknek és árváknak két (2) fillér" (War Aid for Widows and Orphans) (Baranavičy Regional Museum).',
		('1914 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['János Böhm'], 'author_death_year': 1944}, ('Hungary 1914 Hadi segely 5 filler',)),
	(62, 'Hungary 1915 Turul 1 plus 2 filler War Charity Hadi segely overprint stamp - Baranavichy Museum.jpg',
		'1915 Kingdom of Hungary 1+2 fillér Turul stamp designed by János Böhm (1860-1944), overprinted in red "Hadi segély / Özvegyeknek és árváknak két (2) fillér" (Baranavičy Regional Museum).',
		('1915 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['János Böhm'], 'author_death_year': 1944}, ('Hungary 1915 Hadi segely 1 filler',)),
	(63, 'Hungary 1915 Turul 3 plus 2 filler War Charity Hadi segely overprint stamp - Baranavichy Museum.jpg',
		'1915 Kingdom of Hungary 3+2 fillér Turul stamp designed by János Böhm (1860-1944), overprinted in red "Hadi segély / Özvegyeknek és árváknak két (2) fillér" (Baranavičy Regional Museum).',
		('1915 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['János Böhm'], 'author_death_year': 1944}, ('Hungary 1915 Hadi segely 3 filler',)),
	(64, 'Hungary 1915 Turul 5 plus 2 filler War Charity Hadi segely overprint stamp - Baranavichy Museum.jpg',
		'1915 Kingdom of Hungary 5+2 fillér Turul stamp designed by János Böhm (1860-1944), overprinted in red "Hadi segély / Özvegyeknek és árváknak két (2) fillér" (Baranavičy Regional Museum).',
		('1915 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['János Böhm'], 'author_death_year': 1944}, ('Hungary 1915 Hadi segely 5 filler',)),
	(65, 'Hungary 1916 Turul 70 filler brown on green paper stamp - Baranavichy Museum.jpg',
		'1916 Kingdom of Hungary 70 fillér "Turul" definitive postage stamp designed by János Böhm (1860-1944) (Baranavičy Regional Museum).',
		('1916 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['János Böhm'], 'author_death_year': 1944}, ('Hungary 1916 Turul 70 filler',)),

	# --- Kingdom of Hungary Harvesters 1916-1918 (Ödön Tull, d. 1911) ---
	(66, 'Hungary 1917 Harvesters 10 filler Archduke Joseph War Exhibition 1 korona overprint stamp - Baranavichy Museum.jpg',
		'1917 Kingdom of Hungary 10 fillér "Harvesters" (Aratók) stamp designed by Ödön Tull (1870-1911), overprinted "József főherczeg vezérezredes hadi kiállítása 1 korona" (Archduke Joseph War Exhibition) (Baranavičy Regional Museum).',
		('1917 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary 1917 Jozsef foherczeg 10 filler',)),
	(67, 'Hungary 1916-1918 Harvesters 10 filler red stamp (Magyar Kir. Posta) - Baranavichy Museum.jpg',
		'1916-1918 Kingdom of Hungary 10 fillér "Harvesters" (Aratók) definitive postage stamp inscribed "MAGYAR KIR. POSTA", designed by Ödön Tull (1870-1911) (Baranavičy Regional Museum).',
		('1918 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary 1916 10 filler Harvesters',)),
	(68, 'Hungary 1916-1918 Harvesters 2 filler orange-brown stamp (Magyar Kir. Posta) - Baranavichy Museum.jpg',
		'1916-1918 Kingdom of Hungary 2 fillér "Harvesters" (Aratók) definitive postage stamp inscribed "MAGYAR KIR. POSTA", designed by Ödön Tull (1870-1911) (Baranavičy Regional Museum).',
		('1918 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary 1916 2 filler Harvesters',)),
	(69, 'Hungary 1916-1918 Harvesters 3 filler claret stamp (Magyar Kir. Posta) - Baranavichy Museum.jpg',
		'1916-1918 Kingdom of Hungary 3 fillér "Harvesters" (Aratók) definitive postage stamp inscribed "MAGYAR KIR. POSTA", designed by Ödön Tull (1870-1911) (Baranavičy Regional Museum).',
		('1918 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary 1916 3 filler Harvesters',)),
	(70, 'Hungary 1916-1918 Harvesters 5 filler green stamp (Magyar Kir. Posta) - Baranavichy Museum.jpg',
		'1916-1918 Kingdom of Hungary 5 fillér "Harvesters" (Aratók) definitive postage stamp inscribed "MAGYAR KIR. POSTA", designed by Ödön Tull (1870-1911) (Baranavičy Regional Museum).',
		('1918 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary 1916 5 filler Harvesters',)),
	(71, 'Hungary 1916-1918 Harvesters 6 filler blue-green stamp (Magyar Kir. Posta) - Baranavichy Museum.jpg',
		'1916-1918 Kingdom of Hungary 6 fillér "Harvesters" (Aratók) definitive postage stamp inscribed "MAGYAR KIR. POSTA", designed by Ödön Tull (1870-1911) (Baranavičy Regional Museum).',
		('1918 stamps of Hungary', 'Stamps of Hungary'),
		{'force_authors': ['Ödön Tull'], 'author_death_year': 1911}, ('Hungary 1916 6 filler Harvesters',)),

	# --- Kingdom of Serbia 1911 King Peter I (PD-US-expired + PD-Yugoslavia) ---
	(73, 'Kingdom of Serbia 1911 King Peter I 1 para grey-olive stamp - Baranavichy Museum.jpg',
		'1911 Kingdom of Serbia 1 para definitive postage stamp featuring King Peter I Karađorđević (Baranavičy Regional Museum).',
		('1911 stamps of Serbia', 'Stamps of Serbia', 'Peter I of Serbia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Serbia 1911 1 para',)),
	(74, 'Kingdom of Serbia 1911 King Peter I 10 para carmine stamp - Baranavichy Museum.jpg',
		'1911 Kingdom of Serbia 10 para definitive postage stamp featuring King Peter I Karađorđević (Baranavičy Regional Museum).',
		('1911 stamps of Serbia', 'Stamps of Serbia', 'Peter I of Serbia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Serbia 1911 10 para',)),
	(75, 'Kingdom of Serbia 1911 King Peter I 2 para violet stamp - Baranavichy Museum.jpg',
		'1911 Kingdom of Serbia 2 para definitive postage stamp featuring King Peter I Karađorđević (Baranavičy Regional Museum).',
		('1911 stamps of Serbia', 'Stamps of Serbia', 'Peter I of Serbia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Serbia 1911 2 para',)),
	(76, 'Kingdom of Serbia 1911 King Peter I 5 para green stamp - Baranavichy Museum.jpg',
		'1911 Kingdom of Serbia 5 para definitive postage stamp featuring King Peter I Karađorđević (Baranavičy Regional Museum).',
		('1911 stamps of Serbia', 'Stamps of Serbia', 'Peter I of Serbia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Serbia 1911 5 para',)),

	# --- Kingdom of Serbs, Croats and Slovenes / Yugoslavia 1919-1927 (PD-US-expired + PD-Yugoslavia) ---
	(77, 'Kingdom of SHS 1919 Freedom 1 krone red stamp - Baranavichy Museum.jpg',
		'1919 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 1 krone red "Allegory of Freedom" definitive postage stamp (Slovenian Verigar/Freedom series) (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia',),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1919 1 krone',)),
	(78, 'Kingdom of SHS 1919 King Peter I 2 dinara brown stamp - Baranavichy Museum.jpg',
		'1919 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 2 dinara King Peter I Karađorđević definitive postage stamp (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Peter I of Serbia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1919 2 dinara Peter',)),
	(79, 'Kingdom of SHS 1919 Freedom 2 krone blue stamp - Baranavichy Museum.jpg',
		'1919 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 2 krone blue "Allegory of Freedom" definitive postage stamp (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia',),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1919 2 krone',)),
	(80, 'Kingdom of SHS 1919 Verigar Chainbreaker 20 vinarjev violet stamp - Baranavichy Museum.jpg',
		'1919 State/Kingdom of Serbs, Croats and Slovenes 20 vinarjev violet "Verigar" (Chainbreaker) postage stamp (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia',),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Verigar 20 vinar',)),
	(81, 'Kingdom of SHS 1919 Verigar Chainbreaker 25 para brown stamp - Baranavichy Museum.jpg',
		'1919 Kingdom of Serbs, Croats and Slovenes 25 para brown "Verigar" (Chainbreaker) postage stamp (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia',),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Verigar 25 para',)),
	(82, 'Kingdom of SHS 1919 King Peter I 5 krone carmine stamp - Baranavichy Museum.jpg',
		'1919 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 5 krone carmine King Peter I Karađorđević postage stamp (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Peter I of Serbia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1919 5 krone Peter',)),
	(83, 'Kingdom of SHS 1919 Verigar Chainbreaker 5 vinarjev green stamp - Baranavichy Museum.jpg',
		'1919 State/Kingdom of Serbs, Croats and Slovenes 5 vinarjev green "Verigar" (Chainbreaker) postage stamp (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia',),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Verigar 5 vinar',)),
	(84, 'Kingdom of SHS 1919 Freedom 50 vinarjev green stamp - Baranavichy Museum.jpg',
		'1919 Kingdom of Serbs, Croats and Slovenes 50 vinarjev green "Allegory of Freedom" postage stamp (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia',),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Verigar 50 vinar',)),
	(85, 'Kingdom of SHS 1919 Freedom 60 vinarjev blue-violet stamp - Baranavichy Museum.jpg',
		'1919 Kingdom of Serbs, Croats and Slovenes 60 vinarjev blue-violet "Allegory of Freedom" postage stamp (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia',),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Verigar 60 vinar',)),
	(86, 'Kingdom of SHS 1921 5 para green surcharged 30 Porto postage due stamp - Baranavichy Museum.jpg',
		'1921 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 5 para green stamp surcharged "ПОРТО 30" for postage due (Baranavičy Regional Museum).',
		('Postage due stamps of Yugoslavia', 'Postage stamps of Yugoslavia'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1921 Porto 30',)),
	(87, 'Kingdom of SHS 1921 King Peter I 1 dinar orange stamp - Baranavichy Museum.jpg',
		'1921 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 1 dinar orange King Peter I definitive stamp printed by American Bank Note Co. (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Peter I of Serbia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1921 1 dinar Peter',)),
	(88, 'Kingdom of SHS 1921 Prince Regent Alexander 10 para carmine stamp - Baranavichy Museum.jpg',
		'1921 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 10 para carmine Prince Regent Alexander definitive stamp printed by American Bank Note Co. (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Alexander I of Yugoslavia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1921 10 para Alexander',)),
	(89, 'Kingdom of SHS 1921 Prince Regent Alexander 15 para violet stamp - Baranavichy Museum.jpg',
		'1921 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 15 para violet Prince Regent Alexander definitive stamp printed by American Bank Note Co. (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Alexander I of Yugoslavia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1921 15 para Alexander',)),
	(90, 'Kingdom of SHS 1921 King Peter I 2 dinara olive stamp - Baranavichy Museum.jpg',
		'1921 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 2 dinara olive King Peter I definitive stamp printed by American Bank Note Co. (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Peter I of Serbia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1921 2 dinara Peter',)),
	(91, 'Kingdom of SHS 1921 Prince Regent Alexander 20 para black stamp - Baranavichy Museum.jpg',
		'1921 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 20 para black Prince Regent Alexander definitive stamp printed by American Bank Note Co. (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Alexander I of Yugoslavia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1921 20 para Alexander',)),
	(92, 'Kingdom of SHS 1921 Prince Regent Alexander 25 para blue stamp - Baranavichy Museum.jpg',
		'1921 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 25 para blue Prince Regent Alexander definitive stamp printed by American Bank Note Co. (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Alexander I of Yugoslavia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1921 25 para Alexander',)),
	(93, 'Kingdom of SHS 1921 King Peter I 4 dinara green stamp - Baranavichy Museum.jpg',
		'1921 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 4 dinara green King Peter I definitive stamp printed by American Bank Note Co. (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Peter I of Serbia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1921 4 dinara Peter',)),
	(94, 'Kingdom of SHS 1921 Prince Regent Alexander 50 para olive-green stamp - Baranavichy Museum.jpg',
		'1921 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 50 para olive-green Prince Regent Alexander definitive stamp printed by American Bank Note Co. (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Alexander I of Yugoslavia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1921 50 para Alexander',)),
	(95, 'Kingdom of SHS 1921 Prince Regent Alexander 75 para lilac stamp - Baranavichy Museum.jpg',
		'1921 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 75 para lilac Prince Regent Alexander definitive stamp printed by American Bank Note Co. (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Alexander I of Yugoslavia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1921 75 para Alexander',)),
	(96, 'Kingdom of SHS 1922 1 dinar red-brown Porto postage due stamp - Baranavichy Museum.jpg',
		'1922 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 1 dinar red-brown "ПОРТО / PORTO" postage due stamp (Baranavičy Regional Museum).',
		('Postage due stamps of Yugoslavia', 'Postage stamps of Yugoslavia'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1922 Porto 1 dinar',)),
	(97, 'Kingdom of SHS 1923 King Alexander I 1 dinar red-brown stamp - Baranavichy Museum.jpg',
		'1923 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 1 dinar red-brown King Alexander I definitive stamp printed by American Bank Note Co. (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Alexander I of Yugoslavia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1923 1 dinar Alexander',)),
	(98, 'Kingdom of SHS 1923 King Alexander I 8 dinara violet stamp - Baranavichy Museum.jpg',
		'1923 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 8 dinara violet King Alexander I definitive stamp printed by American Bank Note Co. (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Alexander I of Yugoslavia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1923 8 dinara Alexander',)),
	(99, 'Kingdom of SHS 1924 King Alexander I 1 dinar carmine stamp - Baranavichy Museum.jpg',
		'1924 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 1 dinar carmine King Alexander I definitive stamp (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Alexander I of Yugoslavia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1924 1 dinar Alexander',)),
	(100, 'Kingdom of SHS 1924 King Alexander I 20 para black stamp - Baranavichy Museum.jpg',
		'1924 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 20 para black King Alexander I definitive stamp (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Alexander I of Yugoslavia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1924 20 para Alexander',)),
	(101, 'Kingdom of SHS 1924 King Alexander I 3 dinara blue stamp - Baranavichy Museum.jpg',
		'1924 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 3 dinara blue King Alexander I definitive stamp (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Alexander I of Yugoslavia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1924 3 dinara Alexander',)),
	(102, 'Kingdom of SHS 1924 King Alexander I 5 dinara orange-brown stamp - Baranavichy Museum.jpg',
		'1924 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 5 dinara orange-brown King Alexander I definitive stamp (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Alexander I of Yugoslavia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1924 5 dinara Alexander',)),
	(103, 'Kingdom of SHS 1924 King Alexander I 50 para brown stamp - Baranavichy Museum.jpg',
		'1924 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 50 para brown King Alexander I definitive stamp (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Alexander I of Yugoslavia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1924 50 para Alexander',)),
	(104, 'Kingdom of SHS 1924 Prince Regent Alexander 60 para red surcharged 20 para stamp - Baranavichy Museum.jpg',
		'1924 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 60 para red-orange Prince Regent Alexander stamp surcharged "пара 20 paras" (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Alexander I of Yugoslavia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1924 60 para 20',)),
	(105, 'Kingdom of SHS 1925 King Alexander I 3 dinara blue surcharged 25 para stamp - Baranavichy Museum.jpg',
		'1925 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 3 dinara blue King Alexander I stamp surcharged "п. 25 р." (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Alexander I of Yugoslavia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1925 25 para overprint',)),
	(106, 'Kingdom of SHS 1925 King Alexander I 3 dinara blue surcharged 50 para stamp - Baranavichy Museum.jpg',
		'1925 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 3 dinara blue King Alexander I stamp surcharged "п. 50 р." (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Alexander I of Yugoslavia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1925 50 para overprint',)),
	(107, 'Kingdom of SHS 1926 King Alexander I 1 dinar carmine stamp - Baranavichy Museum.jpg',
		'1926 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 1 dinar carmine King Alexander I definitive stamp (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Alexander I of Yugoslavia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1926 1 dinar Alexander',)),
	(108, 'Kingdom of SHS 1926 King Alexander I 2 dinara slate-black stamp - Baranavichy Museum.jpg',
		'1926 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 2 dinara slate-black King Alexander I definitive stamp (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Alexander I of Yugoslavia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1926 2 dinara Alexander',)),
	(109, 'Kingdom of SHS 1926 King Alexander I 25 para green stamp - Baranavichy Museum.jpg',
		'1926 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 25 para green King Alexander I definitive stamp (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Alexander I of Yugoslavia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1926 25 para Alexander',)),
	(110, 'Kingdom of SHS 1926 King Alexander I 3 dinara blue stamp - Baranavichy Museum.jpg',
		'1926 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 3 dinara blue King Alexander I definitive stamp (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Alexander I of Yugoslavia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1926 3 dinara Alexander',)),
	(111, 'Kingdom of SHS 1926 King Alexander I 4 dinara red-orange stamp - Baranavichy Museum.jpg',
		'1926 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 4 dinara red-orange King Alexander I definitive stamp (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Alexander I of Yugoslavia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1926 4 dinara Alexander',)),
	(112, 'Kingdom of SHS 1926 King Alexander I 5 dinara violet stamp - Baranavichy Museum.jpg',
		'1926 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 5 dinara violet King Alexander I definitive stamp (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Alexander I of Yugoslavia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1926 5 dinara Alexander',)),
	(113, 'Kingdom of SHS 1926 King Alexander I 50 para olive-brown stamp - Baranavichy Museum.jpg',
		'1926 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 50 para olive-brown King Alexander I definitive stamp (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Alexander I of Yugoslavia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1926 50 para Alexander',)),
	(114, 'Kingdom of SHS 1927 King Alexander I 15 dinara brown stamp - Baranavichy Museum.jpg',
		'1927 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 15 dinara brown King Alexander I definitive stamp (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Alexander I of Yugoslavia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1927 15 dinara Alexander',)),
	(115, 'Kingdom of SHS 1927 King Alexander I 20 dinara purple stamp - Baranavichy Museum.jpg',
		'1927 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 20 dinara purple King Alexander I definitive stamp (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Alexander I of Yugoslavia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1927 20 dinara Alexander',)),
	(116, 'Kingdom of SHS 1927 King Alexander I 30 dinara orange stamp - Baranavichy Museum.jpg',
		'1927 Kingdom of Serbs, Croats and Slovenes (Yugoslavia) 30 dinara orange King Alexander I definitive stamp (Baranavičy Regional Museum).',
		('Postage stamps of Yugoslavia', 'Alexander I of Yugoslavia on stamps'),
		{'is_belarus_official_exempt': True, 'official_exempt_tag': 'PD-Yugoslavia'}, ('Yugoslavia 1927 30 dinara Alexander',)),
]


def main() -> None:
	'''Run Batch 62 validation, cached higher-res Commons dedup, upload, and post-upload audit.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	meta_path = Path('downloads/batch62_euro_stamps/candidates_meta.json')
	pool = {m['idx']: m for m in json.loads(meta_path.read_text(encoding='utf-8'))}

	commons_site = pywikibot.Site('commons', 'commons')
	commons_site.login()

	# Pre-verify every target category exists and is not a redirect on Commons.
	all_cats = sorted({c for spec in STAMP_SPECS for c in spec[3]} | {DKMF_COMMON_CATEGORY})
	missing_cats: list[str] = []
	redir_cats: list[str] = []
	for cat_name in all_cats:
		cat_page = pywikibot.Category(commons_site, f'Category:{cat_name}')
		if not cat_page.exists():
			missing_cats.append(cat_name)
		else:
			txt_low = cat_page.text.lower()
			if cat_page.isCategoryRedirect() or '{{catredir' in txt_low or '{{category redirect' in txt_low:
				redir_cats.append(cat_name)
	if missing_cats or redir_cats:
		raise RuntimeError(f'Category check failed: missing={missing_cats}, redir={redir_cats}')

	receipts_path = Path('batch62_receipts.json')
	receipts: list[dict[str, Any]] = (
		json.loads(receipts_path.read_text(encoding='utf-8')) if receipts_path.exists() else []
	)
	done_idxs = {r.get('idx') for r in receipts if r.get('status') in ('uploaded', 'duplicate_sha1', 'commons_higher_res_exists')}

	dedup_cache: dict[str, Any] = {}
	seen_filenames: set[str] = set()
	total = len(STAMP_SPECS)
	for pos, (idx, fname, desc_en, cats, rkwargs_orig, dedup_queries) in enumerate(STAMP_SPECS, 1):
		if idx in SKIP_IDXS:
			raise RuntimeError(f'Unexpected skipped idx in STAMP_SPECS: {idx}')
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate target filename in STAMP_SPECS: {fname}')
		seen_filenames.add(fname)

		if not dry_run and idx in done_idxs:
			print(f'[{pos}/{total}] Already done: #{idx} {fname}', flush=True)
			continue

		m = pool[idx]
		raw_copy = dict(m['raw'])
		rkwargs = dict(rkwargs_orig)
		force_authors = rkwargs.pop('force_authors', None)
		if force_authors is not None:
			raw_copy['Authors'] = force_authors
		rec = parse_exhibit_json(raw_copy)
		death_yr = rkwargs.pop('author_death_year', None)
		if death_yr is not None and rec.authors:
			rkwargs['author_death_years'] = {a: death_yr for a in rec.authors}

		dec = rights.evaluate_rights(
			rec,
			visual_2d_verified=True,
			current_year=2026,
			**rkwargs,
		)
		if not dec.eligible:
			raise RuntimeError(f'Item #{idx} ({fname}) rejected by rights gate: {dec.reason}')

		img_path = Path(m['file'])
		if not img_path.exists():
			raise FileNotFoundError(f'Missing image file: {img_path}')
		img_bytes = img_path.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()
		dims_tag = f'{m.get("w")}x{m.get("h")} px' if m.get('w') and m.get('h') else ''

		wt = build_commons_wikitext(
			rec,
			dec,
			description_en=desc_en,
			categories=cats,
			use_artwork_template=False,
			image_url=rec.image_urls[0],
		)

		if dry_run:
			tag = dec.license_wikitext.replace('\n', ' + ')
			print(f'[{pos}/{total}] DRY-RUN OK: #{idx:03d} ({dims_tag}) {fname} | {tag}', flush=True)
			continue

		if dedup_queries:
			matches = find_commons_higher_res_matches(
				commons_site,
				img_path,
				search_queries=dedup_queries,
				max_hamming=8,
				cache=dedup_cache,
			)
			if matches:
				top = matches[0]
				print(
					f'[{pos}/{total}] SKIP higher/equal-res exists #{idx:03d}: '
					f'{top["title"]} ({top["width"]}x{top["height"]}, d={top["hamming"]})',
					flush=True,
				)
				receipts.append({
					'slug': rec.slug,
					'idx': idx,
					'status': 'commons_higher_res_exists',
					'existing_title': top['title'],
					'existing_width': top['width'],
					'existing_height': top['height'],
					'hamming': top['hamming'],
					'local_width': m.get('w'),
					'local_height': m.get('h'),
					'source_url': rec.detail_url,
				})
				receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
				continue

		dups = check_commons_sha1(sha1_hex)
		if dups:
			print(f'[{pos}/{total}] SKIP dup SHA-1 #{idx:03d}: {dups}', flush=True)
			receipts.append({
				'slug': rec.slug,
				'idx': idx,
				'status': 'duplicate_sha1',
				'existing': dups,
				'sha1': sha1_hex,
				'source_url': rec.detail_url,
			})
			receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
			continue

		summary = f'Upload public domain pre-1931 European postage stamp ({dims_tag}) from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
		result = upload_to_commons(
			local_path=img_path,
			target_filename=fname,
			wikitext=wt,
			summary=summary,
		)
		if result['sha1'].lower() != sha1_hex.lower() or result['size'] != len(img_bytes):
			raise RuntimeError(f'Post-upload verification mismatch for #{idx}: {result}')

		receipts.append({
			'slug': rec.slug,
			'idx': idx,
			'status': 'uploaded',
			'commons_title': result['title'],
			'commons_url': result['url'],
			'sha1': sha1_hex,
			'bytes': len(img_bytes),
			'width': m.get('w'),
			'height': m.get('h'),
			'license': dec.license_wikitext,
			'source_url': rec.detail_url,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{pos}/{total}] UPLOADED {result["title"]}', flush=True)
		time.sleep(0.4)

	if dry_run:
		print(f'BATCH 62 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
	print(
		f'BATCH 62 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, '
		f'redlinks={len(redlinks)} {redlinks}, '
		f'dedup_cache=(cats={len(dedup_cache.get("categories", {}))}, '
		f'info={len(dedup_cache.get("imageinfo", {}))}, '
		f'hashes={len(dedup_cache.get("dhashes", {}))})',
		flush=True,
	)


if __name__ == '__main__':
	main()
