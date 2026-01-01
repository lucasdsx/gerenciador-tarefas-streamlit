import sqlite3

class BancoDeDados:
    def __init__(self, nome_arquivo="tarefas.db"):
        self.conn = sqlite3.connect(nome_arquivo, check_same_thread=False)
        self._criar_tabela()

    def _criar_tabela(self):
        cursor = self.conn.cursor()
        # MUDANÇA: Criamos colunas separadas para prioridade e categoria
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tarefas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT,
                email TEXT,
                tipo TEXT,
                prioridade TEXT,
                categoria TEXT,
                concluida INTEGER,
                data_criacao TEXT
            )
        ''')
        self.conn.commit()

    def inserir_tarefa(self, titulo, email, tipo, prioridade, categoria, data_str):
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO tarefas (titulo, email, tipo, prioridade, categoria, concluida, data_criacao)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (titulo, email, tipo, prioridade, categoria, 0, data_str))
        self.conn.commit()

    def buscar_por_email(self, email):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM tarefas WHERE email = ?", (email,))
        return cursor.fetchall()

    def marcar_como_concluida(self, id_tarefa):
        cursor = self.conn.cursor()
        cursor.execute("UPDATE tarefas SET concluida = 1 WHERE id = ?", (id_tarefa,))
        self.conn.commit()

    def excluir_tarefa(self, id_tarefa):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM tarefas WHERE id = ?", (id_tarefa,))
        self.conn.commit()