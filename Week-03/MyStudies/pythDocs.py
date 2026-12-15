import itertools
myList = list(itertools.accumulate([1, 2, 3, 4, 5]))
aa =itertools.cycle(myList)
for i in range(18):
    print(next(aa)) 
print(myList)
