from dsa.lookup import EventCatalog


class BudgetForecaster:
    def __init__(self, catalog: EventCatalog):
        
        self.catalog = catalog

    def forecast_proposal(self, proposal: dict, total_budget: float) -> dict:
       
        optimistic = 0.0
        expected = 0.0
        pessimistic = 0.0

        for item in proposal.values():
            scaled = item["scaled_costs"]
            optimistic += scaled["min_cost"]
            expected += scaled["base_cost"]
            pessimistic += scaled["max_cost"]

        remaining_budget = total_budget - expected
        contingency_buffer = pessimistic - expected
        exceeds_budget_in_worst_case = pessimistic > total_budget

        return {
            "optimistic_total": round(optimistic, 2),
            "expected_total": round(expected, 2),
            "pessimistic_total": round(pessimistic, 2),
            "remaining_budget": round(remaining_budget, 2),
            "contingency_buffer": round(contingency_buffer, 2),
            "utilization_pct": round((expected / total_budget) * 100, 1) if total_budget > 0 else 0.0,
            "exceeds_budget_in_worst_case": exceeds_budget_in_worst_case,
        }

    def simulate_what_if(
        self,
        proposal: dict,
        base_guests: int,
        extra_guests: int = 0,
        new_budget: float | None = None,
    ) -> dict:
      
        new_guests = base_guests + extra_guests
        if base_guests <= 0 or new_guests < 0:
            raise ValueError("Guest counts must be valid non-negative numbers.")

        new_expected = 0.0
        new_pessimistic = 0.0

        for category, item in proposal.items():
            scaled = item["scaled_costs"]
            pricing_type = self.catalog.get_pricing_type(category)

            if pricing_type == "per_guest":
                factor = new_guests / base_guests
                new_expected += scaled["base_cost"] * factor
                new_pessimistic += scaled["max_cost"] * factor
            else:
                # Fixed-price categories (e.g., venue, photography) stay the same
                new_expected += scaled["base_cost"]
                new_pessimistic += scaled["max_cost"]

        result = {
            "new_guests": new_guests,
            "new_expected_total": round(new_expected, 2),
            "new_pessimistic_total": round(new_pessimistic, 2),
        }

        if new_budget is not None:
            result["new_remaining_budget"] = round(new_budget - new_expected, 2)
            result["within_budget"] = new_expected <= new_budget

        return result