import csv
from tabulate import tabulate
with open("csv_file.csv") as dosyam:
    okuyucu = csv.reader(dosyam)
    for satir in okuyucu:
        print(satir)
import csv



satirlar = []
with open("csv_file.csv") as dosyam:
    okuyucu = csv.reader(dosyam)
    for satir in okuyucu:
        satirlar.append(satir)

print(tabulate(satirlar))