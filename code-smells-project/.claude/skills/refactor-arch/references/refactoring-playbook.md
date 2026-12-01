# Fase 3 — Playbook de refatoração

Transformações concretas para levar o projeto à arquitetura de `architecture-guidelines.md` sem quebrar a aplicação. Cada padrão corresponde a um ID de `anti-patterns.md`.

## Regras gerais

- **Agnóstico de tecnologia:** os exemplos estão em pseudocódigo. Traduza para a linguagem, o framework e as idiomáticas do bloco `## Stack` (decorators ou router, sync ou async, driver ou ORM).
- **Comportamento primeiro:** toda transformação preserva o "Contrato público" das guidelines. A única exceção são as mudanças permitidas listadas lá.
- **Passos pequenos e verificáveis:** aplique um passo, valide (boot + smoke), siga. Nunca acumule várias transformações sem validar.
- **Não invente:** não adicione endpoint, campo, tabela ou funcionalidade. Não remova endpoint.
- **Leia antes de mover:** leia o arquivo inteiro antes de extrair qualquer parte dele. Ao mover uma função, atualize todos os pontos que a chamam (busque o nome em todo o projeto).

## Notação dos exemplos

| Pseudocódigo | Significado |
|---|---|
| `route GET "/x/:id" -> ctrl.show` | registro de rota no mecanismo do framework |
| `req.params`, `req.query`, `req.body` | entrada do request, qualquer que seja a API do framework |
| `respond(status, body)` | resposta HTTP |
| `db.query(sql, [params])` / `db.execute(...)` | chamada ao driver/ORM com placeholders |
| `env("NOME", default)` | leitura de variável de ambiente |
| `raise NotFoundError(...)` | lançar erro tipado (exceção, `throw`, `Err`, conforme a linguagem) |
| `await` | operação assíncrona; em stack síncrona, ignore |

## Execução da aplicação

Regras para todo agente que sobe a aplicação. `<WORK>` é o diretório de trabalho fora do projeto, informado pelo orquestrador.

- **Ambiente:** reutilize o ambiente isolado que já existe (`venv/`, `.venv/`, `node_modules/`). Sem ele: Python → crie `.venv/` na raiz do projeto e instale o manifesto; Node → `npm ci` com lockfile, senão `npm install`; outras stacks → o equivalente local. Nunca instale globalmente.
- **Porta:** antes de subir, confirme que a porta está livre. Ocupada por processo que você não iniciou: não o encerre; reporte.
- **Subir:** em background, com log e PID: `<comando> > <WORK>/app.log 2>&1 &` e guarde o PID. Aguarde até 30 s, tentando uma requisição a cada segundo. Sem resposta: leia `<WORK>/app.log` e trate como erro de boot.
- **Parar:** encerre o processo **e seus filhos** (modo debug com reloader cria processo filho) e confirme que a porta liberou.
- **Dados:** antes de subir, restaure os arquivos de dados a partir de `<WORK>/data-backup/`. Assim toda execução parte do mesmo estado.
- **Requisições:** use `curl` (ou equivalente disponível), sempre com timeout.

### Smoke test

`<WORK>/smoke.sh` é criado no R0 e reutilizado por todos os agentes. Contrato:

- Recebe a URL base como `$1` (ex.: `http://127.0.0.1:5000`). Lê `ADMIN_TOKEN` do ambiente, se existir, e o envia no header de autorização definido no SEC-05.
- Executa as chamadas de todos os endpoints, em ordem fixa, e imprime uma linha por chamada:
  `<ID> <MÉTODO> <caminho> <status> keys=<chaves>`
  - `<chaves>`: chaves de primeiro nível do objeto JSON, ordenadas e separadas por vírgula; lista → chaves do primeiro elemento prefixadas por `[]`; lista vazia → `[]`; corpo não JSON → `text`.
  - Só status e chaves, nunca valores (datas e ids variam).
- Ids gerados em uma chamada e usados em outra são extraídos da resposta pelo próprio script.
- Não depende de ferramenta ausente no ambiente (para extrair chaves, use o runtime da própria stack se não houver `jq`).

Comparação: `diff <WORK>/baseline.txt <(<WORK>/smoke.sh <URL>)`. Saída vazia = contrato preservado.

## Protocolo de refatoração segura

Siga em ordem. É o que garante que a aplicação continua funcionando.

### R0 — Baseline

