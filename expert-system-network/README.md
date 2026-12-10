# Système expert d'aide au diagnostic de problèmes réseau

Moteur d'inférence à chaînage avant, base de connaissances séparée, acquisition
des faits à la demande.

## 1. Formulation du problème

Un poste n'accède plus au réseau. Il faut retrouver la cause parmi une dizaine
de pannes possibles (câble, commutateur, DHCP, passerelle, routeur, DNS, pare-feu,
MTU, Wi-Fi) en posant le moins de questions possible, et en expliquant la
conclusion.

## 2. Description du problème

Le diagnostic réseau est un raisonnement en couches : inutile de parler de DNS
si le câble est débranché. Un technicien expérimenté ne déroule pas une liste de
vérifications, il **remonte les couches** et n'interroge que ce qui est encore
incertain. C'est exactement ce que formalise un système expert : une base de
règles « SI … ALORS … », un moteur générique, et une explication du résultat.

## 3. Modélisation et représentation

Deux graphes se superposent :

- **le réseau physique** (`expert/network.py`) : un graphe dont les sommets sont
  `pc`, `switch`, `router`, `internet`, `dns`, `web`, et les arêtes les liens
  entre eux. Une panne consiste à retirer un sommet ou une arête. Les tests
  (ping, résolution de noms) deviennent des **parcours en largeur** dans ce
  graphe : `ping_passerelle` revient à demander si `router` est atteignable
  depuis `pc` ;
- **le réseau d'inférence** : un graphe orienté des faits vers les conclusions.
  Les faits observables alimentent des faits intermédiaires
  (`couche_physique_ok`, `config_ip_ok`, `passerelle_ok`, `internet_ok`,
  `dns_ok`), qui alimentent à leur tour les diagnostics. L'option 4 du menu
  l'affiche, et la chaîne de raisonnement en montre le chemin réellement suivi.

## 4. Algorithme choisi

**Chaînage avant** (*forward chaining*), cycle `match` — `select` — `execute` :

1. **match** : confronter chaque règle non encore déclenchée à la mémoire de travail ;
2. **select** : parmi les règles satisfaites, retenir la plus spécifique (celle
   qui a le plus de prémisses) — c'est la stratégie de résolution de conflits ;
3. **execute** : ajouter ses conclusions à la mémoire de travail.

Quand aucune règle ne se déclenche, le moteur **acquiert un fait manquant** au
lieu de s'arrêter : il cherche la règle la plus proche de se déclencher (celle
à qui il manque le moins de prémisses, et dont aucune prémisse connue n'est
contredite) et demande ce fait précis. C'est ce mécanisme qui rend le
questionnaire pertinent plutôt qu'exhaustif.

Le moteur ne connaît rien du réseau : tout le domaine est dans
`knowledge/rules.yaml` (20 règles, 15 questions, 14 diagnostics).

## 5. Architecture de la solution

```
main.py                 ouvre la fenêtre
expert/ui.py            fenêtre : questions, diagnostic, raisonnement
expert/engine.py        moteur d'inférence (règles, mémoire de travail, cycle)
expert/network.py       réseau simulé, injection de pannes, sondes
expert/scenarios.py     cas préenregistrés
expert/explain.py       mise en forme du raisonnement et des règles
knowledge/rules.yaml    la base de connaissances
compare.py              questionnaire complet contre acquisition à la demande
```

Le moteur interroge une **source de faits** qui expose une seule méthode,
`value_of`. Trois sources existent : l'utilisateur, un cas préenregistré, et le
réseau simulé. Changer de source change le mode de démonstration sans toucher
au moteur.

## 6. Implémentation et simulation

```
python main.py       ouvre la fenêtre de démonstration
python compare.py    l'étude comparative, en console
```

La fenêtre propose trois boutons :

- **Diagnostic interactif** : le système affiche une question à la fois et
  attend votre réponse. L'interface est elle-même la source de faits du moteur :
  quand une règle a besoin d'un fait inconnu, la question apparaît ;
- **Panne simulée** : une panne est injectée au hasard dans le graphe réseau, le
  moteur le sonde lui-même et doit la retrouver. Treize pannes sont disponibles,
  dont un réseau sain ;
- **Base de règles** : la base de connaissances utilisée par le moteur.

Chaque diagnostic affiche l'action corrective, la chaîne de raisonnement, la
mémoire de travail (en distinguant les faits demandés des faits déduits) et les
métriques.

## 7. Optimisation et comparaison

`compare.py` diagnostique les treize pannes et compare le nombre de questions
réellement posées à la taille du questionnaire exhaustif (15 questions).

| Panne injectée | Questions posées | Règles déclenchées |
|---|---|---|
| câble débranché | 2 / 15 | 1 |
| clé Wi-Fi erronée | 3 / 15 | 1 |
| DHCP hors service | 4 / 15 | 2 |
| passerelle erronée | 7 / 15 | 3 |
| DNS hors service | 10 / 15 | 5 |
| MTU trop grande | 12 / 15 | 6 |

**Moyenne : 7,1 questions sur 15, soit 53 % de questions évitées**, pour 13
diagnostics corrects sur 13.

## 8. Interprétation des résultats

- Le coût du diagnostic est **proportionnel à la profondeur de la panne** dans
  les couches réseau : deux questions pour un câble, douze pour un problème de
  MTU. C'est le comportement d'un bon technicien, obtenu sans l'avoir programmé.
- Le gain ne vient pas du nombre de règles mais de **l'ordre d'acquisition** :
  demander d'abord le fait qui débloque la règle la plus proche élimine des
  branches entières de l'arbre de diagnostic.
- La chaîne de raisonnement rend chaque conclusion vérifiable : le système ne
  dit pas seulement *quoi*, mais *pourquoi*. C'est la différence entre un
  système expert et une boîte noire.
- Les cas les plus coûteux (MTU, réseau sain) sont ceux où tout fonctionne : il
  faut alors écarter toutes les hypothèses, ce qui est logiquement inévitable.

## 9. Limites et perspectives

- Le chaînage avant explore toutes les pistes ; un **chaînage arrière** partant
  d'une hypothèse serait plus direct si l'on soupçonne déjà une cause.
- Les règles sont binaires : ni certitude partielle, ni coefficient de confiance.
- Pistes : facteurs de certitude, apprentissage des règles à partir d'historiques
  d'incidents, extension du graphe à plusieurs postes et plusieurs sous-réseaux.
