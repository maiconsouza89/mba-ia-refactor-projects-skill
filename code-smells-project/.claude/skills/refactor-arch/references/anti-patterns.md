# Fase 2 — Catálogo de anti-patterns

Cada seção `## <grupo>` é o escopo de um agente. O agente lê "Regras gerais" e a sua seção. Nada mais.

## Regras gerais

- **Agnóstico de tecnologia:** os sinais descrevem o problema, não a sintaxe. Traduza cada sinal para a linguagem e o framework do bloco `## Stack`.
- **Escopo:** analise só os arquivos `fonte` do inventário, lendo cada um inteiro. Busca textual acha candidatos, não confirma achados. Reporte só os IDs da sua seção.
- **Evidência:** todo achado cita `arquivo:linha` (ou `inicio-fim`) e o trecho literal, de até 2 linhas. Sem trecho, não reporte. Um achado por par (ID, arquivo), com todas as linhas onde o padrão ocorre.
- **Duplicidade:** o mesmo trecho não recebe dois IDs. Fique com o de maior severidade.

### Severidade

| Nível | Critério |
|---|---|
| CRITICAL | Falha grave de arquitetura ou segurança: expõe dados sensíveis, permite ataque ou viola completamente a separação de responsabilidades |
| HIGH | Forte violação de MVC ou SOLID que dificulta muito manutenção e testes |
| MEDIUM | Padronização, duplicação ou gargalo de performance moderado |
| LOW | Legibilidade e nomenclatura |

Use a severidade padrão do ID. Só a altere quando a linha `Ajuste` permitir.

### Formato de retorno

Responda somente com a lista de achados, sem introdução:

```
### [<SEVERIDADE>] <ID> — <Nome>
File: <arquivo>:<linhas>
Evidence: `<trecho literal>`
Description: <o que acontece, citando nomes reais do código>
Impact: <consequência concreta>
Recommendation: <transformação, nomeando a camada MVC de destino (model, view, controller, middleware ou config); para DEP-01, a API moderna>
```

Sem achados: `Nenhum achado em <grupo>.`

---

## A. Segurança

### SEC-01 — SQL Injection · CRITICAL

Entrada externa concatenada, interpolada ou formatada no texto de uma query.

- Valor do request ou de parâmetro unido à string SQL (`"... WHERE id = " + id`, interpolação, `format`).
- Query montada em partes com valores de entrada.
- Query ou filtro inteiro recebido do cliente e executado.

Não é achado: placeholders do driver com os valores em argumento separado; ORM sem SQL cru.

Ajuste: nenhum.

### SEC-02 — Hardcoded Credentials · CRITICAL

Chave, senha, token ou credencial escrita como literal no código.

- Literal atribuído a nome com `secret`, `key`, `token`, `password`, `senha`, `credential`.
- Literal com formato de chave de provedor (`sk_live_`, `AKIA`, `ghp_`, JWT `eyJ`) ou URL `user:pass@host`.
- Variável de ambiente lida com fallback literal secreto.

Ajuste: nenhum.

### SEC-03 — Insecure Password Storage · CRITICAL

Senha gravada de forma recuperável.

- Senha recebida gravada sem hash, ou comparada por igualdade com o valor do banco.
- Hash rápido sem salt (MD5, SHA-1, SHA-256) ou codificação (Base64) no lugar de hash.

Não é achado: bcrypt, argon2, scrypt ou PBKDF2.

Ajuste: nenhum.

### SEC-04 — Sensitive Data Exposure · HIGH

Dado sensível sai do sistema por response, log ou mensagem de erro.

- Serialização do usuário devolve senha ou hash.
- Log ou saída com senha, cartão, token ou chave.
- Mensagem de exceção, stack trace ou SQL devolvido ao cliente.

Ajuste: CRITICAL se expõe senha, cartão ou segredo de produção.

### SEC-05 — Missing Access Control · CRITICAL

Operação administrativa ou destrutiva sem autenticação ou autorização.

- Rota que apaga ou reseta dados em massa, ou executa SQL/comando recebido.
- Rotas de admin, relatórios, listagem de usuários ou troca de papel sem checagem de auth antes do handler.

Ajuste: HIGH se a rota só lê dados não sensíveis.

### SEC-06 — Insecure Runtime Configuration · HIGH

Aplicação sobe com configuração de desenvolvimento ou insegura fixa no código.

- Modo debug ligado no código, sobretudo com bind em `0.0.0.0`.
- CORS liberado para qualquer origem.
- `eval` ou desserialização insegura sobre dados externos.

Ajuste: MEDIUM se o único sinal for CORS aberto.

---

## B. Arquitetura (MVC / SOLID)

### ARC-01 — God Class / God Module · CRITICAL

Arquivo ou classe concentra várias camadas ou vários domínios. Sinais (2 ou mais):

- Define rotas **e** acessa o banco **e** contém regra de negócio.
- Cria a conexão ou o schema do banco **e** registra rotas.
- Atende 3 ou mais entidades de domínio.
- Mais de 300 linhas, ou função com mais de 80, misturando papéis.

