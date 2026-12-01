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
| 3 — Refatoração | Código refatorado em MVC + critérios de aceite validados + relatório impresso |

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
8. Guarde a lista escolhida e a lista consolidada do Passo 2, com os IDs: a Fase 3 parte delas.

### Passo 4 — Imprimir e parar

Imprima somente o bloco preenchido de `auditoria.md`, terminando na pergunta `Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]`. Nada depois.

Encerre o turno. Não inicie a Fase 3 nem execute outra ferramenta até o usuário responder:
- `y`: siga para a Fase 3.
- `n`: encerre a skill.
- outra resposta: repita a pergunta.

## Fase 3 — Refatoração

Só começa após `y` na pergunta da Fase 2. Não altere código você mesmo: os subagents implementam e validam; você prepara, cria os critérios de aceite, confere os retornos e decide quando terminou. Não faça commit.

Referências: `<SKILL>/references/architecture-guidelines.md` (arquitetura-alvo) e `<SKILL>/references/refactoring-playbook.md` (protocolo e transformações).

### Passo 1 — Preparar

1. `<WORK>` = um diretório novo fora do projeto: dentro do scratchpad da sessão, se houver; senão `/tmp/refactor-arch-<nome-do-projeto>`. Crie-o.
2. Registre `git status --short` do projeto. Árvore suja: siga, mas cite no relatório final que havia alterações prévias.

### Passo 2 — Baseline

Lance 1 subagent `general-purpose`:

```
Projeto: <PROJETO>
Trabalho: <WORK>
1. Leia <SKILL>/references/refactoring-playbook.md: "Execução da aplicação" e "R0 — Baseline".
2. Execute o R0 sobre o projeto. Não altere nenhum arquivo do projeto; crie arquivos só em <WORK> (e o ambiente isolado, se não existir).
3. Responda somente com <SKILL>/templates/baseline.md preenchido.

## Arquivos
<bloco ## Arquivos do retorno do inventário da Fase 1>

## Stack
<retorno completo do subagent stack da Fase 1>
```

Confira o retorno:
- `Boot: FALHA` → imprima `Phase 3 aborted: application does not boot before refactoring.` seguido do trecho do log, e encerre a skill. Sem baseline não há como garantir que nada quebrou.
- Endpoint do código ausente da tabela, ou `Smoke` não determinístico → reenvie com `SendMessage`.
- Confirme que `<WORK>/smoke.sh` e `<WORK>/baseline.txt` existem e que o número de linhas do baseline bate com os endpoints chamados.

### Passo 3 — Criar os critérios de aceite

Preencha `<SKILL>/templates/criterios-aceite.md` com:
- as 9 linhas de Estrutura, como estão;
- uma linha CA-E por endpoint do baseline;
- uma linha CA-F por achado da lista **consolidada** da Fase 2 (todos, não só os escolhidos para o relatório).

Salve o bloco preenchido em `<WORK>/criterios-aceite.md`. Imprima-o e siga, sem pedir confirmação.

### Passo 4 — Implementar

Lance os blocos **em sequência**, um subagent `general-purpose` por bloco, aguardando cada retorno antes do próximo (todos editam o mesmo código). Todo subagent de implementação roda com Opus 5.5 em esforço médio: `model: "opus"`, `effort: "medium"`.

| Bloco | Nome | Etapas do playbook |
|---|---|---|
| 1 | Config e banco | E1, E2 |
| 2 | Models e regras de negócio | E3, E4 |
| 3 | Controllers, views e middlewares | E5, E6, E7 |
| 4 | Entry point e limpeza | E8 |
| 5 | Correções locais | E9 |

Classificação `Em camadas` na Fase 1: lance só os blocos que têm achados. Bloco sem achados e sem trabalho estrutural (ex.: bloco 5 sem achados E9): pule.

Achados de um bloco: todos os achados da lista **consolidada** da Fase 2 cujo ID tem, na coluna `Etapa` do Índice do playbook, uma etapa do bloco. ARC-01 vai para todos os blocos 1–4.

Prompt de cada bloco:

```
Projeto: <PROJETO>
Trabalho: <WORK>
1. Leia <SKILL>/references/architecture-guidelines.md inteiro.
2. Leia <SKILL>/references/refactoring-playbook.md: "Regras gerais", "Notação dos exemplos", "Execução da aplicação", "Protocolo de refatoração segura", "Ordem de aplicação" e os padrões dos IDs dos achados abaixo.
3. Execute as etapas <ETAPAS> sobre o projeto. Aplique o padrão de cada achado abaixo: todos precisam ficar resolvidos (são critérios CA-F). Corrija também outras ocorrências do mesmo ID no código que você tocar.
4. Valide conforme o R1, com <WORK>/smoke.sh contra <WORK>/baseline.txt. Só termine com boot OK e smoke idêntico ou com divergências que sejam mudanças permitidas.
5. Responda somente com <SKILL>/templates/etapa.md preenchido.

## Arquitetura (Fase 1)
<retorno completo do subagent arquitetura da Fase 1>

## Stack
<retorno completo do subagent stack da Fase 1>

## Baseline
<retorno do Passo 2>

## Critérios de aceite
Leia <WORK>/criterios-aceite.md. Seu bloco não pode quebrar nenhum critério já atendido.

## Achados deste bloco
<achados do bloco, no formato da Fase 2>

## Blocos anteriores
<seções "Arquivos", "Mudanças de contrato" e "Pendências" dos retornos anteriores; no bloco 1: nenhum>
```

Não acrescente ao prompt nada que você saiba ou suponha sobre o projeto.

Confira cada retorno antes do próximo bloco:
1. `git status --short` do projeto deve bater com a tabela `Arquivos`.
2. `Status: FALHA`, boot com falha, divergência de smoke não explicada, ou mudança de contrato fora da lista permitida das guidelines → reenvie ao mesmo subagent com `SendMessage`, citando o problema. Até 2 reenvios; persistindo, siga para o Passo 5: a validação vai registrar a falha.
3. `Pendências` destinadas a um bloco seguinte entram no prompt daquele bloco.

### Passo 5 — Validar

1. Acrescente a `<WORK>/criterios-aceite.md` uma linha CA-M por mudança de contrato declarada pelos blocos.
2. Lance 1 subagent `general-purpose` **novo** (não um que implementou):

```
Projeto: <PROJETO>
Trabalho: <WORK>
1. Leia <SKILL>/references/architecture-guidelines.md: "Regra de dependência", "Contrato público" e "Checklist de conformidade".
2. Leia <SKILL>/references/refactoring-playbook.md: "Execução da aplicação" e "R3 — Validação final".
3. Verifique cada critério de <WORK>/criterios-aceite.md executando a "Verificação" da linha: rode os comandos, leia os arquivos. Não altere nenhum arquivo do projeto.
4. Responda somente com <SKILL>/templates/validacao.md preenchido.
```

### Passo 6 — Corrigir até passar

1. Confira a validação: todo ✓ tem evidência concreta; senão, reenvie ao validador com `SendMessage`.
2. Algum ✗ → lance 1 subagent `general-purpose` de correção (`model: "opus"`, `effort: "medium"`, como os de implementação) com o prompt de bloco, trocando o item 3 por `Corrija os critérios abaixo` e a seção `## Achados deste bloco` por `## Critérios reprovados` com as linhas ✗ e suas evidências.
3. Após a correção, peça ao validador, com `SendMessage`, que reverifique **todos** os critérios (uma correção pode quebrar outro).
4. Repita até todos ✓, no máximo 3 ciclos.

Nunca edite `<WORK>/baseline.txt` ou os critérios para que passem, e nunca marque ✓ sem evidência.

### Passo 7 — Imprimir e encerrar

1. Gere a árvore da raiz de fontes (`git ls-files --cached --others --exclude-standard`, sem os ignorados).
2. Preencha `<SKILL>/templates/refatoracao.md` com a última validação, agrupando os critérios nas 3 linhas de `Validation` conforme o template.
3. Imprima somente o bloco preenchido. Nada depois.

A tarefa termina aqui: com `REFACTORING COMPLETE` se todos os critérios estão ✓, ou `REFACTORING INCOMPLETE` com a seção `Pending` após o terceiro ciclo.
