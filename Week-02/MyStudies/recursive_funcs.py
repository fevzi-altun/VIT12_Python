def azalt(s):
    if len(s) < 1:
        return s
    else:
        print(s)
        print(list(s))
        return azalt(s[:-1])

print(list(azalt('istihza')))

def ters_çevir(s):
    if len(s) < 1:
        return s
    else:
        print(s)
        ters_çevir(s[1:])
        print(s[0])

ters_çevir('Fevzi first recursive function')

# github desktop check