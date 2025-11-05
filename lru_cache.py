import random
import timeit
from collections import OrderedDict
from tabulate import tabulate


class LRUCache:
    def __init__(self, capacity: int):
        self.cache = OrderedDict()
        self.capacity = capacity

    def get(self, key):
        if key not in self.cache:
            return -1
        # move just used element to the beginning of the list
        self.cache.move_to_end(key, last=False)
        return self.cache[key]

    def put(self, key, value):
        if key in self.cache:
            # update value and move to the beginning of the list
            self.cache.move_to_end(key, last=False)
            self.cache[key] = value
        else:
            # add new element to the beginning of the list
            self.cache[key] = value
            self.cache.move_to_end(key, last=False)
            # if cash is overflowed, delete the last (oldest) element
            if len(self.cache) > self.capacity:
                self.cache.popitem(last=True)


def range_sum_no_cache(array, left, right):
    return sum(array[left:right + 1])


def update_no_cache(array, index, value):
    array[index] = value


def range_sum_with_cache(array, left, right, cache):
    key = (left, right)
    cached_value = cache.get(key)
    if cached_value != -1:
        return cached_value
    # if not in cache
    result = sum(array[left:right + 1])
    cache.put(key, result)
    return result


def update_with_cache(array, index, value, cache):
    array[index] = value
    # invalidate all cached ranges containing index
    keys_to_delete = [key for key in list(
        cache.cache.keys()) if key[0] <= index <= key[1]]
    for key in keys_to_delete:
        del cache.cache[key]


def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):
    hot = [(random.randint(0, n // 2), random.randint(n // 2, n - 1))
           for _ in range(hot_pool)]
    queries = []
    for _ in range(q):
        if random.random() < p_update:  # ~3% — Update
            idx = random.randint(0, n - 1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:  # ~97% — Range
            if random.random() < p_hot:  # 95% — hot range
                left, right = random.choice(hot)
            else:  # 5% — random
                left = random.randint(0, n - 1)
                right = random.randint(left, n - 1)
            queries.append(("Range", left, right))
    return queries


# Performance testing
def run_no_cache(array, queries):
    for q in queries:
        if q[0] == "Range":
            range_sum_no_cache(array, q[1], q[2])
        else:
            update_no_cache(array, q[1], q[2])


def run_with_cache(array, queries, cache):
    for q in queries:
        if q[0] == "Range":
            range_sum_with_cache(array, q[1], q[2], cache)
        else:
            update_with_cache(array, q[1], q[2], cache)


def measure_time(func, *args, repeat=1, number=1):
    t = timeit.repeat(lambda: func(*args), repeat=repeat, number=number)
    return min(t) / number


if __name__ == "__main__":
    n = 100000
    q = 50000
    array = [random.randint(1, 100) for _ in range(n)]
    queries = make_queries(n, q)
    array_copy = array.copy()

    # without cache
    time_no_cache = measure_time(run_no_cache, array, queries)

    # with cache
    cache = LRUCache(capacity=1000)
    time_with_cache = measure_time(run_with_cache, array_copy, queries, cache)

    results = [
        ["No Cache", f"{time_no_cache:.2f} s"],
        ["With Cache (K=1000)", f"{time_with_cache:.2f} s"],
        ["Speedup", f"{time_no_cache / time_with_cache:.2f}x"],
    ]
    print(tabulate(results, tablefmt="grid"))
