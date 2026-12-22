// Parse-check (and with --render, render-check) every ```mermaid block in the given Markdown files.
//
//   node tools/mmd_check.js [--render] [--svg-json OUT.json] FILE.md [FILE.md ...]
//
// --svg-json also writes every rendered diagram to OUT.json as
//   [{"file": "<path as given>", "line": <line of the ```mermaid fence>, "id": "mmdN",
//     "width": <viewBox width>, "height": <viewBox height>, "svg": "<svg …>"}]
// (well-formed XML, usable as a standalone .svg file). tools/build_manual.py uses it, so the
// manual's diagrams are rendered with exactly the configuration that is checked here.
//
// Needs Node 18+, Playwright with Chromium, and Mermaid 11 (npm install mermaid@11).
// The Mermaid bundle is taken from $MERMAID_JS, or else resolved from node_modules.
// Prints "FAIL <file>:<line> <message>" for each broken diagram and exits 1 if any failed.
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

// Arial and Liberation Sans have the same metrics, so labels measured here (Linux) also fit on
// Windows and macOS, where the HTML manual is likely to be read.
const FONT = 'Arial, "Liberation Sans", Helvetica, sans-serif';
const CONFIG = {
  startOnLoad: false,
  securityLevel: 'strict',
  theme: 'default',
  fontFamily: FONT,
  themeVariables: { fontFamily: FONT },
};

function mermaidBundle() {
  if (process.env.MERMAID_JS) return process.env.MERMAID_JS;
  return require.resolve('mermaid/dist/mermaid.min.js', { paths: [process.cwd(), __dirname] });
}

function blocks(file) {
  const lines = fs.readFileSync(file, 'utf8').split('\n');
  const out = [];
  let cur = null;
  lines.forEach((l, i) => {
    if (cur === null && /^```mermaid\s*$/.test(l)) { cur = { file, line: i + 1, code: [] }; return; }
    if (cur !== null && /^```\s*$/.test(l)) { out.push({ ...cur, code: cur.code.join('\n') }); cur = null; return; }
    if (cur !== null) cur.code.push(l);
  });
  return out;
}

(async () => {
  const args = process.argv.slice(2);
  let render = false;
  let svgJson = null;
  const files = [];
  for (let i = 0; i < args.length; i++) {
    if (args[i] === '--render') render = true;
    else if (args[i] === '--svg-json') { svgJson = args[++i]; render = true; }
    else files.push(args[i]);
  }
  const all = files.flatMap(blocks);
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.setContent('<html><body><div id="c"></div></body></html>');
  await page.addScriptTag({ path: mermaidBundle() });
  await page.evaluate((config) => mermaid.initialize(config), CONFIG);
  let bad = 0;
  const rendered = [];
  for (const [i, b] of all.entries()) {
    const res = await page.evaluate(async ({ code, id, render, keep }) => {
      try {
        await mermaid.parse(code);
        if (!render) return { error: null };
        const { svg } = await mermaid.render(id, code);
        if (/Syntax error/.test(svg)) return { error: 'render produced a syntax-error SVG' };
        if (!keep) return { error: null };
        // Re-serialise as XML so that the SVG is also valid as a standalone file.
        const holder = document.createElement('div');
        holder.innerHTML = svg;
        document.body.appendChild(holder);
        const el = holder.querySelector('svg');
        const vb = el.viewBox && el.viewBox.baseVal;
        const out = {
          error: null,
          svg: new XMLSerializer().serializeToString(el),
          width: vb ? vb.width : 0,
          height: vb ? vb.height : 0,
        };
        holder.remove();
        return out;
      } catch (e) { return { error: String(e && e.message || e).split('\n').slice(0, 4).join(' | ') }; }
    }, { code: b.code, id: 'mmd' + i, render, keep: !!svgJson });
    if (res.error) { bad++; console.log(`FAIL ${path.relative(process.cwd(), b.file)}:${b.line} ${res.error}`); }
    else if (svgJson) rendered.push({ file: b.file, line: b.line, id: 'mmd' + i, width: res.width, height: res.height, svg: res.svg });
  }
  if (svgJson) fs.writeFileSync(svgJson, JSON.stringify(rendered));
  console.log(`${all.length} diagram(s) checked, ${bad} failed`);
  await browser.close();
  process.exit(bad ? 1 : 0);
})();
