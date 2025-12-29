import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

class DataGenerator:
    def __init__(self):
        # Dynamic dates: 1 year history + 3 months future
        self.end_date = datetime.now() + timedelta(days=90)
        self.start_date = datetime.now() - timedelta(days=365)
        self.clients = []
        self.suppliers = []
        
    def generate_clients(self, n=50):
        sectors = ['Technologie', 'Commerce', 'Conseil', 'Industrie', 'Logistique']
        sizes = ['Petit', 'Moyen', 'Grand']
        countries = ['France', 'Allemagne', 'USA', 'Royaume-Uni', 'Espagne']
        
        clients = []
        for i in range(n):
            client = {
                'client_id': f'C{i+1:03d}',
                'name': f'Client_{i+1}',
                'sector': random.choice(sectors),
                'size': random.choice(sizes),
                'country': random.choice(countries),
                'payment_behavior_score': np.random.normal(loc=1.0, scale=0.2)
            }
            clients.append(client)
        self.clients = pd.DataFrame(clients)
        return self.clients

    def generate_suppliers(self, n=20):
        types = ['Matières Premières', 'Services', 'Utilitaires', 'Stratégique']
        
        suppliers = []
        for i in range(n):
            supplier = {
                'supplier_id': f'S{i+1:03d}',
                'name': f'Fournisseur_{i+1}',
                'type': random.choice(types),
                'strategic_importance': random.choice(['Faible', 'Moyen', 'Haut', 'Critique']),
                'dependency_score': np.random.uniform(0.1, 1.0)
            }
            suppliers.append(supplier)
        self.suppliers = pd.DataFrame(suppliers)
        return self.suppliers

    def generate_transactions(self, n_invoices=1200, n_expenses=600):
        if len(self.clients) == 0:
            self.generate_clients()
        if len(self.suppliers) == 0:
            self.generate_suppliers()
            
        invoices = []
        
        # Determine total days range
        total_days = (self.end_date - self.start_date).days
        
        for _ in range(n_invoices):
            day_offset = random.randint(0, total_days)
            date = self.start_date + timedelta(days=day_offset)
            
            # Don't generate invoices too far in future
            if date > datetime.now() + timedelta(days=60):
                continue

            client = self.clients.sample(1).iloc[0]
            amount = np.random.exponential(scale=5000) * (2 if client['size'] == 'Grand' else 1)
            
            term_days = random.choice([30, 30, 45, 60])
            due_date = date + timedelta(days=term_days)
            
            # Simulate payment
            delay_factor = client['payment_behavior_score'] * np.random.normal(1, 0.1)
            actual_payment_days = int(term_days * delay_factor)
            payment_date = date + timedelta(days=actual_payment_days)
            
            # Status Logic
            # 1. If payment date is in the past, it's Paid.
            if payment_date <= datetime.now():
                status = 'Payé'
            # 2. If we are currently before the payment date:
            else:
                # If due date passed, it's Overdue (but not yet paid)
                if datetime.now() > due_date:
                    status = 'En Retard'
                else:
                    status = 'En Attente'
            
            invoices.append({
                'invoice_id': f'FAC{random.randint(10000, 99999)}',
                'client_id': client['client_id'],
                'date': date,
                'due_date': due_date,
                'amount': round(amount, 2),
                'status': status,
                'payment_date': payment_date if status == 'Payé' else None,
                'delay_days': (payment_date - due_date).days if status == 'Payé' else (datetime.now() - due_date).days if status == 'En Retard' else 0
            })
            
        self.invoices = pd.DataFrame(invoices).sort_values('date')
        
        expenses = []
        for _ in range(n_expenses):
            day_offset = random.randint(0, total_days)
            date = self.start_date + timedelta(days=day_offset)
            
            if date > datetime.now() + timedelta(days=60): continue

            supplier = self.suppliers.sample(1).iloc[0]
            amount = np.random.exponential(scale=3000)
            
            due_date = date + timedelta(days=30)
            
            expenses.append({
                'expense_id': f'DEP{random.randint(10000, 99999)}',
                'supplier_id': supplier['supplier_id'],
                'date': date,
                'due_date': due_date,
                'amount': round(amount, 2),
                'category': supplier['type']
            })
            
        self.expenses = pd.DataFrame(expenses).sort_values('date')
        return self.invoices, self.expenses

if __name__ == "__main__":
    gen = DataGenerator()
    clients = gen.generate_clients()
    suppliers = gen.generate_suppliers()
    invoices, expenses = gen.generate_transactions()
    
    clients.to_csv("data/clients.csv", index=False)
    suppliers.to_csv("data/suppliers.csv", index=False)
    invoices.to_csv("data/invoices.csv", index=False)
    expenses.to_csv("data/expenses.csv", index=False)
    print("Données générées (basées sur la date système) et sauvegardées dans data/")
