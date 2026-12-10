"""Mise en forme texte : raisonnement, mémoire de travail, règles, réseau.

Ces fonctions renvoient des lignes ; l'interface graphique les affiche,
compare.py les imprime.
"""

import sys

from .engine import GOAL
from .network import LINKS, Network

# Les consoles Windows démarrent sur une page de code historique : on force l'UTF-8.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

FLAGS = ("medium", "cable_seated", "apipa", "duplicate_ip", "gateway_correct",
         "wifi_associated", "wifi_auth_error", "firewall_blocks_web", "mtu_ok")


def readable(value):
    if value is True:
        return "oui"
    if value is False:
        return "non"
    if value is None:
        return "inconnu"
    return str(value)


def chain_lines(engine):
    """La chaîne de raisonnement : chaque règle déclenchée, dans l'ordre."""
    lines = ["Chaîne de raisonnement", ""]
    for number, step in enumerate(engine.history, 1):
        premises = " ET ".join(f"{name}={readable(value)}" for name, value in step.matched.items())
        conclusions = ", ".join(f"{name}={readable(value)}" for name, value in step.rule.conclusions.items())
        lines.append(f"  {number}. {step.rule.id}  SI {premises}")
        lines.append(f"            ALORS {conclusions}")
        lines.append(f"            {step.rule.because}")
        lines.append("")
    return lines


def facts_lines(engine):
    lines = ["Mémoire de travail", ""]
    for name, value in engine.facts.items():
        origin = "question" if name in engine.asked else "déduit"
        lines.append(f"  {name:<26}{readable(value):<10}{origin}")
    return lines + [""]


def metrics_lines(knowledge, engine):
    total = len(knowledge.questions)
    asked = engine.stats.questions
    saved = 100 * (total - asked) // total if total else 0
    return [
        "Métriques",
        "",
        f"  cycles du moteur     {engine.stats.cycles}",
        f"  règles examinées     {engine.stats.matches}",
        f"  règles déclenchées   {engine.stats.fired}",
        f"  faits déduits        {engine.stats.inferred}",
        f"  questions posées     {asked} sur {total} possibles  ({saved} % évitées)",
        "",
    ]


def network_lines(name, network):
    lines = [f"Réseau simulé — panne injectée : {name}", ""]
    for left, right in LINKS:
        broken = (left, right) in network.links_down or {left, right} & network.nodes_down
        lines.append(f"  {left:<10}--- {right:<10}{'COUPÉ' if broken else ''}")
    reference = Network()
    for flag in FLAGS:
        value = getattr(network, flag)
        if value != getattr(reference, flag):
            lines.append(f"  ! {flag} = {readable(value)}")
    return lines + [""]


def rules_lines(knowledge):
    """La base de règles, groupée par type de conclusion."""
    lines = [f"Base de connaissances — {len(knowledge.rules)} règles", "", "Faits intermédiaires", ""]
    diagnoses = ["", "Diagnostics", ""]
    for rule in knowledge.rules:
        premises = " ET ".join(f"{name}={readable(value)}" for name, value in rule.premises.items())
        conclusions = ", ".join(f"{name}={readable(value)}" for name, value in rule.conclusions.items())
        text = f"  {rule.id}  SI {premises}\n        ALORS {conclusions}"
        (diagnoses if GOAL in rule.conclusions else lines).append(text)
    return lines + diagnoses


def question_table_lines(rows):
    """Une ligne par panne : coût du questionnaire contre acquisition ciblée."""
    lines = [f"  {'panne injectée':<24}{'diagnostic obtenu':<32}{'quest.':>8}{'règles':>8}{'correct':>9}",
             "  " + "-" * 81]
    for name, diagnostic, asked, total, fired, correct in rows:
        lines.append(f"  {name:<24}{diagnostic:<32}{f'{asked}/{total}':>8}{fired:>8}"
                     f"{'oui' if correct else 'NON':>9}")
    return lines
