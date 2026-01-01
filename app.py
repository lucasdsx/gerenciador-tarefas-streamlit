import streamlit as st
# Config precisa ser a PRIMEIRA linha
st.set_page_config(page_title="Gerenciador de Tarefas", page_icon="✅", layout="centered")

from src.auth import GoogleAuthService
from src.tarefas import GerenciadorDeTarefas
from src.interface import renderizar_dashboard

# 1. Inicializa o Backend
if "gerenciador" not in st.session_state:
    st.session_state.gerenciador = GerenciadorDeTarefas()

# 2. Serviço de Autenticação (Agora com Cookies!)
auth_service = GoogleAuthService()

# 3. Lógica de Login Robusta
# Verifica se já está na RAM
if "usuario_logado" not in st.session_state:
    # Se não está na RAM, o auth_service tenta buscar do Cookie ou Logar no Google
    usuario, url_login = auth_service.login()
    
    if usuario:
        st.session_state.usuario_logado = usuario
    else:
        # Mostra tela de bloqueio
        st.title("🔒 Acesso Restrito")
        st.write("Para acessar suas tarefas, faça login.")
        if url_login:
            st.link_button("Entrar com Google", url_login)
        st.stop()

# Recupera o usuário da sessão
usuario = st.session_state.usuario_logado

# 4. Exibe a Interface
# IMPORTANTE: Passamos o auth_service para dentro, caso queiramos criar o botão de logout lá
renderizar_dashboard(usuario)