1. Identifique o comando de start (manifesto, `scripts`, `if __name__`, `README`), o diretório de onde ele roda e a porta.
2. Copie todo arquivo de dados que a aplicação altera (`*.db`, `*.sqlite`, JSON de dados) para `<WORK>/data-backup/`, mantendo o caminho relativo. Banco em memória: nada a copiar.
3. Prepare o ambiente e suba a aplicação (ver "Execução da aplicação"). Ela não sobe antes da refatoração: registre o erro e pare — não há baseline para comparar.
4. Liste todos os endpoints a partir das rotas registradas no código, inclusive rotas definidas inline no entry point.
5. Escreva `<WORK>/smoke.sh` com uma chamada representativa de cada endpoint (body válido, usando dados do seed quando houver).
   - Rota destrutiva (reset, delete em massa, SQL arbitrário): por último. Se apagar dados de que outras chamadas dependem, não a chame: registre o contrato pelo código e marque `não chamada`.
   - Dependências entre chamadas (criar antes de buscar): na ordem certa, usando os ids retornados.
6. Rode o script duas vezes, restaurando os dados entre as execuções. As saídas precisam ser idênticas (script determinístico); salve-a em `<WORK>/baseline.txt`.
7. Pare a aplicação e restaure os dados.

### R1 — Aplicar por etapas

Aplique as etapas da tabela "Ordem de aplicação". Após cada etapa:

1. Restaure os dados e suba a aplicação. Erro de boot → corrija antes de seguir.
2. Rode o smoke test e compare com `<WORK>/baseline.txt`.
3. Divergência fora das "mudanças permitidas" → corrija ou desfaça a etapa (o código antigo ainda existe; ver R2).
4. Pare a aplicação e restaure os dados.

Nunca edite `<WORK>/baseline.txt`. `<WORK>/smoke.sh` só pode mudar para enviar o header de autorização (SEC-05); as chamadas e a saída esperada continuam as mesmas.

### R2 — Estrangulamento (strangler)

- Crie os arquivos novos ao lado dos antigos. Redirecione o entry point para os novos. Só remova os antigos depois que a validação da etapa passar e nenhum import apontar para eles (busque o nome do módulo em todo o projeto).
- Entry point mudou de lugar: atualize o comando de start no manifesto ou mantenha o arquivo antigo como uma linha que delega para o novo.

### R3 — Validação final

1. Reinstale dependências se o manifesto mudou.
2. Restaure os dados e suba a aplicação a partir do comando de start original. O log de boot não tem erro nem stack trace.
3. Rode o smoke test completo e compare com `<WORK>/baseline.txt`. Cada diferença precisa corresponder a uma mudança permitida registrada.
4. Para cada mudança permitida aplicada, faça a chamada que a comprova (ex.: rota admin sem token → 401; com token → status original).
5. Rode o "Checklist de conformidade" das guidelines.
6. Pare a aplicação e restaure os dados.

## Ordem de aplicação

Estrutura primeiro, correções locais depois: assim cada correção já cai na camada certa.

| Etapa | O que faz | Padrões |
|---|---|---|
| E1 | Criar `config/` e trocar literais por leituras de config | ARC-06, SEC-02, SEC-06 |
| E2 | Criar `database/` com a conexão e seu ciclo de vida; schema e seed | ARC-04 (conexão), ARC-05 |
| E3 | Extrair `models/` por entidade, com queries parametrizadas | ARC-03, SEC-01, QUA-01 |
| E4 | Mover regras para models/services | ARC-02, DAT-02, DAT-03 |
| E5 | Criar `controllers/` (ler → validar → delegar → responder) | ROB-02 |
| E6 | Criar `views/` com as rotas e a serialização segura | SEC-04 |
| E7 | Criar `middlewares/` (error handler, auth) | ROB-01, SEC-05 |
| E8 | Reduzir o entry point a composition root; remover arquivos antigos | ARC-01, ARC-04, ARC-05 |
| E9 | Correções locais restantes | SEC-03, DAT-01, DEP-01, QUA-02, QUA-03, QUA-04 |

Projeto já "Em camadas" (Fase 1): pule E1–E8 exceto os padrões dos achados.

---

## A. Segurança

### SEC-01 — SQL Injection → query parametrizada

1. Troque toda concatenação/interpolação de valor no SQL por placeholder do driver (`?`, `%s`, `$1`, `:nome`) com os valores em argumento separado.
2. Nome de coluna ou direção de ordenação vindos da entrada não aceitam placeholder: valide contra uma lista permitida.
3. Filtro dinâmico: monte só os trechos fixos de SQL; os valores vão na lista de parâmetros.

Antes:
```
function find_by_id(id):
    return db.query("SELECT * FROM produtos WHERE id = " + id)

function search(term, order):
    return db.query("SELECT * FROM produtos WHERE nome LIKE '%" + term + "%' ORDER BY " + order)
```
Depois:
```
SORTABLE = ["nome", "preco", "criado_em"]

function find_by_id(id):
    return db.query("SELECT * FROM produtos WHERE id = ?", [id])

function search(term, order):
    if order not in SORTABLE: order = "nome"
    return db.query("SELECT * FROM produtos WHERE nome LIKE ? ORDER BY " + order, ["%" + term + "%"])
```
Não quebre: `LIKE` mantém os `%` no valor, não no SQL. Mantenha o mesmo tipo de retorno (linha, lista, id inserido).

