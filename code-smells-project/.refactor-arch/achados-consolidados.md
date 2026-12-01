# ACHADOS CONSOLIDADOS DA FASE 2 — code-smells-project

40 achados, numerados F01–F40 (mesmo número do critério CA-Fnn). Linhas e trechos referem-se ao código ORIGINAL (commit HEAD), antes da refatoração.

### F01 [CRITICAL] ARC-01 — God Class / God Module
File: models.py:1-314
Evidence: `def get_todos_produtos():` (models.py:4) / `def criar_pedido(usuario_id, itens):` (models.py:133)
Description: Com 314 linhas, `models.py` atende quatro áreas de domínio: acesso a dados de produtos, de usuários e autenticação, pedidos com orquestração de estoque (`criar_pedido` calcula total, insere itens e baixa estoque), relatório financeiro com regra de desconto (`relatorio_vendas`) e mapeamento de linha para dicionário repetido em cada função.
Impact: Qualquer mudança em produto, usuário, pedido ou relatório mexe no mesmo arquivo; regra de negócio presa ao SQL.
Recommendation: Dividir em um model por entidade (`models/produto.py`, `models/usuario.py`, `models/pedido.py`), cada um com seu acesso a dados e um único serializador. Mover cálculo de total, baixa de estoque e regra de desconto para uma camada de serviço/domínio chamada pelo controller.

### F02 [CRITICAL] ARC-01 — God Class / God Module
File: controllers.py:1-292
Evidence: `produtos = models.get_todos_produtos()` (controllers.py:7) / `pedidos = models.get_todos_pedidos()` (controllers.py:232)
Description: O módulo único `controllers.py` concentra os handlers de cinco domínios: produtos (5-126), usuários e autenticação (128-186), pedidos (188-255), relatórios (257) e infraestrutura (`health_check`, 264). Também acessa o banco direto (`health_check`, 266-274) e executa efeitos colaterais de negócio (208-210).
Impact: Qualquer alteração de rota afeta um arquivo compartilhado; testes isolados por recurso ficam difíceis.
Recommendation: Separar em um controller por recurso (`controllers/produto_controller.py`, `usuario_controller.py`, `pedido_controller.py`, `relatorio_controller.py`), registrados como Blueprints. Mover o health check para um controller próprio que delega ao model.

### F03 [CRITICAL] ARC-01 — God Class / God Module
File: app.py:1-88
Evidence: `get_db()` (app.py:82) / `app.add_url_rule("/produtos", "listar_produtos", controllers.listar_produtos, methods=["GET"])` (app.py:11)
Description: O entry point acumula configuração (7-9), registro de rotas de todos os domínios (11-30), handlers inline com SQL cru (`reset_database`, `executar_query`, 47-78) e bootstrap do banco e do servidor (80-88).
Impact: Não dá para importar a aplicação sem levar junto configuração fixa, rotas administrativas e inicialização do banco.
Recommendation: Adotar uma factory `create_app()` que carrega a config de um módulo próprio, inicializa o banco pela camada de model e registra os Blueprints. Mover `reset_database` e `executar_query` para um controller administrativo que delega ao model. Deixar em `app.py` apenas a chamada à factory e o `run`.

### F04 [CRITICAL] SEC-01 — SQL Injection
File: models.py:28, 48-49, 58-60, 68, 92, 110, 127-128, 140, 149-150, 155, 158-160, 164-165, 174, 188, 192, 220, 224, 280, 289-297
Evidence: `"SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'"`
Description: Todas as queries de `models.py` são montadas por concatenação de strings com valores vindos do request: `get_produto_por_id`, `criar_produto`, `atualizar_produto`, `deletar_produto`, `get_usuario_por_id`, `login_usuario`, `criar_usuario`, `criar_pedido`, `get_pedidos_usuario`, `get_todos_pedidos`, `atualizar_status_pedido` e `buscar_produtos` (query montada em partes com `termo` e `categoria` de `request.args`, linhas 291 e 293).
Impact: Burla de login com `' OR '1'='1`, leitura da tabela `usuarios`, alteração/remoção de dados.
Recommendation: No model, usar placeholders `?` com os valores em tupla separada. Em `buscar_produtos`, acumular cláusulas e uma lista de parâmetros.

