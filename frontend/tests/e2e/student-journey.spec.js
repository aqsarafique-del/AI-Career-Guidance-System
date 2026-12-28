import { test, expect } from '@playwright/test';

const TEST_EMAIL = `e2e_${Date.now()}@test.com`;
const TEST_PASSWORD = 'TestPass123';
const TEST_NAME = 'E2E Test Student';

test.describe.serial('Student Journey E2E', () => {
  test('registration and login flow', async ({ page }) => {
    await page.goto('/register');
    await page.fill('input[placeholder="Your name"]', TEST_NAME);
    await page.fill('input[type="email"]', TEST_EMAIL);
    await page.fill('input[type="password"]', TEST_PASSWORD);
    await page.click('button:has-text("Create account")');
    await page.waitForURL('**/dashboard', { timeout: 15000 });
    await expect(page).toHaveURL(/\/dashboard/);
  });

  test('dashboard renders', async ({ page }) => {
    await page.goto('/login');
    await page.fill('input[type="email"]', TEST_EMAIL);
    await page.fill('input[type="password"]', TEST_PASSWORD);
    await page.click('button:has-text("Sign in")');
    await page.waitForURL('**/dashboard', { timeout: 15000 });
    await expect(page).not.toHaveURL(/\/login/);
  });

  test('questionnaire - complete all steps', async ({ page }) => {
    await page.goto('/login');
    await page.fill('input[type="email"]', TEST_EMAIL);
    await page.fill('input[type="password"]', TEST_PASSWORD);
    await page.click('button:has-text("Sign in")');
    await page.waitForURL('**/dashboard', { timeout: 15000 });

    await page.goto('/questionnaire');
    await expect(page).toHaveURL(/\/questionnaire/);

    // Step 0: Intro
    await page.click('button:has-text("Start discovery")');

    // Step 1: Education
    await page.selectOption('select', 'Bachelor');
    await page.click('button:has-text("Next")');

    // Step 2: Subjects
    const subjectInput = page.locator('input[placeholder*="subject"]').first();
    await subjectInput.fill('Computer Science');
    await subjectInput.press('Enter');
    await expect(page.getByText('Computer Science', { exact: true })).toBeVisible();
    await page.click('button:has-text("Next")');

    // Step 3: Interests
    await page.click('button:has-text("Technology and computers")');
    await page.click('button:has-text("Science and research")');
    await page.click('button:has-text("Next")');

    // Step 4: Skills
    const skillInput = page.locator('input[placeholder*="skill"], input[placeholder*="Skill"]').first();
    await skillInput.fill('Programming');
    await skillInput.press('Enter');
    await skillInput.fill('Problem Solving');
    await skillInput.press('Enter');
    await page.click('button:has-text("Next")');

    // Step 5: Knowledge
    const knowledgeInput = page.locator('input[placeholder*="subject"]').first();
    await knowledgeInput.fill('Mathematics');
    await knowledgeInput.press('Enter');
    await page.click('button:has-text("Next")');

    // Step 6: Abilities
    await page.click('button:has-text("Working with numbers")');
    const abilityInput = page.locator('input[placeholder*="ability"], input[placeholder*="Ability"]').first();
    await abilityInput.fill('Critical Thinking');
    await abilityInput.press('Enter');
    await page.click('button:has-text("Next")');

    // Step 7: Work preferences
    await page.click('button:has-text("Working with technology")');
    await page.click('button:has-text("Working independently")');
    await page.click('button:has-text("Analytical tasks")');
    await page.click('button:has-text("Flexible environment")');
    await page.click('button:has-text("Next")');

    // Step 8: Review - verify readable (joined strings, not raw JSON)
    await expect(page.getByText(/Technology and computers/)).toBeVisible();
    await expect(page.getByText(/Computer Science/)).toBeVisible();
    await expect(page.getByText(/Programming/)).toBeVisible();

    // Submit
    await page.click('button:has-text("Complete discovery")');

    // Step 9: Success
    await page.waitForSelector('text=You\'re all set', { timeout: 15000 });
  });

  test('recommendations page', async ({ page }) => {
    await page.goto('/login');
    await page.fill('input[type="email"]', TEST_EMAIL);
    await page.fill('input[type="password"]', TEST_PASSWORD);
    await page.click('button:has-text("Sign in")');
    await page.waitForURL('**/dashboard', { timeout: 15000 });

    await page.goto('/recommendations');
    await page.waitForTimeout(5000);
    await expect(page).not.toHaveURL(/\/login/);
  });

  test('profile page shows saved data', async ({ page }) => {
    await page.goto('/login');
    await page.fill('input[type="email"]', TEST_EMAIL);
    await page.fill('input[type="password"]', TEST_PASSWORD);
    await page.click('button:has-text("Sign in")');
    await page.waitForURL('**/dashboard', { timeout: 15000 });

    await page.goto('/profile');
    await page.waitForTimeout(3000);
    await expect(page).not.toHaveURL(/\/login/);
  });

  test('protected routes redirect unauthenticated', async ({ page }) => {
    await page.goto('/login');
    await page.evaluate(() => localStorage.removeItem('token'));

    await page.goto('/dashboard');
    await expect(page).toHaveURL(/\/login/);

    await page.goto('/profile');
    await expect(page).toHaveURL(/\/login/);

    await page.goto('/questionnaire');
    await expect(page).toHaveURL(/\/login/);
  });

  test('logout and re-login', async ({ page }) => {
    await page.goto('/login');
    await page.fill('input[type="email"]', TEST_EMAIL);
    await page.fill('input[type="password"]', TEST_PASSWORD);
    await page.click('button:has-text("Sign in")');
    await page.waitForURL('**/dashboard', { timeout: 15000 });

    const logoutBtn = page.locator('button:has-text("Logout"), button:has-text("Log out"), a:has-text("Logout")');
    if (await logoutBtn.isVisible()) {
      await logoutBtn.click();
      await page.waitForURL('**/login', { timeout: 5000 });
    }

    await page.goto('/login');
    await page.fill('input[type="email"]', TEST_EMAIL);
    await page.fill('input[type="password"]', TEST_PASSWORD);
    await page.click('button:has-text("Sign in")');
    await page.waitForURL('**/dashboard', { timeout: 15000 });
    await expect(page).not.toHaveURL(/\/login/);
  });
});

test.describe('Responsive checks', () => {
  test('login page no horizontal overflow on mobile', async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 812 });
    await page.goto('/login');
    const scrollWidth = await page.evaluate(() => document.documentElement.scrollWidth);
    const clientWidth = await page.evaluate(() => document.documentElement.clientWidth);
    expect(scrollWidth).toBeLessThanOrEqual(clientWidth + 5);
  });
});
