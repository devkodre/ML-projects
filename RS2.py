import random
for i in range(30):
    count = 0
    eFlag = False
    oFlag = False
    while not eFlag and not oFlag:
        if random.randint(0,9) % 2 == 0: 
            eFlag = True
        else:
            oFlag = True
        count+=1
    print(count+2)