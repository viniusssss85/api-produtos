# API de Produtos

API REST de cadastro de produtos, construída com Python, FastAPI e SQLite.
Permite criar, listar, buscar, atualizar e excluir produtos, com os dados
salvos em banco de dados. A listagem também aceita busca por trecho do nome
e filtro por preço máximo.

## Tecnologias

- Python
- FastAPI
- SQLite
- pytest

## Como rodar

Instale as dependências:

```bash
pip install -r requirements.txt
```

Ligue o servidor:

```bash
python -m uvicorn api_produtos:app --reload
```

Com o servidor ligado, abra a documentação interativa no navegador:

```
http://127.0.0.1:8000/docs
```

Na primeira execução, o banco de dados `loja.db` é criado automaticamente
e já vem com dois produtos cadastrados: Teclado e Mouse.

## Rotas

| Método | Rota                  | O que faz                                  |
| ------ | --------------------- | ------------------------------------------ |
| GET    | `/`                   | Confirma que a API está no ar              |
| GET    | `/produtos`           | Lista produtos, com filtros opcionais      |
| GET    | `/produtos/{id}`      | Busca um produto pelo id                   |
| POST   | `/produtos`           | Cadastra um produto novo                   |
| PUT    | `/produtos/{id}`      | Atualiza um produto existente              |
| DELETE | `/produtos/{id}`      | Exclui um produto                          |

## Busca e filtros

A rota `GET /produtos` aceita dois filtros opcionais na URL:

- `nome`: retorna produtos cujo nome contém o texto informado
- `preco_max`: retorna produtos com preço menor ou igual ao valor informado

Exemplos:

```
http://127.0.0.1:8000/produtos?nome=tec
http://127.0.0.1:8000/produtos?preco_max=100
http://127.0.0.1:8000/produtos?nome=tec&preco_max=200
```

Os dois filtros podem ser usados juntos, separados por `&`. Nesse caso,
o produto precisa atender às duas condições para aparecer na lista.

Exemplo de cadastro, no corpo do POST:

```json
{
  "nome": "Monitor",
  "preco": 900.0,
  "estoque": 4
}
```

Respostas de erro:

- `404` quando o id não existe
- `422` quando os dados enviados são inválidos, por exemplo um preço
  que não é número

## Testes

```bash
python -m pytest -v
```

Os testes cobrem a rota inicial, a listagem, a busca por nome, o filtro
por preço máximo, o fluxo completo de um produto (criar, buscar, atualizar,
excluir e confirmar o 404 depois da exclusão), o 404 para id inexistente
e o 422 para preço inválido.