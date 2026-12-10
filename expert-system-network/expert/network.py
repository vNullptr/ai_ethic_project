"""Réseau simulé : un graphe de nœuds et de liens dans lequel on injecte une panne.

Le moteur interroge ce graphe au lieu d'interroger un humain : chaque question
de la base de connaissances devient une sonde sur le réseau.
"""

import random
from dataclasses import dataclass

LINKS = (("pc", "switch"), ("switch", "router"), ("router", "internet"),
         ("internet", "dns"), ("internet", "web"))


@dataclass(frozen=True)
class Network:
    medium: str = "filaire"
    nodes_down: frozenset = frozenset()
    links_down: frozenset = frozenset()
    cable_seated: bool = True
    apipa: bool = False
    duplicate_ip: bool = False
    gateway_correct: bool = True
    wifi_associated: bool = True
    wifi_auth_error: bool = False
    firewall_blocks_web: bool = False
    mtu_ok: bool = True

    def reachable(self, target, source="pc"):
        """Parcours en largeur sur les liens et les nœuds encore actifs."""
        if self.medium == "wifi" and not self.wifi_associated:
            return False
        if {source, target} & self.nodes_down:
            return False
        seen, queue = {source}, [source]
        while queue:
            node = queue.pop(0)
            if node == target:
                return True
            for neighbour in self._neighbours(node):
                if neighbour not in seen and neighbour not in self.nodes_down:
                    seen.add(neighbour)
                    queue.append(neighbour)
        return False

    def _neighbours(self, node):
        for left, right in LINKS:
            if (left, right) in self.links_down:
                continue
            if left == node:
                yield right
            elif right == node:
                yield left


FAULTS = {
    "cable_debranche": Network(cable_seated=False, links_down=frozenset({("pc", "switch")})),
    "cable_coupe": Network(links_down=frozenset({("pc", "switch")})),
    "switch_eteint": Network(nodes_down=frozenset({"switch"})),
    "dhcp_hors_service": Network(apipa=True),
    "adresse_en_double": Network(duplicate_ip=True),
    "passerelle_erronee": Network(gateway_correct=False),
    "routeur_eteint": Network(nodes_down=frozenset({"router"})),
    "lien_operateur_coupe": Network(nodes_down=frozenset({"internet"})),
    "dns_hors_service": Network(nodes_down=frozenset({"dns"})),
    "pare_feu_bloquant": Network(firewall_blocks_web=True),
    "mtu_trop_grande": Network(mtu_ok=False),
    "cle_wifi_erronee": Network(medium="wifi", wifi_associated=False, wifi_auth_error=True),
    "reseau_sain": Network(),
}

PROBES = {
    "type_connexion": lambda net: net.medium,
    "cable_branche": lambda net: net.cable_seated,
    "voyant_lien": lambda net: net.reachable("switch"),
    "autres_postes_affectes": lambda net: "switch" in net.nodes_down,
    "wifi_associe": lambda net: net.wifi_associated,
    "erreur_authentification": lambda net: net.wifi_auth_error,
    "adresse_ip_obtenue": lambda net: not net.apipa,
    "adresse_apipa": lambda net: net.apipa,
    "conflit_adresse": lambda net: net.duplicate_ip,
    "passerelle_correcte": lambda net: net.gateway_correct,
    "ping_passerelle": lambda net: net.gateway_correct and net.reachable("router"),
    "ping_ip_publique": lambda net: net.reachable("internet"),
    "resolution_dns": lambda net: net.reachable("dns"),
    "acces_web": lambda net: net.reachable("web") and not net.firewall_blocks_web,
    "transfert_volumineux": lambda net: net.mtu_ok,
}


class NetworkProbe:
    """Source de faits : répond en sondant le réseau simulé."""

    def __init__(self, network):
        self.network = network
        self.probed = []

    def value_of(self, name, question=None):
        probe = PROBES.get(name)
        if probe is None:
            return None
        self.probed.append(name)
        return probe(self.network)


def random_fault(seed=None):
    name = random.Random(seed).choice(list(FAULTS))
    return name, FAULTS[name]
