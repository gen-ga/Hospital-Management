const fs = require('fs');
const path = require('path');

const stylesheet = path.join(__dirname, '..', 'node_modules', '@mantine', 'core', 'styles.css');
if (!fs.existsSync(stylesheet)) process.exit(0);
const unsupported = 'var(--app-shell-resize-handle-size, calc(0.375rem * var(--mantine-scale)))';
const supported = 'var(--app-shell-resize-handle-size, 0.375rem)';
const source = fs.readFileSync(stylesheet, 'utf8');
if (source.includes(unsupported)) fs.writeFileSync(stylesheet, source.replaceAll(unsupported, supported));
