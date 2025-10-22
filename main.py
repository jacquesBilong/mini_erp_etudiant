# main.py
# -----------------
# Console entrypoint for the Mini ERP Étudiant.
# Provides a simple interactive menu to manage products, stock, and tasks.
from typing import Any, List
from database import init_db, add_product, update_stock, list_products, add_task, list_tasks, update_task_status, generate_report

# Pretty printing helper: try to use tabulate if available, else fallback.
def print_table(headers: List[str], rows: List[List[Any]]) -> None:
    try:
        from tabulate import tabulate
        print(tabulate(rows, headers=headers, tablefmt="github"))
    except Exception:
        # simple fallback
        print(" | ".join(headers))
        print("-" * (len(" | ".join(headers))))
        for r in rows:
            print(" | ".join(str(x) for x in r))

def prompt_int(msg: str) -> int:
    while True:
        try:
            return int(input(msg).strip())
        except ValueError:
            print("Veuillez entrer un entier valide.")

def prompt_float(msg: str) -> float:
    while True:
        try:
            return float(input(msg).strip().replace(",", "."))
        except ValueError:
            print("Veuillez entrer un nombre valide.")

def menu():
    print("\n=== MINI ERP ÉTUDIANT ===")
    print("1. Ajouter un produit")
    print("2. Mettre à jour le stock (entrée/sortie)")
    print("3. Créer une tâche")
    print("4. Voir les produits")
    print("5. Voir les tâches")
    print("6. Mettre à jour le statut d'une tâche")
    print("7. Générer un rapport")
    print("8. Quitter")

def main():
    # Ensure DB exists
    init_db()

    while True:
        menu()
        choice = input("\n> ").strip()

        if choice == "1":
            name = input("Nom du produit : ").strip()
            category = input("Catégorie : ").strip()
            quantity = prompt_int("Quantité : ")
            price = prompt_float("Prix unitaire (€) : ")
            pid = add_product(name, category, quantity, price)
            print(f"✅ Produit #{pid} ajouté avec succès !")

        elif choice == "2":
            product_id = prompt_int("ID du produit : ")
            delta = prompt_int("Variation de stock (ex: +3 ou -2) : ")
            try:
                update_stock(product_id, delta)
                print("✅ Stock mis à jour.")
            except Exception as e:
                print(f"❌ Erreur : {e}")

        elif choice == "3":
            description = input("Description de la tâche : ").strip()
            assignee = input("Responsable : ").strip()
            status = input("Statut (À faire / En cours / Terminé) [À faire] : ").strip() or "À faire"
            tid = add_task(description, assignee, status)
            print(f"✅ Tâche #{tid} créée.")

        elif choice == "4":
            rows = list_products()
            if not rows:
                print("Aucun produit pour le moment.")
            else:
                headers = ["ID", "Nom", "Catégorie", "Qté", "Prix (€)", "Créé", "MAJ"]
                data = [[r["id"], r["name"], r["category"], r["quantity"], f'{r["price"]:.2f}', r["created_at"], r["updated_at"]] for r in rows]
                print_table(headers, data)

        elif choice == "5":
            rows = list_tasks()
            if not rows:
                print("Aucune tâche pour le moment.")
            else:
                headers = ["ID", "Description", "Responsable", "Statut", "Créé", "MAJ"]
                data = [[r["id"], r["description"], r["assignee"], r["status"], r["created_at"], r["updated_at"]] for r in rows]
                print_table(headers, data)

        elif choice == "6":
            task_id = prompt_int("ID de la tâche : ")
            status = input("Nouveau statut (À faire / En cours / Terminé) : ").strip()
            try:
                update_task_status(task_id, status)
                print("✅ Statut de la tâche mis à jour.")
            except Exception as e:
                print(f"❌ Erreur : {e}")

        elif choice == "7":
            threshold = prompt_int("Seuil de rupture/alerte (ex: 1) : ")
            rpt = generate_report(threshold)
            print("\n=== RAPPORT DE GESTION ===")
            print(f"- Articles distincts (SKUs) : {rpt['total_skus']}")
            print(f"- Nombre total d'unités : {rpt['total_units']}")
            print(f"- Valeur totale du stock (€) : {rpt['inventory_value']:.2f}")
            # Low stock
            low = rpt["low_stock"]
            if low:
                print("\nArticles en rupture / bas stock :")
                headers = ["ID", "Nom", "Qté"]
                data = [[p["id"], p["name"], p["quantity"]] for p in low]
                print_table(headers, data)
            else:
                print("\nAucun article en dessous du seuil.")
            # Tasks
            print("\nTâches par statut :")
            for st, n in rpt["task_counts"].items():
                print(f"- {st}: {n}")
            # Pending
            pend = rpt["pending_tasks"]
            if pend:
                print("\nDernières tâches non terminées :")
                headers = ["ID", "Description", "Responsable", "Statut"]
                data = [[t["id"], t["description"], t["assignee"], t["status"]] for t in pend]
                print_table(headers, data)

        elif choice == "8":
            print("À bientôt 👋")
            break

        else:
            print("Choix invalide.")

if __name__ == "__main__":
    main()
