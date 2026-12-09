/* Progressive enhancement. No network requests, cookies, or persistent form storage. */
(() => {
  'use strict';
  document.documentElement.classList.add('js');
  const email = 'designcatinc@gmail.com';
  const menu = document.querySelector('.menu-toggle');
  const nav = document.getElementById('main-nav');
  function closeMenu(returnFocus = false) {
    if (!menu || !nav) return;
    menu.setAttribute('aria-expanded', 'false');
    nav.classList.remove('is-open');
    if (returnFocus) menu.focus();
  }
  menu?.addEventListener('click', () => {
    const open = menu.getAttribute('aria-expanded') !== 'true';
    menu.setAttribute('aria-expanded', String(open));
    nav.classList.toggle('is-open', open);
  });
  nav?.addEventListener('click', event => {
    if (event.target.closest('a')) closeMenu();
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && menu?.getAttribute('aria-expanded') === 'true') closeMenu(true);
  });
  window.matchMedia('(min-width: 1001px)').addEventListener('change', event => {
    if (event.matches) closeMenu();
  });
  async function copyText(text, status, fallback) {
    try {
      if (!navigator.clipboard) throw new Error('Clipboard unavailable');
      await navigator.clipboard.writeText(text);
      status.textContent = 'コピーしました。';
    } catch {
      status.textContent = fallback;
    }
  }
  document.querySelector('[data-copy-email]')?.addEventListener('click', () => {
    copyText(email, document.querySelector('[data-copy-status]'), 'コピーできませんでした。' + email + ' を選択してコピーしてください。');
  });
  const form = document.getElementById('inquiry-form');
  if (!form) return;
  const service = document.getElementById('service');
  const allowed = Array.from(service.options, option => option.value);
  const params = new URLSearchParams(location.search);
  const requested = params.get('service');
  if (allowed.includes(requested)) service.value = requested;
  const reference = document.getElementById('case-reference');
  const requestedCase = params.get('case');
  const caseOptions = Array.from(reference.options);
  const matchedCase = caseOptions.find(option => option.value && option.value === requestedCase);
  if (matchedCase) {
    reference.value = matchedCase.value;
    if (!allowed.includes(requested)) service.value = matchedCase.dataset.service;
  }
  reference.addEventListener('change', () => {
    const topic = reference.selectedOptions[0].dataset.service;
    if (allowed.includes(topic)) service.value = topic;
  });
  const preview = document.getElementById('inquiry-preview');
  const messagePreview = document.getElementById('mail-preview');
  const status = document.getElementById('inquiry-status');
  let preparedText = '';
  const message = document.getElementById('message');
  form.addEventListener('input', () => {
    preview.hidden = true;
    preparedText = '';
    status.textContent = '';
    message.setCustomValidity('');
  });
  form.addEventListener('submit', event => {
    event.preventDefault();
    const description = message.value.trim();
    message.setCustomValidity(description ? '' : '相談したい内容を入力してください。');
    if (!form.reportValidity()) return;
    const name = document.getElementById('inquiry-name').value.trim();
    const timing = document.getElementById('timing').value.trim();
    const topic = service.options[service.selectedIndex].text;
    const subject = '【開発のご相談】' + topic;
    const caseContext = reference.value ? ['■参考にした実績', reference.selectedOptions[0].text, '', ''] : [];
    const body = ['株式会社DesignCat ご担当者様', '', '以下の内容について相談したく、ご連絡しました。', '', '■相談テーマ', topic, '', ...caseContext, '■会社・組織名／お名前', name || '（未記入）', '', '■やりたいこと・困っていること', description, '', '■希望時期・予算の目安', timing || '未定', '', 'よろしくお願いいたします。'].join('\n');
    preparedText = '宛先: ' + email + '\n件名: ' + subject + '\n\n' + body;
    messagePreview.value = preparedText;
    document.getElementById('open-mail').href = 'mailto:' + email + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(body);
    const gmail = new URL('https://mail.google.com/mail/');
    gmail.search = new URLSearchParams({ view: 'cm', fs: '1', to: email, su: subject, body }).toString();
    document.getElementById('open-gmail').href = gmail.href;
    preview.hidden = false;
    document.getElementById('preview-heading').focus({ preventScroll: true });
    preview.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth', block: 'start' });
  });
  document.getElementById('copy-inquiry').addEventListener('click', () => {
    copyText(preparedText, status, 'コピーできませんでした。上の文面を選択してコピーしてください。');
  });
})();
