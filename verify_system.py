import pandas as pd
from core.finance import load_data, calculate_monthly_cashflow, get_financial_kpis
from core.risk import calculate_client_risk, calculate_supplier_risk
from core.anomaly import AnomalyDetector
from core.prediction import CashFlowPredictor

def run_verification():
    print("Loading data...")
    clients, suppliers, invoices, expenses = load_data()
    print(f"Loaded: {len(clients)} clients, {len(suppliers)} suppliers, {len(invoices)} invoices.")
    
    print("\nVerifying Finance Core...")
    cf = calculate_monthly_cashflow(invoices, expenses)
    kpis = get_financial_kpis(invoices, expenses)
    print(f"KPI Total Invoiced: {kpis['total_invoiced']}")
    print(f"Cash Flow calculated for {len(cf)} months.")
    
    print("\nVerifying Risk Models...")
    c_risk = calculate_client_risk(clients, invoices)
    s_risk = calculate_supplier_risk(suppliers, expenses)
    print(f"Risks calculated. Max Client Risk Score: {c_risk['risk_score'].max()}")
    
    print("\nVerifying Anomaly Detection...")
    detector = AnomalyDetector()
    anomalies = detector.detect_invoice_anomalies(invoices)
    print(f"Anomalies found: {len(anomalies)}")
    
    print("\nVerifying Prediction...")
    predictor = CashFlowPredictor()
    projections = predictor.predict_future_cashflow(invoices, expenses)
    print("Projections generated:")
    print(projections.head())
    
    print("\n✅ Verification Successful!")

if __name__ == "__main__":
    run_verification()
