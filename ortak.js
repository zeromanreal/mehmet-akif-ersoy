(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];

  // Menü
  const kok = document.documentElement, ac = $("#menu-ac"), katalog = $("#katalog");
  const menu = (acik) => {
    kok.classList.toggle("menu-acik", acik);
    ac.setAttribute("aria-expanded", String(acik));
    if (acik) $("a", katalog).focus();
  };
  ac.addEventListener("click", () => menu(true));
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && kok.classList.contains("menu-acik")) { menu(false); ac.focus(); }
  });
  document.addEventListener("click", (e) => {
    if (!kok.classList.contains("menu-acik") || ac.contains(e.target)) return;
    if (!katalog.contains(e.target) || e.target.closest("a")) menu(false);
  });
  const ok = $(".ok"), kitaplar = $(".kitaplar");
  ok.addEventListener("click", () => {
    const acik = ok.getAttribute("aria-expanded") !== "true";
    ok.setAttribute("aria-expanded", String(acik));
    kitaplar.hidden = !acik;
  });

  // Ana sayfada görünen bölümün düğmesi yanar
  const bolumler = $$("[data-bolum]").map((a) => [a, document.getElementById(a.dataset.bolum)]).filter(([, b]) => b);
  if (bolumler.length) {
    const izle = () => {
      let son = null;
      for (const [a, b] of bolumler) if (b.getBoundingClientRect().top < innerHeight * 0.4) son = a;
      const ana = $("[data-ana]");
      [ana, ...bolumler.map(([a]) => a)].forEach((a) => a.removeAttribute("aria-current"));
      (son || ana).setAttribute("aria-current", "true");
    };
    let bekle = false;
    addEventListener("scroll", () => { if (!bekle) { bekle = true; requestAnimationFrame(() => { bekle = false; izle(); }); } }, { passive: true });
    izle();
  }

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
