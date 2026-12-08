# Modelo de dados

## Entidades

- Peca: codigo (unico), descricao, foto, custo, preco, localizacao, anuncio, situacao.
- Anuncio: identificador do anuncio no Mercado Livre vinculado a uma peca.
- Venda: peca (uma venda por peca), preco de venda, taxa, frete, data.
- Usuario: nome, login e senha com hash (PBKDF2).

## Situacoes da peca

em_estoque, anunciado, vendido, indisponivel.

## Regras

- O codigo da peca e unico.
- Uma peca tem no maximo uma venda.
- Peca sem localizacao, indisponivel ou ja vendida nao pode ter venda registrada.
- A margem e calculada (preco de venda - custo - taxa - frete) e nao e gravada.
