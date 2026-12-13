"""Experimental combined review pipeline; model trained only on synthetic traffic."""
import pandas as pd
from .ml import synthetic_flows, extract_features, evaluate, FEATURES

def combined_review(flows, minutes=5, destination_threshold=5, port_threshold=6):
    if destination_threshold < 1 or port_threshold < 1: raise ValueError("Thresholds must be positive")
    if minutes < 1: raise ValueError('Window must be positive')
    data=flows.copy()
    data['scenario']=pd.to_datetime(data.timestamp,utc=True).dt.floor(f'{minutes}min')
    data['label']=0  # placeholder required by feature extractor; never used as ground truth
    features=extract_features(data).drop(columns='label').rename(columns={'scenario':'window_start'})
    model,_,_,_=evaluate(extract_features(synthetic_flows()))
    features['model_flag']=model.predict(features[FEATURES])
    features['heuristic_flag']=((features.unique_destinations>=destination_threshold)|(features.unique_ports>=port_threshold)).astype(int)
    features['review_required']=features.model_flag.astype(bool)|features.heuristic_flag.astype(bool)
    return features
