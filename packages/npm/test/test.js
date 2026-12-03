import test from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import * as ed from "../src/index.js";
const cjs = createRequire(import.meta.url)("../src/index.cjs");

test("counts", () => {
  assert.equal(ed.questions().length, 460);
  assert.equal(ed.questions({ bundesland: "Bayern" }).length, 10);
  assert.equal(ed.questions("bundesweit").length, 300);
  assert.equal(ed.bundeslaender().length, 16);
  assert.equal(ed.question("DE-ALLG-001").teil, "I");
  assert.equal(cjs.questions().length, 460);
  for (const t of ed.TABLES) assert.ok(ed.table(t).length > 0);
});
