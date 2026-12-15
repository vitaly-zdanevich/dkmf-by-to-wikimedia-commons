'''Link Batches 69-71 high-resolution Wikimedia Commons uploads to verified Wikidata items lacking P18 (image).

Targets 5 verified non-disambiguation Wikidata items with P18=0:
- Q595480 (Dziaržynsk District, Minsk Region) -> 1925 Delegates of the 1st Trade Union Conference of Kojdanaŭ District (2483x1940 px)
- Q2091557 (Klieck District, Minsk Region) -> 1930 Wooden cemetery chapel in Dębniaki near Klieck (1624x1046 px)
- Q148965 (Slutsk Uyezd, Russian Empire) -> 1920s Delegates of the 7th Słuck County Congress of Soviets beneath Belarusian banner (1600x994 px)
- Q4381710 (Protestantism in Belarus) -> 1930s Zeĺva Baptist congregation inside chapel with bilingual Russian and Polish scripture banners (1700x1110 px)
- Q4410100 (Sventsyansky Uyezd, Russian Empire) -> 2 December 1915 Imperial Russian Army artillery trenches in snow near Komarishki (1024x752 px)

Supports `--dry-run` and saves receipts to `wikidata_batch69_71_receipts.json`.
'''

import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from commons_ops import DEFAULT_PYWIKIBOT_DIR
from wikidata_ops import add_image_to_wikidata_item


LINKS: list[dict[str, str]] = [
	{
		'qid': 'Q595480',
		'label': 'Dziarzynsk District',
		'file': 'Delegates of the 1st Trade Union Conference of Kojdanau District (1925) - Dziarzynsk Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/fotografiia-1-ia-kanferentcyia-prafsaiuzau-koidanauskaga-raena',
	},
	{
		'qid': 'Q2091557',
		'label': 'Klieck District',
		'file': 'Wooden cemetery chapel in Debniaki near Klieck (1930) - Klieck Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/fatagrafiia-kaplica-cwentarna-debniaki',
	},
	{
		'qid': 'Q148965',
		'label': 'Slutsk Uyezd',
		'file': 'Delegates of the 7th Sluck County Congress of Soviets beneath Belarusian banner (1920s) - Sluck Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/laurynovich-m-f-z-delegatami-vii-paviaovaga-z-ezdu-savetau-u-slutcku-budynak-muzeia',
	},
	{
		'qid': 'Q4381710',
		'label': 'Protestantism in Belarus',
		'file': 'Zelva Baptist congregation inside chapel with bilingual Russian and Polish scripture banners (1930s) - Hrodna Museum of History of Religion.jpg',
		'source_url': 'https://dkmf.by/catalog/fatagrafiia-zelvenskaia-supolka-baptystau-1',
	},
	{
		'qid': 'Q4410100',
		'label': 'Sventsyansky Uyezd',
		'file': 'Imperial Russian Army artillery trenches in snow near Komarishki (2 December 1915) - Viliejka Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/fotografiia-v-okopakh-artilleriiskikh-pozitcii-rossiiskoi-imperatorskoi-armii-u-derevni-komarishki-sventcianskogo-uezda',
	},
]


def main() -> None:
	'''Dry-run or execute Wikidata P18 linking for Batches 69-71.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	receipts_path = Path('wikidata_batch69_71_receipts.json')
	receipts: list[dict[str, Any]] = []
	if receipts_path.exists() and not dry_run:
		receipts = json.loads(receipts_path.read_text(encoding='utf-8'))
	done_qids = {r['qid'] for r in receipts}

	commons_site = pywikibot.Site('commons', 'commons')
	for entry in LINKS:
		qid = entry['qid']
		fname = entry['file']
		if not dry_run and qid in done_qids:
			print(f'Already done: {qid} ({entry["label"]})', flush=True)
			continue

		file_page = pywikibot.FilePage(commons_site, f'File:{fname}')
		if not file_page.exists():
			raise RuntimeError(f'Commons file missing for {qid}: File:{fname}')

		if dry_run:
			print(f'DRY-RUN OK: {qid} ({entry["label"]}) <- File:{fname}', flush=True)
			continue

		changed = add_image_to_wikidata_item(
			qid=qid,
			commons_filename=fname,
			source_url=entry['source_url'],
			summary=f'Add P18 image from State Catalog of the Museum Fund of the Republic of Belarus ({entry["source_url"]})',
		)
		status = 'added' if changed else 'already_present'
		receipts.append({
			'qid': qid,
			'label': entry['label'],
			'filename': fname,
			'source_url': entry['source_url'],
			'status': status,
		})
		receipts_path.write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
		print(f'LINKED {qid} ({entry["label"]}): {status} <- File:{fname}', flush=True)
		time.sleep(0.5)

	mode = 'DRY-RUN' if dry_run else 'LIVE'
	print(f'WIKIDATA BATCH 69-71 {mode} COMPLETE!', flush=True)


if __name__ == '__main__':
	main()
