# Fase 2 — Catálogo de anti-patterns

Cada seção `## <grupo>` é o escopo de um agente. O agente lê "Regras gerais" e a sua seção. Nada mais.

## Regras gerais

### Escopo

- Analise somente os arquivos `fonte` do inventário da Fase 1. Manifestos e configs entram só quando a seção pede.
- Ignore os mesmos caminhos da Fase 1 (`.claude/`, `node_modules/`, `venv/`, `dist/`, etc.).
- Leia cada arquivo-fonte inteiro antes de reportar. Grep serve para achar candidatos, não para confirmar achados.
- Reporte só os IDs da sua seção. Se notar algo de outro grupo, ignore: outro agente cobre.

### Evidência

- Todo achado cita `arquivo:linha` ou `arquivo:inicio-fim` e o trecho literal, de até 2 linhas.
- Sem trecho que comprove, não reporte. Não reporte por suposição ("pode haver", "provavelmente").
- Um achado por par (ID, arquivo). Liste todas as linhas onde o padrão ocorre naquele arquivo.
- Não reporte o mesmo trecho com dois IDs. Fique com o de maior severidade, ou com o mais específico se a severidade for igual.

### Severidade

Escala baseada em problemas de MVC e SOLID:

| Nível | Critério | Exemplos |
|---|---|---|
| CRITICAL | Falha grave de arquitetura ou segurança que impede o funcionamento correto, expõe dados sensíveis ou viola completamente a separação de responsabilidades | Credenciais hardcoded, SQL Injection, God Class com banco de dados, lógica complexa e roteamento no mesmo arquivo |
| HIGH | Forte violação do padrão MVC ou de princípios SOLID que dificulta muito a manutenção e os testes | Lógica de negócio pesada dentro de controllers, forte acoplamento sem injeção de dependência, estado global mutável em toda a aplicação |
| MEDIUM | Problema de padronização, duplicação de código ou gargalo de performance moderado | Query N+1, uso inadequado de middlewares, validação ausente nas rotas |
| LOW | Melhoria de legibilidade | Nomes de variáveis ruins, magic numbers soltos pelo código |

- A severidade padrão de cada ID já aplica esta escala. Use-a; só a mude quando a linha `Ajuste` do ID permitir.
- Na dúvida entre dois níveis, escolha o menor e explique na descrição.

### Formato de retorno

Responda somente com a lista de achados, sem introdução, neste formato:

```
### [<SEVERIDADE>] <ID> — <Nome do anti-pattern>
File: <arquivo>:<linhas>
Evidence: `<trecho literal>`
Description: <o que acontece neste código, citando nomes reais>
Impact: <consequência concreta>
Recommendation: <transformação a aplicar, nomeando a camada MVC de destino (model, view, controller, middleware ou config); para DEP-*, a API moderna equivalente>
```

Se a seção não tiver nenhum achado, responda `Nenhum achado em <grupo>.`

---

## A. Segurança

### SEC-01 — SQL/NoSQL Injection · CRITICAL

Entrada externa concatenada ou interpolada no texto de uma query.

| Sinal | Python | JavaScript |
|---|---|---|
| Concatenação | `"... WHERE id = " + str(id)` | `"... WHERE id = " + id` |
| Interpolação | `f"SELECT ... {x}"`, `"..." % x`, `"...".format(x)` | `` `SELECT ... ${x}` `` |
| Query montada em partes | `query += " AND nome LIKE '%" + termo + "%'"` | `sql += ...` |
| Query vinda do cliente | `cursor.execute(request.json["sql"])` | `db.all(req.body.query)` |

Grep: `grep -nE "(execute|executemany|query|run|all|get|raw)\(.*(\+|%|\{|\.format\()"` e `grep -nE "(SELECT|INSERT|UPDATE|DELETE).*(\" *\+|' *\+|\\$\{|\{[a-z_]+\})"`

Não é achado: placeholders (`?`, `%s`, `:nome`, `$1`) com os valores em argumento separado; ORM sem SQL cru.

Ajuste: nenhum.

### SEC-02 — Segredo hardcoded · CRITICAL

Chave, senha, token ou credencial escrita como literal no código-fonte.

