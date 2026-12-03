def powers(x, n):
    if n == 0:
        return 1, 0

    k = n // 2
    if n % 2 == 0:
        pk, ps = powers(x, k)
        p = pk ** 2 % MOD
        s = ps * (1 + pk) % MOD
        return p, s
    else:
        pk, ps = powers(x, 2*k)
        p = pk * x % MOD
        s = (ps + pk) % MOD
        return p, s

MOD = 10**9 + 7
txt_list = input().split()
x = int(txt_list[0])
n = int(txt_list[1])
print(powers(x, n)[1])
