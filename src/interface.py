import streamlit as st
import time
from src.tarefas import TarefaPessoal, TarefaProfissional

def exibir_cabecalho(usuario):
    """Renderiza a barra lateral e o título principal"""
    usuario.exibir_na_sidebar(st)
    primeiro_nome = usuario.nome.split()[0] if usuario.nome else "Visitante"
    st.title(f"Agenda de {primeiro_nome}")

def exibir_formulario_nova_tarefa(usuario):
    st.write("### O que vamos fazer hoje?")
    
    # 1. TIRA O RADIO DO FORMULÁRIO (Para atualizar na hora)
    # Adicionamos key="tipo_tarefa" para o Streamlit não se perder no refresh
    tipo = st.radio("Tipo de Tarefa:", ["Pessoal", "Profissional"], horizontal=True, key="tipo_tarefa")

    # 2. CALCULA AS OPÇÕES ANTES DE ENTRAR NO FORM
    if tipo == "Pessoal":
        opcoes_categorias = ["Casa", "Saúde", "Estudos", "Lazer", "Compras", "Finanças"]
    else:
        opcoes_categorias = ["Reunião", "Projeto", "Relatório", "Email", "Cliente", "Planejamento"]

    # 3. O FORMULÁRIO COMEÇA AQUI
    with st.form("form_criacao"):
        titulo = st.text_input("Título da Tarefa")
        
        c1, c2 = st.columns(2)
        
        # O selectbox recebe a lista que calculamos lá fora
        categoria = c1.selectbox("Categoria", opcoes_categorias)
        prioridade = c2.select_slider("Prioridade", ["Baixa", "Média", "Alta"])
        
        enviou = st.form_submit_button("Criar Tarefa")

    if enviou and titulo:
        # Passamos a categoria para ambas as classes
        if tipo == "Pessoal":
            nova_tarefa = TarefaPessoal(titulo, usuario.email, prioridade, categoria)
        else:
            nova_tarefa = TarefaProfissional(titulo, usuario.email, prioridade, categoria)
        
        st.session_state.gerenciador.adicionar(nova_tarefa)
        
        st.success(f"Tarefa '{titulo}' salva em {categoria}!")
        time.sleep(1)
        st.rerun()

def exibir_lista_tarefas(usuario):
    st.write("### Lista Atualizada")
    df = st.session_state.gerenciador.obter_dataframe(usuario.email)
    
    if not df.empty:
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.divider()
        
        tarefas_objs = st.session_state.gerenciador.listar_por_usuario(usuario.email)
        pendentes = [t for t in tarefas_objs if "Pendente" in t.status_formatado]
        
        if pendentes:
            st.write("#### Gerenciar Tarefas")
            tarefa_escolhida = st.selectbox(
                "Selecione a tarefa:", 
                pendentes, 
                format_func=lambda x: x.titulo
            )
            
            # --- MUDANÇA AQUI: BOTÕES LADO A LADO ---
            col_concluir, col_excluir = st.columns(2)
            
            with col_concluir:
                # Botão Padrão (Concluir)
                if st.button("Marcar como Feita ✅", use_container_width=True):
                    tarefa_escolhida.concluir() 
                    st.session_state.gerenciador.atualizar_concluida(tarefa_escolhida.id)
                    st.toast(f"Parabéns! Tarefa concluída.")
                    time.sleep(1)
                    st.rerun()

            with col_excluir:
                # Botão Vermelho (type="primary") para Excluir
                if st.button("Excluir Tarefa 🗑️", type="primary", use_container_width=True):
                    st.session_state.gerenciador.excluir(tarefa_escolhida.id)
                    st.toast("Tarefa removida da lista!")
                    time.sleep(1)
                    st.rerun()
    else:
        st.info("Nenhuma tarefa encontrada. Crie uma na aba ao lado!")

def renderizar_dashboard(usuario):
    exibir_cabecalho(usuario)
    aba_nova, aba_lista = st.tabs(["➕ Nova Tarefa", "📋 Minhas Tarefas"])
    
    with aba_nova:
        exibir_formulario_nova_tarefa(usuario) 
    with aba_lista:
        exibir_lista_tarefas(usuario)