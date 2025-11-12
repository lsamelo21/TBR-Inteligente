import sqlite3

def conectar():
    return sqlite3.connect("estante.db")

def criar_tabela():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS livros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            autores TEXT,
            descricao TEXT,
            capa TEXT
        )
    """)
    conn.commit()
    conn.close()

def remover_livro(livro_id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM livros WHERE id = ?", (livro_id,))
    conn.commit()
    conn.close()

