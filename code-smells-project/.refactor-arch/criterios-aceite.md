# CRITÉRIOS DE ACEITE — code-smells-project

## Estrutura

| ID | Critério | Verificação |
|---|---|---|
| CA-01 | Estrutura de diretórios segue padrão MVC | Existem `config/`, `models/`, `controllers/`, `views/` (ou `routes/`) e `middlewares/` em `.` (raiz do projeto), cada um com ao menos um arquivo; cada arquivo tem um único papel (guidelines, "Camadas") |
| CA-02 | Configuração extraída para módulo de config (sem hardcoded) | Nenhum literal de segredo, porta, host, URL ou caminho de banco fora de `config/` (busque os trechos dos achados SEC-02/ARC-06/SEC-06 e literais equivalentes); `.env.example` lista todas as variáveis lidas |
| CA-03 | Models criados para abstrair dados | Toda query ou chamada de driver/ORM está em `models/` ou `database/`; models recebem a conexão injetada e não importam controllers, views ou config |
| CA-04 | Views/Routes separadas para visualização ou roteamento | Todo registro de rota está em `views/` (ou `routes/`); esses arquivos só registram rotas, aplicam middlewares e serializam |
| CA-05 | Controllers concentram o fluxo da aplicação | Toda rota aponta para uma função de controller que lê → valida → delega → responde; nenhum controller importa a conexão ou o driver, nem contém cálculo de negócio |
| CA-06 | Error handling centralizado | Um único error handler global registrado no entry point; rota inexistente e entrada inválida respondem pelo handler no formato de erro do projeto; nenhum controller tem `try/catch` só para formatar erro |
| CA-07 | Entry point claro | Um único entry point, acionado pelo comando de start original, que só carrega config, instancia dependências, registra rotas e middlewares e sobe o servidor |
| CA-08 | Aplicação inicia sem erros | Comando de start original sobe em até 30 s; `<WORK>/app.log` sem erro nem stack trace |
| CA-09 | Endpoints originais respondem corretamente | `diff <WORK>/baseline.txt` com a saída do `smoke.sh` vazio, ou cada diferença coberta por um critério CA-M |

## Endpoints

| ID | Critério | Verificação |
|---|---|---|
| CA-E01 | GET / responde 200 com endpoints,mensagem,versao | Linha E01 do smoke igual ao baseline (ou CA-M que a cubra) |
| CA-E02 | GET /health responde 200 com ambiente,counts,database,db_path,debug,secret_key,status,versao | Linha E02 do smoke igual ao baseline (ou CA-M que a cubra) |
| CA-E03 | GET /produtos responde 200 com dados,sucesso | Linha E03 do smoke igual ao baseline (ou CA-M que a cubra) |
| CA-E04 | GET /produtos/busca responde 200 com dados,sucesso,total | Linha E04 do smoke igual ao baseline (ou CA-M que a cubra) |
| CA-E05 | GET /produtos/1 responde 200 com dados,sucesso | Linha E05 do smoke igual ao baseline (ou CA-M que a cubra) |
| CA-E06 | POST /produtos responde 201 com dados,mensagem,sucesso | Linha E06 do smoke igual ao baseline (ou CA-M que a cubra) |
| CA-E07 | PUT /produtos/:id responde 200 com mensagem,sucesso | Linha E07 do smoke igual ao baseline (ou CA-M que a cubra) |
| CA-E08 | DELETE /produtos/:id responde 200 com mensagem,sucesso | Linha E08 do smoke igual ao baseline (ou CA-M que a cubra) |
| CA-E09 | GET /usuarios responde 200 com dados,sucesso | Linha E09 do smoke igual ao baseline (ou CA-M que a cubra) |
| CA-E10 | GET /usuarios/1 responde 200 com dados,sucesso | Linha E10 do smoke igual ao baseline (ou CA-M que a cubra) |
| CA-E11 | POST /usuarios responde 201 com dados,sucesso | Linha E11 do smoke igual ao baseline (ou CA-M que a cubra) |
| CA-E12 | POST /login responde 200 com dados,mensagem,sucesso | Linha E12 do smoke igual ao baseline (ou CA-M que a cubra) |
| CA-E13 | POST /pedidos responde 201 com dados,mensagem,sucesso | Linha E13 do smoke igual ao baseline (ou CA-M que a cubra) |
| CA-E14 | GET /pedidos responde 200 com dados,sucesso | Linha E14 do smoke igual ao baseline (ou CA-M que a cubra) |
| CA-E15 | GET /pedidos/usuario/2 responde 200 com dados,sucesso | Linha E15 do smoke igual ao baseline (ou CA-M que a cubra) |
| CA-E16 | PUT /pedidos/:id/status responde 200 com mensagem,sucesso | Linha E16 do smoke igual ao baseline (ou CA-M que a cubra) |
| CA-E17 | GET /relatorios/vendas responde 200 com dados,sucesso | Linha E17 do smoke igual ao baseline (ou CA-M que a cubra) |
| CA-E18 | POST /admin/query responde 200 com dados,sucesso | Linha E18 do smoke igual ao baseline (ou CA-M que a cubra) |
| CA-E19 | POST /admin/reset-db responde 200 com mensagem,sucesso | Linha E19 do smoke igual ao baseline (ou CA-M que a cubra) |