### F05 [CRITICAL] SEC-01 — SQL Injection
File: app.py:62, 69
Evidence: `query = dados.get("sql", "")` / `cursor.execute(query)`
Description: A rota `/admin/query` (`executar_query`) recebe o SQL inteiro no campo `sql` do corpo JSON e o executa direto em `get_db()`. Se não for SELECT, ainda chama `db.commit()`.
Impact: Qualquer cliente executa SQL arbitrário.
Recommendation: Remover o endpoint. Se for preciso manter alguma operação de manutenção, expô-la como ação fixa no controller que chama um método do model com query parametrizada, protegida por middleware de autenticação de admin.

### F06 [CRITICAL] SEC-05 — Missing Access Control
File: app.py:16, 18-19, 24, 26, 28, 47-57, 59-60
Evidence: `@app.route("/admin/reset-db", methods=["POST"])` / `@app.route("/admin/query", methods=["POST"])`
Description: `/admin/reset-db` apaga em massa as quatro tabelas e `/admin/query` executa SQL recebido, sem autenticação. Também não há checagem de auth em `listar_usuarios` (`/usuarios`), `buscar_usuario`, `listar_todos_pedidos`, `atualizar_status_pedido`, `relatorio_vendas` (`/relatorios/vendas`) e `deletar_produto` (`DELETE /produtos/<id>`).
Impact: Qualquer cliente anônimo pode apagar o banco, executar SQL, listar usuários, aprovar/cancelar pedidos, apagar produtos e ler o faturamento.
Recommendation: Criar um middleware de autenticação (token/sessão) e um decorator de autorização por papel aplicado às rotas administrativas e destrutivas. Remover `/admin/reset-db` e `/admin/query` do código de produção.

### F07 [CRITICAL] SEC-02 — Hardcoded Credentials
File: app.py:7
Evidence: `app.config["SECRET_KEY"] = "minha-chave-super-secreta-123"`
Description: A `SECRET_KEY` do Flask é um literal no entry point, no controle de versão.
Impact: Quem tem acesso ao código forja sessões assinadas; a chave não pode ser trocada por ambiente.
Recommendation: Em um módulo de config, ler `SECRET_KEY` de variável de ambiente, sem fallback literal, e falhar na inicialização se ausente.

### F08 [CRITICAL] SEC-02 — Hardcoded Credentials
File: database.py:76-78
Evidence: `("Admin", "admin@loja.com", "admin123", "admin"),`
Description: O seed de `get_db()` cria o usuário `admin` com a senha literal `admin123`, além de `joao@email.com`/`123456` e `maria@email.com`/`senha123`, sempre que a tabela `produtos` está vazia.
Impact: Todo banco novo nasce com conta admin de senha conhecida e publicada no código.
Recommendation: Tirar o seed de usuários da inicialização do model/banco. Criar o admin por script de setup que leia a senha da config (variável de ambiente) e grave apenas o hash.

### F09 [CRITICAL] SEC-03 — Insecure Password Storage
File: models.py:109-110, 126-128
Evidence: `"INSERT INTO usuarios (nome, email, senha, tipo) VALUES ('" +` / `nome + "', '" + email + "', '" + senha + "', '" + tipo + "')"`
Description: `criar_usuario` grava a `senha` em texto puro. `login_usuario` autentica comparando por igualdade, no SQL, com a coluna `senha`.
Impact: Qualquer vazamento do banco entrega as senhas reais.
Recommendation: No model, gravar hash adaptativo (ex.: `werkzeug.security.generate_password_hash`). No login, buscar por email e validar com `check_password_hash`.

### F10 [CRITICAL] SEC-03 — Insecure Password Storage
File: database.py:80-82
Evidence: `"INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",` / `usuarios`
Description: O seed insere as senhas da lista `usuarios` sem hash na coluna `senha TEXT` (linha 31).
Impact: As contas iniciais, incluindo admin, ficam em texto recuperável no `loja.db`.
Recommendation: Aplicar o mesmo hash adaptativo do model antes de inserir, ou tirar o seed de usuários do módulo de banco.

### F11 [CRITICAL] SEC-04 — Sensitive Data Exposure
File: models.py:83, 99
Evidence: `"senha": row["senha"],`
Description: `get_todos_usuarios` e `get_usuario_por_id` serializam a coluna `senha`; o controller devolve o dicionário em `GET /usuarios` e `GET /usuarios/<id>`.
Impact: Expõe ao cliente as senhas de todos os usuários.
Recommendation: No model, montar uma projeção sem `senha`, ou usar um serializer na view que exclua campos sensíveis.

