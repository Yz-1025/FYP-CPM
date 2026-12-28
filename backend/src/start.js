import { spawn } from "child_process";
import path from "path";
import { fileURLToPath } from "url";

const backendDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const python =
  process.env.OCR_PYTHON || (process.platform === "win32" ? "python" : "python3");
const ocrHealth = (process.env.OCR_URL || "http://127.0.0.1:5055/ocr").replace(
  /\/ocr\/?$/,
  "/health"
);

function startOcr() {
  const child = spawn(python, ["ocr_server.py"], {
    cwd: backendDir,
    stdio: "inherit",
    env: process.env,
  });
  child.on("exit", (code, signal) => {
    console.error(`[ocr] exited code=${code} signal=${signal || ""}`);
  });
  child.on("error", (err) => {
    console.error("[ocr] failed to start:", err.message);
  });
}

async function waitForOcr() {
  for (let attempt = 0; attempt < 90; attempt += 1) {
    try {
      const res = await fetch(ocrHealth);
      if (res.ok) {
        console.log("[ocr] ready");
        return true;
      }
    } catch {
      // OCR is still starting.
    }
    await new Promise((resolve) => setTimeout(resolve, 1000));
  }
  console.error("[ocr] health check timed out; image search may be unavailable");
  return false;
}

if (process.env.OCR_DISABLED !== "1") {
  startOcr();
  await waitForOcr();
}

await import("./index.js");
