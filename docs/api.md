# API REST (`http://127.0.0.1:8000/api/`)
Todos os recursos aceitam `?search=` e `?ordering=`. Erros: `400` validação (`{campo: [msgs]}` ou `{detail}`),
`403` token inválido, `404`, `409` estado incompatível/vínculo, `5xx`.

| Recurso | Métodos | Extras |
|---|---|---|
| `companhias/` | CRUD | `POST {id}/folha/ {competencia:"AAAA-MM"}` paga a folha; `GET {id}/folha/` resumo |
| `rotas/` | CRUD | `?ativa=true` |
| `movimentos/` | leitura | `?tipo=` |
| `passageiros/` | CRUD | `GET {id}/historico/`; `?pcd=true` |
| `funcionarios/` | leitura | `?categoria=MOTORISTA\|ATENDENTE`, `?ativo=` |
| `motoristas/`, `atendentes/` | CRUD | `?ativo=` |
| `onibus/` | CRUD | `?tipo=`, `?ativo=`, `?disponivel=true` |
| `viagens/` | CRUD | `?status=`, `?tipo=`; `POST {id}/iniciar|concluir|cancelar/`; `GET {id}/passagens/`; `POST {id}/vender-passagem/ {passageiro, assento?}` |
| `passagens/` | listar/ver/criar | `POST {viagem, passageiro, assento?}`; `POST {id}/cancelar/` |
| `dashboard/` | GET | indicadores |
| `saude/` | GET | verificação do backend (sem token) |

Com `API_TOKEN` definido no ambiente do backend, envie `X-API-Token: <token>`.
