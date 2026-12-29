import pandas as pd
from dsa.lookup import EventCatalog
from dsa.optimizer import BudgetOptimizer
from dsa.priority_tracker import PriorityTracker
from analysis.forecaster import BudgetForecaster
from analysis.charts import ChartGenerator


def get_user_inputs(categories: list) -> dict:
    """Collects event details and 1-10 priority ratings from the user."""
    print("\n=== Intelligent Event Budget Optimizer & Forecaster ===")
    event_name = input("Enter Event Name (default: Grand Event): ").strip() or "Grand Event"
    total_budget = float(input("Enter Total Budget (INR): "))
    guest_count = int(input("Enter Number of Guests: "))

    print("\nRate the importance of each category (1 = Low, 10 = High):")
    priorities = {}
    for cat in categories:
        while True:
            try:
                rating = int(input(f"  {cat.capitalize()} (1-10): "))
                if 1 <= rating <= 10:
                    priorities[cat] = rating
                    break
                print("  Please enter a number between 1 and 10.")
            except ValueError:
                print("  Please enter a valid integer.")

    return {
        "event_name": event_name,
        "total_budget": total_budget,
        "guest_count": guest_count,
        "priorities": priorities,
    }


def display_proposal(
    mode_name: str,
    proposal: dict,
    forecast: dict,
    top_costs: list,
    top_risks: list,
    total_budget: float,
):
    """Prints a formatted proposal table, forecast summary, and top 3 drivers."""
    print("\n" + "=" * 60)
    print(f"PROPOSAL: {mode_name.replace('_', ' ').upper()}")
    print("=" * 60)

    if proposal is None:
        print("No valid combination fits within your budget. Try increasing your budget.")
        return

    # Build a clean Pandas table for display
    rows = []
    for cat, item in proposal.items():
        scaled = item["scaled_costs"]
        rows.append({
            "Category": cat.capitalize(),
            "Tier": item["tier"],
            "Quality": item["quality_score"],
            "Risk": item["risk_score"],
            "Min Cost (₹)": int(scaled["min_cost"]),
            "Expected Cost (₹)": int(scaled["base_cost"]),
            "Max Cost (₹)": int(scaled["max_cost"]),
        })

    df = pd.DataFrame(rows)
    print(df.to_string(index=False))

    # Forecast summary
    print("\n--- Budget Forecast Summary ---")
    print(f"Optimistic (Best Case)  : ₹{int(forecast['optimistic_total']):,}")
    print(f"Expected (Most Likely)  : ₹{int(forecast['expected_total']):,}")
    print(f"Pessimistic (Worst Case): ₹{int(forecast['pessimistic_total']):,}")
    print(f"Remaining Budget        : ₹{int(forecast['remaining_budget']):,} ({forecast['utilization_pct']}% utilized)")
    print(f"Recommended Buffer      : ₹{int(forecast['contingency_buffer']):,}")

    if forecast["exceeds_budget_in_worst_case"]:
        print(f"⚠ WARNING: Worst-case total exceeds your ₹{int(total_budget):,} budget!")

    # Top 3 drivers from PriorityTracker (Max-Heap)
    print("\nTop 3 Cost Drivers :", ", ".join([f"{cat.capitalize()} (₹{int(cost):,})" for cost, cat in top_costs]))
    print("Top 3 Risk Drivers :", ", ".join([f"{cat.capitalize()} (Risk {risk})" for risk, cat in top_risks]))


def main():
    # 1. Load catalog & initialize modules
    catalog = EventCatalog("data/event_options.json")
    optimizer = BudgetOptimizer(catalog)
    tracker = PriorityTracker()
    forecaster = BudgetForecaster(catalog)
    charts = ChartGenerator()

    # 2. Get inputs from user
    categories = catalog.get_categories()
    user_data = get_user_inputs(categories)

    event_name = user_data["event_name"]
    total_budget = user_data["total_budget"]
    guest_count = user_data["guest_count"]
    priorities = user_data["priorities"]

    # 3. Initial Weighted Budget Allocation
    print(f"\nInitial Priority-Based Allocation for '{event_name}':")
    allocation = optimizer.compute_weighted_allocation(total_budget, priorities)
    for cat, amount in allocation.items():
        print(f"  {cat.capitalize():<15}: ₹{int(amount):,}")

    # 4. Generate 3 Optimized Proposals
    proposals = optimizer.generate_proposals(
        total_budget=total_budget,
        guest_count=guest_count,
        priorities=priorities,
        min_quality=1,
    )

    # 5. Display each proposal with its forecast & top drivers
    for mode_name, proposal in proposals.items():
        if proposal is None:
            display_proposal(mode_name, None, {}, [], [], total_budget)
            continue

        forecast = forecaster.forecast_proposal(proposal, total_budget)
        top_costs = tracker.get_top_cost_drivers(proposal, k=3)
        top_risks = tracker.get_top_risk_drivers(proposal, k=3)

        display_proposal(mode_name, proposal, forecast, top_costs, top_risks, total_budget)

    # 6. Quick What-If Simulation & Charts (using Quality-Focused plan if available)
    selected_mode = "quality_focused" if proposals["quality_focused"] else "budget_saver"
    selected_proposal = proposals.get(selected_mode)

    if selected_proposal:
        print("\n--- What-If Check: +50 Extra Guests ---")
        what_if = forecaster.simulate_what_if(
            proposal=selected_proposal,
            base_guests=guest_count,
            extra_guests=50,
            new_budget=total_budget,
        )
        print(f"New Guest Count       : {what_if['new_guests']}")
        print(f"New Expected Total    : ₹{int(what_if['new_expected_total']):,}")
        print(f"New Pessimistic Total : ₹{int(what_if['new_pessimistic_total']):,}")
        print(f"Within Budget?        : {'Yes' if what_if['within_budget'] else 'No'}")

        show_charts = input("\nShow Matplotlib charts for the selected proposal? (y/n): ").strip().lower()
        if show_charts == "y":
            selected_forecast = forecaster.forecast_proposal(selected_proposal, total_budget)
            charts.plot_budget_breakdown(
                selected_proposal,
                title=f"{event_name} - Budget Breakdown ({selected_mode.replace('_', ' ').title()})",
            )
            charts.plot_cost_forecast(selected_forecast, total_budget)
            charts.plot_guest_sensitivity(
                forecaster=forecaster,
                proposal=selected_proposal,
                base_guests=guest_count,
                guest_counts=[guest_count, guest_count + 25, guest_count + 50, guest_count + 100],
                total_budget=total_budget,
            )


if __name__ == "__main__":
    main()