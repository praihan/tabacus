// Reuse the ledger's rendered account versions. Python marks which facts changed.
function showEvidence(at) {
  const card = find("#replay .change:not([hidden]) .member-change");
  if (card.dataset.evidence === at.member) return;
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
    const plan = version("dl").querySelectorAll(group ? ".pay" : ".pay, .collect");
    return {
      plan: Array.from(plan, line => line.textContent).join("\n"),
      balance: version("summary strong").textContent,
    };
  }

  card.dataset.evidence = at.member;
  if (group) {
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
    const before = account(member, Math.max(0, at.position - 1));
    const now = account(member, at.position);
    if (before.plan || now.plan) {
      const changes = group ? card.dataset.changedSenders : card.dataset.changedPlans;
      field(group ? label(member) : "Suggested payment", before.plan || "None",
        now.plan || "None", changes.split(" ").includes(member));
    }
    if (group) continue;
    for (const share of card.querySelector("template").content.children) {
      if (share.dataset.members.split(" ").includes(member)) {
        field(share.textContent, share.dataset.before, share.dataset.now, true);
      }
    }
    field("Balance", before.balance, now.balance,
      card.dataset.changedBalances.split(" ").includes(member));
  }
}
