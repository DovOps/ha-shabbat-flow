// Older Docusaurus dependencies expect DomUtils.isTag. Patched DomUtils 4
// moved that type guard to DomHandler, which is already its dependency.
const { createRequire } = require('node:module');
const domutilsPath = require.resolve('domutils');
const domutils = require(domutilsPath);
const { isTag } = createRequire(domutilsPath)('domhandler');

require.cache[domutilsPath].exports = { ...domutils, isTag };
