import tkinter as tk
from tkinter import ttk

from interface.tema import CORES, centralizar, fonte

from .campos import Campo, converter_campo
from .conversao import formatar_cpf, formatar_telefone, iso_para_br


class ErroFormulario(Exception):
    pass


class PainelFormulario(ttk.Frame):
    """Conjunto de campos (usado em diálogos e em painéis embutidos)."""

    def __init__(self, master, campos, opcoes_relacao=None, estilo="Cartao.TFrame"):
        super().__init__(master, style=estilo)
        self.campos = campos
        self._opcoes_relacao = opcoes_relacao or {}
        self._acessores = {}
        self._mapas = {}
        self.columnconfigure(0, weight=1)
        for linha, campo in enumerate(campos):
            quadro = ttk.Frame(self, style=estilo)
            quadro.grid(row=linha, column=0, sticky="ew", pady=(0, 10))
            quadro.columnconfigure(0, weight=1)
            marca = " *" if campo.obrigatorio else ""
            if campo.tipo != "bool":
                ttk.Label(quadro, text=campo.rotulo.upper() + marca, style="Campo.TLabel").grid(
                    row=0, column=0, sticky="w", pady=(0, 3))
            self._criar_widget(quadro, campo)
            if campo.ajuda:
                ttk.Label(quadro, text=campo.ajuda, style="Ajuda.TLabel").grid(row=2, column=0, sticky="w")

    # ---------------------------------------------------------------- widgets
    def _criar_widget(self, quadro, campo):
        if campo.tipo == "bool":
            var = tk.BooleanVar(value=bool(campo.padrao))
            ttk.Checkbutton(quadro, text=campo.rotulo, variable=var).grid(row=1, column=0, sticky="w")
            self._acessores[campo.chave] = (lambda v=var: v.get(), lambda valor, v=var: v.set(bool(valor)))
        elif campo.tipo in ("escolha", "relacao"):
            opcoes = campo.opcoes if campo.tipo == "escolha" else self._opcoes_relacao.get(campo.chave, [])
            mapa = {rotulo: valor for valor, rotulo in opcoes}
            rotulos = ([""] if not campo.obrigatorio else []) + [r for _v, r in opcoes]
            var = tk.StringVar()
            combo = ttk.Combobox(quadro, textvariable=var, values=rotulos, state="readonly")
            combo.grid(row=1, column=0, sticky="ew")
            self._mapas[campo.chave] = mapa
            inverso = {valor: rotulo for valor, rotulo in opcoes}
            if campo.padrao is not None and campo.padrao in inverso:
                var.set(inverso[campo.padrao])
            elif campo.obrigatorio and rotulos:
                var.set(rotulos[0] if campo.tipo == "escolha" else "")
            self._acessores[campo.chave] = (
                lambda v=var, m=mapa: m.get(v.get()),
                lambda valor, v=var, inv=inverso: v.set(inv.get(valor, "")),
            )
        elif campo.tipo == "longo":
            texto = tk.Text(quadro, height=4, wrap="word", font=fonte(10), relief="solid", borderwidth=1,
                            highlightthickness=0)
            texto.grid(row=1, column=0, sticky="ew")
            if campo.padrao:
                texto.insert("1.0", str(campo.padrao))

            def definir(valor, t=texto):
                t.delete("1.0", "end")
                t.insert("1.0", "" if valor is None else str(valor))

            self._acessores[campo.chave] = (lambda t=texto: t.get("1.0", "end").strip(), definir)
        else:
            var = tk.StringVar(value="" if campo.padrao is None else str(campo.padrao))
            ttk.Entry(quadro, textvariable=var).grid(row=1, column=0, sticky="ew")
            self._acessores[campo.chave] = (lambda v=var: v.get(), lambda valor, v=var: v.set(valor))

    # ------------------------------------------------------------------- dados
    def definir_valores(self, registro):
        for campo in self.campos:
            if campo.chave not in registro:
                continue
            valor = registro[campo.chave]
            if campo.tipo == "cpf":
                valor = formatar_cpf(valor)
            elif campo.tipo == "telefone":
                valor = formatar_telefone(valor)
            elif campo.tipo == "datahora":
                valor = iso_para_br(valor) if valor else ""
            elif campo.tipo == "decimal" and valor is not None:
                valor = str(valor).replace(".", ",")
            elif valor is None:
                valor = ""
            self._acessores[campo.chave][1](valor)

    def coletar(self):
        dados, erros = {}, []
        for campo in self.campos:
            try:
                dados[campo.chave] = converter_campo(campo, self._acessores[campo.chave][0]())
            except ValueError as exc:
                erros.append(str(exc))
        if erros:
            raise ErroFormulario("\n".join(f"• {e}" for e in erros))
        return dados


class DialogoFormulario(tk.Toplevel):
    """Janela modal de cadastro/edição."""

    def __init__(self, pai, titulo, campos, opcoes_relacao=None, valores=None, ao_salvar=None,
                 texto_botao="Salvar", subtitulo=""):
        super().__init__(pai)
        self.title(titulo)
        self.configure(bg=CORES["cartao"])
        self.transient(pai)
        self.resizable(False, False)
        self._ao_salvar = ao_salvar
        self._texto_botao = texto_botao
        corpo = tk.Frame(self, bg=CORES["cartao"], padx=24, pady=20)
        corpo.pack(fill="both", expand=True)
        tk.Label(corpo, text=titulo, font=fonte(15, True), bg=CORES["cartao"], fg=CORES["texto"],
                 anchor="w").pack(fill="x")
        if subtitulo:
            tk.Label(corpo, text=subtitulo, font=fonte(9), bg=CORES["cartao"], fg=CORES["muted"],
                     anchor="w", justify="left", wraplength=420).pack(fill="x")
        tk.Frame(corpo, bg=CORES["borda"], height=1).pack(fill="x", pady=12)
        self.painel = PainelFormulario(corpo, campos, opcoes_relacao)
        self.painel.pack(fill="both", expand=True)
        if valores:
            self.painel.definir_valores(valores)
        rodape = tk.Frame(corpo, bg=CORES["cartao"])
        rodape.pack(fill="x", pady=(10, 0))
        self.btn_salvar = ttk.Button(rodape, text=texto_botao, style="Primario.TButton", command=self._salvar)
        self.btn_salvar.pack(side="right")
        self.btn_cancelar = ttk.Button(rodape, text="Cancelar", style="Secundario.TButton", command=self.destroy)
        self.btn_cancelar.pack(side="right", padx=(0, 8))
        tk.Label(rodape, text="* obrigatório", font=fonte(8), fg=CORES["muted"], bg=CORES["cartao"]).pack(side="left")
        self.bind("<Escape>", lambda _e: self.destroy())
        centralizar(self, pai)
        self.grab_set()
        self.focus_set()

    def _salvar(self):
        from tkinter import messagebox

        try:
            dados = self.painel.coletar()
        except ErroFormulario as exc:
            messagebox.showwarning("Verifique os campos", str(exc), parent=self)
            return
        if self._ao_salvar:
            self._ao_salvar(dados, self)

    def definir_ocupado(self, ocupado):
        estado = "disabled" if ocupado else "normal"
        self.btn_salvar.configure(state=estado, text="Aguarde..." if ocupado else self._texto_botao)
        self.btn_cancelar.configure(state=estado)
