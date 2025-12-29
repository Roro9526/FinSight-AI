import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# Core Modules
from core.finance import load_data, calculate_monthly_cashflow, get_financial_kpis
from core.risk import calculate_client_risk, calculate_supplier_risk
from core.anomaly import AnomalyDetector
from core.prediction import CashFlowPredictor

# --- Page Configuration ---
st.set_page_config(
    page_title="FinSight AI",
    layout="wide",
    page_icon="💸",
    initial_sidebar_state="expanded"
)

def local_css(file_name):
    with open(file_name) as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

local_css("assets/style.css")

@st.cache_data
def get_data():
    return load_data()

clients, suppliers, invoices, expenses = get_data()

# --- Helper: Robust French Date Format ---
def format_date_fr(date_series):
    month_map = {
        1: 'Janvier', 2: 'Février', 3: 'Mars', 4: 'Avril',
        5: 'Mai', 6: 'Juin', 7: 'Juillet', 8: 'Août',
        9: 'Septembre', 10: 'Octobre', 11: 'Novembre', 12: 'Décembre'
    }
    if isinstance(date_series, pd.DatetimeIndex):
        date_series = date_series.to_series()
    return date_series.apply(lambda x: f"{month_map[x.month]} {x.year}")

# --- HELPER: STRICT CHART STYLE ---
def apply_chart_style(fig):
    """Applies the forced white tooltip style to any figure"""
    fig.update_layout(
        hoverlabel=dict(
            bgcolor="white",
            font_size=16,
            font_family="Outfit, sans-serif",
            font_color="#172B4D",
            bordercolor="#E1E4E8"
        ),
        font=dict(family="Outfit, sans-serif", size=14, color="#172B4D"),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(showgrid=False, zeroline=False),
        yaxis=dict(showgrid=True, gridcolor='#F0F2F6', zeroline=False),
        hovermode="x unified" # User likes seeing everything at once line, or closest? Let's try x unified for readability
    )
    return fig

# --- Sidebar ---
st.sidebar.markdown("# FinSight AI")
st.sidebar.info("Votre Copilote Financier")
st.sidebar.markdown("Usez de cet outil pour anticiper vos besoins de trésorerie et surveiller vos risques.")

st.sidebar.markdown("---")
st.sidebar.markdown("### 🎮 Simulation")
st.sidebar.markdown("<div class='sim-box'>", unsafe_allow_html=True)
st.sidebar.markdown("Testez des scénarios pessimistes :")
sim_delay = st.sidebar.slider("1. Les clients paient plus tard (Jours)", 0, 90, 0)
sim_cost_increase = st.sidebar.slider("2. Les fournisseurs coûtent plus cher (%)", 0, 50, 0)
st.sidebar.markdown("</div>", unsafe_allow_html=True)

if sim_delay > 0 or sim_cost_increase > 0:
    st.sidebar.warning(f"⚠️ **Simulation Active**")
    invoices['delay_days'] = invoices['delay_days'] + sim_delay
    expenses['amount'] = expenses['amount'] * (1 + sim_cost_increase / 100)

# --- Core Calculations ---
cashflow = calculate_monthly_cashflow(invoices, expenses)
kpis = get_financial_kpis(invoices, expenses)
client_risk = calculate_client_risk(clients, invoices)

# PREPARE DATA FOR PLOTTING
cashflow['Mois'] = format_date_fr(cashflow.index)

# --- Main Layout ---

col_h1, col_h2 = st.columns([3, 1], gap="large") 
with col_h1:
    month_name = format_date_fr(pd.Series([datetime.now()])).iloc[0]
    st.title(f"Tableau de Bord - {month_name}")

