
def trojkat( a ):
    if a < 0:
        print("Podaj liczbe dodatnia")
    b = int (a / 2)
    for j in range (1, b+1):
        print("*" + "."*(j-1) + "*")
    for j in range (1, b+1):
        print("*" + "."*(b-j) + "*")

#trojkat(19)

#obszar probkowania jest kwadratem w punkcie (0,0), srodek kola tez (0,0), promien R jest dany,
# bok kwadratu jst 40% wiekszy od promienia, parmetry r, n (n=10000

from random import uniform
#hypot
def polekola( r, n = 10000):
    bok = 1.4*r
    k = 0
    R = r*r
    for i in range(n):
        x = uniform(-bok, bok)
        y = uniform(-bok, bok)
        if x**2 + y**2 <= R:
            k += 1
    pole = k*4*bok*bok/n
    p = pole / R
    return pole,p


print(polekola(5, 1000000))

l = 1,2,3 #mozna tak zapisac krotke

#mozna tak zapisac
a = (x,y) = "AB"

# S = ( (uni, uni) for i in range(n) ) #lista krotek
# [ '' ] pusta lista jednoelementowa
# T = [ '' ]*30 #30-elemntowa lista pustych znaków
# '#'.join(T)


