'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const { test } = require('node:test');
const vm = require('node:vm');

const dir = '../backend/rexileer_case_demos';
const js = fs.readFileSync(require.resolve(dir + '/assets/meatbot-native.js'), 'utf8');

function example(lang) {
  let focused;
  let scrolled;
  const elements = Object.fromEntries(
    ['break', 'send', 'reset', 'phase', 'count', 'net', 'message', 'action-status', 'feedback'].map(name => [
      name, {
        disabled: true, checked: false, textContent: '', handlers: {},
        addEventListener(action, fn) { this.handlers[action] = fn; },
        click() { assert.equal(this.disabled, false); this.handlers.click(); },
        focus() { focused = name; },
        scrollIntoView(options) { scrolled = [name, options.block, options.behavior]; },
      },
    ]),
  );
  const region = {
    lang, phase: null,
    getAttribute(key) { return key === 'lang' ? this.lang : null; },
    setAttribute(key, value) { assert.equal(key, 'data-mb-state'); this.phase = value; },
    querySelector(selector) { return elements[selector.slice(9, -1)]; },
  };
  vm.runInNewContext(js, {
    document: { querySelectorAll: () => [region] },
    fetch() { assert.fail('offline simulation must not make requests'); },
  });
  return { elements, region, focused: () => focused, scrolled: () => scrolled };
}

for (const lang of ['ru', 'en']) {
  test(`${lang}: a lost reply leaves one receipt and the same weight after 20 resends`, () => {
    const { elements: e, region, focused, scrolled } = example(lang);
    const net = lang === 'ru' ? '24,5 кг' : '24.5 kg';
    const ready = e['action-status'].textContent;
    assert.equal(region.phase, 'ready');
    assert.equal(Number(e.count.textContent), 0);
    e.break.checked = true;
    e.send.click();
    assert.equal(region.phase, 'lost');
    assert.equal(e.break.disabled, true);
    assert.ok(e['action-status'].textContent.includes(net));
    assert.deepEqual(scrolled(), ['feedback', 'nearest', 'instant']);
    for (let i = 0; i < 20; i++) {
      e.send.click();
      assert.equal(region.phase, 'done');
      assert.equal(Number(e.count.textContent), 1);
      assert.equal(e.net.textContent, net);
    }
    assert.ok(e['action-status'].textContent.includes(net));
    assert.match(e.message.textContent, lang === 'ru' ? /прежний акт/ : /original receipt/);
    e.reset.click();
    assert.equal(e['action-status'].textContent, ready);
    assert.equal(focused(), 'break');
    assert.deepEqual(scrolled(), ['break', 'nearest', 'instant']);
    assert.equal(e.break.checked, false);
    assert.equal(e.break.disabled, false);
    assert.equal(e.net.textContent, '—');
    assert.equal(Number(e.count.textContent), 0);
    e.send.click();
    assert.equal(region.phase, 'done'); // clean first submission, no injected lost reply
    assert.equal(Number(e.count.textContent), 1);
    assert.equal(e.net.textContent, net);
  });

  test(`${lang}: fallback is non-interactive and the template has one live result`, () => {
    const path = dir + '/templates/rexileer_case_demos/meatbot-' + lang + '.html';
    const html = fs.readFileSync(require.resolve(path), 'utf8');
    assert.match(html, /data-mb-break disabled/);
    assert.match(html, /data-mb-send disabled/);
    assert.match(html, /data-mb-reset disabled/);
    assert.match(html, /data-mb-action-status role="status" aria-atomic="true"/);
    assert.equal((html.match(/role="status"/g) || []).length, 1);
    assert.match(html, /<noscript>/);
  });
}
