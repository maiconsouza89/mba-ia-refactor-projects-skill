---
name: refactor-arch
description: Analisa, audita e refatora um projeto backend para o padrão MVC, em qualquer linguagem ou framework. Executa em 3 fases sequenciais (Análise, Auditoria, Refatoração).
disable-model-invocation: true
---

# refactor-arch

| Fase | Entrega |
|---|---|
| 1 — Análise | Resumo impresso |
| 2 — Auditoria | Em construção |
| 3 — Refatoração | Em construção |

Alvo: o projeto no diretório atual (`<PROJETO>`). Ignore `.claude/`. `<SKILL>` = diretório base desta skill.

## Fase 1 — Análise

Não crie nem altere arquivos do projeto. Não leia o código você mesmo: os subagents leem, você consolida.

### Passo 1 — Inventário

Lance 1 subagent `Explore` ("very thorough") com o prompt padrão, `<SEÇÃO>` = `1. Inventário`, `<TEMPLATE>` = `inventario.md`. Aguarde o retorno.

### Passo 2 — Stack, banco e arquitetura

Lance 3 subagents `Explore` ("very thorough") em paralelo, na mesma mensagem, com o prompt padrão + o bloco `## Arquivos` e `## Contagem` do retorno do Passo 1:

| Subagent | `<SEÇÃO>` | `<TEMPLATE>` |
|---|---|---|
| stack | `2. Stack` | `stack.md` |
| banco | `3. Banco` | `banco.md` |
| arquitetura | `4. Arquitetura e domínio` | `arquitetura.md` |

### Prompt padrão

```
Projeto: <PROJETO>
1. Leia <SKILL>/references/project-analysis.md: "Regras gerais" e a seção "<SEÇÃO>".
2. Execute essa seção sobre o projeto. Leia cada arquivo necessário inteiro.
3. Responda somente com <SKILL>/templates/<TEMPLATE> preenchido.
```

Não acrescente ao prompt nada que você saiba ou suponha sobre o projeto.

### Passo 3 — Consolidar

1. Rejeite campo sem `arquivo:linha`, `não identificado` ou divergência entre retornos: reenvie a pergunta ao subagent com `SendMessage`.
2. Preencha `<SKILL>/templates/resumo.md` com os retornos.
3. Guarde os quatro retornos: a Fase 2 parte deles.

### Passo 4 — Imprimir

Imprima somente o bloco preenchido de `resumo.md`. Nada antes, nada depois.

## Fase 2 — Auditoria

Em construção.

## Fase 3 — Refatoração

Em construção.
