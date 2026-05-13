sentence=input("INPUT YOUR SENTENCE:-")

digital=0.0
letter=0.0

for char in sentence():
    if char.isalpha():
        letter+=1
    elif char.isdigit():
        digital+=1
print("Letter",letter)
print("Digital",digital)