import { test, expect } from '@playwright/test';
import { pathToFileURL } from 'url';
import path from 'path';

// demo файлыг file:// URL болгоно (зам дахь зай, кирилл үсгийг зөв кодлоно)
const pageUrl = (name: string) => pathToFileURL(path.resolve(__dirname, '..', name)).href;

// Аль хуудсыг шалгахаа орчны хувьсагчаар сольно:
//   DEMO=demo-v2.html npx playwright test
const DEMO = process.env.DEMO ?? 'demo-v1.html';

test(`id локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.locator('#loginBtn').click();
});

// Ажил 3: AI-ийн санал болгосон (self-healing) локатор — prompts/ajil3.md
// Үндэслэл: v2 DOM-д btn-primary класстай цорын ганц элемент; type="submit" баталгаажуулна.
test('self-healed locator (AI) — demo-v2.html', async ({ page }) => {
  await page.goto(pageUrl('demo-v2.html'));
  await page.locator('button.btn-primary').click();
});

// Ажил 3: семантик локатор — DEMO хувьсагчаар v1/v2 хоёуланд нь ажиллана
test(`семантик локатор getByRole — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.getByRole('button', { name: 'Нэвтрэх' }).click();
});
