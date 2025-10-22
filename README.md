# Mini ERP Étudiant – Python & SQLite

**Description**  
Mini ERP console pour gérer **produits (inventaire)** et **tâches internes**, inspiré d’Odoo (modules *Inventory* et *Project/Task*), réalisé en **Python 3 + SQLite**.  
Projet simple, pédagogique et réutilisable pour portfolio GitHub.

## Fonctionnalités
- Ajouter un produit (nom, catégorie, quantité, prix)
- Mettre à jour le stock (entrées/sorties)
- Créer une tâche (description, responsable, statut)
- Lister produits et tâches (jolis tableaux si `tabulate` installé)
- Générer un rapport (totaux, valeur de stock, ruptures, tâches en attente)

## Structure
```
mini_erp_etudiant/
├── main.py        # Entrée console (menu)
├── models.py      # Dataclasses Product & Task (typage/clarité)
├── database.py    # SQLite + fonctions CRUD + rapport
└── README.md
```

## Installation & exécution

> Prérequis : **Python 3.10+** recommandé.

```bash
# 1) Cloner le projet
git clone https://github.com/<votre-user>/mini_erp_etudiant.git
cd mini_erp_etudiant

# 2) (Optionnel) Créer un venv
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

# 3) Installer la dépendance optionnelle (tableaux jolis)
pip install tabulate

# 4) Lancer
python main.py
```

> La base SQLite est créée automatiquement sous le nom **mini_erp.db** dans le répertoire courant.

## Exemples d’utilisation
```text
=== MINI ERP ÉTUDIANT ===
1. Ajouter un produit
2. Mettre à jour le stock (entrée/sortie)
3. Créer une tâche
4. Voir les produits
5. Voir les tâches
6. Mettre à jour le statut d'une tâche
7. Générer un rapport
8. Quitter
```

## Idées d’extensions (roads to Odoo)
- Catégories hiérarchiques & reporting par catégorie
- Mouvement de stock (journal des entrées/sorties)
- Export CSV/PDF des rapports
- API/Interface web **Flask** puis **FastAPI**
- Authentification simple (utilisateurs/roles)
- Déploiement sur **Render** ou **Railway**

---

© 2025 – Jacques René Bilong Bi Bilong. Projet éducatif.
