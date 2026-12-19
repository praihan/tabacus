/**
 * DataviewJS view for ../glossary.md. See writing.md#terminology.
 *
 * Obsidian identifies the Markdown blocks. Within each block, the vault's
 * one-sentence-per-line convention lets us quote a definition by line.
 * Tables use the whole row so the excerpt keeps its context.
 */
function capitalize(text) {
    return text[0].toUpperCase() + text.slice(1);
}

function definedTerms(line) {
    // A fully bold line highlights a consequence. Inline code can show literal **markers**.
    if (/^\*\*[^*]+\*\*$/.test(line)) return [];

    const prose = line.replace(/`[^`]*`/g, "");
    return Array.from(prose.matchAll(/\*\*([^*]+)\*\*/g), match => match[1]);
}

function tableCells(row) {
    // Definition tables use outer pipes and no pipes inside cells.
    return row.trim().slice(1, -1).split("|").map(cell => cell.trim());
}

function tableExcerpt(header, row, term) {
    const [label, meaning, ...constraints] = tableCells(row);
    const parts = [];

    // Omit a repeated term like "Final cost". Keep a condition like "Zero balance".
    if (label !== `**${term}**`) {
        const [column] = tableCells(header);
        parts.push(`*${label} ${column.toLowerCase()}*`);
    }
    parts.push(meaning);
    for (const constraint of constraints) {
        parts.push(`*${constraint}*`);
    }
    return parts.join(" · ");
}

function cleanExcerpt(markdown) {
    // The other columns already show the bold term and link to the source.
    return markdown.replaceAll("**", "").replace(/\[([^\]]+)\]\([^)]+\)/g, "$1");
}

async function readTopic(file) {
    const lines = (await dv.io.load(file.path)).split(/\r?\n/);
    const { sections } = dv.app.metadataCache.getCache(file.path);
    const topic = capitalize(file.name);
    const entries = [];

    // Link introductory definitions to the topic, then use the latest H2 or deeper heading.
    let sourceLink = dv.fileLink(file.path, false, topic);
    for (const { type, position } of sections) {
        const firstLine = position.start.line;
        if (type === "heading" && lines[firstLine].startsWith("##")) {
            const heading = lines[firstLine].replace(/^#+\s+/, "").trim();
            sourceLink = dv.sectionLink(file.path, heading, false, `${topic} · ${heading}`);
        }

        // Skip properties, callouts, code blocks and diagrams.
        if (!["paragraph", "list", "table"].includes(type)) continue;

        for (let lineNumber = firstLine; lineNumber <= position.end.line; lineNumber++) {
            const line = lines[lineNumber].trim().replace(/^(?:[-*+]|\d+\.)\s+/, "");
            for (const term of definedTerms(line)) {
                const excerpt = type === "table" ? tableExcerpt(lines[firstLine], line, term) : line;
                entries.push({ name: capitalize(term), excerpt: cleanExcerpt(excerpt), sourceLink });
            }
        }
    }
    return entries;
}

const topics = dv.pages().where(page => page.scope !== undefined);
const entries = [];
for (const { file } of topics) {
    const topicEntries = await readTopic(file);
    entries.push(...topicEntries);
}

// Count each term once, but keep every definition so authors can compare sources.
const seenTerms = new Set();
const duplicateTerms = new Set();
for (const { name } of entries) {
    const key = name.toLowerCase();
    if (seenTerms.has(key)) duplicateTerms.add(name);
    seenTerms.add(key);
}

entries.sort((a, b) => a.name.localeCompare(b.name, "en", { sensitivity: "base" }));
dv.paragraph(`${seenTerms.size} terms across ${topics.length} topics.`);
if (duplicateTerms.size) {
    dv.paragraph(`**Duplicate definitions** · ${[...duplicateTerms].join(", ")}`);
}
dv.table(
    ["Term", "Definition excerpt", "Defined in"],
    entries.map(({ name, excerpt, sourceLink }) => [`**${name}**`, excerpt, sourceLink])
);
