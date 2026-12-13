(() => {
  'use strict';
  const text = {
    ru: {
      locale: 'ru-RU', kg: 'кг', start: 'Подтвердить 26 кг', retry: 'Повторить отправку',
      ready: 'Ожидает отправки', lost: 'Ответ не дошёл', done: 'Принято',
      waiting: 'Офис пока не получил партию.',
      accepted: 'Принято: {count} акт · {net} нетто.',
      lostReply: 'Ответ не дошёл. В офисе: {count} акт · {net} нетто.',
      replayed: 'Повтор принят. В офисе всё ещё {count} акт · {net} нетто.',
      empty: 'Акт приёмки появится после отправки.',
      saved: 'Офис сохранил один акт приёмки. Цех получил ответ.',
      missing: 'Офис сохранил акт приёмки, но цех не получил ответ. Повторите отправку.',
      same: 'Офис вернул прежний акт. В сводке осталась одна запись.'
    },
    en: {
      locale: 'en-GB', kg: 'kg', start: 'Confirm 26 kg', retry: 'Resend',
      ready: 'Waiting for submission', lost: 'Reply lost', done: 'Received',
      waiting: 'The office has not received the batch yet.',
      accepted: 'Received: {count} receipt · {net} net.',
      lostReply: 'Reply lost. The office has {count} receipt · {net} net.',
      replayed: 'Resend received. Still {count} receipt · {net} net.',
      empty: 'The receipt will appear when you submit the weight.',
      saved: 'The office saved one receipt. The shop floor got a reply.',
      missing: 'The office saved the receipt, but the reply didn’t reach the shop floor. Resend the batch.',
      same: 'The office returned the original receipt. There is still just one record.'
    }
  };

  function bind(root) {
    const find = name => root.querySelector('[data-mb-' + name + ']');
    const parts = ['break', 'send', 'reset', 'phase', 'count', 'net', 'message', 'action-status', 'feedback'];
    const elements = Object.fromEntries(parts.map(name => [name, find(name)]));
    if (parts.some(name => !elements[name])) return;
    const words = text[root.getAttribute('lang')] || text.ru;
    const number = new Intl.NumberFormat(words.locale, { maximumFractionDigits: 1 });
    const batch = { id: 'T-041', grossGrams: 26000, tareGrams: 1500 };
    const office = new Map();

    function render(phase, detail) {
      const confirmed = office.get(batch.id);
      root.setAttribute('data-mb-state', phase);
      elements.break.disabled = Boolean(confirmed);
      elements.send.textContent = confirmed ? words.retry : words.start;
      elements.phase.textContent = words[phase];
      elements.count.textContent = office.size;
      const net = confirmed ? number.format(confirmed.netGrams / 1000) + ' ' + words.kg : '—';
      elements.net.textContent = net;
      const status = !confirmed ? words.waiting : phase === 'lost' ? words.lostReply
        : detail === 'same' ? words.replayed : words.accepted;
      const live = elements['action-status'];
      const expanded = status.replace('{count}', office.size).replace('{net}', net);
      if (live.textContent !== expanded) live.textContent = expanded;
      elements.message.textContent = words[detail];
      // On narrow screens the updated message can wrap and move the button.
      // Keep the result and the still-focused action in the same viewport.
      if (phase !== 'ready') {
        elements.feedback.scrollIntoView({ block: 'nearest', behavior: 'instant' });
      }
    }

    elements.send.addEventListener('click', () => {
      if (office.has(batch.id)) {
        render('done', 'same');
        return;
      }
      office.set(batch.id, { netGrams: batch.grossGrams - batch.tareGrams });
      // Only the reply is lost. The stored receipt deliberately survives.
      const lost = elements.break.checked;
      render(lost ? 'lost' : 'done', lost ? 'missing' : 'saved');
    });
    elements.reset.addEventListener('click', () => {
      office.clear();
      elements.break.checked = false;
      render('ready', 'empty');
      elements.break.focus({ preventScroll: true });
      elements.break.scrollIntoView({ block: 'nearest', behavior: 'instant' });
    });
    render('ready', 'empty');
    elements.send.disabled = elements.reset.disabled = false;
  }

  document.querySelectorAll('[data-mb-demo]').forEach(bind);
})();
