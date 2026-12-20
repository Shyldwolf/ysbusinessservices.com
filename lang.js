document.addEventListener("DOMContentLoaded", () => {
  const btnEn = document.getElementById("btn-en");
  const btnEs = document.getElementById("btn-es");

  function applyLanguage(lang) {
    document.documentElement.lang = lang;

    document.querySelectorAll("[data-en]").forEach((el) => {
      const text = lang === "es" ? el.getAttribute("data-es") : el.getAttribute("data-en");

      // para inputs, textareas, buttons y otros elementos
      if (el.tagName === "INPUT" || el.tagName === "TEXTAREA") {
        if (el.hasAttribute("placeholder")) {
          el.placeholder = text || "";
        } else {
          el.value = text || "";
        }
      } else {
        el.textContent = text || "";
      }
    });

    if (btnEn && btnEs) {
      btnEn.classList.toggle("active", lang === "en");
      btnEs.classList.toggle("active", lang === "es");
    }

    localStorage.setItem("siteLang", lang);
  }

  function getPreferredLanguage() {
    const saved = localStorage.getItem("siteLang");
    if (saved === "en" || saved === "es") return saved;

    const browserLang = navigator.language || navigator.userLanguage || "en";
    return browserLang.toLowerCase().startsWith("es") ? "es" : "en";
  }

  // Dirección de esta misma página en el otro idioma (las legales no tienen).
  const toggle = document.querySelector(".lang-toggle");
  const otherPage = toggle && toggle.dataset.other;

  function goToOtherPage(lang) {
    localStorage.setItem("siteLang", lang);
    window.location.href = otherPage;
  }

  // Las páginas de /es/ ya vienen escritas en español: no hay textos que cambiar.
  if (document.documentElement.lang === "es") {
    localStorage.setItem("siteLang", "es");
    if (btnEs) btnEs.classList.add("active");
    if (btnEn) btnEn.addEventListener("click", () => goToOtherPage("en"));
    return;
  }

  const initialLang = getPreferredLanguage();
  applyLanguage(initialLang);

  if (btnEn) {
    btnEn.addEventListener("click", () => applyLanguage("en"));
  }

  if (btnEs) {
    btnEs.addEventListener("click", () => (otherPage ? goToOtherPage("es") : applyLanguage("es")));
  }
});