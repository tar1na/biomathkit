import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { copyFileSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";

// Run against the actual tarball, outside the package's self-referencing workspace.
const [pack] = JSON.parse(execFileSync("npm", ["pack", "--ignore-scripts", "--json"], { encoding: "utf8" }));
const expected = ["package.json", "LICENSE", "README.md", "dist/schema.d.ts",
  ...["index", "generated", "transport", "types", "wire"].flatMap(file => ["dist/" + file + ".js", "dist/" + file + ".d.ts"])];
assert.deepEqual(pack.files.map(file => file.path).sort(), expected.sort());
const metadata = JSON.parse(readFileSync("package.json", "utf8"));
assert.equal(pack.name, "@biomathkit/client");
assert.equal(pack.version, metadata.version);
assert.equal(metadata.license, "MIT");
assert.deepEqual(metadata.dependencies ?? {}, {});
const cwd = mkdtempSync(join(tmpdir(), "biomathkit-consumer-"));
function run(cmd, ...args) {
  execFileSync(cmd, args, { cwd, stdio: "inherit" });
}
try {
  writeFileSync(join(cwd, "package.json"), '{"private":true,"type":"module"}');
  run("npm", "install", "--no-audit", "--no-fund", "--ignore-scripts", "--offline", resolve(pack.filename));
  copyFileSync("test/types.ts", join(cwd, "consumer.ts"));
  const example = [...readFileSync("README.md", "utf8").matchAll(/```ts\n([\s\S]*?)```/g)]
    .map(match => match[1]).join("\n");
  assert.ok(example.includes("bio.calculate("));
  writeFileSync(join(cwd, "example.ts"), "declare const process: { env: Record<string, string | undefined> };\n" + example);
  for (const compiler of ["typescript", "typescript7"]) {
    run(process.execPath, resolve("node_modules", compiler, "bin/tsc"), "--target", "es2022", "--module", "nodenext",
      "--strict", "--exactOptionalPropertyTypes", "--noEmit", "consumer.ts", "example.ts");
  }
  for (const mode of ["module", "commonjs"]) {
    const load = mode === "module" ? 'await import("@biomathkit/client")' : 'require("@biomathkit/client")';
    run(process.execPath, "--input-type=" + mode, "-e", "const sdk = " + load +
      '; new sdk.BioMathKit({baseUrl:"http://127.0.0.1:8000"}); if (!sdk.isCalculatorId("bmi")) process.exit(1);');
  }
  console.log(pack.filename, pack.integrity, pack.size, "bytes checked");
} finally {
  rmSync(cwd, { force: true, recursive: true });
}