Sinais:
- Atribuição de literal a nome que contém `secret`, `key`, `token`, `password`, `pass`, `pwd`, `senha`, `api_key`, `credential`, `dsn`.
- Literais com formato de chave: `pk_live_`, `sk_live_`, `AKIA`, `ghp_`, `xox`, JWT (`eyJ`).
- URL de conexão com usuário e senha: `postgres://user:pass@`, `mongodb://user:pass@`.
- `os.getenv("X", "<segredo>")` ou `process.env.X || "<segredo>"`: o fallback é o segredo.

Grep: `grep -niE "(secret|api_?key|token|passw|pwd|senha|credential)[a-z_]*['\"]?\s*[:=]\s*['\"][^'\"]{4,}"`

Não é achado: leitura de variável de ambiente sem fallback secreto; valores de teste em arquivos de teste; seed com senha de exemplo (reporte como SEC-03 se for gravada sem hash).

Ajuste: nenhum.

### SEC-03 — Senha armazenada de forma recuperável · CRITICAL

Senha gravada em texto puro, com hash rápido ou com "criptografia" caseira.

Sinais:
- Insert/update de usuário grava o campo de senha recebido sem passar por hash.
- Hash rápido: `md5`, `sha1`, `sha256` sem salt (`hashlib.md5(...)`, `crypto.createHash('md5')`).
- Codificação no lugar de hash: `base64`, `Buffer.from(pwd).toString('base64')`, inverter string.
- Comparação de senha com `==` / `===` contra o valor do banco, ou `WHERE senha = '<entrada>'`.

Não é achado: `bcrypt`, `argon2`, `scrypt`, `pbkdf2` com salt, `werkzeug.security.generate_password_hash`.

Ajuste: nenhum.

### SEC-04 — Exposição de dados sensíveis · HIGH

Dados sensíveis saem do sistema por response, log ou mensagem de erro.

Sinais:
- Serialização do model devolve o campo de senha ou hash (`to_dict` com `password`, `SELECT *` de usuários no response).
- Log ou `print` com cartão, senha, token ou chave (`console.log(\`... ${cc} ... ${config.paymentGatewayKey}\`)`).
- Response com `str(e)`, stack trace ou SQL de erro devolvido ao cliente.
- Endpoint que lista usuários com e-mail e senha sem autenticação.

Ajuste: CRITICAL se expõe número de cartão, segredo de produção ou senha.

### SEC-05 — Operação privilegiada sem controle de acesso · CRITICAL

Endpoint destrutivo ou administrativo acessível sem autenticação ou autorização.

Sinais:
- Rota que apaga ou reseta dados em massa (`/reset`, `DELETE FROM <tabela>` sem `WHERE`).
- Rota que executa SQL, comando ou código recebido (`execute(query)` com `query` do request, `eval`, `exec`, `subprocess`, `child_process`).
- Rotas `/admin/*`, relatórios financeiros, listagem de todos os usuários, troca de perfil/role, sem verificação de token, sessão ou papel antes do handler.

Grep: `grep -nE "@.*route\(|\.(get|post|put|patch|delete)\(['\"]/"` e verifique, em cada rota sensível, se há decorator, middleware ou checagem de auth.

Ajuste: HIGH se a rota só lê dados não sensíveis.

### SEC-06 — Configuração insegura de runtime · HIGH

Servidor ou framework configurado para desenvolvimento no código que sobe a aplicação.

Sinais:
- `debug=True`, `app.debug = True`, `FLASK_DEBUG=1` fixo no código.
- `host="0.0.0.0"` combinado com debug.
- CORS liberado para tudo: `CORS(app)` sem `origins`, `cors()` sem opções, `Access-Control-Allow-Origin: *` com credenciais.
- Uso de `pickle.loads`, `yaml.load` sem `SafeLoader`, `eval` sobre dados externos.

Ajuste: MEDIUM se o único sinal for CORS aberto.

---

## B. Arquitetura (MVC / SOLID)

### ARC-01 — God Class / God Module · CRITICAL

Uma classe, módulo ou arquivo concentra responsabilidades de mais de uma camada ou de vários domínios.

