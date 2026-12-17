N = int(input())
a = []
if N > 0:
    a = list(map(int, input().split()))

result = []
for x in a:
    if result and result[-1] == x:
        result.pop(-1)
    else:
        result.append(x)

if not result:
    print('EMPTY')
else:
    print(*result)