(() => {
  const offline = window.staticGrid;
  const main = document.querySelector("main");
  const tokenize = text =>
    text.toLowerCase().normalize("NFKD").replace(/[\u0300-\u036f]/g, "").match(/[a-z0-9]+/g) || [];

  function searchLocal(query) {
    const terms = tokenize(query);
    if (!terms.length) return [];
    return offline.riders.filter(r => {
      const words = tokenize(r.name + " " + (r.number || ""));
      return terms.every(t => words.some(w => w.startsWith(t)));
    });
  }

  async function suggestions(query) {
    if (offline) return searchLocal(query).slice(0, 8);
    const response = await fetch("/api/riders?q=" + encodeURIComponent(query));
    if (!response.ok) throw new Error("Search unavailable");
    return response.json();
  }

  function wireSearch() {
    const form = main.querySelector(".finder");
    if (!form) return;
    const field = form.elements.query;
    const panel = form.querySelector(".matches");
    let timer, revision = 0;
    function close() {
      revision++;
      clearTimeout(timer);
      panel.hidden = true;
    }
    function message(text) {
      const span = document.createElement("span");
      span.textContent = text;
      panel.replaceChildren(span);
      panel.hidden = false;
    }
    field.oninput = () => {
      close();
      const query = field.value.trim(), request = revision;
      if (!query) return;
      timer = setTimeout(async () => {
        try {
          const riders = await suggestions(query);
          if (revision !== request) return;
          if (!riders.length) return message("Aucun pilote trouvé.");
          panel.replaceChildren(...riders.map(r => {
            const link = document.createElement("a");
            link.href = (offline ? "#/" : "/") + r.id;
            link.textContent = (r.number || "–") + " · " + r.name;
            const team = document.createElement("small");
            team.textContent = r.team;
            link.append(team);
            return link;
          }));
          panel.hidden = false;
        } catch {
          if (revision === request) message("Recherche indisponible.");
        }
      }, 120);
    };
    form.onkeydown = event => {
      if (event.key === "Escape") { close(); field.focus(); }
    };
    form.onfocusout = event => { if (!form.contains(event.relatedTarget)) close(); };
    form.onsubmit = event => {
      close();
      if (!offline) return;
      event.preventDefault();
      location.hash = "/recherche?query=" + encodeURIComponent(field.value.trim());
    };
  }

  // The exported edition contains the same server-rendered pages, with hash links.
  function showOfflinePage() {
    const route = new URL("https://offline.invalid/" + location.hash.slice(2));
    const path = Object.hasOwn(offline.pages, route.pathname) ? route.pathname : "/";
    main.innerHTML = offline.pages[path];
    const active = path === "/" ? "home" : path === "/teams" ? "teams" :
                   path === "/recherche" ? "search" : "riders";
    for (const link of document.querySelectorAll("nav a")) {
      if (link.dataset.nav === active) link.setAttribute("aria-current", "page");
      else link.removeAttribute("aria-current");
    }
    const query = (route.searchParams.get("query") || "").trim().slice(0, 64);
    if (path === "/recherche" && query) {
      main.querySelector("input").value = query;
      const ids = new Set(searchLocal(query).map(r => r.id));
      const template = document.createElement("template");
      template.innerHTML = offline.pages["/riders"];
      const cards = [...template.content.querySelectorAll(".rider")];
      main.querySelector("#results").replaceChildren(
        ...cards.filter(el => ids.has(el.getAttribute("href").slice(2)))
      );
      main.querySelector("#result-title").textContent =
        ids.size + " résultat" + (ids.size > 1 ? "s" : "") + " pour « " + query + " »";
      main.querySelector("#no-results").hidden = ids.size > 0;
    }
    document.title = main.querySelector("h1").textContent + " · MotoGP Explorer";
    wireSearch();
    window.scrollTo(0, 0);
  }

  if (offline) {
    window.addEventListener("hashchange", showOfflinePage);
    showOfflinePage();
  } else wireSearch();
})();
