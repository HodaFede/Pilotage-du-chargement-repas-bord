"""
Génère un jeu de données SIMULÉ (fictif) pour un projet Power BI :
"Pilotage du chargement repas à bord".
Aucune donnée réelle d'Air France n'est utilisée.
Usage : python generer_donnees.py [dossier_sortie]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "data")
OUT.mkdir(parents=True, exist_ok=True)

# ---------------- Dimension Date (sept. -> nov. 2026) ----------------
dates = pd.date_range("2026-09-01", "2026-11-30", freq="D")
jours = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]
mois = {9: "Septembre", 10: "Octobre", 11: "Novembre"}
dim_date = pd.DataFrame({
    "date": dates.date,
    "annee": dates.year,
    "mois_num": dates.month,
    "mois": [mois[m] for m in dates.month],
    "semaine_iso": dates.isocalendar().week.values,
    "jour_semaine": [jours[d] for d in dates.dayofweek],
    "jour_num": dates.dayofweek + 1,
    "week_end": dates.dayofweek >= 5,
})

# ---------------- Dimension Prestataire (fictifs) ----------------
dim_prestataire = pd.DataFrame({
    "id_prestataire": ["P01", "P02", "P03", "P04"],
    "prestataire": ["Prestataire A", "Prestataire B", "Prestataire C", "Prestataire D"],
    "base": ["Paris-CDG", "Paris-CDG", "Escale long-courrier", "Escale moyen-courrier"],
    "taux_conformite_cible": [0.97, 0.90, 0.95, 0.93],  # P02 = prestataire "à problème"
})

# ---------------- Dimension Liaison ----------------
# taux_chargement : politique de chargement vs réservations (>1 = sur-chargement)
liaisons = [
    # code, origine, destination, réseau, avion, durée (h), vols/jour, presta, taux_chargement
    ("L01", "CDG", "NCE", "Court-courrier", "A320", 1.5, 6, "P01", 1.06),
    ("L02", "CDG", "TLS", "Court-courrier", "A320", 1.3, 5, "P02", 1.03),
    ("L03", "CDG", "MRS", "Court-courrier", "A320", 1.3, 4, "P01", 1.02),
    ("L04", "CDG", "LHR", "Moyen-courrier", "A220", 1.2, 4, "P04", 1.04),
    ("L05", "CDG", "FCO", "Moyen-courrier", "A220", 2.1, 3, "P04", 1.08),
    ("L06", "CDG", "MAD", "Moyen-courrier", "A320", 2.0, 3, "P02", 1.00),
    ("L07", "CDG", "ATH", "Moyen-courrier", "A320", 3.2, 2, "P04", 1.03),
    ("L08", "CDG", "JFK", "Long-courrier", "B777", 8.5, 3, "P01", 1.04),
    ("L09", "CDG", "NRT", "Long-courrier", "B777", 13.5, 1, "P03", 1.03),
    ("L10", "CDG", "GRU", "Long-courrier", "B777", 11.5, 1, "P03", 1.05),
    ("L11", "CDG", "DXB", "Long-courrier", "A350", 6.5, 1, "P02", 0.99),
    ("L12", "CDG", "YUL", "Long-courrier", "A350", 7.5, 2, "P01", 1.07),
    ("L13", "CDG", "ABJ", "Long-courrier", "A350", 6.3, 1, "P03", 1.03),
    ("L14", "CDG", "LAX", "Long-courrier", "B777", 11.5, 1, "P03", 1.04),
]
dim_liaison = pd.DataFrame(liaisons, columns=[
    "id_liaison", "origine", "destination", "reseau", "type_avion",
    "duree_vol_h", "vols_par_jour", "id_prestataire", "taux_chargement_politique"])
dim_liaison["liaison"] = dim_liaison["origine"] + " - " + dim_liaison["destination"]

# ---------------- Dimension Classe ----------------
dim_classe = pd.DataFrame({
    "id_classe": ["F", "J", "W", "Y"],
    "classe": ["La Première", "Business", "Premium", "Economy"],
    "ordre": [1, 2, 3, 4],
})

# Configuration cabine (sièges) par avion
config = {
    "A320": {"J": 24, "Y": 150},
    "A220": {"J": 20, "Y": 128},
    "A350": {"J": 34, "W": 24, "Y": 266},
    "B777": {"F": 4, "J": 58, "W": 28, "Y": 206},
}
# Coût unitaire d'un plateau repas (EUR, fictif) par réseau x classe
cout = {
    "Court-courrier": {"J": 14, "Y": 4},
    "Moyen-courrier": {"J": 22, "Y": 6},
    "Long-courrier": {"F": 120, "J": 55, "W": 24, "Y": 13},
}
# Taux de remplissage moyen et taux de prise du repas
remplissage = {"F": 0.70, "J": 0.78, "W": 0.85, "Y": 0.86}
prise = {"Court-courrier": 0.88, "Moyen-courrier": 0.92, "Long-courrier": 0.98}

# ---------------- Table de faits : chargement par vol x classe ----------------
rows_vol, rows_fait, rows_ctrl = [], [], []
num = 1000
for d in dates:
    we = d.dayofweek >= 5
    saison = 1.05 if d.month == 10 else (0.95 if d.month == 11 else 1.0)  # vacances Toussaint
    for _, l in dim_liaison.iterrows():
        for k in range(l.vols_par_jour):
            num += 1
            id_vol = f"AFX{num}"
            heure = 6 + int(14 * k / max(l.vols_par_jour, 1)) + int(rng.integers(0, 2))
            retard = int(max(0, rng.normal(8, 20))) if rng.random() < 0.3 else 0
            rows_vol.append({
                "id_vol": id_vol, "date": d.date(), "id_liaison": l.id_liaison,
                "heure_depart": f"{heure:02d}:{int(rng.choice([0, 15, 30, 45])):02d}",
                "retard_min": retard,
            })
            # no-show plus fort le week-end et sur court-courrier (clientèle affaires)
            noshow = {"Court-courrier": 0.08, "Moyen-courrier": 0.06, "Long-courrier": 0.04}[l.reseau]
            noshow *= 1.4 if we else 1.0
            for cl, sieges in config[l.type_avion].items():
                fill = np.clip(rng.normal(remplissage[cl] * saison * (0.9 if we and l.reseau == "Court-courrier" and cl == "J" else 1), 0.08), 0.2, 1.0)
                reserves = int(round(sieges * fill))
                # no-shows, puis go-shows / surclassements de dernière minute
                embarques = min(sieges, int(rng.binomial(reserves, 1 - noshow)) + int(rng.poisson(reserves * 0.03)))
                tc = l.taux_chargement_politique * (1.0 if cl == "Y" else 1.02)
                charges = int(np.ceil(reserves * tc))
                # erreur prestataire : parfois livraison incomplète
                if l.id_prestataire == "P02" and rng.random() < 0.10:
                    charges = int(charges * rng.uniform(0.78, 0.92))
                elif rng.random() < 0.01:
                    charges = int(charges * rng.uniform(0.92, 0.98))
                taux_prise = prise[l.reseau] if cl == "Y" else min(1.0, prise[l.reseau] + 0.08)
                demande = int(rng.binomial(embarques, taux_prise))
                consommes = min(demande, charges)
                rows_fait.append({
                    "id_vol": id_vol, "date": d.date(), "id_liaison": l.id_liaison,
                    "id_classe": cl, "id_prestataire": l.id_prestataire,
                    "sieges": sieges, "pax_reserves": reserves, "pax_embarques": embarques,
                    "repas_charges": charges, "repas_demandes": demande,
                    "repas_consommes": consommes,
                    "repas_non_consommes": charges - consommes,
                    "repas_manquants": max(0, demande - charges),
                    "cout_unitaire_eur": cout[l.reseau][cl],
                })
            # contrôle qualité sur ~25 % des vols
            if rng.random() < 0.25:
                p = dim_prestataire.set_index("id_prestataire").loc[l.id_prestataire]
                conforme = rng.random() < p.taux_conformite_cible
                motif = "" if conforme else str(rng.choice(
                    ["Quantité incomplète", "Température non conforme", "Retard de livraison",
                     "Erreur d'étiquetage", "Équipement manquant"],
                    p=[0.30, 0.15, 0.30, 0.15, 0.10]))
                rows_ctrl.append({
                    "id_controle": f"C{len(rows_ctrl) + 1:05d}", "id_vol": id_vol,
                    "date": d.date(), "id_prestataire": l.id_prestataire,
                    "conforme": conforme, "motif_non_conformite": motif,
                })

dim_vol = pd.DataFrame(rows_vol)
fait = pd.DataFrame(rows_fait)
fait["cout_non_consomme_eur"] = fait["repas_non_consommes"] * fait["cout_unitaire_eur"]
controles = pd.DataFrame(rows_ctrl)

# ---------------- Export ----------------
exports = {
    "dim_date.csv": dim_date, "dim_liaison.csv": dim_liaison, "dim_classe.csv": dim_classe,
    "dim_prestataire.csv": dim_prestataire, "dim_vol.csv": dim_vol,
    "fait_chargement_repas.csv": fait, "fait_controle_qualite.csv": controles,
}
for name, df in exports.items():
    df.to_csv(OUT / name, index=False, sep=";", encoding="utf-8-sig", decimal=",")
    print(f"{name:30s} {len(df):>7d} lignes")
