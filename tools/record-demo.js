const path = require("path");
const { chromium } = require("playwright");

const outputDir = path.resolve(__dirname, "..", "demo-output");
const videoDir = path.join(outputDir, "raw-video");

const pauseMs = 500;
const frontend = "http://localhost:3000";
const api = "http://localhost:18010";

async function wait(ms = pauseMs) {
  await new Promise((resolve) => setTimeout(resolve, ms));
}

async function injectClickHalo(page) {
  await page.addStyleTag({
    content: `
      .demo-click-halo {
        position: fixed;
        width: 46px;
        height: 46px;
        border: 4px solid #f03e3e;
        border-radius: 999px;
        pointer-events: none;
        z-index: 2147483647;
        transform: translate(-50%, -50%) scale(0.6);
        animation: demo-click-pulse 520ms ease-out forwards;
        box-shadow: 0 0 0 8px rgba(240, 62, 62, 0.18);
      }
      @keyframes demo-click-pulse {
        0% { opacity: 1; transform: translate(-50%, -50%) scale(0.45); }
        70% { opacity: 1; transform: translate(-50%, -50%) scale(1); }
        100% { opacity: 0; transform: translate(-50%, -50%) scale(1.35); }
      }
    `,
  });
}

async function showClick(page, locator) {
  const box = await locator.boundingBox();
  if (!box) return;
  const x = box.x + box.width / 2;
  const y = box.y + box.height / 2;
  await page.evaluate(({ x, y }) => {
    const halo = document.createElement("div");
    halo.className = "demo-click-halo";
    halo.style.left = `${x}px`;
    halo.style.top = `${y}px`;
    document.body.appendChild(halo);
    window.setTimeout(() => halo.remove(), 650);
  }, { x, y });
  await wait(160);
}

async function demoClick(page, locator) {
  await locator.scrollIntoViewIfNeeded();
  await showClick(page, locator);
  await locator.click();
  await wait();
}

async function demoFill(page, locator, value) {
  await locator.scrollIntoViewIfNeeded();
  await showClick(page, locator);
  await locator.fill(value);
  await wait();
}

async function overlay(page, text) {
  await page.evaluate((message) => {
    let el = document.querySelector("#demo-caption");
    if (!el) {
      el = document.createElement("div");
      el.id = "demo-caption";
      el.style.position = "fixed";
      el.style.left = "24px";
      el.style.bottom = "24px";
      el.style.maxWidth = "620px";
      el.style.padding = "12px 16px";
      el.style.borderRadius = "8px";
      el.style.background = "rgba(23, 107, 135, 0.95)";
      el.style.color = "white";
      el.style.font = "700 18px Arial, sans-serif";
      el.style.zIndex = "2147483646";
      el.style.boxShadow = "0 10px 30px rgba(0,0,0,0.18)";
      el.style.pointerEvents = "none";
      document.body.appendChild(el);
    }
    el.textContent = message;
  }, text);
  await wait(900);
}

async function getUnits() {
  const response = await fetch(`${api}/units`);
  if (!response.ok) throw new Error(`Could not load units: ${response.status}`);
  return response.json();
}

async function main() {
  await require("fs/promises").mkdir(videoDir, { recursive: true });

  const browser = await chromium.launch({
    executablePath: "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
    headless: true,
  });
  const context = await browser.newContext({
    viewport: { width: 1366, height: 768 },
    recordVideo: { dir: videoDir, size: { width: 1366, height: 768 } },
  });
  const page = await context.newPage();

  await page.goto(frontend, { waitUntil: "networkidle" });
  await injectClickHalo(page);
  await overlay(page, "Makeflow demo: edge production units register themselves, then receive assigned jobs.");

  await demoClick(page, page.getByRole("link", { name: "Unit Dashboard" }));
  await page.waitForLoadState("networkidle");
  await injectClickHalo(page);
  await overlay(page, "The unit dashboard talks to a local Production Service, not directly to production tables in the central backend.");

  const units = await getUnits();
  const unitA = units.find((unit) => unit.name === "Production Unit A") || units.find((unit) => unit.production_public_url === "http://localhost:18101");
  if (!unitA) throw new Error("Production Unit A is not registered");

  await page.locator("#unitSelect").selectOption(String(unitA.id));
  await wait();
  await demoClick(page, page.getByRole("button", { name: "Send Heartbeat" }));
  await overlay(page, `Production Unit A is online with generated identity ${unitA.unit_code}.`);

  await demoClick(page, page.getByRole("link", { name: "Store" }));
  await page.waitForLoadState("networkidle");
  await injectClickHalo(page);
  await overlay(page, "A customer places a shirt order. The central Assignment Service will choose the nearest online capable unit.");

  await demoFill(page, page.locator("#customerName"), "Demo Customer");
  await demoFill(page, page.locator("#customerPhone"), "9999999999");
  await demoFill(page, page.locator("#deliveryAddress"), "Baner Road");
  await page.locator("#deliveryCity").selectOption("Pune");
  await wait();
  await page.locator("#productId").selectOption("1");
  await wait();
  await demoClick(page, page.getByRole("button", { name: "Place Order" }));
  await page.waitForFunction(() => document.querySelector("#orderResult")?.textContent?.includes("Order #"), null, { timeout: 10000 });
  await wait();

  const orderText = await page.locator("#orderResult").textContent();
  const orderId = orderText.match(/Order #(\d+)/)?.[1];
  if (!orderId) throw new Error(`Could not read order id from: ${orderText}`);
  await overlay(page, `Order #${orderId} was assigned and dispatched to the selected edge Production Service.`);

  await demoClick(page, page.getByRole("link", { name: "Unit Dashboard" }));
  await page.waitForLoadState("networkidle");
  await injectClickHalo(page);
  await page.locator("#unitSelect").selectOption(String(unitA.id));
  await wait();
  await demoClick(page, page.getByRole("button", { name: "Refresh" }));
  await overlay(page, "The local Production Service now has a production job in its own local store.");

  const jobCard = page.locator(".card", { hasText: `Order #${orderId}` });
  await jobCard.waitFor({ state: "visible", timeout: 10000 });
  await demoClick(page, jobCard.getByRole("button", { name: "Accept" }));
  await overlay(page, "The unit accepts locally; the Production Service syncs acceptance back to central Assignment Service.");

  await page.locator(`#status-${orderId}`).selectOption("in_production");
  await wait();
  await demoFill(page, page.locator(`#note-${orderId}`), "Cutting started at the unit");
  await demoClick(page, jobCard.getByRole("button", { name: "Send Update" }));
  await overlay(page, "A production update is recorded locally and synced to central order tracking.");

  await demoClick(page, page.getByRole("link", { name: "Track Order" }));
  await page.waitForLoadState("networkidle");
  await injectClickHalo(page);
  await demoFill(page, page.locator("#orderId"), orderId);
  await demoClick(page, page.getByRole("button", { name: "Track" }));
  await page.waitForSelector("#trackingResult >> text=Cutting started at the unit", { timeout: 10000 });
  await overlay(page, "The customer tracking page shows the synced production status.");

  await wait(1300);
  const video = page.video();
  await context.close();
  await browser.close();

  const videoPath = await video.path();
  const finalPath = path.join(outputDir, "makeflow-demo.webm");
  await require("fs/promises").copyFile(videoPath, finalPath);
  console.log(finalPath);
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
