# Fase 2 — Auditoria

Relatório impresso: os 7 achados selecionados por impacto arquitetural. A lista consolidada completa (40 achados) está em `achados-consolidados.md`.

```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask
Files:   4 analyzed | ~780 lines of code

## Summary
CRITICAL: 1 | HIGH: 2 | MEDIUM: 2 | LOW: 2

## Findings

### [CRITICAL] ARC-01 — God Class / God Module
File: models.py:1-314
Description: Com 314 linhas, `models.py` atende quatro áreas de domínio e concentra várias responsabilidades: acesso a dados de produtos, de usuários e autenticação, pedidos com orquestração de estoque, relatório financeiro com regra de desconto e mapeamento de linha para dicionário repetido em cada função. Evidência: `def get_todos_produtos():` (models.py:4) / `def criar_pedido(usuario_id, itens):` (models.py:133).
Impact: Qualquer mudança em produto, usuário, pedido ou relatório mexe no mesmo arquivo. Não dá para testar ou trocar a persistência de um domínio sem afetar os outros, e a regra de negócio (desconto, total) fica presa ao SQL.
Recommendation: Dividir em um model por entidade (`models/produto.py`, `models/usuario.py`, `models/pedido.py`), cada um com seu acesso a dados e um único serializador. Mover o cálculo de total, a baixa de estoque e a regra de desconto do relatório para um model de domínio (ou serviço), chamado pelo controller.

### [HIGH] ARC-03 — Data Access Outside Model
File: app.py:4, 49-55, 66-69
Description: Os handlers HTTP `reset_database` e `executar_query`, definidos no entry point, importam `get_db`, abrem um cursor e executam `DELETE` em `itens_pedido`, `pedidos`, `produtos` e `usuarios`; `executar_query` ainda executa direto o SQL recebido no corpo da requisição, sem passar pelo model. Evidência: `cursor.execute("DELETE FROM itens_pedido")` (app.py:51) / `cursor.execute(query)` (app.py:69).
Impact: A persistência fica espalhada entre a rota e o model. Uma troca de banco ou de esquema exige mexer no entry point, e a rota não pode ser testada sem um SQLite real.
Recommendation: Criar funções no model (por exemplo, `resetar_base()`) e fazer um controller administrativo chamá-las. Remover o import de `database` do entry point.

### [HIGH] ARC-02 — Business Logic in Controller
File: controllers.py:208-210, 247-250
Description: O handler `criar_pedido` orquestra inline três efeitos colaterais de negócio após criar o pedido (e-mail, SMS e push), e `atualizar_status_pedido` decide, conforme `novo_status`, as ações "Preparar envio" e "Devolver estoque" — esta última só é anunciada, nunca executada. Evidência: `print("ENVIANDO EMAIL: Pedido " + str(resultado["pedido_id"]) + " criado para usuario " + str(usuario_id))` (controllers.py:208) / `if novo_status == "aprovado":` (controllers.py:247).
Impact: A regra de transição de status e as notificações ficam presas à camada HTTP, sem reaproveitamento por um job ou outra rota, e o cancelamento não devolve estoque, gerando inconsistência de dados.
Recommendation: Mover a orquestração para um model de domínio / serviço de pedidos (`criar()` e `alterar_status()`), que executa a regra de transição, a devolução de estoque e as notificações por um notificador injetado. O controller só lê o request, chama o serviço e monta o response.

### [MEDIUM] ARC-05 — Tight Coupling (no Dependency Injection)
File: controllers.py:2, 7, 16, 56, 92, 105, 123, 130, 138, 160, 176, 203, 224, 232, 245, 259
Description: Os handlers chamam direto as funções do módulo concreto `models`, sem receber dependências e sem um ponto de troca como serviço ou repositório injetado; as notificações também ficam fixas no código. Evidência: `import models` (controllers.py:2) / `resultado = models.criar_pedido(usuario_id, itens)` (controllers.py:203). Severidade reduzida a MEDIUM porque o projeto tem 4 arquivos-fonte.
Impact: Testar um controller exige banco real ou monkeypatch do módulo, e não é possível trocar a implementação de persistência ou de notificação.
Recommendation: Registrar os controllers como Blueprints criados por uma factory que recebe os models/serviços, concentrando a instanciação concreta em `create_app()` (config).

### [MEDIUM] DAT-02 — Missing Transaction
File: database.py:37-53
Description: O schema criado em `get_db` declara `pedidos.usuario_id` (39), `itens_pedido.pedido_id` (48) e `itens_pedido.produto_id` (49) sem `FOREIGN KEY`/`REFERENCES` e não ativa `PRAGMA foreign_keys = ON`. Evidência: `usuario_id INTEGER,` / `pedido_id INTEGER,`.
Impact: O banco aceita pedidos de usuários inexistentes e itens que apontam para produtos ou pedidos apagados; a integridade referencial fica toda por conta do código.
Recommendation: No model/config (script de schema), declarar `FOREIGN KEY ... REFERENCES` com a política `ON DELETE` desejada e ativar `PRAGMA foreign_keys = ON` na abertura da conexão.

### [LOW] QUA-02 — Magic Numbers / Strings
File: models.py:122, 150, 196, 228, 247, 250, 253, 257-262
Description: Em `relatorio_vendas`, as faixas de desconto (`10000`/`0.1`, `5000`/`0.05`, `1000`/`0.02`) são literais sem nome. Os status de pedido (`'pendente'`, `'aprovado'`, `'cancelado'`), o papel default `"cliente"` e `"Desconhecido"` também são literais repetidos. Evidência: `if faturamento > 10000:` / `desconto = faturamento * 0.1`.
Impact: Mudar uma faixa de desconto ou o nome de um status obriga a caçar literais espalhados (os mesmos status aparecem em controllers.py); um erro de digitação passa sem aviso e quebra contagens e filtros.
Recommendation: No model, definir constantes ou enums (`StatusPedido`, `Papel`) e uma tabela nomeada de faixas de desconto (`FAIXAS_DESCONTO`), reutilizadas por model e controller.

### [LOW] QUA-04 — Print Logging
File: controllers.py:8, 11, 57, 61, 106, 161, 179, 182, 208-210, 219, 248, 250
Description: O diagnóstico e os eventos de negócio saem por `print`, sem logger e sem nível: erros, operações CRUD, criação de usuário e login com email, "envio" de email/SMS/push e notificações de status. Evidência: `print("ERRO: " + str(e))` / `print("Login falhou: " + email)`.
Impact: Não dá para filtrar por severidade, desligar em produção ou enviar para um agregador; erros saem em stdout iguais a mensagens informativas, e emails de usuários ficam em stdout.
Recommendation: Usar `logging` (`logger = logging.getLogger(__name__)`) com níveis, configurado na config. Mover as notificações simuladas para um serviço de notificação chamado pelo controller.

================================
Total: 7 findings
================================
```
