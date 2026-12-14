# Savana Starter Kit

Exemplo independente de como separar **pesquisa, redação e revisão** em etapas testáveis. Partindo de um catálogo de fontes, produz um rascunho em Markdown que permite rastrear cada trecho até o registro de origem.

- **Pesquisa:** seleciona até três registros por palavras em comum com o tema.
- **Redação:** monta uma nota de pesquisa com trechos e URLs.
- **Verificação:** rejeita evidência alterada, desconhecida, repetida ou sem referência. Se não houver evidência, não produz rascunho.

A demonstração é deliberadamente determinística: não usa modelos, APIs pagas nem faz chamadas à internet. O catálogo de exemplo é fictício. A verificação garante fidelidade ao catálogo fornecido, **não** confirma a veracidade, a atualidade ou o conteúdo das páginas.

## Executar

Requer Python 3.10+ e não precisa instalar dependências.

```sh
python savana.py fontes.exemplo.json --tema "cerâmica"
python -m unittest -v
```

Para guardar e verificar o resultado mais tarde, salve a saída em um arquivo UTF-8 e rode:

```sh
python savana.py fontes.exemplo.json --verificar rascunho.md
```

## Usar com fontes próprias

Faça uma cópia de `fontes.exemplo.json`. Cada registro contém `id` único, `titulo`, `url` HTTPS e `trecho` em uma única linha. Use fontes que você tem direito de consultar e citar. Passe o novo arquivo no primeiro argumento. Revise o conteúdo antes de compartilhar o resultado.

## Contribuir

Abra uma issue com o comando, o resultado esperado e um caso que possa ser reproduzido sem dados pessoais ou credenciais. Para mudanças no código, inclua um teste pequeno que cubra o comportamento. O exemplo não é uma integração com sistemas privados nem uma candidatura a programa de terceiros.

Licença: MIT (veja `LICENSE`).
