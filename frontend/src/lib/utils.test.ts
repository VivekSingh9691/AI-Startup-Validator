import { describe, expect, it } from "vitest";
import { formatFundingStage, cn } from "@/lib/utils";

describe("utils", () => {
  it("formats funding stage labels", () => {
    expect(formatFundingStage("pre_seed")).toBe("Pre Seed");
    expect(formatFundingStage("series_a")).toBe("Series A");
  });

  it("merges class names", () => {
    expect(cn("px-2", false && "hidden", "py-1")).toBe("px-2 py-1");
  });
});
