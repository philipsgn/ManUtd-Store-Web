import { existsSync } from 'node:fs';
import { mkdir, writeFile } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const rootDir = resolve(__dirname, '..');
const liveDir = resolve(rootDir, 'src', 'data', 'live');
const dryRun = process.argv.includes('--dry-run');

const FOOTBALL_DATA_TEAM_ID = 66;
const FOOTBALL_DATA_MATCHES_URL = `https://api.football-data.org/v4/teams/${FOOTBALL_DATA_TEAM_ID}/matches?limit=8`;
const FOOTBALL_DATA_STANDINGS_URL =
  'https://api.football-data.org/v4/competitions/PL/standings';
const BBC_RSS_URL =
  'https://feeds.bbci.co.uk/sport/football/teams/manchester-united/rss.xml';

function decodeXmlEntities(text) {
  return text
    .replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, '$1')
    .replace(/&amp;/g, '&')
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&quot;/g, '"')
    .replace(/&#39;|&apos;/g, "'")
    .replace(/<[^>]+>/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

function extractTag(block, tagName) {
  const re = new RegExp(`<${tagName}(?:\\s[^>]*)?>([\\s\\S]*?)</${tagName}>`, 'i');
  const match = block.match(re);
  return match ? decodeXmlEntities(match[1]) : '';
}

function parseRssItems(xmlText, limit = 8) {
  const items = [];
  const itemRegex = /<item\b[^>]*>([\s\S]*?)<\/item>/gi;
  let match;
  while ((match = itemRegex.exec(xmlText)) !== null && items.length < limit) {
    const block = match[1];
    const title = extractTag(block, 'title');
    const summary = extractTag(block, 'description') || title;
    const rawLink = extractTag(block, 'link');
    const pubDate = extractTag(block, 'pubDate') || new Date().toISOString();
    const sourceUrl = /^https?:\/\//i.test(rawLink)
      ? rawLink
      : 'https://www.bbc.com/sport/football/teams/manchester-united';

    if (title) {
      items.push({
        id: `rss-${items.length + 1}`,
        title,
        summary,
        publishedAt: pubDate,
        source: 'BBC Sport RSS',
        sourceUrl,
        verify: false,
      });
    }
  }
  return items;
}

async function writeJsonIfNotDryRun(filename, payload) {
  const outPath = resolve(liveDir, filename);
  if (dryRun) {
    console.log(`[sync-matchday] --dry-run OK for ${filename} (${outPath})`);
    return;
  }
  await mkdir(dirname(outPath), { recursive: true });
  await writeFile(outPath, `${JSON.stringify(payload, null, 2)}\n`, 'utf-8');
  console.log(`[sync-matchday] Updated ${filename}`);
}

async function syncFootballData() {
  const apiKey = process.env.FOOTBALL_DATA_API_KEY?.trim();
  if (!apiKey) {
    console.log(
      '[sync-matchday] FOOTBALL_DATA_API_KEY is not set; keeping existing static fixtures & standings fallback.',
    );
    return;
  }

  const headers = { 'X-Auth-Token': apiKey };

  try {
    const res = await fetch(FOOTBALL_DATA_MATCHES_URL, {
      headers,
      signal: AbortSignal.timeout(10000),
    });
    if (!res.ok) {
      throw new Error(`HTTP ${res.status}`);
    }
    const data = await res.json();
    const matches = Array.isArray(data.matches) ? data.matches.slice(0, 8) : [];
    if (matches.length > 0) {
      const payload = {
        updatedAt: new Date().toISOString(),
        source: 'football-data.org v4',
        isFallback: false,
        verify: false,
        items: matches.map((m) => ({
          id: `fd-${m.id ?? Math.random().toString(36).slice(2, 8)}`,
          utcDate: m.utcDate ?? new Date().toISOString(),
          status:
            m.status === 'FINISHED' ||
            m.status === 'IN_PLAY' ||
            m.status === 'POSTPONED' ||
            m.status === 'TIMED'
              ? m.status
              : 'SCHEDULED',
          competition: m.competition?.name ?? 'Competition',
          homeTeam: m.homeTeam?.shortName || m.homeTeam?.name || 'Home',
          awayTeam: m.awayTeam?.shortName || m.awayTeam?.name || 'Away',
          homeScore:
            typeof m.score?.fullTime?.home === 'number' ? m.score.fullTime.home : null,
          awayScore:
            typeof m.score?.fullTime?.away === 'number' ? m.score.fullTime.away : null,
          venue: m.venue ?? 'Stadium',
          sourceUrl: 'https://www.football-data.org/',
        })),
      };
      await writeJsonIfNotDryRun('fixtures.json', payload);
    }
  } catch (err) {
    console.warn(
      `[sync-matchday] Matches fetch skipped (keeping fallback): ${
        err instanceof Error ? err.message : String(err)
      }`,
    );
  }

  try {
    const res = await fetch(FOOTBALL_DATA_STANDINGS_URL, {
      headers,
      signal: AbortSignal.timeout(10000),
    });
    if (!res.ok) {
      throw new Error(`HTTP ${res.status}`);
    }
    const data = await res.json();
    const totalStanding = Array.isArray(data.standings)
      ? data.standings.find((s) => s.type === 'TOTAL') ?? data.standings[0]
      : null;
    const rows = Array.isArray(totalStanding?.table) ? totalStanding.table.slice(0, 10) : [];
    if (rows.length > 0) {
      const payload = {
        updatedAt: new Date().toISOString(),
        competition: data.competition?.name ?? 'Premier League',
        season: data.season?.startDate
          ? `${String(data.season.startDate).slice(0, 4)}-${String(data.season.endDate ?? '').slice(2, 4)}`
          : 'Current',
        source: 'football-data.org v4',
        sourceUrl: 'https://www.premierleague.com/tables',
        isFallback: false,
        verify: false,
        table: rows.map((r) => {
          const teamName = r.team?.shortName || r.team?.name || 'Team';
          return {
            position: Number(r.position) || 1,
            team: teamName,
            played: Number(r.playedGames) || 0,
            won: Number(r.won) || 0,
            draw: Number(r.draw) || 0,
            lost: Number(r.lost) || 0,
            goalDifference: Number(r.goalDifference) || 0,
            points: Number(r.points) || 0,
            isFocusClub:
              r.team?.id === FOOTBALL_DATA_TEAM_ID || /manchester united/i.test(teamName),
          };
        }),
      };
      await writeJsonIfNotDryRun('standings.json', payload);
    }
  } catch (err) {
    console.warn(
      `[sync-matchday] Standings fetch skipped (keeping fallback): ${
        err instanceof Error ? err.message : String(err)
      }`,
    );
  }
}

async function syncNewsRss() {
  if (dryRun && !process.env.FORCE_NETWORK_DRY_RUN) {
    console.log('[sync-matchday] --dry-run skipped external RSS request; fallback news.json preserved.');
    return;
  }

  try {
    const res = await fetch(BBC_RSS_URL, {
      signal: AbortSignal.timeout(10000),
      headers: { 'User-Agent': 'OldTraffordFanHub-Sync/1.0' },
    });
    if (!res.ok) {
      throw new Error(`HTTP ${res.status}`);
    }
    const xmlText = await res.text();
    const items = parseRssItems(xmlText, 8);
    if (items.length > 0) {
      await writeJsonIfNotDryRun('news.json', {
        updatedAt: new Date().toISOString(),
        source: 'BBC Sport Manchester United RSS',
        isFallback: false,
        items,
      });
    }
  } catch (err) {
    console.warn(
      `[sync-matchday] RSS fetch skipped (keeping fallback): ${
        err instanceof Error ? err.message : String(err)
      }`,
    );
  }
}

async function main() {
  for (const file of ['fixtures.json', 'standings.json', 'news.json']) {
    if (!existsSync(resolve(liveDir, file))) {
      console.error(`[sync-matchday] Missing seed file: src/data/live/${file}`);
      process.exitCode = 1;
      return;
    }
  }

  await syncFootballData();
  await syncNewsRss();
  console.log('[sync-matchday] Completed safely.');
}

await main();
