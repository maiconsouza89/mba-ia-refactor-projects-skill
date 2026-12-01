# Critérios de aceite da Fase 3

Preenchido pelo orquestrador (Fase 3, Passo 3) e salvo em `<WORK>/criterios-aceite.md`. A Fase 3 só termina com todos os critérios ✓.

- **Estrutura:** copie as 9 linhas como estão. Troque `<raiz>` pela raiz de fontes do projeto.
- **Endpoints:** uma linha por endpoint do baseline (inclusive os `não chamada`, verificados pelo código).
- **Achados:** uma linha por achado da lista **consolidada** da Fase 2 (não só os escolhidos para o relatório), ordenada por severidade e `Prioridade`. Juntos, comprovam `Zero anti-patterns remaining`.
- **Mudanças de contrato:** vazia no Passo 3; preenchida no Passo 5 com as mudanças declaradas pelos blocos.

```
# CRITÉRIOS DE ACEITE — <projeto>

## Estrutura

| ID | Critério | Verificação |
|---|---|---|
| CA-01 | Estrutura de diretórios segue padrão MVC | Existem `config/`, `models/`, `controllers/`, `views/` (ou `routes/`) e `middlewares/` em `<raiz>`, cada um com ao menos um arquivo; cada arquivo tem um único papel (guidelines, "Camadas") |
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
| CA-E01 | <MÉTODO> <caminho> responde <status> com <chaves> | Linha E01 do smoke igual ao baseline (ou CA-M que a cubra) |

## Achados

| ID | Critério | Verificação |
|---|---|---|
| CA-F01 | [<SEVERIDADE>] <ID> — <nome> resolvido (<arquivo:linha original>) | Trecho de `Evidence` não existe mais no projeto; o código que o substituiu segue o padrão <ID> do playbook na camada <camada> e não apresenta nenhum sinal do <ID> em `anti-patterns.md` |

## Mudanças de contrato

| ID | Critério | Verificação |
|---|---|---|
| CA-M01 | <endpoint>: <antes> → <depois> (<ID do padrão>) | <chamada que comprova, ex.: sem token → 401; com token → 200> |
```
