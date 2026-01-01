import pandas as pd
from datetime import datetime
from abc import ABC, abstractmethod
from src.criar_banco import BancoDeDados 

class Tarefa(ABC):
    def __init__(self, titulo, criador_email, prioridade, categoria, data_str=None, concluida=False, id=None):
        self.id = id
        self.titulo = titulo
        self.dono_email = criador_email
        self.prioridade = prioridade
        self.categoria = categoria # Agora todo mundo tem categoria!
        
        if data_str:
            data_limpa = data_str.split('.')[0]
            self.data_criacao = datetime.strptime(data_limpa, "%Y-%m-%d %H:%M:%S")
        else:
            self.data_criacao = datetime.now()
            
        self._concluida = bool(concluida)

    def concluir(self):
        self._concluida = True

    @property
    def status_formatado(self):
        return "✅ Feita" if self._concluida else "⏳ Pendente"

    @abstractmethod
    def obter_icone(self):
        pass

    def to_dict(self):
        return {
            "ID": self.id,
            "Ícone": self.obter_icone(),
            "Tarefa": self.titulo,
            "Categoria": self.categoria, # Mostra na tabela
            "Prioridade": self.prioridade,
            "Status": self.status_formatado,
            "Criado em": self.data_criacao.strftime("%d/%m/%Y %H:%M")
        }

class TarefaPessoal(Tarefa):
    def __init__(self, titulo, criador_email, prioridade, categoria, data_str=None, concluida=False, id=None):
        # Repassa tudo para a mãe
        super().__init__(titulo, criador_email, prioridade, categoria, data_str, concluida, id)

    def obter_icone(self):
        return "🏠"

class TarefaProfissional(Tarefa):
    def __init__(self, titulo, criador_email, prioridade, categoria, data_str=None, concluida=False, id=None):
        # Repassa tudo para a mãe (agora inclui categoria)
        super().__init__(titulo, criador_email, prioridade, categoria, data_str, concluida, id)

    def obter_icone(self):
        return "💼"

# --- GERENCIADOR ---
class GerenciadorDeTarefas:
    def __init__(self):
        self.db = BancoDeDados()

    def adicionar(self, tarefa: Tarefa):
        # Correção: Comparamos o NOME da classe (String) para evitar erros de reload
        if tarefa.__class__.__name__ == "TarefaPessoal":
            tipo = "Pessoal"
        else:
            tipo = "Profissional"
                
        self.db.inserir_tarefa(
            tarefa.titulo, 
            tarefa.dono_email, 
            tipo,
            tarefa.prioridade,
            tarefa.categoria,
            str(tarefa.data_criacao)
        )

    def listar_por_usuario(self, email_usuario):
        linhas = self.db.buscar_por_email(email_usuario)
        lista_objetos = []
        
        for linha in linhas:
            # linha = (id, titulo, email, tipo, prioridade, categoria, concluida, data)
            t_id, t_titulo, _, t_tipo, t_prioridade, t_categoria, t_concluida, t_data = linha
            
            # Instancia passando a categoria para ambos os tipos
            if t_tipo == "Pessoal":
                obj = TarefaPessoal(t_titulo, email_usuario, t_prioridade, t_categoria, t_data, t_concluida, t_id)
            else:
                obj = TarefaProfissional(t_titulo, email_usuario, t_prioridade, t_categoria, t_data, t_concluida, t_id)
            
            lista_objetos.append(obj)
            
        return lista_objetos

    def atualizar_concluida(self, id_tarefa):
        self.db.marcar_como_concluida(id_tarefa)

    def obter_dataframe(self, email_usuario):
        tarefas = self.listar_por_usuario(email_usuario)
        if not tarefas:
            return pd.DataFrame()
        return pd.DataFrame([t.to_dict() for t in tarefas])
    
    def excluir(self, id_tarefa):
        self.db.excluir_tarefa(id_tarefa)