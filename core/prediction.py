import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression

class CashFlowPredictor:
    def __init__(self):
        self.model = LinearRegression()
        
    def predict_future_cashflow(self, invoices, expenses, days_ahead=90):
        # 1. Known future flows
        future_inflows = invoices[invoices['status'].isin(['En Attente', 'En Retard'])].copy()
        future_outflows = expenses[expenses['due_date'] > pd.Timestamp.now()].copy()
        
        future_inflows['month'] = future_inflows['due_date'].dt.to_period('M')
        future_outflows['month'] = future_outflows['due_date'].dt.to_period('M')
        
        known_in = future_inflows.groupby('month')['amount'].sum()
        known_out = future_outflows.groupby('month')['amount'].sum()
        
        # 2. Predicted trend
        past_inflows = invoices[invoices['status'] == 'Payé'].copy()
        past_inflows['month_idx'] = past_inflows['payment_date'].dt.to_period('M').astype(int)
        monthly_totals = past_inflows.groupby('month_idx')['amount'].sum().reset_index()
        
        if len(monthly_totals) > 1:
            X = monthly_totals[['month_idx']]
            y = monthly_totals['amount']
            self.model.fit(X, y)
            
            last_idx = monthly_totals['month_idx'].max()
            future_indices = np.array([[last_idx + i] for i in range(1, 4)])
            predicted_baseline = self.model.predict(future_indices)
        else:
            predicted_baseline = [monthly_totals['amount'].mean()] * 3 if len(monthly_totals) > 0 else [0,0,0]
            
        current_month = pd.Timestamp.now().to_period('M')
        dates = [current_month + i for i in range(1, 4)]
        
        projection = []
        for i, date in enumerate(dates):
            k_in = known_in.get(date, 0)
            k_out = known_out.get(date, 0)
            
            pred_new_business = max(0, predicted_baseline[i]) * 0.5 
            
            total_in = k_in + pred_new_business
            total_out = k_out 
            
            projection.append({
                'month': date.start_time.strftime('%Y-%m-%d'),
                'predicted_inflow': round(total_in, 2),
                'predicted_outflow': round(total_out, 2),
                'net_change': round(total_in - total_out, 2)
            })
            
        return pd.DataFrame(projection)