### F12 [CRITICAL] SEC-04 — Sensitive Data Exposure
File: controllers.py:12, 22, 62, 96, 109, 126, 134, 144, 165, 186, 220, 227, 235, 255, 262, 286-289, 292
Evidence: `"db_path": "loja.db",` / `"secret_key": "minha-chave-super-secreta-123"` (controllers.py:287, 289)
Description: `health_check`, rota pública, devolve no response a `secret_key`, o caminho do banco e a flag de debug. Além disso, todos os handlers devolvem `str(e)` ao cliente (`return jsonify({"erro": str(e)}), 500`).
Impact: O segredo vaza para qualquer chamador de `/health`; mensagens de exceção revelam schema e queries.
Recommendation: No controller, `health_check` devolve só status e conectividade. Error handler global (middleware) que registra a exceção no log e devolve mensagem genérica. Segredo em config lida do ambiente.

### F13 [HIGH] ARC-03 — Data Access Outside Model
File: app.py:4, 49-55, 66-69
Evidence: `db = get_db()` / `cursor.execute("DELETE FROM itens_pedido")` (app.py:49, 51) e `cursor.execute(query)` (app.py:69)
Description: Os handlers `reset_database` e `executar_query`, definidos em `app.py`, importam `get_db`, abrem cursor e executam `DELETE` nas quatro tabelas (51-55) e o SQL recebido no corpo (66-69), sem passar pelo model.
Impact: Persistência espalhada entre rota e model.
Recommendation: Criar funções no model (ex.: `resetar_base()`) e fazer um controller administrativo chamá-las. Remover o import de `database` do entry point.

### F14 [HIGH] ARC-03 — Data Access Outside Model
File: controllers.py:3, 266-274
Evidence: `from database import get_db` (controllers.py:3) / `cursor.execute("SELECT COUNT(*) FROM produtos")` (controllers.py:269)
Description: O controller importa o módulo de conexão, e `health_check` abre cursor e executa `SELECT 1` e `SELECT COUNT(*)` sobre `produtos`, `usuarios` e `pedidos` direto na camada HTTP.
Impact: Controller acoplado ao driver `sqlite3` e ao esquema.
Recommendation: Criar no model uma função como `contar_registros()` e fazer `health_check` apenas chamá-la e montar o response. Remover `from database import get_db` do controller.

### F15 [HIGH] ARC-02 — Business Logic in Controller
File: controllers.py:208-210, 247-250
Evidence: `print("ENVIANDO EMAIL: Pedido " + str(resultado["pedido_id"]) + " criado para usuario " + str(usuario_id))` (controllers.py:208) / `if novo_status == "aprovado":` (controllers.py:247)
Description: `criar_pedido` orquestra inline três efeitos colaterais de negócio após criar o pedido (e-mail, SMS, push). `atualizar_status_pedido` decide, conforme `novo_status`, as ações "Preparar envio" (`aprovado`) e "Devolver estoque" (`cancelado`); a devolução de estoque nunca é executada, só anunciada.
Impact: Regra de transição de status e notificações presas à camada HTTP.
Recommendation: Mover a orquestração para um serviço ou model de domínio (`PedidoService.criar()` / `alterar_status()`), com notificações por um notificador injetado. O controller só lê o request, chama o serviço e monta o response.

### F16 [HIGH] ARC-04 — Global Mutable State
File: database.py:4, 8-11
Evidence: `db_connection = None` (database.py:4) / `global db_connection` (database.py:8)
Description: `get_db()` reatribui a variável de módulo `db_connection` (`sqlite3.connect(db_path, check_same_thread=False)`, linha 10): conexão SQLite única, compartilhada entre requisições e threads, sem ciclo de vida.
Impact: O `commit` de uma requisição confirma escritas pendentes de outra; testes não isolam a conexão.
Recommendation: Gerenciar a conexão por requisição (`flask.g` + `app.teardown_appcontext`) ou equivalente com dono e ciclo de vida. Separar criação do schema e seed em função de inicialização chamada uma vez em `create_app()`.

