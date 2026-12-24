# -*- coding: utf-8 -*-
import os
import sys

def cover_size(u, subsets):
    full = (1 << u) - 1
    union = 0
    for m in subsets:
        union |= m
    if union != full:
        return -1
    
    cleaned = set()
    for m in subsets:
        if m != 0:
            cleaned.add(m)
    
    lst = sorted(list(cleaned), key=lambda x: x.bit_count(), reverse=True)
    kept = []
    for m in lst:
        ok = True
        for k in kept:
            if (m | k) == k:
                ok = False
                break
        if ok:
            kept.append(m)
    subsets = kept
    
    if subsets[0] == full:
        return 1
        
    cover = [[] for _ in range(u)]
    for idx, m in enumerate(subsets):
        temp = m
        while temp:
            b = temp & -temp
            e = b.bit_length() - 1
            cover[e].append(idx)
            temp ^= b
            
    pref = [0]
    for m in subsets:
        pref.append(pref[-1] + m.bit_count())
        
    conflict = [0] * u
    for e in range(u):
        c = 0
        for idx in cover[e]:
            c |= subsets[idx]
        conflict[e] = c
        
    pack_order = list(range(u))
    pack_order.sort(key=lambda e: conflict[e].bit_count())
    
    def packing(unc, rem):
        count = 0
        for e in pack_order:
            if (unc & (1 << e)):
                count += 1
                if count > rem:
                    return count
                unc &= ~conflict[e]
                if unc == 0:
                    break
        return count
        
    unc = full
    best = 0
    while unc:
        best_gain = -1
        best_idx = 0
        for j in range(len(subsets)):
            gain_j = (subsets[j] & unc).bit_count()
            if gain_j > best_gain:
                best_gain = gain_j
                best_idx = j
        unc &= ~subsets[best_idx]
        best += 1
        
    lb = 0
    while lb < len(pref) and pref[lb] < u:
        lb += 1
    lb = max(lb, packing(full, 99))
    if lb >= best:
        return best
        
    seen = {}
    
    def dfs(unc, depth):
        nonlocal best
        if unc == 0:
            if depth < best:
                best = depth
            return
        rem = best - 1 - depth
        if rem < 0:
            return
        uc = unc.bit_count()
        if uc > pref[rem]:
            return
        if unc in seen and seen[unc] <= depth:
            return
        seen[unc] = depth
        if packing(unc, rem) > rem:
            return
        need = uc - pref[rem - 1] if rem >= 1 else 99
        
        min_len = 999999
        options = None
        temp_unc = unc
        while temp_unc:
            b = temp_unc & -temp_unc
            e = b.bit_length() - 1
            temp_unc ^= b
            cov = cover[e]
            if len(cov) < min_len:
                min_len = len(cov)
                options = cov
                if min_len <= 2:
                    break
                    
        cand = []
        for idx in options:
            gain_mask = subsets[idx] & unc
            gain = gain_mask.bit_count()
            if gain >= need:
                cand.append((-gain, idx, gain_mask))
        cand.sort(key=lambda x: x[0])
        
        tried = []
        for _, idx, gain_mask in cand:
            skip = False
            for t in tried:
                if (gain_mask | t) == t:
                    skip = True
                    break
            if skip:
                continue
            tried.append(gain_mask)
            dfs(unc & ~subsets[idx], depth + 1)
            
    dfs(full, 0)
    seen.clear()
    return best

def solve(data):
    if not data or not data.strip():
        return ""
    tokens = list(map(int, data.split()))
    if not tokens:
        return ""
    T = tokens[0]
    i = 1
    answers = []
    for _ in range(T):
        u = tokens[i]
        m = tokens[i+1]
        i += 2
        subsets = []
        for _ in range(m):
            k = tokens[i]
            i += 1
            mask = 0
            for _ in range(k):
                e = tokens[i]
                i += 1
                mask |= (1 << e)
            subsets.append(mask)
        answers.append(str(cover_size(u, subsets)))
    return "\n".join(answers) + "\n"

def main():
    input_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    output_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    if os.path.isdir(input_dir):
        files = os.listdir(input_dir)
        in_files = [f for f in files if f.endswith('.in')]
        if in_files:
            in_name = in_files[0]
            in_path = os.path.join(input_dir, in_name)
            with open(in_path, 'rb') as f:
                data = f.read()
            os.makedirs(output_dir, exist_ok=True)
            out_name = in_name[:-3] + '.out'
            out_path = os.path.join(output_dir, out_name)
            res = solve(data)
            with open(out_path, 'w', encoding='utf-8') as f:
                f.write(res)
            return
    data = sys.stdin.buffer.read()
    sys.stdout.write(solve(data))

if __name__ == '__main__':
    main()
