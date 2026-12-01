# Fase 3 — Guidelines de arquitetura MVC

Define a arquitetura-alvo da refatoração. Todo arquivo criado ou movido na Fase 3 obedece a estas regras. As transformações estão em `refactoring-playbook.md`.

## Regras gerais

- **Agnóstico de tecnologia:** as regras descrevem papéis, não sintaxe. Traduza cada uma para a linguagem, o framework e as convenções do bloco `## Stack` da Fase 1 (nomes de arquivo, marcadores de pacote, mecanismo de rotas, async).
- **Um papel por arquivo:** cada arquivo pertence a uma única camada e a um único domínio.
- **Dependência só para baixo:** uma camada importa apenas as camadas abaixo dela (ver "Regra de dependência"). Nunca o contrário.
- **Contrato preservado:** a API externa continua igual (ver "Contrato público"). Refatorar muda a estrutura, não o comportamento observável.
- **Nomes do domínio:** mantenha os substantivos de negócio no idioma do código (`produto`, `pedido`, `course`). Não traduza entidades.
- **Sem dependência nova sem necessidade:** prefira a biblioteca padrão da linguagem e o que já está no manifesto. Dependência nova entra no manifesto e é instalada antes da validação.

## Estrutura-alvo

Raiz de fontes: a que o projeto já usa (`src/` se existir; senão a raiz). Não mova a raiz de fontes: o comando de start do projeto deve continuar funcionando.

```
<raiz-de-fontes>/
├── config/
│   └── settings            # leitura de ambiente, defaults, constantes de runtime
├── database/
│   ├── connection          # criação da conexão/sessão/pool e ciclo de vida
│   └── schema | seed       # criação de tabelas e dados iniciais (se o projeto já faz isso)
├── models/
│   └── <entidade>_model    # entidade + acesso a dados + regras da entidade
├── services/               # opcional
│   └── <fluxo>_service     # operação que envolve várias entidades ou integração externa
├── controllers/
│   └── <entidade>_controller
├── views/
│   ├── <entidade>_routes   # URL + método → função do controller
│   └── <entidade>_view     # serialização da saída (opcional; pode ficar no model como to_dict)
├── middlewares/
│   ├── error_handler       # tradução de erro → resposta HTTP, único ponto
│   └── auth                # autenticação/autorização (se houver rota protegida)
└── app                     # entry point = composition root
```

- Nomeie arquivos pela convenção da stack (`produto_model.py`, `produtoModel.js` ou `produto.model.ts`). Siga a convenção que o projeto já usa, se houver.
- Crie os marcadores de pacote que a linguagem exige (ex.: arquivo de inicialização de pacote).
- Um arquivo por entidade em `models/`, `controllers/` e `views/`. Domínio com 1 ou 2 rotas pode compartilhar o arquivo do domínio pai.
- Projeto já em camadas: reaproveite os diretórios existentes que cumprem o papel (`routes/` = views, `utils/` → distribua conforme o papel de cada função). Renomeie diretório só se o nome contradiz o papel.

## Camadas

### Config

| | |
|---|---|
| Responsabilidade | Ler variáveis de ambiente, aplicar defaults e expor um objeto de configuração imutável |
| Contém | porta, host, URL/caminho do banco, flags de debug, origens de CORS, segredos lidos do ambiente |
| Não contém | lógica de negócio, criação de conexão, literal de segredo |
| Usada por | composition root (que repassa valores às demais camadas) |

- Default seguro para valor não secreto: o mesmo literal que o código antigo usava (mantém o comportamento).
- Segredo sem variável definida: gere um valor aleatório em runtime e registre um aviso no log; integração externa sem chave fica desabilitada ou em modo simulado. A aplicação sempre sobe sem `.env`.
- Debug desligado por padrão.
- Crie `.env.example` com todas as variáveis lidas, sem valores reais.

### Model

| | |
|---|---|
| Responsabilidade | Representar a entidade, persistir e recuperar dados, garantir as regras e invariantes da entidade |
| Contém | queries (sempre parametrizadas), mapeamento linha → objeto, cálculos e validações de domínio, constantes de domínio (status, limites, taxas), erros de domínio |
| Não contém | objeto de request/response, status HTTP, leitura de ambiente, criação da conexão |
| Depende de | conexão injetada (`database/`) |

