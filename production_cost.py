planned_quantity = 200
actual_quantity = 188

flour_cost = 40 * 45
labour_cost = 1200
power_cost = 600

total_known_cost = flour_cost + labour_cost + power_cost

cost_per_packet = total_known_cost / actual_quantity

print("PRODUCTION COST REPORT")
print("-------------------------")
print("Flour Cost: Rs.", flour_cost)
print("Labour Cost: Rs.", labour_cost)
print("Gas and Power Cost: Rs.", power_cost)
print("Total Known Cost: Rs.",total_known_cost)
print("Actual Production:", actual_quantity)
print("Known Cost per packet: Rs.", round(cost_per_packet, 2))
