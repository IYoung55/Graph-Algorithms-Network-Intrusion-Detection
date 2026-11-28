"""Offline source-window classification demonstration using independent synthetic scenarios."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import classification_report, confusion_matrix, ConfusionMatrixDisplay
from .core import build_graph

FEATURES = ['flow_count','unique_destinations','unique_ports','total_bytes','out_degree','in_degree','centrality']

def synthetic_flows(seed=42, scenarios=40):
    rng = np.random.default_rng(seed)
    rows=[]
    for s in range(scenarios):
        for host in range(1,9):
            label=int(host in (7,8))
            count=int(rng.integers(5,17) if label else rng.integers(2,13))
            for j in range(count):
                dst=int(rng.integers(1,13) if label else rng.integers(1,7))
                port=int(rng.choice([22,80,443,8080,3389] if label else [80,443,22]))
                rows.append(dict(scenario=s, timestamp=pd.Timestamp('2026-01-01',tz='UTC')+pd.Timedelta(minutes=5*s,seconds=j),src_ip=f'10.0.0.{host}',dst_ip=f'10.0.1.{dst}',protocol='TCP',bytes=int(rng.integers(100,2500)),dst_port=port,label=label))
    return pd.DataFrame(rows)

def extract_features(flows):
    rows=[]
    for scenario, block in flows.groupby('scenario'):
        graph=build_graph(block)
        centrality=nx.degree_centrality(graph)
        for src, group in block.groupby('src_ip'):
            if group.label.nunique()!=1: raise ValueError('Expected one label per source-window')
            rows.append(dict(scenario=scenario,src_ip=src,label=int(group.label.iloc[0]),flow_count=len(group),unique_destinations=group.dst_ip.nunique(),unique_ports=group.dst_port.nunique(),total_bytes=group.bytes.sum(),out_degree=graph.out_degree(src),in_degree=graph.in_degree(src),centrality=centrality[src]))
    return pd.DataFrame(rows)

def evaluate(features):
    train,test=next(GroupShuffleSplit(n_splits=1,test_size=.25,random_state=42).split(features,groups=features.scenario))
    model=RandomForestClassifier(n_estimators=150,max_depth=6,min_samples_leaf=2,class_weight='balanced',random_state=42)
    model.fit(features.iloc[train][FEATURES],features.iloc[train].label)
    pred=model.predict(features.iloc[test][FEATURES])
    return model,train,test,pred

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--output',default='outputs'); args=p.parse_args()
    out=Path(args.output); out.mkdir(parents=True,exist_ok=True)
    flows=synthetic_flows(); flows.to_csv(out/'synthetic_labeled_flows.csv',index=False)
    f=extract_features(flows); f.to_csv(out/'ml_features.csv',index=False)
    model,train,test,pred=evaluate(f); held=f.iloc[test].copy(); held['prediction']=pred
    held['heuristic_flag']=((held.unique_destinations>=5)|(held.unique_ports>=6)).astype(int)
    held.to_csv(out/'ml_predictions.csv',index=False)
    reports=[]
    for name, values in [('random_forest',pred),('fixed_threshold',held.heuristic_flag)]:
        report=classification_report(held.label,values,labels=[0,1],output_dict=True,zero_division=0)
        reports.append(dict(method=name,accuracy=report['accuracy'],precision=report['1']['precision'],recall=report['1']['recall'],f1=report['1']['f1-score']))
    pd.DataFrame(reports).to_csv(out/'ml_metrics.csv',index=False)
    ConfusionMatrixDisplay(confusion_matrix(held.label,pred,labels=[0,1]),display_labels=['Normal synthetic','Anomaly synthetic']).plot(); plt.title('Random Forest — synthetic holdout'); plt.tight_layout(); plt.savefig(out/'ml_confusion_matrix.png',dpi=150); plt.close()
    pd.Series(model.feature_importances_,index=FEATURES).sort_values().plot.barh(); plt.title('Random Forest feature importance'); plt.tight_layout(); plt.savefig(out/'ml_feature_importance.png',dpi=150); plt.close()
    print(f'Train: {len(train)} windows; test: {len(test)} windows; disjoint scenarios'); print(pd.DataFrame(reports).to_string(index=False))
if __name__=='__main__': main()
