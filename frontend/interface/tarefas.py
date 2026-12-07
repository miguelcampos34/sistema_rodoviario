"""Executa chamadas de rede em threads sem travar a interface Tkinter."""
import queue
import threading
import tkinter as tk
import traceback


class ExecutorTarefas:
    def __init__(self, raiz):
        self.raiz = raiz
        self.fila = queue.Queue()
        self.tratador_erro = None
        self._processar()

    def executar(self, funcao, ao_sucesso=None, ao_erro=None):
        def trabalho():
            try:
                resultado = funcao()
            except Exception as exc:  # noqa: BLE001 - repassado à thread principal
                self.fila.put((ao_erro or self.tratador_erro, exc))
            else:
                self.fila.put((ao_sucesso, resultado))

        threading.Thread(target=trabalho, daemon=True).start()

    def _processar(self):
        try:
            while True:
                callback, valor = self.fila.get_nowait()
                if callback is None:
                    continue
                try:
                    callback(valor)
                except tk.TclError:
                    pass  # widget já destruído
                except Exception:  # noqa: BLE001
                    traceback.print_exc()
        except queue.Empty:
            pass
        try:
            self.raiz.after(50, self._processar)
        except tk.TclError:
            pass
