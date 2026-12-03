def tr_lower(kardiz):
    return kardiz.replace("I", "ı").replace("İ", "i").lower()
def tr_upper(kardiz):
    return kardiz.replace("i", "İ").upper()
def tr_swapcase(kardiz):
    kelime = ""
    for s in kardiz:
        if s.isupper():
            kelime += tr_lower(s)
        else:
            kelime += tr_upper(s)
    return kelime
print(tr_lower("İIÇŞĞÜ"))
print(tr_upper("iıçşğü"))
print(tr_swapcase("şEkErLiI çAy"))