import streamlit as st
import pandas as pd
from io import BytesIO

# Configuração visual e título
st.set_page_config(page_title="M&M Gastos", page_icon="💰", layout="wide")
st.title("💰 M&M Gastos - Sistema de Gestão Mensal")
st.markdown("---")

# --- BANCO DE DADOS SIMULADO (Histórico Mês a Mês) ---
if "historico_financeiro" not in st.session_state:
    st.session_state["historico_financeiro"] = {}

# --- LISTA EXATA DE GASTOS EXIGIDA ---
LISTA_ITENS_PADRAO = [
    "Cagece", "Enel", "Brisanet", "Creditos", "Aluguel", 
    "Leda", "Feira", "Shoppe Miqueias", "Shoppe Malú", "Combustivel", 
    "Mounjaro", "Spotify", "Ligthroom", "Icloud", "Faturas Malú", 
    "Faturas Miqueias", "Google One", "Alicia", "Lourdes"
]

# --- ABAS DO APLICATIVO ---
aba_add, aba_historico = st.tabs(["📝 Adicionar Gastos & Rendas", "📊 Histórico & Relatórios"])

# ==========================================
# ABA 1: ADICIONAR GASTOS E ENTRADAS
# ==========================================
with aba_add:
    st.header("📌 Competência e Informações de Renda")
    
    col_mes, col_renda, col_guarda = st.columns(3)
    with col_mes:
        mes_referencia = st.selectbox("Selecione o Mês de Referência:", 
                                      ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", 
                                       "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"])
    with col_renda:
        renda_informada = st.number_input("Informativo de Renda Mensal (R$):", min_value=0.0, value=5000.0, step=100.0)
    with col_guarda:
        dinheiro_guardado = st.number_input("Informativo de Dinheiro Guardado / Reserva (R$):", min_value=0.0, value=0.0, step=100.0)

    st.markdown("---")
    st.header("💸 Lançamento de Itens de Despesa")
    st.caption("Abra as categorias para preencher o valor, classificação e método de pagamento.")

    # Gerenciar novos gastos dinâmicos
    if "novos_gastos_nomes" not in st.session_state:
        st.session_state["novos_gastos_nomes"] = []

    # Interface para adicionar novos gastos personalizados
    with st.expander("➕ ADICIONAR NOVO GASTO PERSONALIZADO", expanded=False):
        novo_nome = st.text_input("Nome do novo item de despesa:")
        if st.button("Inserir na Lista"):
            if novo_nome and novo_nome not in LISTA_ITENS_PADRAO and novo_nome not in st.session_state["novos_gastos_nomes"]:
                st.session_state["novos_gastos_nomes"].append(novo_nome)
                st.success(f"'{novo_nome}' adicionado com sucesso!")

    # Junta a lista padrão com os novos inseridos pelo usuário
    lista_completa_itens = LISTA_ITENS_PADRAO + st.session_state["novos_gastos_nomes"]

    valores_gastos = {}
    tipos_gastos = {}
    formas_pagamento = {}

    # Renderização dinâmica da lista de compras/contas
    for item in lista_completa_itens:
        with st.expander(f"🔹 {item}", expanded=False):
            c1, c2, c3 = st.columns(3)
            with c1:
                valores_gastos[item] = st.number_input(f"Valor (R$):", min_value=0.0, value=0.0, key=f"val_{item}_{mes_referencia}")
            with c2:
                tipos_gastos[item] = st.selectbox(f"Classificação:", ("Necessidade", "Desejo"), key=f"tipo_{item}_{mes_referencia}")
            with c3:
                formas_pagamento[item] = st.selectbox(f"Forma de Pgto:", ("Pix", "Dinheiro"), key=f"forma_{item}_{mes_referencia}")

    st.markdown("---")
    if st.button("💾 Salvar Dados do Mês", type="primary"):
        # Processando dados para salvar no estado da sessão
        dados_mes = []
        for item in lista_completa_itens:
            if valores_gastos[item] > 0:
                dados_mes.append({
                    "Item": item,
                    "Valor": valores_gastos[item],
                    "Classificação": tipos_gastos[item],
                    "Forma de Pagamento": formas_pagamento[item]
                })
        
        st.session_state["historico_financeiro"][mes_referencia] = {
            "renda": renda_informada,
            "guardado": dinheiro_guardado,
            "gastos": dados_mes
        }
        st.success(f"✅ Dados de {mes_referencia} salvos com sucesso no histórico!")

# ==========================================
# ABA 2: HISTÓRICO E EXPORTAÇÃO EXCEL
# ==========================================
with aba_historico:
    st.header("📊 Painel Mensal Descomplicado")
    
    mes_analise = st.selectbox("Selecione o mês para analisar/gerar relatório:", list(st.session_state["historico_financeiro"].keys()) if st.session_state["historico_financeiro"] else ["Nenhum dado salvo"])

    if mes_analise != "Nenhum dado salvo":
        data_mes = st.session_state["historico_financeiro"][mes_analise]
        
        # Métricas no topo
        g_df = pd.DataFrame(data_mes["gastos"])
        total_gasto = g_df["Valor"].sum() if not g_df.empty else 0.0
        saldo_livre = (data_mes["renda"] + data_mes["guardado"]) - total_gasto

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Renda Mensal", f"R$ {data_mes['renda']:,.2f}")
        m2.metric("Dinheiro Guardado", f"R$ {data_mes['guardado']:,.2f}")
        m3.metric("Total de Gastos", f"R$ {total_gasto:,.2f}")
        m4.metric("Saldo Livre", f"R$ {saldo_livre:,.2f}")

        # Tabela de itens
        st.subheader("📋 Lista Detalhada de Despesas")
        if not g_df.empty:
            st.dataframe(g_df, use_container_width=True)
            
            # --- FUNÇÃO PARA GERAR PLANILHA EXCEL ---
            def criar_excel():
                output = BytesIO()
                with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
                    # Planilha de Resumo
                    df_resumo = pd.DataFrame({
                        "Indicador Financeiro": ["Renda Mensal", "Dinheiro Guardado", "Total de Gastos", "Saldo Livre"],
                        "Valor (R$)": [data_mes['renda'], data_mes['guardado'], total_gasto, saldo_livre]
                    })
                    df_resumo.to_excel(writer, sheet_name="Resumo Geral", index=False)
                    
                    # Planilha de Gastos
                    g_df.to_excel(writer, sheet_name="Gastos Mensais", index=False)
                return output.getvalue()

            excel_data = criar_excel()
            
            st.download_button(
                label="📥 Baixar Relatório em Excel (.xlsx)",
                data=excel_data,
                file_name=f"MM_Gastos_{mes_analise}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        else:
            st.info("Nenhum gasto com valor maior que R$ 0,00 foi registrado neste mês.")
    else:
        st.info("Adicione e salve os dados de algum mês na primeira aba para habilitar os relatórios.")