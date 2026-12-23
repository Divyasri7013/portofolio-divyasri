(() => {
  const modal = document.getElementById("profile-modal");
  const modalTitle = document.getElementById("modal-title");
  const modalBody = document.getElementById("modal-body");
  const modalFooter = document.getElementById("modal-footer");
  const modalDots = document.getElementById("modal-dots");
  const closeButton = modal.querySelector("[data-close]");
  const sectionKeys = ["education", "skills", "projects", "internships", "certifications", "achievements", "activities", "goal", "contact"];
  let previousFocus = null;
  let activeSection = null;

  function openModal(key) {
    const template = document.getElementById(`tpl-${key}`);
    if (!template) return;

    if (!modal.classList.contains("is-open")) previousFocus = document.activeElement;
    activeSection = sectionKeys.indexOf(key);
    modalTitle.textContent = template.dataset.title;
    modalBody.replaceChildren(template.content.cloneNode(true));
    modalFooter.hidden = activeSection === -1;
    if (activeSection !== -1) {
      modalFooter.querySelector('[data-step="previous"]').dataset.open = sectionKeys[(activeSection + sectionKeys.length - 1) % sectionKeys.length];
      modalFooter.querySelector('[data-step="next"]').dataset.open = sectionKeys[(activeSection + 1) % sectionKeys.length];
      modalDots.replaceChildren(...sectionKeys.map((sectionKey, index) => {
        const dot = document.createElement("button");
        dot.type = "button";
        dot.className = `modal-dot${index === activeSection ? " is-current" : ""}`;
        dot.dataset.open = sectionKey;
        dot.setAttribute("aria-label", `Open ${document.getElementById(`tpl-${sectionKey}`).dataset.title}`);
        if (index === activeSection) dot.setAttribute("aria-current", "step");
        return dot;
      }));
    }
    modal.classList.add("is-open");
    modal.setAttribute("aria-hidden", "false");
    document.body.classList.add("modal-open");
    closeButton.focus();

    modalBody.querySelectorAll(".skill-fill").forEach((bar, index) => {
      window.setTimeout(() => {
        bar.style.transform = `scaleX(${Number(bar.dataset.level) / 100})`;
      }, 120 + index * 45);
    });
    modalBody.querySelectorAll(":scope > *, .timeline-item, .project-card, .skill-group, .info-tile").forEach((item, index) => {
      item.style.setProperty("--enter-delay", `${Math.min(index * 55, 330)}ms`);
      item.classList.add("modal-enter");
    });
  }

  function closeModal() {
    if (!modal.classList.contains("is-open")) return;
    modal.classList.remove("is-open");
    modal.setAttribute("aria-hidden", "true");
    document.body.classList.remove("modal-open");
    activeSection = null;
    if (previousFocus && typeof previousFocus.focus === "function") previousFocus.focus();
  }

  document.addEventListener("click", (event) => {
    const target = event.target instanceof Element ? event.target : null;
    const opener = target?.closest("[data-open]");
    if (opener) {
      event.preventDefault();
      openModal(opener.dataset.open);
      return;
    }
    if (target?.closest("[data-close]") || event.target === modal) {
      closeModal();
    }
  });

  document.addEventListener("keydown", (event) => {
    if (!modal.classList.contains("is-open")) return;
    if (event.key === "Escape") closeModal();
    const typing = event.target instanceof Element && event.target.closest("input, textarea, select, [contenteditable='true']");
    if (!typing && activeSection !== -1 && (event.key === "ArrowLeft" || event.key === "ArrowRight")) {
      event.preventDefault();
      const direction = event.key === "ArrowRight" ? 1 : -1;
      openModal(sectionKeys[(activeSection + direction + sectionKeys.length) % sectionKeys.length]);
    }
    if (event.key === "Tab" && modal.classList.contains("is-open")) {
      const focusable = [...modal.querySelectorAll('a[href], button:not([disabled]), input:not([disabled]), textarea:not([disabled]), select:not([disabled])')];
      if (!focusable.length) return;
      const first = focusable[0];
      const last = focusable[focusable.length - 1];
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    }
  });

  document.querySelectorAll(".toast").forEach((toast) => {
    window.setTimeout(() => toast.classList.add("toast-hiding"), 5000);
    toast.addEventListener("transitionend", () => toast.remove(), { once: true });
  });

  if (window.location.hash === "#contact") openModal("contact");
})();