Sinais (2 ou mais no mesmo arquivo ou classe):
- Define rotas **e** executa queries **e** contém regra de negócio.
- Cria a conexão ou o schema do banco **e** registra rotas.
- Atende 3 ou mais entidades de domínio diferentes (ex.: produtos, usuários e pedidos no mesmo arquivo).
- Classe com nome genérico (`Manager`, `AppManager`, `Utils`, `Helper`, `Service`, `Handler`) que faz banco, HTTP e regra.
- Arquivo com mais de 300 linhas ou função/método com mais de 80 linhas que mistura papéis.

Reporte com o intervalo da classe ou do arquivo (`arquivo:1-350`) e liste as responsabilidades encontradas, cada uma com uma linha de exemplo.

Ajuste: HIGH se o arquivo mistura papéis de um só domínio e tem menos de 150 linhas.

### ARC-02 — Regra de negócio na camada de rota/controller · HIGH

O handler HTTP decide regras do domínio em vez de delegar.

Sinais dentro de um handler de rota:
- Cálculos de valor (total, desconto, frete, imposto, receita, percentual).
- Mudança de estado com regra (`if status == "aprovado": ...`, baixa de estoque, cálculo de atraso).
- Orquestração de várias entidades (cria usuário, matrícula e pagamento no mesmo handler).
- Decisão de pagamento ou aprovação (`cc.startsWith("4") ? "PAID" : "DENIED"`).
- Montagem de relatório com agregações em loop.

Não é achado: ler o request, validar formato, chamar um serviço/model, montar o response.

Ajuste: MEDIUM se a regra tem até 5 linhas e é usada em um só lugar.

### ARC-03 — Acesso a dados fora da camada de model · HIGH

Rota, controller ou utilitário executa query ou abre conexão diretamente.

Sinais:
- `cursor.execute`, `db.run`, `db.all`, `db.get`, `connection.query`, `session.execute` dentro de um handler HTTP ou de um controller.
- `Model.query...`, `db.session.add/commit` dentro do arquivo de rotas.
- Controller importa o módulo de conexão (`from database import get_db`, `require('./db')`).
- Health check ou endpoint de debug que roda SQL na rota.

Ajuste: MEDIUM se o projeto usa ORM e a rota só faz um `get` por id, sem regra.

### ARC-04 — Estado global mutável · HIGH

Dados compartilhados entre requisições guardados em variável de módulo que é alterada em runtime.

Sinais:
- `global <nome>` seguido de atribuição (Python).
- `let`/`var` em nível de módulo que é reatribuído ou mutado dentro de função (`globalCache[key] = ...`, `totalRevenue += ...`).
- Conexão única de banco guardada em global e reaproveitada sem gestão de ciclo de vida.
- Objetos exportados e mutados por outros módulos (`module.exports = { cache }` e `cache[x] = y` em outro arquivo).

Não é achado: constantes; instâncias de framework criadas uma vez (`app = Flask(__name__)`, `db = SQLAlchemy()`, `const app = express()`); loggers.

Ajuste: MEDIUM se a variável só é lida após a inicialização.

### ARC-05 — Acoplamento rígido sem injeção de dependência · HIGH

Componentes instanciam ou importam diretamente suas dependências concretas, sem ponto de troca.

Sinais:
- Classe cria a conexão no construtor (`this.db = new sqlite3.Database(...)`, `self.conn = sqlite3.connect(...)`).
- Controller chama funções de módulo de banco ou SMTP pelo import, sem recebê-las como parâmetro.
- Serviço externo (e-mail, pagamento, HTTP) instanciado dentro da função de negócio.
- Rotas registradas por um objeto que também cria banco e dependências (`setupRoutes(app)` dentro da classe que tem o `db`).
- Import circular ou import dentro de função para contornar ordem de carregamento.

Ajuste: MEDIUM em projeto com menos de 5 arquivos-fonte, quando a dependência é única e local.

### ARC-06 — Efeito colateral acoplado ao fluxo principal · MEDIUM

Notificações, auditoria, cache ou integrações executados inline no handler, misturados à regra.

Sinais:
- `print("ENVIANDO EMAIL ...")`, envio de SMS/push, `smtplib`, `requests.post` dentro do controller após salvar.
- Insert de log de auditoria aninhado no callback da operação principal.
- Escrita em cache global no meio do fluxo de checkout.

Ajuste: HIGH se a falha do efeito colateral derruba a operação principal ou deixa dado parcial.

### ARC-07 — Configuração espalhada · MEDIUM

