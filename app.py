"""YieldPulse — Table Banking & Growth Ledger Server
===================================================
A single-file Python backend using the standard library + NumPy for 
vectorized growth computations.

Run:
    python app.py
"""

import json
import time
import random
import threading
import webbrowser
import http.server
import socketserver
from pathlib import Path

import numpy as np

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / 'data.json'
RESULTS_PATH = BASE_DIR / 'results.json'
PORT = 8000

MONTHLY_GROWTH_RATE = 0.015  # 1.5% monthly compound yield
NUM_MONTHS = 24  # 24-month horizon

FIRST_NAMES = [
    "Joseph", "Levis", "Everlyn", "Fabian", "Boaz", "Karen", "Ndinda", "Brian", 
    "Mercy", "Ian", "Faith", "Kevin", "Cynthia", "Dennis", "Sharon", "Collins", 
    "Brenda", "Eric", "Joy", "Victor", "Diana", "Emmanuel", "Linet", "Felix", 
    "Sheila", "Evans", "Irene", "Kelvin", "Pauline", "Martin", "Ruth", "Vincent", 
    "Grace", "David", "Alice", "Peter", "Lucy", "John", "Mary", "Samuel", 
    "Jane", "Daniel", "Agnes", "Stephen", "Esther", "Michael", "Sarah", "Paul", 
    "Ann", "James"
]


random.seed(42)  # For reproducible simulation fallback


