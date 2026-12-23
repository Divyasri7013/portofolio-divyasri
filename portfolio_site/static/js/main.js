(() => {
  const modal = document.getElementById("profile-modal");
  const modalTitle = document.getElementById("modal-title");
  const modalKicker = modal.querySelector(".modal-kicker");
  const modalSubtitle = modal.querySelector("#modal-subtitle");
  const modalBody = document.getElementById("modal-body");
  const modalFooter = document.getElementById("modal-footer");
  const modalDots = document.getElementById("modal-dots");
  const closeButton = modal.querySelector("[data-close]");
  const sectionKeys = ["education", "skills", "projects", "internships", "certifications", "achievements", "activities", "goal", "resume", "contact"];
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let previousFocus = null;
  let activeSection = -1;
  let pendingCarouselOpener = null;
  let modalRouteWasPushed = false;
  let originalDocumentTitle = document.title;
  let modalTransitionToken = 0;
  let pdfLibraryPromise = null;
  let pdfDocumentPromise = null;
  let pdfZoom = 1;
  let pdfRenderToken = 0;
  let resizeTimer = 0;

  function animateCount(element, target, suffix = "") {
    const end = Number(target) || 0;
    if (reducedMotion) {
      element.textContent = `${end}${suffix}`;
      return;
    }
    const start = performance.now();
    const duration = 850;
    function frame(now) {
      const progress = Math.min((now - start) / duration, 1);
      const eased = 1 - (1 - progress) ** 3;
      element.textContent = `${Math.round(end * eased)}${suffix}`;
      if (progress < 1) requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  }

  function drawDonut(root) {
    const chips = [...root.querySelectorAll("[data-tech-chip][data-percent]")];
    const group = root.querySelector("[data-donut-segments]");
    if (!group || !chips.length) return;
    const circumference = 2 * Math.PI * 40;
    const themeStyles = getComputedStyle(document.documentElement);
    const palette = ["--teal", "--tan", "--sky", "--teal-dark", "--sky-soft", "--tan"].map((token) => themeStyles.getPropertyValue(token).trim()).filter(Boolean);
    let offset = 0;
    const circles = chips.map((chip, index) => {
      const length = circumference * Number(chip.dataset.percent) / 100;
      const circle = document.createElementNS("http://www.w3.org/2000/svg", "circle");
      circle.setAttribute("class", "donut-segment");
      circle.setAttribute("cx", "50");
      circle.setAttribute("cy", "50");
      circle.setAttribute("r", "40");
      circle.setAttribute("stroke", palette[index % palette.length]);
      circle.setAttribute("stroke-dasharray", `${length} ${circumference - length}`);
      circle.setAttribute("stroke-dashoffset", String(-offset));
      circle.dataset.index = String(index);
      offset += length;
      group.append(circle);
      return circle;
    });
    function select(index) {
      const chip = chips[index];
      circles.forEach((circle, circleIndex) => circle.classList.toggle("is-highlight", circleIndex === index));
      chips.forEach((item, chipIndex) => item.classList.toggle("is-active", chipIndex === index));
      const value = root.querySelector("[data-donut-value]");
      const name = root.querySelector("[data-donut-name]");
      const note = root.querySelector("[data-tech-note]");
      animateCount(value, chip.dataset.percent, "%");
      name.textContent = chip.dataset.name;
      note.textContent = chip.dataset.note;
    }
    chips.forEach((chip, index) => {
      chip.addEventListener("pointerenter", () => select(index));
      chip.addEventListener("focus", () => select(index));
    });
    root.querySelector("[data-donut-value]").textContent = "100%";
  }

  function setupModalContent(key) {
    setupProjectCoverImages(modalBody);
    modalBody.querySelectorAll("[data-donut-segments]").forEach((group) => drawDonut(group.closest(".tech-usage")));
    if (key === "skills") {
      const skillCards = [...modalBody.querySelectorAll("[data-skill-card]")];
      const filters = [...modalBody.querySelectorAll("[data-skill-filter]")];
      const filterTimers = new WeakMap();

      modalBody.querySelectorAll("[data-skill-summary-count]").forEach((count) => {
        animateCount(count, count.dataset.skillSummaryCount);
      });

      skillCards.forEach((card, index) => {
        const toggle = card.querySelector(".skill-card-toggle");
        const details = card.querySelector(".skill-detail");
        toggle.addEventListener("click", () => {
          const expanded = toggle.getAttribute("aria-expanded") !== "true";
          toggle.setAttribute("aria-expanded", String(expanded));
          card.classList.toggle("is-expanded", expanded);
          details.hidden = !expanded;
        });

        const progress = card.querySelector("[data-skill-progress]");
        const fill = progress?.querySelector(".skill-track-fill");
        if (fill) {
          const scale = Number(progress.dataset.level) / 100;
          fill.style.transform = "scaleX(0)";
          if (reducedMotion) fill.style.transform = `scaleX(${scale})`;
          else requestAnimationFrame(() => { fill.style.transform = `scaleX(${scale})`; });
        }

        if (!reducedMotion && index < 12) {
          card.style.setProperty("--skill-enter-delay", `${index * 40}ms`);
          card.classList.add("skill-card-enter");
        }
      });

      filters.forEach((filter) => {
        filter.setAttribute("aria-pressed", String(filter.classList.contains("is-active")));
        filter.addEventListener("click", () => {
          filters.forEach((item) => {
            const active = item === filter;
            item.classList.toggle("is-active", active);
            item.setAttribute("aria-pressed", String(active));
          });

          skillCards.forEach((card) => {
            const visible = filter.dataset.skillFilter === "all"
              || card.dataset.category === filter.dataset.skillFilter;
            const pendingTimer = filterTimers.get(card);
            if (pendingTimer) window.clearTimeout(pendingTimer);

            if (visible) {
              const wasHidden = card.hidden;
              card.hidden = false;
              card.inert = false;
              if (wasHidden) {
                card.classList.add("is-filtering-out");
                card.offsetWidth;
              }
              requestAnimationFrame(() => card.classList.remove("is-filtering-out"));
            } else {
              card.inert = true;
              card.classList.add("is-filtering-out");
              if (reducedMotion) {
                card.hidden = true;
                return;
              }
              filterTimers.set(card, window.setTimeout(() => {
                if (card.classList.contains("is-filtering-out")) card.hidden = true;
              }, 200));
            }
          });
        });
      });
    } else {
      modalBody.querySelectorAll(".skill-track span[data-level]").forEach((bar, index) => {
        window.setTimeout(() => { bar.style.transform = `scaleX(${Number(bar.dataset.level) / 100})`; }, 90 + index * 35);
      });
      modalBody.querySelectorAll("[data-skill-card]").forEach((card) => {
        const toggle = card.querySelector(".skill-card-toggle");
        toggle.addEventListener("click", () => {
          const expanded = card.classList.toggle("is-expanded");
          toggle.setAttribute("aria-expanded", String(expanded));
          if (expanded) animateCount(card.querySelector("[data-count-target]"), card.querySelector("[data-count-target]").dataset.countTarget, "%");
        });
      });
      modalBody.querySelectorAll("[data-skill-filter]").forEach((filter) => {
        filter.setAttribute("aria-pressed", String(filter.classList.contains("is-active")));
        filter.addEventListener("click", () => {
          modalBody.querySelectorAll("[data-skill-filter]").forEach((item) => {
            item.classList.toggle("is-active", item === filter);
            item.setAttribute("aria-pressed", String(item === filter));
          });
          modalBody.querySelectorAll("[data-skill-card]").forEach((card) => {
            card.hidden = filter.dataset.skillFilter !== "all" && card.dataset.category !== filter.dataset.skillFilter;
          });
        });
      });
      modalBody.querySelectorAll(":scope > *, .timeline-item, .project-card, .skill-card, .info-tile, .certificate-card, .achievement-card").forEach((item, index) => {
        item.style.setProperty("--enter-delay", `${Math.min(index * 45, 360)}ms`);
        item.classList.add("modal-enter");
      });
    }
    if (key === "achievements" && !reducedMotion) burstConfetti();
    if (key === "resume") setupResumeViewer();
  }

  function cloneTemplate(id) {
    const template = document.getElementById(id);
    return template ? template.content.cloneNode(true) : null;
  }

  function setupProjectCoverImages(root) {
    const metadata = document.getElementById("internship-project-map")?.content.querySelectorAll("[data-project-title]") || [];
    const images = [...root.querySelectorAll(".project-visual img,.featured-cover-inner img")];
    if (!images.length) return;
    const startCover = new WeakMap();
    const observer = new IntersectionObserver((entries) => entries.forEach((entry) => {
      if (entry.isIntersecting) {
        observer.unobserve(entry.target);
        startCover.get(entry.target)?.();
      }
    }), { rootMargin: "120px" });

    images.forEach((image) => {
      if (image.dataset.coverSetup) return;
      const source = image.getAttribute("src") || image.dataset.coverSource;
      if (!source) return;
      image.dataset.coverSource = source;
      image.dataset.coverSetup = "true";
      image.loading = "lazy";
      image.decoding = "async";
      image.removeAttribute("src");
      image.removeAttribute("onerror");
      const container = image.closest(".project-visual,.featured-cover-inner");
      const title = image.alt.replace(/\s+(screenshot|preview)$/i, "");
      const project = [...metadata].find((item) => item.dataset.projectTitle === title);
      const emoji = project?.dataset.projectEmoji || "✦";
      let fallback = container?.querySelector(".cover-fallback");
      if (!fallback && container) {
        fallback = document.createElement("span");
        fallback.className = "cover-fallback";
        fallback.textContent = emoji;
        fallback.hidden = true;
        container.append(fallback);
      }
      let generating = null;
      let retryCount = 0;
      let retryTimer = 0;
      const isMshot = source.includes("s.wordpress.com/mshots/v1/");
      const showFallback = () => {
        window.clearTimeout(retryTimer);
        image.hidden = true;
        if (fallback) fallback.hidden = false;
        generating?.remove();
        container?.classList.remove("cover-is-loading");
      };
      const onLoad = () => {
        if (isMshot && image.naturalWidth < 900) {
          if (retryCount >= 6) { showFallback(); return; }
          if (!generating && container) {
            generating = document.createElement("span");
            generating.className = "cover-generating";
            generating.textContent = "Generating preview…";
            container.append(generating);
          }
          retryCount += 1;
          retryTimer = window.setTimeout(() => {
            const retryUrl = new URL(source, window.location.href);
            retryUrl.searchParams.set("_r", String(retryCount));
            image.src = retryUrl.toString();
          }, 4000);
          return;
        }
        image.classList.add("is-cover-ready");
        container?.classList.remove("cover-is-loading");
        fallback?.setAttribute("hidden", "");
        generating?.remove();
      };
      image.addEventListener("load", onLoad);
      image.addEventListener("error", showFallback);
      container?.classList.add("cover-is-loading");
      startCover.set(image, () => { image.src = source; });
      observer.observe(image);
    });
  }

  function prepareEnhancedPage() {
    document.querySelectorAll("img:not(.portrait)").forEach((image) => {
      image.loading = "lazy";
      image.decoding = "async";
    });
    document.querySelectorAll("template").forEach((template) => {
      template.content.querySelectorAll("img").forEach((image) => {
        image.loading = "lazy";
        image.decoding = "async";
      });
    });

    const heroActions = document.querySelector(".hero-actions");
    const resumeHero = cloneTemplate("resume-hero-control");
    if (heroActions && resumeHero) heroActions.append(resumeHero);

    const nav = document.querySelector(".main-nav");
    const resumeNav = cloneTemplate("resume-nav-control");
    const contactNav = nav?.querySelector('[data-open="contact"]');
    if (nav && resumeNav && contactNav) nav.insertBefore(resumeNav, contactNav);

    const profileGrid = document.querySelector(".profile-grid");
    const resumeBanner = cloneTemplate("resume-banner-control");
    if (profileGrid && resumeBanner) profileGrid.after(resumeBanner);

    const quickLinks = [...document.querySelectorAll(".footer-column")].find((column) => column.querySelector("h3")?.textContent.trim().toLowerCase() === "quick links");
    const resumeFooter = cloneTemplate("resume-footer-control");
    if (quickLinks && resumeFooter) quickLinks.append(resumeFooter);

    const liveProjects = document.querySelector(".footer-projects");
    const liveProjectLinks = cloneTemplate("project-footer-links");
    if (liveProjects && liveProjectLinks) {
      const heading = liveProjects.querySelector("h3");
      liveProjects.replaceChildren(heading, liveProjectLinks);
    }

    const shareControl = cloneTemplate("share-portfolio-control");
    const footerSocials = document.querySelector(".footer-socials");
    if (footerSocials && shareControl) footerSocials.append(shareControl);
    const profileTemplate = document.getElementById("tpl-profile-enhanced");
    const profileActions = profileTemplate?.content.querySelector(".quick-hero .modal-actions");
    const profileShare = cloneTemplate("share-portfolio-control");
    if (profileActions && profileShare) profileActions.append(profileShare);

    const track = document.querySelector(".featured-track");
    const projectTemplate = document.getElementById("tpl-projects-enhanced");
    if (!track || !projectTemplate) return;
    const projectCards = [...projectTemplate.content.querySelectorAll(".project-card")];
    if (!projectCards.length) return;
    track.replaceChildren(...projectCards.map((source) => {
      source.dataset.projectId = source.querySelector('.project-links [data-open]')?.dataset.open.replace("project-detail-", "") || "";
      const projectName = source.querySelector(".project-content h3")?.textContent.trim() || "";
      source.querySelectorAll(".project-links a").forEach((link) => {
        link.replaceChildren(document.createTextNode(projectName));
        const arrow = source.querySelector(".project-content h3 .external-arrow")?.cloneNode(true);
        if (arrow) link.append(arrow);
        link.setAttribute("aria-label", `Open ${projectName} live site (opens in a new tab)`);
      });
      const card = document.createElement("article");
      card.className = "featured-card";
      card.dataset.projectId = source.dataset.projectId;
      const sourceCover = source.querySelector(".project-live-cover");
      if (sourceCover) {
        const cover = sourceCover.cloneNode(true);
        cover.className = `featured-cover${cover.classList.contains("project-live-cover") ? " project-live-cover" : ""}`;
        const visual = cover.querySelector(".project-visual");
        if (visual) visual.classList.replace("project-visual", "featured-cover-inner");
        card.append(cover);
      }
      const meta = document.createElement("span");
      meta.className = "featured-meta";
      const date = document.createElement("small");
      date.textContent = source.querySelector(".year-pill")?.textContent.trim() || "";
      meta.append(date);
      const title = source.querySelector(".project-content h3 a, .project-content h3 button");
      if (title) {
        const titleLink = title.cloneNode(true);
        titleLink.classList.add("featured-title");
        meta.append(titleLink);
      }
      const tagline = document.createElement("span");
      tagline.textContent = source.querySelector(".project-content > p")?.textContent.trim() || "";
      meta.append(tagline);
      const details = document.createElement("button");
      details.className = "button button-outline featured-details";
      details.type = "button";
      details.dataset.open = `project-detail-${source.dataset.projectId}`;
      details.textContent = "Details";
      meta.append(details);
      card.append(meta);
      return card;
    }));
    setupProjectCoverImages(track);

    const projectMap = document.getElementById("internship-project-map")?.content.querySelectorAll("[data-project-title]") || [];
    document.querySelectorAll('template[id^="tpl-project-detail-enhanced-"]').forEach((template) => {
      template.content.querySelectorAll(".detail-browser > a").forEach((link) => {
        const title = template.dataset.title || "";
        link.replaceChildren(document.createTextNode(title));
        const arrow = template.content.querySelector(".detail-title h3 .external-arrow")?.cloneNode(true);
        if (arrow) link.append(arrow);
        link.setAttribute("aria-label", `Open ${title} live site (opens in a new tab)`);
      });
    });

    const experienceTemplate = document.getElementById("tpl-internships-enhanced");
    experienceTemplate?.content.querySelectorAll(".experience-content > p, .experience-content .feature-list li").forEach((description) => {
      const original = description.textContent;
      const fragment = document.createDocumentFragment();
      let remaining = original;
      let changed = false;
      projectMap.forEach((project) => {
        const title = project.dataset.projectTitle;
        if (!title || !remaining.includes(title)) return;
        const parts = remaining.split(title);
        parts.slice(0, -1).forEach((part) => {
          fragment.append(document.createTextNode(part));
          if (project.dataset.projectUrl) {
            const link = document.createElement("a");
            link.href = project.dataset.projectUrl;
            link.target = "_blank";
            link.rel = "noopener noreferrer";
            link.title = "Open live project";
            link.setAttribute("aria-label", `Open ${title} live site (opens in a new tab)`);
            link.className = "live-project-link";
            link.append(document.createTextNode(title));
            fragment.append(link);
          } else fragment.append(document.createTextNode(title));
          changed = true;
        });
        remaining = parts[parts.length - 1];
      });
      if (changed) {
        fragment.append(document.createTextNode(remaining));
        description.replaceChildren(fragment);
      }
    });
  }

  function loadPdfLibrary() {
    if (window.pdfjsLib) return Promise.resolve(window.pdfjsLib);
    if (!pdfLibraryPromise) {
      pdfLibraryPromise = new Promise((resolve, reject) => {
        const script = document.createElement("script");
        script.src = "https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js";
        script.onload = () => {
          if (!window.pdfjsLib) return reject(new Error("PDF.js did not initialize."));
          window.pdfjsLib.GlobalWorkerOptions.workerSrc = "https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js";
          resolve(window.pdfjsLib);
        };
        script.onerror = () => reject(new Error("PDF.js could not be loaded."));
        document.head.append(script);
      });
    }
    return pdfLibraryPromise;
  }

  function showResumeFallback(viewer, url, error) {
    viewer.replaceChildren();
    const fallback = document.createElement("div");
    fallback.className = "resume-fallback";
    const frame = document.createElement("iframe");
    frame.src = url;
    frame.title = "Resume PDF fallback viewer";
    frame.loading = "lazy";
    frame.className = "resume-fallback-frame";
    const card = document.createElement("div");
    card.className = "resume-fallback-card";
    card.hidden = true;
    card.innerHTML = "<strong>Having trouble viewing the resume?</strong><span>Open it in a new tab or download a copy.</span>";
    const actions = document.createElement("div");
    actions.className = "resume-fallback-actions";
    const open = document.createElement("a");
    open.className = "button button-outline";
    open.href = url;
    open.target = "_blank";
    open.rel = "noopener noreferrer";
    open.textContent = "Open resume";
    const download = document.createElement("a");
    download.className = "button button-primary";
    download.href = url;
    download.download = "Divyasri_Pilla_Resume.pdf";
    download.textContent = "Download";
    actions.append(open, download);
    card.append(actions);
    fallback.append(frame, card);
    viewer.append(fallback);
    const revealFallback = () => { frame.hidden = true; card.hidden = false; };
    frame.addEventListener("error", revealFallback, { once: true });
    const fallbackTimer = window.setTimeout(revealFallback, error ? 8000 : 12000);
    frame.addEventListener("load", () => window.clearTimeout(fallbackTimer), { once: true });
  }

  async function renderPdfPages(viewer, pdf) {
    const token = ++pdfRenderToken;
    const width = viewer.clientWidth;
    if (!width) return;
    const pages = [];
    const pixelRatio = window.devicePixelRatio || 1;
    for (let pageNumber = 1; pageNumber <= pdf.numPages; pageNumber += 1) {
      if (token !== pdfRenderToken || !viewer.isConnected) return;
      const page = await pdf.getPage(pageNumber);
      const baseViewport = page.getViewport({ scale: 1 });
      const viewport = page.getViewport({ scale: Math.min(1, (width - 24) / baseViewport.width) * pdfZoom });
      const wrapper = document.createElement("div");
      wrapper.className = "pdf-page";
      wrapper.style.width = `${viewport.width}px`;
      const canvas = document.createElement("canvas");
      canvas.width = Math.floor(viewport.width * pixelRatio);
      canvas.height = Math.floor(viewport.height * pixelRatio);
      canvas.style.width = `${viewport.width}px`;
      canvas.style.height = `${viewport.height}px`;
      wrapper.append(canvas);
      pages.push(wrapper);
      await page.render({
        canvasContext: canvas.getContext("2d"),
        viewport,
        transform: pixelRatio === 1 ? null : [pixelRatio, 0, 0, pixelRatio, 0, 0],
      }).promise;
    }
    if (token !== pdfRenderToken || !viewer.isConnected) return;
    viewer.replaceChildren(...pages);
  }

  async function setupResumeViewer() {
    const section = modalBody.querySelector("[data-resume-ready]");
    if (!section) return;
    const viewer = section.querySelector("[data-pdf-viewer]");
    const status = section.querySelector("[data-resume-status]");
    const zoomValue = section.querySelector("[data-resume-zoom-value]");
    const url = section.dataset.resumeUrl;
    pdfZoom = 1;
    zoomValue.value = "100%";
    try {
      const pdfjs = await loadPdfLibrary();
      if (!pdfDocumentPromise) pdfDocumentPromise = pdfjs.getDocument(url).promise;
      const pdf = await pdfDocumentPromise;
      if (!section.isConnected || activeSection !== sectionKeys.indexOf("resume")) return;
      status.remove();
      await renderPdfPages(viewer, pdf);
    } catch (error) {
      pdfDocumentPromise = null;
      showResumeFallback(viewer, url, error);
    }
  }

  prepareEnhancedPage();

  const palette = document.getElementById("command-palette");
  const paletteInput = palette?.querySelector("#palette-search");
  const paletteResults = palette?.querySelector("#palette-results");
  const paletteEmpty = palette?.querySelector("#palette-empty");
  const paletteSource = document.getElementById("command-palette-data");
  let paletteData = { sections: [], projects: [], links: [], actions: [] };
  try { paletteData = JSON.parse(paletteSource?.textContent || "{}"); } catch (error) { paletteData = { sections: [], projects: [], links: [], actions: [] }; }
  const paletteItems = [
    ...(paletteData.sections || []).map((item) => ({ ...item, group: "Sections", kind: "section" })),
    ...(paletteData.projects || []).map((item) => ({ ...item, group: "Projects", kind: "project" })),
    ...(paletteData.links || []).map((item) => ({ ...item, group: "Links", kind: "link" })),
    ...(paletteData.actions || []).map((item) => ({ ...item, group: "Actions", kind: "action" })),
  ];
  let visiblePaletteItems = [];
  let paletteActiveIndex = -1;
  let palettePreviousFocus = null;

  function routeForModal(key) {
    if (key.startsWith("project-detail-")) {
      const projectId = Number(key.slice("project-detail-".length));
      const project = (paletteData.projects || []).find((item) => item.id === projectId);
      return project?.slug ? `#/project/${project.slug}` : "";
    }
    const routeKeys = new Set(["education", "skills", "projects", "internships", "certifications", "achievements", "activities", "goal", "resume", "contact", "about", "profile"]);
    return routeKeys.has(key) ? `#/${key}` : "";
  }

  function modalKeyFromLocation() {
    const hash = window.location.hash;
    if (hash === "#contact") return "contact";
    if (!hash.startsWith("#/")) return "";
    const route = hash.slice(2);
    if (route.startsWith("project/")) {
      const slug = route.slice("project/".length);
      const project = (paletteData.projects || []).find((item) => item.slug === slug);
      return project ? `project-detail-${project.id}` : "";
    }
    return route;
  }

  function fuzzyPositions(label, query) {
    if (!query) return [];
    const normalized = label.toLocaleLowerCase();
    const positions = [];
    let offset = 0;
    for (const character of query.toLocaleLowerCase()) {
      const match = normalized.indexOf(character, offset);
      if (match < 0) return null;
      positions.push(match);
      offset = match + 1;
    }
    return positions;
  }

  function highlightedLabel(label, positions) {
    const matched = new Set(positions);
    return [...label].map((character, index) => {
      const span = document.createElement("span");
      if (matched.has(index)) span.className = "palette-match";
      span.textContent = character;
      return span;
    });
  }

  function renderPalette() {
    if (!paletteResults || !paletteInput) return;
    const query = paletteInput.value.trim();
    visiblePaletteItems = paletteItems.flatMap((item) => {
      const positions = fuzzyPositions(item.label, query);
      return positions === null ? [] : [{ ...item, positions }];
    });
    paletteResults.replaceChildren();
    paletteActiveIndex = visiblePaletteItems.length ? 0 : -1;
    const groups = [...new Set(visiblePaletteItems.map((item) => item.group))];
    groups.forEach((groupName) => {
      const group = document.createElement("div");
      group.className = "palette-group";
      group.setAttribute("role", "group");
      group.setAttribute("aria-label", groupName);
      const heading = document.createElement("h3");
      heading.className = "palette-group-title";
      heading.textContent = groupName;
      group.append(heading);
      visiblePaletteItems.forEach((item, index) => {
        if (item.group !== groupName) return;
        const option = document.createElement("button");
        option.type = "button";
        option.id = `palette-option-${index}`;
        option.className = "palette-option";
        option.tabIndex = -1;
        option.dataset.paletteIndex = String(index);
        option.setAttribute("role", "option");
        option.setAttribute("aria-selected", String(index === paletteActiveIndex));
        option.append(...highlightedLabel(item.label, item.positions));
        if (item.kind === "project" && item.url) {
          const hint = document.createElement("span");
          hint.className = "palette-option-hint";
          hint.textContent = "↗";
          option.append(hint);
        }
        group.append(option);
      });
      paletteResults.append(group);
    });
    paletteEmpty.hidden = visiblePaletteItems.length > 0;
    paletteInput.setAttribute("aria-activedescendant", paletteActiveIndex < 0 ? "" : `palette-option-${paletteActiveIndex}`);
  }

  function openPalette() {
    if (!palette || !paletteInput) return;
    palettePreviousFocus = document.activeElement;
    palette.hidden = false;
    palette.classList.add("is-open");
    palette.setAttribute("aria-hidden", "false");
    paletteInput.setAttribute("aria-expanded", "true");
    document.body.classList.add("palette-open");
    paletteInput.value = "";
    renderPalette();
    paletteInput.focus();
  }

  function closePalette() {
    if (!palette || palette.hidden) return;
    palette.classList.remove("is-open");
    palette.setAttribute("aria-hidden", "true");
    paletteInput.setAttribute("aria-expanded", "false");
    document.body.classList.remove("palette-open");
    palette.hidden = true;
    if (palettePreviousFocus instanceof HTMLElement) palettePreviousFocus.focus();
  }

  function replaceModalContent(template, key, direction) {
    const content = template.content.cloneNode(true);
    if (!direction || reducedMotion) {
      modalBody.replaceChildren(content);
      modalBody.scrollTop = 0;
      setupModalContent(key);
      return;
    }

    const outgoing = document.createElement("div");
    outgoing.className = `modal-transition-layer is-outgoing exit-${direction}`;
    outgoing.setAttribute("aria-hidden", "true");
    outgoing.inert = true;
    while (modalBody.firstChild) outgoing.append(modalBody.firstChild);
    const incoming = document.createElement("div");
    incoming.className = `modal-transition-layer is-incoming enter-${direction}`;
    incoming.append(content);
    modalBody.replaceChildren(outgoing, incoming);
    modalBody.scrollTop = 0;
    const transitionToken = ++modalTransitionToken;
    window.setTimeout(() => {
      if (transitionToken !== modalTransitionToken || !incoming.isConnected) return;
      modalBody.replaceChildren(...incoming.childNodes);
      setupModalContent(key);
    }, 250);
  }

  function selectPaletteItem(item, shiftKey = false) {
    closePalette();
    if (item.kind === "section") openModal(item.key);
    else if (item.kind === "project") {
      if (shiftKey && item.url) window.open(item.url, "_blank", "noopener,noreferrer");
      else openModal(`project-detail-${item.id}`);
    } else if (item.kind === "link") {
      if (item.url.startsWith("mailto:")) window.location.href = item.url;
      else window.open(item.url, "_blank", "noopener,noreferrer");
    } else if (item.action === "theme") document.querySelector("[data-theme-toggle]")?.click();
    else if (item.action === "share") document.querySelector("[data-share='portfolio']")?.click();
    else if (item.action === "copy-email") copyLink(item.value, "Email copied");
    else if (item.action === "download-resume") {
      const download = document.createElement("a");
      download.href = item.value;
      download.download = "Divyasri_Pilla_Resume.pdf";
      download.click();
    }
  }

  function updateThemeControl() {
    const isDark = document.documentElement.dataset.theme === "dark";
    const button = document.querySelector("[data-theme-toggle]");
    if (button) {
      button.setAttribute("aria-pressed", String(isDark));
      button.setAttribute("aria-label", `Switch to ${isDark ? "light" : "dark"} mode`);
      button.title = `Switch to ${isDark ? "light" : "dark"} mode`;
    }
    document.querySelector('meta[name="theme-color"]')?.setAttribute("content", isDark ? "#0a1217" : "#0a88a6");
  }

  updateThemeControl();

  function burstConfetti() {
    const themeStyles = getComputedStyle(document.documentElement);
    const palette = ["--sky", "--tan", "--teal", "--sky-soft"].map((token) => themeStyles.getPropertyValue(token).trim()).filter(Boolean);
    for (let index = 0; index < 16; index += 1) {
      const bit = document.createElement("i");
      bit.className = "confetti-bit";
      bit.style.setProperty("--confetti-x", `${Math.random() * 100}%`);
      bit.style.setProperty("--confetti-delay", `${Math.random() * 240}ms`);
      bit.style.setProperty("--confetti-color", palette[index % palette.length]);
      modalBody.append(bit);
      window.setTimeout(() => bit.remove(), 1300);
    }
  }

  function openModal(key, options = {}) {
    const detailTemplate = key.startsWith("project-detail-")
      ? document.getElementById(`tpl-project-detail-enhanced-${key.slice("project-detail-".length)}`)
      : null;
    const template = detailTemplate || document.getElementById(`tpl-${key}-enhanced`) || document.getElementById(`tpl-${key}`);
    if (!template) return;
    const wasOpen = modal.classList.contains("is-open");
    if (!wasOpen) {
      previousFocus = document.activeElement;
      originalDocumentTitle = document.title;
    }
    activeSection = sectionKeys.indexOf(key);
    modal.classList.toggle("is-skills", key === "skills");
    modalTitle.textContent = template.dataset.title || "Portfolio";
    modalKicker.textContent = template.dataset.kicker || "A closer look";
    modalSubtitle.textContent = template.dataset.subtitle || "";
    modalSubtitle.hidden = !template.dataset.subtitle;
    document.title = `${modalTitle.textContent} · ${paletteData.profile_name || originalDocumentTitle.split(" | ")[0]}`;
    replaceModalContent(template, key, wasOpen ? options.direction : null);
    modalFooter.hidden = activeSection < 0;
    if (activeSection >= 0) {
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
    const route = routeForModal(key);
    if (options.pushHistory !== false && route && route !== window.location.hash) {
      if (wasOpen) window.history.replaceState({ portfolioModal: key }, "", route);
      else {
        window.history.pushState({ portfolioModal: key }, "", route);
        modalRouteWasPushed = true;
      }
    } else if (options.pushHistory === false) modalRouteWasPushed = false;
    closeButton.focus();
  }

  function closeModal(options = {}) {
    if (!modal.classList.contains("is-open")) return;
    modal.classList.remove("is-open");
    modal.setAttribute("aria-hidden", "true");
    document.body.classList.remove("modal-open");
    activeSection = -1;
    document.title = originalDocumentTitle;
    if (previousFocus && typeof previousFocus.focus === "function") previousFocus.focus();
    if (options.pushHistory === false) modalRouteWasPushed = false;
    else if (modalRouteWasPushed) {
      modalRouteWasPushed = false;
      window.history.back();
    } else if (window.location.hash.startsWith("#/") || window.location.hash === "#contact") {
      window.history.replaceState({}, "", `${window.location.pathname}${window.location.search}`);
    }
  }

  const mobileActionBar = document.getElementById("mobile-action-bar");
  let footerInView = false;
  function updateMobileActionBar() {
    if (!mobileActionBar) return;
    const mobile = window.matchMedia("(max-width: 650px)").matches;
    document.body.classList.toggle("has-mobile-actions", mobile);
    const visible = mobile
      && window.scrollY > 280
      && !footerInView
      && !document.querySelector("#opening-screen")
      && !modal.classList.contains("is-open")
      && palette?.hidden;
    mobileActionBar.classList.toggle("is-visible", Boolean(visible));
  }

  if (mobileActionBar) {
    window.addEventListener("scroll", updateMobileActionBar, { passive: true });
    window.addEventListener("resize", updateMobileActionBar, { passive: true });
    const footer = document.querySelector(".site-footer");
    if (footer) new IntersectionObserver(([entry]) => { footerInView = entry.isIntersecting; updateMobileActionBar(); }).observe(footer);
    updateMobileActionBar();
  }

  const mobileSheetHeader = modal.querySelector(".modal-header");
  let sheetPointerStart = null;
  mobileSheetHeader.addEventListener("pointerdown", (event) => {
    if (window.innerWidth > 650 || event.pointerType !== "touch" || event.target.closest("button,a")) return;
    sheetPointerStart = event.clientY;
    modal.querySelector(".modal-panel").classList.add("is-sheet-dragging");
  });
  mobileSheetHeader.addEventListener("pointermove", (event) => {
    if (sheetPointerStart === null) return;
    const offset = event.clientY - sheetPointerStart;
    if (offset > 0) modal.querySelector(".modal-panel").style.translate = `0 ${offset}px`;
  });
  const finishSheetDrag = (event) => {
    if (sheetPointerStart === null) return;
    const offset = event.clientY - sheetPointerStart;
    const panel = modal.querySelector(".modal-panel");
    panel.classList.remove("is-sheet-dragging");
    sheetPointerStart = null;
    if (offset > 80) closeModal();
    panel.style.translate = "";
  };
  mobileSheetHeader.addEventListener("pointerup", finishSheetDrag);
  mobileSheetHeader.addEventListener("pointercancel", finishSheetDrag);

  window.addEventListener("popstate", () => {
    const key = modalKeyFromLocation();
    if (key) openModal(key, { pushHistory: false });
    else if (modal.classList.contains("is-open")) closeModal({ pushHistory: false });
  });

  document.addEventListener("click", (event) => {
    const target = event.target instanceof Element ? event.target : null;
    if (!target) return;
    if (target.closest("[data-palette-open]")) {
      openPalette();
      return;
    }
    if (target.closest("[data-palette-close]") || target === palette) {
      closePalette();
      return;
    }
    const paletteOption = target.closest("[data-palette-index]");
    if (paletteOption) {
      selectPaletteItem(visiblePaletteItems[Number(paletteOption.dataset.paletteIndex)]);
      return;
    }
    if (target.closest("[data-theme-toggle]")) {
      const nextTheme = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
      document.documentElement.dataset.theme = nextTheme;
      try { localStorage.setItem("theme", nextTheme); } catch {}
      updateThemeControl();
      return;
    }
    if (target.closest('[data-share="portfolio"]')) {
      const shareUrl = new URL(window.location.href);
      shareUrl.hash = "";
      const shareData = { title: document.title, text: "", url: shareUrl.toString() };
      if (navigator.share) {
        navigator.share(shareData).catch((error) => {
          if (error.name !== "AbortError") showToast("Could not share the link.");
        });
      } else {
        copyLink(shareData.url);
      }
      return;
    }
    const zoomControl = target.closest("[data-resume-zoom]");
    if (zoomControl) {
      pdfZoom = Math.min(2.5, Math.max(.5, pdfZoom + (zoomControl.dataset.resumeZoom === "in" ? .1 : -.1)));
      const section = zoomControl.closest("[data-resume-ready]");
      section.querySelector("[data-resume-zoom-value]").value = `${Math.round(pdfZoom * 100)}%`;
      loadPdfLibrary().then((pdfjs) => {
        if (!pdfDocumentPromise) pdfDocumentPromise = pdfjs.getDocument(section.dataset.resumeUrl).promise;
        return pdfDocumentPromise;
      }).then((pdf) => renderPdfPages(section.querySelector("[data-pdf-viewer]"), pdf)).catch((error) => {
        showResumeFallback(section.querySelector("[data-pdf-viewer]"), section.dataset.resumeUrl, error);
      });
      return;
    }
    if (target.closest("[data-resume-fullscreen]")) {
      const button = target.closest("[data-resume-fullscreen]");
      const section = button.closest("[data-resume-ready]");
      if (document.fullscreenElement === section) document.exitFullscreen?.();
      else section.requestFullscreen?.();
      return;
    }
    if (target.closest(".featured-track.is-dragging")) {
      pendingCarouselOpener = null;
      event.preventDefault();
      return;
    }
    const opener = target.closest("[data-open]") || (target.closest(".featured-track") ? pendingCarouselOpener : null);
    if (opener) {
      pendingCarouselOpener = null;
      event.preventDefault();
      let direction = "";
      const step = opener.dataset.step;
      if (step === "previous") direction = "previous";
      else if (step === "next") direction = "next";
      else if (activeSection >= 0) {
        const targetSection = sectionKeys.indexOf(opener.dataset.open);
        if (targetSection >= 0 && targetSection !== activeSection) {
          direction = targetSection > activeSection ? "next" : "previous";
          if (activeSection === sectionKeys.length - 1 && targetSection === 0) direction = "next";
          if (activeSection === 0 && targetSection === sectionKeys.length - 1) direction = "previous";
        }
      }
      openModal(opener.dataset.open, { direction });
      return;
    }
    if (target.closest("[data-close]") || target === modal) {
      closeModal();
      return;
    }
    const backTop = target.closest("[data-back-top]");
    if (backTop) window.scrollTo({ top: 0, behavior: reducedMotion ? "auto" : "smooth" });
    if (target.closest("[data-print]")) window.print();
  });

  document.addEventListener("pointerdown", (event) => {
    const button = event.target instanceof Element ? event.target.closest(".button-primary") : null;
    if (!button || reducedMotion) return;
    const bounds = button.getBoundingClientRect();
    const diameter = Math.max(bounds.width, bounds.height) * 1.4;
    const ripple = document.createElement("span");
    ripple.className = "button-ripple";
    ripple.style.width = `${diameter}px`;
    ripple.style.height = `${diameter}px`;
    ripple.style.left = `${event.clientX - bounds.left - diameter / 2}px`;
    ripple.style.top = `${event.clientY - bounds.top - diameter / 2}px`;
    button.append(ripple);
    window.setTimeout(() => ripple.remove(), 650);
  });

  async function copyLink(url, successMessage = "Link copied") {
    try {
      if (navigator.clipboard?.writeText) await navigator.clipboard.writeText(url);
      else {
        const input = document.createElement("textarea");
        input.value = url;
        input.setAttribute("readonly", "");
        input.style.position = "fixed";
        input.style.opacity = "0";
        document.body.append(input);
        input.select();
        const copied = document.execCommand("copy");
        input.remove();
        if (!copied) throw new Error("Clipboard copy is unavailable.");
      }
      showToast(successMessage);
    } catch (error) {
      showToast("Could not copy the link.");
    }
  }

  function showToast(message) {
    const stack = document.getElementById("toast-stack");
    if (!stack) return;
    const toast = document.createElement("div");
    toast.className = "toast";
    toast.setAttribute("role", "status");
    toast.textContent = message;
    stack.append(toast);
    window.setTimeout(() => {
      toast.classList.add("toast-hiding");
      window.setTimeout(() => toast.remove(), 320);
    }, 2400);
  }

  document.addEventListener("keydown", (event) => {
    if (palette && !palette.hidden) {
      if (event.key === "Escape") {
        event.preventDefault();
        closePalette();
        return;
      }
      if (event.key === "ArrowDown" || event.key === "ArrowUp" || event.key === "Home" || event.key === "End") {
        event.preventDefault();
        if (!visiblePaletteItems.length) return;
        if (event.key === "Home") paletteActiveIndex = 0;
        else if (event.key === "End") paletteActiveIndex = visiblePaletteItems.length - 1;
        else paletteActiveIndex = (paletteActiveIndex + (event.key === "ArrowDown" ? 1 : -1) + visiblePaletteItems.length) % visiblePaletteItems.length;
        paletteResults.querySelectorAll("[role=option]").forEach((option) => {
          const selected = Number(option.dataset.paletteIndex) === paletteActiveIndex;
          option.setAttribute("aria-selected", String(selected));
        });
        paletteInput.setAttribute("aria-activedescendant", `palette-option-${paletteActiveIndex}`);
        return;
      }
      if (event.key === "Enter") {
        event.preventDefault();
        if (paletteActiveIndex >= 0) selectPaletteItem(visiblePaletteItems[paletteActiveIndex], event.shiftKey);
        return;
      }
      if (event.key === "Tab") {
        const focusable = [paletteInput, palette.querySelector("[data-palette-close]")];
        if (event.shiftKey && document.activeElement === focusable[0]) { event.preventDefault(); focusable[1].focus(); }
        else if (!event.shiftKey && document.activeElement === focusable[1]) { event.preventDefault(); focusable[0].focus(); }
      }
      return;
    }
    const typing = event.target instanceof Element && event.target.closest("input, textarea, select, [contenteditable='true']");
    if (!typing && ((event.key.toLowerCase() === "k" && (event.ctrlKey || event.metaKey)) || event.key === "/")) {
      event.preventDefault();
      openPalette();
      return;
    }
    if (!modal.classList.contains("is-open")) return;
    if (event.key === "Escape") closeModal();
    if (!typing && activeSection >= 0 && (event.key === "ArrowLeft" || event.key === "ArrowRight")) {
      event.preventDefault();
      const direction = event.key === "ArrowRight" ? 1 : -1;
      openModal(sectionKeys[(activeSection + direction + sectionKeys.length) % sectionKeys.length], { direction: direction > 0 ? "next" : "previous" });
    }
    if (event.key === "Tab") {
      const focusable = [...modal.querySelectorAll('a[href], button:not([disabled]), input:not([disabled]), textarea:not([disabled]), select:not([disabled])')];
      const first = focusable[0];
      const last = focusable[focusable.length - 1];
      if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
      else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
    }
  });

  paletteInput?.addEventListener("input", renderPalette);

  window.addEventListener("resize", () => {
    window.clearTimeout(resizeTimer);
    resizeTimer = window.setTimeout(() => {
      if (activeSection !== sectionKeys.indexOf("resume")) return;
      const section = modalBody.querySelector("[data-resume-ready]");
      if (!section) return;
      loadPdfLibrary().then((pdfjs) => {
        if (!pdfDocumentPromise) pdfDocumentPromise = pdfjs.getDocument(section.dataset.resumeUrl).promise;
        return pdfDocumentPromise;
      }).then((pdf) => renderPdfPages(section.querySelector("[data-pdf-viewer]"), pdf)).catch((error) => {
        showResumeFallback(section.querySelector("[data-pdf-viewer]"), section.dataset.resumeUrl, error);
      });
    }, 160);
  }, { passive: true });

  document.addEventListener("fullscreenchange", () => {
    const button = modalBody.querySelector("[data-resume-fullscreen]");
    if (!button) return;
    const isFullscreen = document.fullscreenElement === modalBody.querySelector("[data-resume-ready]");
    button.setAttribute("aria-pressed", String(isFullscreen));
    button.textContent = isFullscreen ? "Exit fullscreen" : "Fullscreen";
  });

  document.addEventListener("submit", async (event) => {
    const form = event.target.closest(".contact-form");
    if (!form) return;
    event.preventDefault();
    if (!form.reportValidity()) return;
    const button = form.querySelector(".form-submit");
    const feedback = form.querySelector(".form-feedback");
    button.disabled = true;
    button.classList.add("is-loading");
    feedback.textContent = "Sending your message…";
    feedback.classList.remove("is-error");
    try {
      const response = await fetch(form.action, { method: "POST", body: new FormData(form), headers: { "X-Requested-With": "XMLHttpRequest" } });
      const result = await response.json();
      if (!response.ok || !result.ok) throw new Error(result.message || "Please try again in a moment.");
      form.classList.add("form-success");
      form.reset();
      feedback.textContent = result.message;
    } catch (error) {
      feedback.textContent = error.message || "Your message could not be sent. Please try again.";
      feedback.classList.add("is-error");
    } finally {
      button.disabled = false;
      button.classList.remove("is-loading");
    }
  });

  function setupNavigation() {
    const navigation = document.getElementById("main-navigation");
    const toggle = document.querySelector("[data-nav-toggle]");
    const header = document.querySelector(".site-header");
    if (!navigation || !toggle) return;

    const setOpen = (open) => {
      navigation.classList.toggle("is-open", open);
      toggle.classList.toggle("is-open", open);
      toggle.setAttribute("aria-expanded", String(open));
      toggle.setAttribute("aria-label", open ? "Close navigation" : "Open navigation");
    };

    toggle.addEventListener("click", () => setOpen(toggle.getAttribute("aria-expanded") !== "true"));
    navigation.addEventListener("click", (event) => {
      const target = event.target instanceof Element ? event.target : null;
      if (target?.closest("a[href], [data-open], [data-palette-open], [data-theme-toggle]")) setOpen(false);
    });
    document.addEventListener("click", (event) => {
      const target = event.target instanceof Element ? event.target : null;
      if (navigation.classList.contains("is-open") && target && !navigation.contains(target) && !toggle.contains(target)) {
        setOpen(false);
      }
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && navigation.classList.contains("is-open")) setOpen(false);
    });

    const links = [...navigation.querySelectorAll("[data-nav-link]")];
    const updateActiveLink = () => {
      const internshipSection = document.getElementById("internships");
      const activeKey = internshipSection
        && internshipSection.getBoundingClientRect().top <= (header?.offsetHeight || 0) + 48
        ? "internships"
        : "home";
      links.forEach((link) => {
        const active = link.dataset.navLink === activeKey;
        link.classList.toggle("is-active", active);
        if (active) link.setAttribute("aria-current", "page");
        else link.removeAttribute("aria-current");
      });
    };

    window.addEventListener("scroll", updateActiveLink, { passive: true });
    window.addEventListener("scrollend", updateActiveLink, { passive: true });
    window.addEventListener("hashchange", updateActiveLink);
    window.addEventListener("resize", updateActiveLink, { passive: true });
    updateActiveLink();
  }

  function startSiteAnimations() {
    setupNavigation();
    const toolTabs = Array.from(document.querySelectorAll(".tools-tabs [role='tab']"));
    const toolTiles = Array.from(document.querySelectorAll(".tools-section [data-tool-tile]"));
    const toolsPanel = document.getElementById("tools-grid");
    if (toolTabs.length && toolTiles.length && toolsPanel) {
      let activeToolFilter = "all";
      let hideFilteredTilesTimer = 0;
      let clearFilterAnimationTimer = 0;
      const activateToolTab = (tab) => {
        const nextFilter = tab.dataset.toolFilter;
        if (!nextFilter || nextFilter === activeToolFilter) return;
        window.clearTimeout(hideFilteredTilesTimer);
        window.clearTimeout(clearFilterAnimationTimer);
        toolTiles.forEach((tile) => {
          tile.classList.remove("is-filtering-in", "is-filtering-out");
          tile.hidden = activeToolFilter !== "all" && tile.dataset.category !== activeToolFilter;
        });
        const outgoingTiles = toolTiles.filter((tile) => !tile.hidden && nextFilter !== "all" && tile.dataset.category !== nextFilter);
        const incomingTiles = toolTiles.filter((tile) => nextFilter === "all" || tile.dataset.category === nextFilter);
        toolTabs.forEach((candidate) => {
          const selected = candidate === tab;
          candidate.classList.toggle("is-active", selected);
          candidate.setAttribute("aria-selected", String(selected));
          candidate.tabIndex = selected ? 0 : -1;
        });
        toolsPanel.setAttribute("aria-labelledby", tab.id);
        activeToolFilter = nextFilter;
        if (reducedMotion) {
          toolTiles.forEach((tile) => { tile.hidden = !incomingTiles.includes(tile); });
          return;
        }
        outgoingTiles.forEach((tile) => tile.classList.add("is-filtering-out"));
        incomingTiles.forEach((tile, index) => {
          tile.hidden = false;
          tile.style.setProperty("--tool-filter-delay", `${Math.min(index, 11) * 25}ms`);
          tile.classList.add("is-filtering-in");
        });
        hideFilteredTilesTimer = window.setTimeout(() => {
          outgoingTiles.forEach((tile) => { tile.hidden = true; tile.classList.remove("is-filtering-out"); });
        }, 200);
        clearFilterAnimationTimer = window.setTimeout(() => {
          incomingTiles.forEach((tile) => tile.classList.remove("is-filtering-in"));
        }, 500);
      };
      toolTabs.forEach((tab, index) => {
        tab.addEventListener("click", () => activateToolTab(tab));
        tab.addEventListener("keydown", (event) => {
          let nextIndex = index;
          if (event.key === "ArrowRight") nextIndex = (index + 1) % toolTabs.length;
          else if (event.key === "ArrowLeft") nextIndex = (index - 1 + toolTabs.length) % toolTabs.length;
          else if (event.key === "Home") nextIndex = 0;
          else if (event.key === "End") nextIndex = toolTabs.length - 1;
          else return;
          event.preventDefault();
          const nextTab = toolTabs[nextIndex];
          activateToolTab(nextTab);
          nextTab.focus();
        });
      });
    }
    document.querySelectorAll(".hero-copy > *, .hero-visual").forEach((element) => {
      element.classList.add("hero-reveal");
    });
    const rolesElement = document.getElementById("typed-role");
    if (rolesElement) {
      const roles = rolesElement.dataset.roles.split("|").filter(Boolean);
      if (reducedMotion || !roles.length) rolesElement.textContent = roles[0] || "Full Stack Developer";
      else {
        let roleIndex = 0;
        let characterIndex = 0;
        let deleting = false;
        const type = () => {
          const role = roles[roleIndex];
          characterIndex += deleting ? -1 : 1;
          rolesElement.textContent = role.slice(0, characterIndex);
          let delay = deleting ? 36 : 72;
          if (!deleting && characterIndex === role.length) { deleting = true; delay = 1500; }
          else if (deleting && characterIndex === 0) { deleting = false; roleIndex = (roleIndex + 1) % roles.length; delay = 250; }
          window.setTimeout(type, delay);
        };
        window.setTimeout(type, 400);
      }
    }

    const progress = document.querySelector(".page-progress span");
    function updateProgress() {
      const range = document.documentElement.scrollHeight - window.innerHeight;
      progress.style.transform = `scaleX(${range > 0 ? window.scrollY / range : 0})`;
    }
    window.addEventListener("scroll", updateProgress, { passive: true });
    updateProgress();
    const revealObserver = new IntersectionObserver((entries) => entries.forEach((entry) => {
      if (entry.isIntersecting) { entry.target.classList.add("is-visible"); revealObserver.unobserve(entry.target); }
    }), { threshold: .13 });
    document.querySelectorAll(".featured-section,.tools-section,.internships-section,.explore-section,.profile-card,.internship-card").forEach((element, index) => {
      element.classList.add("page-reveal");
      element.style.transitionDelay = `${Math.min(index % 9, 8) * 45}ms`;
      revealObserver.observe(element);
    });
    document.querySelectorAll(".tools-section [data-tool-tile]").forEach((tile, index) => {
      tile.style.setProperty("--tool-reveal-delay", `${Math.min(index, 11) * 30}ms`);
      tile.classList.add("tool-reveal-pending");
      revealObserver.observe(tile);
    });
    const countObserver = new IntersectionObserver((entries) => entries.forEach((entry) => {
      if (entry.isIntersecting) { animateCount(entry.target, entry.target.dataset.count); countObserver.unobserve(entry.target); }
    }), { threshold: .65 });
    document.querySelectorAll("[data-count]").forEach((element) => countObserver.observe(element));
  }

  if (window.matchMedia("(hover:hover) and (pointer:fine)").matches) {
    document.querySelectorAll("[data-tilt]").forEach((card) => {
      card.addEventListener("pointermove", (event) => {
        const bounds = card.getBoundingClientRect();
        const x = (event.clientX - bounds.left) / bounds.width - .5;
        const y = (event.clientY - bounds.top) / bounds.height - .5;
        card.style.transform = `perspective(850px) rotateX(${-y * 4}deg) rotateY(${x * 4}deg) translateY(-2px)`;
      });
      card.addEventListener("pointerleave", () => { card.style.transform = ""; });
    });
    document.querySelectorAll(".magnetic").forEach((button) => {
      button.addEventListener("pointermove", (event) => {
        const bounds = button.getBoundingClientRect();
        button.style.translate = `${(event.clientX - bounds.left - bounds.width / 2) * .08}px ${(event.clientY - bounds.top - bounds.height / 2) * .12}px`;
      });
      button.addEventListener("pointerleave", () => { button.style.translate = ""; });
    });
  }

  document.querySelectorAll(".featured-track").forEach((track) => {
    let startX = 0;
    let scrollStart = 0;
    track.addEventListener("pointerdown", (event) => {
      if (event.pointerType === "mouse" && event.button !== 0) return;
      startX = event.clientX;
      scrollStart = track.scrollLeft;
      pendingCarouselOpener = event.target instanceof Element ? event.target.closest("[data-open]") : null;
    });
    track.addEventListener("pointermove", (event) => {
      if (!event.buttons && event.pointerType === "mouse") return;
      const delta = event.clientX - startX;
      if (Math.abs(delta) > 4) track.classList.add("is-dragging");
      track.scrollLeft = scrollStart - delta;
    });
    track.addEventListener("pointerup", (event) => {
      window.setTimeout(() => track.classList.remove("is-dragging"), 0);
    });
    track.addEventListener("keydown", (event) => {
      if (event.target !== track || (event.key !== "ArrowLeft" && event.key !== "ArrowRight")) return;
      event.preventDefault();
      track.scrollBy({ left: (event.key === "ArrowRight" ? 1 : -1) * Math.round(track.clientWidth * .75), behavior: reducedMotion ? "auto" : "smooth" });
    });
  });

  const openingScreen = document.getElementById("opening-screen");
  const openingName = openingScreen?.querySelector(".opening-name");
  function animateNamePart(element, family = false) {
    if (!element || reducedMotion) return;
    const characters = [...element.textContent];
    element.replaceChildren(...characters.map((character, index) => {
      if (character === " ") return document.createTextNode(" ");
      const letter = document.createElement("span");
      letter.className = `opening-letter${family ? " is-family" : ""}`;
      letter.textContent = character;
      letter.style.animationDelay = `${index * 45}ms`;
      return letter;
    }));
  }
  animateNamePart(openingName?.querySelector(".opening-given"));
  animateNamePart(openingName?.querySelector(".opening-family"), true);
  let openingMinimumElapsed = false;
  let openingPageLoaded = document.readyState === "complete";
  let openingDismissed = false;
  const openingStartedAt = performance.now();
  const dismissOpeningScreen = () => {
    if (!openingScreen || openingDismissed || !openingMinimumElapsed || !openingPageLoaded) return;
    openingDismissed = true;
    openingScreen.classList.add("is-hiding");
    window.setTimeout(() => {
      openingScreen.setAttribute("aria-hidden", "true");
      openingScreen.remove();
      document.body.classList.remove("opening-screen-active");
      startSiteAnimations();
      const initialModal = modalKeyFromLocation();
      if (initialModal) openModal(initialModal, { pushHistory: false });
    }, reducedMotion ? 0 : 550);
  };
  window.setTimeout(() => {
    openingMinimumElapsed = true;
    dismissOpeningScreen();
  }, Math.max(0, 2000 - (performance.now() - openingStartedAt)));
  if (!openingPageLoaded) {
    window.addEventListener("load", () => {
      openingPageLoaded = true;
      dismissOpeningScreen();
    }, { once: true });
  } else dismissOpeningScreen();
})();