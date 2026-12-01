# Relatório da Fase 2

Rótulos em inglês, valores em português, colunas alinhadas.

| Campo | Regra |
|---|---|
| Project | Nome da pasta raiz do projeto |
| Stack | `<Language> + <Framework>` da Fase 1 |
| Files | `<N> analyzed` da Fase 1; `~<L> lines of code` somando as linhas dos arquivos-fonte |
| Summary | Contagem dos findings selecionados por severidade; severidade sem finding aparece com `0` |
| Findings | Só os selecionados por impacto arquitetural (Fase 2, Passo 3). Ordem: CRITICAL → HIGH → MEDIUM → LOW; dentro da mesma severidade, por `Prioridade` do Índice |
| ID | ID do anti-pattern em `references/anti-patterns.md` (ex.: `ARC-01`), no cabeçalho do finding |
| Recommendation | Transformação a aplicar, nomeando a camada MVC de destino (model, view, controller, middleware ou config) |
| File | `<arquivo>:<linha>` ou `<arquivo>:<início>-<fim>` |
| Total | Soma dos findings; igual à soma do Summary |

Repita o bloco `### [<SEVERIDADE>] <ID> — ...` para cada finding.

```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: <nome-do-projeto>
Stack:   <linguagem> + <framework>
Files:   <N> analyzed | ~<L> lines of code

## Summary
CRITICAL: <n> | HIGH: <n> | MEDIUM: <n> | LOW: <n>

## Findings

### [<SEVERIDADE>] <ID> — <nome do anti-pattern>
File: <arquivo>:<linha ou início-fim>
Description: <o que foi encontrado, com evidência concreta>
Impact: <consequência para manutenção, segurança ou testes>
Recommendation: <ação de refatoração proposta>

================================
Total: <T> findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```
