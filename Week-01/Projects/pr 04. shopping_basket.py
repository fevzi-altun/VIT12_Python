products = {"apple": 3,"banana": 5,"bread": 2,"milk": 4}

basket = []
total_price = 0

# Vraag de gebruiker om 3 producten met een for-loop
for i in range(1, 4):
    item = input(f"Voer product {i} in (apple, banana, bread, milk): ").strip().lower()

    # Controleer of het product bestaat in de dictionary
    while item not in products:
        print(f"Warning: '{item}' does not exist in products.")
        item = input(f"Voer product {i} in (apple, banana, bread, milk): ")
    
    basket.append(item)
    total_price += products[item]
           

# Druk het winkelmandje en de totaalprijs af
print("Your basket:", ", ".join(basket))
print(f"Total price: {total_price} TL")