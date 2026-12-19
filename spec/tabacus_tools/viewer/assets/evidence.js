// Reuse the ledger's rendered account versions. Python marks which facts changed.
function showHeader(details, lines) {
  const header = find(".app-facts");
  header.querySelector("dt").textContent = details.dataset.label;
  header.querySelector(".app-amount").textContent = details.dataset.amount;
  header.querySelector(".app-plan dt").textContent =
    lines.length === 1 ? "Suggested payment" : "Suggested payments";
  header.querySelector(".app-plan dd").textContent = lines.join("\n") || "None";
}

function showEvidence(at) {
  const card = find("#replay .change:not([hidden]) .member-change");
  const heading = card.querySelector(".proof-heading");
  const fields = card.querySelector(".proof-fields");
  const label = member => find(`.app-user[data-for="${member}"]`).textContent;
  const group = at.member === "group";
  const template = find("#field").content;
  fields.replaceChildren();

  function field(title, before, now, changed) {
    const row = template.cloneNode(true);
    row.querySelector(".field-label").textContent = title;
    row.querySelector("strong").textContent = now;
    if (changed) {
      row.querySelector("del").textContent = before;
      row.querySelector("strong").classList.add("fresh");
    } else {
      row.querySelectorAll("del, .only-read, .toward").forEach(node => node.remove());
    }
    if (changed || !at.position) row.querySelector(".same").remove();
    fields.append(row);
  }

  function account(member, position) {
    const row = find(`[data-account="${member}"]`);
    const version = selector => Array.from(row.querySelectorAll(selector))
      .find(item => isVisible(item.dataset, { position }));
    const details = version("dl");
    const lines = Array.from(details.querySelectorAll(group ? ".pay" : ".pay, .collect"),
      line => line.textContent);
    return {
      details, lines, plan: lines.join("\n"),
      balance: version("summary strong").textContent,
    };
  }

  if (group) {
    const facts = find("#group-facts").content.children[at.position];
    showHeader(facts, Array.from(facts.children, line => line.textContent));
    heading.textContent = at.position ? "Group suggestions" : "Starting balances";
    if (!card.dataset.senders) {
      fields.textContent = "No payments suggested";
      return;
    }
  } else {
    const avatar = find(`.people [data-member="${at.member}"] .avatar`);
    const who = label(at.member);
    heading.replaceChildren(avatar.cloneNode(true),
      at.position ? `What changed for ${who}?` : `${who}’s balance`);
  }
  for (const member of group ? card.dataset.senders.split(" ") : [at.member]) {
    const now = account(member, at.position);
    const before = at.position ? account(member, at.position - 1) : now;
    if (before.plan || now.plan) {
      const changes = group ? card.dataset.changedSenders : card.dataset.changedPlans;
      field(group ? label(member) : "Suggested payment", before.plan || "None",
        now.plan || "None", changes.split(" ").includes(member));
    }
    if (group) continue;
    showHeader(now.details, now.lines);
    for (const share of card.querySelector("template").content.children) {
      if (share.dataset.members.split(" ").includes(member)) {
        field(share.textContent, share.dataset.before, share.dataset.now, true);
      }
    }
    field("Balance", before.balance, now.balance,
      card.dataset.changedBalances.split(" ").includes(member));
  }
}