- Recebe a conexão/sessão por parâmetro ou construtor. Nunca abre conexão própria.
- Sinaliza falha lançando erro de domínio tipado (`NotFoundError`, `ValidationError`, `ConflictError`, `UnauthorizedError`), nunca retornando código HTTP.
- Expõe a serialização segura da entidade (`to_dict`/`toJSON` ou função em `views/`): nenhum campo sensível (senha, hash, token, cartão) sai do model.

### Service (opcional, parte da camada de modelo)

| | |
|---|---|
| Responsabilidade | Orquestrar operação de negócio que envolve mais de uma entidade ou um sistema externo |
| Contém | fluxo transacional multi-entidade (pedido + itens + estoque), integração com pagamento, e-mail, notificação |
| Não contém | objeto de request/response, status HTTP, SQL (usa os models) |
| Depende de | models e clientes externos injetados |

Crie um service só quando a regra não cabe numa única entidade. Regra de uma entidade fica no model.

### Controller

| | |
|---|---|
| Responsabilidade | Controlar o fluxo de uma requisição: extrair e validar entrada, chamar model/service, escolher status e montar a resposta |
| Contém | leitura de parâmetros, body e headers; validação de presença, tipo, formato e intervalo; chamada ao model/service; status HTTP de sucesso |
| Não contém | SQL ou chamada de driver/ORM, cálculo de negócio, `try/catch` genérico que formata erro (é do error handler), estado global |
| Depende de | models/services injetados, views (serialização) |

Um controller faz, nesta ordem: **ler → validar → delegar → responder**. Se um método do controller tem mais de ~20 linhas, há regra de negócio que pertence ao model.

### View / Routes

| | |
|---|---|
| Responsabilidade | Expor a aplicação: mapear URL + método HTTP para o controller e formatar a saída |
| Contém | registro de rotas (router, blueprint, decorators), aplicação de middlewares por rota (auth), serializadores/presenters |
| Não contém | lógica, acesso a dados, validação |
| Depende de | controllers |

Em API, a "View" é a representação devolvida (JSON) e o ponto de entrada HTTP. Em aplicação com HTML, os templates também ficam em `views/`.

### Middleware

| | |
|---|---|
| Responsabilidade | Tratar preocupações transversais a todas as rotas |
| Contém | error handler global, autenticação/autorização, CORS configurado, logging de requisição |
| Não contém | regra de negócio de uma entidade |

O error handler é o **único** lugar que converte erro em resposta HTTP:

| Erro | Status |
|---|---|
| `ValidationError` | 400 |
| `UnauthorizedError` | 401 / 403 |
| `NotFoundError` | 404 |
| `ConflictError` | 409 |
| qualquer outro | 500, mensagem genérica, detalhe só no log |

O corpo de erro usa o formato que o projeto já usa na maioria das rotas (mesma chave, ex.: `{"erro": "..."}` ou `{"error": "..."}`).

### Entry point (composition root)

| | |
|---|---|
| Responsabilidade | Montar a aplicação: carregar config, criar a conexão, instanciar models → services → controllers, registrar rotas e middlewares, iniciar o servidor |
| Contém | só wiring; nenhuma rota inline, nenhuma query, nenhuma regra |

É o único lugar que conhece as implementações concretas. É também o único que lê a config inteira.

```
// app — composition root
settings    = load_settings()
db          = create_connection(settings.database_url)
init_schema(db)                                   // se o projeto criava o schema no boot

produtos    = ProdutoModel(db)
pedidos     = PedidoModel(db)
checkout    = CheckoutService(db, produtos, pedidos)

produtoCtrl = ProdutoController(produtos)
pedidoCtrl  = PedidoController(checkout, pedidos)

app = create_http_app(cors_origins = settings.cors_origins)
register_produto_routes(app, produtoCtrl)
register_pedido_routes(app, pedidoCtrl)
app.use(error_handler)

if is_main_module:
    app.listen(settings.host, settings.port, debug = settings.debug)
```

## Regra de dependência

```
views/routes ──▶ controllers ──▶ services ──▶ models ──▶ database
      │                │                         │
      └────────────────┴──── middlewares         └──── config (valores injetados pelo app)
app (composition root) conhece todas e só ele as instancia
```

