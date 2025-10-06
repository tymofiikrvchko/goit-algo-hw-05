
# -*- coding: utf-8 -*-
from __future__ import annotations
from typing import Dict, List

def bmh_search(text: str, pattern: str) -> int:
    m, n = len(pattern), len(text)
    if m == 0: return 0
    if m > n: return -1
    shift: Dict[str, int] = {ch: m for ch in set(text)}
    for i in range(m - 1):
        shift[pattern[i]] = m - 1 - i
    i = 0
    while i <= n - m:
        j = m - 1
        while j >= 0 and text[i + j] == pattern[j]:
            j -= 1
        if j < 0:
            return i
        next_char = text[i + m] if i + m < n else None
        i += shift.get(next_char, m) if next_char is not None else m
    return -1

def _kmp_prefix(pattern: str) -> List[int]:
    m = len(pattern)
    lps = [0] * m
    length = 0
    i = 1
    while i < m:
        if pattern[i] == pattern[length]:
            length += 1
            lps[i] = length
            i += 1
        else:
            if length != 0:
                length = lps[length - 1]
            else:
                lps[i] = 0
                i += 1
    return lps

def kmp_search(text: str, pattern: str) -> int:
    n, m = len(text), len(pattern)
    if m == 0: return 0
    lps = _kmp_prefix(pattern)
    i = j = 0
    while i < n:
        if text[i] == pattern[j]:
            i += 1; j += 1
            if j == m:
                return i - j
        else:
            if j != 0:
                j = lps[j - 1]
            else:
                i += 1
    return -1

def rabin_karp_search(text: str, pattern: str, base: int = 256, mod: int = 1_000_000_007) -> int:
    n, m = len(text), len(pattern)
    if m == 0: return 0
    if m > n: return -1
    high = pow(base, m - 1, mod)
    t_hash = p_hash = 0
    for i in range(m):
        t_hash = (t_hash * base + ord(text[i])) % mod
        p_hash = (p_hash * base + ord(pattern[i])) % mod
    if t_hash == p_hash and text[:m] == pattern:
        return 0
    for i in range(m, n):
        t_hash = (t_hash - ord(text[i - m]) * high) % mod
        t_hash = (t_hash * base + ord(text[i])) % mod
        if t_hash == p_hash:
            start = i - m + 1
            if text[start:start + m] == pattern:
                return start
    return -1
