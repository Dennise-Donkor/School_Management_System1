total_batches = 5
flour_per_batch = 2

total_flour_needed = flour_per_batch * total_batches

initial_flour_stock = 10 # cups
remaining_flour = initial_flour_stock - total_flour_needed

flour_cost_per_cup = 1.50
cost_flour_per_batch = flour_per_batch * flour_cost_per_cup

sugar_per_batch = 1  
sugar_cost_per_cup = 0.80
total_cost_sugar = sugar_per_batch * total_batches * sugar_cost_per_cup

print("Total batches: " + str(total_batches))
print("Flour needed per batch: " + str(flour_per_batch) + " cups")
print("Total flour needed: " + str(total_flour_needed) + " cups")
print("Remaining flour in stock: " + str(remaining_flour) + " cups")
print("Cost of flour per batch: $" + str(cost_flour_per_batch))
print("Total cost of sugar for all batches: $" + str(total_cost_sugar))



