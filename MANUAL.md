# Manual do Sistema de Gestão - Salgateria

## Sumário
1. [Acesso](#1-acesso)
2. [Dashboard](#2-dashboard)
3. [Fluxo de Caixa](#3-fluxo-de-caixa)
4. [Vendas (PDV)](#4-vendas-pdv)
5. [Estoque](#5-estoque)
6. [Despesas](#6-despesas)
7. [Produtos](#7-produtos)
8. [Fornecedores](#8-fornecedores)
9. [Funcionários](#9-funcionários)
10. [Contas a Pagar/Receber](#10-contas-a-pagarreceber)
11. [Relatórios](#11-relatórios)
12. [Clientes](#12-clientes)
13. [Delivery](#13-delivery)
14. [Caixa (Abertura/Fechamento)](#14-caixa-aberturafechamento)
15. [Compras (Insumos)](#15-compras-insumos)
16. [Lotes e Validade](#16-lotes-e-validade)
17. [Ponto Eletrônico](#17-ponto-eletrônico)
18. [Produção](#18-produção)
19. [Metas de Venda](#19-metas-de-venda)
20. [Cardápio Digital](#20-cardápio-digital)
21. [Configurações](#21-configurações)
22. [Backup](#22-backup)
23. [Atalhos e Dicas](#23-atalhos-e-dicas)

---

## 1. Acesso

Abra o navegador e acesse:
```
http://localhost:5000
```

**Login padrão:**
- Usuário: `admin`
- Senha: `admin123`

### Tipos de usuário
- **Administrador** (admin): acesso completo a todas as funções
- **Operador**: pode realizar vendas e consultas, mas não altera configurações

Para criar novos usuários, acesse Configurações (disponível apenas para admin).

---

## 2. Dashboard

Tela inicial com resumo do negócio:

- **Saldo Atual**, **Vendas do Mês**, **Despesas do Mês**, **Lucro do Mês**
- **Status do Caixa** (aberto/fechado)
- **Metas do mês** (percentual de cada funcionário)
- **Gráfico de Vendas por Dia**
- **Gráfico de Despesas por Categoria**
- **Gráfico de Resumo Financeiro**
- **Alertas rápidos**: produtos com estoque baixo, contas pendentes

Os gráficos são interativos — passe o mouse para ver detalhes.

---

## 3. Fluxo de Caixa

Registro de todas as entradas e saídas financeiras.

### Adicionar movimento
1. Selecione **Entrada** ou **Saída**
2. Preencha descrição, categoria e valor
3. Clique no botão verde ✓

### Filtrar por período
1. Selecione data inicial e final
2. Clique em **Filtrar**
3. Para limpar, clique em **Limpar**

### Excluir movimento
Clique no ícone 🗑️ ao lado do movimento desejado.

> **Nota:** Excluir um movimento não afeta vendas ou despesas originais.

---

## 4. Vendas (PDV)

Sistema de Ponto de Venda com interface touch.

### Realizar uma venda
1. **Selecione o produto** — clique no card do produto desejado na grade à esquerda
2. **Filtre por categoria** — use as abas (Todas, Salgados, Bebidas, etc.)
3. **Busque pelo nome** — campo de busca acima da grade
4. **Ajuste a quantidade** — use os botões **+** e **-** no carrinho
5. **Selecione forma de pagamento**: Dinheiro, PIX, Cartão ou Fiado
6. **Vendedor** (opcional): selecione para calcular comissão
7. **Cliente** (opcional): selecione cliente cadastrado
8. **Desconto**: informe valor em R$ (opcional)
9. Clique em **Finalizar Venda**

### Comprovante
Após finalizar, clique no ícone 🖨️ ao lado da venda na lista para imprimir.

### Excluir venda
Clique no ícone 🗑️ — a venda é removida e o estoque é restaurado.

> **Atenção:** Excluir uma venda também remove a movimentação financeira gerada.

---

## 5. Estoque

Controle de quantidade de cada produto.

### Ajustar estoque
1. Clique no ícone ✏️ ao lado do produto
2. Informe a nova **quantidade** e/ou **estoque mínimo**
3. Clique em **Salvar**

### Indicadores
- **OK** (verde): estoque normal
- **ESTOQUE BAIXO!** (vermelho): quantidade abaixo do mínimo
- Linha amarela: produto próximo do mínimo

> O estoque é atualizado automaticamente ao realizar vendas (diminui) e compras (aumenta).

---

## 6. Despesas

Registro de despesas do negócio.

### Adicionar despesa
1. Preencha **descrição**, **categoria**, **forma de pagamento** e **valor**
2. Marque **Pago** se já foi paga
3. Clique em **Adicionar Despesa**

### Excluir despesa
Clique no ícone 🗑️ — a despesa e sua movimentação financeira são removidas.

---

## 7. Produtos

Cadastro e edição de produtos.

### Cadastrar produto
1. Preencha: **Nome**, **Categoria**, **Unidade**
2. Informe **Preço de Venda** e **Preço de Custo**
3. **Estoque** e **Estoque Mínimo** (opcional)
4. Clique em **Salvar**

### Editar produto
Clique no ícone ✏️ — um modal abre com todos os campos preenchidos. A margem de lucro é calculada automaticamente.

### Excluir produto
Clique no ícone 🗑️ — o produto é desativado (não aparece nas vendas, mas o histórico é preservado).

### Criar categoria inline
No formulário de Novo Produto, se a categoria desejada não existe, vá em **Configurações > Categorias** para adicionar.

---

## 8. Fornecedores

Cadastro de fornecedores.

- Nome, contato, telefone e email
- Utilizado nas **Contas a Pagar** e **Compras**

---

## 9. Funcionários

Gestão completa de funcionários.

### Cadastrar
- Nome, cargo, telefone, salário, **comissão (%)**
- Data de admissão e dia de pagamento
- Observações

### Demitir
Clique no ícone 👤❌ — o funcionário é desativado e aparece na seção "Desligados".

### Pagar salário
Clique no ícone 💰 — gera automaticamente:
- Uma **despesa** no valor do salário
- Um **movimento de saída** no fluxo de caixa
- Categoria "Salários"

### Ver vendas do funcionário
Clique no nome para ver o histórico de vendas com as comissões.

### Definir meta
Na página de Funcionários, use o formulário **Metas** para definir meta do mês.

---

## 10. Contas a Pagar/Receber

Controle de contas pendentes.

### Abas
- **A Receber**: valores que clientes devem
- **A Pagar**: contas a vencer

### Registrar conta a receber
- Informe cliente, descrição e valor
- Ao receber, clique em ✓ — gera entrada no caixa

### Registrar conta a pagar
- Informe descrição, valor, vencimento e fornecedor
- Ao pagar, clique em ✓ — gera saída no caixa

### Status
- **PENDENTE** (amarelo): aguardando pagamento
- **ATRASADO** (vermelho): venceu e não foi pago
- **PAGO/RECEBIDO** (verde): quitado

---

## 11. Relatórios

### DRE (Demonstrativo de Resultados)
- Receitas, despesas e lucro do período selecionado
- Gráfico de barras comparativo
- Tabela de **Lucro por Produto**
- Produtos mais vendidos
- Vendas por forma de pagamento

### Exportar dados
Botões para baixar CSV de:
- Vendas
- Movimentações financeiras
- Produtos

### Produção vs Vendas
Compare o que foi produzido vs o que foi vendido em um período.

### Navegação
Selecione mês e ano e clique em **Atualizar**.

---

## 12. Clientes

Cadastro de clientes para vendas fiado e delivery.

- Nome, telefone, endereço, bairro, email
- Clientes aparecem no select de **Vendas** para vincular à venda
- Venda fiado gera automaticamente uma **conta a receber**

---

## 13. Delivery

### Bairros de Entrega
- Cadastre bairros com **taxa de entrega** (R$) e **tempo estimado**
- Utilize nas vendas para calcular taxa

### Motoristas
- Cadastre motoristas com nome, telefone e veículo
- Vincule às entregas

---

## 14. Caixa (Abertura/Fechamento)

Controle de abertura e fechamento do caixa diário.

### Abrir caixa
1. Informe o **valor inicial** (dinheiro em caixa no início do dia)
2. Clique em **Abrir Caixa**

### Fechar caixa
1. Informe o **valor final** (dinheiro contado ao fim do dia)
2. O sistema mostra o **valor esperado** com base nos movimentos
3. Clique em **Fechar Caixa**

### Histórico
Visualize todos os dias com status, valores e horários.

> **Dica:** A diferença entre valor esperado e valor final ajuda a identificar erros.

---

## 15. Compras (Insumos)

Registro de notas de compra de insumos/produtos.

### Registrar compra
1. Selecione **fornecedor**
2. Informe **número da nota** (opcional)
3. Selecione **forma de pagamento**
4. Na seção "Itens", escolha o **produto**, **quantidade** e **preço unitário**
5. Clique em **+** para adicionar
6. Opcional: informe **data de validade** para gerar lote automaticamente
7. Clique em **Finalizar Compra**

### Impactos automáticos
- **Estoque** do produto é **aumentado**
- **Preço de custo** é atualizado
- **Lote** é criado (se informar validade)
- Movimento de **saída** financeira é registrado

---

## 16. Lotes e Validade

Controle de lotes com data de validade.

### Registrar lote
- Produto, quantidade, data de validade, número do lote

### Visualizar
- Lotes **vencidos** aparecem em vermelho (destacados)
- Ordenados por data de validade (mais próximo primeiro)

> Útil para controle de alimentos perecíveis e gestão de perdas.

---

## 17. Ponto Eletrônico

Registro de entrada e saída dos funcionários.

### Registrar ponto (diário)
1. Na data correta, clique no botão do funcionário
2. **Primeiro clique** → registra **entrada**
3. **Segundo clique** → registra **saída** e calcula **horas trabalhadas**

### Conferir por data
Use o filtro de data para ver pontos de qualquer dia.

### Relatório mensal
Acesse **Ponto > Mensal** para ver:
- Dias trabalhados por funcionário
- Total de horas no mês
- Média de horas/dia

---

## 18. Produção

Registro da produção diária de salgados.

### Registrar
1. Informe o **produto** (com autocomplete dos produtos cadastrados)
2. **Quantidade** produzida
3. **Observação** (opcional)
4. Clique em **Registrar**

### Visualizar
Tabela com todos os registros do dia selecionado.

> **Relacionado:** Use o relatório **Produção vs Vendas** para comparar.

---

## 19. Metas de Venda

Definição e acompanhamento de metas por funcionário.

### Definir meta
Na página **Funcionários**, use o formulário "Meta do Mês":
1. Selecione funcionário, mês, ano
2. Informe o **valor da meta**
3. Clique em **Salvar**

### Acompanhar
Na página **Metas**:
- **Percentual** de cada funcionário
- **Status**: "Atingiu" (verde) ou "Faltam X%" (amarelo)
- Dashboard mostra resumo das metas na página inicial

> O valor realizado é atualizado automaticamente conforme as vendas são finalizadas.

---

## 20. Cardápio Digital

Página pública para clientes visualizarem o cardápio.

Acesse: `http://localhost:5000/cardapio`

- Mostra produtos por **categoria**
- **Preços** em destaque
- Informações da empresa (endereço, telefone)
- Design responsivo para celular
- Pode ser compartilhado com clientes via WhatsApp

---

## 21. Configurações

### Dados da empresa
- Nome, endereço, telefone, CNPJ

### Parâmetros
- **Comissão padrão** (%): valor sugerido ao cadastrar funcionário
- **Taxa de entrega padrão**: valor sugerido para novos bairros

---

## 22. Backup

Botão em **Configurações** → **Backup**

- Gera uma cópia do banco de dados em `salgateria_web/backups/`
- Nome do arquivo: `backup_YYYYMMDD_HHMMSS.db`
- Para restaurar, substitua o arquivo `salgateria.db` pelo backup

> **Recomendação:** Faça backup diariamente!

---

## 23. Atalhos e Dicas

### Interface
- **Busca rápida**: campo de busca no topo filtra qualquer tabela
- **Dark mode**: clique no ícone ☀️/🌙 para alternar tema (persistido no navegador)
- **PWA**: no celular, adicione à tela inicial pelo navegador

### Vendas (PDV)
- Clique no produto → adiciona 1 unidade
- Use **+** e **-** para ajustar quantidade no carrinho
- Use as **abas de categoria** para filtrar produtos

### Relatórios
- Use **CSV** para analisar dados no Excel
- **Produção vs Vendas** ajuda a planejar a produção

### Boas práticas
1. **Abra o caixa** todo dia ao iniciar
2. **Feche o caixa** ao final do expediente
3. **Registre a produção** diariamente
4. **Faça backup** ao menos 1 vez por semana
5. **Meta de vendas** motiva a equipe

---

## Suporte

Em caso de dúvidas, consulte o arquivo `README.md` ou entre em contato com o desenvolvedor.
