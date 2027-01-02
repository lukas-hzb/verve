import test from 'node:test';
import assert from 'node:assert/strict';
import { StatsManager } from '../static/js/modules/stats.js';

test('progress labels render markup as text and retain the bar width', (t) => {
    class Element {
        children = [];
        style = {};
        set innerHTML(_) { assert.fail('Stats must not parse HTML'); }
        appendChild(child) { this.children.push(child); }
        append(...children) { this.children.push(...children); }
    }

    const previous = globalThis.document;
    t.after(() => { globalThis.document = previous; });
    globalThis.document = { createElement: () => new Element() };
    const stats = Object.create(StatsManager.prototype);
    stats.levelProgressEl = new Element();
    stats.createProgressBar(2, '<b>3</b>', 37.5);

    const [label, container] = stats.levelProgressEl.children[0].children;
    assert.equal(label.textContent, 'Level 2 (<b>3</b> Cards)');
    const bar = container.children[0];
    assert.equal(bar.style.width, '37.5%');
    assert.equal(bar.children[0].textContent, '38%');
});
