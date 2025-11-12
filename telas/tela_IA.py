import os
from dotenv import load_dotenv
import google.generativeai as genai
from estante import conectar
from telas.tela_estante import limitar_texto

load_dotenv()
api_key = os.getenv("API_KEY")
genai.configure(api_key=api_key)

model = genai.GenerativeModel("models/gemini-2.5-pro")

def recomendar_livros_por_humor(humor):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT titulo, autores, descricao, capa FROM livros")
    livros = cursor.fetchall()
    conn.close()

    lista_livros = ""
    for i, (titulo, autores, descricao, capa) in enumerate(livros, start=1):
        descricao_resumida = limitar_texto(descricao, 400)
        lista_livros += f"{i}. {titulo} — {autores}\nDescrição: {descricao_resumida}\n\n"

    prompt = f"""
            Você é um assistente literário especializado em recomendar livros. O usuário quer ler algo assim: "{humor}".
            Aqui está uma lista de livros disponíveis no banco de dados:{lista_livros}
            Escolha apenas UM livro que melhor combine com o humor atual/assunto escolhido do usuário.
            Responda **exatamente** no formato abaixo:
            TÍTULO: [nome do livro escolhido]
            AUTOR(ES): [autores]
            JUSTIFICATIVA: [explique em até 4 linhas por que esse livro combina]
            """
    try:
        response = model.generate_content(prompt)
        texto = response.text.strip()

    # ===================== PARSING =====================

        titulo = autor = explicacao = ""
        for linha in texto.splitlines():
            if linha.upper().startswith("TÍTULO:"):
                titulo = linha.split(":", 1)[1].strip()
            elif linha.upper().startswith("AUTOR"):
                autor = linha.split(":", 1)[1].strip()
            elif linha.upper().startswith("JUSTIFICATIVA"):
                explicacao = linha.split(":", 1)[1].strip()

        for t, a, d, capa in livros:
            if titulo.lower() in t.lower():
                return [(t, a, capa, explicacao)]

        if livros:
            t, a, d, capa = livros[0]
            return [(t, a, capa, "Não foi possível identificar o livro exato, mas este é uma boa opção.")]

    except Exception as e:
        print(f"Erro ao gerar recomendação: {str(e)}")

    return []


