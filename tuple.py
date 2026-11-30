nums = ((1,2,(1,3),2,1,3,3,4,5))
num2 =((1,2))
num3 =((1,3))
print(dir(nums))
print(ne(num3))
# if num2 in nums:
#     print(f"{num2} is in {nums}")
# else:
#     print(f"{num2} is not in {nums}")
i=0
for i in range(len(nums)-1):
    if (nums[i:i+2] == num3):
        print(f"{nums[i:i+2]} which {num3} is in {nums}")
        break
    else:
        print(f"{nums[i:i+2]} which {num3} is not in {nums}")



    