Reporte o intervalo do arquivo ou da classe e liste as responsabilidades, cada uma com uma linha de exemplo.

Ajuste: HIGH se mistura papéis de um só domínio em menos de 150 linhas.

### ARC-02 — Business Logic in Controller · HIGH

O handler HTTP decide regras de domínio em vez de delegar.

- Cálculo de valor (total, desconto, frete, receita) ou aprovação de pagamento no handler.
- Mudança de estado com regra (status, baixa de estoque, atraso).
- Orquestração de várias entidades ou efeitos colaterais inline (envio de e-mail, notificação) no handler.

Não é achado: ler o request, validar formato, chamar o model, montar o response.

Ajuste: MEDIUM se a regra tem até 5 linhas e é usada em um só lugar.

### ARC-03 — Data Access Outside Model · HIGH

Rota, controller ou utilitário executa query ou abre conexão diretamente.

- Chamada de driver, ORM ou query builder dentro do handler HTTP.
- Controller importa o módulo de conexão ou a sessão do banco.

Ajuste: MEDIUM se usa ORM e a rota só busca um registro por id.

### ARC-04 — Global Mutable State · HIGH

Dado compartilhado entre requisições em variável global, de módulo ou estática alterada em runtime.

- Variável de módulo ou campo estático reatribuído ou mutado dentro de função (cache, contadores, totais).
- Conexão única de banco em global, compartilhada entre requisições sem ciclo de vida.

Não é achado: constantes, instância do framework ou do ORM criada na inicialização, loggers.

Ajuste: MEDIUM se a variável só é lida após a inicialização.

### ARC-05 — Tight Coupling (no Dependency Injection) · HIGH

Componentes criam ou importam suas dependências concretas, sem ponto de troca.

- Classe cria conexão ou cliente externo no construtor.
- Controller ou serviço instancia e-mail, pagamento ou banco dentro da função.
- Import circular ou import dentro de função para contornar a ordem de carga.

Ajuste: MEDIUM em projeto com menos de 5 arquivos-fonte.

### ARC-06 — Scattered Configuration · MEDIUM

Porta, host, URL, caminho do banco ou flags fixos no código, sem módulo de configuração.

- Literais de ambiente no entry point ou no módulo de banco (`5000`, `'loja.db'`).
- Nenhuma leitura de variável de ambiente no projeto.

Não é achado: segredos (são SEC-02).

Ajuste: LOW se há um único literal, no entry point.

---

## C. Dados e performance

### DAT-01 — N+1 Query / In-Memory Filtering · MEDIUM

Acesso ao banco ineficiente.

- Query dentro de laço sobre o resultado de outra query (reporte a linha do laço e a da query).
- Tabela inteira carregada para filtrar, contar ou somar no código, onde `WHERE`, `COUNT` ou `GROUP BY` resolveriam.

Ajuste: HIGH se há laço dentro de laço com query.

### DAT-02 — Missing Transaction · HIGH

Operações que precisam ser atômicas rodam soltas.

- Vários `INSERT`/`UPDATE` relacionados (pedido + itens + estoque) sem transação única com rollback.
- Checagem e escrita separadas sem lock (verifica estoque, depois baixa).
- `DELETE` de registro-pai sem tratar os filhos.

Ajuste: MEDIUM se o único sinal for ausência de `FOREIGN KEY`.

### DAT-03 — Callback Hell · MEDIUM

Fluxo assíncrono em callbacks aninhados, onde a linguagem oferece promise, future ou async/await.

- 3 ou mais níveis de callback no mesmo handler.
- Contador manual para saber quando terminou.
- Erro do callback ignorado.

Ajuste: HIGH se há caminho em que o response nunca é enviado ou é enviado duas vezes.

---

## D. Robustez e validação

### ROB-01 — Poor Error Handling · MEDIUM

Erros engolidos, genéricos ou tratados rota a rota.

- Captura genérica que só imprime ou ignora; erro retornado e descartado.
- Nenhum handler global de erro (error handler, middleware de erro); formato de erro diferente entre rotas.
- Erro de validação respondido com 500, ou falha respondida com 200.

Ajuste: HIGH se o erro engolido esconde falha de escrita no banco ou de pagamento.

### ROB-02 — Missing Input Validation · MEDIUM

O handler usa dados do request sem validar presença, tipo, formato ou intervalo.

- Campo do request usado direto em query ou cálculo.
- Preço, quantidade ou id sem checagem de tipo e de valores negativos.
- Status, tipo ou role aceitos sem lista de valores válidos.

Ajuste: HIGH se a entrada define permissão ou valor financeiro.

---

## E. Qualidade de código

### QUA-01 — Duplicated Code · MEDIUM

Mesmo bloco de 5 linhas ou mais, ou a mesma sequência de passos, em 2 ou mais lugares (mapeamento linha→objeto, validação, cálculo). Reporte todas as ocorrências no mesmo achado.