### F17 [HIGH] DAT-02 — Missing Transaction
File: models.py:139-168, 68
Evidence: `if produto["estoque"] < item["quantidade"]:` / `"UPDATE produtos SET estoque = estoque - " + str(item["quantidade"]) +`
Description: `criar_pedido` confere o estoque (144) e só depois faz a baixa (164), sem lock e sem condição `estoque >= quantidade` no `UPDATE`. Grava `pedidos` (148), `itens_pedido` (157) e `produtos` (163) em sequência, sem `try/rollback`. `deletar_produto` (68) apaga o registro-pai sem tratar as linhas de `itens_pedido` que o referenciam.
Impact: Overselling; pedido gravado pela metade; itens órfãos.
Recommendation: No model, colocar o pedido inteiro em uma transação explícita (`with db:` ou `BEGIN IMMEDIATE` … commit/rollback). Baixa com `UPDATE ... SET estoque = estoque - ? WHERE id = ? AND estoque >= ?` conferindo `rowcount`. Em `deletar_produto`, tratar itens que referenciam o produto.

### F18 [HIGH] SEC-04 — Sensitive Data Exposure
File: app.py:77-78
Evidence: `except Exception as e:` / `return jsonify({"erro": str(e)}), 500`
Description: `executar_query` devolve ao cliente a mensagem da exceção do sqlite.
Impact: Revela detalhes do schema e erros de SQL.
Recommendation: Error handler global (middleware) com resposta genérica e log no servidor.

### F19 [HIGH] ROB-01 — Poor Error Handling
File: controllers.py:10-12, 21-22, 60-62, 95-96, 108-109, 125-126, 133-134, 143-144, 164-165, 169-170, 185-186, 218-220, 226-227, 234-235, 237-255, 261-262, 291-292
Evidence: `except Exception as e:` / `return jsonify({"erro": str(e)}), 500`
Description: Todos os 16 handlers repetem o mesmo `try/except Exception` genérico; não há handler global. Formatos de erro variam: `{"erro": str(e)}`, `{"erro": "...", "sucesso": False}`, `{"status": "erro", "detalhes": str(e)}`. Erros de entrada viram 500 (`preco` string em `if preco < 0:`, `float(preco_min)`, corpo ausente em `dados.get(...)`). `atualizar_status_pedido` responde `{"sucesso": True, "mensagem": "Status atualizado"}` mesmo quando nenhuma linha foi alterada. Em `criar_pedido`, a captura só faz print e não faz rollback.
Impact: 500 por erro do cliente, 200 em escrita que não aconteceu, três formatos de erro.
Recommendation: Remover os `try/except` dos controllers. Handlers globais (`register_error_handler`) num módulo de middleware. Exceções de domínio (`ValidationError` → 400, `NotFoundError` → 404) com um único formato de erro e log via `logging`. `request.get_json(silent=True)`; 404 quando o model informa que nenhuma linha foi alterada.

### F20 [HIGH] ROB-01 — Poor Error Handling
File: models.py:54-63, 65-70, 133-169, 275-283
Evidence: `db.commit()` / `return True`
Description: `atualizar_produto`, `deletar_produto` e `atualizar_status_pedido` sempre retornam `True` e ignoram `cursor.rowcount`. `criar_pedido` faz várias escritas sem `try/except` com `db.rollback()` e sinaliza erro de negócio retornando dict `{"erro": ...}` (143, 145) em vez de lançar exceção.
Impact: Atualizações em registros inexistentes aparecem como sucesso; pedidos gravados pela metade.
Recommendation: No model, checar `cursor.rowcount` e lançar `NotFoundError`. Envolver as escritas em transação com rollback. Trocar os dicts `{"erro": ...}` por exceções de domínio tratadas pelo error handler global.

### F21 [HIGH] ROB-02 — Missing Input Validation
File: controllers.py:37-54, 81-90, 113-123, 153-158, 169-174, 195-203, 239-240
Evidence: `preco = dados["preco"]` / `if preco < 0:`
Description: `criar_produto` checa presença e sinal de `preco`/`estoque`, mas não o tipo. `atualizar_produto` omite as validações de tamanho do `nome` e `categorias_validas`. `buscar_produtos` chama `float(preco_min)`/`float(preco_max)` sem tratar formato inválido. `criar_usuario` só checa campos vazios (sem formato de email, tamanho de senha, unicidade). `login` e `atualizar_status_pedido` chamam `dados.get(...)` sem checar `None`. `criar_pedido` não valida tipo de `usuario_id`, se `itens` é lista, nem `produto_id`/`quantidade` de cada item (`quantidade: -5` é aceito).
Impact: Total negativo e estoque inflado; entradas malformadas viram 500.
Recommendation: Camada de validação chamada pelo controller antes do model: presença, tipo (`int`/`float`, rejeitando `bool`), intervalo (`preco >= 0`, `quantidade >= 1`), listas de valores válidos (categoria, status) e formato de email. Mesma validação em criar e atualizar produto; 400 em falha.

