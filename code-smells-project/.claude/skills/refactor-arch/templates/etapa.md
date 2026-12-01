# BLOCO <n> — <nome do bloco>

Status: <OK | FALHA: motivo>
Etapas: <E1, E2>

## Arquivos

| Ação | Arquivo | Camada | Origem |
|---|---|---|---|
| <criado · alterado · movido · removido> | <caminho> | <config · database · model · service · controller · view · middleware · entry point> | <arquivo:linha de onde o código veio, ou —> |

## Padrões aplicados

| ID | Local novo | Achado de origem |
|---|---|---|
| <ARC-06> | <arquivo:linha> | <arquivo:linha do achado, ou `ocorrência adicional`> |

## Mudanças de contrato

Só as permitidas em `architecture-guidelines.md`. Nenhuma: `nenhuma`.

| Endpoint | Antes | Depois | Padrão | Como verificar |
|---|---|---|---|---|
| <MÉTODO caminho> | <status/chaves> | <status/chaves> | <SEC-05> | <chamada que comprova> |

## Validação

Boot:  <OK | FALHA: trecho do log>
Smoke: <idêntico ao baseline | divergências: <IDs>, cada uma explicada em "Mudanças de contrato">

## Pendências

<nenhuma | item que ficou para outro bloco, com motivo>
