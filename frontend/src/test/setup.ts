import "@testing-library/jest-dom/vitest";
import { cleanup } from "@testing-library/react";
import { afterEach, beforeEach } from "vitest";

import { fakeApi } from "./app";

// No test ever reaches a real network.
beforeEach(() => {
  fakeApi();
});

afterEach(() => {
  cleanup();
  localStorage.clear();
});
