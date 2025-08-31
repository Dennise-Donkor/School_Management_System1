"""
Write a program that prompts the user to enter two numbers, then calculates and
display their sum.
"""

num1 = int(input("Enter a number"))
num2 = int (input("Enter a second number"))
ans = num1+num2
print(ans)

"""
Write a program that prompts the user to enter two numbers, then calculates and
display their difference (subtract the second number from the first).
"""

num1 = int(input("Enter a number"))
num2 = int (input("Enter a second number"))
ans = num1-num2
print(ans)

"""
Write a program that prompts the user to enter a number and determines whether
it is even or odd.
""" 

num = int(input("Enter a number"))
if num % 2 == 0:
  print("The number is even")
else: 
  print("The number you entered is even")
 
"""
//Write a program that prompts the user to enter three numbers, then calculates and
display their average 
"""
num1 = int(input ("Enter a number"))
num2 = int(input("Enter a second number"))
num3 = int(input("Enter the third number"))
average = (num1 + num2 + num3) / 3
print ("The average of the numbers is:" + average)