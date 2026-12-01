# Fase 1 — Regras

## Regras gerais

- Todo valor cita `arquivo:linha` e o trecho. Sem evidência: escreva `não identificado`.
- Não deduza pelo nome do repositório, das pastas ou pelo README. Confirme no código.
- Evidências em conflito: lockfile > manifesto > imports no código > README.
- Ignore: `.claude/ .git/ node_modules/ vendor/ venv/ .venv/ env/ __pycache__/ target/ bin/ obj/ .gradle/ .idea/ .vscode/ dist/ build/ out/ .next/ coverage/`, lockfiles, bancos (`*.db`, `*.sqlite*`), binários, imagens, `*.min.js`.

## 1. Inventário

1. Liste os arquivos: `git ls-files --cached --others --exclude-standard`. Fora de git: `find . -type f` com os filtros acima.
2. Classifique cada arquivo: `fonte`, `manifesto`, `config`, `docs`, `dados`, `gerado`.
3. Defina a linguagem pelo manifesto da raiz; sem manifesto, pela extensão mais frequente. Node.js: escreva `JavaScript (Node.js)` ou `TypeScript (Node.js)`.
4. Defina as extensões-fonte da linguagem. TS e JS contam juntos. Testes e scripts auxiliares são fonte. `*.sql` não é fonte.
5. Conte com este comando, trocando `<EXT>` por `'*.ext'` de cada extensão:

```bash
git ls-files --cached --others --exclude-standard -- <EXT> \
  | grep -vE '^(\.claude|node_modules|vendor|venv|\.venv|dist|build)/' \
  | while read -r f; do grep -q '[^[:space:]]' "$f" && echo "OK $f" || echo "EMPTY $f"; done
```

`N` = linhas `OK`. `E` = linhas `EMPTY`.

## 2. Stack

1. Framework: precisa estar no manifesto **e** criar o app/servidor no código. Mais de um framework web: vale o que cria o servidor no entry point; os outros vão para dependências.
2. Versão, nesta ordem: lockfile (busca pontual, sem ler inteiro) > versão fixa no manifesto > intervalo literal do manifesto > `(versão não fixada)`.
3. Dependências: só de runtime, na ordem do manifesto, sem versão, sem o framework. Exclua dev, test, lint e build. Nenhuma: `nenhuma além do framework`.

## 3. Banco

1. Engine: pelo driver ou URL de conexão. Registre se é arquivo, memória ou remoto.
2. Acesso: `SQL cru`, `ORM <nome>` ou `query builder <nome>`.
3. Tabelas: varra todos os fontes, `*.sql`, migrations e models.
   - Nome declarado (`CREATE TABLE`, nome de tabela no model/migration) vale como está.
   - Sem nome declarado: aplique a convenção do ORM.
   - Usada em query, sem definição: `<nome> (sem schema)`.
   - Liste na ordem de definição. Sem banco: `nenhuma`.

## 4. Arquitetura e domínio

1. Leia todos os arquivos-fonte do inventário inteiros.
2. Marque todos os papéis de cada arquivo:

| Papel | Sinal |
|---|---|
| Entry point | cria o app e inicia o servidor |
| Config | portas, chaves, URLs, flags |
| Rotas | URL + método HTTP |
| Controller | lê request, valida, monta response |
| Regra de negócio | cálculos, decisões, fluxos |
| Acesso a dados | queries, ORM, conexão |
| Schema / model | definição de tabela ou entidade |
| Seed / migração | dados iniciais, alteração de schema |
| Utilitário / serviço | helpers, integrações externas |

3. Classifique pela primeira linha que se aplica:

| Classificação | Critério |
|---|---|
| Monolítica (God Class) | uma única classe ou módulo concentra rotas, acesso a dados e regras de negócio |
| Monolítica | poucos arquivos, sem diretórios por camada, papéis misturados |
| Parcialmente em camadas | há diretórios por camada, mas uma camada faz o trabalho de outra |
| Em camadas (MVC ou similar) | cada camada em seu diretório, cada arquivo com um papel |

4. Justificativa: uma oração de até 80 caracteres que nomeia arquivos, diretórios ou a classe central reais.
5. Domínio: infira por tabelas/models > prefixos de rota > README.
   - Formato: `<tipo> API (<3 a 5 entidades>)`.
   - Entidades são substantivos de negócio, no idioma do código, com grafia correta.
   - Tabela filha entra pela entidade-mãe. Tabelas de suporte (logs, sessões, migrations) ficam fora.
