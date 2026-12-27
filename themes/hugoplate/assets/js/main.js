// main script

document.addEventListener("DOMContentLoaded", function () {
  const mobileViewport = window.matchMedia("(max-width: 767px)");
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

  const workshopVideo = document.querySelector("[data-workshop-video]");
  if (workshopVideo) {
    const poster = workshopVideo.querySelector("[data-video-poster]");
    const template = workshopVideo.querySelector("template");
    const fallback = workshopVideo.querySelector("[data-video-fallback]");

    poster.addEventListener("click", (event) => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();

      const player = template.content.firstElementChild.cloneNode(true);
      poster.replaceWith(player);
      fallback.hidden = false;
      player.focus();
    });
  }

  const startTyping = (title) => {
    if (mobileViewport.matches || reducedMotion.matches) return;
    const text = title.textContent.trim();
    if (!text) return;

    title.setAttribute("aria-label", text);
    title.classList.add("typing-active");
    title.textContent = "";

    let characterIndex = 0;
    const typeNextCharacter = () => {
      title.textContent += text[characterIndex];
      characterIndex += 1;

      if (characterIndex < text.length) {
        window.setTimeout(typeNextCharacter, 35);
      } else {
        window.setTimeout(() => {
          title.classList.remove("typing-active");
        }, 750);
      }
    };

    typeNextCharacter();
  };

  const startCounter = (counter) => {
    if (reducedMotion.matches) return;
    const match = counter.textContent.match(/^(\s*)([\d,]+)([\s\S]*)$/);
    if (!match) return;

    const target = Number(match[2].replace(/,/g, ""));
    if (!Number.isFinite(target) || target < 1) return;

    const prefix = match[1];
    const suffix = match[3];
    const start = 1;
    const duration = 1000;
    const startTime = performance.now();

    const updateCounter = (currentTime) => {
      const progress = Math.min((currentTime - startTime) / duration, 1);
      const current = Math.floor(start + (target - start) * progress);
      counter.textContent = `${prefix}${current.toLocaleString()}${suffix}`;

      if (progress < 1) requestAnimationFrame(updateCounter);
    };

    counter.textContent = `${prefix}${start}${suffix}`;
    requestAnimationFrame(updateCounter);
  };

  const animatedItems = document.querySelectorAll(
    "[data-typing-effect], [data-stat-counter]"
  );
  if (animatedItems.length) {
    const startAnimation = (item) => {
      if (item.dataset.animationStarted) return;
      item.dataset.animationStarted = "true";

      if (item.matches("[data-typing-effect]")) {
        startTyping(item);
      } else {
        startCounter(item);
      }
    };

    if ("IntersectionObserver" in window) {
      const animationObserver = new IntersectionObserver(
        (entries, observer) => {
          entries.forEach((entry) => {
            if (entry.isIntersecting) {
              startAnimation(entry.target);
              observer.unobserve(entry.target);
            }
          });
        },
        { threshold: 0.1 }
      );
      animatedItems.forEach((item) => animationObserver.observe(item));
    } else {
      animatedItems.forEach(startAnimation);
    }
  }

  document.querySelectorAll("[data-scroll-bottom]").forEach((button) => {
    button.addEventListener("click", (event) => {
      event.preventDefault();
      const behavior = reducedMotion.matches ? "instant" : "smooth";
      const target = document.querySelector("#bottom");
      if (target) {
        target.scrollIntoView({ behavior, block: "start" });
      } else {
        window.scrollTo({
          top: document.documentElement.scrollHeight,
          behavior,
        });
      }
    });
  });

  const revealSelector = ".home-image, .home-text, [data-slide-left], [data-slide-right]";
  const homeRevealItems = document.querySelectorAll(revealSelector);

  if (homeRevealItems.length && "IntersectionObserver" in window) {
    // Content on the first screen stays visible: hiding it would delay the largest paint.
    const firstScreenItems = Array.from(homeRevealItems).filter(
      (item) =>
        !item.closest(".week-row") &&
        item.getBoundingClientRect().top < window.innerHeight
    );
    firstScreenItems.forEach((item) => item.classList.add("reveal-skip"));
    document.documentElement.classList.add("reveal-enabled");

    const revealItem = (item) => {
      if (item.classList.contains("visible")) return;
      const section = item.closest("section");
      if (section) {
        const sectionItems = Array.from(section.querySelectorAll(revealSelector));
        const order = sectionItems.indexOf(item);
        item.style.setProperty("--home-delay", `${order * 60}ms`);
      }
      item.classList.add("visible");
    };

    const observer = new IntersectionObserver(
      (entries, obs) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          revealItem(entry.target);
          obs.unobserve(entry.target);
        });
      },
      { threshold: 0, rootMargin: mobileViewport.matches ? "0px 0px 10% 0px" : "0px 0px -5% 0px" }
    );

    homeRevealItems.forEach((item) => {
      if (!item.closest(".week-row") && !item.classList.contains("reveal-skip")) {
        observer.observe(item);
      }
    });
  }

  const parallaxItems = document.querySelectorAll("[data-parallax]");
  if (parallaxItems.length) {
    let parallaxFrame;

    const updateParallax = () => {
      parallaxFrame = undefined;
      const viewportCenter = window.innerHeight / 2;

      parallaxItems.forEach((item) => {
        const rect = item.getBoundingClientRect();
        const speed = Number.parseFloat(item.dataset.parallaxSpeed) || 0.1;
        const direction = item.dataset.parallaxDirection === "down" ? 1 : -1;
        const distanceFromCenter = rect.top + rect.height / 2 - viewportCenter;
        const offset = distanceFromCenter * speed * direction;
        item.style.setProperty("--parallax-offset", `${offset}px`);
      });
    };

    const requestParallaxUpdate = () => {
      if (!mobileViewport.matches && !reducedMotion.matches && parallaxFrame === undefined) {
        parallaxFrame = window.requestAnimationFrame(updateParallax);
      }
    };

    window.addEventListener("scroll", requestParallaxUpdate, { passive: true });
    window.addEventListener("resize", requestParallaxUpdate);
    requestParallaxUpdate();
  }
});