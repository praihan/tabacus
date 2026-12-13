/**
 * Project every incoming and outgoing suggestion for one person. The plan is
 * an observation, never an instruction to mutate a balance. Order still
 * matters in the inspector, but reordering alone is not a new counterparty.
 */
function memberPlan(state, id) {
  return state.suggestions.filter(t => involves(t, id)).map(transfer => {
    const sending = String(transfer.sender.id) === id;
    const other = sending ? transfer.recipient : transfer.sender;
    const amount = money(transfer.amount);
    return {
      other,
      sending,
      instruction: sending ? `Pay ${other.name} ${amount}` : `Collect ${amount} from ${other.name}`,
    };
  });
}

function partnersChanged(before, state, id) {
  function routes(snapshot) {
    return memberPlan(snapshot, id)
      .map(t => `${t.sending ? "to" : "from"} ${t.other.id}`)
      .sort();
  }
  const old = routes(before);
  const now = routes(state);
  if (!old.length || !now.length) return false;
  return old.length !== now.length || old.some((route, index) => route !== now[index]);
}

/**
 * A guided event can explicitly name the person to watch. For an unguided
 * event prefer an unchanged debt whose recipient switched, then a changed
 * debt, then a changed credit. This affects presentation only.
 */
function affectedMember({ before, state }, preferred = "") {
  const ids = Object.keys(state.members);
  if (preferred && Object.hasOwn(state.members, preferred)) return preferred;
  const changed = id => before.balances[id] !== state.balances[id];
  const debtor = id => state.balances[id] < 0 || before.balances[id] < 0;
  const switched = id => partnersChanged(before, state, id);
  return ids.find(id => debtor(id) && !changed(id) && switched(id))
    ?? ids.find(id => debtor(id) && switched(id))
    ?? ids.find(id => debtor(id) && changed(id))
    ?? ids.find(changed)
    ?? ids.find(switched)
    ?? ids[0]
    ?? "";
}

function balanceSentence(state, id) {
  const name = state.members[id];
  const balance = state.balances[id];
  if (!balance) return `${name} is settled`;
  return `${name} ${balanceLabel(balance).toLowerCase()}`;
}

/**
 * Compare actual posted shares, including a participant entering or leaving
 * an agreement. Never derive an allocation from the displayed percentages.
 */
function shareChanges({ before, state }, id) {
  const rows = [];
  for (const [key, expense] of Object.entries(state.expenses)) {
    if (!Object.hasOwn(before.expenses, key)) continue;
    const old = before.expenses[key].shares[id] ?? 0;
    const now = expense.shares[id] ?? 0;
    if (old === now) continue;
    const label = readable(key);
    rows.push(`${state.members[id]}’s share of ${label} went from ${money(old)} to ${money(now)}`);
  }
  return rows;
}

function unchangedMessage(event) {
  if (event.observation.kind === "Rejected") return event.observation.reason;
  return "Casebook expected a rejection. The accepted trial was never committed.";
}

/** Keep the comparison about the event even when the reader browses another member. */
function describeChange(stop, id) {
  const { event, before, state } = stop;
  if (!event) return ["Starting balances", "No entries have been recorded in this Circle."];
  if (!applied(event)) {
    const status = event.observation.kind === "Rejected" ? "Edit rejected" : "Trial only";
    return [`${status}. The ledger is unchanged.`, unchangedMessage(event)];
  }

  const title = eventTitle(stop);
  if (!id) return [title, ""];
  const { action } = recordedAction(event);
  const name = state.members[id];
  const old = before.balances[id];
  const now = state.balances[id];
  const changed = shareChanges(stop, id);
  const balance = balanceSentence(state, id);
  const switched = partnersChanged(before, state, id);

  if (switched && old === now) {
    const subject = now < 0 ? "suggested recipient" : "suggested payer";
    const position = now < 0 ? `owes ${money(-now)}` : `can collect ${money(now)}`;
    return [`${name}’s ${subject} changed.`, `${title}. ${name} still ${position}.`];
  }
  if (changed.length) {
    const heading = old === 0 && now < 0
      ? `${name} went from settled to owing ${money(-now)}.`
      : `${balance} after the update.`;
    const paid = memberBreakdown(state, id).sent;
    const credit = paid && paid === memberBreakdown(before, id).sent
      ? ` The ${money(paid)} already sent still counts.` : "";
    return [heading, `${changed.join(". ")}.${credit}`];
  }
  if (Object.values(state.balances).every(n => n === 0) && old !== now) {
    return ["Everyone is settled.", `${title}. No further payments are suggested.`];
  }
  if (old === now) {
    const detail = now === 0 ? `${name} is still settled.` : `${balance}, the same as before.`;
    return [`${title}.`, detail];
  }
  if (action.kind === "Charge") {
    const share = state.expenses[action.expense.id].shares[id] ?? 0;
    return [`${balance}.`, `${title}. ${name}’s share is ${money(share)}.`];
  }
  return [`${balance}.`, `${title}.`];
}
