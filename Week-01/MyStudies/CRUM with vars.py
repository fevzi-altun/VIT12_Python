indexNum = 2

myDisc = {1:"ali", 2:"veli",3:"deli"}
print(f"dict keys are {myDisc.keys()}")
popped= myDisc.pop(indexNum)
print(f"{popped} is popped")
print(myDisc)

myList = ["ali","veli",'deli']
mmyList =myList.pop(indexNum)
print(myList)

mySet = {5,123,8,12,31, 6.1,34, 2,25, 200, 0.005, 3 ,4}
dn=set(sorted(list(mySet)))
print(dn)
poppeditemOfSet = mySet.pop()
print(poppeditemOfSet)
