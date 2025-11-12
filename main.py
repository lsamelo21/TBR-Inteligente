import flet as ft
from telas.tela_estante import mostrar_estante_db, adicionar_a_estante
from telas.tela_busca import buscar_livros
from telas.tela_IA import recomendar_livros_por_humor


def main(page: ft.Page):
    page.title = "TBR Inteligente"
    page.theme_mode = "light"
    page.scroll = "adaptive"
    page.window_width = 750
    page.window_height = 550
    page.padding = 0
    page.vertical_alignment = ft.MainAxisAlignment.START
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    imagem_fundo = "C:/Users/laura/Documents/Projeto_Livros/assets/books (4).png"

    content_area = ft.ListView(spacing=4, expand=True, auto_scroll=False)

    # ===================== FUNÇÕES PRINCIPAIS =====================

    def trocar_aba(nome):
        print(f"Trocando para aba: {nome}")
        content_area.controls.clear()
        if nome == "Estante":
            cards = mostrar_estante_db(page)
            content_area.controls.extend(cards)

        elif nome == "Escolher Leitura":
            executar_recomendacao()

        page.update()

    # ===================== BUSCA =====================
    
    def executar_busca(e):
        termo = campo_busca.value.strip()
        if termo == "":
            return

        resultados = buscar_livros(termo)
        content_area.controls.clear()

        def confirmar_adicao(l):
            adicionar_a_estante(l)

            def fechar_dialogo(e):
                page.close(dialogo)

            dialogo = ft.AlertDialog(
                modal=True,
                bgcolor="#f7f1e8",
                shape=ft.RoundedRectangleBorder(radius=15),
                content=ft.Container(
                    width=300,   
                    height=150,  
                    padding=20,
                    content=ft.Column([
                        ft.Icon(ft.Icons.CHECK_CIRCLE, color="#4CAF50", size=40),
                        ft.Text(
                            f"'{l['titulo']}' foi adicionado à sua estante!",
                            size=14,
                            color="#3e302b",
                            text_align=ft.TextAlign.CENTER,
                            weight="bold"
                        )
                    ], 
                    horizontal_alignment="center", 
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=10)
                ),
                actions=[
                    ft.TextButton(
                        "Fechar",
                        on_click=fechar_dialogo,
                        style=ft.ButtonStyle(
                            bgcolor={"": "#a78f78"},
                            color={"": "white"},
                            shape=ft.RoundedRectangleBorder(radius=8),
                        ),
                    )
                ],
                actions_alignment=ft.MainAxisAlignment.CENTER
            )

            page.open(dialogo)


        if resultados:
            for livro in resultados[:5]:
                card = ft.Card(
                    content=ft.Container(
                        bgcolor="#eae2d6",
                        padding=15,
                        border_radius=20,
                        content=ft.Row([
                            ft.Image(src=livro["capa"], width=70, height=100, border_radius=10),
                            ft.Column([
                                ft.Text(livro["titulo"], size=15, weight="bold", color="#2e2e2e"),
                                ft.Text(livro["autores"], size=12, italic=True, color="#6b5f5f"),
                                ft.Text(livro["descricao"], size=12, color="#555555", max_lines=7),
                                ft.ElevatedButton(
                                    text="Adicionar à estante",
                                    bgcolor="#b8a28b",
                                    color="white",
                                    on_click=lambda _, l=livro: confirmar_adicao(l),
                                    style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=10))
                                )
                            ], spacing=5)
                        ])
                    )
                )
                content_area.controls.append(card)
        else:
            content_area.controls.append(ft.Text("Nenhum resultado encontrado.", color="#666"))
        page.update()

    # ===================== RECOMENDAÇÃO =====================

    def executar_recomendacao(e=None):
        content_area.controls.clear()
        campo_humor = ft.TextField(
            label="Como você está se sentindo?",
            hint_text="Digite o tema da sua próxima leitura...",
            bgcolor="#fdf8f2",
            border_radius=10,
            color="#3e302b",
            border_color="#d6c7b0",
            hint_style=ft.TextStyle(color="#7b6e60", italic=True),
            text_style=ft.TextStyle(color="#3e302b"),
            width=300,
        )

        def gerar_recomendacao(_):
            humor = campo_humor.value.strip()
            if not humor:
                return

            content_area.controls.clear()
            carregando = ft.Column(
                [
                    ft.ProgressRing(color="#b79984", width=50, height=50),
                    ft.Text("Gerando recomendação...", color="#4b3f3f", size=13, italic=True)
                ],
                spacing=10,
                horizontal_alignment="center",
                alignment=ft.MainAxisAlignment.CENTER,
            )
            content_area.controls.append(ft.Row([carregando], alignment="center"))
            page.update()

            livros = recomendar_livros_por_humor(humor)
            content_area.controls.clear()

            if livros:
                titulo, autor, capa, explicacao = livros[0]

                content_area.controls.append(
                    ft.Text(
                        f"Tema Informado: “{humor}”",
                        italic=True,
                        color="#4b3f3f",
                        size=13,
                        text_align=ft.TextAlign.CENTER
                    )
                )

                card = ft.Container(
                    bgcolor="#f8f1e4",
                    border=ft.border.all(1, "#d6c7b0"),
                    border_radius=15,
                    padding=20,
                    margin=ft.margin.only(top=20, bottom=10),
                    width=420,
                    content=ft.Row(
                        [
                            ft.Image(src=capa, width=100, height=140, border_radius=10),
                            ft.Column(
                                [
                                    ft.Text(titulo, size=18, weight="bold", color="#3e302b"),
                                    ft.Text(autor, size=13, italic=True, color="#6b5f5f"),
                                    ft.Text(explicacao, size=12, color="#4a4a4a", text_align=ft.TextAlign.JUSTIFY),
                                ],
                                spacing=8,
                                expand=True,
                                alignment=ft.MainAxisAlignment.START,
                            ),
                        ],
                        spacing=15,
                        alignment=ft.MainAxisAlignment.CENTER
                    )
                )
                content_area.controls.append(ft.Row([card], alignment="center"))
            else:
                content_area.controls.append(
                    ft.Text(
                        "Nenhum livro combina com esse tema",
                        color="#4b3f3f",
                        size=12,
                        text_align=ft.TextAlign.CENTER
                    )
                )

            content_area.controls.append(
                ft.Row(
                    [
                        ft.ElevatedButton(
                            text="Fazer outra recomendação",
                            bgcolor="#b79984",
                            color="white",
                            on_click=executar_recomendacao,
                            style=ft.ButtonStyle(
                                shape=ft.RoundedRectangleBorder(radius=10),
                                padding=15
                            )
                        )
                    ],
                    alignment="center"
                )
            )

            page.update()

        caixa_central = ft.Container(
            bgcolor="#f5ede0",
            border=ft.border.all(1, "#d6c7b0"),
            border_radius=20,
            width=500,
            padding=30,
            margin=ft.margin.only(top=55),
            content=ft.Column(
                [
                    ft.Text(
                        "✨Escolher Leitura✨",
                        size=25,
                        weight="bold",
                        color="#3e302b",
                        text_align=ft.TextAlign.CENTER
                    ),
                    ft.Text(
                        "Descubra um livro que combine com seu humor de hoje.",
                        italic=True,
                        color="#6b5f5f",
                        size=14,
                        text_align=ft.TextAlign.CENTER
                    ),
                    campo_humor,
                    ft.Row(
                        [
                            ft.ElevatedButton(
                                text="Me indique um livro",
                                bgcolor="#b79984",
                                color="white",
                                on_click=gerar_recomendacao,
                                style=ft.ButtonStyle(
                                    shape=ft.RoundedRectangleBorder(radius=10),
                                    padding=15
                                )
                            )
                        ],
                        alignment="center"
                    )
                ],
                spacing=15,
                horizontal_alignment="center"
            )
        )

        content_area.controls.append(
            ft.Row([caixa_central], alignment="center")
        )

        page.update()


    # ===================== CABEÇALHO =====================

    campo_busca = ft.TextField(
        hint_text="Pesquisar por título ou autor...",
        prefix_icon=ft.Icons.SEARCH,
        bgcolor="#e6d9c3",
        border_radius=20,
        color="#2f2f2f",
        hint_style=ft.TextStyle(color="#7b6e60"),
        expand=True,
        border_color="transparent"
    )

    btn_buscar = ft.ElevatedButton(
        "Procurar",
        bgcolor="#b8a28b",
        color="white",
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=10)),
        on_click=executar_busca
    )

    barra_busca = ft.Row([campo_busca, btn_buscar], spacing=10)

    # ===================== ABAS =====================

    abas = ft.Tabs(
        tabs=[
            ft.Tab(text="Estante", icon=ft.Icons.BOOK),
            ft.Tab(text="Escolher Leitura", icon=ft.Icons.CASINO),
            ft.Tab(text="Resenhas", icon=ft.Icons.RATE_REVIEW)
        ],
        on_change=lambda e: trocar_aba(e.control.tabs[e.control.selected_index].text)
    )

    # ===================== LAYOUT FINAL =====================

    conteudo_principal = ft.Container(
        content=ft.Column(
            [
                barra_busca,
                abas,
                ft.Container(
                    content=content_area,
                    expand=True,
                    clip_behavior=ft.ClipBehavior.NONE,
                ),
            ],
            expand=True,
        ),
        padding=20,
        expand=True,
    )

    page.add(
        ft.Stack(
            [
                ft.Container(
                    content=ft.Image(
                        src=imagem_fundo,
                        fit=ft.ImageFit.NONE,
                        repeat=ft.ImageRepeat.REPEAT,
                        width=1265,  
                        height=2500,
                    ),
                    expand=True,
                ),             
                ft.Container(
                    content=conteudo_principal,
                    expand=True,
                    padding=20
                )
            ],
            expand=True
        )
    )

    trocar_aba("Estante")

ft.app(target=main)
