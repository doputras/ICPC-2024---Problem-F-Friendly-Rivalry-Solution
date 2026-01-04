import sys

# Meningkatkan batas rekursi untuk penanganan DFS/Recursion jika diperlukan
sys.setrecursionlimit(2000)

def solve():
    # 1. Membaca Input
    input_data = sys.stdin.read().split()
    if not input_data:
        return

    iterator = iter(input_data)
    try:
        n = int(next(iterator))
    except StopIteration:
        return

    points = []
    # Simpan koordinat: (x, y, original_index)
    for i in range(2 * n):
        x = int(next(iterator))
        y = int(next(iterator))
        points.append((x, y, i + 1))

    # 2. Precompute Jarak Antar Semua Pasangan Titik
    # Kita hitung di awal agar Binary Search berjalan cepat
    # Format: (jarak_kuadrat, index_u, index_v)
    # Kita pakai jarak kuadrat (squared distance) untuk menghindari akar (sqrt) berulang
    edges = []
    for i in range(2 * n):
        for j in range(i + 1, 2 * n):
            dx = points[i][0] - points[j][0]
            dy = points[i][1] - points[j][1]
            dist_sq = dx*dx + dy*dy
            edges.append((dist_sq, i, j))

    # 3. Fungsi Pengecekan (Check)
    # Apakah mungkin membagi tim dengan jarak minimal >= sqrt(limit_sq)?
    def can_divide(limit_sq, need_reconstruct=False):
        # Inisialisasi DSU / Komponen
        parent = list(range(2 * n))
        
        def find(i):
            if parent[i] == i:
                return i
            parent[i] = find(parent[i])
            return parent[i]

        def union(i, j):
            root_i = find(i)
            root_j = find(j)
            if root_i != root_j:
                parent[root_i] = root_j

        # Gabungkan titik yang jaraknya < limit (terlalu dekat)
        # Mereka WAJIB satu tim
        for d_sq, u, v in edges:
            if d_sq < limit_sq:
                union(u, v)
        
        # Kelompokkan node berdasarkan root parent-nya
        # groups[root_id] = [list of nodes]
        groups = {}
        for i in range(2 * n):
            root = find(i)
            if root not in groups:
                groups[root] = []
            groups[root].append(i)
        
        component_sizes = []
        component_nodes = [] # Menyimpan daftar node asli untuk rekonstruksi
        
        for root in groups:
            nodes = groups[root]
            component_sizes.append(len(nodes))
            if need_reconstruct:
                component_nodes.append(nodes)

        # Masalah Subset Sum (Knapsack)
        # Bisakah kita memilih komponen sehingga total ukuran = n?
        
        # Optimasi: Jika hanya butuh True/False (fase Binary Search), pakai Bitmask
        if not need_reconstruct:
            dp_mask = 1 # Bit ke-0 diset 1 (sum 0 selalu mungkin)
            for size in component_sizes:
                dp_mask |= (dp_mask << size)
            
            # Cek apakah bit ke-n menyala
            return (dp_mask & (1 << n)) != 0

        else:
            # Fase Rekonstruksi: Butuh DP Array biasa untuk backtracking
            # dp[w] menyimpan index komponen yang ditambahkan untuk mencapai berat w
            dp = [-1] * (n + 1)
            dp[0] = 0 # Base case
            
            for i, size in enumerate(component_sizes):
                # Loop mundur agar tidak memakai komponen yang sama 2x
                for w in range(n, size - 1, -1):
                    if dp[w] == -1 and dp[w - size] != -1:
                        dp[w] = i
            
            if dp[n] == -1:
                return None # Seharusnya tidak terjadi jika binary search benar
            
            # Backtracking untuk mencari anggota tim Biru
            blue_team_indices = []
            curr_w = n
            while curr_w > 0:
                comp_idx = dp[curr_w]
                # Masukkan semua node dari komponen ini ke tim
                for node_idx in component_nodes[comp_idx]:
                    blue_team_indices.append(points[node_idx][2]) # Ambil index asli (1-based)
                
                size = component_sizes[comp_idx]
                curr_w -= size
            
            return blue_team_indices

    # 4. Binary Search pada Jawaban
    # Rentang jarak kuadrat: 0 sampai max jarak mungkin
    low = 0
    high = 4000000000000000000 # 2 * 10^9 dikuadratkan sekitar 4*10^18
    
    # Lakukan iterasi fix (misal 80 kali) untuk presisi tinggi tanpa masalah float epsilon
    # Karena kita main di squared distance integer, kita bisa binary search integer
    # Namun karena output butuh float, dan batasan soal real coordinates,
    # pendekatan binary search float pada 'limit_sq' aman.
    
    for _ in range(80):
        mid = (low + high) / 2
        if can_divide(mid):
            low = mid # Coba jarak yang lebih besar
        else:
            high = mid # Jarak terlalu besar, kurangi

    # 5. Output Hasil
    final_limit_sq = low
    result_team = can_divide(final_limit_sq, need_reconstruct=True)
    
    # Karena float binary search mungkin sedikit overshoot di iterasi terakhir
    # atau presisi, kita ambil hasil dari 'low'.
    # Jika rekonstruksi gagal (sangat jarang terjadi dgn 80 iterasi), kita coba 'low' sedikit dikurangi.
    if result_team is None:
        # Fallback kecil jika presisi float bermasalah di batas
        result_team = can_divide(final_limit_sq - 1e-9, need_reconstruct=True)

    print(f"{final_limit_sq**0.5:.10f}")
    print(*(result_team))

if __name__ == "__main__":
    solve()