f = open("dosya.txt", "w")
print("Dosya: ", f.name)

print("Kapalı mı değil mi : ", f.closed)
print("Erişim modu : ", f.mode)
with open("dosya.txt",'w',encoding = 'utf-8') as f:
   f.write("ilk satır file\n")
   f.write("Bu bir dosyadır\n\n")
   f.write("burası da üçüncü değil dördüncü satır\n")
with open("dosya.txt",'r',encoding = 'utf-8') as f:
   print(f.read())