def generate_data():
    """Generate 50 simulated YieldPulse members with realistic 24-month histories."""
    members = []
    used_names = random.sample(FIRST_NAMES, len(FIRST_NAMES))

    for i in range(50):
        name = used_names[i % len(used_names)]
        if i >= len(used_names):
            name = f"{name} {i}"

        base_contribution = random.choice([500, 800, 1000, 1500, 2000, 3000, 5000])
        join_month = random.choices([0, 0, 0, 1, 2, 3, 6], weights=[50, 20, 10, 10, 5, 3, 2])[0]

        history = []
        for month in range(NUM_MONTHS):
            if month < join_month:
                history.append(0)
            elif random.random() < 0.07:  # 7% probability of missed payment
                history.append(0)
            else:
                variation = random.uniform(0.9, 1.1)
                history.append(round(base_contribution * variation, 2))

        # Ensure some members have at least one missed payment for realistic group dynamics.
        missed_after_join = sum(1 for idx, amount in enumerate(history) if idx >= join_month and amount == 0)
        if missed_after_join == 0 and random.random() < 0.65:
            missed_month = random.randint(join_month, NUM_MONTHS - 1)
            history[missed_month] = 0

        members.append({
            "id": i + 1,
            "name": name,
            "join_month": join_month,
            "monthly_contribution": base_contribution,
            "history": history
        })

    data = {
        "chama_name": "YieldPulse Chama",
        "members": members,
        "months_tracked": NUM_MONTHS,
        "monthly_growth_rate": MONTHLY_GROWTH_RATE,
    }

    with open(DATA_PATH, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
    print(f"Generated {DATA_PATH.name} with {len(members)} members.")
    return data


def load_data():
    """Load existing data.json or generate a new dataset if missing."""
    if DATA_PATH.exists():
        with open(DATA_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    return generate_data()


# ---------------------------------------------------------------------
# Growth Calculators (Vectorized vs Python Native)
# ---------------------------------------------------------------------

def calculate_growth_naive(contributions, monthly_growth_rate):
    """Iterative Python loops calculation."""
    results = []
    for member_contributions in contributions:
        balance = 0.0
        member_results = []
        for amount in member_contributions:
            balance = (balance + float(amount)) * (1 + monthly_growth_rate)
            member_results.append(balance)
        results.append(member_results)
    return results


def calculate_growth_vectorised(contributions, monthly_growth_rate):
    """NumPy vectorized matrix calculation."""
    contributions = np.asarray(contributions, dtype=float)
    num_members, num_months = contributions.shape
    balances = np.zeros(num_members, dtype=float)
    history = np.zeros_like(contributions, dtype=float)

    for month in range(num_months):
        balances = (balances + contributions[:, month]) * (1 + monthly_growth_rate)
        history[:, month] = balances

    return history


def run_benchmark():
    """Benchmark matrix vectorization performance against standard loops."""
    rng = np.random.default_rng(seed=7)
    scale_members, scale_months = 4000, 60
    synthetic = rng.integers(500, 5000, size=(scale_members, scale_months))

    start = time.perf_counter()
    calculate_growth_naive(synthetic.tolist(), MONTHLY_GROWTH_RATE)
    naive_time = time.perf_counter() - start

    start = time.perf_counter()
    calculate_growth_vectorised(synthetic, MONTHLY_GROWTH_RATE)
    vectorised_time = time.perf_counter() - start

    speedup = round(naive_time / vectorised_time, 1) if vectorised_time > 0 else 1.0

    return {
        "scale_members": scale_members,
        "scale_months": scale_months,
        "naive_seconds": round(naive_time, 4),
        "vectorised_seconds": round(vectorised_time, 4),
        "speedup": speedup,
    }


# ---------------------------------------------------------------------
# Ledger Processing
# ---------------------------------------------------------------------

def build_results(data):
    """Process raw ledger history into calculated financial metrics."""
    members = data["members"]
    months = data.get("months_tracked", NUM_MONTHS)
    rate = float(data.get("monthly_growth_rate", MONTHLY_GROWTH_RATE))

    contribution_matrix = [
        [float(x) for x in member["history"]] for member in members
    ]

    balance_matrix = calculate_growth_vectorised(contribution_matrix, rate)

    member_results = []
    for i, member in enumerate(members):
        history = np.asarray(contribution_matrix[i], dtype=float)
        balances = balance_matrix[i]

        total_contributed = float(history.sum())
        months_paid = int(np.count_nonzero(history))

        join_month = int(member.get("join_month", 0))
        post_join_history = history[join_month:]
        missed_after_join = int(np.count_nonzero(post_join_history == 0))

        final_balance = float(balances[-1])
        growth_earned = final_balance - total_contributed

        member_results.append({
            "id": member["id"],
            "name": member["name"],
            "monthly_contribution": float(
                member.get("monthly_contribution", member.get("monthly_contributions", 0))
            ),
            "join_month": join_month,
            "months_paid": months_paid,
            "missed_payments": missed_after_join,
            "total_contributed": round(total_contributed, 2),
            "growth_earned": round(growth_earned, 2),
            "final_balance": round(final_balance, 2),
            "contribution_history": [round(float(x), 2) for x in history],
            "balance_history": [round(float(x), 2) for x in balances],
        })

    monthly_results = []
    group_balances = np.sum(balance_matrix, axis=0)
    group_contributions = np.sum(np.asarray(contribution_matrix), axis=0)

    for month in range(months):
        active_members = int(np.count_nonzero(np.asarray(contribution_matrix)[:, month]))
        monthly_results.append({
            "month": month + 1,
            "contributions": round(float(group_contributions[month]), 2),
            "group_balance": round(float(group_balances[month]), 2),
            "growth_earned_to_date": round(
                float(group_balances[month] - group_contributions[: month + 1].sum()), 2
            ),
            "active_members": active_members,
        })

    total_contributed = sum(m["total_contributed"] for m in member_results)
    final_balance = sum(m["final_balance"] for m in member_results)

    return {
        "chama_name": data.get("chama_name", "YieldPulse Chama"),
        "months_tracked": months,
        "monthly_growth_rate": rate,
        "member_count": len(member_results),
        "summary": {
            "total_contributed": round(total_contributed, 2),
            "total_growth": round(final_balance - total_contributed, 2),
            "final_group_balance": round(final_balance, 2),
            "average_member_balance": round(final_balance / len(member_results), 2) if member_results else 0,
            "total_months_paid": sum(m["months_paid"] for m in member_results),
            "total_missed_payments": sum(m["missed_payments"] for m in member_results),
        },
        "members": member_results,
        "monthly": monthly_results,
        "benchmark": run_benchmark(),
    }


def write_results(results):
    """Save processed computation results to results.json."""
    with open(RESULTS_PATH, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    """Suppress access logs from HTTP server output."""
    def log_message(self, format, *args):
        pass


def serve():
    """Start standard HTTP server on designated port."""
    with socketserver.TCPServer(("", PORT), QuietHandler) as server:
        print(f"YieldPulse Engine active at http://localhost:{PORT}")
        server.serve_forever()


def main():
    data = load_data()
    results = build_results(data)
    write_results(results)

    print(f"Loaded {len(data['members'])} members into YieldPulse Ledger.")
    print(f"Results serialized to {RESULTS_PATH.name}.")
    print(f"Total Capital Contributed: KSh {results['summary']['total_contributed']:,.2f}")
    print(f"Final Group Portfolio:    KSh {results['summary']['final_group_balance']:,.2f}")
    print(f"NumPy Acceleration:      {results['benchmark']['speedup']}x Speedup over naive loops")

    server_thread = threading.Thread(target=serve, daemon=True)
    server_thread.start()

    threading.Timer(0.8, lambda: webbrowser.open(f"http://localhost:{PORT}/index.html")).start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nYieldPulse server shut down.")


if __name__ == "__main__":
    main()
