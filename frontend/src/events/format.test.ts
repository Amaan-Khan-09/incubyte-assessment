import { describe, expect, it } from "vitest";

import { toLocalInput } from "./format";

describe("toLocalInput", () => {
  it("writes a UTC instant as local date and time for a form field", () => {
    expect(toLocalInput("2030-12-31T20:05:00Z")).toBe("2031-01-01T01:35");
  });
});
