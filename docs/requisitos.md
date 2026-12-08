# Requisitos do MVP

## Requisitos funcionais

- RF01: cadastrar peca com codigo unico, descricao, foto, custo, preco, localizacao, anuncio e situacao.
- RF02: vincular a peca ao anuncio do Mercado Livre e manter a situacao (em estoque, anunciado, vendido, indisponivel).
- RF03: buscar peca por codigo ou descricao e exibir localizacao e situacao.
- RF04: registrar a venda de uma peca e dar baixa no estoque.
- RF05: bloquear a venda e alertar quando a peca estiver sem localizacao, indisponivel ou ja vendida.
- RF06 (desejavel, fora do prototipo): calcular a margem por venda (preco de venda - custo - taxa - frete).

## Requisitos nao funcionais

- RNF01: acesso somente com autenticacao e senha com hash.
- RNF02: validacao dos dados tambem no servidor (campos vazios, codigo repetido, valores invalidos).
- RNF03: busca em ate 3 segundos (mediana de 5 medicoes, Slow 4G, Android intermediario).
- RNF04: acessibilidade: alvos de toque de 44x44 px, contraste 4,5:1, zoom de 200% e alertas por texto, simbolo e cor.
