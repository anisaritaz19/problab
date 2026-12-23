from math import comb, exp, factorial, gamma, pi, sqrt
import numpy as np
from scipy import stats
from google import genai

# nama parameter dan nilai awal tiap distribusi
PARAMETER = {
    "Normal": {"mu": 50.0, "sigma": 10.0},
    "Uniform": {"a": 0.0, "b": 10.0},
    "Gamma": {"alpha": 2.0, "theta": 2.0},
    "Beta": {"alpha": 2.0, "beta": 3.0},
    "Binomial": {"n": 10, "p": 0.5},
    "Hypergeometrik": {"N": 50, "K": 20, "n": 10},
    "Geometrik": {"p": 0.3},
    "Poisson": {"lam": 4.0},
}
DISKRIT = ["Binomial", "Hypergeometrik", "Geometrik", "Poisson"]


def cek(nama, q):
    """Menolak parameter yang tidak masuk akal."""
    positif = {"sigma", "alpha", "beta", "theta", "lam"}
    if any(q[k] <= 0 for k in positif & q.keys()):
        raise ValueError("sigma, alpha, beta, theta, lambda harus > 0")
    if nama == "Uniform" and q["a"] >= q["b"]:
        raise ValueError("a harus lebih kecil dari b")
    if "p" in q and not 0 < q["p"] <= 1:
        raise ValueError("p harus di antara 0 dan 1")
    if nama == "Binomial" and q["n"] < 1:
        raise ValueError("n minimal 1")
    if nama == "Hypergeometrik" and not (0 <= q["K"] <= q["N"] and 1 <= q["n"] <= q["N"]):
        raise ValueError("harus 0 <= K <= N dan 1 <= n <= N")


def buat(nama, q):
    """Objek distribusi dari SciPy."""
    cek(nama, q)
    if nama == "Normal":
        return stats.norm(q["mu"], q["sigma"])
    if nama == "Uniform":
        return stats.uniform(q["a"], q["b"] - q["a"])
    if nama == "Gamma":
        return stats.gamma(q["alpha"], scale=q["theta"])
    if nama == "Beta":
        return stats.beta(q["alpha"], q["beta"])
    if nama == "Binomial":
        return stats.binom(q["n"], q["p"])
    if nama == "Hypergeometrik":
        return stats.hypergeom(q["N"], q["K"], q["n"])
    if nama == "Geometrik":
        return stats.geom(q["p"])
    return stats.poisson(q["lam"])


def peluang(d, nama, x):
    """f(x) untuk kontinu, P(X=x) untuk diskrit."""
    return float(d.pmf(x) if nama in DISKRIT else d.pdf(x))


