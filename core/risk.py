import pandas as pd
import numpy as np

def calculate_client_risk(clients, invoices):
    risk_scores = []
    
    for _, client in clients.iterrows():
        client_invoices = invoices[invoices['client_id'] == client['client_id']]
        if len(client_invoices) == 0:
            risk_scores.append(0)
            continue
            
        # Risk factors
        delayed_invoices = client_invoices[client_invoices['delay_days'] > 0]
        delay_freq = len(delayed_invoices) / len(client_invoices)
        
        avg_delay = client_invoices['delay_days'].mean()
        
        # Exposure (Pending + Overdue)
        exposure = client_invoices[client_invoices['status'].isin(['En Attente', 'En Retard'])]['amount'].sum()
        
        score = (delay_freq * 40) + (max(0, avg_delay) * 2) + (np.log1p(exposure) * 2)
        
        risk_level = 'Faible'
        if score > 50: risk_level = 'Moyen'
        if score > 80: risk_level = 'Haut'
        if score > 120: risk_level = 'Critique'
        
        risk_scores.append({
            'client_id': client['client_id'],
            'risk_score': round(score, 2),
            'risk_level': risk_level,
            'open_exposure': exposure,
            'avg_delay': round(avg_delay, 1)
        })
        
    return pd.DataFrame(risk_scores)

def calculate_supplier_risk(suppliers, expenses):
    risk_scores = []
    total_expense = expenses['amount'].sum()
    
    for _, supplier in suppliers.iterrows():
        supplier_expenses = expenses[expenses['supplier_id'] == supplier['supplier_id']]
        volume = supplier_expenses['amount'].sum()
        
        dependency_share = (volume / total_expense) * 100 if total_expense > 0 else 0
        
        # Translating map from generator
        importance_map = {'Faible': 1, 'Moyen': 2, 'Haut': 3, 'Critique': 4}
        strat_score = importance_map.get(supplier['strategic_importance'], 1) * 20
        
        score = strat_score + dependency_share
        
        risk_level = 'Faible'
        if score > 40: risk_level = 'Moyen'
        if score > 70: risk_level = 'Haut'
        if score > 90: risk_level = 'Critique'
        
        risk_scores.append({
            'supplier_id': supplier['supplier_id'],
            'risk_score': round(score, 2),
            'risk_level': risk_level,
            'total_spend': volume,
            'dependency_share': round(dependency_share, 2)
        })
        
    return pd.DataFrame(risk_scores)
