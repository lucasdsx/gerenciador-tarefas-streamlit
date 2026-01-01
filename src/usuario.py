class Usuario:
    def __init__(self, nome, email, foto_url):
        self.nome = nome
        self.email = email
        self.foto_url = foto_url
    
    def exibir_na_sidebar(self, st_component):
        """Método visual para o usuário se desenhar na tela."""
        with st_component.sidebar:
            st_component.image(self.foto_url, width=60)
            st_component.write(f"Olá, **{self.nome}**!")
            st_component.divider()
            
            # --- BOTÃO DE SAIR ---
            if st_component.button("Sair", type="secondary"):
                # Limpa a memória (remove o usuario_logado e o gerenciador)
                st_component.session_state.clear()
                # Recarrega a página (vai voltar para a tela de login)
                st_component.rerun()