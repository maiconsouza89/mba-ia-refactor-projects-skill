---
name: refactor-arch
description: Analisa, audita e refatora um projeto backend para o padrão MVC, em qualquer linguagem ou framework. Executa em 3 fases sequenciais (Análise, Auditoria, Refatoração).
disable-model-invocation: true
---

# refactor-arch

| Fase | Entrega |
|---|---|
| 1 — Análise | Resumo impresso |
| 2 — Auditoria | Relatório impresso + confirmação do usuário |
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

Em seguida, no mesmo turno e sem pedir confirmação, inicie a Fase 2.

## Fase 2 — Auditoria

Não crie nem altere arquivos do projeto. Não audite o código você mesmo: os subagents auditam, você consolida.

### Passo 1 — Auditar

Lance 6 subagents `Explore` ("very thorough") em paralelo, na mesma mensagem, um por grupo de `<SKILL>/references/anti-patterns.md`:

| Subagent | `<GRUPO>` |
|---|---|
| seguranca | `A. Segurança` |
| arquitetura | `B. Arquitetura (MVC / SOLID)` |
| dados | `C. Dados e performance` |
| robustez | `D. Robustez e validação` |
| qualidade | `E. Qualidade de código` |
| deprecated | `F. APIs deprecated` |

Prompt de cada um:

```
Projeto: <PROJETO>
1. Leia <SKILL>/references/anti-patterns.md: "Regras gerais" e a seção "<GRUPO>".
2. Aplique cada ID da seção aos arquivos `fonte` da lista abaixo. Leia cada um inteiro.
3. Responda somente no "Formato de retorno" das Regras gerais.

## Arquivos
<bloco ## Arquivos do retorno do inventário da Fase 1>

## Stack
<retorno completo do subagent stack da Fase 1>
```

Não acrescente ao prompt nada que você saiba ou suponha sobre o projeto. Aguarde os 6 retornos.

### Passo 2 — Consolidar

1. Valide cada achado. Reenvie ao subagent com `SendMessage` quando:
   - faltar `File` com `arquivo:linha` ou `Evidence`;
   - o trecho de `Evidence` não existir no arquivo citado (confira com `grep -nF` no arquivo, sem lê-lo inteiro);
   - o ID não pertencer ao grupo do subagent;
   - a severidade diferir da padrão sem uma `Ajuste` do ID que a justifique.
2. Mesmo trecho (`arquivo:linha`) reportado por grupos diferentes: fique com o de maior severidade; empate, com o mais específico.
3. Linhas de código: some `wc -l` dos arquivos `fonte` do inventário.

### Passo 3 — Selecionar por impacto arquitetural

O relatório traz só os achados que mais pesam na migração para MVC, não a lista completa. Leia a seção "Índice" de `<SKILL>/references/anti-patterns.md`: a coluna `Prioridade` ordena os IDs por impacto arquitetural (1 = maior).

1. Separe a lista consolidada em três faixas pela severidade final: CRITICAL/HIGH, MEDIUM, LOW.
2. Em cada faixa, ordene por `Prioridade`. Empate: o achado que cita mais linhas ou ocorrências em `File`; persistindo, por arquivo e linha.
3. Escolha, nessa ordem, até a cota da faixa. Não repita um ID enquanto houver na faixa um ID ainda não escolhido.

   | Faixa | Cota |
   |---|---|
   | CRITICAL / HIGH | 3 (mínimo 1) |
   | MEDIUM | 2 |
   | LOW | 2 |

4. Havendo achado DEP-01 e nenhum escolhido, inclua o DEP-01 de maior severidade na faixa dele, numa vaga livre ou no lugar do último escolhido: o relatório sempre mostra a detecção de APIs deprecated quando ela existe.
5. Faixa abaixo da cota: reenvie aos subagents com `SendMessage`, pedindo achados adicionais daquela severidade nos IDs do grupo, com as mesmas regras de evidência; valide-os como no Passo 2 e repita a escolha. Se ainda faltar, siga com o que houver. Nunca altere a severidade de um achado para preencher cota.
6. Ordene os escolhidos: CRITICAL → HIGH → MEDIUM → LOW; dentro da severidade, por `Prioridade`.
7. Preencha `<SKILL>/templates/auditoria.md` somente com os escolhidos. Em `Description`, inclua o trecho de `Evidence` entre crases. Em `Recommendation`, nomeie a camada MVC de destino.
8. Guarde a lista escolhida, com os IDs: a Fase 3 parte dela.

### Passo 4 — Imprimir e parar

Imprima somente o bloco preenchido de `auditoria.md`, terminando na pergunta `Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]`. Nada depois.

Encerre o turno. Não inicie a Fase 3 nem execute outra ferramenta até o usuário responder:
- `y`: siga para a Fase 3.
- `n`: encerre a skill.
- outra resposta: repita a pergunta.

## Fase 3 — Refatoração

Em construção.
