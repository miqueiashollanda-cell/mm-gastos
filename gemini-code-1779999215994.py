import streamlit as st

# Configuração da página
st.set_page_config(page_title="M&M Gastos", page_icon="💰", layout="centered")

# Título do App
st.title("💰 M&M Gastos")
st.subheader("Gestão de Finanças Descomplicada")
st.markdown("---")

# --- PASSO 1: CONFIGURAÇÃO FAMILIAR ---
st.header("👥 Configuração de Renda e Moradia")
col1, col2 = st.columns(2)

with col1:
    moradores = st.number_input("Quantidade de moradores na casa:", min_value=1, value=1, step=1)
with col2:
    renda_total = st.number_input("Salário/Renda Total da casa (R$):", min_value=0.0, value=2000.0, step=100.0)

dividir_contas = st.radio("As contas serão divididas igualmente entre os moradores?", ("Sim", "Não"))

st.markdown("---")

# --- PASSO 2: LANÇAMENTO DE GASTOS ---
st.header("📝 Lançamento de Gastos Mensais")
st.caption("Insira os valores para cada categoria abaixo:")

categorias = [
    "Água", "Energia", "Aluguel", "Cartões de Crédito", 
    "Plano de Internet", "Assinaturas", "Lazer", "Emergência", "Combustível"
]

valores_gastos = {}
tipos_gastos = {}
formas_pagamento = {}

# Criando formulários dinâmicos para cada categoria
for cat in categorias:
    with st.expander(f"🔹 {cat}", expanded=False):
        c1, c2, c3 = st.columns(3)
        with c1:
            valores_gastos[cat] = st.number_input(f"Valor para {cat} (R$):", min_value=0.0, value=0.0, key=f"val_{cat}")
        with c2:
            tipos_gastos[cat] = st.selectbox(f"Tipo:", ("Necessidade", "Desejo"), key=f"tipo_{cat}")
        with c3:
            formas_pagamento[cat] = st.selectbox(f"Forma de Pagamento:", ("Pix", "Dinheiro"), key=f"forma_{cat}")

st.markdown("---")

# --- PASSO 3: PROCESSAMENTO E DASHBOARD ---
if st.button("📊 Calcular e Gerar Relatório", type="primary"):
    total_necessidades = 0.0
    total_desejos = 0.0
    total_pix = 0.0
    total_dinheiro = 0.0
    
    for cat in categorias:
        valor = valores_gastos[cat]
        if valor > 0:
            # Separação por tipo
            if tipos_gastos[cat] == "Necessidade":
                total_necessidades += valor
            else:
                total_desejos += valor
            
            # Separação por forma de pagamento
            if formas_pagamento[cat] == "Pix":
                total_pix += valor
            else:
                total_dinheiro += valor

    gastos_totais = total_necessidades + total_desejos
    saldo_restante = renda_total - gastos_totais

    # Exibição dos Resultados
    st.header("📈 Diagnóstico Financeiro")
    
    kpi1, kpi2, kpi3 = st.columns(3)
    kpi1.metric(label="Total de Gastos", value=f"R$ {gastos_totais:,.2f}")
    kpi2.metric(label="Saldo Restante", value=f"R$ {saldo_restante:,.2f}")
    
    gasto_por_pessoa = gastos_totais / moradores if dividir_contas == "Sim" else gastos_totais
    kpi3.metric(label="Gasto por Pessoa", value=f"R$ {gasto_por_pessoa:,.2f}")

    # Detalhamento
    st.subheader("💡 Análise do Perfil de Consumo")
    st.write(f"• **Necessidades (Essencial):** R$ {total_necessidades:,.2f}")
    st.write(f"• **Desejos (Supérfluo):** R$ {total_desejos:,.2f}")
    
    st.subheader("💸 Como o dinheiro sai da conta")
    st.write(f"• **Total via PIX:** R$ {total_pix:,.2f}")
    st.write(f"• **Total via Dinheiro Vivo:** R$ {total_dinheiro:,.2f}")

    # Alertas de saúde financeira
    if saldo_restante < 0:
        st.error("⚠️ Atenção: As despesas superaram a renda total da casa!")
    elif total_necessidades > (renda_total * 0.5):
        st.warning("⚠️ Suas necessidades básicas estão consumindo mais de 50% da sua renda total.")
    else:
        st.success("✅ Tudo sob controle! Suas finanças estão equilibradas.")