Valores de ambiente (porta, host, URL, caminho do banco, flags) fixos em vários arquivos, sem módulo de configuração.

Sinais:
- Porta, host ou caminho de banco literais no entry point ou no módulo de banco (`port=5000`, `'loja.db'`, `':memory:'`).
- Objeto `config` com valores literais em arquivo de utilitários.
- Nenhum uso de variável de ambiente (`os.environ`, `os.getenv`, `process.env`, `dotenv`) no projeto, ou `dotenv` no manifesto sem ser carregado.

Não é achado: segredos (são SEC-02).

Ajuste: LOW se há um único valor literal e ele está no entry point.

---

## C. Dados e performance

### DAT-01 — Query N+1 · MEDIUM

Uma query por item dentro de um loop sobre o resultado de outra query.

Sinais:
- `for`/`forEach`/`map` sobre linhas e, dentro, `execute`, `db.get`, `db.all`, `Model.query.get`, `Model.query.filter`, `session.get`.
- Acesso a relacionamento lazy dentro de loop (`task.user.name` para cada task) sem `joinedload`/`selectinload`/`include`.
- Callbacks aninhados: `db.all(...)` e, em cada item, `db.get(...)`.

Reporte a linha do loop e a da query interna.

Ajuste: HIGH se há 2 ou mais níveis de aninhamento (loop dentro de loop com query).

### DAT-02 — Filtragem e agregação em memória · MEDIUM

Carrega a tabela inteira e filtra, conta ou soma no código.

Sinais:
- `SELECT * FROM <tabela>` ou `Model.query.all()` seguido de `if` em loop para filtrar.
- `len([... for ...])`, `count += 1` em loop, `sum(...)` sobre lista vinda do banco, onde `WHERE`, `COUNT` ou `SUM` resolveriam.
- Várias queries `COUNT(*)` quase iguais, uma por status, onde um `GROUP BY` resolveria.
- Listagem sem paginação (`.all()` / `SELECT *` sem `LIMIT`) em endpoint público.

Ajuste: LOW se a tabela é de configuração ou catálogo fixo.

### DAT-03 — Falta de transação e integridade · HIGH

Operações que precisam ser atômicas rodam soltas, ou deleções deixam registros órfãos.

Sinais:
- Vários `INSERT`/`UPDATE` relacionados (pedido + itens + estoque; matrícula + pagamento) sem `BEGIN`/`commit` único, `with conn:`, `db.session.begin()` ou `db.serialize` com rollback.
- `commit` após cada statement dentro de um fluxo que pode falhar no meio.
- `DELETE` de registro-pai sem tratar filhos (sem `ON DELETE CASCADE`, sem delete dos dependentes, sem bloqueio).
- Checagem e escrita separadas sem lock (verifica estoque, depois baixa em outra query).
- Tabelas sem `FOREIGN KEY` para colunas `*_id`.

Ajuste: MEDIUM se o único sinal for ausência de `FOREIGN KEY`.

### DAT-04 — Callback hell / fluxo assíncrono aninhado · MEDIUM

Fluxo assíncrono em callbacks aninhados com controle manual de concorrência.

Sinais:
- 3 ou mais níveis de callback aninhados no mesmo handler.
- Contadores manuais para saber quando terminou (`pending--; if (pending === 0) res.json(...)`).
- `function(err)` sem tratar `err`, ou o mesmo tratamento repetido em cada nível.
- Mistura de `this` e `self = this` para alcançar o contexto dentro do callback.
- Response que pode ser enviado duas vezes ou nunca, conforme o caminho de erro.

Ajuste: HIGH se há caminho em que o response nunca é enviado ou é enviado duas vezes.

### DAT-05 — Recurso de banco mal gerenciado · MEDIUM

Conexões e cursores abertos sem ciclo de vida definido.

Sinais:
- `connect()` em cada função sem `close()` nem `with`.
- Conexão global com `check_same_thread=False` compartilhada entre requisições.
- Novo cursor por iteração de loop (`cursor2`, `cursor3`).
- Schema e seed criados ao importar o módulo ou em toda inicialização, sem migração.

Ajuste: LOW se é um script de seed executado à parte.

---

## D. Robustez e validação

### ROB-01 — Tratamento de erro genérico ou silencioso · MEDIUM

