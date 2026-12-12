import { CircleDetailStore } from "../src/circles/circle-detail-store";
import {
  circleId,
  createMockApi,
  makeDetail,
  makeDetailResponse,
  networkFailure,
  problemFailure,
} from "../test-support/circles";

const settle = () => new Promise((resolve) => setTimeout(resolve, 0));

async function loadedStore(failure: unknown) {
  const { api, getCircle } = createMockApi();
  const circle = makeDetail(1);
  getCircle.mockResolvedValueOnce(makeDetailResponse(circle)).mockRejectedValueOnce(failure);
  const store = new CircleDetailStore(api, circleId(1));

  store.start();
  await settle();
  expect(store.getSnapshot().circle).toEqual(circle);

  store.retry();
  await settle();

  return { store, circle };
}

describe("CircleDetailStore re-fetch after a successful load", () => {
  it("drops the stale Circle when the server confirms 404", async () => {
    const { store } = await loadedStore(problemFailure(404, "NOT_FOUND"));
    const snapshot = store.getSnapshot();

    expect(snapshot.circle).toBeNull();
    expect(snapshot.lastUpdatedAt).toBeNull();
    expect(snapshot.error?.failure).toMatchObject({ kind: "problem", httpStatus: 404 });
  });

  it.each([
    ["503", problemFailure(503, "SERVICE_UNAVAILABLE")],
    ["offline", networkFailure()],
  ])("keeps the last Circle on %s", async (_label, failure) => {
    const { store, circle } = await loadedStore(failure);
    const snapshot = store.getSnapshot();

    expect(snapshot.circle).toEqual(circle);
    expect(snapshot.lastUpdatedAt).not.toBeNull();
    expect(snapshot.error).not.toBeNull();
  });
});
