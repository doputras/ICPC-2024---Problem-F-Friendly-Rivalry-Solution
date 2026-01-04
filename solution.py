import sys

# Meningkatkan batas rekursi
sys.setrecursionlimit(3000)

def solve():
    # --- 1. MEMBACA INPUT ---
    # Membaca baris pertama untuk N
    first_line = sys.stdin.readline()
    while first_line and not first_line.strip(): # Skip baris kosong awal jika ada
        first_line = sys.stdin.readline()
    
    if not first_line:
        return
    try:
        n = int(first_line.strip())
    except ValueError:
        return

    points = []

    # Loop tepat 2*n kali untuk membaca koordinat
    for i in range(2 * n):
        line = sys.stdin.readline()
        while line and not line.strip(): # Skip baris kosong di tengah input
            line = sys.stdin.readline()
        
        if not line: break
            
        parts = list(map(int, line.split()))
        # Simpan: (x, y, index_asli_1_based)
        points.append((parts[0], parts[1], i + 1))

    # --- 2. PRECOMPUTE JARAK ---
    edges = []
    for i in range(2 * n):
        for j in range(i + 1, 2 * n):
            dx = points[i][0] - points[j][0]
            dy = points[i][1] - points[j][1]
            dist_sq = dx*dx + dy*dy
            edges.append((dist_sq, i, j))

    # --- 3. LOGIKA UTAMA (DSU + KNAPSACK) ---
    def check_and_build(limit_sq, need_result=False):
        parent = list(range(2 * n))
        
        def find(i):
            if parent[i] == i: return i
            parent[i] = find(parent[i])
            return parent[i]

        def union(i, j):
            root_i = find(i)
            root_j = find(j)
            if root_i != root_j: parent[root_i] = root_j

        # Gabungkan titik yang jaraknya < limit (Terlalu dekat = Satu Tim)
        for d_sq, u, v in edges:
            if d_sq < limit_sq:
                union(u, v)
        
        # Kelompokkan node berdasarkan komponen
        groups = {}
        for i in range(2 * n):
            root = find(i)
            if root not in groups: groups[root] = []
            groups[root].append(i)
            
        # Konversi ke list untuk diproses Knapsack
        component_nodes = list(groups.values())
        component_sizes = [len(c) for c in component_nodes]
        
        # Jika hanya butuh Cek (True/False) -> Pakai Bitmask (Cepat)
        if not need_result:
            dp_mask = 1
            for size in component_sizes:
                dp_mask |= (dp_mask << size)
            return (dp_mask & (1 << n)) != 0
        
        # Jika butuh Hasil Tim -> Pakai Array DP untuk Backtracking
        else:
            dp = [-1] * (n + 1)
            dp[0] = 0
            
            for i, size in enumerate(component_sizes):
                for w in range(n, size - 1, -1):
                    if dp[w] == -1 and dp[w - size] != -1:
                        dp[w] = i
            
            if dp[n] == -1: return None 
            
            # Reconstruct Team Blue
            blue_team = []
            curr_w = n
            while curr_w > 0:
                comp_idx = dp[curr_w]
                for node_idx in component_nodes[comp_idx]:
                    blue_team.append(points[node_idx][2]) 
                
                size = component_sizes[comp_idx]
                curr_w -= size
            
            return sorted(blue_team) 

    # --- 4. BINARY SEARCH ---
    low = 0
    high = 4000000000000000000 
    
    for _ in range(80):
        mid = (low + high) / 2
        if check_and_build(mid):
            low = mid 
        else:
            high = mid 

    # --- 5. OUTPUT ---
    final_limit = low
    
    # Dapatkan hasil tim
    res = check_and_build(final_limit - 1e-9, need_result=True)
    
    if res is None:
         res = check_and_build(0, need_result=True)

    # OUTPUT FORMATTING SESUAI GAMBAR
    # 1. Cetak Jarak (6 angka di belakang koma)
    print(f"{final_limit**0.5:.6f}")
    
    # 2. Cetak index anggota tim ke bawah (newline separator)
    if res:
        print(*res, sep='\n')

if __name__ == "__main__":
    solve()