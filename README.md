# Portfolio - Data, automatisation et IA

Cinq démonstrations issues de projets menés en production, **refaites de zéro avec des données fictives** :
aucune donnée, aucun nom ni aucun code d'un client n'y figure. Python 3, bibliothèque standard uniquement.

| Dossier | Ce que ça montre | Projet réel (anonymisé) |
|---|---|---|
| `01-duplicate-monitor` | détection de doublons entre plusieurs bases CRM, en lecture seule | contrôle nocturne sur 6 bases Airtable |
| `02-brief-pipeline` | pipeline multi-agents IA : budget, arrêt à 90 % du quota, relecture humaine, reprise à une étape | fiches de préparation de rendez-vous, du CRM au PDF |
| `03-kpi-dashboard` | tables dérivées et alertes, tableau de bord HTML | pilotage de bases clientes |
| `04-batch-sender` | envoi par lots : réessais, anomalie après 3 échecs, jamais de renvoi si le résultat est incertain, journal | relances de campagnes |
| `05-engagement-filter` | séparer clics humains et robots | suivi de campagnes e-mail |

## Lancer

```bash
cd 01-duplicate-monitor && python3 dedup.py data/*.csv
cd 02-brief-pipeline    && python3 pipeline.py
cd 03-kpi-dashboard     && python3 kpi.py data/activity.csv data/targets.csv > dashboard.html
python3 -m unittest discover        # dans chaque dossier : les tests
```

## Méthode (ce qui compte en projet)
Cadrage du besoin → règles de gestion écrites → recette sur cas réels → correctifs après usage → documentation → suivi en production.
Chaque démonstration contient ses tests, qui documentent les règles.

CV : [`cv/CV_Gael_Ulrich_Zafimino_long.pdf`](cv/CV_Gael_Ulrich_Zafimino_long.pdf) (version web : `cv/index.html`)

Contact : gaelulrichzafimino@gmail.com · linkedin.com/in/gael-ulrich-1995911ab