### SEC-02 — Hardcoded Credentials → segredo lido do ambiente

1. Mova o literal para `config/` como leitura de variável de ambiente, sem fallback literal.
2. Ausente: gere valor aleatório (chave de sessão) ou desabilite a integração (chave de provedor), com aviso no log.
3. Adicione a variável ao `.env.example` com valor vazio.

Antes:
```
app.secret_key = "minha-chave-super-secreta-123"
PAYMENT_KEY    = "pk_live_1234567890abcdef"
```
Depois:
```
// config/settings
secret_key  = env("SECRET_KEY") or random_hex(32)       // aviso: "SECRET_KEY ausente; sessões não sobrevivem a restart"
payment_key = env("PAYMENT_GATEWAY_KEY")                 // vazio → gateway em modo simulado
```
Não quebre: o fluxo que usa a chave continua funcionando sem a variável (modo simulado mantém o mesmo resultado que o código antigo produzia).

### SEC-03 — Insecure Password Storage → hash forte com migração gradual

1. Use KDF com salt da biblioteca padrão (PBKDF2, scrypt) ou dependência já disponível (bcrypt, argon2). Encapsule em duas funções: `hash_password` e `verify_password`.
2. Grave sempre o hash no cadastro e na troca de senha.
3. Senhas antigas (texto puro ou hash fraco) continuam válidas: no login, se o valor gravado não tem o formato do hash novo, compare pelo método antigo e, se bater, regrave com o hash novo.

Antes:
```
function create_user(name, email, password):
    db.execute("INSERT INTO usuarios (nome, email, senha) VALUES (?, ?, ?)", [name, email, password])

function login(email, password):
    user = db.query("SELECT * FROM usuarios WHERE email = ? AND senha = ?", [email, password])
```
Depois:
```
function create_user(name, email, password):
    db.execute("INSERT INTO usuarios (nome, email, senha) VALUES (?, ?, ?)", [name, email, hash_password(password)])

function login(email, password):
    user = db.query("SELECT * FROM usuarios WHERE email = ?", [email])
    if not user: raise UnauthorizedError("credenciais inválidas")
    if is_modern_hash(user.senha):
        ok = verify_password(password, user.senha)
    else:
        ok = legacy_matches(password, user.senha)          // igualdade ou hash fraco antigo
        if ok: update_password_hash(user.id, hash_password(password))
    if not ok: raise UnauthorizedError("credenciais inválidas")
    return user
```
Não quebre: usuários do seed continuam logando com as mesmas senhas. Seed passa a gravar hash.

### SEC-04 — Sensitive Data Exposure → serialização por lista permitida e erro genérico

1. Serialize a entidade por lista explícita de campos públicos (`to_dict`/view), nunca a linha inteira.
2. Log: mascare cartão, token e senha (`****1234`) ou não os registre.
3. Erro interno: o error handler responde mensagem genérica; o detalhe vai só para o log.

Antes:
```
function show(id):
    row = db.query("SELECT * FROM usuarios WHERE id = ?", [id])
    return respond(200, row)                                // inclui senha
...
log("Processando cartão " + card + " na chave " + key)
...
catch e: return respond(500, {"erro": str(e)})
```
Depois:
```
// models/usuario_model
PUBLIC_FIELDS = ["id", "nome", "email", "tipo", "criado_em"]
function to_dict(row): return pick(row, PUBLIC_FIELDS)

// controller
return respond(200, to_dict(usuario))

log.info("Processando cartão final " + last4(card))

// middlewares/error_handler (ver ROB-01)
```
Não quebre: mantenha todas as chaves públicas que a resposta já tinha, na mesma forma. Remova só as sensíveis (mudança permitida).

### SEC-05 — Missing Access Control → middleware de autorização

1. Crie `middlewares/auth` que exige credencial: token de admin vindo de `config/` (header `Authorization: Bearer <token>` ou `X-Admin-Token`) ou o mecanismo de sessão/token que o projeto já tem.
2. Aplique-o na definição da rota em `views/`, nunca dentro do controller.
3. Rota que executa SQL ou comando recebido: além de auth, desabilite por flag de config (padrão desligado → 403) ou restrinja a somente leitura.
4. Token de admin ausente no ambiente: gere aleatório e registre no log de boot, para que a rota continue testável.

Antes:
```
route POST "/admin/reset-db" -> admin.reset
route POST "/admin/query"    -> admin.run_sql
```
Depois:
```
// middlewares/auth
function require_admin(settings):
    return function(req, next):
        if req.headers["Authorization"] != "Bearer " + settings.admin_token:
            raise UnauthorizedError("acesso negado")
        return next(req)

// views/admin_routes
route POST "/admin/reset-db" [require_admin(settings)] -> admin.reset
route POST "/admin/query"    [require_admin(settings), require_flag(settings.allow_raw_query)] -> admin.run_sql
```
Não quebre: com o token correto, a rota responde o mesmo status e corpo de antes. Sem token → 401 (mudança permitida, comprovada na validação).

