import os
import sqlite3

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

load_dotenv()

BANCO_DADOS = os.getenv("BANCO_DADOS", "loja.db")

app = FastAPI(
    title="API de Produtos",
    description="API REST de cadastro de produtos com FastAPI e SQLite.",
)


class ProdutoNovo(BaseModel):
    nome: str
    preco: float
    estoque: int


def conectar():
    conexao = sqlite3.connect(BANCO_DADOS)
    conexao.row_factory = sqlite3.Row
    return conexao


def criar_tabela():
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            preco REAL NOT NULL,
            estoque INTEGER NOT NULL
        )
    """)
    cursor.execute("SELECT COUNT(*) FROM produtos")
    quantidade = cursor.fetchone()[0]
    if quantidade == 0:
        cursor.executemany(
            "INSERT INTO produtos (nome, preco, estoque) VALUES (?, ?, ?)",
            [
                ("Teclado", 150.0, 12),
                ("Mouse", 80.0, 5),
            ],
        )
    conexao.commit()
    conexao.close()


criar_tabela()


@app.get("/")
def inicio():
    return {"mensagem": "API de produtos funcionando"}


@app.get("/produtos")
def listar_produtos(
    nome: str | None = None,
    preco_max: float | None = Query(default=None, ge=0),
):
    condicoes = []
    parametros = []

    if nome is not None:
        condicoes.append("nome LIKE ?")
        parametros.append(f"%{nome}%")

    if preco_max is not None:
        condicoes.append("preco <= ?")
        parametros.append(preco_max)

    sql = "SELECT id, nome, preco, estoque FROM produtos"
    if condicoes:
        sql += " WHERE " + " AND ".join(condicoes)
    sql += " ORDER BY id"

    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute(sql, parametros)
    linhas = cursor.fetchall()
    conexao.close()
    return [dict(linha) for linha in linhas]


@app.get("/produtos/{produto_id}")
def buscar_produto(produto_id: int):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute(
        "SELECT id, nome, preco, estoque FROM produtos WHERE id = ?",
        (produto_id,),
    )
    linha = cursor.fetchone()
    conexao.close()
    if linha is None:
        raise HTTPException(status_code=404, detail="Produto nao encontrado")
    return dict(linha)


@app.post("/produtos")
def criar_produto(produto_novo: ProdutoNovo):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute(
        "INSERT INTO produtos (nome, preco, estoque) VALUES (?, ?, ?)",
        (produto_novo.nome, produto_novo.preco, produto_novo.estoque),
    )
    conexao.commit()
    novo_id = cursor.lastrowid
    conexao.close()
    return {
        "id": novo_id,
        "nome": produto_novo.nome,
        "preco": produto_novo.preco,
        "estoque": produto_novo.estoque,
    }


@app.put("/produtos/{produto_id}")
def atualizar_produto(produto_id: int, produto_novo: ProdutoNovo):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute(
        "UPDATE produtos SET nome = ?, preco = ?, estoque = ? WHERE id = ?",
        (produto_novo.nome, produto_novo.preco, produto_novo.estoque, produto_id),
    )
    alterados = cursor.rowcount
    conexao.commit()
    conexao.close()
    if alterados == 0:
        raise HTTPException(status_code=404, detail="Produto nao encontrado")
    return {
        "id": produto_id,
        "nome": produto_novo.nome,
        "preco": produto_novo.preco,
        "estoque": produto_novo.estoque,
    }


@app.delete("/produtos/{produto_id}")
def excluir_produto(produto_id: int):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("DELETE FROM produtos WHERE id = ?", (produto_id,))
    excluidos = cursor.rowcount
    conexao.commit()
    conexao.close()
    if excluidos == 0:
        raise HTTPException(status_code=404, detail="Produto nao encontrado")
    return {"mensagem": "Produto excluido"}