### F22 [HIGH] ROB-02 — Missing Input Validation
File: models.py:139-146
Evidence: `if produto["estoque"] < item["quantidade"]:` / `total = total + (produto["preco"] * item["quantidade"])`
Description: `criar_pedido` usa `item["quantidade"]` e `item["produto_id"]` vindos direto do request na checagem de estoque e no cálculo do `total`, sem verificar tipo nem `quantidade > 0`.
Impact: Pedidos com total negativo, estoque inflado; itens malformados geram 500.
Recommendation: Validar cada item (`produto_id` int > 0, `quantidade` int >= 1) na camada de validação do controller. No model, receber os itens já validados e manter só a regra de estoque.

### F23 [HIGH] DAT-01 — N+1 Query / In-Memory Filtering
File: models.py:177-193, 209-225, 139-140, 154-155
Evidence: `cursor2.execute("SELECT * FROM itens_pedido WHERE pedido_id = " + str(row["id"]))` / `cursor3.execute("SELECT nome FROM produtos WHERE id = " + str(item["produto_id"]))`
Description: `get_pedidos_usuario` roda uma query em `itens_pedido` por pedido (188) e, dentro, uma query em `produtos` por item (192). `get_todos_pedidos` repete a estrutura (220, 224). `criar_pedido` roda um `SELECT` em `produtos` por item em dois laços separados (139-140 e 154-155).
Impact: 1 + P + P·I queries por listagem.
Recommendation: No model, trocar os laços por uma única query com `JOIN` (ou duas, com `WHERE pedido_id IN (...)`) e agrupar em memória. Em `criar_pedido`, carregar os produtos com um só `SELECT ... WHERE id IN (...)` e reaproveitar.

### F24 [HIGH] SEC-06 — Insecure Runtime Configuration
File: app.py:8, 9, 88
Evidence: `app.config["DEBUG"] = True` / `app.run(host="0.0.0.0", port=5000, debug=True)`
Description: Debug do Flask ligado fixo no código, bind em `0.0.0.0`; `CORS(app)` sem `origins` libera qualquer origem.
Impact: Debugger interativo exposto na rede; CORS aberto.
Recommendation: Em um módulo de config, ler `DEBUG`, host e porta do ambiente, com `DEBUG=False` por padrão. CORS com lista explícita de origens.

### F25 [MEDIUM] ARC-05 — Tight Coupling (no Dependency Injection)
File: models.py:1, 5, 25, 44, 66, 73, 90, 106, 123, 134, 172, 204, 236, 276, 286
Evidence: `from database import get_db` (models.py:1) / `db = get_db()` (models.py:5)
Description: Todas as funções do model obtêm a conexão chamando direto o `get_db()` concreto; não existe parâmetro, construtor ou repositório que permita injetar outra conexão.
Impact: Não dá para trocar o banco ou usar conexão de teste sem monkeypatch.
Recommendation: Cada model vira uma classe repositório que recebe a conexão no construtor (ex.: `ProdutoRepository(conn)`), instanciada na factory da aplicação e entregue aos controllers.

### F26 [MEDIUM] ARC-05 — Tight Coupling (no Dependency Injection)
File: controllers.py:2, 7, 16, 56, 92, 105, 123, 130, 138, 160, 176, 203, 224, 232, 245, 259
Evidence: `import models` (controllers.py:2) / `resultado = models.criar_pedido(usuario_id, itens)` (controllers.py:203)
Description: Os handlers chamam direto as funções do módulo concreto `models`, sem receber dependências; notificações fixas no código.
Impact: Testar um controller exige banco real ou monkeypatch.
Recommendation: Controllers como Blueprints criados por uma factory que recebe os serviços/repositórios; instanciação concreta em `create_app()`.

