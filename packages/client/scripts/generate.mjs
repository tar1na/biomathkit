import { readFile, writeFile, mkdir, rm } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import openapiTS, { astToString } from "openapi-typescript";

const root = new URL("../", import.meta.url);
const document = new URL("../../docs/openapi.json", root);
const spec = JSON.parse(await readFile(document, "utf8"));
const prefix = "/v2/calculate/";
const ids = Object.entries(spec.paths)
  .filter(([path, op]) => path.startsWith(prefix) && op.post)
  .map(([path]) => path.slice(prefix.length)).sort();
if (!ids.length || ids.some(id => !/^[a-z][a-z0-9-]*$/.test(id)) ||
    !ids.includes("verify-answer") || !spec.paths["/v2/batch"]?.post) {
  throw new Error("Unexpected BioMathKit OpenAPI contract");
}
// Only the public result keys and their JSON kinds need to ship at runtime.
function resolve(node) {
  return node.$ref ? spec.components.schemas[node.$ref.split("/").pop()] : node;
}
function kinds(node) {
  const shape = resolve(node);
  if (shape.anyOf) return shape.anyOf.map(kinds).join("|");
  if (!["integer", "number", "string", "boolean", "object", "array", "null"].includes(shape.type)) {
    throw new Error("Unrecognized response schema");
  }
  return shape.type;
}
const results = Object.fromEntries(ids.map(id => {
  const reply = resolve(spec.paths[prefix + id].post.responses["200"].content["application/json"].schema);
  const result = resolve(reply.properties.result);
  return [id, Object.fromEntries(result.required.map(key => [key, kinds(result.properties[key])]))];
}));
const schema = astToString(await openapiTS(spec, { defaultNonNullable: false }));
const header = "// Generated from docs/openapi.json by scripts/generate.mjs.\n";
const catalog = header +
  "export const API_VERSION = " + JSON.stringify(spec.info.version) + " as const;\n" +
  "export const CALCULATORS = Object.freeze(" + JSON.stringify(ids, null, 2) + " as const);\n" +
  "export const resultFields: Record<typeof CALCULATORS[number], Record<string, string>> = " + JSON.stringify(results) + ";\n";
const out = new URL("dist/", root);
await rm(out, { recursive: true, force: true });
await mkdir(out);
await Promise.all([
  writeFile(new URL("src/generated.ts", root), catalog),
  writeFile(new URL("src/schema.d.ts", root), header + schema),
  writeFile(new URL("schema.d.ts", out), header + schema),
]);
console.log("Generated", ids.length, "calculators from", fileURLToPath(document), spec.info.version);
