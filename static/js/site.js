// SMART MOVE — comportements légers. Le site reste utilisable sans JavaScript.
(function () {
  document.documentElement.classList.remove("no-js");

  var toggle = document.querySelector("[data-menu-toggle]");
  var nav = document.getElementById("site-nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      toggle.querySelector("use").setAttribute("href", toggle.dataset.sprite + (open ? "#close" : "#menu"));
      document.body.style.overflow = open ? "hidden" : "";
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("is-open")) { toggle.click(); toggle.focus(); }
    });
  }

  // Sous-menus : ouverture au clavier / au toucher sur ordinateur.
  document.querySelectorAll(".has-sub > button").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var li = btn.parentElement;
      var open = li.classList.toggle("open");
      btn.setAttribute("aria-expanded", open ? "true" : "false");
    });
  });

  // Empêche le double envoi d'un formulaire.
  document.querySelectorAll("form[data-once]").forEach(function (form) {
    form.addEventListener("submit", function () {
      var btn = form.querySelector("[type=submit]");
      if (btn) { btn.disabled = true; btn.setAttribute("aria-busy", "true"); }
    });
  });
})();
