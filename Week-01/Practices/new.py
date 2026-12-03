aas = ["deneme", "den","ben"]
baas = list(a*2 for x in aas if isinstance(x, str)  for a in x)
print(baas)