## Achados

Verificação de toda linha CA-F: o trecho de `Evidence` (texto completo do achado em `<WORK>/achados.md`, mesmo número F) não existe mais no projeto; o código que o substituiu segue o padrão do ID no playbook, na camada indicada, e não apresenta nenhum sinal do ID em `anti-patterns.md`.

| ID | Critério | Verificação |
|---|---|---|
| CA-F01 | [CRITICAL] ARC-01 — God Class / God Module resolvido (models.py:1-314) | Evidence F01 ausente; padrão ARC-01, todas as camadas |
| CA-F02 | [CRITICAL] ARC-01 — God Class / God Module resolvido (controllers.py:1-292) | Evidence F02 ausente; padrão ARC-01, todas as camadas |
| CA-F03 | [CRITICAL] ARC-01 — God Class / God Module resolvido (app.py:1-88) | Evidence F03 ausente; padrão ARC-01, todas as camadas |
| CA-F04 | [CRITICAL] SEC-01 — SQL Injection resolvido (models.py:28, 48-49, 58-60, 68, 92, 110, 127-128, 140, 149-150, 155, 158-160, 164-165, 174, 188, 192, 220, 224, 280, 289-297) | Evidence F04 ausente; padrão SEC-01, camada model |
| CA-F05 | [CRITICAL] SEC-01 — SQL Injection resolvido (app.py:62, 69) | Evidence F05 ausente; padrão SEC-01, camada model |
| CA-F06 | [CRITICAL] SEC-05 — Missing Access Control resolvido (app.py:16, 18-19, 24, 26, 28, 47-57, 59-60) | Evidence F06 ausente; padrão SEC-05, camada middleware / view |
| CA-F07 | [CRITICAL] SEC-02 — Hardcoded Credentials resolvido (app.py:7) | Evidence F07 ausente; padrão SEC-02, camada config |
| CA-F08 | [CRITICAL] SEC-02 — Hardcoded Credentials resolvido (database.py:76-78) | Evidence F08 ausente; padrão SEC-02, camada config |
| CA-F09 | [CRITICAL] SEC-03 — Insecure Password Storage resolvido (models.py:109-110, 126-128) | Evidence F09 ausente; padrão SEC-03, camada model |
| CA-F10 | [CRITICAL] SEC-03 — Insecure Password Storage resolvido (database.py:80-82) | Evidence F10 ausente; padrão SEC-03, camada model |
| CA-F11 | [CRITICAL] SEC-04 — Sensitive Data Exposure resolvido (models.py:83, 99) | Evidence F11 ausente; padrão SEC-04, camada model / view / middleware |
| CA-F12 | [CRITICAL] SEC-04 — Sensitive Data Exposure resolvido (controllers.py:12, 22, 62, 96, 109, 126, 134, 144, 165, 186, 220, 227, 235, 255, 262, 286-289, 292) | Evidence F12 ausente; padrão SEC-04, camada model / view / middleware |
| CA-F13 | [HIGH] ARC-03 — Data Access Outside Model resolvido (app.py:4, 49-55, 66-69) | Evidence F13 ausente; padrão ARC-03, camada model |
| CA-F14 | [HIGH] ARC-03 — Data Access Outside Model resolvido (controllers.py:3, 266-274) | Evidence F14 ausente; padrão ARC-03, camada model |
| CA-F15 | [HIGH] ARC-02 — Business Logic in Controller resolvido (controllers.py:208-210, 247-250) | Evidence F15 ausente; padrão ARC-02, camada model / service |
| CA-F16 | [HIGH] ARC-04 — Global Mutable State resolvido (database.py:4, 8-11) | Evidence F16 ausente; padrão ARC-04, camada database / app |
| CA-F17 | [HIGH] DAT-02 — Missing Transaction resolvido (models.py:139-168, 68) | Evidence F17 ausente; padrão DAT-02, camada model / service |
| CA-F18 | [HIGH] SEC-04 — Sensitive Data Exposure resolvido (app.py:77-78) | Evidence F18 ausente; padrão SEC-04, camada model / view / middleware |
| CA-F19 | [HIGH] ROB-01 — Poor Error Handling resolvido (controllers.py:10-12, 21-22, 60-62, 95-96, 108-109, 125-126, 133-134, 143-144, 164-165, 169-170, 185-186, 218-220, 226-227, 234-235, 237-255, 261-262, 291-292) | Evidence F19 ausente; padrão ROB-01, camada middleware |
| CA-F20 | [HIGH] ROB-01 — Poor Error Handling resolvido (models.py:54-63, 65-70, 133-169, 275-283) | Evidence F20 ausente; padrão ROB-01, camada middleware |
| CA-F21 | [HIGH] ROB-02 — Missing Input Validation resolvido (controllers.py:37-54, 81-90, 113-123, 153-158, 169-174, 195-203, 239-240) | Evidence F21 ausente; padrão ROB-02, camada controller |
| CA-F22 | [HIGH] ROB-02 — Missing Input Validation resolvido (models.py:139-146) | Evidence F22 ausente; padrão ROB-02, camada controller |
| CA-F23 | [HIGH] DAT-01 — N+1 Query / In-Memory Filtering resolvido (models.py:177-193, 209-225, 139-140, 154-155) | Evidence F23 ausente; padrão DAT-01, camada model |
| CA-F24 | [HIGH] SEC-06 — Insecure Runtime Configuration resolvido (app.py:8, 9, 88) | Evidence F24 ausente; padrão SEC-06, camada config |
| CA-F25 | [MEDIUM] ARC-05 — Tight Coupling resolvido (models.py:1, 5, 25, 44, 66, 73, 90, 106, 123, 134, 172, 204, 236, 276, 286) | Evidence F25 ausente; padrão ARC-05, camada app |
| CA-F26 | [MEDIUM] ARC-05 — Tight Coupling resolvido (controllers.py:2, 7, 16, 56, 92, 105, 123, 130, 138, 160, 176, 203, 224, 232, 245, 259) | Evidence F26 ausente; padrão ARC-05, camada app |
| CA-F27 | [MEDIUM] DAT-02 — Missing Transaction resolvido (database.py:37-53) | Schema declara `FOREIGN KEY`/`REFERENCES` nas colunas citadas e a conexão ativa a checagem; padrão DAT-02, camada model / service |
| CA-F28 | [MEDIUM] ROB-01 — Poor Error Handling resolvido (app.py:6-9, 47-57, 59-78) | Evidence F28 ausente; padrão ROB-01, camada middleware |
| CA-F29 | [MEDIUM] ARC-06 — Scattered Configuration resolvido (app.py:85, 88) | Evidence F29 ausente; padrão ARC-06, camada config |
| CA-F30 | [MEDIUM] ARC-06 — Scattered Configuration resolvido (database.py:5) | Evidence F30 ausente; padrão ARC-06, camada config |
| CA-F31 | [MEDIUM] ARC-06 — Scattered Configuration resolvido (controllers.py:285-288) | Evidence F31 ausente; padrão ARC-06, camada config |
| CA-F32 | [MEDIUM] QUA-01 — Duplicated Code resolvido (models.py:12-21, 31-40, 304-313, 79-86, 95-102, 177-200, 209-232) | Blocos duplicados existem uma única vez; padrão QUA-01, camada do código |
| CA-F33 | [MEDIUM] QUA-01 — Duplicated Code resolvido (controllers.py:28-46, 72-90) | Validação de produto existe uma única vez; padrão QUA-01, camada do código |
| CA-F34 | [LOW] QUA-02 — Magic Numbers / Strings resolvido (models.py:122, 150, 196, 228, 247, 250, 253, 257-262) | Evidence F34 ausente; padrão QUA-02, camada model |
| CA-F35 | [LOW] QUA-02 — Magic Numbers / Strings resolvido (controllers.py:41, 47-50, 52, 85, 242, 247, 249) | Evidence F35 ausente; padrão QUA-02, camada model |
| CA-F36 | [LOW] QUA-04 — Print Logging resolvido (controllers.py:8, 11, 57, 61, 106, 161, 179, 182, 208-210, 219, 248, 250) | Nenhum `print(` em código de aplicação; padrão QUA-04, camada app / todas |
| CA-F37 | [LOW] QUA-04 — Print Logging resolvido (app.py:56, 83-86) | Nenhum `print(` em código de aplicação; padrão QUA-04, camada app / todas |
| CA-F38 | [LOW] QUA-03 — Poor Naming resolvido (models.py:9, 24, 54, 65, 77, 89, 176, 187, 191, 193, 208, 219, 223, 225, 301) | Evidence F38 ausente; padrão QUA-03, camada do código |
| CA-F39 | [LOW] QUA-03 — Poor Naming resolvido (controllers.py:14, 26, 56, 111, 160, 203, 264) | Evidence F39 ausente; padrão QUA-03, camada do código |
| CA-F40 | [LOW] QUA-03 — Poor Naming resolvido (app.py:48, 60, 61, 72) | Evidence F40 ausente; padrão QUA-03, camada do código |