# KPI Row
k1, k2, k3, k4 = st.columns(4, gap="medium") 
k1.metric("Chiffre d'Affaires", f"€{kpis['total_invoiced']/1000:,.0f}k", help="Total facturé")
k2.metric("En Attente", f"€{kpis['total_pending']/1000:,.0f}k", delta_color="inverse", help="Non encaissé")
k3.metric("Dépenses", f"€{kpis['total_expenses']/1000:,.0f}k", delta=f"+{sim_cost_increase}%" if sim_cost_increase > 0 else None, delta_color="inverse")
k4.metric("Délai Paiement", f"{kpis['avg_delay_payment']:.0f} jours", delta=f"+{sim_delay}j" if sim_delay > 0 else "-2j", delta_color="inverse")

st.markdown("---")

# --- CONCLUSION BOX ---
current_net = cashflow['net_flow'].iloc[-1] if len(cashflow) > 0 else 0
status_color = "green" if current_net > 0 else "red"
status_text = "SAINE" if current_net > 0 else "FRAGILE"
action_text = "Tout va bien. Vous pouvez investir." if current_net > 0 else "Réduisez les dépenses ou relancez les clients."

st.markdown(f"""
<div class='narrative-box' style='border-left-color: {status_color}; text-align: center'>
    <h2 style='color: {status_color}; margin:0'>SANTÉ FINANCIÈRE {status_text}</h2>
    <p style='font-size: 1.2rem; margin-top: 10px'>{action_text}</p>
</div>
""", unsafe_allow_html=True)


tab_overview, tab_risk, tab_predict = st.tabs(["📊 Ma Trésorerie", "⚠️ Mes Risques", "🔮 Le Futur (Prévisions)"])

COLOR_INFLOW = "#4CAF50" # Green
COLOR_OUTFLOW = "#F44336" # Red

with tab_overview:
    st.markdown("### Combien d'argent entre et sort chaque mois ?")
    
    fig_evol = go.Figure()
    fig_evol.add_trace(go.Bar(
        x=cashflow['Mois'], 
        y=cashflow['inflow'], 
        name='Entrées', 
        marker_color=COLOR_INFLOW, 
        hovertemplate='Entrées: %{y:,.0f} €<extra></extra>' 
    ))
    fig_evol.add_trace(go.Bar(
        x=cashflow['Mois'], 
        y=cashflow['outflow'], 
        name='Sorties', 
        marker_color=COLOR_OUTFLOW, 
        hovertemplate='Sorties: %{y:,.0f} €<extra></extra>' 
    ))
    
    fig_evol.add_trace(go.Scatter(
        x=cashflow['Mois'], 
        y=cashflow['net_flow'], 
        name='Résultat Net', 
        line=dict(color='#172B4D', width=3), 
        hovertemplate='Net: %{y:,.0f} €<extra></extra>' 
    ))
    
    fig_evol.update_layout(height=400, barmode='group')
    fig_evol = apply_chart_style(fig_evol) # APPLY CUSTOM STYLE
    st.plotly_chart(fig_evol, use_container_width=True)
    
    st.subheader("Ce qu'il reste (Net Mensuel)")
    
    fig_net = go.Figure()
    colors = ['#4CAF50' if x > 0 else '#F44336' for x in cashflow['net_flow']]
    
    fig_net.add_trace(go.Bar(
        x=cashflow['Mois'],
        y=cashflow['net_flow'],
        marker_color=colors,
        name="Net",
        hovertemplate='Net: %{y:,.0f} €<extra></extra>'
    ))
    
    fig_net.update_layout(height=400, showlegend=False)
    fig_net = apply_chart_style(fig_net) # APPLY CUSTOM STYLE
    st.plotly_chart(fig_net, use_container_width=True)