### SEC-06 — Insecure Runtime Configuration → configuração segura por ambiente

1. Debug, host de bind e origens de CORS vêm de `config/`. Debug padrão desligado. Host padrão: o que o projeto já usava.
2. CORS: origens vêm de uma variável de lista. Sem a variável, mantenha o comportamento atual (para não quebrar clientes) e registre aviso no boot.
3. `eval`/desserialização insegura: troque por parser estrito (JSON, conversão numérica) ou tabela de operações permitidas.

Antes:
```
app.enable_cors(origins = "*")
app.run(host = "0.0.0.0", port = 5000, debug = true)
value = eval(req.body.expression)
```
Depois:
```
// config/settings
debug        = env("APP_DEBUG", "false") == "true"
host         = env("APP_HOST", "0.0.0.0")
cors_origins = split(env("CORS_ORIGINS", "*"), ",")       // aviso se "*"

// app
app.enable_cors(origins = settings.cors_origins)
app.run(host = settings.host, port = settings.port, debug = settings.debug)

// controller
value = parse_number(req.body.expression)                  // ValidationError se inválido
```
Não quebre: porta e host padrão iguais aos antigos; o cliente de teste continua alcançando a API.

---

## B. Arquitetura (MVC / SOLID)

### ARC-01 — God Class / God Module → separar por camada e domínio

É a migração estrutural inteira (etapas E1–E8). Procedimento para o arquivo central:

1. Liste as responsabilidades do arquivo (o achado já traz uma linha por papel) e o domínio de cada função.
2. Extraia, nesta ordem: config → conexão/schema → queries de cada entidade (models) → regras (models/services) → handlers (controllers) → registro de rotas (views).
3. A cada extração, o arquivo central importa do novo módulo e delega. Valide.
4. Quando o arquivo central só delega, transforme-o no composition root ou remova-o (R2).

Antes:
```
class AppManager:
    constructor(): this.db = open_database(":memory:")
    initDb():      db.execute("CREATE TABLE users ..."); db.execute("INSERT INTO courses ...")
    setupRoutes(app):
        app.post("/api/checkout", function(req, res):
            course = db.query("SELECT * FROM courses WHERE id = ?", [req.body.c_id])
            status = req.body.card.starts_with("4") ? "PAID" : "DENIED"
            db.execute("INSERT INTO enrollments ...")
            res.json({msg: "Sucesso"}))
        app.get("/api/admin/financial-report", ...)
```
Depois:
```
database/connection     create_connection(settings.database_url)
database/schema         init_schema(db), seed(db)
models/course_model     CourseModel(db).find_active(id)
models/enrollment_model EnrollmentModel(db).create(user_id, course_id)
services/checkout       CheckoutService(db, courses, users, enrollments, payments, gateway).checkout(input)
controllers/checkout    CheckoutController(checkout).create(req) -> respond(200, {msg: "Sucesso", enrollment_id})
views/checkout_routes   route POST "/api/checkout" -> checkoutCtrl.create
app                     composition root (ver guidelines)
```
Não quebre: mesmos caminhos, mesmos nomes de campos de entrada (`usr`, `eml`, `c_id`, ...) e mesmas chaves de saída. A ordem de inicialização (schema e seed antes de aceitar requisições) é mantida.

### ARC-02 — Business Logic in Controller → mover a regra para o model/service

1. Recorte o trecho que decide (cálculo, mudança de estado, orquestração) em método do model (uma entidade) ou do service (várias).
2. O método recebe dados já validados e devolve o resultado ou lança erro de domínio. Nada de request/response.
3. O controller passa a: ler → validar → chamar o método → responder.

Antes:
```
function create_order(req):
    total = 0
    for item in req.body.itens:
        p = db.query("SELECT * FROM produtos WHERE id = ?", [item.produto_id])
        if p.estoque < item.quantidade: return respond(400, {"erro": "Estoque insuficiente"})
        total += p.preco * item.quantidade
    if total > 1000: total = total * 0.9
    ...
    send_email(user.email, "Pedido criado")
    return respond(201, {"pedido_id": id, "total": total})
```
Depois:
```
// models/pedido_model
DISCOUNT_THRESHOLD = 1000
DISCOUNT_RATE      = 0.10
function calculate_total(items_with_prices):
    total = sum(i.preco * i.quantidade for i in items_with_prices)
    return total > DISCOUNT_THRESHOLD ? total * (1 - DISCOUNT_RATE) : total

// services/pedido_service
function create_order(usuario_id, itens):
    produtos = produtoModel.find_many([i.produto_id for i in itens])
    produtoModel.ensure_stock(produtos, itens)              // raise ValidationError("Estoque insuficiente")
    total = pedidoModel.calculate_total(join(itens, produtos))
    pedido_id = pedidoModel.create_with_items(usuario_id, itens, total)   // transação (DAT-02)
    notifier.order_created(usuario_id, pedido_id)
    return {pedido_id, total}

// controllers/pedido_controller
function create(req):
    input = validate_order(req.body)                        // ROB-02
    result = pedidoService.create_order(input.usuario_id, input.itens)
    return respond(201, result)
```
Não quebre: o resultado numérico deve ser idêntico ao antigo (mesma ordem de operações e arredondamento). A mensagem de erro e o status (400) são os mesmos, agora emitidos pelo error handler.

