"""Doubly linked list used to organize attendance records in memory.

Each node stores one attendance record and links to both its previous and next node.
"""
from dataclasses import dataclass


@dataclass
class Node:
    data: dict
    previous: "Node | None" = None
    next: "Node | None" = None


class DoublyLinkedList:
    def __init__(self):
        self.head = None
        self.tail = None
        self.length = 0

    def append(self, record):
        """Add a record to the end of the list."""
        node = Node(record)
        if self.head is None:
            self.head = self.tail = node
        else:
            node.previous = self.tail
            self.tail.next = node
            self.tail = node
        self.length += 1

    def traverse_forward(self):
        """Return records from head to tail."""
        records = []
        current = self.head
        while current:
            records.append(current.data)
            current = current.next
        return records

    def traverse_backward(self):
        """Return records from tail to head."""
        records = []
        current = self.tail
        while current:
            records.append(current.data)
            current = current.previous
        return records

    def find(self, student_id):
        """Find the first record matching a student ID."""
        current = self.head
        while current:
            if current.data.get("student_id") == student_id:
                return current.data
            current = current.next
        return None

    def __len__(self):
        return self.length

    def __iter__(self):
        current = self.head
        while current:
            yield current.data
            current = current.next
