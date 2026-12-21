import hesap
try:
    print("toplama işlemi")
    print(hesap.topla(5, 7))
    print(hesap.topla(5, "bir"))
    print("\n")
    print("ortalama işlemi")
    print(hesap.ortalama([60, 80, 100]))
    print(hesap.ortalama([60, 80, 100, "bes"]))
    print(hesap.ortalama([]))
except TypeError as e:
    print(f"Hata: {e}")
except ValueError as e:
    print(f"Hata: {e}")
except ZeroDivisionError as e:
    print(f"Hata: {e}")