import { build } from "esbuild";
import { execFileSync } from "node:child_process";
import { readFileSync, writeFileSync, readdirSync } from "node:fs";
import path from "node:path";

const { metafile } = await build({
  entryPoints: ["controls.tsx"],
  bundle: true,
  minify: true,
  metafile: true,
  jsx: "automatic",
  format: "iife",
  globalName: "ExplorerUI",
  target: "es2020",
  supported: { "template-literal": false },
  define: { "process.env.NODE_ENV": '"production"' },
  outfile: "../../docs/controls.js",
  legalComments: "inline",
});
execFileSync("node_modules/.bin/tailwindcss", [
  "-i",
  "controls.css",
  "-o",
  "../../docs/controls.css",
  "--minify",
]);
const packages = new Set(["tailwindcss"]);
for (const out of Object.values(metafile.outputs)) {
  for (const [input, source] of Object.entries(out.inputs)) {
    const match = input.match(/^node_modules\/((?:@[^/]+\/)?[^/]+)\//);
    if (match && source.bytesInOutput > 0) packages.add(match[1]);
  }
}
const read = (file) =>
  readFileSync(file, "utf8")
    .replace(/[ \t]+$/gm, "")
    .replace(/\r\n/g, "\n")
    .trim();
const notices = ["shadcn/ui\n" + read("ui/LICENSE")];
for (const name of [...packages].sort()) {
  const root = path.join("node_modules", name);
  const file = readdirSync(root).find((f) =>
    /^licen[sc]e(\.md|\.txt)?$/i.test(f),
  );
  if (!file) throw Error("Missing license for " + name);
  notices.push(name + "\n" + read(path.join(root, file)));
}
writeFileSync(
  "../../docs/controls-licenses.txt",
  notices.join("\n\n---\n\n") + "\n",
);
