fruits = ["a", "b", "c", "d", "e"]
#for item in range(len(fruits)):
    # print(fruits[item])
i=0
# while(i <len(fruits)):
#     print(fruits[i])
#     i+=1
# [print(item) for item in fruits]
new_list = [item for item in fruits if( "e" in item)]
print(new_list)