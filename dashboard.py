"""Generate a local interactive HTML review table; no server required."""
import argparse
from pathlib import Path
import pandas as pd

def render(folder):
    data=pd.read_csv(Path(folder)/'combined_review.csv')
    flags=data.review_required.astype(str).str.lower().eq('true')
    data=data.assign(review_required=flags)
    table=data.to_html(index=False,escape=True,table_id='results')
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><title>Graph IDS review dashboard</title><style>body{{font:16px system-ui;margin:32px;color:#17283b}}table{{border-collapse:collapse;font-size:13px}}td,th{{padding:8px;border-bottom:1px solid #ddd;text-align:left}}input{{padding:8px}}.scroll{{overflow:auto}}</style><h1>Graph IDS — Milestone 5</h1><p>Source-window records: {len(data)} | Review flags: {flags.sum()}</p><p>Experimental synthetic-trained model. Flags are not confirmed attacks.</p><label>Filter source or window <input id="q" type="search"></label> <label><input id="flag" type="checkbox"> Review flags only</label><div class="scroll">{table}</div><script>const q=document.getElementById('q'),f=document.getElementById('flag');function filter(){{for(const r of document.querySelectorAll('#results tbody tr')){{r.hidden=!(r.textContent.toLowerCase().includes(q.value.toLowerCase())&&(!f.checked||r.lastElementChild.textContent.trim()==='True'));}}}}q.oninput=filter;f.onchange=filter;</script></html>'''

def main():
    p=argparse.ArgumentParser(); p.add_argument('--output',default='outputs'); a=p.parse_args(); folder=Path(a.output); (folder/'dashboard.html').write_text(render(folder),encoding='utf-8')
if __name__=='__main__': main()
