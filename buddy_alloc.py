#!/usr/bin/env python3
"""Buddy allocator — power-of-2 memory allocation."""
import math, sys

class BuddyAllocator:
    def __init__(self, total_size=1024):
        self.size = total_size
        self.max_order = int(math.log2(total_size))
        self.free_lists = {i: [] for i in range(self.max_order + 1)}
        self.free_lists[self.max_order] = [(0, total_size)]
        self.allocated = {}
    def alloc(self, size):
        order = max(0, math.ceil(math.log2(max(size, 1))))
        block_size = 1 << order
        for o in range(order, self.max_order + 1):
            if self.free_lists[o]:
                addr, bsize = self.free_lists[o].pop(0)
                while bsize > block_size:
                    bsize //= 2
                    self.free_lists[int(math.log2(bsize))].append((addr + bsize, bsize))
                self.allocated[addr] = block_size
                return addr
        return None
    def free(self, addr):
        if addr not in self.allocated: return
        size = self.allocated.pop(addr)
        order = int(math.log2(size))
        while order < self.max_order:
            buddy = addr ^ (1 << order)
            found = False
            for i, (a, s) in enumerate(self.free_lists[order]):
                if a == buddy:
                    self.free_lists[order].pop(i)
                    addr = min(addr, buddy)
                    order += 1; found = True; break
            if not found: break
        self.free_lists[order].append((addr, 1 << order))
    def show(self):
        print(f"  Allocated: {len(self.allocated)} blocks, {sum(self.allocated.values())} bytes")
        for o in range(self.max_order + 1):
            if self.free_lists[o]:
                print(f"  Free[{1<<o:>4}]: {len(self.free_lists[o])} blocks")

if __name__ == "__main__":
    ba = BuddyAllocator(1024)
    a1 = ba.alloc(100); a2 = ba.alloc(50); a3 = ba.alloc(200); a4 = ba.alloc(30)
    print(f"Allocated: {a1}(128), {a2}(64), {a3}(256), {a4}(32)")
    ba.show()
    ba.free(a2); ba.free(a4)
    print("\nAfter freeing 50 and 30:")
    ba.show()
    ba.free(a1); ba.free(a3)
    print("\nAfter freeing all:")
    ba.show()
