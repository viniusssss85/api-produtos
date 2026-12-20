from fastapi.testclient import TestClient

from api_produtos import app


cliente = TestClient(app)


def test_inicio():
    resposta = cliente.get("/")
    assert resposta.status_code == 200
    assert resposta.json() == {"mensagem": "API de produtos funcionando"}


def test_listar_produtos():
    resposta = cliente.get("/produtos")
    assert resposta.status_code == 200
    assert isinstance(resposta.json(), list)


def test_buscar_produtos_por_nome():
    resposta = cliente.get("/produtos", params={"nome": "tec"})
    assert resposta.status_code == 200
    produtos = resposta.json()
    assert len(produtos) == 1
    assert produtos[0]["nome"] == "Teclado"


def test_filtrar_produtos_por_preco_maximo():
    resposta = cliente.get("/produtos", params={"preco_max": 100})
    assert resposta.status_code == 200
    produtos = resposta.json()
    assert len(produtos) == 1
    assert produtos[0]["nome"] == "Mouse"


def test_fluxo_completo_do_produto():
    # Criar
    resposta = cliente.post(
        "/produtos",
        json={"nome": "Produto de teste", "preco": 10.0, "estoque": 1},
    )
    assert resposta.status_code == 200
    produto = resposta.json()
    assert produto["nome"] == "Produto de teste"
    produto_id = produto["id"]

    # Buscar pelo id
    resposta = cliente.get(f"/produtos/{produto_id}")
    assert resposta.status_code == 200
    assert resposta.json()["id"] == produto_id

    # Atualizar
    resposta = cliente.put(
        f"/produtos/{produto_id}",
        json={"nome": "Produto de teste", "preco": 20.0, "estoque": 3},
    )
    assert resposta.status_code == 200
    assert resposta.json()["preco"] == 20.0
    assert resposta.json()["estoque"] == 3

    # Excluir
    resposta = cliente.delete(f"/produtos/{produto_id}")
    assert resposta.status_code == 200

    # Depois de excluir, buscar tem que dar 404
    resposta = cliente.get(f"/produtos/{produto_id}")
    assert resposta.status_code == 404


def test_produto_inexistente_retorna_404():
    resposta = cliente.get("/produtos/999999")
    assert resposta.status_code == 404


def test_preco_invalido_retorna_422():
    resposta = cliente.post(
        "/produtos",
        json={"nome": "Monitor", "preco": "abc", "estoque": 4},
    )
    assert resposta.status_code == 422