import { unwrapItems } from "../../api.js";

const PAGE_SIZE = 50;
const MAX_BATCH_SIZE = 200;

function sectionFor(month, result, items, limit) {
  const [year, monthNumber] = month.split("-").map(Number);
  return {
    id: month,
    label: `${year}年${monthNumber}月`,
    items,
    limit,
    nextCursor: result.nextCursor || null,
    total: result.total ?? items.length,
  };
}

function mergeItems(items) {
  return [...new Map(items.map((booking) => [booking.id, booking])).values()];
}

export function createHistoryPager(getHistory, publish) {
  let generation = 0;
  let busy = false;
  let filters;
  let sections = [];

  async function load(query, { append = false, cursor = "", month = query.month } = {}) {
    const previous = sections.find((section) => section.id === month);
    if (append && (busy || query !== filters || (previous?.nextCursor || "") !== cursor)) return;
    const requestNumber = ++generation;
    busy = true;
    if (query !== filters) sections = [];
    filters = query;
    // 全量加载接管旧的追加请求时，两个加载标记必须同时切换。
    publish({ sections, loading: !append, loadingMore: append ? month : "" });
    try {
      const result = await getHistory({ ...query, month, pageSize: PAGE_SIZE, cursor });
      if (requestNumber !== generation) return;
      const items = unwrapItems(result);
      if (append && previous) {
        const next = sectionFor(month, result, mergeItems([...previous.items, ...items]), previous.limit + PAGE_SIZE);
        sections = sections.map((section) => section === previous ? next : section);
      } else {
        const next = sectionFor(month, result, items, PAGE_SIZE);
        sections = append ? [...sections, next] : [next];
      }
    } catch (error) {
      if (requestNumber === generation) throw error;
    } finally {
      if (requestNumber === generation) {
        busy = false;
        publish({ sections, loading: false, loadingMore: "" });
      }
    }
  }

  async function refresh({ backgroundUser, signal }) {
    if (busy || !filters || signal?.aborted) return false;
    const requestNumber = ++generation;
    const stale = () => signal?.aborted || requestNumber !== generation;
    const plan = sections.length ? sections : [{ id: filters.month, limit: PAGE_SIZE }];
    const refreshed = [];
    // 从每月第一页重新取游标，合并已展开的页，全部成功后再一次性替换。
    for (const { id: month, limit } of plan) {
      const items = [];
      let result;
      for (let remaining = limit; remaining > 0; remaining -= MAX_BATCH_SIZE) {
        result = await getHistory({
          ...filters, month, pageSize: Math.min(remaining, MAX_BATCH_SIZE), cursor: result?.nextCursor || "",
        }, { backgroundUser, signal });
        if (stale()) return false;
        items.push(...unwrapItems(result));
        if (!result.nextCursor) break;
      }
      refreshed.push(sectionFor(month, result, mergeItems(items), limit));
    }
    sections = refreshed;
    publish({ sections, loading: false, loadingMore: "" });
    return true;
  }

  return { load, refresh };
}
