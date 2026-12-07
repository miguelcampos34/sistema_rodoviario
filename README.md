# Sistema de Gestão Rodoviária

Sistema desktop completo para gestão de uma companhia de transporte rodoviário:
**Tkinter** (interface) + **Django** + **Django REST Framework** (backend/API) + **SQLite** (banco).

## Requisitos
- Python 3.9 ou superior, com **Tkinter** (no Windows: marque "tcl/tk and IDLE" na instalação;
  no Ubuntu/Debian: `sudo apt install python3-tk`).
- Acesso à internet apenas na 1ª execução, para instalar as dependências (`requirements.txt`).

## Primeira execução (um clique)
**Windows:** dê duplo clique em `scripts\iniciar_sistema.bat`.
**Linux/macOS:** `./scripts/iniciar_sistema.sh`

O script: verifica o Python → cria `.venv` → instala dependências → gera/aplica migrações →
valida a configuração (`manage.py check`) → inicia o backend (porta 8000) → abre a interface.
Ao fechar a janela, o backend é encerrado.

### Dados de demonstração (opcional)
```
.venv\Scripts\python backend\manage.py popular_demo      (Windows)
.venv/bin/python backend/manage.py popular_demo          (Linux/macOS)
```
Carrega companhia, rotas, motoristas, ônibus, viagens e passageiros de exemplo (só se a base estiver vazia).

> **Fluxo recomendado:** 1) Companhia → cadastre os dados e a verba; 2) Funcionários → motoristas
> (CNH categoria D/E para ônibus); 3) Ônibus; 4) Passageiros; 5) Viagens; 6) venda passagens.

## Execução manual
```
python -m venv .venv && .venv/bin/pip install -r requirements.txt
cd backend && python manage.py makemigrations && python manage.py migrate
python manage.py runserver 127.0.0.1:8000        # terminal 1
python frontend/main.py                           # terminal 2
```
Se o backend não estiver rodando e a API for local, `frontend/main.py` tenta iniciá-lo sozinho.

## Configuração
Copie `.env.example` para `.env` (opcional): `API_URL`, `API_TOKEN` (se definido, a API exige o
cabeçalho `X-API-Token`; o frontend o envia automaticamente), `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`.

## Testes
`scripts\executar_testes.bat` (ou `.sh`) executa:
1. `tests/` — regras de negócio, cliente da API e conversão de formulários (só biblioteca padrão + requests);
2. suítes Django/DRF em `backend/*/tests.py` (CRUD, regras, validações, estados, finanças).

Manual: `python -m unittest discover -s tests -t .` e `cd backend && python manage.py test`.

## Estrutura
```
sistema_rodoviario/
├── backend/ (config, common, companhia, passageiros, funcionarios, onibus, viagens)
├── frontend/ (main.py, interface, telas, componentes, services, assets)
├── docs/  scripts/  tests/
├── requirements.txt  .env.example  .gitignore  README.md
```
Detalhes em `docs/arquitetura.md`, `docs/api.md`, `docs/regras_de_negocio.md` e `docs/verificacoes.md`.

## Observações importantes
- As migrações do Django são **geradas na primeira execução** (`makemigrations`) pelos scripts.
- A API não tem login de usuários; destina-se a uso local (127.0.0.1). Use `API_TOKEN` para uma camada simples de proteção.
- Gratuidade de PCD: implementada como isenção total, sem exigir comprovação (ajuste em `backend/common/regras.py`).
- O painel administrativo do Django está em `http://127.0.0.1:8000/admin/` (crie um usuário com `manage.py createsuperuser`).
