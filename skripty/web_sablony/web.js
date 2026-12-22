// Web Etnomapy: zvětšení mapy v okně, hledání obce, lišta s čísly sporných území. Bez JavaScriptu vede náhled na obrázek.
const $ = id => document.getElementById(id);

// starší odkaz na oddíl, který je teď na podstránce (/slovacko/#uzemi-5)
const presun = location.hash && $(decodeURIComponent(location.hash.slice(1)))?.dataset.presun;
if (presun) location.replace(presun);

if (document.querySelector("a.nahled, a.mapka")) {
  document.body.insertAdjacentHTML("beforeend", `<dialog id="okno" aria-label="Zvětšená mapa">
    <form method="dialog"><button class="zavrit">Zavřít</button></form>
    <a id="okno-odkaz" href=""><img id="okno-img" alt=""></a></dialog>`);
  // na telefonu je mapa větší než displej: začíná uprostřed a posouvá se prstem
  $("okno-img").addEventListener("load", () => {
    const o = $("okno");
    o.scrollTo((o.scrollWidth - o.clientWidth) / 2, (o.scrollHeight - o.clientHeight) / 2);
  });
  document.addEventListener("click", ev => {
    const a = ev.target.closest("a.nahled, a.mapka");
    if (!a || ev.ctrlKey || ev.metaKey || ev.shiftKey) return;
    ev.preventDefault();
    $("okno-img").src = $("okno-odkaz").href = a.href;
    $("okno-img").alt = a.querySelector("img").alt;
    $("okno").showModal();
  });
  $("okno").addEventListener("click", ev => { if (ev.target === $("okno")) $("okno").close(); });
}

// hledání obce; HLEDANI = {nenalezeno, barvy, obce: [[katastr, obec, region, krojový okrsek, přechodné pásmo, sporné], …],
// uzemi: {číslo: název}} je v obce.js; sporné = číslo území, 0 = není, -1 = mimo popsaná území
if ($("q")) {
  const bezHacku = s => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  const cisti = s => s.replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));
  const sporne = n => !n ? "" : !HLEDANI.uzemi[n] ? ", sporné zařazení" :
    `. Sporné zařazení: <a href="sporna/#uzemi-${n}">${n} ${cisti(HLEDANI.uzemi[n])}</a>`;
  $("obec").addEventListener("submit", ev => ev.preventDefault());
  $("q").addEventListener("input", () => {
    const t = bezHacku($("q").value.trim());
    if (t.length < 2) { $("nalezy").innerHTML = ""; return; }
    const nalez = HLEDANI.obce.filter(o => bezHacku(o[0]).includes(t) || bezHacku(o[1]).includes(t));
    $("nalezy").innerHTML = !nalez.length ? `<li>${cisti(HLEDANI.nenalezeno)}</li>` :
      nalez.slice(0, 12).map(o => `<li><span class="vzorek" style="background:${HLEDANI.barvy[o[2]]}"></span><b>${cisti(o[0])}</b>${o[0].startsWith(o[1]) ? "" : " (obec " + cisti(o[1]) + ")"}
        <span>${cisti(o[2])}${o[3] ? ", krojový okrsek " + cisti(o[3]) : ""}${o[4] ? ", přechodné pásmo" : ""}${sporne(o[5])}</span></li>`).join("") +
      (nalez.length > 12 ? `<li class="pozn">Zobrazeno 12 z ${nalez.length}; upřesněte hledání.</li>` : "");
  });
}

// v liště s čísly vyznačit území, které je právě na obrazovce
if ($("cisla-uzemi")) {
  const uzemi = [...document.querySelectorAll(".uzemi")], cisla = [...document.querySelectorAll("#cisla-uzemi a")];
  const kdeJsem = () => {
    let n = -1;
    uzemi.forEach((u, i) => { if (u.getBoundingClientRect().top < innerHeight * 0.4) n = i; });
    cisla.forEach((a, i) => i === n ? a.setAttribute("aria-current", "true") : a.removeAttribute("aria-current"));
    $("ktere").textContent = n < 0 ? "" : cisla[n].title;
  };
  addEventListener("scroll", kdeJsem, {passive: true});
  kdeJsem();
}