### F27 [MEDIUM] DAT-02 — Missing Transaction
File: database.py:37-53 (colunas em 39, 48, 49)
Evidence: `usuario_id INTEGER,` / `pedido_id INTEGER,`
Description: O schema declara `pedidos.usuario_id` (39), `itens_pedido.pedido_id` (48) e `itens_pedido.produto_id` (49) sem `FOREIGN KEY`/`REFERENCES` e não ativa `PRAGMA foreign_keys = ON`.
Impact: O banco aceita pedidos de usuários inexistentes e itens órfãos.
Recommendation: Declarar `FOREIGN KEY ... REFERENCES` com política `ON DELETE` e ativar `PRAGMA foreign_keys = ON` na abertura da conexão.

### F28 [MEDIUM] ROB-01 — Poor Error Handling
File: app.py:6-9, 47-57, 59-78
Evidence: `except Exception as e:` / `return jsonify({"erro": str(e)}), 500`
Description: O entry point não registra nenhum `@app.errorhandler`. `executar_query` captura `Exception` genérica e responde 500 para erro de SQL do cliente; `dados.get("sql", "")` (62) fica fora do `try`. `reset_database` não tem tratamento em volta dos quatro `DELETE` + `db.commit()`.
Impact: Exceções não capturadas caem na página padrão do Flask; formato de erro difere do resto da API.
Recommendation: Handlers globais (`Exception`, `HTTPException`, exceções de domínio) num módulo de middleware chamado em `create_app()`, com formato único e logging.

### F29 [MEDIUM] ARC-06 — Scattered Configuration
File: app.py:85, 88
Evidence: `print("Rodando em http://localhost:5000")` (app.py:85) / `app.run(host="0.0.0.0", port=5000, debug=True)` (app.py:88)
Description: Host `0.0.0.0` e porta `5000` fixos no entry point e repetidos na mensagem de startup. Nenhum arquivo lê variáveis de ambiente.
Impact: Mudar porta/host por ambiente exige editar código.
Recommendation: `config.py` lendo `HOST` e `PORT` do ambiente com padrões seguros; carregar em `create_app()` e usar no `run`.

### F30 [MEDIUM] ARC-06 — Scattered Configuration
File: database.py:5
Evidence: `db_path = "loja.db"` (database.py:5)
Description: Caminho do banco SQLite literal no módulo de banco; `import os` (linha 2) não é usado.
Impact: Não dá para apontar para outro banco em testes ou produção.
Recommendation: Ler o caminho da config (`DATABASE_PATH` a partir de `os.environ`) e passá-lo à inicialização da conexão.

### F31 [MEDIUM] ARC-06 — Scattered Configuration
File: controllers.py:285-288
Evidence: `"versao": "1.0.0",` / `"ambiente": "producao",` (controllers.py:285-286)
Description: `health_check` devolve metadados fixos no código, duplicando valores de outros pontos: `"ambiente": "producao"`, `"db_path": "loja.db"`, `"debug": True` e `"versao": "1.0.0"` (repetido em app.py:36).
Impact: O health check informa valores que não refletem a configuração real.
Recommendation: Centralizar versão, ambiente e caminho do banco em config e fazer o controller ler da config, sem literais.

### F32 [MEDIUM] QUA-01 — Duplicated Code
File: models.py:12-21, 31-40, 304-313, 79-86, 95-102, 177-200, 209-232
Evidence: `"id": row["id"],` / `"nome": row["nome"],`
Description: (1) O mesmo dict de 8 campos de produto aparece em `get_todos_produtos`, `get_produto_por_id` e `buscar_produtos`. (2) O dict de usuário aparece em `get_todos_usuarios` e `get_usuario_por_id`. (3) A montagem de pedido com itens é praticamente igual em `get_pedidos_usuario` e `get_todos_pedidos`.
Impact: Coluna nova exige mudança em vários lugares.
Recommendation: No model, funções de mapeamento únicas (`_row_to_produto`, `_row_to_usuario`, `_montar_pedido`) e uma única consulta de pedidos com filtro opcional por `usuario_id`.

### F33 [MEDIUM] QUA-01 — Duplicated Code
File: controllers.py:28-46, 72-90
Evidence: `if "nome" not in dados:` / `return jsonify({"erro": "Nome é obrigatório"}), 400`
Description: `criar_produto` e `atualizar_produto` repetem a mesma validação (presença de `nome`/`preco`/`estoque`, defaults, `preco < 0`, `estoque < 0`). As cópias divergiram: só `criar_produto` valida tamanho de `nome` e `categorias_validas`.
Impact: Validação inconsistente entre criação e atualização.
Recommendation: Extrair para um validador único de produto, chamado pelos dois handlers.

