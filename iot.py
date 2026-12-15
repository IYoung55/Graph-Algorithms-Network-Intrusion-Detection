"""Offline inventory-based IoT policy review and local rule-based assistant."""
import argparse
import ipaddress
import json
from pathlib import Path
import pandas as pd
from .core import load_flows

COLUMNS = ['src_ip','device_type','window_start','flow_count','unique_destinations','total_bytes','risk_score','review_required','reason','recommendation']

def review(flows, inventory, minutes=5):
    if minutes < 1: raise ValueError('Window must be positive')
    data = flows.copy()
    data['window_start'] = pd.to_datetime(data.timestamp, utc=True).dt.floor(f'{minutes}min')
    rows = []
    for (ip, window), group in data.groupby(['src_ip','window_start']):
        if ip not in inventory: continue
        policy = inventory[ip]
        destinations = set(group.dst_ip.astype(str))
        ports = set(group.dst_port.astype(int))
        reasons = []
        if destinations - set(policy['allowed_destinations']): reasons.append('Destination outside configured allowlist')
        if ports - set(policy['allowed_ports']): reasons.append('Port outside configured allowlist')
        if len(group) > policy['max_flows']: reasons.append('Flow count exceeds configured window limit')
        if len(destinations) > policy['max_destinations']: reasons.append('Destination fan-out exceeds configured limit')
        score = 25 * len(reasons)
        rows.append(dict(src_ip=ip,device_type=policy['device_type'],window_start=window,flow_count=len(group),unique_destinations=len(destinations),total_bytes=int(group.bytes.sum()),risk_score=score,review_required=bool(reasons),reason='; '.join(reasons) or 'No configured policy violation',recommendation='Verify device inventory and expected services; inspect authorized logs before containment.' if reasons else 'Continue routine monitoring.'))
    return pd.DataFrame(rows, columns=COLUMNS)

def answer(results, question):
    """Constrained intent matching; not a generative model or autonomous agent."""
    q = question.lower()
    flagged = results[results.review_required.astype(bool)].sort_values('risk_score',ascending=False)
    if 'recommend' in q or 'mitigat' in q or 'action' in q:
        return 'Verify inventory and expected services, inspect authorized logs, and consult the network owner before containment. No automatic actions are taken.'
    if 'why' in q or 'explain' in q or 'risk' in q:
        if flagged.empty: return 'No configured policy violations in observed IoT windows.'
        return '\n'.join(f'{r.src_ip}: {r.reason} (policy score {r.risk_score}/100)' for r in flagged.head(10).itertuples())
    if 'summary' in q or 'summar' in q or 'alert' in q:
        return f'{len(results)} observed inventory-matched device windows; {len(flagged)} flagged. Flags are policy indicators, not confirmed attacks.'
    return 'Supported questions: summarize alerts, explain risk, recommend actions. No answer is inferred beyond the available evidence.'

def main():
    p=argparse.ArgumentParser(); p.add_argument('--input',default='data/sample_flows.csv'); p.add_argument('--inventory',default='data/iot_inventory.json'); p.add_argument('--output',default='outputs'); p.add_argument('--window-minutes',type=int,default=5); p.add_argument('--question',default='Summarize alerts'); a=p.parse_args()
    inventory=json.loads(Path(a.inventory).read_text()); results=review(load_flows(a.input),inventory,a.window_minutes)
    out=Path(a.output); out.mkdir(parents=True,exist_ok=True); results.to_csv(out/'iot_review.csv',index=False)
    report='\n\n'.join(answer(results,q) for q in ['Summarize alerts','Explain risk','Recommend actions']); (out/'iot_assistant_report.txt').write_text(report,encoding='utf-8'); print(answer(results,a.question))
if __name__=='__main__': main()
