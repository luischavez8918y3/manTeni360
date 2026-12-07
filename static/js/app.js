document.addEventListener('DOMContentLoaded', function () {
  const menuButton = document.getElementById('menu-toggle');
  const sidebar = document.getElementById('sidebar');
  const overlay = document.getElementById('sb-overlay');
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function setMenu(open) {
    if (!sidebar) return;
    sidebar.classList.toggle('abierto', open);
    if (overlay) overlay.classList.toggle('visible', open);
    if (menuButton) menuButton.setAttribute('aria-expanded', String(open));
    document.body.classList.toggle('menu-open', open);
    if (open) {
      const firstLink = sidebar.querySelector('a.nav-link');
      if (firstLink) firstLink.focus();
    } else if (menuButton && window.matchMedia('(max-width: 991px)').matches) {
      menuButton.focus();
    }
  }

  if (menuButton && sidebar) {
    menuButton.addEventListener('click', function () {
      setMenu(!sidebar.classList.contains('abierto'));
    });
  }

  if (overlay) overlay.addEventListener('click', function () { setMenu(false); });

  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape') setMenu(false);
  });

  document.querySelectorAll('[data-toggle-pass]').forEach(function (button) {
    button.addEventListener('click', function () {
      const input = document.getElementById(button.getAttribute('data-toggle-pass'));
      if (!input) return;
      const visible = input.type === 'password';
      input.type = visible ? 'text' : 'password';
      button.setAttribute('aria-label', visible ? 'Ocultar contraseña' : 'Mostrar contraseña');
      const icon = button.querySelector('i');
      if (icon) icon.className = visible ? 'bi bi-eye-slash' : 'bi bi-eye';
    });
  });

  document.querySelectorAll('.alert-success.alert-dismissible').forEach(function (alert) {
    window.setTimeout(function () {
      if (window.bootstrap) window.bootstrap.Alert.getOrCreateInstance(alert).close();
    }, 6500);
  });

  if (!window.gsap || reducedMotion) return;

  const encabezados = document.querySelectorAll('#contenido > .page-head, #contenido > .hero');
  if (encabezados.length) {
    window.gsap.fromTo(encabezados, { autoAlpha: 0, y: 9 }, {
      autoAlpha: 1,
      y: 0,
      duration: 0.42,
      stagger: 0.06,
      ease: 'power2.out',
      clearProps: 'opacity,visibility,transform'
    });
  }

  document.querySelectorAll('[data-gsap="stagger"]').forEach(function (group) {
    const children = Array.from(group.children);
    if (!children.length) return;
    window.gsap.fromTo(children, { autoAlpha: 0, y: 10 }, {
      autoAlpha: 1,
      y: 0,
      duration: 0.38,
      stagger: 0.055,
      delay: 0.08,
      ease: 'power2.out',
      clearProps: 'opacity,visibility,transform'
    });
  });

  const track = document.querySelector('.hero .track span');
  if (track) {
    const width = track.style.width || '0%';
    window.gsap.fromTo(track, { scaleX: 0, transformOrigin: 'left center' }, {
      scaleX: 1,
      duration: 0.72,
      delay: 0.16,
      ease: 'power2.out',
      onStart: function () { track.style.width = width; }
    });
  }

  const revealTargets = document.querySelectorAll('[data-gsap="reveal"]');
  if (!('IntersectionObserver' in window) || !revealTargets.length) return;

  const observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (!entry.isIntersecting) return;
      window.gsap.fromTo(entry.target, { autoAlpha: 0, y: 12 }, {
        autoAlpha: 1,
        y: 0,
        duration: 0.4,
        ease: 'power2.out',
        clearProps: 'opacity,visibility,transform'
      });
      observer.unobserve(entry.target);
    });
  }, { threshold: 0.08 });

  revealTargets.forEach(function (target) { observer.observe(target); });
});
