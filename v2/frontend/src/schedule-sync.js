import { useEffect, useEffectEvent } from "react";
import { api, ApiError } from "./api.js";
import { projectServerClock } from "./domain.js";

// No write is needed for a handover to expire or for a booking to end.
// Both boundaries fall on the server's half-hour grid.
function slot({ serverDate, serverTime }) {
  return serverDate + "T" + serverTime.slice(0, 3) + (Number(serverTime.slice(3, 5)) < 30 ? "00" : "30");
}

export function createScheduleTracker(initial) {
  const applied = new Map();
  const baseline = initial.syncRevision;
  if (baseline) {
    for (const key of ["calendar", "mine", "history"]) {
      applied.set(key, baseline + slot(initial));
    }
    applied.set("context", baseline);
    applied.set("reminders", baseline + slot(initial));
  }

  async function synchronize(snapshot, { view, editing, offline, signal }, refresh) {
    const revision = snapshot.revision;
    const timed = revision + slot(snapshot);
    const jobs = [];
    function enqueue(key, stamp, force = false) {
      if (!force && applied.get(key) === stamp) return;
      jobs.push(async () => {
        if (await refresh[key]() && !signal.aborted) applied.set(key, stamp);
      });
    }
    // The badge and the modal stay current on every authenticated page.
    enqueue("handovers", timed);
    enqueue("reminders", timed);
    if (!editing) {
      if (view === "calendar" || view === "mine") enqueue("context", revision);
      if (["calendar", "mine", "history"].includes(view)) {
        enqueue(view, timed, offline && view === "calendar");
      }
    }
    const results = await Promise.allSettled(jobs.map((job) => job()));
    const errors = results.filter((r) => r.status === "rejected").map((r) => r.reason);
    if (errors.length) throw errors.find((e) => e.status === 401 || e.code === "SYSTEM_RECOVERY_REQUIRED") || errors[0];
  }
  return { synchronize, invalidate: (view) => applied.delete(view) };
}

export function startSchedulePolling({ check, onFailure, page = document, host = window }) {
  let active = null;
  let stopped = false;
  const poll = async () => {
    if (stopped || active || page.visibilityState === "hidden") return;
    const controller = new AbortController();
    active = controller;
    const timeout = host.setTimeout(() => controller.abort(), 12000);
    try {
      await check(controller.signal);
    } catch (error) {
      if (!stopped && active === controller) {
        onFailure(controller.signal.aborted ? new ApiError() : error);
      }
    } finally {
      host.clearTimeout(timeout);
      if (active === controller) active = null;
    }
  };
  function cancel() {
    active?.abort();
    active = null;
  }
  function onVisibility() {
    if (page.visibilityState === "hidden") cancel();
    else void poll();
  }
  page.addEventListener("visibilitychange", onVisibility);
  host.addEventListener("online", poll);
  host.addEventListener("focus", poll);
  const timer = host.setInterval(poll, 15000);
  void poll();
  return () => {
    stopped = true;
    cancel();
    host.clearInterval(timer);
    host.removeEventListener("online", poll);
    host.removeEventListener("focus", poll);
    page.removeEventListener("visibilitychange", onVisibility);
  };
}

export function useScheduleSync({ tracker, userId, view, day, editing, expired, onSnapshot, onFailure }) {
  const apply = useEffectEvent((snapshot, options) => onSnapshot(snapshot, options, tracker.synchronize));
  const failed = useEffectEvent(onFailure);
  // Restart on navigation or drawer changes. Aborting the old read prevents a
  // stale date, account or form context from receiving its response.
  useEffect(() => {
    if (!userId || expired) return undefined;
    return startSchedulePolling({
      check: async (signal) => {
        const options = { signal, backgroundUser: userId };
        const snapshot = await api.getSync(options);
        if (signal.aborted) return;
        if (snapshot.userId !== userId) throw new ApiError({ status: 401, code: "SESSION_REQUIRED" });
        if (!snapshot.revision || typeof snapshot.revision !== "string") throw new ApiError({ code: "INVALID_RESPONSE" });
        projectServerClock({ ...snapshot, receivedAt: 0 }, 0);
        await apply(snapshot, options);
      },
      onFailure: (error) => failed(error),
    });
  }, [userId, expired, view, day, editing]);
}
