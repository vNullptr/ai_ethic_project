"""Cas préenregistrés : les réponses d'un technicien, déjà connues."""

SCENARIOS = {
    "poste isolé, voyant éteint": {
        "type_connexion": "filaire", "cable_branche": True,
        "voyant_lien": False, "autres_postes_affectes": False,
    },
    "tout l'étage est coupé": {
        "type_connexion": "filaire", "cable_branche": True,
        "voyant_lien": False, "autres_postes_affectes": True,
    },
    "adresse en 169.254": {
        "type_connexion": "filaire", "cable_branche": True, "voyant_lien": True,
        "adresse_ip_obtenue": False, "adresse_apipa": True,
    },
    "les sites ne s'ouvrent pas, les IP répondent": {
        "type_connexion": "wifi", "wifi_associe": True,
        "adresse_ip_obtenue": True, "adresse_apipa": False, "conflit_adresse": False,
        "passerelle_correcte": True, "ping_passerelle": True,
        "ping_ip_publique": True, "resolution_dns": False,
    },
}


class ScenarioSource:
    """Source de faits : lit les réponses du cas, sans rien demander."""

    def __init__(self, facts):
        self.facts = facts

    def value_of(self, name, question=None):
        return self.facts.get(name)