Ajuste: LOW se o bloco tem menos de 5 linhas.

### QUA-02 — Magic Numbers / Strings · LOW

Literais de regra de negócio sem nome: `* 0.9`, `> 1000`, prazos, status como `'pendente'` ou `'admin'` comparados em vários pontos.

Não é achado: `0`, `1`, índices, status HTTP, porta (é ARC-06).

Ajuste: nenhum.

### QUA-03 — Poor Naming · LOW

Nomes que não revelam intenção: `u`, `p`, `cc`, `data`, `result`, `temp`, `cursor2`, nomes que mentem sobre o que a função faz, mistura de idiomas ou convenções.

Ajuste: nenhum.

### QUA-04 — Print Logging · LOW

Diagnóstico com `print`, `console.log` ou equivalente, sem logger e sem nível, em código de aplicação.

Ajuste: nenhum. Com dado sensível, reporte como SEC-04.

---

## F. APIs deprecated

### DEP-01 — Deprecated API · MEDIUM

Uso de API da linguagem, do framework ou de uma dependência que está deprecated ou foi removida na versão do projeto ou na próxima versão principal.

1. Leia as versões do runtime, do framework e das dependências no manifesto ou no lockfile.
2. Para cada símbolo importado e usado nos fontes, verifique se está deprecated: marcador no código da dependência instalada (`@deprecated`, `@Deprecated`, `[Obsolete]`, `DeprecationWarning`), changelog ou guia de migração, ou conhecimento firme com a versão.
3. Confirme pelo import que o símbolo é da biblioteca, não um homônimo.
4. Em `Description`, cite a versão instalada e a que depreciou ou removeu. Em `Recommendation`, a API moderna.

Exemplos (não é lista fechada):

| Stack | Obsoleta | Moderna |
|---|---|---|
| Python 3.12 | `datetime.utcnow()` | `datetime.now(timezone.utc)` |
| SQLAlchemy 2.0 | `Model.query.get(id)`, `Model.query.filter(...)` | `db.session.get(Model, id)`, `db.session.execute(db.select(Model).where(...))` |
| Flask 2.3 | `@app.before_first_request` | inicializar em `create_app()` |
| Node.js | `new Buffer(x)`, `url.parse()` | `Buffer.from(x)`, `new URL()` |
| Express 5 | `res.send(status)`, `res.json(status, obj)`, `req.param()` | `res.sendStatus()`, `res.status(s).json(obj)`, `req.params`/`req.query`/`req.body` |
| Express 4.16+ | pacote `body-parser` | `express.json()` |
| Java 9+ | `new Integer(x)` | `Integer.valueOf(x)` |
| Go 1.16+ | `ioutil.ReadFile` | `os.ReadFile` |

Ajuste: HIGH se a API já foi removida na versão instalada ou permitida pelo manifesto. LOW se é só convenção de sintaxe (`var`, `typing.List`).

---

## Índice

Lido pelo orquestrador na seleção (Fase 2, Passo 3). `Prioridade` ordena os IDs pelo impacto na migração para MVC (1 = maior).

Severidade padrão: 5 CRITICAL, 7 HIGH, 7 MEDIUM, 3 LOW (22 IDs).

| Prioridade | ID | Nome | Severidade padrão | Grupo |
|---|---|---|---|---|
| 1 | ARC-01 | God Class / God Module | CRITICAL | B |
| 2 | ARC-03 | Data Access Outside Model | HIGH | B |
| 3 | ARC-02 | Business Logic in Controller | HIGH | B |
| 4 | ARC-05 | Tight Coupling | HIGH | B |
| 5 | ARC-04 | Global Mutable State | HIGH | B |
| 6 | DAT-02 | Missing Transaction | HIGH | C |
| 7 | SEC-01 | SQL Injection | CRITICAL | A |
| 8 | SEC-05 | Missing Access Control | CRITICAL | A |
| 9 | SEC-02 | Hardcoded Credentials | CRITICAL | A |
| 10 | SEC-03 | Insecure Password Storage | CRITICAL | A |
| 11 | SEC-04 | Sensitive Data Exposure | HIGH | A |
| 12 | ROB-01 | Poor Error Handling | MEDIUM | D |
| 13 | ARC-06 | Scattered Configuration | MEDIUM | B |
| 14 | DAT-03 | Callback Hell | MEDIUM | C |
| 15 | ROB-02 | Missing Input Validation | MEDIUM | D |
| 16 | QUA-01 | Duplicated Code | MEDIUM | E |
| 17 | DAT-01 | N+1 Query / In-Memory Filtering | MEDIUM | C |
| 18 | SEC-06 | Insecure Runtime Configuration | HIGH | A |
| 19 | DEP-01 | Deprecated API | MEDIUM | F |
| 20 | QUA-02 | Magic Numbers / Strings | LOW | E |
| 21 | QUA-04 | Print Logging | LOW | E |
| 22 | QUA-03 | Poor Naming | LOW | E |
