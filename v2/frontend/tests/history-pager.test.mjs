import assert from "node:assert/strict";
import test from "node:test";
import { createHistoryPager } from "../src/features/history/pager.js";

const filters = {
  month: "2026-12", ownerId: "a", roomId: "b", status: "active", tagId: "tag-3", query: "测试",
};
const older = { append: true, month: "2026-11" };
const page = (id, nextCursor = null, total = 1) => ({ items: [{ id }], nextCursor, total });

function scenario() {
  const requests = [];
  const updates = [];
  const pager = createHistoryPager((query, options) => {
    const pending = Promise.withResolvers();
    requests.push({ query, options, ...pending });
    return pending.promise;
  }, (state) => updates.push(state));
  return { ...pager, requests, updates, state: () => updates.at(-1) };
}

test("switching filters during an append resets both indicators and ignores late rows", async () => {
  const { load, requests, state } = scenario();
  const initial = load(filters);
  requests.at(-1).resolve(page("a", "first"));
  await initial;
  const old = load(filters, older);
  assert.equal(state().loadingMore, older.month);
  const changed = { ...filters, query: "另一个" };
  const reload = load(changed);
  assert.deepEqual(state(), { sections: [], loading: true, loadingMore: "" });
  requests.at(-1).resolve(page("b", "new", 2));
  await reload;
  requests[1].resolve(page("obsolete"));
  await old;
  assert.equal(state().loading, false);
  assert.equal(state().loadingMore, "");
  assert.deepEqual(state().sections.map((s) => s.id), [changed.month]);
  const more = load(changed, { append: true, cursor: "new" });
  assert.deepEqual(requests.at(-1).query, { ...changed, cursor: "new", pageSize: 50 });
  requests.at(-1).resolve(page("c", null, 2));
  await more;
  assert.deepEqual(state().sections[0].items, [{ id: "b" }, { id: "c" }]);
});

test("late failures cannot end a newer request and current failures always unlock pagination", async () => {
  const { load, requests, state } = scenario();
  const first = load(filters);
  requests[0].resolve(page("a", "first"));
  await first;
  const old = load(filters, { append: true, cursor: "first" });
  const changed = { ...filters, month: "2026-10" };
  const replacement = load(changed);
  requests[1].reject(new Error("obsolete"));
  await old;
  assert.equal(state().loading, true);
  requests[2].reject(new Error("offline"));
  await assert.rejects(replacement, /offline/);
  assert.deepEqual(state(), { sections: [], loading: false, loadingMore: "" });
  const retry = load(changed);
  requests.at(-1).resolve(page("fresh", "next"));
  await retry;
  const more = load(changed, { append: true, cursor: "next" });
  requests.at(-1).reject(new Error("retry"));
  await assert.rejects(more, /retry/);
  assert.equal(state().loadingMore, "");
  assert.equal(state().sections[0].nextCursor, "next");
});

test("silent refresh preserves months, page depth and filters using fresh cursors and a single commit", async () => {
  const { load, refresh, requests, state, updates } = scenario();
  for (let i = 0; i < 5; i++) {
    const next = load(filters, i ? { append: true, cursor: String(i) } : undefined);
    requests.at(-1).resolve(page(String(i), String(i + 1), 300));
    await next;
  }
  const append = load(filters, older);
  requests.at(-1).resolve({ items: [], total: 0 });
  await append;
  const options = { backgroundUser: "a", signal: new AbortController().signal };
  const count = updates.length;
  const background = refresh(options);
  assert.deepEqual(requests.at(-1).query, { ...filters, cursor: "", pageSize: 200 });
  requests.at(-1).resolve(page("m1", "fresh", 270));
  await Promise.resolve();
  assert.deepEqual(requests.at(-1).query, { ...filters, cursor: "fresh", pageSize: 50 });
  requests.at(-1).resolve(page("m2", "next", 270));
  await Promise.resolve();
  assert.deepEqual(requests.at(-1).query, { ...filters, month: older.month, cursor: "", pageSize: 50 });
  assert.equal(updates.length, count);
  requests.at(-1).resolve(page("n"));
  assert.equal(await background, true);
  assert.equal(updates.length, count + 1);
  assert.ok(requests.slice(-3).every((r) => r.options.signal === options.signal && r.options.backgroundUser === "a"));
  assert.deepEqual(state().sections.map((s) => s.id), [filters.month, older.month]);
  assert.deepEqual(state().sections[0].items, [{ id: "m1" }, { id: "m2" }]);
  assert.equal(state().sections[0].total, 270);
  assert.equal(state().sections[0].nextCursor, "next");
  assert.deepEqual(state().sections[1].items, [{ id: "n" }]);
});

test("background reads yield to active paging and cannot publish an aborted or partial batch", async () => {
  const { load, refresh, requests, state } = scenario();
  const controller = new AbortController();
  const options = { backgroundUser: "a", signal: controller.signal };
  const initial = load(filters);
  assert.equal(await refresh(options), false);
  requests.at(-1).resolve(page("dec"));
  await initial;
  const first = refresh(options);
  const append = load(filters, older);
  requests[1].resolve(page("late"));
  assert.equal(await first, false);
  assert.equal(state().loadingMore, older.month);
  assert.equal(await refresh(options), false);
  requests.at(-1).resolve(page("nov"));
  await append;
  const original = state();
  const second = refresh(options);
  requests.at(-1).resolve(page("partial"));
  await Promise.resolve();
  const error = new Error("network");
  requests.at(-1).reject(error);
  await assert.rejects(second, (caught) => caught === error);
  assert.equal(state(), original);
  const third = refresh(options);
  controller.abort();
  requests.at(-1).resolve(page("aborted"));
  assert.equal(await third, false);
  assert.equal(state(), original);
});
