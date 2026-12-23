// Building the static docs alone does not exercise the legacy HTML selectors
// and error renderer that consume the patched parser packages.
const assert = require('node:assert/strict');
const cheerio = require('cheerio');
const { optimize } = require('svgo');
const PrettyError = require('pretty-error');

const $ = cheerio.load('<article><p class="one">example</p><p>second</p></article>');
assert.equal($('article p.one').text(), 'example');
assert.equal($('article p:nth-child(2)').text(), 'second');
assert.equal($('article').find('p').length, 2);
assert.equal($('p:first').text(), 'example');
assert.equal($('p').filter(':first').text(), 'example');

const svg = optimize('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><style>.dot{fill:red}</style><circle class="dot" cx="5" cy="5" r="4"/></svg>');
assert.match(svg.data, /circle/);
assert.match(svg.data, /fill:red/);
assert.match(new PrettyError().render(new Error('dependency check')), /dependency check/);
console.log('Verified Cheerio selectors, SVGO CSS and formatted error rendering.');
