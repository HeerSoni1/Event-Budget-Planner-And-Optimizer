import matplotlib.pyplot as plt
from analysis.forecaster import BudgetForecaster


class ChartGenerator:
    def plot_budget_breakdown(self, proposal: dict, title: str = "Event Budget Breakdown"):
        """
        Plots a bar chart showing each category's expected (base) cost.
        """
        categories = []
        costs = []

        for category, item in proposal.items():
            categories.append(category.capitalize())
            costs.append(item["scaled_costs"]["base_cost"])

        fig, ax = plt.subplots(figsize=(8, 5))
        bars = ax.bar(categories, costs, color="#4C78A8")

        ax.set_title(title)
        ax.set_xlabel("Category")
        ax.set_ylabel("Estimated Cost (INR)")
        ax.tick_params(axis="x", rotation=20)

        # Show exact cost values on top of each bar
        for bar in bars:
            height = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                height,
                f"₹{int(height):,}",
                ha="center",
                va="bottom",
                fontsize=9,
            )

        plt.tight_layout()
        plt.show()

    def plot_cost_forecast(
        self,
        forecast: dict,
        total_budget: float,
        title: str = "Cost Forecast vs Target Budget",
    ):
        """
        Plots Optimistic, Expected, and Pessimistic totals alongside
        a dashed horizontal line for the target budget.
        """
        labels = ["Optimistic\n(Best Case)", "Expected\n(Most Likely)", "Pessimistic\n(Worst Case)"]
        values = [
            forecast["optimistic_total"],
            forecast["expected_total"],
            forecast["pessimistic_total"],
        ]
        colors = ["#54A24B", "#4C78A8", "#E45756"]

        fig, ax = plt.subplots(figsize=(7, 5))
        bars = ax.bar(labels, values, color=colors)

        # Horizontal dashed line for the user's budget limit
        ax.axhline(
            y=total_budget,
            color="black",
            linestyle="--",
            linewidth=1.5,
            label=f"Target Budget (₹{int(total_budget):,})",
        )

        ax.set_title(title)
        ax.set_ylabel("Total Cost (INR)")
        ax.legend()

        for bar in bars:
            height = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                height,
                f"₹{int(height):,}",
                ha="center",
                va="bottom",
                fontsize=9,
            )

        plt.tight_layout()
        plt.show()

    def plot_guest_sensitivity(
        self,
        forecaster: BudgetForecaster,
        proposal: dict,
        base_guests: int,
        guest_counts: list,
        total_budget: float | None = None,
    ):
        """
        Plots a line chart showing how the expected total cost changes
        as the guest count increases.
        """
        expected_totals = []

        for guests in guest_counts:
            extra = guests - base_guests
            result = forecaster.simulate_what_if(
                proposal=proposal,
                base_guests=base_guests,
                extra_guests=extra,
                new_budget=total_budget,
            )
            expected_totals.append(result["new_expected_total"])

        fig, ax = plt.subplots(figsize=(8, 5))
        ax.plot(guest_counts, expected_totals, marker="o", color="#4C78A8", label="Expected Cost")

        if total_budget is not None:
            ax.axhline(
                y=total_budget,
                color="#E45756",
                linestyle="--",
                linewidth=1.5,
                label=f"Budget Limit (₹{int(total_budget):,})",
            )

        ax.set_title("Guest Count vs Expected Event Cost")
        ax.set_xlabel("Number of Guests")
        ax.set_ylabel("Expected Total Cost (INR)")
        ax.grid(True, linestyle=":", alpha=0.6)
        ax.legend()

        plt.tight_layout()
        plt.show()