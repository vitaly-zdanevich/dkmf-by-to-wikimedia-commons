'''Link Batches 57-60 Wikimedia Commons uploads to verified Wikidata items lacking P18 (image).

Targets 5 verified Wikidata items with P18=0:
- Q56339334 (9 Szpital Okręgowy, Brześć nad Bugiem) -> 1 September 1939 power of attorney (1500x1081 px)
- Q55076559 (Hrodzenskaya Prauda) -> 12 November 1949 official certificate for Vasil Bykaŭ
- Q17047375 (Za Savetskuyu Belarus) -> 17 September 1941 Red Army assignment order for Maksim Tank
- Q16448165 (Grigory Pinchuk, Hero of the Soviet Union) -> 1940 pilot flight logbook spread
- Q15068373 (Akim Karpenko, Hero of the Soviet Union) -> 1944 Hero of the Soviet Union charter cover

Supports `--dry-run` and saves receipts to `wikidata_batch57_60_receipts.json`.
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
		'qid': 'Q56339334',
		'label': '9 Szpital Okręgowy',
		'file': 'Polish Army 9th District Hospital power of attorney Brzesc nad Bugiem 1 September 1939 for Pinsk - Baranavichy Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/doverennost-924-ot-01-09-1939-g-vydannaia-na-imia-maiora-doktora-a-vezhika-o-tom-chto-9-okruzhnoi-gospital-upolnomochivaet-ego-osmotret-pomeshcheniia-v-m-pinsk-i-m-sosnovka-na-polskom-iazyke',
	},
	{
		'qid': 'Q55076559',
		'label': 'Hrodzenskaya Prauda',
		'file': 'Hrodzenskaya Prauda official employment certificate for writer Vasil Bykau (12 November 1949) - Bahdanovich Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/davedka-25',
	},
	{
		'qid': 'Q17047375',
		'label': 'Za Savetskuyu Belarus',
		'file': 'Red Army Main Political Directorate order assigning poet Maksim Tank to Za Savetskuyu Belarus (17 September 1941) - Myadzyel Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/dakument-predpisanie',
	},
	{
		'qid': 'Q16448165',
		'label': 'Grigory Pinchuk',
		'file': 'Red Army pilot flight logbook spread of Hero of the Soviet Union Capt. Grigory Pinchuk (1940) - Loyew Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/knizhka-letnaja-letchika-pinchuka-grigorija-sergeevicha',
	},
	{
		'qid': 'Q15068373',
		'label': 'Akim Karpenko',
		'file': 'Hero of the Soviet Union official charter cover of Akim Karpenko (1944) - Loyew Museum.jpg',
		'source_url': 'https://dkmf.by/catalog/gramota-geroju-sovetskogo-sojuza',
	},
]


def main() -> None:
	'''Dry-run or execute Wikidata P18 linking for Batches 57-60.'''
	dry_run = '--dry-run' in sys.argv
	os.environ.setdefault('PYWIKIBOT_DIR', str(DEFAULT_PYWIKIBOT_DIR))
	import pywikibot

	receipts_path = Path('wikidata_batch57_60_receipts.json')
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
	print(f'WIKIDATA BATCH 57-60 {mode} COMPLETE!', flush=True)


if __name__ == '__main__':
	main()
