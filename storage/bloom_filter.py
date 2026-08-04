# storage/bloom_filter.py
import hashlib
from typing import List


class BloomFilter:
    def __init__(self, size_bits: int = 10000, num_hash_functions: int = 3):
        self.size_bits = size_bits
        self.num_hash_functions = num_hash_functions
        self.bit_array = [False] * size_bits
    
    def _hash(self, key: str, seed: int) -> int:
        hash_obj = hashlib.md5(f"{key}_{seed}".encode())
        return int(hash_obj.hexdigest(), 16) % self.size_bits
    
    def add(self, key: str) -> None:
        for i in range(self.num_hash_functions):
            hash_index = self._hash(key, i)
            self.bit_array[hash_index] = True
    
    def contains(self, key: str) -> bool:
        for i in range(self.num_hash_functions):
            hash_index = self._hash(key, i)
            if not self.bit_array[hash_index]:
                return False
        return True
    
    def serialize(self) -> List[bool]:
        return self.bit_array.copy()
    
    @staticmethod
    def deserialize(bit_array: List[bool], num_hash_functions: int) -> 'BloomFilter':
        bf = BloomFilter(len(bit_array), num_hash_functions)
        bf.bit_array = bit_array.copy()
        return bf
    
    def stats(self) -> dict:
        set_bits = sum(self.bit_array)
        fill_ratio = set_bits / self.size_bits if self.size_bits > 0 else 0
        return {
            'size_bits': self.size_bits,
            'num_hash_functions': self.num_hash_functions,
            'set_bits': set_bits,
            'fill_ratio': fill_ratio,
        }