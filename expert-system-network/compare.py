"""Optimisation et comparaison : questionnaire complet contre acquisition à la demande.

Chaque panne du réseau simulé est diagnostiquée, puis le nombre de questions
réellement posées est comparé à la taille du questionnaire exhaustif.
"""

from expert.engine import Engine, KnowledgeBase
from expert.explain import question_table_lines
from expert.network import FAULTS, NetworkProbe

EXPECTED = {
    "cable_debranche": "cable_debranche",
    "cable_coupe": "cable_defectueux",
    "switch_eteint": "switch_hors_service",
    "dhcp_hors_service": "serveur_dhcp_injoignable",
    "adresse_en_double": "conflit_adresse_ip",
    "passerelle_erronee": "passerelle_mal_configuree",
    "routeur_eteint": "routeur_injoignable",
    "lien_operateur_coupe": "liaison_operateur_interrompue",
    "dns_hors_service": "service_dns_defaillant",
    "pare_feu_bloquant": "filtrage_pare_feu",
    "mtu_trop_grande": "mtu_inadaptee",
    "cle_wifi_erronee": "cle_wifi_invalide",
    "reseau_sain": "aucune_panne_detectee",
}


def main():
    knowledge = KnowledgeBase.load()
    total = len(knowledge.questions)
    rows, asked_sum = [], 0

    for name, network in FAULTS.items():
        engine = Engine(knowledge, NetworkProbe(network))
        diagnostic = engine.run()
        asked_sum += engine.stats.questions
        rows.append((name, diagnostic, engine.stats.questions, total,
                     engine.stats.fired, diagnostic == EXPECTED[name]))

    print("\n".join(question_table_lines(rows)))
    average = asked_sum / len(rows)
    print(f"\n  Moyenne : {average:.1f} questions sur {total} "
          f"(-{100 * (total - average) / total:.0f} %)")
    print("  Le gain vient de l'ordre d'acquisition : le moteur ne demande que le fait")
    print("  qui manque à la règle la plus proche de se déclencher.")


if __name__ == "__main__":
    main()
