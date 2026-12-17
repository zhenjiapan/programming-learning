def rightmost_index(lst, target):
    def search(low, high):
        if low > high:
            return -1

        mid = (low + high) // 2
        if lst[mid] > target:
            return search(low, mid - 1)

        a = search(mid + 1, high)
        if a == -1:
            return mid
        return a

    return search(0, N - 1)


N = int(input())
lst = [int(s) for s in input().split()]
target = int(input())
print(rightmost_index(lst, target))