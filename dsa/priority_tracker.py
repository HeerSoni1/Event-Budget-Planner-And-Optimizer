
import heapq


class PriorityTracker:

    def get_top_cost_drivers(self, proposal, k=3):
     
        heap = []

        for category, item in proposal.items():
            base_cost = item["base_cost"]

            heapq.heappush(heap, (-base_cost, category))

   
        result = []

        for i in range(min(k, len(heap))):
            negative_cost, category = heapq.heappop(heap)

            result.append({
                "category": category,
                "base_cost": -negative_cost
            })

        return result

    def get_top_risk_drivers(self, proposal, k=3):

        heap = []


        for category, item in proposal.items():
            risk_score = item["risk_score"]

            heapq.heappush(heap, (-risk_score, category))

 
        result = []

        for i in range(min(k, len(heap))):
            negative_risk, category = heapq.heappop(heap)

            result.append({
                "category": category,
                "risk_score": -negative_risk
            })

        return result
