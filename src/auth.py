import streamlit as st
import google_auth_oauthlib.flow
from googleapiclient.discovery import build
from src.usuario import Usuario

class GoogleAuthService:
    def __init__(self):
        try:
            self.conf = st.secrets["web"] if "web" in st.secrets else st.secrets["google"]
            self.redirect_url = st.secrets["redirect_url"] if "redirect_url" in st.secrets else "http://localhost:8501"
        except Exception:
            st.error("Erro: Secrets não configurados corretamente.")
            st.stop()
            
        self.scopes = [
            "https://www.googleapis.com/auth/userinfo.email",
            "https://www.googleapis.com/auth/userinfo.profile",
            "openid"
        ]

    def login(self):
        """
        Gerencia o fluxo de OAuth2.
        Retorna: (ObjetoUsuario, UrlLogin)
        """
        # 1. Configuração manual para o Google aceitar
        client_config = {
            "web": {
                "client_id": self.conf["client_id"],
                "client_secret": self.conf["client_secret"],
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
            }
        }

        flow = google_auth_oauthlib.flow.Flow.from_client_config(
            client_config,
            scopes=self.scopes,
            redirect_uri=self.redirect_url
        )

        # Verifica se existe código na URL
        auth_code = st.query_params.get("code")

        # CENÁRIO 1: Usuário ainda não clicou no login
        if not auth_code:
            url, _ = flow.authorization_url(prompt='consent')
            return None, url

        # CENÁRIO 2: Usuário voltou com o código
        try:
            flow.fetch_token(code=auth_code)
            credentials = flow.credentials
            
            service = build('oauth2', 'v2', credentials=credentials)
            user_info = service.userinfo().get().execute()
            
            usuario = Usuario(
                nome=user_info.get('name'),
                email=user_info.get('email'),
                foto_url=user_info.get('picture')
            )
            
            # --- CORREÇÃO: LIMPEZA DA URL ---
            # Remove o código da URL para não tentar usar de novo no refresh
            st.query_params.clear()
            
            return usuario, None

        except Exception as e:
            # Se o código for inválido (invalid_grant), limpamos a URL também
            # para permitir que o usuário tente login de novo sem travar.
            st.error(f"Erro de autenticação (Tente novamente): {e}")
            return None, None