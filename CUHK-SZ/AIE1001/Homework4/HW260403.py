N = int(input())
lst = [int(ele) for ele in input().split()]

passes = 0
swaps = 0
for p in range(1, N):
    flag = False
    for j in range(0, N - p):
        if lst[j] > lst[j + 1]:
            lst[j + 1], lst[j] = lst[j], lst[j + 1]
            flag = True
            swaps += 1

    if flag:
        passes += 1
    else:
        break

print(passes, swaps)
