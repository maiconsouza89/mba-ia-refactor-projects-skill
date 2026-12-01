# BASELINE

Start:    <comando de start> (cwd: <diretório>)
Env:      <ambiente reutilizado ou criado, e comando de instalação>
Port:     <porta>
Data:     <arquivos copiados para <WORK>/data-backup/, ou `nenhum (banco em memória)`>
Boot:     <OK | FALHA: últimas linhas relevantes de <WORK>/app.log>
Smoke:    <WORK>/smoke.sh — determinístico: <sim | não: motivo>

## Endpoints

Uma linha por endpoint registrado no código, na ordem do `smoke.sh`. `ID` é o mesmo da saída do script.

| ID | Método | Caminho | Origem | Status | Chaves | Obs |
|---|---|---|---|---|---|---|
| E01 | <GET> | <caminho> | <arquivo:linha> | <status> | <keys=...> | <— · destrutiva · não chamada: motivo · depende de Exx> |

Total: <n> endpoints | <c> chamados | <n-c> não chamados
