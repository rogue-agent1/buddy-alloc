#!/usr/bin/env python3
"""Buddy Allocator — power-of-2 memory allocation with coalescing."""
import math

class BuddyAllocator:
    def __init__(self, total_size):
        self.total = total_size; self.min_block = 16
        self.max_order = int(math.log2(total_size))
        self.free_lists = {i: [] for i in range(self.max_order + 1)}
        self.free_lists[self.max_order].append(0)
        self.allocated = {}
    def alloc(self, size):
        size = max(size, self.min_block)
        order = max(int(math.ceil(math.log2(size))), 4)
        for o in range(order, self.max_order + 1):
            if self.free_lists[o]:
                addr = self.free_lists[o].pop(0)
                while o > order:
                    o -= 1; buddy = addr + (1 << o)
                    self.free_lists[o].append(buddy)
                self.allocated[addr] = order; return addr
        return None
    def free(self, addr):
        if addr not in self.allocated: return
        order = self.allocated.pop(addr)
        while order < self.max_order:
            buddy = addr ^ (1 << order)
            if buddy in self.free_lists[order]:
                self.free_lists[order].remove(buddy)
                addr = min(addr, buddy); order += 1
            else: break
        self.free_lists[order].append(addr)
    def stats(self):
        free = sum(len(v) * (1 << k) for k, v in self.free_lists.items())
        return {"allocated": len(self.allocated), "free_bytes": free, "total": self.total}

if __name__ == "__main__":
    ba = BuddyAllocator(1024)
    a = ba.alloc(100); b = ba.alloc(50); c = ba.alloc(200)
    print(f"Alloc 100@{a}, 50@{b}, 200@{c}")
    print(f"Stats: {ba.stats()}")
    ba.free(b); ba.free(a); print(f"After free: {ba.stats()}")
