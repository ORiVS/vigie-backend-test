import argparse
import json
from datetime import datetime, date
from typing import List, Dict, Any, Tuple, Optional


def parse_created_at(value: str) -> Optional[datetime]:
    """
    Parse une date  avec éventuellement un suffixe 'Z'.
    Retourne un datetime ou None si le format est invalide.
    """
    if not value:
        return None
    if value.endswith("Z"):
        value = value.replace("Z", "+00:00")
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


def load_orders(path: str, from_date: Optional[date] = None) -> Tuple[List[Dict[str, Any]], List[str]]:
    """
    Lit le fichier JSONL et applique éventuellement un filtre sur created_at >= from_date.
    """
    orders: List[Dict[str, Any]] = []
    parse_errors: List[str] = []

    with open(path, "r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue

            try:
                obj = json.loads(line)
            except json.JSONDecodeError as e:
                parse_errors.append(f"Ligne {line_no}: JSON invalide ({e})")
                continue

            created_at_str = obj.get("created_at")
            created_at_dt = parse_created_at(created_at_str) if created_at_str else None
            if created_at_dt is None:
                parse_errors.append(f"Ligne {line_no}: created_at manquant ou invalide")
                continue

            if from_date is not None and created_at_dt.date() < from_date:
                continue

            # On stocke le datetime parsé si besoin plus tard
            obj["_created_at_dt"] = created_at_dt
            orders.append(obj)

    return orders, parse_errors

def is_suspicious(order: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    Détermine si une commande est suspecte et pourquoi.
    """
    reasons: List[str] = []

    amount = order.get("amount_cents")
    marketplace = order.get("marketplace")

    # Vérification du montant
    if amount is None:
        reasons.append("montant manquant")
    else:
        try:
            amount_int = int(amount)
            if amount_int < 0:
                reasons.append(f"montant négatif ({amount_int})")
        except (TypeError, ValueError):
            reasons.append("montant non entier")

    # Vérification de la marketplace
    if not marketplace:
        reasons.append("marketplace vide ou manquante")

    return (len(reasons) > 0), reasons


def compute_revenue(orders: List[Dict[str, Any]]) -> Tuple[int, Dict[str, int]]:
    """
    Calcule le revenu total (en cents) et le revenu par marketplace (en cents),
    en excluant les commandes suspectes.
    """
    total_cents = 0
    by_marketplace: Dict[str, int] = {}

    for order in orders:
        suspicious, _ = is_suspicious(order)
        if suspicious:
            continue

        amount = order.get("amount_cents")
        marketplace = order.get("marketplace")

        if amount is None or not marketplace:
            continue

        try:
            amount_int = int(amount)
        except (TypeError, ValueError):
            continue

        if amount_int <= 0:
            # ignorer les montants nuls ou négatifs
            continue

        total_cents += amount_int
        by_marketplace[marketplace] = by_marketplace.get(marketplace, 0) + amount_int

    return total_cents, by_marketplace

def cents_to_eur(cents: int) -> str:
    return f"{cents / 100:.2f} EUR"

def find_suspicious_orders(orders: List[Dict[str, Any]]) -> List[str]:
    """
    Construit des lignes de texte décrivant les commandes suspectes.
    """
    result: List[str] = []
    for order in orders:
        suspicious, reasons = is_suspicious(order)
        if suspicious:
            oid = order.get("id", "<sans-id>")
            reason_str = ", ".join(reasons)
            result.append(f"- {oid}: {reason_str}")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Vigie backend test - analyse des commandes JSONL"
    )
    parser.add_argument(
        "file",
        help="Chemin vers le fichier de commandes JSONL (orders.json)",
    )
    parser.add_argument(
        "--from",
        dest="from_date",
        help="Filtre optionnel sur la date (YYYY-MM-DD) pour le champ created_at",
    )
    args = parser.parse_args()

    from_date_obj: Optional[date] = None
    if args.from_date:
        try:
            from_date_obj = datetime.strptime(args.from_date, "%Y-%m-%d").date()
        except ValueError:
            print("Erreur: --from doit être au format YYYY-MM-DD")
            return

    orders, parse_errors = load_orders(args.file, from_date=from_date_obj)

    # Log des erreurs de parsing sur la sortie d'erreur
    import sys
    for err in parse_errors:
        print(f"[WARN] {err}", file=sys.stderr)

    total_cents, by_marketplace = compute_revenue(orders)
    suspicious_lines = find_suspicious_orders(orders)

    print(f"Total revenue: {cents_to_eur(total_cents)}\n")

    print("Revenue by marketplace:")
    for marketplace, revenue_cents in sorted(
        by_marketplace.items(),
        key=lambda kv: kv[1],
        reverse=True,
    ):
        print(f"- {marketplace}: {cents_to_eur(revenue_cents)}")

    print("\nSuspicious orders:")
    if suspicious_lines:
        for line in suspicious_lines:
            print(line)
    else:
        print("(none)")


if __name__ == "__main__":
    main()
