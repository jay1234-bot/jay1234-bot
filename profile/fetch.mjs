#!/usr/bin/env node
// profile/fetch.mjs
// Reads public GitHub data via the GraphQL API using GITHUB_TOKEN and saves it to
// profile/data/github.json. With no token, prints a message and exits WITHOUT an error
// (so the render step can fall back to sample data, e.g. when previewing locally).
import { writeFile, mkdir } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { readFileSync } from "node:fs";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const config = JSON.parse(readFileSync(path.join(__dirname, "config.json"), "utf8"));
const USERNAME = config.github.username;
const TOKEN = process.env.GITHUB_TOKEN;

if (!TOKEN) {
  console.log("No GITHUB_TOKEN set — skipping GitHub data fetch. render.mjs will use sample data instead.");
  process.exit(0);
}

const QUERY = `
query($login: String!) {
  user(login: $login) {
    login
    followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes {
        name
        description
        stargazerCount
        primaryLanguage { name color }
        languages(first: 10, orderBy: { field: SIZE, direction: DESC }) {
          edges { size node { name color } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays { date contributionCount }
        }
      }
    }
  }
}`;

async function main() {
  const res = await fetch("https://api.github.com/graphql", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `bearer ${TOKEN}`,
      "User-Agent": `${USERNAME}-profile-readme`,
    },
    body: JSON.stringify({ query: QUERY, variables: { login: USERNAME } }),
  });

  if (!res.ok) {
    const body = await res.text().catch(() => "");
    console.log(`GitHub API request failed (${res.status}). Falling back to sample data. ${body.slice(0, 300)}`);
    process.exit(0);
  }

  const json = await res.json();
  if (json.errors) {
    console.log("GitHub API returned errors — falling back to sample data:", JSON.stringify(json.errors).slice(0, 500));
    process.exit(0);
  }

  const user = json.data.user;
  if (!user) {
    console.log(`User ${USERNAME} not found — falling back to sample data.`);
    process.exit(0);
  }

  const repos = user.repositories.nodes;
  const stars = repos.reduce((s, r) => s + (r.stargazerCount || 0), 0);

  // Aggregate language bytes across all repos into percentages.
  const langBytes = new Map();
  for (const r of repos) {
    for (const e of r.languages?.edges || []) {
      const name = e.node.name;
      langBytes.set(name, (langBytes.get(name) || 0) + e.size);
    }
  }
  const totalBytes = [...langBytes.values()].reduce((a, b) => a + b, 0) || 1;
  const languages = [...langBytes.entries()]
    .sort((a, b) => b[1] - a[1])
    .slice(0, 8)
    .map(([name, size]) => ({ name, percent: Math.round((size / totalBytes) * 1000) / 10 }));

  // Flatten the contribution calendar into a chronological day array.
  const days = user.contributionsCollection.contributionCalendar.weeks
    .flatMap(w => w.contributionDays)
    .map(d => ({ date: d.date, count: d.contributionCount }));
  const maxCount = Math.max(1, ...days.map(d => d.count));
  const calendar = days.map(d => ({
    date: d.date,
    count: d.count,
    level: d.count === 0 ? 0 : Math.max(1, Math.min(4, Math.ceil((d.count / maxCount) * 4))),
  }));

  const out = {
    fetchedAt: new Date().toISOString(),
    login: user.login,
    followers: user.followers.totalCount,
    stats: {
      commits: user.contributionsCollection.totalCommitContributions,
      pullRequests: user.contributionsCollection.totalPullRequestContributions,
      issues: user.contributionsCollection.totalIssueContributions,
      stars,
      repos: user.repositories.totalCount,
    },
    languages,
    calendar,
    totalContributions: user.contributionsCollection.contributionCalendar.totalContributions,
  };

  await mkdir(path.join(__dirname, "data"), { recursive: true });
  await writeFile(path.join(__dirname, "data", "github.json"), JSON.stringify(out, null, 2));
  console.log(`Saved GitHub data to profile/data/github.json (${repos.length} repos, ${languages.length} languages).`);
}

main().catch(err => {
  console.log("Unexpected error fetching GitHub data — falling back to sample data:", err.message);
  process.exit(0);
});