Exceções engolidas, genéricas demais ou devolvidas cruas ao cliente.

Sinais:
- `except:` sem tipo; `except Exception` que só faz `print`/`pass`; `catch (e) {}` vazio.
- Callback que recebe `err` e o ignora (`(err) => { res.send(...) }`).
- `try` envolvendo a função inteira, com o mesmo `return {"erro": str(e)}, 500` repetido.
- Erro de validação respondido com 500, ou erro interno respondido com 200.

Ajuste: HIGH se o erro engolido esconde falha de escrita no banco ou de pagamento.

### ROB-02 — Validação de entrada ausente ou incompleta · MEDIUM

O handler usa dados do request sem validar presença, tipo, formato ou intervalo.

Sinais:
- `request.json["campo"]` / `req.body.campo` usado direto em query ou cálculo.
- Sem checagem de tipo numérico em preço, quantidade, id (`int(...)` sem `try`, valores negativos aceitos).
- Validação manual extensa e repetida em cada rota, sem schema (marshmallow, pydantic, joi, zod) mesmo com a lib no manifesto.
- Campos de enum (status, tipo, role) aceitos sem lista de valores válidos.
- Regex de e-mail ou de data frouxa e duplicada.

Ajuste: HIGH se a entrada não validada define permissão (role, tipo de usuário) ou valor financeiro.

### ROB-03 — Ausência de tratamento de erro centralizado · MEDIUM

Cada rota trata erros por conta própria; não há handler global.

Sinais:
- Nenhum `@app.errorhandler`, `register_error_handler` ou middleware `(err, req, res, next)`.
- Formato de erro diferente entre rotas (`{"erro": ...}`, `{"error": ...}`, texto puro com `res.send("Erro DB")`).
- 404 e 405 com o HTML padrão do framework numa API JSON.

Reporte uma vez por projeto, citando o entry point e 2 ou 3 rotas com formatos diferentes.

Ajuste: nenhum.

### ROB-04 — Contrato HTTP incorreto · LOW

Status code ou método HTTP que não correspondem à operação.

Sinais:
- Criação respondendo 200 em vez de 201; recurso inexistente respondendo 200 com corpo de erro.
- `GET` que altera estado; `POST` usado para deleção.
- Response em texto puro numa API que responde JSON nas outras rotas.
- Deleção que responde sucesso mesmo quando nada foi apagado.

Ajuste: MEDIUM se `GET` altera estado.

---

## E. Qualidade de código

### QUA-01 — Código duplicado · MEDIUM

Mesmo bloco lógico (5 linhas ou mais, ou a mesma sequência de passos) repetido em 2 ou mais lugares.

Sinais:
- Mapeamento linha→dict repetido em várias funções (`{"id": row[0], "nome": row[1], ...}`).
- Mesma validação de campos copiada em criar e atualizar.
- Mesmo cálculo (atraso, total, percentual) em rota e em relatório.
- Funções quase iguais que diferem só na tabela ou no filtro.

Reporte todas as ocorrências no mesmo achado (`arquivo:10-20, arquivo:80-90`).

Ajuste: LOW se o bloco repetido tem menos de 5 linhas.

### QUA-02 — Magic numbers e strings · LOW

Literais com significado de negócio sem nome.

Sinais:
- Números em regra: `* 0.9`, `> 1000`, `days=7`, `10000`, limites de tamanho, códigos de status de negócio.
- Strings de estado repetidas: `'pendente'`, `'aprovado'`, `'PAID'`, `'admin'` comparadas em vários pontos.
- Prefixo mágico: `cc.startsWith("4")`.

Não é achado: `0`, `1`, `-1`, índices, status HTTP, porta (é ARC-07).

Ajuste: MEDIUM se o mesmo literal de estado aparece em 3 ou mais arquivos.

### QUA-03 — Nomes pouco descritivos · LOW

Identificadores que não revelam intenção.

Sinais:
- Variáveis de uma ou duas letras fora de laços curtos: `u`, `e`, `p`, `cc`, `cid`, `t`, `c`.
- Nomes genéricos: `data`, `result`, `temp`, `obj`, `info`, `stuff`, `manager`, `process`.
- Numeração: `cursor2`, `cursor3`, `data1`.
- Nome que mente: `badCrypto`, `logAndCache` (faz duas coisas), `get_*` que altera estado.
- Campos de request abreviados: `usr`, `eml`, `pwd`, `c_id`.
- Mistura de idiomas ou de convenções (`snake_case` e `camelCase`) no mesmo módulo.