## Mudanças de contrato

| ID | Critério | Verificação |
|---|---|---|
| CA-M01 | GET /health: 200 `ambiente,counts,database,db_path,debug,secret_key,status,versao` → 200 `ambiente,counts,database,status,versao` (SEC-04) | `curl /health` → 200 sem `secret_key`, `db_path`, `debug`; é a única diferença da linha E02 do smoke |
| CA-M02 | GET /usuarios, GET /usuarios/:id: cada usuário tinha `senha` → sem `senha` (SEC-04) | Com token de admin, `GET /usuarios` e `GET /usuarios/1` → 200, itens com `criado_em,email,id,nome,tipo`, sem `senha` |
| CA-M03 | DELETE /produtos/:id, GET /usuarios, GET /usuarios/:id, GET /pedidos, PUT /pedidos/:id/status, GET /relatorios/vendas, POST /admin/query, POST /admin/reset-db: sem autenticação → exigem token de admin (SEC-05) | Servidor com `ADMIN_TOKEN=<t>`: sem header → 401 em cada uma das 8 rotas; com `Authorization: Bearer <t>` ou `X-Admin-Token: <t>` → status do baseline. Servidor sem `ADMIN_TOKEN`: 401 com qualquer header, e o log não contém valor de token, de SECRET_KEY nem de senha de seed |
| CA-M04 | Erro interno em qualquer rota: 500 com `str(e)` → 500 `{"erro":"Erro interno do servidor"}` (SEC-04 / ROB-01) | Leia `middlewares/error_handler.py`: o handler de `Exception` responde corpo genérico e só registra o detalhe no log; nenhum `str(e)` em resposta no projeto |
| CA-M05 | Rota inexistente / método não permitido: página HTML do Flask → JSON `{"erro": ...}` 404 / 405 (ROB-01) | `GET /naoexiste` → 404 JSON; `PATCH /produtos` → 405 JSON |
| CA-M06 | POST /admin/query: executava qualquer SQL → só queries da lista permitida; outra → 400 `Query não permitida` (SEC-01 / ROB-02) | Com token: `{"sql":"DELETE FROM usuarios"}` → 400; `{"sql":"SELECT COUNT(*) AS total FROM produtos"}` → 200 `dados,sucesso` |
| CA-M07 | POST/PUT /produtos: `preco` texto ou corpo não JSON → 500, `estoque` decimal / `nome` não texto / (no PUT) nome <2 ou >200 e categoria qualquer aceitos → 400 (ROB-02) | `POST /produtos {"nome":"Xx","preco":"10","estoque":1}` → 400; `PUT /produtos/1 {"nome":"A","preco":1,"estoque":1}` → 400 |
| CA-M08 | PUT/DELETE /produtos/:id e GET /produtos/:id com id inexistente: 404 no formato único `{"erro":"Produto não encontrado"}` (ROB-01) | `GET /produtos/999` → 404; `PUT /produtos/999` com corpo válido → 404 |
| CA-M09 | GET /produtos/busca: `preco_min=abc` → 500 → 400 (ROB-01 / ROB-02) | `GET /produtos/busca?preco_min=abc` → 400 |
| CA-M10 | POST /usuarios: email malformado, senha curta e email repetido aceitos (201) → 400 / 400 / 409 (ROB-02) | `email:"invalido"` → 400; senha de 3 caracteres → 400; `joao@email.com` → 409 |
| CA-M11 | POST /login: corpo ausente → 500 → 400; `' OR '1'='1` autenticava (200) → 401; corpo de erro no formato único (SEC-01 / ROB-01) | `POST /login` sem corpo → 400; email/senha `x' OR '1'='1` → 401; credencial do seed → 200 |
| CA-M12 | POST /pedidos: usuário inexistente, `quantidade` negativa, tipos errados ou estoque somado acima do disponível aceitos (201) ou 500 → 400, com rollback (ROB-02 / DAT-02) | `usuario_id:999` → 400; `quantidade:-5` → 400; nenhum pedido gravado nesses casos |
| CA-M13 | PUT /pedidos/:id/status: id inexistente → 200, corpo ausente → 500 → 404 / 400 (ROB-01 / ROB-02) | Com token: `PUT /pedidos/999/status {"status":"aprovado"}` → 404; sem corpo → 400 |
| CA-M14 | GET /pedidos, GET /pedidos/usuario/:id: item de produto apagado mantinha o id antigo → mesmas chaves, `produto_id: null` nesse item (DAT-02, exclusão de pai trata os filhos) | Leia `models/produto_model.py` (remoção trata `itens_pedido` na mesma transação) e `database/schema.py` (`ON DELETE SET NULL`) |
