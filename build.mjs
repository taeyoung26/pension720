// app.html을 비밀번호로 암호화해 index.html(잠금 화면)을 만든다.
// 사용법: PASSWORD=... node build.mjs
import { readFileSync, writeFileSync } from "node:fs";
import { webcrypto as crypto } from "node:crypto";

const ITER = 250000;
const pw = process.env.PASSWORD;
if (!pw) { console.error("PASSWORD 환경 변수를 넣어 주세요."); process.exit(1); }

const html = readFileSync(new URL("./app.html", import.meta.url), "utf8");
const salt = crypto.getRandomValues(new Uint8Array(16));
const iv = crypto.getRandomValues(new Uint8Array(12));
const base = await crypto.subtle.importKey("raw", new TextEncoder().encode(pw), "PBKDF2", false, ["deriveKey"]);
const key = await crypto.subtle.deriveKey({ name: "PBKDF2", salt, iterations: ITER, hash: "SHA-256" },
  base, { name: "AES-GCM", length: 256 }, false, ["encrypt"]);
const enc = new Uint8Array(await crypto.subtle.encrypt({ name: "AES-GCM", iv }, key, new TextEncoder().encode(html)));
const blob = Buffer.concat([salt, iv, enc]).toString("base64");

const gate = readFileSync(new URL("./gate.html", import.meta.url), "utf8")
  .replace("__PAYLOAD__", blob).replace("__ITER__", String(ITER));
writeFileSync(new URL("./index.html", import.meta.url), gate);
console.log(`index.html 생성 (${Math.round(gate.length / 1024)} KB)`);
