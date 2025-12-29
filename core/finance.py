import pandas as pd

def load_data():
    clients = pd.read_csv("data/clients.csv")
    suppliers = pd.read_csv("data/suppliers.csv")
    invoices = pd.read_csv("data/invoices.csv", parse_dates=['date', 'due_date', 'payment_date'])
    expenses = pd.read_csv("data/expenses.csv", parse_dates=['date', 'due_date'])
    return clients, suppliers, invoices, expenses

def calculate_monthly_cashflow(invoices, expenses):
    # Inflows (based on payment_date for realized cash)
    inflows = invoices[invoices['status'] == 'Payé'].groupby(pd.Grouper(key='payment_date', freq='M'))['amount'].sum()
    
    # Outflows (based on due_date as proxy for payment or date if immediate)
    outflows = expenses.groupby(pd.Grouper(key='due_date', freq='M'))['amount'].sum()
    
    cashflow = pd.DataFrame({'inflow': inflows, 'outflow': outflows}).fillna(0)
    cashflow['net_flow'] = cashflow['inflow'] - cashflow['outflow']
    cashflow['cumulative_cash'] = cashflow['net_flow'].cumsum()
    return cashflow

def get_financial_kpis(invoices, expenses):
    total_invoiced = invoices['amount'].sum()
    total_paid = invoices[invoices['status'] == 'Payé']['amount'].sum()
    total_pending = invoices[invoices['status'] == 'En Attente']['amount'].sum()
    total_overdue = invoices[invoices['status'] == 'En Retard']['amount'].sum()
    
    total_expenses = expenses['amount'].sum()
    
    avg_delay_payment = invoices[invoices['status'] == 'Payé']['delay_days'].mean()
    if pd.isna(avg_delay_payment):
        avg_delay_payment = 0.0
    
    return {
        'total_invoiced': total_invoiced,
        'total_paid': total_paid,
        'total_pending': total_pending,
        'total_overdue': total_overdue,
        'total_expenses': total_expenses,
        'avg_delay_payment': avg_delay_payment
    }