| Camada | Pode importar | Não pode importar |
|---|---|---|
| views/routes | controllers, middlewares | models, database |
| controllers | services, models (tipos e erros), views (serializadores) | database, config, framework de banco |
| services | models, clientes externos | controllers, views, objeto HTTP |
| models | database (tipo da conexão), erros de domínio | controllers, views, services, config |
| middlewares | erros de domínio, config injetada | models (exceto auth que consulta usuário) |
| config | nada do projeto | — |

Import circular ou import dentro de função para contornar ordem de carga indica violação desta tabela.

## Onde fica cada tipo de código

| Código encontrado | Destino |
|---|---|
| `CREATE TABLE`, model do ORM | `database/schema` ou `models/` (onde o ORM exige) |
| Seed, dados iniciais | `database/seed` (chamado pelo app, se já era chamado no boot) |
| Query, chamada de driver/ORM | `models/` |
| Cálculo (total, desconto, frete, multa, receita) | `models/` (uma entidade) ou `services/` (várias) |
| Mudança de estado com regra (status, estoque) | `models/` |
| Envio de e-mail, pagamento, notificação | `services/` |
| Leitura do request, validação de entrada | `controllers/` |
| Escolha do status HTTP de sucesso | `controllers/` |
| Conversão erro → status | `middlewares/error_handler` |
| Checagem de token/papel | `middlewares/auth` |
| URL + método | `views/` |
| Remoção de campo sensível, formatação de saída | `models/` (`to_dict`) ou `views/` |
| Porta, URL, flags, segredos | `config/` |
| Helper genérico sem domínio (datas, strings) | `utils/` (permitido; sem estado e sem I/O) |

## Contrato público

Preserve, para cada endpoint existente:

- caminho, método HTTP e parâmetros aceitos (inclusive nomes de campos do body, mesmo que mal nomeados);
- status HTTP de sucesso;
- chaves, tipos e aninhamento do corpo de sucesso;
- comando de start (`npm start`, `python app.py`, ...), porta e host padrão;
- schema e dados do banco existentes (nada de renomear tabela ou coluna).

Mudanças de contrato permitidas — e só estas. Liste cada uma no resumo da Fase 3:

| Mudança | Motivo |
|---|---|
| Remover campo sensível da resposta (senha, hash, cartão, token) | SEC-04 |
| Exigir autenticação em rota administrativa/destrutiva | SEC-05 |
| Erro de entrada passar de 500 para 4xx; falha deixar de responder 200 | ROB-01 / ROB-02 |
| Corpo de erro 500 sem stack trace, SQL ou mensagem interna | SEC-04 |
| Rejeitar entrada inválida que antes era aceita (tipo, negativo, enum) | ROB-02 |

## Adaptação ao ponto de partida

Use a classificação de arquitetura da Fase 1:

| Classificação | Estratégia |
|---|---|
| Monolítica (God Class) | Criar a estrutura inteira; extrair camada por camada do arquivo central até ele virar só o composition root ou ser removido |
| Monolítica | Criar a estrutura; redistribuir cada função pelo papel (tabela "Onde fica cada tipo de código") |
| Parcialmente em camadas | Manter os diretórios que cumprem o papel; criar os que faltam (em geral `config/`, `controllers/`, `middlewares/`); mover para fora das rotas a lógica e o acesso a dados |
| Em camadas | Não reestruturar; aplicar apenas as transformações dos achados |

## Checklist de conformidade

Lido na validação da Fase 3. Cada item é verificável no código:

- [ ] Existem `config/`, `models/`, `controllers/`, `views/` (ou `routes/`), `middlewares/` e um entry point único.
- [ ] Nenhum literal de segredo, porta, host ou caminho de banco fora de `config/`.
- [ ] Nenhuma query ou chamada de driver/ORM fora de `models/` e `database/`.
- [ ] Nenhum controller acessa objeto de conexão ou contém cálculo de negócio.
- [ ] Nenhum arquivo de rotas contém lógica além do registro de rotas.
- [ ] Um único error handler global; nenhum `try/catch` em controller apenas para formatar erro.
- [ ] O entry point só faz wiring e inicia o servidor.
- [ ] Nenhuma variável global mutável compartilhada entre requisições.
- [ ] Nenhuma importação que viole a "Regra de dependência".
- [ ] Todos os endpoints do baseline respondem com o mesmo contrato, salvo as mudanças permitidas listadas.