### ARC-03 — Data Access Outside Model → repositório no model

1. Para cada query fora de `models/`, crie (ou reuse) um método no model da entidade da tabela principal da query.
2. O método recebe parâmetros simples e devolve dados do domínio (dict/objeto), não cursor nem linha crua do driver.
3. Substitua a query no chamador pela chamada ao método. Remova o import da conexão do chamador.

Antes:
```
// controller
function list_by_user(req):
    rows = get_db().query("SELECT * FROM pedidos WHERE usuario_id = ?", [req.params.id])
    return respond(200, rows)
```
Depois:
```
// models/pedido_model
class PedidoModel:
    constructor(db): this.db = db
    find_by_user(usuario_id):
        return map(to_dict, this.db.query("SELECT * FROM pedidos WHERE usuario_id = ?", [usuario_id]))

// controllers/pedido_controller
function list_by_user(req):
    return respond(200, pedidoModel.find_by_user(req.params.id))
```
Não quebre: com ORM, mantenha o mesmo carregamento de relacionamentos (eager/lazy) para que a resposta tenha os mesmos campos aninhados.

### ARC-04 — Global Mutable State → estado com dono e ciclo de vida

1. Classifique o global: conexão, cache, contador/acumulador ou configuração.
2. Conexão: crie em `database/connection` e injete; use uma conexão por requisição (aberta e fechada no ciclo da requisição) ou o pool/sessão do driver/ORM.
3. Cache ou contador necessário ao comportamento: encapsule numa classe, instanciada uma vez no composition root e injetada em quem usa. Se o valor pode ser calculado do banco, remova o estado e calcule.
4. Cache sem leitor (só escrito): remova.

Antes:
```
globalCache = {}
totalRevenue = 0

function checkout(...):
    totalRevenue += price
    globalCache["last_checkout_" + userId] = course.title
```
Depois:
```
// services/checkout — sem estado global
function checkout(...):
    payments.create(enrollment_id, price, status)           // receita vem do banco

// models/payment_model
function total_revenue(): return db.query("SELECT SUM(amount) FROM payments WHERE status = 'PAID'")

// se o cache for lido em algum lugar:
class CheckoutCache:  // instanciado no app, injetado
    set(key, value) / get(key)
```
Não quebre: se algum endpoint expõe o valor acumulado, a nova fonte (banco ou objeto injetado) deve devolver o mesmo número no mesmo cenário do baseline.

### ARC-05 — Tight Coupling → injeção de dependência pelo construtor

1. Toda dependência concreta (conexão, cliente de e-mail, gateway, outro model) vira parâmetro do construtor ou da função fábrica.
2. Só o composition root instancia implementações concretas.
3. Import dentro de função ou circular: mova o código para a camada correta segundo a "Regra de dependência"; o ciclo some.

Antes:
```
class NotificationService:
    constructor(): this.smtp = SmtpClient("smtp.gmail.com", 587, "user", "pass")

function create_task(req):
    from services import NotificationService           // import tardio
    NotificationService().notify(...)
```
Depois:
```
class NotificationService:
    constructor(smtp_client): this.smtp = smtp_client

class TaskController:
    constructor(tasks, notifier): ...
    create(req): ...; this.notifier.notify(...)

// app
smtp     = SmtpClient(settings.smtp_host, settings.smtp_port, settings.smtp_user, settings.smtp_password)
notifier = NotificationService(smtp)
taskCtrl = TaskController(TaskModel(db), notifier)
```
Não quebre: se o framework exige funções soltas como handlers (sem classe), use fábrica com closure: `make_task_routes(taskCtrl)` registra funções que fecham sobre o controller.

### ARC-06 — Scattered Configuration → módulo de config

1. Busque literais de porta, host, URL/caminho do banco, flags e timeouts em todos os fontes.
2. Centralize em `config/settings`, cada um com `env("NOME", <literal antigo>)`.
3. Substitua cada uso pelo valor recebido do composition root.