with tab_risk:
    c1, c2 = st.columns(2, gap="large") 
    
    with c1:
        st.markdown("### Répartition des Risques Clients")
        risk_counts = client_risk['risk_level'].value_counts().reindex(['Faible', 'Moyen', 'Haut', 'Critique'], fill_value=0)
        colors_map = {'Faible': '#4CAF50', 'Moyen': '#FF9800', 'Haut': '#F44336', 'Critique': '#D32F2F'}
        colors_list = [colors_map[x] for x in risk_counts.index]
        
        fig_risk = go.Figure()
        fig_risk.add_trace(go.Bar(
            x=risk_counts.index,
            y=risk_counts.values,
            marker_color=colors_list,
            hovertemplate='Clients: %{y}<extra></extra>'
        ))
        
        fig_risk.update_layout(height=350, showlegend=False)
        fig_risk = apply_chart_style(fig_risk) # APPLY CUSTOM STYLE
        st.plotly_chart(fig_risk, use_container_width=True)
        
        st.markdown("#### Top Clients à Surveiller")
        risky_clients = client_risk[client_risk['risk_level'].isin(['Haut', 'Critique'])].head(5)
        for index, row in risky_clients.iterrows():
            st.error(f"**{row['client_id']}** : Risque {row['risk_level']} (Montant exposé: €{row['open_exposure']:,.0f})")

    with c2:
        st.markdown("### Anomalies Détectées")
        detector = AnomalyDetector()
        anomalies = detector.detect_invoice_anomalies(invoices)
        
        if not anomalies.empty:
            for i, (idx, row) in enumerate(anomalies.head(5).iterrows()):
                reason = "Montant très élevé" if "Montant" in row['anomaly_reason'] else "Retard excessif"
                st.warning(f"⚠️ **Facture {row['invoice_id']}** : {reason} (€{row['amount']:,.2f})")
            
            with st.expander("Voir toutes les anomalies (Détails)"):
                display_anom = anomalies[['invoice_id', 'amount', 'anomaly_reason', 'calculated_delay']].rename(columns={
                    'invoice_id': 'Facture',
                    'amount': 'Montant', 
                    'anomaly_reason': 'Problème',
                    'calculated_delay': 'Retard (Jours)'
                })
                # Using Streamlit format
                st.dataframe(display_anom.style.format({'Montant': '€{:.2f}', 'Retard (Jours)': '{:.0f}'}), use_container_width=True)
        else:
            st.success("Rien à signaler. Tout semble normal.")

with tab_predict:
    st.markdown("### Où atterrira votre trésorerie dans 3 mois ?")
    
    predictor = CashFlowPredictor()
    projections = predictor.predict_future_cashflow(invoices, expenses)
    projections['date_obj'] = pd.to_datetime(projections['month'])
    projections['Mois'] = format_date_fr(projections['date_obj'])
    
    col_metric1, col_metric2 = st.columns(2, gap="large")
    total_proj_net = projections['net_change'].sum()
    col_metric1.metric("Variation Trésorerie (90j)", f"{total_proj_net:,.0f} €", delta="Positive" if total_proj_net > 0 else "Négative")
    
    fig_proj = go.Figure()
    
    fig_proj.add_trace(go.Bar(
        x=projections['Mois'], 
        y=projections['predicted_inflow'], 
        name='Entrées Prévues', 
        marker_color='#A5D6A7', 
        hovertemplate='Entrées: %{y:,.2f} €<extra></extra>'
    )) 
    
    fig_proj.add_trace(go.Bar(
        x=projections['Mois'], 
        y=-projections['predicted_outflow'], 
        name='Sorties Prévues', 
        marker_color='#EF9A9A', 
        hovertemplate='Sorties: %{y:,.2f} €<extra></extra>'
    )) 
    
    fig_proj.add_trace(go.Scatter(
        x=projections['Mois'], 
        y=projections['net_change'], 
        name='Net Projeté', 
        mode='lines+markers', 
        line=dict(color='#2196F3', width=4), 
        hovertemplate='Net: %{y:,.2f} €<extra></extra>'
    ))
    
    fig_proj.update_layout(height=400)
    fig_proj = apply_chart_style(fig_proj) # APPLY CUSTOM STYLE
    st.plotly_chart(fig_proj, use_container_width=True)
