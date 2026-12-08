// L’Équilibre — interações
(() => {
  // revelar ao rolar
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('on'); io.unobserve(e.target); } }), {threshold: .12});
  document.querySelectorAll('.reveal').forEach(el => io.observe(el));

  // toasts somem sozinhos
  document.querySelectorAll('.toast').forEach(t => setTimeout(() => { t.style.transition = '.5s'; t.style.opacity = 0; setTimeout(() => t.remove(), 500); }, 4200));

  // fecha menu demo ao clicar fora
  document.addEventListener('click', e => { if (!e.target.closest('.demo-bar')) document.querySelector('.demo-menu')?.classList.remove('open'); });

  // pré-visualização de imagens
  document.addEventListener('change', e => {
    const inp = e.target;
    if (!inp.matches('input[type=file][data-preview]') || !inp.files[0]) return;
    const url = URL.createObjectURL(inp.files[0]);
    const alvo = inp.dataset.preview ? document.querySelector(inp.dataset.preview) : inp.closest('.drop');
    if (!alvo) return;
    let img = alvo.querySelector('img'); if (!img) { img = document.createElement('img'); alvo.appendChild(img); }
    img.src = url; alvo.classList.remove('hide');
  });

  const csrf = () => document.cookie.split('; ').find(c => c.startsWith('csrftoken='))?.split('=')[1];

  // curtidas via fetch (posts e comentários)
  document.addEventListener('submit', async e => {
    const f = e.target;
    if (!f.matches('[data-like]')) return;
    e.preventDefault();
    const btn = f.querySelector('button');
    try {
      const r = await fetch(f.action, {method: 'POST', headers: {'X-CSRFToken': csrf(), 'x-requested-with': 'fetch'}});
      const d = await r.json();
      btn.classList.toggle('on', d.ativo);
      const n = btn.querySelector('[data-n]'); if (n) n.textContent = d.total;
      if (d.ativo) { btn.animate([{transform: 'scale(1)'}, {transform: 'scale(1.18)'}, {transform: 'scale(1)'}], {duration: 300}); }
    } catch { f.submit(); }
  });

  // responder comentário
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-reply]');
    if (!b) return;
    const post = b.closest('.post');
    const form = post.querySelector('.reply-form');
    form.querySelector('[name=parent]').value = b.dataset.reply;
    const tag = post.querySelector('.reply-to');
    tag.classList.add('show'); tag.querySelector('b').textContent = b.dataset.nome;
    const inp = form.querySelector('input[name=texto]'); inp.placeholder = `Responder a ${b.dataset.nome}…`; inp.focus();
  });
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-cancel-reply]');
    if (!b) return;
    const post = b.closest('.post');
    post.querySelector('[name=parent]').value = '';
    post.querySelector('.reply-to').classList.remove('show');
    post.querySelector('.reply-form input[name=texto]').placeholder = 'Escreva um comentário…';
  });
  // mostrar/ocultar comentários
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-toggle-comments]');
    if (!b) return;
    const c = b.closest('.post').querySelector('.comments');
    c.classList.toggle('hide');
    if (!c.classList.contains('hide')) c.querySelector('input[name=texto]')?.focus();
  });
})();
