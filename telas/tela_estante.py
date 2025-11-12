import flet as ft
from estante import conectar, criar_tabela, remover_livro
from telas.tela_busca import carregar_imagem_url

def limitar_texto(texto, limite=400):
    return texto if len(texto) <= limite else texto[:limite].rstrip() + "..."

def ver_mais_popup(page: ft.Page, titulo: str, descricao_completa: str):
    def close_dialog(e):
        page.close(dialog)

    dialog = ft.AlertDialog(
        modal=True,
        scrollable=True,
        bgcolor="#f7f1e8",
        shape=ft.RoundedRectangleBorder(radius=15),
        title=ft.Row(
            [
                ft.Icon(ft.Icons.MENU_BOOK, color="#6b4f3a"),
                ft.Text(
                    titulo or "Descrição do Livro",
                    weight="bold",
                    size=16,
                    color="#3b2f2f",
                ),
            ],
            spacing=10,
            alignment=ft.MainAxisAlignment.START,
        ),
        content=ft.Container(
            content=ft.Text(
                descricao_completa or "Sem descrição disponível.",
                selectable=True,
                color="#4a4a4a",
                size=13,
            ),
            width=420,
            height=260,
            padding=10,
            border_radius=10,
            bgcolor="#f0e6d9",
        ),
        actions=[
            ft.TextButton(
                "Fechar",
                on_click=close_dialog,
                style=ft.ButtonStyle(
                    bgcolor={"": "#a78f78"},
                    color={"": "white"},
                    shape=ft.RoundedRectangleBorder(radius=8),
                ),
            )
        ],
    )
    
    page.open(dialog) 

def mostrar_estante_db(page: ft.Page):
    criar_tabela()
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id, titulo, autores, descricao, capa FROM livros")
    livros = cursor.fetchall()
    conn.close()
    cards = []

    if not livros:
        empty_text = ft.Container(
            content=ft.Text("Estante Vazia.", color="#666", size=14),
            margin=ft.margin.only(bottom=20),
            alignment=ft.alignment.center
        )
        cards.append(empty_text)
        return cards

    for id_livro, titulo, autores, descricao, capa in livros:
        if capa and carregar_imagem_url(capa):
            capa_widget = ft.Image(
                src=capa,
                width=70,
                height=100,
                border_radius=10,
                fit=ft.ImageFit.COVER,
                error_content=ft.Icon(ft.Icons.BOOK, size=40)
            )
        else:
            capa_widget = ft.Container(
                width=70,
                height=100,
                bgcolor="#d4c9b8",
                border_radius=10,
                content=ft.Icon(ft.Icons.BOOK, color="#8b7355", size=30),
                alignment=ft.alignment.center
            )

        def remover_e_atualizar(e, livro_id=id_livro, livro_titulo=titulo):
            remover_livro(livro_id)
            page.snack_bar = ft.SnackBar(
                content=ft.Text(f"'{livro_titulo}' removido da estante!"),
                bgcolor="#b8a28b",
                duration=2000
            )
            page.snack_bar.open = True
            
            if hasattr(page, 'trocar_aba'):
                page.trocar_aba("Estante")
            else:
                page.update()

        card = ft.Container(
            margin=ft.margin.only(bottom=15),  
            content=ft.Card(
                elevation=2,
                content=ft.Container(
                    bgcolor="#eae2d6",
                    padding=15,
                    border_radius=20,
                    content=ft.Row([
                        capa_widget,
                        ft.Column([
                            ft.Text(titulo or "Sem título", size=16, weight="bold", color="#2e2e2e"),
                            ft.Text(autores or "Autor desconhecido", size=13, italic=True, color="#6b5f5f"),
                            ft.Text(limitar_texto(descricao or "Sem descrição", 350), size=12, color="#4a4a4a"),
                            ft.Row([
                                ft.TextButton(
                                    "Ver mais",
                                    on_click=lambda e, t=titulo, d=descricao: ver_mais_popup(page, t, d)
                                ),
                                ft.TextButton("Editar", disabled=True),
                                ft.TextButton(
                                    "Remover", 
                                    style=ft.ButtonStyle(color=ft.Colors.RED_700),
                                    on_click=remover_e_atualizar
                                ),
                            ], spacing=10)
                        ], spacing=8, expand=True)
                    ], spacing=15)  
                )
            )
        )
        cards.append(card)

    return cards


def adicionar_a_estante(livro):
    criar_tabela()
    with conectar() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO livros (titulo, autores, descricao, capa)
            VALUES (?, ?, ?, ?)
        """, (livro["titulo"], livro["autores"], livro["descricao"], livro["capa"]))
        conn.commit()
    print(f"Livro salvo: {livro['titulo']}")

def remover_livro(id_livro: int):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM livros WHERE id = ?", (id_livro,))
    conn.commit()
    conn.close()
    print(f"Livro com ID {id_livro} removido da estante.")
