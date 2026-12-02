import { expect, type Page, test } from "@playwright/test";

const answers = (page: Page) => ({
  a: page.getByRole("button", { name: "A", exact: true }),
  b: page.getByRole("button", { name: "B", exact: true }),
  none: page.getByRole("button", { name: "Can't hear a difference" }),
});

test("a listener completes three Comparisons against the engine", async ({ page }) => {
  const requests: unknown[] = [];
  page.on("request", (req) => {
    if (req.url().endsWith("/v1/next")) requests.push(req.postDataJSON());
  });

  await page.goto("/");
  await page.getByRole("button", { name: "Start" }).click();
  const pad = page.getByTestId("pad");
  const buttons = answers(page);

  for (const [i, choose] of (["a", "none", "b"] as const).entries()) {
    await expect(page.getByTestId("comparison-number")).toHaveText(`Comparison ${i + 1}`);
    await expect(pad).toHaveAccessibleName(/^Playing A\./);
    await expect(page.getByTestId("heard-b")).toHaveText("Heard B");
    for (const button of Object.values(buttons)) await expect(button).toBeDisabled();

    await pad.click();
    await expect(pad).toHaveAccessibleName(/^Playing B\./);
    await expect(page.getByTestId("heard-b")).toHaveText("✓ Heard B");
    await buttons[choose].click();
  }

  await expect(page.getByTestId("comparison-number")).toHaveText("Comparison 4");
  expect(requests).toHaveLength(4);
  const last = requests.at(-1) as { history: { answer: string }[] };
  expect(last.history.map((h) => h.answer)).toEqual(["a", "inaudible", "b"]);
});

test("keyboard shortcuts toggle and answer", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Start" }).click();
  await expect(page.getByTestId("comparison-number")).toHaveText("Comparison 1");
  await page.keyboard.press("Space");
  await expect(page.getByTestId("pad")).toHaveAccessibleName(/^Playing B\./);
  await page.keyboard.press("2");
  await expect(page.getByTestId("comparison-number")).toHaveText("Comparison 2");
});

test("the screen fits a phone without horizontal scroll", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Start" }).click();
  await expect(page.getByTestId("pad")).toBeVisible();
  const overflow = await page.evaluate(
    () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
  );
  expect(overflow).toBe(0);
  await expect(page.getByRole("button", { name: "Can't hear a difference" })).toBeInViewport();
});

test("Space on the focused pad switches exactly once", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Start" }).click();
  const pad = page.getByTestId("pad");
  await pad.click();
  await expect(pad).toHaveAccessibleName(/^Playing B\./);
  await page.keyboard.press("Space");
  await expect(pad).toHaveAccessibleName(/^Playing A\./);
});

test("a scripted listener reaches the result screen", async ({ page }) => {
  test.setTimeout(120_000);
  await page.goto("/");
  await page.getByRole("button", { name: "Start" }).click();
  const pad = page.getByTestId("pad");
  const result = page.getByTestId("result");
  const preferA = page.getByRole("button", { name: "A", exact: true });

  const number = page.getByTestId("comparison-number");
  for (let i = 0; i < 30; i++) {
    await expect(number.filter({ hasText: `Comparison ${i + 1}` }).or(result)).toBeVisible();
    if (await result.isVisible()) break;
    await pad.click();
    await expect(preferA).toBeEnabled();
    await preferA.click();
  }

  await expect(result).toBeVisible();
  await expect(result.getByRole("heading")).toHaveText(
    /Your tuning has settled|maximum of 30 Comparisons/,
  );
  await expect(result.getByRole("row", { name: /Bass/ })).toBeVisible();
});
