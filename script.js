(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];

  // Hayat: yıl ve bölüm kaydırmayı izler
  const yil = $("#yil"), olaylar = $$(".bolum, .olaylar li"), baglar = $$(".bolumler a");
  let bekle = false;
  const izle = () => {
    bekle = false;
    const cizgi = innerHeight * 0.45;
    let son = olaylar[0];
    for (const o of olaylar) if (o.getBoundingClientRect().top < cizgi) son = o;
    yil.textContent = son.dataset.year;
    const id = son.closest(".bolum").id;
    baglar.forEach((a) => a.hash === `#${id}` ? a.setAttribute("aria-current", "true") : a.removeAttribute("aria-current"));
  };
  addEventListener("scroll", () => { if (!bekle) { bekle = true; requestAnimationFrame(izle); } }, { passive: true });
  izle();

  // Marş adımları: geniş ekranda biri hep açık
  const genis = matchMedia("(min-width: 900px)");
  const adimlar = $$(".adim button");
  const ac = (b, acik) => {
    b.setAttribute("aria-expanded", String(acik));
    (b.closest("li").querySelector(".panel")).hidden = !acik;
  };
  adimlar.forEach((b) => b.addEventListener("click", () => {
    const acikti = b.getAttribute("aria-expanded") === "true";
    adimlar.forEach((x) => ac(x, false));
    ac(b, genis.matches || !acikti);
  }));
  const ilk = () => { if (!adimlar.some((b) => b.getAttribute("aria-expanded") === "true") || adimlar.every((b) => b.getAttribute("aria-expanded") === "true")) adimlar.forEach((b, i) => ac(b, i === 0)); };
  ilk();
  genis.addEventListener("change", ilk);

  // Safahat rafı
  const sirtlar = $$(".sirt");
  sirtlar.forEach((b) => b.addEventListener("click", () => {
    sirtlar.forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
    const d = b.dataset;
    $("#k-ad").textContent = d.t; $("#k-metin").textContent = d.s;
    $("#k-yil").textContent = d.y; $("#k-siir").textContent = d.p; $("#k-misra").textContent = d.l;
  }));

  // Harita
  const duraklar = $$(".duraklar button");
  const git = (b) => {
    duraklar.forEach((x) => ac(x, x === b));
    $$(".nokta").forEach((n) => n.classList.toggle("secili", n.dataset.place === b.dataset.place));
    $$(".yol").forEach((y) => {
      y.classList.toggle("gecti", +y.dataset.i < +b.dataset.i);
      y.classList.toggle("simdi", +y.dataset.i === +b.dataset.i);
    });
  };
  duraklar.forEach((b) => b.addEventListener("click", () => git(b)));
  git(duraklar[0]);

  // Büyütme
  const pencere = $("#buyut");
  $$("[data-zoom]").forEach((a) => {
    const img = $("img", a);
    const yok = () => { a.closest(".fig").classList.add("yok"); a.textContent = "Görsel yüklenemedi. Wikimedia Commons'ta aç"; };
    if (img.complete && img.naturalWidth === 0 && img.currentSrc) yok(); else img.addEventListener("error", yok);
    a.addEventListener("click", (ev) => {
      if (ev.metaKey || ev.ctrlKey || ev.shiftKey || !pencere.showModal || a.closest(".yok")) return;
      ev.preventDefault();
      const b = $("img", pencere);
      b.src = a.dataset.zoom; b.alt = img.alt;
      $("span", pencere).textContent = `${img.alt}.`;
      $("a", pencere).href = a.href;
      pencere.showModal();
    });
  });
  $(".kapat").addEventListener("click", () => pencere.close());
  pencere.addEventListener("click", (ev) => { if (ev.target === pencere) pencere.close(); });
})();
