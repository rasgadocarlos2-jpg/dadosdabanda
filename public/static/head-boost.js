/* Melhorias partilhadas: meta, favicon, idioma, skip-link, hamburger, hover/focus, SEO, A11y. */
(() => {
  // Idioma
  document.documentElement.lang = "pt-AO";

  const head = document.head;
  const add = (tag, attrs = {}) => {
    const el = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, v);
    head.appendChild(el);
    return el;
  };
  const has = (sel) => !!head.querySelector(sel);

  // As metas de SEO (descrição, canonical, Open Graph, JSON-LD) estão no HTML de cada página,
  // escritas por scripts/seo.py. Aqui fica só um recurso para páginas que ainda não as tenham.
  const desc = "Dados abertos sobre Angola: séries oficiais e documentos do Estado, cada valor com fonte e data.";

  // Favicon
  if (!has('link[rel="icon"]')) add("link", { rel: "icon", type: "image/svg+xml", href: "/favicon.svg" });

  // Theme color
  if (!has('meta[name="theme-color"]')) add("meta", { name: "theme-color", content: "#14274E" });

  // Preconnect para fontes (perf)
  if (!has('link[rel="preconnect"][href*="fonts.googleapis"]')) {
    add("link", { rel: "preconnect", href: "https://fonts.googleapis.com" });
    add("link", { rel: "preconnect", href: "https://fonts.gstatic.com", crossorigin: "" });
  }

  // description
  if (!has('meta[name="description"]')) add("meta", { name: "description", content: desc });

  // OpenGraph + Twitter cards
  const url = location.origin + location.pathname;
  const title = (document.title || "Dados da Banda").trim();
  const og = {
    "og:title": title, "og:description": desc, "og:url": url, "og:type": "website",
    "og:image": location.origin + "/og-image.png", "og:locale": "pt_AO",
    "og:site_name": "Dados da Banda",
  };
  const tw = {
    "twitter:card": "summary_large_image", "twitter:title": title, "twitter:description": desc,
    "twitter:image": location.origin + "/og-image.png",
  };
  for (const [p, c] of Object.entries(og)) if (!has(`meta[property="${p}"]`)) add("meta", { property: p, content: c });
  for (const [n, c] of Object.entries(tw)) if (!has(`meta[name="${n}"]`)) add("meta", { name: n, content: c });

  // Canonical
  if (!has('link[rel="canonical"]')) add("link", { rel: "canonical", href: url });

  // Estilo partilhado (hamburger, skip-link, hover/focus, dropdown mobile)
  const style = document.createElement("style");
  style.textContent = `
    .ddb-skip { position: absolute; top: -40px; left: 8px; z-index: 1000; background: #14274E; color: #fff; padding: 8px 12px; border-radius: 6px; text-decoration: none; font: 600 14px 'IBM Plex Sans', sans-serif; transition: top .15s; }
    .ddb-skip:focus { top: 8px; outline: 2px solid #B80F2D; outline-offset: 2px; }
    a:focus-visible, button:focus-visible, input:focus-visible, select:focus-visible, textarea:focus-visible { outline: 2px solid #B80F2D; outline-offset: 2px; border-radius: 4px; }
    .ddb-burger { display: none; cursor: pointer; background: #fff; border: 1px solid #14274E; border-radius: 8px; padding: 10px 12px; font: 600 15px 'IBM Plex Sans', sans-serif; min-height: 44px; align-items: center; gap: 8px; }
    .ddb-burger[aria-expanded="true"] { background: #14274E; color: #fff; }
    .ddb-burger svg { display: block; }
    @media (max-width: 720px) {
      header nav { display: none !important; width: 100%; order: 10; }
      header nav.ddb-open { display: flex !important; flex-direction: column !important; gap: 4px !important; padding: 12px 0 4px; border-top: 1px solid #E3E6EA; margin-top: 8px; }
      header nav.ddb-open a { padding: 10px 0; font-size: 17px !important; }
      .ddb-burger { display: inline-flex; margin-left: auto; }
      header .btn:not(.ddb-burger), header a.btn { display: none; }
      header nav.ddb-open ~ .btn, header nav.ddb-open ~ a.btn { display: inline-flex !important; margin-top: 8px; }
    }
    a.btn { display: inline-flex; align-items: center; justify-content: center; text-decoration: none; }
    .btn:not(:disabled):hover { background: #F3F5F7; }
    .btn[style*="B80F2D"]:hover { opacity: .92; }
    @media (prefers-reduced-motion: no-preference) {
      .btn, a { transition: background-color .15s, color .15s, opacity .15s; }
    }
    header nav a[aria-current="page"] { font-weight: 600; color: #B80F2D; }
    body::before { content: ""; display: block; height: 5px; background: #B80F2D; }
    .ddb-logo { display: inline-flex; align-items: center; gap: 10px; font: 600 20px 'IBM Plex Sans', sans-serif; letter-spacing: -.016em; color: #14274E; white-space: nowrap; }
    .ddb-logo::before { content: ""; width: 28px; height: 28px; background: url(/static/simbolo.svg) center/contain no-repeat; flex: none; }
    .ddb-burger { color: #14274E; }
    main p a, main li a, main .mut a, main .ans a, main div > a[style*="#B80F2D"], main div > a[style*="--accent"], main div > a[style*="#7A4B00"] { text-decoration: underline; text-underline-offset: 2px; }
    /* Equilíbrio: menu à direita do logótipo, rodapé centrado, texto com largura de leitura */
    @media (min-width: 721px) { header nav { justify-content: flex-end; } }
    footer > div { justify-content: center; text-align: center; align-items: center; }
    footer > div > span:first-child { flex: 1 1 100% !important; color: #CBD2D9; margin-bottom: 4px; }
    footer > div > .ddb-feito { flex: 1 1 100%; margin-top: 10px; padding-top: 12px; border-top: 1px solid #ffffff26; font: 600 13px 'IBM Plex Sans', sans-serif; letter-spacing: .08em; text-transform: uppercase; color: #F0C04F; }
    footer > div > a { opacity: .92; } footer > div > a:hover { opacity: 1; color: #F0C04F !important; }
    main p { text-wrap: pretty; }
    main h1, main h2 { text-wrap: balance; }
    /* Descarregar gráficos */
    .ddb-dl { display: flex; justify-content: flex-end; gap: 6px; flex-wrap: wrap; margin-top: 8px; font: 500 13px 'IBM Plex Sans', sans-serif; align-items: center; }
    .ddb-dl span { color: #4B5563; margin-right: 2px; }
    .ddb-dl button { font: 600 13px 'IBM Plex Sans', sans-serif; border: 1px solid #CBD2D9; background: #fff; color: #14274E; border-radius: 6px; padding: 5px 10px; min-height: 32px; cursor: pointer; }
    .ddb-dl button:hover { border-color: #14274E; background: #F3F5F7; }
    /* A11y: loading state */
    [aria-busy="true"] { cursor: progress; }
  `;
  head.appendChild(style);

  // Skip link + hamburger — depois do DOM carregar
  const init = () => {
    // Skip link
    if (!document.querySelector(".ddb-skip")) {
      const skip = document.createElement("a");
      skip.href = "#main"; skip.className = "ddb-skip"; skip.textContent = "Saltar para o conteúdo";
      document.body.insertBefore(skip, document.body.firstChild);
      const main = document.querySelector("main");
      if (main && !main.id) main.id = "main";
    }

    // Hamburger
    const header = document.querySelector("header");
    if (!header) return;
    const nav = header.querySelector("nav");
    nav?.querySelector(`a[href="${location.pathname}"]`)?.setAttribute("aria-current", "page");
    if (!nav || header.querySelector(".ddb-burger")) return;
    const btn = document.createElement("button");
    btn.className = "ddb-burger";
    btn.setAttribute("aria-expanded", "false");
    btn.setAttribute("aria-controls", "ddb-nav");
    btn.setAttribute("aria-label", "Abrir menu");
    btn.innerHTML = '<svg width="18" height="14" viewBox="0 0 18 14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><line x1="1" y1="2" x2="17" y2="2"/><line x1="1" y1="7" x2="17" y2="7"/><line x1="1" y1="12" x2="17" y2="12"/></svg>Menu';
    nav.id = "ddb-nav";
    const container = header.firstElementChild || header;
    container.appendChild(btn);
    btn.addEventListener("click", () => {
      const open = nav.classList.toggle("ddb-open");
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      btn.setAttribute("aria-label", open ? "Fechar menu" : "Abrir menu");
    });
  };

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();

  // ===== Descarregar gráficos (PNG, SVG) e dados (CSV) em todas as páginas =====
  // Uma página pode registar os dados de um gráfico: window.ddbCSV["id-do-svg"] = () => [[cabeçalho], [linha], ...]
  window.ddbCSV = window.ddbCSV || {};
  const PROPS = ["fill", "fill-opacity", "stroke", "stroke-width", "stroke-dasharray", "stroke-opacity", "opacity",
    "font-size", "font-weight", "font-family", "text-anchor", "dominant-baseline", "visibility", "display"];
  const slug = (s) => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 60) || "grafico";
  const tituloDe = (svg) => {
    let n = svg;
    while (n && n !== document.body) {
      let s = n.previousElementSibling;
      while (s) {
        const h = s.matches("h1,h2,h3") ? s : s.querySelector?.("h1,h2,h3");
        if (h && h.textContent.trim()) return h.textContent.trim();
        s = s.previousElementSibling;
      }
      n = n.parentElement;
    }
    return document.title.split("·")[0].trim();
  };
  const montar = (svg) => {
    const vb = svg.viewBox.baseVal;
    const W = vb && vb.width ? vb.width : svg.clientWidth, H = vb && vb.height ? vb.height : svg.clientHeight;
    const clone = svg.cloneNode(true);
    const orig = [svg, ...svg.querySelectorAll("*")], copia = [clone, ...clone.querySelectorAll("*")];
    orig.forEach((el, i) => {
      const cs = getComputedStyle(el), c = copia[i];
      if (cs.opacity === "0" && el !== svg) { c.remove(); return; }
      let st = "";
      for (const p of PROPS) { const v = cs.getPropertyValue(p); if (v) st += `${p}:${v};`; }
      c.setAttribute("style", st);
    });
    // Gráficos pequenos (ex.: donut 200×200) são ampliados para pelo menos 800 px de largura.
    const k = Math.max(1, 800 / W), Wo = Math.round(W * k), Ho = Math.round(H * k);
    const titulo = tituloDe(svg), topo = 56, base = 40, esc = 1;
    // Texto em camadas HTML por cima do SVG (ex.: total no centro do donut) passa para dentro da imagem.
    const camadas = svg.parentElement && getComputedStyle(svg.parentElement).position === "relative"
      ? [...svg.parentElement.children].filter(c => c !== svg && getComputedStyle(c).position === "absolute" && c.innerText.trim()) : [];
    const linhasCentro = camadas.flatMap(c => c.innerText.split("\n").map(s => s.trim()).filter(Boolean));
    const ns = "http://www.w3.org/2000/svg";
    const out = document.createElementNS(ns, "svg");
    out.setAttribute("xmlns", ns);
    out.setAttribute("width", Wo); out.setAttribute("height", Ho + topo + base);
    out.setAttribute("viewBox", `0 0 ${Wo} ${Ho + topo + base}`);
    out.setAttribute("font-family", "IBM Plex Sans, Arial, sans-serif");
    const esc_ = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;");
    const data = new Date().toLocaleDateString("pt-PT");
    out.innerHTML = `<rect width="100%" height="100%" fill="#ffffff"/><rect width="100%" height="5" fill="#B80F2D"/>
      <text x="16" y="${34 * esc}" font-size="${18 * esc}" font-weight="600" fill="#14274E">${esc_(titulo)}</text>
      <text x="16" y="${Ho + topo + 26}" font-size="${12 * esc}" fill="#4B5563">Dados da Banda · dadosdabanda.vercel.app · ${data}</text>`
      + linhasCentro.map((s, i) => `<text x="${Wo / 2}" y="${topo + Ho / 2 + (i - (linhasCentro.length - 1) / 2) * 40 + 10}" text-anchor="middle" font-size="${i === 1 ? 44 : 20}" font-weight="${i === 1 ? 600 : 400}" fill="${i === 1 ? "#14274E" : "#4B5563"}">${esc_(s)}</text>`).join("");
    clone.setAttribute("x", 0); clone.setAttribute("y", topo);
    clone.setAttribute("width", Wo); clone.setAttribute("height", Ho);
    clone.removeAttribute("style"); clone.removeAttribute("class");
    out.appendChild(clone);
    // as legendas do centro têm de ficar por cima do gráfico
    for (const tx of [...out.querySelectorAll(":scope > text")].slice(2)) out.appendChild(tx);
    return { xml: new XMLSerializer().serializeToString(out), W: Wo, H: Ho + topo + base, nome: slug(titulo) };
  };
  const baixar = (blob, nome) => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob); a.download = nome;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  };
  const png = (svg) => {
    const m = montar(svg), img = new Image();
    img.onload = () => {
      const k = 2, cv = document.createElement("canvas");
      cv.width = m.W * k; cv.height = m.H * k;
      const ctx = cv.getContext("2d"); ctx.scale(k, k); ctx.drawImage(img, 0, 0, m.W, m.H);
      cv.toBlob((b) => baixar(b, `${m.nome}.png`), "image/png");
    };
    img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(m.xml);
  };
  const csv = (svg) => {
    const linhas = window.ddbCSV[svg.id]();
    const txt = linhas.map(l => l.map(v => v == null ? "" : /[",;\n]/.test(String(v)) ? `"${String(v).replace(/"/g, '""')}"` : v).join(",")).join("\n");
    baixar(new Blob(["\ufeff" + txt], { type: "text/csv;charset=utf-8" }), `${slug(tituloDe(svg))}.csv`);
  };
  const ehGrafico = (svg) => !svg.closest("header, footer, .hero-mos, .ddb-dl, button, a") && svg.getAttribute("aria-hidden") !== "true"
    && svg.viewBox.baseVal && svg.viewBox.baseVal.width >= 180;
  const equipar = () => {
    for (const svg of document.querySelectorAll("main svg")) {
      if (svg._ddbBarra) {  // os dados podem ser registados depois de o gráfico aparecer
        if (svg.id && window.ddbCSV[svg.id] && !svg._ddbBarra.querySelector('[data-f="csv"]'))
          svg._ddbBarra.insertAdjacentHTML("beforeend", '<button type="button" data-f="csv">Dados CSV</button>');
        continue;
      }
      if (!ehGrafico(svg)) continue;
      const barra = document.createElement("div");
      barra.className = "ddb-dl";
      barra.innerHTML = `<span>Descarregar:</span><button type="button" data-f="png">Imagem PNG</button><button type="button" data-f="svg">SVG</button>${svg.id && window.ddbCSV[svg.id] ? '<button type="button" data-f="csv">Dados CSV</button>' : ""}`;
      barra.addEventListener("click", (e) => {
        const f = e.target.dataset.f; if (!f) return;
        if (f === "png") png(svg);
        else if (f === "svg") { const m = montar(svg); baixar(new Blob([m.xml], { type: "image/svg+xml" }), `${m.nome}.svg`); }
        else csv(svg);
      });
      // Se o SVG está num contentor com camadas por cima (ex.: centro do donut), a barra vai a seguir ao contentor.
      const alvo = getComputedStyle(svg.parentElement).position === "relative" ? svg.parentElement : svg;
      alvo.after(barra);
      svg._ddbBarra = barra;
    }
  };
  window.ddbEquiparGraficos = equipar;
  const arrancar = () => { equipar(); for (const ms of [800, 2000, 4000, 8000]) setTimeout(equipar, ms); };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", arrancar);
  else arrancar();

  // ===== Incorporar um gráfico noutro site (iframe para /embed.html) =====
  window.ddbIncorporar = (id) => {
    if (!id) return;
    const url = `${location.origin}/embed.html?s=${encodeURIComponent(id)}`;
    const codigo = `<iframe src="${url}" width="100%" height="420" style="border:1px solid #E3E6EA;border-radius:8px;max-width:760px" loading="lazy" title="Gráfico: Dados da Banda"></iframe>`;
    let d = document.getElementById("ddb-inc");
    if (!d) {
      d = document.createElement("dialog"); d.id = "ddb-inc";
      d.style.cssText = "border:0;border-radius:12px;padding:24px;max-width:640px;width:calc(100% - 32px);color:#14274E;font-family:'IBM Plex Sans',sans-serif";
      document.body.appendChild(d);
    }
    d.innerHTML = `<h2 style="margin:0 0 6px;font-size:20px">Incorporar este gráfico</h2>
      <p style="margin:0 0 12px;color:#4B5563;font-size:15px">Copia o código e cola-o no teu site, blogue ou artigo. O gráfico actualiza-se sozinho quando saem dados novos e mostra sempre a fonte.</p>
      <textarea readonly rows="4" style="width:100%;box-sizing:border-box;font:500 13px 'IBM Plex Mono',monospace;border:1px solid #CBD2D9;border-radius:8px;padding:10px">${codigo.replace(/</g, "&lt;")}</textarea>
      <div style="display:flex;gap:8px;justify-content:flex-end;margin-top:12px;flex-wrap:wrap">
      <a class="btn" href="${url}" target="_blank" rel="noopener" style="font:600 15px 'IBM Plex Sans',sans-serif;border:1px solid #14274E;border-radius:8px;padding:10px 16px;color:#14274E">Pré-visualizar</a>
      <button type="button" data-c style="font:600 15px 'IBM Plex Sans',sans-serif;background:#B80F2D;color:#fff;border:0;border-radius:8px;padding:10px 16px;cursor:pointer">Copiar código</button>
      <button type="button" data-f style="font:600 15px 'IBM Plex Sans',sans-serif;background:#fff;border:1px solid #CBD2D9;border-radius:8px;padding:10px 16px;cursor:pointer">Fechar</button></div>`;
    d.querySelector("[data-f]").onclick = () => d.close();
    d.querySelector("[data-c]").onclick = async (e) => {
      try { await navigator.clipboard.writeText(codigo); } catch { d.querySelector("textarea").select(); document.execCommand("copy"); }
      e.target.textContent = "Copiado ✓";
    };
    d.showModal();
  };
})();
