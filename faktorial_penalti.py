import csv, statistics, sys, timeit
import pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

MOD = 1_000_000_007
UKURAN = [1, 10, 20, 50, 100, 200, 500, 1000, 2000, 4000, 6000, 8000, 10000]
sys.setrecursionlimit(20000)

def faktorial_iteratif(n):
    hasil = 1
    for i in range(2, n + 1):
        hasil *= i
    return hasil

def faktorial_rekursif(n):
    if n <= 1:
        return 1
    return n * faktorial_rekursif(n - 1)

# Versi modulo: biaya tiap perkalian konstan, sesuai asumsi analisis O(n)
def iteratif_mod(n):
    hasil = 1
    for i in range(2, n + 1):
        hasil = hasil * i % MOD
    return hasil

def rekursif_mod(n):
    if n <= 1:
        return 1
    return n * rekursif_mod(n - 1) % MOD

def ukur(fungsi, n, ulang=7):
    """Median waktu satu pemanggilan (milidetik)."""
    t = timeit.Timer(lambda: fungsi(n))
    jumlah, _ = t.autorange()
    jumlah = max(1, jumlah // 4)
    return statistics.median(t.repeat(ulang, jumlah)) / jumlah * 1000

def penendang_klub(df, klub, k=5):
    skuad = df[df.Club == klub].dropna(subset=["Penalties"])
    return skuad.nlargest(k, "Penalties")[["Name", "Penalties"]]

def main():
    df = pd.read_csv("FIFA17_official_data.csv")
    print("Contoh: 5 penendang terbaik FC Barcelona")
    print(penendang_klub(df, "FC Barcelona").to_string(index=False))
    for n in (5, 11):
        print(f"n={n}: {faktorial_iteratif(n):,} urutan")

    fungsi = {"iteratif_eksak": faktorial_iteratif, "rekursif_eksak": faktorial_rekursif,
              "iteratif_mod": iteratif_mod, "rekursif_mod": rekursif_mod}
    for n in UKURAN:  # pastikan kedua pendekatan memberi hasil sama
        assert faktorial_iteratif(n) == faktorial_rekursif(n)
        assert iteratif_mod(n) == rekursif_mod(n) == faktorial_iteratif(n) % MOD

    baris = []
    for n in UKURAN:
        r = {"n": n, **{nama: ukur(f, n) for nama, f in fungsi.items()}}
        baris.append(r)
        print(r)
    with open("hasil_benchmark.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=baris[0].keys()); w.writeheader(); w.writerows(baris)

    for jenis, judul in (("mod", "Modulo (perkalian berbiaya konstan)"),
                         ("eksak", "Eksak (bilangan bulat besar)")):
        plt.figure(figsize=(6, 4), dpi=250)
        x = [r["n"] for r in baris]
        plt.plot(x, [r[f"iteratif_{jenis}"] for r in baris], "o-", color="#1565c0", label="Iteratif")
        plt.plot(x, [r[f"rekursif_{jenis}"] for r in baris], "s--", color="#e65100", label="Rekursif")
        plt.title(judul); plt.xlabel("Ukuran masukan (n)"); plt.ylabel("Waktu (ms)")
        plt.grid(alpha=.3); plt.legend(); plt.tight_layout()
        plt.savefig(f"grafik_{jenis}.png"); plt.close()

    # Kemiringan log-log untuk n >= 1000: mendekati 1 berarti linear
    import numpy as np
    besar = [r for r in baris if r["n"] >= 1000]
    for nama in fungsi:
        k = np.polyfit(np.log([r["n"] for r in besar]), np.log([r[nama] for r in besar]), 1)[0]
        print(f"kemiringan {nama}: {k:.2f}")

if __name__ == "__main__":
    main()