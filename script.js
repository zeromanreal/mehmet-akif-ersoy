(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];

  // Ritim: uzun hece iki, kısa hece bir birim
  const heceler = $$("#kita .h");
  const cal = $("#cal");
  const BIRIM = 210;
  let saat = 0, ses = null, sira = 0;

  const vurus = (uzun) => {
    if (!ses) return;
    const t = ses.currentTime, o = ses.createOscillator(), g = ses.createGain();
    o.type = uzun ? "sine" : "triangle";
    o.frequency.setValueAtTime(uzun ? 150 : 420, t);
    o.frequency.exponentialRampToValueAtTime(uzun ? 62 : 300, t + 0.14);
    g.gain.setValueAtTime(uzun ? 0.7 : 0.22, t);
    g.gain.exponentialRampToValueAtTime(0.001, t + (uzun ? 0.36 : 0.1));
    o.connect(g).connect(ses.destination);
    o.start(t);
    o.stop(t + 0.4);
  };
  const temizle = () => heceler.forEach((h) => h.classList.remove("vur", "oldu"));
  const dur = () => {
    clearTimeout(saat);
    saat = 0;
    heceler.forEach((h) => h.classList.remove("vur"));
    cal.classList.remove("calyor");
    $(".yazi", cal).textContent = "Ritmi dinle";
  };
  const adim = () => {
    heceler[sira - 1]?.classList.remove("vur");
    const h = heceler[sira];
    if (!h) return dur();
    const uzun = h.classList.contains("uzun");
    h.classList.add("vur", "oldu");
    vurus(uzun);
    const satirSonu = h.closest(".misra") !== heceler[sira + 1]?.closest(".misra");
    sira += 1;
    saat = setTimeout(adim, BIRIM * (uzun ? 2 : 1) + (satirSonu ? BIRIM * 2 : 0));
  };
  cal.hidden = false;
  cal.addEventListener("click", () => {
    if (saat) return dur();
    const Ses = window.AudioContext || window.webkitAudioContext;
    if (Ses) { ses ??= new Ses(); ses.resume(); }
    temizle();
    sira = 0;
    cal.classList.add("calyor");
    $(".yazi", cal).textContent = "Durdur";
    adim();
  });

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
