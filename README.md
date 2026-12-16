# Pilotage du chargement repas à bord – Power BI

Prototype de tableau de bord Power BI pour piloter le chargement des repas à bord d'une compagnie aérienne : réduire le gaspillage sans dégrader le service aux passagers.

> **Données entièrement simulées.** Ce projet personnel ne contient aucune donnée réelle d'une entreprise. Les prestataires sont fictifs (A, B, C, D) et les données ont été générées par le script `scripts/generer_donnees.py`.

![Vue d'ensemble](captures/02_vue_ensemble.png)

## La question métier

Chaque jour, les repas sont chargés en fonction des réservations. Si l'on en charge trop, ils sont jetés ; si l'on en charge trop peu, des passagers n'ont pas de repas. Le rapport répond à trois questions :

1. Combien coûte le gaspillage aujourd'hui ?
2. Où et quand se concentre-t-il (liaison, classe, jour de la semaine, prestataire) ?
3. Quel gain peut-on attendre d'un ajustement du taux de chargement, et avec quel risque de rupture ?

## Principaux résultats (sur les données simulées)

- **13,4 %** des repas chargés ne sont pas consommés, soit environ **836 000 €** sur 3 mois.
- Le **court-courrier** et le **week-end** concentrent le gaspillage ; deux prestataires sont sous l'objectif de 95 % de conformité.
- Baisser le taux de chargement à 0,92 **sur tous les réseaux** économiserait environ 692 000 €, mais ferait passer la rupture de 0,11 % à 2,3 %.
- Le même ajustement **limité au court-courrier** économiserait environ **120 000 €**, avec une rupture d'environ 0,24 %, sous l'objectif de 0,5 %.

**Recommandation** : cibler l'ajustement du chargement sur le court-courrier plutôt que de baisser partout, et ouvrir un plan d'action avec les prestataires sous l'objectif de conformité.

## Le rapport

| Page | Contenu |
|---|---|
| Accueil | Présentation et navigation |
| Vue d'ensemble | Indicateurs clés, évolution du gaspillage, coût par réseau |
| Analyse | Gaspillage par liaison et par classe, carte des destinations, semaine contre week-end, conformité des prestataires |
| Recommandation | Simulateur du taux de chargement : économie potentielle et taux de rupture simulé |
| Documentation | Dictionnaire des indicateurs, modèle de données, limites et pistes d'amélioration |

Les captures de chaque page se trouvent dans le dossier `captures/`, et l'export complet dans `powerbi/`.

## Modèle de données

Modèle en étoile :

- **Tables de faits** : `fait_chargement_repas` (8 190 lignes, une par vol et par classe) et `fait_controle_qualite` (772 contrôles).
- **Dimensions** : `dim_date`, `dim_liaison`, `dim_aeroport`, `dim_classe`, `dim_prestataire`, `dim_vol`.
- **Paramètre** : `Taux chargement cible` (de 0,85 à 1,10), utilisé par les mesures simulées.

Périmètre : 14 liaisons au départ de Paris-CDG, 4 classes de cabine, 4 prestataires, de septembre à novembre 2026.

![Modèle de données](captures/06_modele_donnees.png)

## Indicateurs

| Indicateur | Calcul |
|---|---|
| Taux de gaspillage | Repas non consommés ÷ repas chargés |
| Taux de rupture | Repas manquants ÷ repas demandés |
| Coût non consommé | Repas non consommés × coût unitaire |
| Taux de conformité prestataire | Contrôles conformes ÷ contrôles réalisés |
| Économie potentielle | Coût actuel − coût simulé avec le taux de chargement choisi |

Toutes les mesures DAX sont dans `powerbi/mesures.dax`.

## Contenu du dépôt

```
├── README.md
├── captures/          captures d'écran des pages du rapport
├── data/              données simulées (CSV et Excel)
├── powerbi/           mesures DAX, thème de couleurs, export PDF
└── scripts/           script Python de génération des données
```

## Reproduire le projet

```bash
pip install pandas numpy
python scripts/generer_donnees.py data
```

Importer ensuite `data/Donnees_chargement_repas.xlsx` dans Power BI, recréer les relations du modèle en étoile et les mesures de `powerbi/mesures.dax`, puis appliquer le thème `powerbi/Theme_Chargement_Repas.json`.

## Limites et pistes d'amélioration

- Le simulateur suppose que la demande de repas reste identique quand le taux de chargement change.
- Pistes : prévision de la demande par vol, détail par type de repas, impact environnemental en kilos de déchets, alertes automatiques sur les prestataires, sécurité au niveau des lignes (RLS) par prestataire.

## Outils

Power BI (Service), DAX, Power Query, Python (pandas, NumPy).

---

Hoda Fede Ndinge – décembre 2026
