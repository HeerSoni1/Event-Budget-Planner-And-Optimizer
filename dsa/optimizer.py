from itertools import product
from dsa.lookup import EventCatalog


class BudgetOptimizer:
    def __init__(self, catalog: EventCatalog):
        
        self.catalog = catalog

    def compute_weighted_allocation(self, total_budget: float, priorities: dict) -> dict:
       
        total_weight = sum(priorities.values())
        if total_weight == 0:
            raise ValueError("Total priority weight must be greater than zero.")

        allocation = {}
        for category, weight in priorities.items():
            ratio = weight / total_weight
            allocation[category] = round(total_budget * ratio, 2)

        return allocation

    def _score_proposal(self, items: dict, priorities: dict, mode: str) -> float:
      
        total_base_cost = sum(item["scaled_costs"]["base_cost"] for item in items.values())
        total_risk = sum(item["risk_score"] for item in items.values())
        weighted_quality = sum(
            item["quality_score"] * priorities.get(category, 1)
            for category, item in items.items()
        )

        if mode == "quality_focused":
            # Highest weighted quality wins; slight tie-breaker for lower risk
            return weighted_quality - (total_risk * 0.5)
        elif mode == "low_risk":
            
            return (-total_risk * 10) + (weighted_quality * 0.5)
        elif mode == "budget_saver":
            
            return -total_base_cost
        else:
            raise ValueError(f"Unknown optimization mode: {mode}")

    def generate_proposals(
        self,
        total_budget: float,
        guest_count: int,
        priorities: dict,
        city: str,
        min_quality: int = 1
    ) -> dict:
        
        categories = self.catalog.get_categories()

        category_choices = []
        for cat in categories:
            valid_opts = []
            for opt in self.catalog.get_valid_options(cat, city, guest_count):
                if opt["quality_score"] >= min_quality:
                    scaled = self.catalog.calculate_item_cost(cat, opt, guest_count)
                    valid_opts.append({
                        "category": cat,
                        "name": opt["name"],
                        "city": opt["city"],
                        "demo": opt.get("demo", False),
                        "capacity": opt.get("capacity"),
                        "quality_score": opt["quality_score"],
                        "risk_score": opt["risk_score"],
                        "scaled_costs": scaled
                    })
            if not valid_opts:
                raise ValueError(
                    f"No '{cat}' option in {city} for {guest_count} guests "
                    f"with quality {min_quality} or more."
                )
            category_choices.append(valid_opts)

        modes = ["quality_focused", "low_risk", "budget_saver"]
        best_proposals = {mode: None for mode in modes}
        best_scores = {mode: float("-inf") for mode in modes}

        
        for combo in product(*category_choices):
            total_base = sum(item["scaled_costs"]["base_cost"] for item in combo)

            
            if total_base > total_budget:
                continue

            proposal_dict = {item["category"]: item for item in combo}

            for mode in modes:
                score = self._score_proposal(proposal_dict, priorities, mode)
                if score > best_scores[mode]:
                    best_scores[mode] = score
                    best_proposals[mode] = proposal_dict

       
        return best_proposals