def langkah(nama, q, x):
    """Mengembalikan rumus dan substitusi angka dalam LaTeX."""
    d = buat(nama, q)
    hasil = peluang(d, nama, x)
    if nama in DISKRIT:
        x = int(x)

    if nama == "Normal":
        m, s = q["mu"], q["sigma"]
        z = (x - m) / s
        rumus = r"f(x)=\frac{1}{\sigma\sqrt{2\pi}}e^{-z^2/2},\ z=\frac{x-\mu}{\sigma}"
        isi = [rf"z=\frac{{{x}-{m}}}{{{s}}}={z:.4f}",
               rf"\frac{{1}}{{\sigma\sqrt{{2\pi}}}}={1/(s*sqrt(2*pi)):.6f}",
               rf"e^{{-z^2/2}}={exp(-z*z/2):.6f}"]
    elif nama == "Uniform":
        a, b = q["a"], q["b"]
        rumus = r"f(x)=\frac{1}{b-a},\ a\le x\le b"
        isi = [rf"b-a={b}-{a}={b-a}",
               rf"{a}\le {x}\le {b}" if a <= x <= b else rf"x={x}\text{{ di luar }}[a,b],\ f(x)=0"]
    elif nama == "Gamma":
        a, t = q["alpha"], q["theta"]
        rumus = r"f(x)=\frac{x^{\alpha-1}e^{-x/\theta}}{\Gamma(\alpha)\,\theta^{\alpha}},\ x\ge0"
        isi = [rf"\Gamma({a})={gamma(a):.4f}", rf"\theta^{{\alpha}}={t**a:.4f}"]
        if x > 0:
            isi += [rf"x^{{\alpha-1}}={x**(a-1):.4f}", rf"e^{{-x/\theta}}={exp(-x/t):.6f}"]
    elif nama == "Beta":
        a, b = q["alpha"], q["beta"]
        B = gamma(a) * gamma(b) / gamma(a + b)
        rumus = r"f(x)=\frac{x^{\alpha-1}(1-x)^{\beta-1}}{B(\alpha,\beta)},\ 0\le x\le1"
        isi = [rf"B({a},{b})={B:.6f}"]
        if 0 < x < 1:
            isi += [rf"x^{{\alpha-1}}={x**(a-1):.6f}", rf"(1-x)^{{\beta-1}}={(1-x)**(b-1):.6f}"]
    elif nama == "Binomial":
        n, p = q["n"], q["p"]
        rumus = r"P(X=k)=\binom{n}{k}p^k(1-p)^{n-k}"
        isi = [rf"0\le k\le n={n}"]
        if 0 <= x <= n:
            isi = [rf"\binom{{{n}}}{{{x}}}={comb(n,x)}", rf"p^k={p**x:.6f}",
                   rf"(1-p)^{{n-k}}={(1-p)**(n-x):.6f}"]
    elif nama == "Hypergeometrik":
        N, K, n = q["N"], q["K"], q["n"]
        rumus = r"P(X=k)=\frac{\binom{K}{k}\binom{N-K}{n-k}}{\binom{N}{n}}"
        isi = [rf"\binom{{{N}}}{{{n}}}={comb(N,n)}"]
        if 0 <= x <= K and 0 <= n - x <= N - K:
            isi += [rf"\binom{{{K}}}{{{x}}}={comb(K,x)}",
                    rf"\binom{{{N-K}}}{{{n-x}}}={comb(N-K,n-x)}"]
    elif nama == "Geometrik":
        p = q["p"]
        rumus = r"P(X=k)=(1-p)^{k-1}p,\ k=1,2,\dots"
        isi = [rf"1-p={1-p:.4f}"]
        if x >= 1:
            isi += [rf"(1-p)^{{k-1}}={(1-p)**(x-1):.6f}"]
    else:
        lam = q["lam"]
        rumus = r"P(X=k)=\frac{\lambda^k e^{-\lambda}}{k!}"
        isi = [rf"e^{{-\lambda}}={exp(-lam):.6f}"]
        if x >= 0:
            isi += [rf"\lambda^k={lam**x:.4f}", rf"k!={factorial(x)}"]

    isi.append(rf"\text{{Hasil}}={hasil:.6f}")
    return rumus, isi


def ringkasan(nama, q, x):
    d = buat(nama, q)
    return {"peluang": peluang(d, nama, x), "kumulatif": float(d.cdf(x)),
            "mean": float(d.mean()), "variansi": float(d.var())}


def data_grafik(nama, q):
    d = buat(nama, q)
    awal, akhir = d.ppf(0.001), d.ppf(0.999)
    if nama in DISKRIT:
        x = np.arange(int(awal), int(akhir) + 1)
        return x, d.pmf(x)
    x = np.linspace(awal, akhir, 200)
    return x, d.pdf(x)


def simulasi(nama, q, jumlah=1000):
    """Data acak untuk animasi simulasi."""
    return buat(nama, q).rvs(size=jumlah)


def tanya_gemini(api_key, nama, q, x):
    data = ringkasan(nama, q, x)
    prompt = f"""Distribusi {nama}, parameter {q}, x = {x}, hasil {data}.
Jawab dalam bahasa Indonesia yang sederhana dengan urutan:
1. Interpretasi hasil
2. Rangkuman distribusi
3. Satu soal studi kasus
4. Jawaban dan pembahasan (paling akhir)
Untuk rumus gunakan $...$."""
def tanya_gemini(api_key, nama, q, x):
    data = ringkasan(nama, q, x)

    prompt = f"""Distribusi {nama}, parameter {q}, x = {x}, hasil {data}.
Jawab dalam bahasa Indonesia yang sederhana dengan urutan:
1. Interpretasi hasil
2. Rangkuman distribusi
3. Satu soal studi kasus
4. Jawaban dan pembahasan (paling akhir)
Untuk rumus gunakan $...$."""

    import time

    client = genai.Client(api_key=api_key)

    for percobaan in range(3):
        try:
            response = client.models.generate_content(
                model="gemini-3.8-flash",
                contents=prompt
            )
            return response.text
        except Exception as e:
            if "503" not in str(e) or percobaan == 2:
                raise RuntimeError(f"Gemini gagal: {e}")
            time.sleep(3)