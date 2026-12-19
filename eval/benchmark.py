"""Offline retrieval experiment on a fixed claims-staff corpus."""
import json
import re
import sys
from pathlib import Path

from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "app"))
import evidence
import retrieval

DOCS = ROOT / "data/documents"

for p in [*DOCS.glob("19_*/*"),*DOCS.glob("17_*/*"),*DOCS.glob("28_*/*")]:
 t=(evidence.audio_text if p.suffix=='.wav' else evidence.page_text)(p)
 print(p.name,len(t),[s for s in re.findall('[a-zA-Z]+',t.lower()) if s in "accident flood engine claim car time collision road water city garage policy phone customer report help repair surveyor driver number registration bumper front rear left right door headlamp damage trip night morning evening rain parked police call accident cashless insurance loss date vehicle address tyre estimate odometer tow truck workshop taxi motor survey photo repair dent glass windshield".split()])
print([x[:75] for x in retrieval.document(DOCS/retrieval.SOP).splitlines() if re.match(r"^\d+\.",x)])
for sheet in load_workbook(next(DOCS.glob('06*')),read_only=True):
 print(sheet.title,list(sheet.values)[:4])
