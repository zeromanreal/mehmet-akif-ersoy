(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];

  // Yazı boyutu
  const sinirla = (o) => Math.min(1.6, Math.max(0.8, Number(o) || 1));
  const olcekle = (o) => document.documentElement.style.setProperty("--olcek", o);
  let olcek = 1;
  try { olcek = sinirla(localStorage.getItem("olcek")); } catch {}
  olcekle(olcek);
  $$("[data-boy]").forEach((b) => b.addEventListener("click", () => {
    olcek = sinirla(olcek + Number(b.dataset.boy));
    olcekle(olcek);
    try { localStorage.setItem("olcek", olcek); } catch {}
  }));

  // İçindekiler, okunan şiiri gösterir
  const baglar = $$(".icindekiler a"), siirler = $$(".siir");
  if (matchMedia("(max-width: 899px)").matches) $(".icindekiler")?.removeAttribute("open");
  if (baglar.length) {
    const izle = () => {
      let son = siirler[0];
      for (const s of siirler) if (s.getBoundingClientRect().top < innerHeight * 0.35) son = s;
      baglar.forEach((a) => {
        const bu = a.hash === `#${son.id}`;
        if (bu && !a.hasAttribute("aria-current")) {
          const kutu = a.closest(".icindekiler");
          if (kutu.scrollHeight > kutu.clientHeight) kutu.scrollTop = a.offsetTop - kutu.clientHeight / 2;
        }
        bu ? a.setAttribute("aria-current", "true") : a.removeAttribute("aria-current");
      });
    };
    let bekle = false;
    addEventListener("scroll", () => { if (!bekle) { bekle = true; requestAnimationFrame(() => { bekle = false; izle(); }); } }, { passive: true });
    izle();
  }

  // Arama: şapka ve kesme işaretleri fark etmez
  const form = $(".ara");
  if (!form) return;
  const durum = $("#ara-durum"), liste = $(".sonuclar");
  const HARF = { "â": "a", "î": "i", "û": "u" };
  const sade = (s) => [...s.toLocaleLowerCase("tr")].map((h) => HARF[h] ?? (/[’'‘`]/.test(h) ? "" : h));
  let dizin = null;
  const yukle = async () => dizin ??= (await fetch("dizin.json").then((r) => {
    if (!r.ok) throw new Error(r.status);
    return r.json();
  })).map(([k, h, ad, dizeler]) => ({ k, h, ad, dizeler: dizeler.map((d) => [d, sade(d).join("")]) }));
  form.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const soru = sade($("input", form).value.trim()).join("");
    liste.replaceChildren();
    if (soru.length < 2) { durum.textContent = "En az iki harf yazın."; return; }
    durum.textContent = "Aranıyor";
    try { await yukle(); } catch { durum.textContent = "Arama dizini yüklenemedi. Bağlantınızı denetleyip yeniden arayın."; return; }
    let sayi = 0;
    for (const s of dizin) for (const [d, y] of s.dizeler) {
      const i = y.indexOf(soru);
      if (i < 0) continue;
      sayi += 1;
      if (sayi > 100) continue;
      // Sade metindeki yeri özgün dizeye çevir
      const esle = [];
      [...d].forEach((h, n) => sade(h).filter(Boolean).forEach(() => esle.push(n)));
      const harfler = [...d], bas = esle[i], son = esle[i + soru.length - 1] + 1;
      const li = document.createElement("li"), p = document.createElement("p"), a = document.createElement("a"), m = document.createElement("mark");
      m.textContent = harfler.slice(bas, son).join("");
      p.append(harfler.slice(0, bas).join(""), m, harfler.slice(son).join(""));
      a.href = s.h; a.textContent = `${s.ad}, ${s.k}`;
      li.append(p, a);
      liste.append(li);
    }
    durum.textContent = !sayi ? "Hiçbir dizede geçmiyor. Daha kısa bir kelime deneyin." : sayi > 100 ? `${sayi} dize bulundu, ilk 100'ü gösteriliyor.` : `${sayi} dize bulundu.`;
  });
})();
