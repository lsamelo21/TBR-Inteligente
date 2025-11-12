import flet as ft
import requests


def buscar_livros(termo):
    url = f"https://www.googleapis.com/books/v1/volumes?q={termo}"
    resposta = requests.get(url)

    if resposta.status_code == 200:
        dados = resposta.json()
        livros = []

        for item in dados.get("items", []):
            volume = item.get("volumeInfo", {})
            titulo = volume.get("title", "Sem título")
            autores = ", ".join(volume.get("authors", ["Autor desconhecido"]))
            descricao = volume.get("description", "Sem descrição")
            capa = volume.get("imageLinks", {}).get("thumbnail", "")

            livros.append({
                "titulo": titulo,
                "autores": autores,
                "descricao": descricao,
                "capa": capa
            })

        return livros
    else:
        print("erro ao buscar livros:", resposta.status_code)
        return []
    
def carregar_imagem_url(url):
    try:
        resposta = requests.get(url)
        if resposta.status_code == 200:
            return url 
        else:
            return None
    except:
        return None


