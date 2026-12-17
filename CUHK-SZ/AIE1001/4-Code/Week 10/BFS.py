from linkedQueue import LinkedQueue
from LBTree import LBTree

def BFS(p):
    q = LinkedQueue()
    if p is not None:
        q.enqueue(p)

    while not q.is_empty():
        node = q.dequeue()
        print(node.element)

        if node.left is not None:
            q.enqueue(node.left)

        if node.right is not None:
            q.enqueue(node.right)

t = LBTree()
t.add_root(10)
t.add_left(t.root, 20)
t.add_right(t.root, 30)
t.add_left(t.root.left, 40)
t.add_right(t.root.left, 50)
t.add_left(t.root.right, 60)
t.add_right(t.root.left.left, 70)

BFS(t.root)