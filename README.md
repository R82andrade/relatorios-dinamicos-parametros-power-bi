# Relatórios Dinâmicos com Parâmetros — Power BI

Projeto da formação **Power BI Analyst** da [DIO](https://www.dio.me/), desenvolvido por **Rodrigo Andrade** ([github.com/R82andrade](https://github.com/R82andrade)).

Este projeto **reutiliza o relatório de vendas do projeto anterior** (mesma base **Financial Sample**, mesma identidade visual: fundo claro, azul-petróleo e dourado, letra grande) e adiciona o recurso central do desafio: **parâmetros de campos** (*field parameters*). Em vez de duplicar páginas para cada recorte, o leitor do relatório troca a categoria e a métrica em seletores (*slicers*) e os visuais se redesenham na hora.

São duas visões dinâmicas:

1. **Visão 1 — parâmetro por categorias:** o mesmo gráfico analisa por **segmento, produto ou país**.
2. **Visão 2 — parâmetro por valores:** o mesmo gráfico exibe **vendas, lucro, unidades ou margem %**.

## Descrição para o formulário da DIO (312 caracteres)

> Relatório dinâmico no Power BI reutilizando a Financial Sample (700 registros): parâmetros de campos para alternar categorias (segmento, produto e país) e métricas (vendas, lucro, unidades e margem), com a mesma identidade visual do relatório anterior e storytelling sobre Government, Enterprise e rentabilidade.

## Base de dados

| Item | Detalhe |
| --- | --- |
| Base | Financial Sample (amostra do curso), em [`dados/Financial Sample.xlsx`](dados/Financial%20Sample.xlsx) |
| Registros | 700, de set/2013 a dez/2014 |
| Dimensões | 5 segmentos, 5 países, 6 produtos |
| Medidas da base | Unidades vendidas, vendas, custo (COGS), lucro, descontos e data |

## O que são parâmetros de campos

Um parâmetro de campos é uma tabela especial que guarda **referências a campos ou medidas** (via `NAMEOF`). Quando essa tabela entra em um visual e em um slicer, a seleção do slicer decide **qual campo o visual usa** — o eixo ou o valor muda sem precisar de uma página nova para cada combinação. É a forma nativa do Power BI de criar relatórios "troca a métrica / troca o recorte" sem DAX com `SWITCH` e sem duplicar visuais.

### Como criar no Power BI Desktop

1. Abra o relatório do projeto anterior (ou importe a Financial Sample).
2. Crie primeiro as medidas base (ver [`medidas.dax`](medidas.dax)): `Total Sales`, `Total Profit`, `Total Unidades` e `Margem %`.
3. Na guia **Modelagem**, clique em **Novo parâmetro › Campos**.
4. Dê um nome ao parâmetro (ex.: `Parametro Categoria`), adicione os campos na ordem desejada (`Segment`, `Product`, `Country`), marque **"Adicionar segmentação de dados a esta página"** e clique em **Criar**.
5. Repita para o parâmetro de métricas (`Parametro Metrica`), adicionando as quatro medidas.
6. Arraste a coluna do parâmetro para o **eixo** do visual (visão 1) ou para o **valor** do visual (visão 2). No slicer, ative **seleção única**.

O Power BI gera uma tabela calculada no formato `{ ("Segmento", NAMEOF('Financial Sample'[Segment]), 0), ... }`. O arquivo [`medidas.dax`](medidas.dax) traz esse código comentado, equivalente ao que a interface cria, para quem preferir montar pela DAX (Modelagem › Nova tabela) ou revisar o que foi gerado.

### Cuidados práticos

- **Formato acompanha a medida:** vendas e lucro aparecem em US$, unidades como inteiro e margem como percentual, sem ajuste extra. Deixe o eixo automático, porque a escala de unidades é muito maior que a da margem.
- **Valor negativo visível:** no recorte de lucro, o Enterprise fica negativo; a formatação condicional (valor < 0 em vermelho) mantém o alerta evidente.
- **Sem relacionamento:** a tabela do parâmetro fica desconectada da base, por design — não crie relacionamento com ela.
- **Título dinâmico:** as medidas `Titulo Dinamico Categoria` e `Titulo Dinamico Metrica` (em [`medidas.dax`](medidas.dax)) podem ser ligadas ao título do visual (Formato › Título › fx) para o título acompanhar a seleção.

## As visões

### Visão 1 — Categorias: análise por segmento (e por país, trocando o seletor)

O seletor **"Analisar por"** troca o campo do eixo dos dois gráficos (vendas e lucro) entre segmento, produto e país. As duas imagens abaixo são **a mesma página** com seleções diferentes do parâmetro — é exatamente essa a troca que o recurso permite.

![Visão 1 por segmento](imagens/01_visao_categorias_segmento.png)

Por segmento, o contraste é forte: Government lidera vendas (US$ 52,5 mi) e lucro (US$ 11,4 mi), enquanto Enterprise vende US$ 19,6 mi e fecha com prejuízo de US$ 0,61 mi.

![Visão 1 por país](imagens/02_visao_categorias_pais.png)

Trocando só o parâmetro para país, a história muda: os cinco países vendem valores parecidos (US$ 20,9 mi a US$ 25,0 mi) e nenhum fecha no vermelho — o problema do Enterprise é de segmento, não de geografia. Na opção produto, Paseo lidera as vendas com US$ 33,0 mi e a melhor margem é do Amarilla (15,9%).

### Visão 2 — Valores: vendas × lucro por segmento

O seletor **"Métrica"** troca a medida exibida no mesmo gráfico: vendas, lucro, unidades ou margem %. As imagens mostram as duas seleções que contam a história principal do relatório.

![Visão 2 com métrica Vendas](imagens/03_visao_valores_vendas.png)

Em vendas, Government (US$ 52,5 mi, 44,2% do total) e Small Business (US$ 42,4 mi) concentram cerca de 80% do faturamento, e Enterprise aparece confortável em terceiro lugar.

![Visão 2 com métrica Lucro](imagens/04_visao_valores_lucro.png)

Ao trocar a métrica para lucro, o ranking desmonta: Government gera US$ 11,4 mi (**65% de todo o lucro positivo**) e Enterprise, terceiro em vendas, cai para o prejuízo de US$ 0,61 mi. Channel Partners, o menor em vendas (US$ 1,8 mi), lucra US$ 1,32 mi — margem de 73,1%. Nas outras seleções do mesmo visual: em unidades, Government também lidera (470,7 mil); em margem %, Channel Partners (73,1%) e Midmarket (27,7%) ficam no topo e Enterprise vai a −3,1%.

### Storytelling — o que os parâmetros revelam

![Storytelling](imagens/05_storytelling.png)

## Principais descobertas

Números calculados diretamente da base (700 registros, set/2013 a dez/2014) e conferidos pelo script [`relatorios_parametros.py`](relatorios_parametros.py):

- **Vendas totais de US$ 118,7 milhões** e **lucro de US$ 16,9 milhões**, margem de **14,2%**, com **1,126 milhão de unidades** vendidas.
- **Government concentra o resultado:** US$ 52,5 mi em vendas (44,2% do total) e US$ 11,39 mi de lucro — **65,0% de todo o lucro positivo**, com margem de 21,7%. A empresa depende de um segmento só: risco e oportunidade ao mesmo tempo.
- **Vender muito não é lucrar:** Enterprise é o terceiro segmento em vendas (US$ 19,6 mi) e o único no vermelho, com **prejuízo de US$ 0,61 mi** (margem de −3,1%). É o recorte que pede ação em preço, desconto e custo — e ele só aparece quando a métrica troca de vendas para lucro.
- **Pequeno e muito rentável:** Channel Partners (US$ 1,8 mi de vendas, margem de **73,1%**) e Midmarket (US$ 2,4 mi, margem de **27,7%**) são os segmentos mais eficientes por real vendido.
- **Por país, equilíbrio:** vendas entre US$ 20,9 mi (México) e US$ 25,0 mi (EUA), com margens de 12,0% (EUA, a menor) a 15,7% (Alemanha, a maior). Nenhum país fecha no vermelho.
- **Por produto, Paseo lidera** com US$ 33,0 mi de vendas (27,8% do total); a melhor margem é do Amarilla (**15,9%**) e a menor, do Velo (12,6%).

A conclusão do storytelling: com dois parâmetros de campos, o relatório anterior ganha muitos recortes sem ganhar páginas — quem lê escolhe a categoria e a métrica, e a história muda na hora, do domínio do Government ao alerta do Enterprise.

## Estrutura do repositório

```
.
├── README.md                    # este arquivo
├── medidas.dax                  # medidas + parâmetros de campos comentados
├── relatorios_parametros.py     # cálculo dos números e geração das prévias
├── dados/
│   └── Financial Sample.xlsx    # amostra de vendas do curso
└── imagens/
    ├── 01_visao_categorias_segmento.png
    ├── 02_visao_categorias_pais.png
    ├── 03_visao_valores_vendas.png
    ├── 04_visao_valores_lucro.png
    └── 05_storytelling.png
```

## Ferramentas

- **Power BI Desktop** — modelagem, parâmetros de campos, slicers e visuais dinâmicos
- **DAX** — medidas e tabelas de parâmetro ([`medidas.dax`](medidas.dax))
- **Python (pandas + matplotlib)** — conferência dos números e geração das prévias das páginas ([`relatorios_parametros.py`](relatorios_parametros.py)), para garantir que cada valor exibido bate com a base

## Como reproduzir

**No Power BI**

1. Importe [`dados/Financial Sample.xlsx`](dados/Financial%20Sample.xlsx) (ou abra o relatório do projeto anterior).
2. Crie as quatro medidas de [`medidas.dax`](medidas.dax) (seção 1).
3. Crie os dois parâmetros em **Modelagem › Novo parâmetro › Campos** (passo a passo acima) ou cole as tabelas da seção 2 do arquivo DAX.
4. Monte as duas visões seguindo a seção 3 do arquivo DAX e as imagens deste README, mantendo a estilização do relatório anterior (fundo claro, azul-petróleo `#0F7D86`, dourado `#D9A84E`, letra grande).
5. Teste as trocas: segmento → país na visão 1 e vendas → lucro na visão 2 devem reproduzir os valores das imagens.

**Conferência dos números fora do Power BI**

```bash
pip install pandas matplotlib openpyxl
python3 relatorios_parametros.py
```

O script recalcula os indicadores, imprime os agrupamentos por segmento, produto e país e regenera as cinco imagens em `imagens/` (1792×1008).

## Autor

**Rodrigo Andrade** — desenvolvedor Python júnior em transição para dados e BI.
GitHub: [github.com/R82andrade](https://github.com/R82andrade)
