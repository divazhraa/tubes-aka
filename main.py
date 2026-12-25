import asyncio, json, sys, time
from js import JSON, KLUB, Chart, Object, document
from pyodide.ffi import to_js
from pyscript import when

sys.setrecursionlimit(20000)
data = json.loads(JSON.stringify(KLUB))


def iteratif(n, k):
    hasil = 1
    for i in range(k):
        hasil *= n - i
    return hasil


def rekursif(n, k):
    if k == 0:
        return 1
    return n * rekursif(n - 1, k - 1)


def el(id):
    return document.getElementById(id)


def ukur(f, n):
    """Ulangi minimal 30 ms, kembalikan rata-rata waktu per pemanggilan (ms)."""
    jumlah, mulai = 0, time.perf_counter()
    while True:
        f(n, n)
        jumlah += 1
        lama = time.perf_counter() - mulai
        if lama >= 0.03:
            return lama * 1000 / jumlah


def js_obj(x):
    return to_js(x, dict_converter=Object.fromEntries)


grafik = Chart.new(el("grafik"), js_obj({
    "type": "line",
    "data": {"datasets": [
        {"label": "Iteratif", "data": [], "borderColor": "#e91e7a", "backgroundColor": "#e91e7a"},
        {"label": "Rekursif", "data": [], "borderColor": "#7b3fe4", "backgroundColor": "#7b3fe4",
         "borderDash": [6, 4]}]},
    "options": {"scales": {
        "x": {"type": "linear", "title": {"display": True, "text": "Ukuran masukan n"}},
        "y": {"title": {"display": True, "text": "Waktu (ms)"}}}},
}))


@when("click", "#hitung")
def hitung(event):
    pemain = data[el("klub").value]
    n = len(pemain)
    try:
        k = max(1, min(n, int(el("k").value)))
    except ValueError:
        k = min(5, n)
    el("k").value = str(k)
    el("hi").textContent = f"{iteratif(n, k):,}".replace(",", ".")
    el("hr").textContent = f"{rekursif(n, k):,}".replace(",", ".")
    el("urutan").replaceChildren()
    for i, (nama, nilai) in enumerate(pemain[:k], 1):
        s = document.createElement("span")
        s.textContent = f"{i}. {nama} ({nilai})"
        el("urutan").appendChild(s)


@when("click", "#uji")
async def uji(event):
    try:
        ukuran = sorted({int(x) for x in el("ukuran").value.split(",")})
        if ukuran[0] < 1 or ukuran[-1] > 10000:
            raise ValueError
    except ValueError:
        el("status").textContent = "Isi bilangan bulat 1 sampai 10000, dipisahkan koma."
        return
    el("uji").disabled = True
    el("tabel").replaceChildren()
    titik = [[], []]
    for n in ukuran:
        el("status").textContent = f"Menguji n = {n}..."
        await asyncio.sleep(0.05)
        baris = el("tabel").insertRow()
        baris.insertCell().textContent = str(n)
        for j, f in enumerate((iteratif, rekursif)):
            try:
                t = ukur(f, n)
                titik[j].append({"x": n, "y": t})
                baris.insertCell().textContent = f"{t:.5f}"
            except RecursionError:
                baris.insertCell().textContent = "stack overflow"
    for j in (0, 1):
        grafik.data.datasets[j].data = js_obj(titik[j])
    grafik.update()
    el("status").textContent = "Pengujian selesai."
    el("uji").disabled = False
    el("unduh").disabled = False


@when("click", "#unduh")
def unduh(event):
    a = document.createElement("a")
    a.href = grafik.toBase64Image()
    a.download = "grafik.png"
    a.click()


for nama in sorted(data):
    opsi = document.createElement("option")
    opsi.textContent = nama
    el("klub").appendChild(opsi)
el("hitung").disabled = False
el("uji").disabled = False
el("status").textContent = "Siap digunakan."