Antes:
```
db = open_database("loja.db")
app.run(port = 5000)
```
Depois:
```
// config/settings
database_url = env("DATABASE_URL", "loja.db")
port         = int(env("PORT", "5000"))

// app
db = create_connection(settings.database_url)
app.run(port = settings.port)
```
Não quebre: o default é exatamente o literal antigo, inclusive caminho relativo do banco (resolvido a partir do mesmo diretório que antes).

---

## C. Dados e performance

### DAT-01 — N+1 Query / In-Memory Filtering → consulta em lote ou agregada no banco

1. Query em laço: busque tudo de uma vez (`JOIN` ou `WHERE id IN (...)`) e agrupe em memória por chave.
2. Filtro, contagem ou soma no código sobre tabela inteira: troque por `WHERE`, `COUNT`, `SUM`, `GROUP BY`.
3. ORM: use o carregamento antecipado do ORM (eager load / prefetch).

Antes:
```
pedidos = db.query("SELECT * FROM pedidos")
for p in pedidos:
    p.itens = db.query("SELECT * FROM itens_pedido WHERE pedido_id = ?", [p.id])
```
Depois:
```
pedidos = db.query("SELECT * FROM pedidos")
itens   = db.query("SELECT * FROM itens_pedido WHERE pedido_id IN (" + placeholders(len(pedidos)) + ")",
                   [p.id for p in pedidos])
by_pedido = group_by(itens, "pedido_id")
for p in pedidos: p.itens = by_pedido.get(p.id, [])
```
Não quebre: preserve a ordem dos registros (mesmo `ORDER BY` ou ordem de inserção) e devolva lista vazia, não ausência da chave, quando não há filhos. Lista vazia de ids: não execute o `IN ()`.

### DAT-02 — Missing Transaction → unidade atômica

1. Agrupe as escritas relacionadas num único método de model/service, dentro de uma transação: `begin` → escritas → `commit`; qualquer erro → `rollback` e relança.
2. Checagem seguida de escrita (estoque): faça a escrita condicional e verifique as linhas afetadas, dentro da mesma transação.
3. Exclusão de pai: exclua ou trate os filhos na mesma transação.

Antes:
```
pedido_id = db.execute("INSERT INTO pedidos ...")
for item in itens:
    db.execute("INSERT INTO itens_pedido ...")
    db.execute("UPDATE produtos SET estoque = estoque - ? WHERE id = ?", [item.qtd, item.produto_id])
db.commit()
```
Depois:
```
function create_with_items(usuario_id, itens, total):
    with db.transaction():                                  // rollback automático em erro
        pedido_id = db.execute("INSERT INTO pedidos (usuario_id, total) VALUES (?, ?)", [usuario_id, total])
        for item in itens:
            db.execute("INSERT INTO itens_pedido (pedido_id, produto_id, quantidade) VALUES (?, ?, ?)",
                       [pedido_id, item.produto_id, item.qtd])
            affected = db.execute("UPDATE produtos SET estoque = estoque - ? WHERE id = ? AND estoque >= ?",
                                  [item.qtd, item.produto_id, item.qtd])
            if affected == 0: raise ValidationError("Estoque insuficiente")
    return pedido_id
```
Não quebre: com driver assíncrono baseado em callbacks, a transação precisa usar a mesma conexão do começo ao fim (serialize as chamadas). Mesma mensagem de erro que o código antigo usava para estoque insuficiente.

### DAT-03 — Callback Hell → fluxo linear com async/await

1. Envolva as funções do driver que usam callback numa versão que retorna promise/future (utilitário da linguagem ou wrapper de 3 linhas), em `database/`.
2. Reescreva o fluxo como sequência linear com `await`; erros sobem por exceção até o error handler.
3. Garanta uma única resposta por caminho: o controller responde uma vez, no fim.

Antes:
```
db.get(sqlA, [a], function(err, course):
    if err: return res.status(500).send("Erro DB")
    db.get(sqlB, [b], function(err, user):
        db.run(sqlC, [c], function(err):
            if err: return res.status(500).send("Erro Matrícula")
            db.run(sqlD, [d], function(err):
                res.json({msg: "Sucesso"}))))))
```
Depois:
```
// database/connection
function get(sql, params): return new Promise((ok, fail) -> db.get(sql, params, (e, row) -> e ? fail(e) : ok(row)))
function run(sql, params): return new Promise((ok, fail) -> db.run(sql, params, function(e) { e ? fail(e) : ok({lastID: this.lastID, changes: this.changes}) }))

// services/checkout
async function checkout(input):
    course = await courses.find_active(input.course_id)
    if not course: raise NotFoundError("Curso não encontrado")
    user   = await users.find_or_create(input.name, input.email, input.password)
    enr_id = await enrollments.create(user.id, course.id)
    await payments.create(enr_id, course.price, status)
    return {enrollment_id: enr_id}

// controllers/checkout
async function create(req):
    result = await checkout.checkout(validate_checkout(req.body))
    return respond(200, {msg: "Sucesso", enrollment_id: result.enrollment_id})
```
Não quebre: o framework precisa encaminhar erros de handlers assíncronos ao error handler (wrapper `async_handler` ou suporte nativo da versão). Erros que antes eram ignorados (callback sem checar `err`) passam a falhar a requisição: verifique no baseline que o caminho feliz continua igual.