Ajuste: nenhum.

### QUA-04 — Log com print/console · LOW

Saída de diagnóstico sem logger, nível ou estrutura.

Sinais: `print(` ou `console.log(` em código de aplicação (fora de scripts de seed/CLI).

Ajuste: HIGH se o log contém dado sensível (reporte como SEC-04, não aqui).

### QUA-05 — Código morto e imports não usados · LOW

Sinais:
- Imports nunca referenciados no arquivo.
- Funções, variáveis ou exports nunca usados no projeto (confirme com grep do nome).
- Código comentado, `if False:`, retorno antes de bloco.
- Arquivo `__init__.py` ou módulo vazio que só existe por convenção (não reporte).

Ajuste: nenhum.

### QUA-06 — Função longa ou com aninhamento profundo · LOW

Sinais:
- Função com mais de 50 linhas.
- 4 ou mais níveis de indentação de controle (`if` dentro de `for` dentro de `if` dentro de `try`).
- Lista de parâmetros com 5 ou mais itens primitivos.

Ajuste: MEDIUM se a função tem mais de 100 linhas. Se a função também mistura camadas, reporte ARC-01 ou ARC-02 em vez deste.

---

## F. APIs deprecated

### DEP-01 — Uso de API obsoleta · MEDIUM

API marcada como deprecated, legada ou removida na versão do manifesto ou na próxima versão principal.

Procedimento:
1. Leia a versão de cada dependência no manifesto/lockfile.
2. Busque cada API da tabela da linguagem do projeto.
3. Confirme que a chamada é da biblioteca listada (pelo import), não de um homônimo.
4. Reporte um achado por API deprecated por arquivo, com a versão que a depreciou e a substituta.

**Python**

| API obsoleta | Status | Substituta |
|---|---|---|
| `datetime.utcnow()`, `datetime.utcfromtimestamp()` | deprecated no Python 3.12 | `datetime.now(timezone.utc)`, `datetime.fromtimestamp(ts, timezone.utc)` |
| `Model.query.get(id)`, `session.query(M).get(id)` | legado no SQLAlchemy 2.0 | `db.session.get(Model, id)` |
| `Model.query.filter(...)`, `Query` API em geral | legado no SQLAlchemy 2.0 | `db.session.execute(db.select(Model).where(...)).scalars()` |
| `Model.query.get_or_404(id)` | legado no Flask-SQLAlchemy 3 | `db.get_or_404(Model, id)` |
| `@app.before_first_request` | removido no Flask 2.3 | inicializar na factory `create_app()` ou em `with app.app_context():` |
| `flask.json.JSONEncoder`, `app.json_encoder` | removido no Flask 2.3 | `app.json = CustomJSONProvider(app)` |
| `from flask import escape, Markup` | removido no Flask 3.0 | `from markupsafe import escape, Markup` |
| `flask._app_ctx_stack`, `_request_ctx_stack` | removido no Flask 3.0 | `flask.g`, `flask.current_app` |
| `pkg_resources` | deprecated no setuptools | `importlib.metadata`, `importlib.resources` |
| `distutils` | removido no Python 3.12 | `setuptools`, `shutil`, `sysconfig` |
| `asyncio.get_event_loop()` fora de loop | deprecated no Python 3.10+ | `asyncio.run()`, `asyncio.get_running_loop()` |
| `collections.Mapping` e afins | removido no Python 3.10 | `collections.abc.Mapping` |
| `typing.List`, `Dict`, `Optional` | deprecated (PEP 585/604) | `list`, `dict`, `X \| None` (reporte como LOW) |
| `hashlib.md5` / `sha1` para senha | inseguro | reporte como SEC-03, não aqui |
| marshmallow 3: `missing=`, `default=` em `fields.*` | deprecated no 3.13, removido no 4 | `load_default=`, `dump_default=` |

**JavaScript / Node.js**

