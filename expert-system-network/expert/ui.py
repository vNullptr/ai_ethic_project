"""Fenêtre de démonstration : le système pose ses questions et s'explique."""

import tkinter as tk
from tkinter import font

from .engine import Engine, KnowledgeBase
from .explain import chain_lines, facts_lines, metrics_lines, network_lines, rules_lines
from .network import FAULTS, NetworkProbe, random_fault


class ExpertApp:
    """L'application est aussi la source de faits du moteur : quand le moteur
    demande un fait inconnu, elle affiche la question et attend le clic."""

    def __init__(self, root):
        self.root = root
        self.knowledge = KnowledgeBase.load()
        self.answer = tk.StringVar()
        self.closing = False

        root.title("Système expert — diagnostic de pannes réseau")
        root.configure(bg="white")
        root.protocol("WM_DELETE_WINDOW", self._close)

        tk.Label(root, text="Chaînage avant · acquisition des faits à la demande",
                 bg="white", fg="#4b5563").pack(pady=(12, 2))
        tk.Label(root, text=f"{len(self.knowledge.rules)} règles · "
                            f"{len(self.knowledge.questions)} questions possibles",
                 bg="white", fg="#9ca3af").pack()

        self.question = tk.Label(root, text="", bg="white", fg="#111827", wraplength=620,
                                 font=font.Font(size=12, weight="bold"), height=2)
        self.question.pack(pady=(16, 6))

        self.answers = tk.Frame(root, bg="white")
        self.answers.pack()

        self.report = tk.Text(root, width=88, height=20, relief="flat", bg="#f9fafb",
                              font=font.Font(family="Consolas", size=9), wrap="none")
        self.report.pack(padx=18, pady=14, fill="both", expand=True)
        self.report.config(state="disabled")

        self.actions = tk.Frame(root, bg="white")
        self.actions.pack(pady=(0, 16))
        self.buttons = [
            self._action("Diagnostic interactif", self.run_interactive),
            self._action("Panne simulée", self.run_simulated),
            self._action("Base de règles", self.show_rules),
        ]

        self._write(["Choisissez un mode de démonstration.", "",
                     "  Diagnostic interactif : le système vous questionne jusqu'au diagnostic.",
                     "  Panne simulée : une panne est injectée dans un graphe réseau, le moteur",
                     "                  le sonde lui-même et doit retrouver la panne.",
                     "  Base de règles : la base de connaissances utilisée par le moteur."])

    def _action(self, label, command):
        button = tk.Button(self.actions, text=label, command=command, width=22, relief="groove")
        button.pack(side="left", padx=4)
        return button

    def value_of(self, name, question):
        """Source de faits : affiche la question, attend la réponse."""
        choices = question.get("choices") or ["oui", "non"]
        self.question.config(text=question["text"])
        for choice in choices:
            tk.Button(self.answers, text=choice, width=12, relief="groove",
                      command=lambda value=choice: self.answer.set(value)).pack(side="left", padx=5)

        self.root.wait_variable(self.answer)
        for widget in self.answers.winfo_children():
            widget.destroy()
        if self.closing:
            return None
        value = self.answer.get()
        return value if question.get("choices") else value == "oui"

    def run_interactive(self):
        self._diagnose(self, [])

    def run_simulated(self):
        name, network = random_fault()
        self._diagnose(NetworkProbe(network), network_lines(name, network))

    def show_rules(self):
        self._write(rules_lines(self.knowledge))

    def _diagnose(self, source, header):
        self._enable(False)
        self._write(header + ["Diagnostic en cours..."])
        engine = Engine(self.knowledge, source)
        diagnostic = engine.run()

        self.question.config(text=self.knowledge.label(diagnostic) if diagnostic
                             else "Aucun diagnostic : les faits ne déclenchent aucune règle.")
        action = [f"  {self.knowledge.action(diagnostic)}", ""] if diagnostic else []
        self._write(header
                    + [f"DIAGNOSTIC : {self.knowledge.label(diagnostic) if diagnostic else 'aucun'}"]
                    + action
                    + chain_lines(engine) + facts_lines(engine)
                    + metrics_lines(self.knowledge, engine))
        self._enable(True)

    def _write(self, lines):
        self.report.config(state="normal")
        self.report.delete("1.0", "end")
        self.report.insert("1.0", "\n".join(lines))
        self.report.config(state="disabled")
        self.root.update()

    def _enable(self, active):
        for button in self.buttons:
            button.config(state="normal" if active else "disabled")
        self.root.update()

    def _close(self):
        self.closing = True
        self.answer.set("")
        self.root.destroy()


def run():
    root = tk.Tk()
    ExpertApp(root)
    root.mainloop()
