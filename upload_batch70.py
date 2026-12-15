'''Upload Batch 70 (29 visually verified pre-1931 designer-PD European postage stamps from dkmf.by).

All 29 specimens come from the philatelic collection of the Baranavičy Museum of
Local Lore (Баранавіцкі краязнаўчы музей), have been visually verified as flat
2D scans, and carry individually verified designer/engraver death years <= 1954
(both source-country life+70 expired and US pre-1931 PD-US-expired):
- Denmark (8 stamps, 1907-1922): King Frederik VIII series by Hans Tegner (1853-1932)
  & Chr. Danielsen (1840-1914), and King Christian X series by Chr. Danielsen
  (1840-1914), Carl Sonne (1845-1919), Gerhard Heilmann (1859-1946) & Julius
  Therchilsen (1873-1954).
- Iceland (2 stamps, 1907-1908): Two Kings (Christian IX & Frederik VIII) standard
  and official stamps by Hans Tegner (1853-1932) & Chr. Danielsen (1840-1914).
- Austria-Hungary & Bosnia-Herzegovina (12 stamps, 1907-1917): Franz Joseph I
  regular, Austrian Levant, Bosnia-Herzegovina, and Feldpost issues by Koloman Moser
  (1868-1918) & Ferdinand Schirnböck (1859-1930); 1916 Imperial Crown issue by
  Rudolf Junk (1880-1943); 1917 Emperor Karl I Bosnia and Feldpost issues by Alfred
  Cossmann (1870-1951) & Rudolf Junk (1880-1943).
- French West Africa / Ivory Coast (1 stamp, 1915): Red Cross charity surcharged
  canoe issue by Joseph de la Nézière (1873-1944).
- Czechoslovakia (1 stamp, 1920): 25 haléřů Hradčany definitive by Alfons Mucha
  (1860-1939).
- Free City of Danzig (4 stamps, 1922-1927): Coat of Arms series by Max Buchholz
  (1878-1947).
- French Algeria (1 stamp, 1924): 25 centimes Sower (La Semeuse) overprinted
  "ALGÉRIE" by Louis-Oscar Roty (1846-1911) & Eugène Mouchon (1843-1914).

Supports `--dry-run`, SHA-1 deduplication, cached perceptual Commons higher-res
deduplication, incremental receipts in `batch70_receipts.json`, and a post-upload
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


ITEMS: list[dict[str, Any]] = [
	# --- 1. Denmark (1907 King Frederik VIII, Hans Tegner d. 1932 & Chr. Danielsen d. 1914) ---
	{
		'idx': 1,
		'filename': 'Denmark 10 ore Frederik VIII postage stamp (1907) - Baranavicy Museum.jpg',
		'description_en': 'Postmarked Danish 10 øre definitive postage stamp depicting King Frederik VIII (1907), designed by Hans Tegner (1853-1932) and engraved by Chr. Danielsen (1840-1914) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Hans Tegner (1853-1932), Chr. Danielsen (1840-1914)',
		'categories': ('1907 stamps of Denmark', 'Frederick VIII of Denmark on stamps', 'Stamps of Denmark'),
		'rights_kwargs': {'author_death_year': 1932},
		'dedup_queries': ('1907 Denmark 10 ore Frederik VIII stamp',),
		'dedup_categories': ('1907 stamps of Denmark',),
	},
	{
		'idx': 2,
		'filename': 'Denmark 100 ore Frederik VIII postage stamp (1907) - Baranavicy Museum.jpg',
		'description_en': 'Postmarked Danish 100 øre definitive postage stamp depicting King Frederik VIII (1907), designed by Hans Tegner (1853-1932) and engraved by Chr. Danielsen (1840-1914) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Hans Tegner (1853-1932), Chr. Danielsen (1840-1914)',
		'categories': ('1907 stamps of Denmark', 'Frederick VIII of Denmark on stamps', 'Stamps of Denmark'),
		'rights_kwargs': {'author_death_year': 1932},
		'dedup_queries': ('1907 Denmark 100 ore Frederik VIII stamp',),
		'dedup_categories': ('1907 stamps of Denmark',),
	},
	{
		'idx': 4,
		'filename': 'Denmark 20 ore Frederik VIII postage stamp (1907) - Baranavicy Museum.jpg',
		'description_en': 'Postmarked Danish 20 øre definitive postage stamp depicting King Frederik VIII (1907), designed by Hans Tegner (1853-1932) and engraved by Chr. Danielsen (1840-1914) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Hans Tegner (1853-1932), Chr. Danielsen (1840-1914)',
		'categories': ('1907 stamps of Denmark', 'Frederick VIII of Denmark on stamps', 'Stamps of Denmark'),
		'rights_kwargs': {'author_death_year': 1932},
		'dedup_queries': ('1907 Denmark 20 ore Frederik VIII stamp',),
		'dedup_categories': ('1907 stamps of Denmark',),
	},
	{
		'idx': 6,
		'filename': 'Denmark 50 ore Frederik VIII postage stamp (1907) - Baranavicy Museum.jpg',
		'description_en': 'Postmarked Danish 50 øre definitive postage stamp depicting King Frederik VIII (1907), designed by Hans Tegner (1853-1932) and engraved by Chr. Danielsen (1840-1914) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Hans Tegner (1853-1932), Chr. Danielsen (1840-1914)',
		'categories': ('1907 stamps of Denmark', 'Frederick VIII of Denmark on stamps', 'Stamps of Denmark'),
		'rights_kwargs': {'author_death_year': 1932},
		'dedup_queries': ('1907 Denmark 50 ore Frederik VIII stamp',),
		'dedup_categories': ('1907 stamps of Denmark',),
	},

	# --- 2. Iceland (1907-1908 Two Kings, Hans Tegner d. 1932 & Chr. Danielsen d. 1914) ---
	{
		'idx': 8,
		'filename': 'Iceland 15 aur Christian IX and Frederik VIII postage stamp (1907-1908) - Baranavicy Museum.jpg',
		'description_en': 'Postmarked Icelandic 15 aur "Two Kings" definitive postage stamp depicting Kings Christian IX and Frederik VIII (1907-1908), designed by Hans Tegner (1853-1932) and engraved by Chr. Danielsen (1840-1914) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Hans Tegner (1853-1932), Chr. Danielsen (1840-1914)',
		'categories': ('1907 stamps of Iceland', '1908 stamps of Iceland', 'Postage stamps of Iceland'),
		'rights_kwargs': {'author_death_year': 1932},
		'dedup_queries': ('Iceland 1907 15 aur stamp',),
		'dedup_categories': ('1907 stamps of Iceland',),
	},
	{
		'idx': 9,
		'filename': 'Iceland 3 aur Christian IX and Frederik VIII official stamp (1907-1908) - Baranavicy Museum.jpg',
		'description_en': 'Postmarked Icelandic 3 aur "Two Kings" official postage stamp ("ÞJÓNUSTA") depicting Kings Christian IX and Frederik VIII (1907-1908), designed by Hans Tegner (1853-1932) and engraved by Chr. Danielsen (1840-1914) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Hans Tegner (1853-1932), Chr. Danielsen (1840-1914)',
		'categories': ('1907 stamps of Iceland', 'Official stamps of Iceland', 'Postage stamps of Iceland'),
		'rights_kwargs': {'author_death_year': 1932},
		'dedup_queries': ('Iceland 1907 3 aur official stamp',),
		'dedup_categories': ('Official stamps of Iceland',),
	},

	# --- 3. Denmark (1913-1922 King Christian X, Chr. Danielsen d. 1914, Carl Sonne d. 1919, Gerhard Heilmann d. 1946, Julius Therchilsen d. 1954) ---
	{
		'idx': 10,
		'filename': 'Denmark 50 ore Christian X postage stamp (1913) - Baranavicy Museum.jpg',
		'description_en': 'Postmarked Danish 50 øre definitive postage stamp depicting King Christian X (1913), engraved by Chr. Danielsen (1840-1914) after a portrait photograph by Carl Sonne (1845-1919) with graphic design by Gerhard Heilmann (1859-1946) / Julius Therchilsen (1873-1954) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Chr. Danielsen (1840-1914), Carl Sonne (1845-1919), Gerhard Heilmann (1859-1946), Julius Therchilsen (1873-1954)',
		'categories': ('1913 stamps of Denmark', 'Christian X of Denmark on stamps', 'Stamps of Denmark'),
		'rights_kwargs': {'author_death_year': 1954},
		'dedup_queries': ('Denmark 1913 50 ore Christian X stamp',),
		'dedup_categories': ('1913 stamps of Denmark',),
	},
	{
		'idx': 15,
		'filename': 'Denmark 80 ore Christian X green postage stamp (1915) - Baranavicy Museum.jpg',
		'description_en': 'Postmarked Danish 80 øre green definitive postage stamp depicting King Christian X (1915), engraved by Chr. Danielsen (1840-1914) after Carl Sonne (1845-1919) with graphic design by Gerhard Heilmann (1859-1946) / Julius Therchilsen (1873-1954) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Chr. Danielsen (1840-1914), Carl Sonne (1845-1919), Gerhard Heilmann (1859-1946), Julius Therchilsen (1873-1954)',
		'categories': ('1915 stamps of Denmark', 'Christian X of Denmark on stamps', 'Stamps of Denmark'),
		'rights_kwargs': {'author_death_year': 1954},
		'dedup_queries': ('Denmark 1915 80 ore Christian X stamp',),
		'dedup_categories': ('1915 stamps of Denmark',),
	},
	{
		'idx': 33,
		'filename': 'Denmark 1 krone Christian X postage stamp (1921-1922) - Baranavicy Museum.jpg',
		'description_en': 'Postmarked Danish 1 krone definitive postage stamp depicting King Christian X (1921-1922), engraved by Chr. Danielsen (1840-1914) after Carl Sonne (1845-1919) with graphic design by Gerhard Heilmann (1859-1946) / Julius Therchilsen (1873-1954) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Chr. Danielsen (1840-1914), Carl Sonne (1845-1919), Gerhard Heilmann (1859-1946), Julius Therchilsen (1873-1954)',
		'categories': ('1922 stamps of Denmark', 'Christian X of Denmark on stamps', 'Stamps of Denmark'),
		'rights_kwargs': {'author_death_year': 1954},
		'dedup_queries': ('Denmark 1 krone Christian X stamp',),
		'dedup_categories': ('1922 stamps of Denmark',),
	},
	{
		'idx': 36,
		'filename': 'Denmark 50 ore Christian X gray-black postage stamp (1921-1922) - Baranavicy Museum.jpg',
		'description_en': 'Postmarked Danish 50 øre gray-black definitive postage stamp depicting King Christian X (1921-1922), engraved by Chr. Danielsen (1840-1914) after Carl Sonne (1845-1919) with graphic design by Gerhard Heilmann (1859-1946) / Julius Therchilsen (1873-1954) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Chr. Danielsen (1840-1914), Carl Sonne (1845-1919), Gerhard Heilmann (1859-1946), Julius Therchilsen (1873-1954)',
		'categories': ('1922 stamps of Denmark', 'Christian X of Denmark on stamps', 'Stamps of Denmark'),
		'rights_kwargs': {'author_death_year': 1954},
		'dedup_queries': ('Denmark 1922 50 ore Christian X stamp',),
		'dedup_categories': ('1922 stamps of Denmark',),
	},

	# --- 4. Austria-Hungary, Austrian Levant, Bosnia-Herzegovina & Feldpost (1907-1917) ---
	{
		'idx': 3,
		'filename': 'Austria-Hungary 12 heller Franz Joseph I postage stamp (1907-1908) - Baranavicy Museum.jpg',
		'description_en': 'Postmarked Austro-Hungarian 12 heller Jubilee definitive postage stamp depicting Emperor Franz Joseph I (1907-1908), designed by Koloman Moser (1868-1918) and engraved by Ferdinand Schirnböck (1859-1930) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Koloman Moser (1868-1918), Ferdinand Schirnböck (1859-1930)',
		'categories': ('1908 stamps of Austria', 'Franz Joseph I of Austria on stamps', 'Stamps of Austria-Hungary'),
		'rights_kwargs': {'author_death_year': 1930},
		'dedup_queries': ('Austria 1908 12 heller Franz Joseph stamp',),
		'dedup_categories': ('1908 stamps of Austria',),
	},
	{
		'idx': 5,
		'filename': 'Austria-Hungary 25 heller Franz Joseph I postage stamp (1907-1908) - Baranavicy Museum.jpg',
		'description_en': 'Postmarked Austro-Hungarian 25 heller Jubilee definitive postage stamp depicting Emperor Franz Joseph I (1907-1908), designed by Koloman Moser (1868-1918) and engraved by Ferdinand Schirnböck (1859-1930) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Koloman Moser (1868-1918), Ferdinand Schirnböck (1859-1930)',
		'categories': ('1908 stamps of Austria', 'Franz Joseph I of Austria on stamps', 'Stamps of Austria-Hungary'),
		'rights_kwargs': {'author_death_year': 1930},
		'dedup_queries': ('Austria 1908 25 heller Franz Joseph stamp',),
		'dedup_categories': ('1908 stamps of Austria',),
	},
	{
		'idx': 7,
		'filename': 'Austrian Levant 30 para Franz Joseph I postage stamp (1907-1908) - Baranavicy Museum.jpg',
		'description_en': 'Postmarked Austro-Hungarian post offices in the Ottoman Empire (Austrian Levant) 30 para postage stamp depicting Emperor Franz Joseph I (1907-1908), designed by Koloman Moser (1868-1918) and engraved by Ferdinand Schirnböck (1859-1930) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Koloman Moser (1868-1918), Ferdinand Schirnböck (1859-1930)',
		'categories': ('Stamps of Austria for the Ottoman Empire', 'Franz Joseph I of Austria on stamps', 'Stamps of Austria-Hungary'),
		'rights_kwargs': {'author_death_year': 1930},
		'dedup_queries': ('Austrian Levant 30 para stamp',),
		'dedup_categories': ('Stamps of Austria for the Ottoman Empire',),
	},
	{
		'idx': 11,
		'filename': 'Bosnia and Herzegovina 1 heller Franz Joseph I postage stamp (1912-1914) - Baranavicy Museum.jpg',
		'description_en': 'Postmarked Austro-Hungarian Bosnia and Herzegovina 1 heller definitive postage stamp depicting Emperor Franz Joseph I (1912-1914), designed by Koloman Moser (1868-1918) and engraved by Ferdinand Schirnböck (1859-1930) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Koloman Moser (1868-1918), Ferdinand Schirnböck (1859-1930)',
		'categories': ('1912 stamps of Bosnia and Herzegovina', '1914 stamps of Bosnia and Herzegovina', 'Franz Joseph I of Austria on stamps', 'Stamps of Bosnia and Herzegovina'),
		'rights_kwargs': {'author_death_year': 1930},
		'dedup_queries': ('Bosnia 1912 1 heller stamp',),
		'dedup_categories': ('1912 stamps of Bosnia and Herzegovina',),
	},
	{
		'idx': 12,
		'filename': 'Bosnia and Herzegovina 2 heller Franz Joseph I postage stamp (1912-1914) - Baranavicy Museum.jpg',
		'description_en': 'Postmarked Austro-Hungarian Bosnia and Herzegovina 2 heller definitive postage stamp depicting Emperor Franz Joseph I (1912-1914), designed by Koloman Moser (1868-1918) and engraved by Ferdinand Schirnböck (1859-1930) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Koloman Moser (1868-1918), Ferdinand Schirnböck (1859-1930)',
		'categories': ('1912 stamps of Bosnia and Herzegovina', '1914 stamps of Bosnia and Herzegovina', 'Franz Joseph I of Austria on stamps', 'Stamps of Bosnia and Herzegovina'),
		'rights_kwargs': {'author_death_year': 1930},
		'dedup_queries': ('Bosnia 1912 2 heller stamp',),
		'dedup_categories': ('1912 stamps of Bosnia and Herzegovina',),
	},
	{
		'idx': 13,
		'filename': 'Austro-Hungarian Feldpost 2 heller Franz Joseph I military stamp (1915) - Baranavicy Museum.jpg',
		'description_en': 'Austro-Hungarian Field Post (K.u.K. Feldpost) 2 heller military postage stamp depicting Emperor Franz Joseph I (1915), designed by Koloman Moser (1868-1918) and engraved by Ferdinand Schirnböck (1859-1930) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Koloman Moser (1868-1918), Ferdinand Schirnböck (1859-1930)',
		'categories': ('1915 stamps of Austria', 'Military mail of Austria-Hungary', 'Franz Joseph I of Austria on stamps', 'Stamps of Austria-Hungary'),
		'rights_kwargs': {'author_death_year': 1930},
		'dedup_queries': ('Feldpost 1915 2 heller stamp',),
		'dedup_categories': ('Military mail of Austria-Hungary',),
	},
	{
		'idx': 17,
		'filename': 'Austro-Hungarian Feldpost 10 heller Franz Joseph I military stamp (1915) - Baranavicy Museum.jpg',
		'description_en': 'Postmarked Austro-Hungarian Field Post (K.u.K. Feldpost) 10 heller military postage stamp depicting Emperor Franz Joseph I (1915), designed by Koloman Moser (1868-1918) and engraved by Ferdinand Schirnböck (1859-1930) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Koloman Moser (1868-1918), Ferdinand Schirnböck (1859-1930)',
		'categories': ('1915 stamps of Austria', 'Military mail of Austria-Hungary', 'Franz Joseph I of Austria on stamps', 'Stamps of Austria-Hungary'),
		'rights_kwargs': {'author_death_year': 1930},
		'dedup_queries': ('Feldpost 1915 10 heller stamp',),
		'dedup_categories': ('Military mail of Austria-Hungary',),
	},
	{
		'idx': 20,
		'filename': 'Austria-Hungary 10 heller Imperial Crown postage stamp (1916) - Baranavicy Museum.jpg',
		'description_en': 'Postmarked Austro-Hungarian 10 heller definitive postage stamp depicting the Imperial Crown of Austria (1916), designed by Rudolf Junk (1880-1943) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Rudolf Junk (1880-1943)',
		'categories': ('1916 stamps of Austria', 'Stamps of Austria-Hungary'),
		'rights_kwargs': {'author_death_year': 1943},
		'dedup_queries': ('Austria 1916 10 heller crown stamp',),
		'dedup_categories': ('1916 stamps of Austria',),
	},
	{
		'idx': 21,
		'filename': 'Bosnia and Herzegovina 15 heller Emperor Karl I postage stamp (1917) - Baranavicy Museum.jpg',
		'description_en': 'Postmarked Austro-Hungarian Bosnia and Herzegovina 15 heller definitive postage stamp depicting Emperor Karl I (1917), designed by Rudolf Junk (1880-1943) and engraved by Alfred Cossmann (1870-1951) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Rudolf Junk (1880-1943), Alfred Cossmann (1870-1951)',
		'categories': ('1917 stamps of Bosnia and Herzegovina', 'Karl I of Austria on stamps', 'Stamps of Bosnia and Herzegovina'),
		'rights_kwargs': {'author_death_year': 1951},
		'dedup_queries': ('Bosnia 1917 15 heller Karl stamp',),
		'dedup_categories': ('1917 stamps of Bosnia and Herzegovina',),
	},
	{
		'idx': 22,
		'filename': 'Bosnia and Herzegovina 20 heller Emperor Karl I postage stamp (1917) - Baranavicy Museum.jpg',
		'description_en': 'Postmarked Austro-Hungarian Bosnia and Herzegovina 20 heller definitive postage stamp depicting Emperor Karl I (1917), designed by Rudolf Junk (1880-1943) and engraved by Alfred Cossmann (1870-1951) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Rudolf Junk (1880-1943), Alfred Cossmann (1870-1951)',
		'categories': ('1917 stamps of Bosnia and Herzegovina', 'Karl I of Austria on stamps', 'Stamps of Bosnia and Herzegovina'),
		'rights_kwargs': {'author_death_year': 1951},
		'dedup_queries': ('Bosnia 1917 20 heller Karl stamp',),
		'dedup_categories': ('1917 stamps of Bosnia and Herzegovina',),
	},
	{
		'idx': 23,
		'filename': 'Austro-Hungarian Feldpost 2 kronen Emperor Karl I military stamp (1917) - Baranavicy Museum.jpg',
		'description_en': 'Austro-Hungarian Field Post (K.u.K. Feldpost) 2 kronen military postage stamp depicting Emperor Karl I (1917), designed by Rudolf Junk (1880-1943) and engraved by Alfred Cossmann (1870-1951) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Rudolf Junk (1880-1943), Alfred Cossmann (1870-1951)',
		'categories': ('1917 stamps of Austria', 'Military mail of Austria-Hungary', 'Karl I of Austria on stamps', 'Stamps of Austria-Hungary'),
		'rights_kwargs': {'author_death_year': 1951},
		'dedup_queries': ('Feldpost 1917 2 kronen Karl stamp',),
		'dedup_categories': ('Military mail of Austria-Hungary',),
	},
	{
		'idx': 24,
		'filename': 'Austro-Hungarian Feldpost 6 heller Emperor Karl I military stamp (1917) - Baranavicy Museum.jpg',
		'description_en': 'Postmarked Austro-Hungarian Field Post (K.u.K. Feldpost) 6 heller military postage stamp depicting Emperor Karl I (1917), designed by Rudolf Junk (1880-1943) and engraved by Alfred Cossmann (1870-1951) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Rudolf Junk (1880-1943), Alfred Cossmann (1870-1951)',
		'categories': ('1917 stamps of Austria', 'Military mail of Austria-Hungary', 'Karl I of Austria on stamps', 'Stamps of Austria-Hungary'),
		'rights_kwargs': {'author_death_year': 1951},
		'dedup_queries': ('Feldpost 1917 6 heller Karl stamp',),
		'dedup_categories': ('Military mail of Austria-Hungary',),
	},

	# --- 5. Ivory Coast (1915, Joseph de la Nézière d. 1944), Czechoslovakia (1920, Alfons Mucha d. 1939), Danzig (1922-1927, Max Buchholz d. 1947), French Algeria (1924, Louis-Oscar Roty d. 1911 & Eugène Mouchon d. 1914) ---
	{
		'idx': 16,
		'filename': 'Ivory Coast 10c plus 5c Red Cross charity postage stamp (1915) - Baranavicy Museum.jpg',
		'description_en': 'French Ivory Coast (Côte d\'Ivoire) 10 centimes + 5 centimes Red Cross charity surcharged postage stamp depicting a river canoe scene (1915), designed by Joseph de la Nézière (1873-1944) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Joseph de la Nézière (1873-1944)',
		'categories': ('Stamps of Ivory Coast', 'Red Cross on stamps'),
		'rights_kwargs': {'author_death_year': 1944},
		'dedup_queries': ('Ivory Coast 1915 Red Cross stamp',),
		'dedup_categories': ('Stamps of Ivory Coast',),
	},
	{
		'idx': 32,
		'filename': 'Czechoslovakia 25 haleru Hradcany postage stamp by Alfons Mucha (1919-1920) - Baranavicy Museum.jpg',
		'description_en': 'Postmarked Czechoslovak 25 haléřů Hradčany definitive postage stamp depicting Prague Castle (1919-1920), designed by Alfons Mucha (1860-1939) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Alfons Mucha (1860-1939)',
		'categories': ('Postage stamps of Czechoslovakia', 'Hradčany'),
		'rights_kwargs': {'author_death_year': 1939},
		'dedup_queries': ('Hradcany 25 haleru stamp',),
		'dedup_categories': ('Postage stamps of Czechoslovakia',),
	},
	{
		'idx': 34,
		'filename': 'Free City of Danzig 1000 mark coat of arms postage stamp (1922) - Baranavicy Museum.jpg',
		'description_en': 'Postmarked Free City of Danzig 1000 mark inflation-era postage stamp depicting the city coat of arms supported by lions (1922), designed by Max Buchholz (1878-1947) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Max Buchholz (1878-1947)',
		'categories': ('1922 stamps of the Free City of Danzig', 'Stamps of the Free City of Danzig'),
		'rights_kwargs': {'author_death_year': 1947},
		'dedup_queries': ('Danzig 1000 mark stamp',),
		'dedup_categories': ('1922 stamps of the Free City of Danzig',),
	},
	{
		'idx': 35,
		'filename': 'Free City of Danzig 5000 mark coat of arms postage stamp (1922) - Baranavicy Museum.jpg',
		'description_en': 'Postmarked Free City of Danzig 5000 mark inflation-era postage stamp depicting the city coat of arms supported by lions (1922), designed by Max Buchholz (1878-1947) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Max Buchholz (1878-1947)',
		'categories': ('1922 stamps of the Free City of Danzig', 'Stamps of the Free City of Danzig'),
		'rights_kwargs': {'author_death_year': 1947},
		'dedup_queries': ('Danzig 5000 mark stamp',),
		'dedup_categories': ('1922 stamps of the Free City of Danzig',),
	},
	{
		'idx': 37,
		'filename': 'Free City of Danzig 200 mark coat of arms postage stamp (1923) - Baranavicy Museum.jpg',
		'description_en': 'Postmarked Free City of Danzig 200 mark inflation-era postage stamp depicting the city coat of arms supported by lions (1923), designed by Max Buchholz (1878-1947) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Max Buchholz (1878-1947)',
		'categories': ('1923 stamps of the Free City of Danzig', 'Stamps of the Free City of Danzig'),
		'rights_kwargs': {'author_death_year': 1947},
		'dedup_queries': ('Danzig 200 mark stamp',),
		'dedup_categories': ('1923 stamps of the Free City of Danzig',),
	},
	{
		'idx': 38,
		'filename': 'French Algeria 25 centimes Sower overprinted postage stamp (1924) - Baranavicy Museum.jpg',
		'description_en': 'Postmarked French Algeria 25 centimes Sower (La Semeuse) postage stamp overprinted "ALGÉRIE" (1924), originally designed by Louis-Oscar Roty (1846-1911) and engraved by Eugène Mouchon (1843-1914) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Louis-Oscar Roty (1846-1911), Eugène Mouchon (1843-1914)',
		'categories': ('1924 stamps of Algeria', 'Stamps of French post in Algeria', 'Semeuse on stamps', 'Postage stamps of Algeria'),
		'rights_kwargs': {'author_death_year': 1914},
		'dedup_queries': ('Algeria 1924 25c stamp',),
		'dedup_categories': ('1924 stamps of Algeria',),
	},
	{
		'idx': 42,
		'filename': 'Free City of Danzig 20 pfennig coat of arms postage stamp (1924-1927) - Baranavicy Museum.jpg',
		'description_en': 'Postmarked Free City of Danzig 20 pfennig definitive postage stamp depicting the city coat of arms (1924-1927), designed by Max Buchholz (1878-1947) (Baranavičy Museum of Local Lore).',
		'author_credit': 'Max Buchholz (1878-1947)',
		'categories': ('Stamps of the Free City of Danzig',),
		'rights_kwargs': {'author_death_year': 1947},
		'dedup_queries': ('Danzig 20 pfennig stamp',),
		'dedup_categories': ('Stamps of the Free City of Danzig',),
	},
]


def _load_pool(meta_path: Path) -> dict[int, dict[str, Any]]:
	'''Load downloaded Batch 70 candidate metadata keyed by integer index.'''
	rows = json.loads(meta_path.read_text(encoding='utf-8'))
	return {int(r['idx']): r for r in rows}


def main() -> None:
	'''Run Batch 70 dry-run validation or live Wikimedia Commons upload + audit.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', DEFAULT_PYWIKIBOT_DIR)
	import pywikibot

	commons_site = pywikibot.Site('commons', 'commons')
	pool = _load_pool(Path('downloads/batch70_stamps_bonistika/candidates_meta.json'))

	all_cats = sorted({DKMF_COMMON_CATEGORY, *(c for item in ITEMS for c in item['categories'])})
	missing_cats: list[str] = []
	for cat_name in all_cats:
		cat_page = pywikibot.Category(commons_site, f'Category:{cat_name}')
		if not cat_page.exists() or cat_page.isCategoryRedirect():
			missing_cats.append(cat_name)
	if missing_cats:
		raise RuntimeError(f'Missing or redirected Commons categories: {missing_cats}')

	receipts_path = Path('batch70_receipts.json')
	receipts: list[dict[str, Any]] = json.loads(receipts_path.read_text(encoding='utf-8')) if receipts_path.exists() else []
	done_idxs = {
		r.get('idx')
		for r in receipts
		if r.get('status') in ('uploaded', 'duplicate_sha1', 'commons_higher_res_exists')
	}

	dedup_cache: dict[str, Any] = {}
	seen_filenames: set[str] = set()
	total = len(ITEMS)
	for pos, item in enumerate(ITEMS, 1):
		fname = item['filename']
		if fname in seen_filenames:
			raise RuntimeError(f'Duplicate target filename in ITEMS: {fname}')
		seen_filenames.add(fname)

		if not dry_run and item['idx'] in done_idxs:
			print(f'[{pos}/{total}] Already done: #{item["idx"]} {fname}', flush=True)
			continue

		m = pool[item['idx']]
		raw_copy = dict(m['raw'])
		raw_copy['Authors'] = [item['author_credit']]
		rkwargs = dict(item['rights_kwargs'])
		if 'author_death_year' in rkwargs:
			dy = rkwargs.pop('author_death_year')
			rkwargs['author_death_years'] = {item['author_credit']: dy}
		rec = parse_exhibit_json(raw_copy)
		dec = rights.evaluate_rights(
			rec,
			visual_2d_verified=True,
			current_year=2026,
			**rkwargs,
		)
		if not dec.eligible:
			raise RuntimeError(f'Item #{item["idx"]} ({fname}) rejected by rights gate: {dec.reason}')

		img_path = Path(m['file'])
		if not img_path.exists():
			raise FileNotFoundError(f'Missing image file: {img_path}')
		img_bytes = img_path.read_bytes()
		sha1_hex = hashlib.sha1(img_bytes).hexdigest()
		with Image.open(img_path) as im:
			img_w, img_h = im.size
		dims_tag = f'{img_w}x{img_h} px'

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
			print(f'[{pos}/{total}] DRY-RUN OK: #{item["idx"]} ({dims_tag}) {fname} | {tag}', flush=True)
			continue

		if item.get('dedup_queries') or item.get('dedup_categories'):
			matches = find_commons_higher_res_matches(
				commons_site,
				img_path,
				search_queries=item.get('dedup_queries', ()),
				categories=item.get('dedup_categories', ()),
				max_hamming=10,
				cache=dedup_cache,
			)
			if matches:
				top = matches[0]
				print(
					f'[{pos}/{total}] SKIP higher/equal-res exists #{item["idx"]}: '
					f'{top["title"]} ({top["width"]}x{top["height"]}, d={top["hamming"]})',
					flush=True,
				)
				receipts.append({
					'slug': rec.slug,
					'idx': item['idx'],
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

		summary = f'Upload public domain 2D historical postage stamp ({dims_tag}) from State Catalog of the Museum Fund of the Republic of Belarus ({rec.detail_url})'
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
			'width': img_w,
			'height': img_h,
			'license': dec.license_wikitext,
			'source_url': rec.detail_url,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'[{pos}/{total}] UPLOADED {result["title"]}', flush=True)
		time.sleep(0.5)

	if dry_run:
		print(f'BATCH 70 DRY-RUN COMPLETE: {total}/{total} OK, {len(all_cats)} categories verified!', flush=True)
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
		f'BATCH 70 AUDIT: files={len(uploaded_titles)}, warnings={len(bad)} {bad}, '
		f'redlinks={len(redlinks)} {redlinks}, '
		f'dedup_cache=(cats={len(dedup_cache.get("categories", {}))}, '
		f'info={len(dedup_cache.get("imageinfo", {}))}, '
		f'hashes={len(dedup_cache.get("dhashes", {}))})',
		flush=True,
	)


if __name__ == '__main__':
	main()