### F34 [LOW] QUA-02 — Magic Numbers / Strings
File: models.py:150, 247, 250, 253, 257-262, 122, 196, 228
Evidence: `if faturamento > 10000:` / `desconto = faturamento * 0.1`
Description: Faixas de desconto (`10000`/`0.1`, `5000`/`0.05`, `1000`/`0.02`) sem nome; status de pedido literais repetidos (`'pendente'`, `'aprovado'`, `'cancelado'`); papel `"cliente"` default; `"Desconhecido"` repetido.
Impact: Literais espalhados entre model e controller.
Recommendation: No model, constantes/enum (`StatusPedido`, `Papel`) e tabela nomeada de faixas de desconto, reutilizadas por model e controller.

### F35 [LOW] QUA-02 — Magic Numbers / Strings
File: controllers.py:41, 47-50, 52, 85, 242, 247, 249
Evidence: `if novo_status not in ["pendente", "aprovado", "enviado", "entregue", "cancelado"]:`
Description: Lista de status válidos inline em `atualizar_status_pedido`; limites de nome `len(nome) < 2` / `> 200` sem nome; `categorias_validas` local à função; categoria default `"geral"` repetida.
Impact: Sem fonte única para status/categorias.
Recommendation: Mover status, categorias e limites para constantes/enums na camada de model e importá-los no controller.

### F36 [LOW] QUA-04 — Print Logging
File: controllers.py:8, 11, 57, 61, 106, 161, 179, 182, 208-210, 219, 248, 250
Evidence: `print("ERRO: " + str(e))` / `print("Login falhou: " + email)`
Description: Diagnóstico e eventos de negócio saem por `print`, sem logger e sem nível.
Impact: Sem filtro por severidade; emails de usuários em stdout.
Recommendation: `logging` (`logging.getLogger(__name__)`) com níveis, configurado na config. Notificações simuladas em um serviço de notificação.

### F37 [LOW] QUA-04 — Print Logging
File: app.py:56, 83-86
Evidence: `print("!!! BANCO DE DADOS RESETADO !!!")` / `print("Rodando em http://localhost:5000")`
Description: `reset_database` registra operação destrutiva com `print`; o bloco `__main__` anuncia a subida com `print`.
Impact: Evento crítico sem nível e sem registro persistente.
Recommendation: `logger.warning` para o reset e `logger.info` na inicialização.

### F38 [LOW] QUA-03 — Poor Naming
File: models.py:9, 24, 54, 65, 77, 89, 176, 187, 191, 193, 208, 219, 223, 225, 301
Evidence: `cursor2 = db.cursor()` / `cursor3 = db.cursor()`
Description: `cursor2`/`cursor3`; `prod` abreviado; `result` genérico; parâmetro `id` sobrescreve o builtin; `login_usuario` não faz login, só consulta por email e senha.
Impact: Intenção pouco clara; sombra de `id`.
Recommendation: Renomear para nomes descritivos (`produto`, `produtos`/`usuarios`/`pedidos`, `produto_id`/`usuario_id`, `buscar_usuario_por_credenciais` ou equivalente), ou eliminar os cursores extras com JOIN.

### F39 [LOW] QUA-03 — Poor Naming
File: controllers.py:14, 26, 56, 111, 160, 203, 264
Evidence: `def buscar_produto(id):` / `def buscar_produtos():`
Description: `buscar_produto` e `buscar_produtos` diferem só por um "s" e fazem coisas distintas; `id` sobrescreve o builtin; `dados`/`resultado` genéricos; idioma misto (`health_check`).
Impact: Fácil confundir handlers.
Recommendation: Renomear (`obter_produto_por_id` vs `pesquisar_produtos`, `produto_id`/`novo_id`, `payload`) e adotar um único idioma.

### F40 [LOW] QUA-03 — Poor Naming
File: app.py:48, 60, 61, 72
Evidence: `def reset_database():` / `def executar_query():`
Description: Handlers vizinhos misturam idiomas; `dados` (61) e `result` (72) genéricos.
Impact: Convenção inconsistente com o resto da API.
Recommendation: Ao mover para um controller de admin, padronizar o idioma e usar nomes descritivos.
