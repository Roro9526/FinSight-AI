from sklearn.ensemble import IsolationForest
import pandas as pd
import numpy as np

class AnomalyDetector:
    def __init__(self, contamination=0.05):
        self.contamination = contamination
        self.model = IsolationForest(contamination=contamination, random_state=42)
        
    def detect_invoice_anomalies(self, invoices):
        data = invoices.copy()
        
        # Helper for delay calculation
        data['calculated_delay'] = data.apply(
            lambda x: x['delay_days'] if x['status'] == 'Payé' else 
                      (pd.Timestamp.now() - x['due_date']).days if x['status'] == 'En Retard' else 0, 
            axis=1
        )
        
        features = data[['amount', 'calculated_delay']].fillna(0)
        
        self.model.fit(features)
        
        data['anomaly_score'] = self.model.decision_function(features)
        data['is_anomaly'] = self.model.predict(features)
        
        anomalies = data[data['is_anomaly'] == -1].copy()
        
        # Translated Reasons
        anomalies['anomaly_reason'] = anomalies.apply(
            lambda x: 'Montant Inhabituel' if x['amount'] > features['amount'].mean() + 2*features['amount'].std() else 
                      'Retard Inhabituel' if x['calculated_delay'] > features['calculated_delay'].mean() + 2*features['calculated_delay'].std() else
                      'Comportement Complexe', axis=1
        )
        
        return anomalies.sort_values('anomaly_score')
