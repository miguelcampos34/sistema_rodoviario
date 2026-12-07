# Verificações realizadas na geração do pacote

Ambiente de geração: Python 3.12 **sem Django, DRF e Tkinter instalados e sem acesso à internet**.

## Executadas de fato
- Compilação de todos os arquivos `.py` (`compileall`): OK.
- 34 testes automatizados em `tests/` (regras de negócio puras, cliente da API com sessão simulada, conversão de formulários): OK.
- Importação de todos os módulos do frontend com Tkinter simulado e execução dos formatadores de coluna: OK.
- Verificação estática de nomes indefinidos (symtable): sem problemas.

## NÃO executadas neste ambiente (devem ser rodadas na sua máquina)
- `manage.py check`, `makemigrations`/`migrate` e a suíte Django/DRF (`backend/*/tests.py`, ~45 testes escritos).
- A interface Tkinter propriamente dita (abertura de janelas, aparência) e a comunicação real frontend↔backend.

Use `scripts/executar_testes.(bat|sh)` na primeira execução. Se alguma verificação apontar erro, ele estará
localizado e deve ser pequeno de corrigir, mas não foi validado por execução aqui.
