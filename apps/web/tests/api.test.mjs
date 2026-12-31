import assert from "node:assert/strict";
import test from "node:test";
import { api } from "../src/app/api.ts";

test("same-origin writes require a fresh router token", async (t) => {
  process.env.NEXT_PUBLIC_API_URL = "";
  const request = t.mock.method(globalThis, "fetch", async () => Response.json([]));
  await assert.rejects(api("datasets", {}), /verify your session/);
  assert.equal(request.mock.callCount(), 1);
  request.mock.mockImplementationOnce(async () =>
    Response.json([], { headers: { "X-CSRF-Token": "fixture" } }),
  );
  await api("datasets", new FormData());
  const [, fetchToken, post] = request.mock.calls;
  assert.equal(fetchToken.arguments[1].headers["X-CSRF-Token"], "Fetch");
  assert.equal(post.arguments[1].headers["X-CSRF-Token"], "fixture");
  assert.equal(post.arguments[1].headers["Content-Type"], undefined);
});

test("HTML sign-in responses show a readable error", async (t) => {
  t.mock.method(globalThis, "fetch", async () => new Response("<html>"));
  await assert.rejects(api("sources"), /sign-in/);
});
