Vigie backend test – Solution Python

Description

Ce programme lit un fichier de commandes au format JSONL (une commande par ligne), calcule le revenu total et le revenu par marketplace, et liste les commandes considérées comme suspectes.

Les commandes suspectes (montant négatif, marketplace vide ou manquante, montant invalide) sont exclues des agrégations pour garder des statistiques fiables. La logique métier est découpée en fonctions testables (load_orders, is_suspicious, compute_revenue, etc.).

Prérequis

- Python 3.10 ou supérieur

Utilisation

Exemple simple :

    python main.py orders.json

Avec filtrage sur la date created_at :

    python main.py orders.json --from 2024-11-01

Tests unitaires

    python -m unittest

Questions mindset

1) Si ce programme tournait en production, que surveiller / logger en priorité ?

- Nombre de lignes JSON invalides ou de dates created_at invalides.
- Nombre de commandes ignorées parce qu’elles sont suspectes ou incomplètes.

2) Si le fichier passait de 10 Ko à 10 Go, que changerais-tu dans ton approche ?

- Conserver la lecture en streaming ligne par ligne, sans jamais charger tout le fichier en mémoire (c’est déjà le cas).
- Ne garder en mémoire que les agrégats nécessaires (revenu total, revenu par marketplace) et éventuellement un échantillon de commandes suspectes.

3) Quel est selon toi le cas de test prioritaire, et pourquoi ?

Un cas de test qui mélange :
- des commandes totalement valides,
- des commandes avec amount_cents négatif,
- des commandes avec marketplace vide,
- éventuellement une ligne JSON invalide.

Ce cas est prioritaire car il valide les points critiques :
- les agrégations sont correctes sur les données valides,
- les commandes suspectes sont exclues des statistiques mais visibles dans la sortie,
- une ligne au format incorrect ne fait pas planter le programme et est seulement loggée.
