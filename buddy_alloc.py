#!/usr/bin/env python3
"""buddy_alloc - Buddy system memory allocator with coalescing."""
import sys, json, math

class BuddyAllocator:
    def __init__(self, total_size=1024):
        self.size = total_size
        self.max_order = int(math.log2(total_size))
        self.free_lists = {i: [] for i in range(self.max_order + 1)}
        self.free_lists[self.max_order] = [0]
        self.allocated = {}
        self.stats = {"allocs": 0, "frees": 0, "splits": 0, "merges": 0}
    
    def _order_for(self, size):
        order = 0
        while (1 << order) < size: order += 1
        return min(order, self.max_order)
    
    def alloc(self, size):
        order = self._order_for(size)
        for o in range(order, self.max_order + 1):
            if self.free_lists[o]:
                addr = self.free_lists[o].pop(0)
                while o > order:
                    o -= 1; self.stats["splits"] += 1
                    buddy = addr + (1 << o)
                    self.free_lists[o].append(buddy)
                    self.free_lists[o].sort()
                self.allocated[addr] = order
                self.stats["allocs"] += 1
                return addr
        raise MemoryError(f"Cannot allocate {size} bytes")
    
    def free(self, addr):
        if addr not in self.allocated:
            raise ValueError(f"Invalid free: {addr}")
        order = self.allocated.pop(addr)
        self.stats["frees"] += 1
        while order < self.max_order:
            buddy = addr ^ (1 << order)
            if buddy in self.free_lists[order]:
                self.free_lists[order].remove(buddy)
                addr = min(addr, buddy)
                order += 1; self.stats["merges"] += 1
            else:
                break
        self.free_lists[order].append(addr)
        self.free_lists[order].sort()
    
    def fragmentation(self):
        total_free = sum((1 << o) * len(blocks) for o, blocks in self.free_lists.items())
        largest = max(((1 << o) for o, blocks in self.free_lists.items() if blocks), default=0)
        return {"total_free": total_free, "largest_block": largest,
                "frag_ratio": 1 - (largest / total_free) if total_free else 0}
    
    def report(self):
        free_map = {f"order_{o}": len(b) for o, b in self.free_lists.items() if b}
        return {**self.stats, "allocated_blocks": len(self.allocated),
                "free_blocks": free_map, **self.fragmentation()}

def main():
    ba = BuddyAllocator(1024)
    print("Buddy allocator demo\n")
    addrs = []
    for s in [100, 200, 50, 300, 64]:
        a = ba.alloc(s); addrs.append(a)
        print(f"  alloc({s}) -> addr={a}")
    print(f"\n{json.dumps(ba.report(), indent=2)}")
    for a in addrs[::2]:
        ba.free(a); print(f"  free({a})")
    print(f"\nAfter frees: {json.dumps(ba.report(), indent=2)}")
    ba.free(addrs[1]); ba.free(addrs[3])
    print(f"\nAfter more frees (coalescing): {json.dumps(ba.report(), indent=2)}")

if __name__ == "__main__":
    main()
