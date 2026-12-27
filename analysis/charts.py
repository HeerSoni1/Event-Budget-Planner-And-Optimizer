import os
from typing import Any, Dict, List, Optional
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker


class ChartGenerator:
    def __init__(self, output_dir: str = "output_charts", show_plots: bool = False):
        self.output_dir = output_dir
        self.show_plots = show_plots
        os.makedirs(self.output_dir, exist_ok=True)
        plt.rcParams.update({
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.alpha": 0.25,
            "font.size": 10,
        })

    @staticmethod
    def _format_inr(amount: float) -> str:
        n = int(round(amount))
        s = str(abs(n))
        if len(s) > 3:
            last3 = s[-3:]
            rest = s[:-3]
            groups = []
            while len(rest) > 2:
                groups.insert(0, rest[-2:])
                rest = rest[:-2]
            if rest:
                groups.insert(0, rest)
            formatted = ",".join(groups) + "," + last3
        else:
            formatted = s
        return f"-₹{formatted}" if n < 0 else f"₹{formatted}"

    @staticmethod
    def _extract_category_costs(proposal: Dict[str, Any]) -> Dict[str, float]:
        costs: Dict[str, float] = {}
        for category, item in proposal.items():
            if isinstance(item, dict):
                scaled = item.get("scaled_costs")
                cost_val = float(scaled["base_cost"]) if isinstance(scaled, dict) and "base_cost" in scaled else float(item.get("base_cost", 0.0))
                if cost_val > 0:
                    costs[category.replace("_", " ").title()] = cost_val
            elif isinstance(item, (int, float)) and item > 0:
                costs[category.replace("_", " ").title()] = float(item)
        return costs

    def _save_and_finish(self, fig: plt.Figure, filename: str) -> str:
        filepath = os.path.join(self.output_dir, filename)
        fig.tight_layout()
        fig.savefig(filepath, dpi=150, bbox_inches="tight")
        if self.show_plots:
            plt.show()
        plt.close(fig)
        return filepath

    def plot_budget_breakdown(
        self,
        proposal: dict,
        title: str = "Budget Breakdown by Category",
        chart_type: str = "pie",
    ) -> str:
        costs = self._extract_category_costs(proposal)
        if not costs:
            raise ValueError("No valid category costs found in `proposal`.")

        sorted_items = sorted(costs.items(), key=lambda x: x[1], reverse=True)
        labels = [k for k, _ in sorted_items]
        values = [v for _, v in sorted_items]
        total = sum(values)

        colors = ["#2563EB", "#10B981", "#F59E0B", "#EF4444", "#8B5CF6", "#06B6D4", "#64748B"]
        fig, ax = plt.subplots(figsize=(8.5, 5.2))

        if chart_type.lower() == "bar":
            bars = ax.barh(labels[::-1], values[::-1], color=colors[:len(labels)][::-1], edgecolor="none")
            ax.set_xlabel("Expected Cost (₹)")
            ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, _: self._format_inr(x)))
            for bar, val in zip(bars, values[::-1]):
                pct = (val / total) * 100
                ax.text(
                    bar.get_width() + (total * 0.01),
                    bar.get_y() + bar.get_height() / 2,
                    f"{self._format_inr(val)} ({pct:.1f}%)",
                    va="center",
                    fontsize=9,
                )
            ax.set_xlim(0, max(values) * 1.28)
        else:
            wedges, _, autotexts = ax.pie(
                values,
                labels=None,
                autopct=lambda pct: f"{pct:.1f}%" if pct >= 4 else "",
                startangle=140,
                colors=colors[:len(labels)],
                pctdistance=0.78,
                wedgeprops={"width": 0.45, "edgecolor": "white", "linewidth": 2},
            )
            for t in autotexts:
                t.set_fontsize(9)
                t.set_fontweight("bold")
            legend_labels = [f"{lbl}: {self._format_inr(val)}" for lbl, val in zip(labels, values)]
            ax.legend(
                wedges,
                legend_labels,
                title="Categories",
                loc="center left",
                bbox_to_anchor=(1, 0.5),
                frameon=False,
            )
            ax.text(0, 0, f"Total\n{self._format_inr(total)}", ha="center", va="center", fontsize=10, fontweight="bold")
            ax.grid(False)

        ax.set_title(title, fontsize=13, fontweight="bold", pad=14)
        safe_name = "".join(c if c.isalnum() else "_" for c in title.lower()).strip("_")
        return self._save_and_finish(fig, f"{safe_name}.png")

    def plot_cost_forecast(
        self,
        forecast: dict,
        total_budget: float,
        title: str = "Will I Go Over Budget?",
    ) -> str:
        optimistic = float(forecast["optimistic_total"])
        expected = float(forecast["expected_total"])
        pessimistic = float(forecast["pessimistic_total"])

        labels = ["Best Case\n(Optimistic)", "Most Likely\n(Expected)", "Worst Case\n(Pessimistic)"]
        values = [optimistic, expected, pessimistic]
        bar_colors = ["#10B981" if v <= total_budget else "#EF4444" for v in values]

        fig, ax = plt.subplots(figsize=(8, 5))
        bars = ax.bar(labels, values, color=bar_colors, width=0.52, zorder=3)

        ax.axhline(
            total_budget,
            color="#1E293B",
            linestyle="--",
            linewidth=1.8,
            zorder=4,
            label=f"Target Budget ({self._format_inr(total_budget)})",
        )

        y_max = max(max(values), total_budget) * 1.18
        ax.set_ylim(0, y_max)
        ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, _: self._format_inr(x)))
        ax.set_ylabel("Total Cost (₹)")

        for bar, val in zip(bars, values):
            diff = val - total_budget
            status = f"+{self._format_inr(diff)} over" if diff > 0 else f"{self._format_inr(abs(diff))} left"
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + (y_max * 0.015),
                f"{self._format_inr(val)}\n({status})",
                ha="center",
                va="bottom",
                fontsize=9,
                fontweight="bold",
            )

        ax.set_title(title, fontsize=13, fontweight="bold", pad=14)
        ax.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#E2E8F0")
        return self._save_and_finish(fig, "cost_forecast.png")

    def plot_guest_sensitivity(
        self,
        forecaster: Any,
        proposal: dict,
        base_guests: int,
        guest_counts: List[int],
        total_budget: Optional[float] = None,
        title: str = "Expected Cost vs. Guest Count",
    ) -> str:
        if not guest_counts:
            raise ValueError("`guest_counts` list cannot be empty.")

        sorted_guests = sorted(guest_counts)
        expected_costs: List[float] = []

        for g in sorted_guests:
            result = forecaster.simulate_what_if(
                proposal=proposal,
                base_guests=base_guests,
                extra_guests=g - base_guests,
                new_budget=total_budget,
            )
            expected_costs.append(float(result["new_expected_total"]))

        fig, ax = plt.subplots(figsize=(8.2, 5))
        ax.plot(
            sorted_guests,
            expected_costs,
            marker="o",
            markersize=7,
            linewidth=2.4,
            color="#2563EB",
            label="Expected Total Cost",
            zorder=3,
        )

        y_offset = (max(expected_costs) - min(expected_costs) + 1) * 0.04
        for g, c in zip(sorted_guests, expected_costs):
            ax.text(g, c + y_offset, self._format_inr(c), ha="center", va="bottom", fontsize=8.5)

        if total_budget is not None:
            ax.axhline(
                total_budget,
                color="#EF4444",
                linestyle="--",
                linewidth=1.6,
                label=f"Target Budget ({self._format_inr(total_budget)})",
            )

        ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, _: self._format_inr(x)))
        ax.set_xlabel("Number of Guests")
        ax.set_ylabel("Total Expected Cost (₹)")
        ax.set_title(title, fontsize=13, fontweight="bold", pad=14)
        ax.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#E2E8F0")
        return self._save_and_finish(fig, "guest_sensitivity.png")


if __name__ == "__main__":
    from dsa.lookup import EventCatalog
    from optimizer import BudgetOptimizer
    from forecaster import BudgetForecaster

    catalog = EventCatalog("event_options.json")
    optimizer = BudgetOptimizer(catalog)
    forecaster = BudgetForecaster(catalog)

    total_budget = 500000
    base_guests = 150
    priorities = {"venue": 3, "catering": 5, "decor": 2}

    proposals = optimizer.generate_proposals(total_budget, base_guests, priorities)
    best = proposals["quality_focused"]
    forecast = forecaster.forecast_proposal(best, total_budget)

    charts = ChartGenerator(output_dir="output_charts", show_plots=True)

    p1 = charts.plot_budget_breakdown(best, title="Budget Breakdown", chart_type="pie")
    p2 = charts.plot_cost_forecast(forecast, total_budget)
    p3 = charts.plot_guest_sensitivity(
        forecaster,
        best,
        base_guests=base_guests,
        guest_counts=[100, 150, 200, 250],
        total_budget=total_budget,
    )

    print("Saved charts:", p1, p2, p3)