---

## D. Robustez e validação

### ROB-01 — Poor Error Handling → erros tipados + handler global

1. Crie os erros de domínio (`ValidationError`, `NotFoundError`, `ConflictError`, `UnauthorizedError`) num módulo compartilhado (ex.: `models/errors`).
2. Crie `middlewares/error_handler` com a tabela erro → status das guidelines; registre-o no app.
3. Remova `try/catch` de controllers que só formatam resposta. Mantenha só os que fazem recuperação real (com rollback no model).
4. Captura que engole erro (`except: pass`, `catch {}`): relance ou registre e relance.

Antes:
```
function show(req):
    try:
        p = produtoModel.find(req.params.id)
        if not p: return respond(404, {"erro": "Produto não encontrado"})
        return respond(200, p)
    catch e:
        print(e)
        return respond(500, {"erro": str(e)})
```
Depois:
```
// models/produto_model
function get(id):
    p = find(id)
    if not p: raise NotFoundError("Produto não encontrado")
    return p

// controllers/produto_controller
function show(req): return respond(200, produtoModel.get(req.params.id))

// middlewares/error_handler
function error_handler(err, req):
    status = STATUS_BY_ERROR.get(type(err), 500)
    if status == 500:
        log.error("erro não tratado", err, stacktrace)
        return respond(500, {"erro": "Erro interno do servidor"})
    return respond(status, {"erro": err.message})
```
Não quebre: mesma chave de erro (`erro`, `error`, `message`) e mesmas mensagens para 4xx que o baseline registrou. Erro do framework (rota inexistente, método não permitido, JSON malformado) também passa pelo handler e mantém o status.

### ROB-02 — Missing Input Validation → validação na borda do controller

1. Para cada handler que lê entrada, declare as regras: obrigatório, tipo, formato (e-mail), intervalo (≥ 0), enum (status, papel).
2. Use a biblioteca de validação já instalada; sem ela, uma função `validate_<operação>(body)` no controller ou em `controllers/validators`.
3. Falha → `ValidationError` com mensagem → 400 pelo error handler.
4. Valores permitidos (status, papéis) vêm das constantes do model (QUA-02), não de literais repetidos.

Antes:
```
function create(req):
    produtoModel.create(req.body.nome, req.body.preco, req.body.estoque)
```
Depois:
```
function validate_produto(body):
    errors = []
    if not is_non_empty_string(body.nome):          errors.add("nome é obrigatório")
    if not is_number(body.preco) or body.preco < 0: errors.add("preco deve ser número >= 0")
    if not is_int(body.estoque) or body.estoque < 0: errors.add("estoque deve ser inteiro >= 0")
    if body.categoria and body.categoria not in Produto.CATEGORIAS: errors.add("categoria inválida")
    if errors: raise ValidationError("; ".join(errors))
    return pick(body, ["nome", "descricao", "preco", "estoque", "categoria"])

function create(req):
    data = validate_produto(req.body)
    return respond(201, {"id": produtoModel.create(data)})
```
Não quebre: aceite tudo o que o baseline aceitava com sucesso (mesmos campos opcionais, mesmos defaults). Valide só o que seria erro ou dado corrompido.

---

## E. Qualidade de código

### QUA-01 — Duplicated Code → extrair função

1. Agrupe as ocorrências listadas no achado. Confirme que fazem a mesma coisa (mesmos campos, mesma ordem).
2. Extraia uma função na camada do código duplicado (mapeamento linha → objeto vai para o model; validação para o controller/validators).
3. Substitua cada ocorrência pela chamada. Diferenças pequenas viram parâmetro.

Antes:
```
function find_all():  rows = ...; return [{"id": r.id, "nome": r.nome, "preco": r.preco, "estoque": r.estoque} for r in rows]
function find_by_id(id): r = ...; return {"id": r.id, "nome": r.nome, "preco": r.preco, "estoque": r.estoque}
```
Depois:
```
function to_dict(r): return {"id": r.id, "nome": r.nome, "preco": r.preco, "estoque": r.estoque}
function find_all():      return map(to_dict, db.query("SELECT * FROM produtos"))
function find_by_id(id):  r = db.query_one("SELECT * FROM produtos WHERE id = ?", [id]); return r and to_dict(r)
```
Não quebre: se uma ocorrência tinha um campo a mais ou a menos, a função extraída preserva essa diferença (parâmetro), senão a resposta muda.

### QUA-02 — Magic Numbers / Strings → constantes nomeadas no model

1. Literais de regra (taxas, limites, prazos, status, papéis) viram constantes ou enum no model do domínio.
2. Substitua todas as ocorrências, inclusive nas comparações em outros arquivos.

