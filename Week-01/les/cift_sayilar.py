kareler =[]
for i in range(1,20):
    if i % 2 == 0:
        kareler.append(i**2)
print(f"{type(kareler)} tipindeki degiskenimizin icerigi:\n {kareler}") 