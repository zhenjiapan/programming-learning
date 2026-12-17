from linkedStack import LinkedStack
from LBTree import LBTree

def DFS(p):
    s = LinkedStack()
    if p is not None:
        s.push(p)

    while not s.is_empty():
        node = s.pop()
        print(node.element)

        if node.right is not None:
            s.push(node.right)

        if node.left is not None:
            s.push(node.left)

t = LBTree()
t.add_root(10)
t.add_left(t.root, 20)
t.add_right(t.root, 30)
t.add_left(t.root.left, 40)
t.add_right(t.root.left, 50)
t.add_left(t.root.right, 60)
t.add_right(t.root.left.left, 70)

DFS(t.root)