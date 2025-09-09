import math
global f1
global f2
global f1p
global f2p
global error
global epsilon
epsilon = 0.005

error = 0.05
#f1 = 'x^2 + 4x + 3'
#f2 = '2x^3 - 5x^2 + 4x - 7'
#fTrig = 'cos(x)'
x0 = 10
y0 = -10

#Functions
def f(x):
    return x**2 + 4*x+3

#def f2(x):
#    return 2*x**3 - 5*x**2 + 4*x - 7

def fT(x):
    return math.cos(x)

def fL(x):
    return 1 / (1 + math.exp(-x))

#f'

def fp(x):
    return 2*x + 4

def f2p(x):
    return 6*x**2 - 10*x + 4

def fTp(x):
    return -math.sin(x)

def fLp(x):
    return fL(x) * (1 - fL(x))

# f''
def fpp(x):
    return 2

def f2pp(x):
    return 12*x - 10

def fTpp(x):
    return -math.cos(x)

def fLpp(x):
    return fLp(x) * (1 - fL(x)) - fL(x) * fLp(x) * (1 - fL(x))

#Part A



def partA(x):
    i = 0
    while i< 100:
        prev = x
        #changed f(x) to other methods as necessary
        x = x-fL(x)/fLp(x)
        i+=1
        print(f" i: {i} x: {x}   f(x): {fL(x)}")

        if abs(prev - x) < 0.00001:
            return
        
#part B

def partB(x):
    i = 0
    while i< 100:
        prev = x
        #changed fp(x) to other methods as necessary
        x = x-f2p(x)/(f2pp(x)+epsilon)
        i+=1
        print(f" i: {i} x: {x}   f(x): {f2(x)}")

        if abs(prev - x) < 0.00001:
            return

def subtract(vector1, vector2):
    return [v1 - v2 for v1, v2 in zip(vector1, vector2)]


def multiply(matrix,vector):
    return [sum(row[i] * vector[i] for i in range(len(vector))) for row in matrix]

def f(x, y):
    return x**3 + 2*x*y**2 + y**3 - x*y

def fx(x, y):
    return 3*x**2 + 2*y**2 - y

def fy(x, y):
    return 4*x*y + 3*y**2 - x

def fxx(x, y):
    return 6*x

def fxy(x, y):
    return 4*y - 1

def fyy(x, y):
    return 6*y + 6

# part C
def inverse(matrix):
    a = matrix[0][0]
    b = matrix[0][1]
    c = matrix[1][0]
    d = matrix[1][1]

    det = a * d - b * c

    return [[d/det, -b/det],
            [-c/det, a/det]]  

def partC(v):
    i = 0
    while i < 100:
        prev = v
        gradient = [fx(v[0],v[1]), fy(v[0],v[1])]

        H = [
                [fxx(v[0],v[1])+epsilon, fxy(v[0],v[1])+epsilon],
                [fxy(v[0],v[1])+epsilon, fyy(v[0],v[1])+epsilon]
            ]
        v = subtract(v,multiply(inverse(H),gradient))
        i+=1
        print(f" i: {i} x: {v[0]} y: {v[1]}   f(x, y): {f(v[0],v[1])}")
        if abs(abs(prev[0] - v[0]) + abs(prev[1] - v[1])) < 0.000001: 
            return

# part D
def f1(x,y):
    return x**3 + 2*x*y**2 + y**3 - x*y + 3

def f1x(x, y):
    return 3*x**2 + 2*y**2 - y

def f1y(x, y):
    return 4*x*y + 3*y**2 - x

def f2(x, y):
    return x**2 + 3*y*x**2 + y**2 - y*x + 1

def f2x(x, y):
    return 2*x + 6*x*y - y

def f2y(x, y):
    return  6*x**2 + 2*y - x

# part D

def partD(v):
    i = 0
    while i < 100:
        prev = v
        fv = [f1(v[0],v[1]),f2(v[0],v[1])]
        J = [
            [f1x(v[0],v[1]), f1y(v[0],v[1])],
            [f2x(v[0],v[1]), f2y(v[0],v[1])]
            ]
        v = subtract(v, multiply(inverse(J), fv))
        i+=1
        print(f" i: {i} x: {v[0]} y: {v[1]}   fv: {[f1(v[0],v[1]),f2(v[0],v[1])]}")
        if abs(abs(prev[0] - v[0]) + abs(prev[1] - v[1])) < 0.000001:
            return
#partA(x0)
#partB(x0)
#partC([x0,y0])
partD([x0,y0])

