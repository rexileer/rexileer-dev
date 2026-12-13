'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const { test } = require('node:test');
const vm = require('node:vm');

const sourceFile = '../backend/rexileer_case_demos/assets/priceflow-native.js';
const source = fs.readFileSync(require.resolve(sourceFile), 'utf8');
const { rowsFor, makeCsv, total, csvEscaped } = require(sourceFile);

for (const lang of ['ru', 'en']) {
  test(`${lang}: pack choices preserve source row, supplier price and purchase total`, () => {
    assert.equal(total, 1_244_000);
    assert.equal(makeCsv(lang, 'invalid SKU'), null);
    assert.equal(rowsFor(lang, null), null);
    const original = lang === 'ru' ? 'Бразилия' : 'Brazil';
    const packs = lang === 'ru' ? ['250 г', '1 кг'] : ['250 g', '1 kg'];
    const outputs = ['BR-0250', 'BR-1000'].map((sku, index) => {
      const row = rowsFor(lang, sku)[1];
      assert.deepEqual(
        [row.line, row.original, row.quantity, row.price, row.sku, row.pack, row.subtotal],
        [3, original, 6, 53_000, sku, packs[index], 318_000],
      );
      const data = Buffer.from(makeCsv(lang, sku), 'utf8');
      assert.equal(data.subarray(0, 3).toString('hex'), 'efbbbf');
      const csv = data.subarray(3).toString('utf8');
      assert.ok(csv.endsWith('\r\n'));
      return csv.trimEnd().split('\r\n').map(line => line.slice(1, -1).split('";"'));
    });
    for (const lines of outputs) {
      assert.equal(lines.length, 4);
      assert.ok(lines.every(line => line.length === 9));
    }
    assert.deepEqual(outputs[0][1], outputs[1][1]);
    assert.deepEqual(outputs[0][3], outputs[1][3]);
    const changed = outputs[0][2]
      .map((cell, index) => cell === outputs[1][2][index] ? null : index)
      .filter(index => index !== null);
    assert.deepEqual(changed, [4, 6]);
  });
}

test('CSV string fields are enclosed and formula-like text remains text', () => {
  assert.equal(csvEscaped('a"b'), '"a""b"');
  assert.equal(csvEscaped('=2+2'), '"\'=2+2"');
});

function fixture(lang) {
  function control(extra = {}) {
    return {
      textContent: '', disabled: false, listeners: {}, ...extra,
      addEventListener(event, callback) { this.listeners[event] = callback; },
      fire(event) {
        assert.ok(!this.disabled, 'disabled controls should not be activated');
        this.listeners[event]();
      },
    };
  }
  const fields = Object.fromEntries(
    ['source', 'original', 'sku', 'row-subtotal', 'total', 'status', 'report', 'trace', 'choices', 'download', 'reset']
      .map(key => [key, control()]),
  );
  let focused = null;
  let scrolled = null;
  let downloaded = null;
  let blob = null;
  let failDownload = false;
  const radios = ['BR-0250', 'BR-1000'].map(value => control({
    value, checked: false, focus() { focused = this; },
    scrollIntoView(options) { scrolled = [this, options.block, options.behavior]; },
  }));
  const root = {
    attributes: new Map(),
    querySelector(selector) { return fields[selector.slice(9, -1)]; },
    querySelectorAll() { return radios; },
    getAttribute(key) { return key === 'lang' ? lang : this.attributes.get(key); },
    setAttribute(key, value) { this.attributes.set(key, value); },
    toggleAttribute(key, on) { on ? this.attributes.set(key, '') : this.attributes.delete(key); },
  };
  const doc = {
    querySelectorAll: () => [root],
    body: {
      append(anchor) { anchor.parentElement = this; },
    },
    createElement(tag) {
      assert.equal(tag, 'a');
      return {
        click() { downloaded = [this.href, this.download]; },
        remove() { this.parentElement = null; },
      };
    },
  };
  const noNetwork = () => { throw new Error('Demo attempted an external operation'); };
  vm.runInNewContext(source, {
    document: doc,
    window: { setTimeout: fn => fn() },
    fetch: noNetwork,
    XMLHttpRequest: noNetwork,
    localStorage: new Proxy({}, { get: noNetwork, set: noNetwork }),
    Blob,
    URL: {
      createObjectURL(value) {
        if (failDownload) throw new Error('Synthetic download error');
        blob = value;
        return 'blob:priceflow-fixture';
      },
      revokeObjectURL(url) { assert.equal(url, 'blob:priceflow-fixture'); },
    },
  });
  return { root, fields, radios, fail: () => { failDownload = true; },
    succeed: () => { failDownload = false; }, active: () => focused, scroll: () => scrolled,
    download: () => downloaded, bytes: () => blob.arrayBuffer() };
}

for (const lang of ['ru', 'en']) {
  test(`${lang}: empty state, choice, export error, retry and focus on reset`, async () => {
    const { root, fields: f, radios, fail, succeed, active, scroll, download, bytes } = fixture(lang);
    const expectedTotal = new Intl.NumberFormat(lang, {
      style: 'currency', currency: 'RUB', currencyDisplay: lang === 'en' ? 'code' : 'symbol',
      maximumFractionDigits: 0,
    }).format(12_440);
    assert.equal(f.choices.disabled, false);
    assert.equal(f.total.textContent, '—');
    assert.equal(f.reset.disabled, true);
    assert.equal(f.trace.hidden, true);
    assert.equal(f.download.disabled, true);
    radios[1].checked = true;
    radios[1].fire('change');
    assert.equal(f.sku.textContent, lang === 'ru' ? 'BR-1000 · 1 кг' : 'BR-1000 · 1 kg');
    assert.equal(f.trace.hidden, false);
    assert.equal(f.total.textContent, expectedTotal);
    assert.ok(f.report.textContent.includes(expectedTotal));
    assert.match(f.report.textContent, lang === 'en' ? /Selected 1 kg/ : /Выбрана фасовка 1 кг/);
    fail();
    f.download.fire('click');
    assert.equal(root.attributes.has('data-pf-error'), true);
    assert.equal(f.download.disabled, false);
    assert.match(f.report.textContent, lang === 'en' ? /try downloading again/ : /попробуйте скачать снова/);
    assert.equal(f.sku.textContent, lang === 'ru' ? 'BR-1000 · 1 кг' : 'BR-1000 · 1 kg');
    assert.equal(f.trace.hidden, false);
    assert.equal(radios[1].checked, true);
    succeed();
    f.download.fire('click');
    assert.equal(root.attributes.has('data-pf-error'), false);
    assert.deepEqual(download(), ['blob:priceflow-fixture', 'priceflow-demo.csv']);
    assert.deepEqual(Buffer.from(await bytes()), Buffer.from(makeCsv(lang, 'BR-1000')));
    f.reset.fire('click');
    assert.equal(active(), radios[0]);
    assert.deepEqual(scroll(),[radios[0], 'nearest', 'instant']);
    assert.equal(radios.some(radio => radio.checked), false);
    assert.equal(f.download.disabled, true);
    assert.equal(f.total.textContent, '—');
    assert.match(f.report.textContent, lang === 'en' ? /Selection cleared/ : /Выбор сброшен/);
    assert.equal(f.trace.hidden, true);
    assert.equal(f.source.textContent, f.original.textContent);
  });
}
