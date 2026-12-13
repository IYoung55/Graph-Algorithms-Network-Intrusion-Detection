"""Normalize endpoint-bearing CICIDS-style CSVs; no benchmark is bundled."""
import argparse
from pathlib import Path
import pandas as pd
from .core import load_flows

def normalize(frame, timezone, date_format):
    frame=frame.copy(); frame.columns=frame.columns.str.strip()
    if frame.columns.duplicated().any(): raise ValueError('Duplicate columns')
    aliases={'Source IP':'src_ip','Destination IP':'dst_ip','Destination Port':'dst_port','Protocol':'protocol','Timestamp':'timestamp','Label':'label'}
    missing=set(aliases)-set(frame.columns)
    if missing: raise ValueError(f'Missing required columns: {sorted(missing)}; endpoint-free exports cannot construct graphs')
    result=frame[list(aliases)].rename(columns=aliases)
    result['timestamp']=pd.to_datetime(result.timestamp,format=date_format,errors='raise').dt.tz_localize(timezone,ambiguous='raise',nonexistent='raise').dt.tz_convert('UTC')
    if result.timestamp.isna().any(): raise ValueError('Missing timestamp')
    result['bytes']=pd.to_numeric(frame['Total Length of Fwd Packets'],errors='raise')+pd.to_numeric(frame['Total Length of Bwd Packets'],errors='raise')
    if result.label.isna().any() or result.label.astype(str).str.strip().eq('').any(): raise ValueError('Missing label')
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--input',required=True); p.add_argument('--output',required=True); p.add_argument('--timezone',required=True); p.add_argument('--date-format',required=True); a=p.parse_args()
    out=Path(a.output); out.parent.mkdir(parents=True,exist_ok=True)
    if out.exists(): raise FileExistsError(out)
    try:
        normalize(pd.read_csv(a.input),a.timezone,a.date_format).to_csv(out,index=False)
        load_flows(out)
    except Exception:
        out.unlink(missing_ok=True); raise
if __name__=='__main__': main()
