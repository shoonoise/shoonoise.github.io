(() => {
  const links = [...document.querySelectorAll('.sections a[href^="#"]')];
  const sections = links.map(link => document.querySelector(link.hash));
  let scheduled = false;
  const updateCurrent = () => {
    const threshold = Math.min(innerHeight * 0.3, 220);
    let current = sections[0].id;
    for (const section of sections) {
      if (section.getBoundingClientRect().top <= threshold) current = section.id;
    }
    if (Math.ceil(scrollY + innerHeight) >= document.documentElement.scrollHeight) current = sections.at(-1).id;
    for (const link of links) {
      if (link.hash === '#' + current) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    }
    scheduled = false;
  };
  addEventListener('scroll', () => {
    if (!scheduled) { scheduled = true; requestAnimationFrame(updateCurrent); }
  }, { passive: true });
  addEventListener('resize', updateCurrent);
  updateCurrent();
})();
