import json


class EventCatalog:

    def __init__(self, json_path):
       
        with open(json_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        self.categories = data["categories"]

    def get_categories(self):
        return list(self.categories.keys())

    def get_cities(self):
        cities = set()

        for category in self.categories:
            for option in self.get_options(category):
                cities.add(option["city"])

        return sorted(cities)

    def get_options(self, category):
        if category not in self.categories:
            raise KeyError(f"Category '{category}' does not exist.")

        return self.categories[category]["options"]

    def get_valid_options(self, category, city, guest_count):
        valid = []

        for option in self.get_options(category):
            if option["city"].lower() != city.lower():
                continue

            # capacity missing or null means "not known", so the option is kept
            capacity = option.get("capacity")
            if capacity is not None and capacity < guest_count:
                continue

            valid.append(option)

        return valid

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