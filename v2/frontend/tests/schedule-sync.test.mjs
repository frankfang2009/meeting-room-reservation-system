import assert from "node:assert/strict";
import test from "node:test";
import { api } from "../src/api.js";
import { createScheduleTracker, startSchedulePolling } from "../src/schedule-sync.js";

const initial = { syncRevision: "a", serverDate: "2026-12-13", serverTime: "08:29:59" };
function fixture() {
  const tracker = createScheduleTracker(initial);
  const calls = [];
  const refresh = Object.fromEntries(["handovers", "reminders", "mine", "calendar", "history", "context"]
    .map((key) => [key, async () => { calls.push(key); return true; }]));
  const options = { view: "calendar", signal: new AbortController().signal };
  async function run(revision, overrides = {}, clock = {}) {
    calls.length = 0;
    await tracker.synchronize({ ...initial, revision, ...clock }, { ...options, ...overrides }, refresh);
    return calls.slice();
  }
  return { run, tracker, refresh };
}

test("the first calendar visit loads handovers, unchanged probes do not reload pages", async () => {
  const { run, tracker } = fixture();
  assert.deepEqual(await run("a"), ["handovers"]);
  assert.deepEqual(await run("a"), []);
  assert.deepEqual(await run("b"), ["handovers", "reminders", "context", "calendar"]);
  assert.deepEqual(await run("b", { view: "mine" }), ["mine"]);
  assert.deepEqual(await run("b", { view: "history" }), ["history"]);
  tracker.invalidate("mine");
  assert.deepEqual(await run("b", { view: "mine" }), ["mine"]);
  assert.deepEqual(await run("b", { offline: true }), ["calendar"]);
});

test("drawers defer schedule changes without losing the pending refresh or inbox", async () => {
  const { run } = fixture();
  await run("a");
  assert.deepEqual(await run("b", { editing: true }), ["handovers", "reminders"]);
  assert.deepEqual(await run("b", { editing: true }), []);
  assert.deepEqual(await run("b"), ["context", "calendar"]);
  assert.deepEqual(await run("b"), []);
});

test("time alone expires pending handovers and updates the owner's list at a slot boundary", async () => {
  const { run } = fixture();
  await run("a");
  const clock = { serverTime: "08:30:00" };
  assert.deepEqual(await run("a", { view: "mine" }, clock), ["handovers", "reminders", "mine"]);
  assert.deepEqual(await run("a", { view: "mine" }, clock), []);
  assert.deepEqual(await run("a", { view: "handovers" }, { ...clock, serverDate: "2026-12-14" }), ["handovers", "reminders"]);
});

test("failed, busy and aborted reads stay pending, successful siblings are retained", async () => {
  const { run, refresh } = fixture();
  refresh.calendar = async () => { throw new Error("network"); };
  await assert.rejects(run("b"), /network/);
  let retries = 0;
  refresh.calendar = async () => { retries += 1; return retries > 1; };
  assert.deepEqual(await run("b"), []);
  const controller = new AbortController();
  refresh.calendar = async () => { controller.abort(); retries += 1; return true; };
  await run("b", { signal: controller.signal });
  refresh.calendar = async () => { retries += 1; return true; };
  await run("b");
  await run("b");
  assert.equal(retries, 3);
});

test("background requests carry account scope and cancellation, ordinary calendar requests stay active", async (t) => {
  const calls = [];
  t.mock.method(globalThis, "fetch", async (url, init) => {
    calls.push([url, init]);
    return Response.json({});
  });
  const options = { backgroundUser: "employee-a", signal: new AbortController().signal };
  const day = initial.serverDate;
  await Promise.all([
    api.getSync(options), api.getBootstrap(options), api.getReservations(day, day, options),
    api.getHistory({ month: day.slice(0, 7) }, options), api.getUpcoming(options),
    api.getHandoverRequests(options), api.getDueReminders(options),
  ]);
  assert.equal(calls.length, 7);
  for (const [url, init] of calls) {
    assert.ok(!url.includes(options.backgroundUser));
    assert.equal(init.headers["X-Background-User"], options.backgroundUser);
    assert.equal(init.signal, options.signal);
  }
  await api.getReservations(day);
  assert.equal(calls.at(-1)[1].headers["X-Background-User"], undefined);
});

test("polling coalesces in-flight probes, pauses on hide, resumes immediately and cleans up", async () => {
  const page = new EventTarget();
  const host = new EventTarget();
  let tick, cleared = false;
  Object.assign(host, {
    setInterval(fn, ms) { assert.equal(ms, 15000); tick = fn; return 4; },
    clearInterval(n) { assert.equal(n, 4); cleared = true; },
    setTimeout, clearTimeout,
  });
  const signals = [];
  const failures = [];
  const stop = startSchedulePolling({ page, host, onFailure: (e) => failures.push(e), check(signal) {
    signals.push(signal);
    return new Promise((_, reject) => signal.addEventListener("abort", () => reject(new Error("aborted"))));
  } });
  await tick();
  host.dispatchEvent(new Event("focus"));
  assert.equal(signals.length, 1);
  page.visibilityState = "hidden";
  page.dispatchEvent(new Event("visibilitychange"));
  await tick();
  assert.equal(signals.length, 1);
  assert.ok(signals[0].aborted);
  page.visibilityState = "visible";
  page.dispatchEvent(new Event("visibilitychange"));
  assert.equal(signals.length, 2);
  stop();
  host.dispatchEvent(new Event("online"));
  await tick();
  assert.equal(signals.length, 2);
  assert.ok(signals[1].aborted && cleared);
  assert.deepEqual(failures, []);
});
