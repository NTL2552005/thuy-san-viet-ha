(function () {
  function ready(callback) {
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", callback);
    } else {
      callback();
    }
  }

  ready(function () {
    var toggle = document.querySelector(".mobile-menu-toggle");
    var nav = document.querySelector(".site-nav");
    var overlay = document.querySelector(".mobile-menu-overlay");

    if (!toggle || !nav) return;

    if (!overlay) {
      overlay = document.createElement("div");
      overlay.className = "mobile-menu-overlay";
      document.body.appendChild(overlay);
    }

    function closeMenu() {
      nav.classList.remove("is-open");
      overlay.classList.remove("is-open");
      document.body.classList.remove("mobile-menu-open");
      toggle.setAttribute("aria-expanded", "false");
      toggle.setAttribute("aria-label", "Mở menu");
    }

    toggle.addEventListener("click", function (event) {
      event.preventDefault();
      event.stopPropagation();
      var open = !nav.classList.contains("is-open");
      nav.classList.toggle("is-open", open);
      overlay.classList.toggle("is-open", open);
      document.body.classList.toggle("mobile-menu-open", open);
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      toggle.setAttribute("aria-label", open ? "Đóng menu" : "Mở menu");
    });

    overlay.addEventListener("click", closeMenu);

    nav.querySelectorAll("a").forEach(function (link) {
      var dropdownParent = link.closest(".site-nav__dropdown");
      var isDropdownToggle = dropdownParent && dropdownParent.querySelector(":scope > a") === link;
      if (isDropdownToggle) return;

      link.addEventListener("click", function (event) {
        if (window.matchMedia("(max-width: 640px)").matches) {
          event.preventDefault();
          closeMenu();
          window.location.assign(link.href);
        } else {
          closeMenu();
        }
      });

      link.addEventListener("pointerup", function (event) {
        if (window.matchMedia("(max-width: 640px)").matches) {
          event.preventDefault();
          closeMenu();
          window.location.assign(link.href);
        }
      });
    });

    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") closeMenu();
    });

    var dropdowns = nav.querySelectorAll(".site-nav__dropdown");
    dropdowns.forEach(function (dropdown) {
      var dropdownToggle = dropdown.querySelector(":scope > a");
      var menu = dropdown.querySelector(".site-nav__menu");
      if (!dropdownToggle || !menu) return;

      dropdownToggle.addEventListener("click", function (event) {
        event.preventDefault();
        dropdowns.forEach(function (other) {
          if (other !== dropdown) {
            other.classList.remove("is-open");
            var otherToggle = other.querySelector(":scope > a");
            if (otherToggle) otherToggle.setAttribute("aria-expanded", "false");
          }
        });
        var open = !dropdown.classList.contains("is-open");
        dropdown.classList.toggle("is-open", open);
        dropdownToggle.setAttribute("aria-expanded", open ? "true" : "false");
      });
    });
  });
})();