Antes:
```
if total > 1000: total = total * 0.9
if pedido.status == "pendente": ...
```
Depois:
```
// models/pedido_model
DISCOUNT_THRESHOLD = 1000
DISCOUNT_RATE      = 0.10
enum PedidoStatus: PENDENTE = "pendente", APROVADO = "aprovado", CANCELADO = "cancelado"

if total > DISCOUNT_THRESHOLD: total = total * (1 - DISCOUNT_RATE)
if pedido.status == PedidoStatus.PENDENTE: ...
```
Não quebre: o valor da constante é exatamente o literal antigo (mesma string gravada no banco, mesmo número).

### QUA-03 — Poor Naming → renomear símbolos internos

1. Renomeie variáveis, funções e parâmetros internos para nomes que revelam intenção, no idioma predominante do código.
2. Atualize todas as referências (busque o nome antigo em todo o projeto).
3. **Não renomeie** o que é contrato: caminhos de rota, chaves do body de entrada e de saída, nomes de tabela e coluna.

Antes:
```
let u = req.body.usr; let e = req.body.eml; let cc = req.body.card
function proc(d): ...
```
Depois:
```
name  = req.body.usr        // chave de entrada é contrato: mantida
email = req.body.eml
card  = req.body.card
function process_payment(enrollment): ...
```
Não quebre: nenhuma string de contrato muda; só identificadores internos.

### QUA-04 — Print Logging → logger com nível

1. Configure um logger da biblioteca padrão (ou já instalado) uma vez, no composition root, com nível vindo de `config/`.
2. Troque cada `print`/`console.log` pelo nível adequado: `info` (eventos), `warning` (situação anormal recuperável), `error` (falha, com stack).
3. Remova prints de depuração sem valor. Mascare dados sensíveis (SEC-04).

Antes:
```
print("Pedido criado: " + id)
print("ERRO: " + str(e))
```
Depois:
```
log = get_logger("pedidos")
log.info("pedido criado", {pedido_id: id})
log.error("falha ao criar pedido", err)
```
Não quebre: a mensagem de boot que indica a porta pode continuar (agora como `log.info`); scripts que dependem dela continuam vendo-a na saída.

---

## F. APIs deprecated

### DEP-01 — Deprecated API → equivalente moderno

1. Use a API moderna indicada no achado. Confirme a assinatura na versão instalada (código da dependência ou documentação da versão).
2. Verifique diferenças de comportamento antes de trocar: tipo de retorno, fuso horário, exceção lançada em vez de `None`, ordem de argumentos.
3. Troque todas as ocorrências do símbolo no projeto, não só a do achado.

Antes:
```
created_at = datetime.utcnow()                  // naive, deprecated
user       = User.query.get(id)                 // API legada do ORM
res.send(404)                                   // assinatura removida no framework
```
Depois:
```
created_at = datetime.now(timezone.utc)
user       = db.session.get(User, id)
res.sendStatus(404)
```
Não quebre: datas aware comparadas com datas naive já gravadas lançam erro em algumas linguagens. Normalize na leitura ou mantenha o formato gravado (ex.: serialize no mesmo formato de string do baseline).

---

## Índice

| ID | Padrão | Camada de destino | Etapa |
|---|---|---|---|
| SEC-01 | Query parametrizada | model | E3 |
| SEC-02 | Segredo lido do ambiente | config | E1 |
| SEC-03 | Hash forte com migração gradual | model | E9 |
| SEC-04 | Serialização por lista permitida e erro genérico | model / view / middleware | E6 |
| SEC-05 | Middleware de autorização | middleware / view | E7 |
| SEC-06 | Configuração segura por ambiente | config | E1 |
| ARC-01 | Separar por camada e domínio | todas | E1–E8 |
| ARC-02 | Mover a regra para o model/service | model / service | E4 |
| ARC-03 | Repositório no model | model | E3 |
| ARC-04 | Estado com dono e ciclo de vida | database / app | E2, E8 |
| ARC-05 | Injeção de dependência pelo construtor | app | E2, E8 |
| ARC-06 | Módulo de config | config | E1 |
| DAT-01 | Consulta em lote ou agregada | model | E9 |
| DAT-02 | Unidade atômica | model / service | E4 |
| DAT-03 | Fluxo linear com async/await | database / service | E4 |
| ROB-01 | Erros tipados + handler global | middleware | E7 |
| ROB-02 | Validação na borda do controller | controller | E5 |
| QUA-01 | Extrair função | camada do código | E3 |
| QUA-02 | Constantes nomeadas no model | model | E9 |
| QUA-03 | Renomear símbolos internos | camada do código | E9 |
| QUA-04 | Logger com nível | app / todas | E9 |
| DEP-01 | Equivalente moderno | camada do código | E9 |
