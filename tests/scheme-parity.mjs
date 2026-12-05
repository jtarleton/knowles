/**
 * @file
 * Checks that the "auto" scheme in css/base/tokens.css matches the light one.
 *
 * The parchment tokens are written twice: once for data-theme="light"
 * (section 2b), and again inside @media (prefers-color-scheme: light) for
 * data-theme="auto" (section 2c). CSS can't apply one block for "a selector
 * OR a media query", so the copy stays, and this script makes sure the two
 * never drift apart. Run it with: node tests/scheme-parity.mjs
 */
import { readFileSync } from 'node:fs';

const file = new URL('../css/base/tokens.css', import.meta.url);
const css = readFileSync(file, 'utf8').replace(/\/\*[\s\S]*?\*\//g, '');

/**
 * Returns the declarations of the first rule whose selector starts so.
 *
 * @param {string} selectorStart
 *   The start of the rule's selector.
 *
 * @return {Map<string, string>}
 *   The declared values, keyed by property name.
 */
function declarations(selectorStart) {
  const start = css.indexOf(selectorStart);
  if (start === -1) {
    throw new Error(`No rule starts with ${selectorStart}`);
  }
  const open = css.indexOf('{', start);
  const body = css.slice(open + 1, css.indexOf('}', open));
  const values = new Map();
  body.split(';').forEach((declaration) => {
    const colon = declaration.indexOf(':');
    if (colon !== -1) {
      values.set(
        declaration.slice(0, colon).trim(),
        declaration
          .slice(colon + 1)
          .trim()
          .replace(/\s+/g, ' '),
      );
    }
  });
  return values;
}

const light = declarations(':root[data-theme="light"],');
const auto = declarations(':root[data-theme="auto"] {');
// Auto also sets the page ground, which light sets in its own rule.
const autoOnly = new Set(['--kn-page-bg']);

const problems = [];
light.forEach((value, name) => {
  if (!auto.has(name)) {
    problems.push(`${name} is missing from the auto scheme`);
  } else if (auto.get(name) !== value) {
    problems.push(
      `${name} differs: "${value}" (light), "${auto.get(name)}" (auto)`,
    );
  }
});
auto.forEach((value, name) => {
  if (!light.has(name) && !autoOnly.has(name)) {
    problems.push(`${name} is only in the auto scheme`);
  }
});

if (problems.length) {
  process.stderr.write(
    `tokens.css: the light and auto schemes differ:\n  ${problems.join('\n  ')}\n`,
  );
  process.exit(1);
}
process.stdout.write(
  `tokens.css: light and auto schemes match (${light.size} declarations).\n`,
);
