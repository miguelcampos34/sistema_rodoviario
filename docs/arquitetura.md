# Arquitetura

```
Tkinter (frontend)  ──HTTP/JSON──▶  Django REST Framework  ──▶  Serviços/Modelos  ──▶  SQLite
 telas → services/api_client         views/serializers          regras + full_clean
```

## Backend (`backend/`)
- `common/`: regras puras (`regras.py`, sem Django), validadores, exceções de negócio, `ModeloBase`
  (chama `full_clean()` em todo `save()`, valendo também fora da API), handler de exceções e permissão por token.
- `companhia/`: `Companhia`, `Rota`, `MovimentoFinanceiro` (livro-razão) e serviço financeiro único
  (`registrar_movimento`) — a verba só muda por ele, atomicamente, e nunca fica negativa.
- `funcionarios/`: `Funcionario` (base) → `Motorista` (herança multi-table) e `Atendente` (proxy). Sem herança múltipla.
- `passageiros/`: `Passageiro` (gratuidade vem de `regras.py`).
- `onibus/`: `Onibus` (tipo interestadual ou rodoviário de preço fixo).
- `viagens/`: `Viagem`, `Passagem` e `servicos.py` (vender/cancelar passagem, iniciar/concluir/cancelar viagem).

Princípios: regras no backend (modelos + serviços), views finas, operações compostas em `transaction.atomic`,
SRP (regras puras / persistência / API) e DIP (frontend só conhece a API).

## Frontend (`frontend/`)
- `services/`: `ApiClient` (erros tipados: conexão, autenticação, validação, 404, 409, 5xx, resposta inválida) e inicialização do backend local.
- `interface/`: tema visual (paleta, ttk), janela principal com menu lateral, executor de tarefas em thread (UI não trava).
- `componentes/`: tabela ordenável, formulário/diálogo dirigido por `Campo`, cartões de KPI, conversões (testáveis sem Tk).
- `telas/`: `TelaCRUD` genérica (busca, filtros, CRUD, ações) especializada por módulo.
