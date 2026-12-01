# Carbon Cockpit 🌍

Tableau de bord de suivi des émissions de gaz à effet de serre (GES) d'une organisation,
réparties selon les **scopes 1, 2 et 3** du [GHG Protocol](https://ghgprotocol.org/).

À partir d'un fichier d'activités (litres de carburant, kWh d'électricité, kilomètres
parcourus, achats...) et d'une table de facteurs d'émission, Carbon Cockpit calcule les
émissions en **tonnes équivalent CO₂ (tCO₂e)** et les présente dans un tableau de bord
interactif.

## Fonctionnalités

- Calcul des émissions par scope, par site, par mois et par poste d'émission
- Scope 2 en **double comptabilisation** : *location-based* et *market-based*
- Scope 3 structuré selon les **15 catégories** du GHG Protocol
- Import de fichiers **CSV ou Excel**, avec contrôles (colonnes, unités, facteurs manquants)
- Tableau de bord Streamlit : indicateurs clés, comparaison avec l'année N-1,
  évolution mensuelle, répartition par poste, filtres par année et par site
- Export du détail des calculs en CSV (compatible Excel en français)

## Rappel : les trois scopes

| Scope | Définition | Exemples |
|-------|------------|----------|
| **Scope 1** | Émissions directes des sources détenues ou contrôlées | Chaudières au gaz, flotte de véhicules, fuites de fluides frigorigènes |
| **Scope 2** | Émissions indirectes liées à l'énergie achetée | Électricité, chaleur, vapeur, froid |
| **Scope 3** | Toutes les autres émissions indirectes de la chaîne de valeur | Achats, fret, déchets, déplacements professionnels, trajets domicile-travail... |

## Structure du projet

```
carbon-cockpit/
├── data/
│   ├── emission_factors/
│   │   └── facteurs_emission.csv     # Facteurs d'émission (kgCO2e par unité)
│   ├── sample/
│   │   └── activites_exemple.csv     # Données fictives : 2 sites, 2024-2025
│   ├── raw/                          # Vos données brutes (non versionnées)
│   └── processed/                    # Fichiers intermédiaires (non versionnés)
├── notebooks/                        # Analyses exploratoires
├── scripts/
│   └── generer_donnees_exemple.py    # Régénère les données d'exemple
├── src/carbon_cockpit/
│   ├── config.py                     # Chemins et variables d'environnement
│   ├── models.py                     # Scopes et catégories du GHG Protocol
│   ├── exceptions.py                 # Erreurs métier
│   ├── ingestion/
│   │   └── loaders.py                # Lecture et validation des fichiers CSV / Excel
│   ├── calculations/
│   │   ├── common.py                 # quantité × facteur, contrôle des unités
│   │   ├── scope1.py                 # Émissions directes
│   │   ├── scope2.py                 # Location-based et market-based
│   │   ├── scope3.py                 # 15 catégories de la chaîne de valeur
│   │   └── inventory.py              # Bilan consolidé des trois scopes
│   ├── reporting/
│   │   └── aggregations.py           # Totaux par scope, par mois, par poste
│   └── dashboard/
│       ├── app.py                    # Application Streamlit
│       └── charts.py                 # Graphiques Plotly
├── tests/                            # Tests unitaires (pytest)
├── .env.example                      # Variables d'environnement disponibles
├── pyproject.toml                    # Dépendances et configuration des outils
└── README.md
```

Le code suit une séparation simple : **ingestion** (lire et valider) → **calculations**
(calculer) → **reporting** (agréger) → **dashboard** (afficher). Les calculs ne dépendent
pas de Streamlit et peuvent être réutilisés dans un notebook ou un script.

## Installation

Prérequis : Python 3.11 ou plus récent.

**Avec [uv](https://docs.astral.sh/uv/) (recommandé)** — installe aussi Python si besoin :

```bash
uv sync --extra dev
```

**Avec pip :**

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux
pip install -e ".[dev]"
```

## Lancer le tableau de bord

```bash
uv run streamlit run src/carbon_cockpit/dashboard/app.py
# ou, dans l'environnement virtuel activé :
streamlit run src/carbon_cockpit/dashboard/app.py
```

Le tableau de bord s'ouvre sur <http://localhost:8501> avec les données d'exemple.
Pour analyser vos propres données, importez un fichier depuis la barre latérale.

## Format des données

### Fichier d'activités

Une ligne = une quantité consommée sur une période (par exemple un mois) pour un site.

| Colonne | Obligatoire | Description | Exemple |
|---------|:-----------:|-------------|---------|
| `date` | oui | Date de fin de période (AAAA-MM-JJ) | `2025-01-31` |
| `site` | oui | Nom du site ou de l'entité | `Tunis` |
| `scope` | oui | 1, 2 ou 3 | `1` |
| `categorie` | oui | Catégorie du poste (voir ci-dessous) | `combustion_mobile` |
| `source` | oui | Identifiant de la source, présent dans la table des facteurs | `gazole` |
| `quantite` | oui | Quantité consommée (≥ 0) | `850` |
| `unite` | oui | Unité de la quantité, identique à celle du facteur | `L` |
| `facteur_marche_kgco2e` | non | Scope 2 uniquement : facteur contractuel (kgCO₂e/unité) | `0` |

Valeurs acceptées pour `categorie` :

- **Scope 1** : `combustion_fixe`, `combustion_mobile`, `procedes`, `fugitives`
- **Scope 2** : `electricite`, `chaleur_vapeur`, `froid`
- **Scope 3** : numéro de catégorie du GHG Protocol, de `1` à `15`
  (1 achats, 2 biens immobilisés, 4 transport amont, 5 déchets,
  6 déplacements professionnels, 7 domicile-travail...)

Exemple :

```csv
date,site,scope,categorie,source,quantite,unite,facteur_marche_kgco2e
2025-01-31,Tunis,1,combustion_mobile,gazole,850,L,
2025-01-31,Tunis,2,electricite,electricite_reseau,45000,kWh,
2025-01-31,Sfax,2,electricite,electricite_reseau,20000,kWh,0
2025-01-31,Tunis,3,6,avion_court_courrier,3200,passager.km,
```

> **Fichiers CSV** : encodage UTF-8, séparateur virgule, point décimal. Si vous travaillez
> dans Excel en français, importez plutôt directement le fichier **.xlsx** (mêmes colonnes).

### Table des facteurs d'émission

Fichier `data/emission_factors/facteurs_emission.csv` :

| Colonne | Obligatoire | Description |
|---------|:-----------:|-------------|
| `source` | oui | Identifiant unique de la source |
| `unite` | oui | Unité de l'activité à laquelle le facteur s'applique |
| `facteur_kgco2e` | oui | kgCO₂e par unité (pour le scope 2 : facteur moyen du réseau) |
| `facteur_residuel_kgco2e` | non | Scope 2 : facteur du mix résiduel, utilisé en *market-based* |
| `libelle` | non | Description lisible |
| `reference` | non | Source du facteur (base, année, version) |

Pour ajouter une nouvelle source d'émission, il suffit d'ajouter une ligne dans cette table.

## Méthodologie

**Formule générale :**

```
émissions (tCO₂e) = quantité × facteur d'émission (kgCO₂e / unité) ÷ 1000
```

- **Fuites de fluides frigorigènes** (scope 1) : la quantité est la masse rechargée (kg)
  et le facteur est le PRG (pouvoir de réchauffement global) du fluide.
- **Scope 2** : les deux méthodes sont toujours calculées.
  - *Location-based* : facteur moyen du réseau électrique (`facteur_kgco2e`).
  - *Market-based* : facteur contractuel de l'activité (`facteur_marche_kgco2e`, par exemple
    0 pour une électricité renouvelable couverte par un contrat), sinon mix résiduel
    (`facteur_residuel_kgco2e`), sinon facteur réseau.
  - Le sélecteur de la barre latérale choisit la méthode retenue dans les totaux ;
    les deux résultats restent affichés sous les indicateurs.
- **Scope 3** : facteurs physiques (t.km, passager.km, tonnes de déchets...) ou monétaires
  (EUR dépensés) selon les données disponibles.

Le calcul s'arrête avec un message explicite si une source n'a pas de facteur, si les unités
ne correspondent pas ou si une catégorie est inconnue : aucune ligne n'est ignorée en silence.

## ⚠️ Facteurs d'émission : à remplacer

Les facteurs fournis dans `facteurs_emission.csv` sont des **ordres de grandeur indicatifs**
destinés à faire fonctionner l'exemple. **Ils ne doivent pas être utilisés pour un bilan
réel.** Remplacez-les par des facteurs issus d'une source officielle, adaptés à votre pays
et à l'année de reporting, par exemple :

- [Base Empreinte® de l'ADEME](https://base-empreinte.ademe.fr/) (France)
- Facteurs du gouvernement britannique (DESNZ / ex-DEFRA)
- Facteurs du réseau électrique national (gestionnaire du réseau, AIE)
- PRG des fluides frigorigènes : rapports du GIEC (AR5 / AR6)

Renseignez la colonne `reference` pour garder la traçabilité de chaque facteur.

## Configuration

Les chemins par défaut peuvent être modifiés via des variables d'environnement
(copier `.env.example` en `.env`) :

| Variable | Par défaut |
|----------|------------|
| `CARBON_COCKPIT_DATA_DIR` | `./data` |
| `CARBON_COCKPIT_FACTORS_FILE` | `./data/emission_factors/facteurs_emission.csv` |

## Tests et qualité du code

```bash
uv run pytest          # tests unitaires + test de démarrage du tableau de bord
uv run ruff check .    # analyse statique
uv run ruff format .   # formatage
```

Pour régénérer les données d'exemple :

```bash
uv run python scripts/generer_donnees_exemple.py
```

## Pistes d'évolution

- Objectifs de réduction (trajectoire SBTi) et suivi de l'écart à la trajectoire
- Indicateurs d'intensité (tCO₂e par salarié, par m², par unité produite)
- Incertitude associée à chaque facteur d'émission
- Connexion directe aux sources (ERP, factures d'énergie, notes de frais)
- Export d'un rapport PDF pour la direction

## Licence

À définir.
