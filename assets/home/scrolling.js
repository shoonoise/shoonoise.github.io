(() => {
  if (typeof window.Lenis !== 'function') return;

  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  let scrolling;

  function updateScrolling() {
    if (motion.matches) {
      scrolling?.destroy();
      scrolling = undefined;
    } else if (!scrolling) {
      scrolling = new window.Lenis({
        autoRaf: true,
        lerp: 0.16,
        anchors: { immediate: true },
        stopInertiaOnNavigate: true,
      });
    }
  }

  updateScrolling();
  motion.addEventListener('change', updateScrolling);
})();