| API obsoleta | Status | Substituta |
|---|---|---|
| `new Buffer(x)`, `Buffer(x)` | deprecated (DEP0005) | `Buffer.from(x)`, `Buffer.alloc(n)` |
| `require('body-parser')` com Express 4.16+ | desnecessário | `express.json()`, `express.urlencoded()` |
| `req.param(name)` | removido no Express 5 | `req.params`, `req.query`, `req.body` |
| `res.send(status)`, `res.json(status, obj)`, `res.sendfile` | removido no Express 5 | `res.sendStatus()`, `res.status(s).json(obj)`, `res.sendFile` |
| `app.del()` | removido no Express 5 | `app.delete()` |
| `url.parse()` | deprecated (DEP0169) | `new URL()` |
| `crypto.createCipher()` | removido no Node 22 | `crypto.createCipheriv()` |
| `fs.exists()` | deprecated (DEP0034) | `fs.existsSync()`, `fs.promises.access()` |
| `util.isArray`, `util.isString` e afins | deprecated | `Array.isArray`, `typeof` |
| `var` | legado (ES2015+) | `const` / `let` (reporte como LOW) |
| callbacks de `fs`, `sqlite3` aninhados | estilo legado | `fs/promises`, wrappers com `async/await` (reporte como DAT-04 se houver aninhamento) |
| `querystring` | legado | `URLSearchParams` |

Fora da tabela: se reconhecer outra API deprecated, reporte apenas citando a fonte (changelog ou documentação da biblioteca e versão).

Ajuste: HIGH se a API já foi removida na versão instalada ou no intervalo permitido pelo manifesto (ex.: `^` aceita uma versão sem ela). LOW se é só convenção de estilo (`var`, `typing.List`).

---

## Índice

Lido pelo orquestrador na seleção (Fase 2, Passo 3). `Prioridade` ordena os IDs pelo impacto na migração para MVC (1 = maior): primeiro o que define as camadas (God Class, query na rota, regra no controller, acoplamento, estado global), depois o que muda o contrato de uma camada (model seguro, middleware de auth, config, serialização, erro central), por fim o que é local a uma função.

| Prioridade | ID | Nome | Severidade padrão | Grupo |
|---|---|---|---|---|
| 1 | ARC-01 | God Class / God Module | CRITICAL | B |
| 2 | ARC-03 | Acesso a dados fora do model | HIGH | B |
| 3 | ARC-02 | Regra de negócio no controller | HIGH | B |
| 4 | ARC-05 | Acoplamento sem injeção de dependência | HIGH | B |
| 5 | ARC-04 | Estado global mutável | HIGH | B |
| 6 | DAT-03 | Falta de transação e integridade | HIGH | C |
| 7 | SEC-01 | SQL/NoSQL Injection | CRITICAL | A |
| 8 | SEC-05 | Operação privilegiada sem controle de acesso | CRITICAL | A |
| 9 | SEC-02 | Segredo hardcoded | CRITICAL | A |
| 10 | SEC-03 | Senha recuperável | CRITICAL | A |
| 11 | SEC-04 | Exposição de dados sensíveis | HIGH | A |
| 12 | ROB-03 | Sem error handler central | MEDIUM | D |
| 13 | ARC-07 | Configuração espalhada | MEDIUM | B |
| 14 | ARC-06 | Efeito colateral acoplado | MEDIUM | B |
| 15 | DAT-04 | Callback hell | MEDIUM | C |
| 16 | ROB-02 | Validação ausente | MEDIUM | D |
| 17 | QUA-01 | Código duplicado | MEDIUM | E |
| 18 | DAT-05 | Recurso de banco mal gerenciado | MEDIUM | C |
| 19 | DAT-01 | Query N+1 | MEDIUM | C |
| 20 | DAT-02 | Filtragem em memória | MEDIUM | C |
| 21 | ROB-01 | Erro genérico ou silencioso | MEDIUM | D |
| 22 | SEC-06 | Configuração insegura de runtime | HIGH | A |
| 23 | DEP-01 | API deprecated | MEDIUM | F |
| 24 | ROB-04 | Contrato HTTP incorreto | LOW | D |
| 25 | QUA-06 | Função longa | LOW | E |
| 26 | QUA-02 | Magic numbers e strings | LOW | E |
| 27 | QUA-04 | Log com print/console | LOW | E |
| 28 | QUA-03 | Nomes pouco descritivos | LOW | E |
| 29 | QUA-05 | Código morto | LOW | E |
