
import json


class EventCatalog:

    def __init__(self, json_path):
       
        with open(json_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        self.categories = data["categories"]

    def get_categories(self):
        return list(self.categories.keys())

    def get_options(self, category):
        if category not in self.categories:
            raise KeyError(f"Category '{category}' does not exist.")

        return self.categories[category]["options"]

    def get_pricing_type(self, category):
        if category not in self.categories:
            raise KeyError(f"Category '{category}' does not exist.")

        return self.categories[category]["pricing_type"]

    def calculate_item_cost(self, category, option, guest_count):
        pricing_type = self.get_pricing_type(category)

        if pricing_type == "per_guest":
            multiplier = guest_count

        elif pricing_type == "fixed":
            multiplier = 1

        else:
            raise ValueError(
                f"Unsupported pricing type: {pricing_type}"
            )

        return {
            "min_cost": option["min_cost"] * multiplier,
            "base_cost": option["base_cost"] * multiplier,
            "max_cost": option["max_cost"] * multiplier
        }
