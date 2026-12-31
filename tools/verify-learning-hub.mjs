// Static verification for the learning hub.
// Usage: node tools/verify-learning-hub.mjs
import fs from "node:fs";
import path from "node:path";

const root = process.cwd();
const pages = [
  "index.html",
  "hub.html",
  "DSA_Ultimate_Index.html",
  "system_design.html",
  "cs_fundamentals.html",
  "behavioral.html",
  "ai_engineering.html",
  "ai_data.html",
  "cloud_aws_azure.html",
  "all_tech.html",
  "tech_ai.html",
  "tech_linux.html",
  "tech_git.html",
  "tech_docker_k8s.html",
  "tech_cicd.html",
  "tech_terraform.html",
  "tech_kafka.html",
  "tech_azure.html",
  "tech_gcp.html",
  "tech_spark.html",
  "tech_postgres.html",
  "tech_redis.html",
  "tech_java.html",
  "tech_fastapi.html",
  "tech_apis.html",
  "tech_observability.html",
  "tech_web.html",
  "tech_security.html",
  "tech_ml.html",
  "tech_data_science.html",
  "tech_data_eng.html",
  "interview_prep.html",
];

function listHtmlFiles(dir, out = []) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    if (entry.name === ".git" || entry.name === "node_modules") continue;
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) listHtmlFiles(full, out);
    else if (entry.isFile() && entry.name.endsWith(".html")) out.push(full);
  }
  return out;
}

function defaultOpenAccordions(html) {
  const issues = [];
  const watched = new Set(["resources-section", "learning-aid", "code-template"]);
  for (const match of html.matchAll(/class=(["'])(.*?)\1/gs)) {
    const classes = match[2].split(/\s+/).filter(Boolean);
    if (!classes.includes("open")) continue;
    if (classes.some((name) => watched.has(name))) issues.push(match[0].slice(0, 120));
  }
  if (/<details\b[^>]*\sopen(?:\s|=|>)/i.test(html)) issues.push("<details open>");
  return issues;
}

let failures = 0;
function check(name, ok, detail = "") {
  if (ok) {
    console.log(`  ok   ${name}`);
  } else {
    failures += 1;
    console.log(`  FAIL ${name}${detail ? ` — ${detail}` : ""}`);
  }
}

for (const file of pages) {
  const html = fs.readFileSync(path.join(root, file), "utf8");
  const isHub = file === "index.html";
  if (file === "hub.html") {
    // hub.html is a 442-byte redirect to index.html, not a copy of it.
    check("hub.html is a redirect to index.html", /http-equiv="refresh"|location\.replace/i.test(html) && html.includes("index.html"));
    continue;
  }
  console.log(`\n${file}`);
  check("no empty href", !html.includes('href=""'));
  check("no 'undefined' text", !/undefined/.test(html));
  check("no NaN", !/>NaN</.test(html));
  check("no default-open accordions", defaultOpenAccordions(html).length === 0);
  if (isHub) {
    // one card per generated site; read the expected number from the data the
    // generator wrote rather than hardcoding it (it was stuck at 8 for months)
    const expected = JSON.parse(fs.readFileSync(path.join(root, "learning-hub-data.json"), "utf8")).stats.domains;
    const cards = (html.match(/class="page-card"/g) || []).length;
    check(`one page card per site (${expected})`, cards === expected, `found ${cards}`);
  } else {
    // The static <nav class="site-nav"> was retired in Sep 2026: every page now gets
    // one navbar injected at runtime by assets/learning-hub-shared.js, which also sets
    // aria-current. So assert the wiring is present and no legacy nav came back.
    check("loads the shared script", html.includes('assets/learning-hub-shared.js'));
    check("loads the shared stylesheet", html.includes('assets/learning-hub-shared.css'));
    const legacy = (html.match(/<nav class="(?:site-nav|global-learning-nav)"/g) || []).length;
    check("no legacy static navbar", legacy === 0, `found ${legacy}`);
    const cids = [...html.matchAll(/data-cid=["']([^"']+)["']/g)].map((m) => m[1]);
    const dupes = cids.filter((c, i) => cids.indexOf(c) !== i);
    check("no duplicate data-cid", dupes.length === 0, [...new Set(dupes)].slice(0, 5).join(", "));
  }
}

const defaultOpenFiles = listHtmlFiles(root)
  .map((file) => [path.relative(root, file), fs.readFileSync(file, "utf8")])
  .map(([file, html]) => [file, defaultOpenAccordions(html)])
  .filter(([, issues]) => issues.length > 0);
check(
  "no default-open accordions anywhere",
  defaultOpenFiles.length === 0,
  defaultOpenFiles.slice(0, 8).map(([file]) => file).join(", ")
);

console.log("");
if (failures) {
  console.error(`Verification failed: ${failures} check(s).`);
  process.exit(1);
}
console.log("All verification checks passed.");
