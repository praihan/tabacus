// Every selection is complete. Case and Circle indexes belong to this document,
// positions to a Circle, and member tokens to that Circle's controls.
function startAt(story, group = story.circles[story.initial], section = group.section) {
  return {
    index: story.index, circle: group.circle, position: group.position,
    member: group.member, section,
  };
}

// The menu follows the current event where possible. Compare always opens
// the target's focus. Only carry a perspective across matching Circles.
function switchCase(cases, current, index, compare = false) {
  const old = cases[current.index].circles[current.circle];
  const target = cases[index];
  const initial = target.circles[target.initial];
  const follow = compare || (old.focus === current.position && initial.focus !== null);
  const group = target.circles.find(g => g.group === old.group && g.name === old.name);
  if (target.failed || !group || (follow && group !== initial)) {
    return startAt(target, initial, compare ? initial.section : current.section);
  }

  const next = startAt(target, group, current.section);
  const person = old.people.find(p => p.token === current.member);
  if (current.member === "group" || group.people.some(
    p => p.token === current.member && p.name === person?.name
  )) next.member = current.member;
  if (!follow) {
    next.position = current.position > 0 && current.position === old.end
      ? group.end : Math.min(current.position, group.end);
  }
  return next;
}

// An authored link has no nearest match. Keep the member token opaque.
function chapterSelection(cases, anchor) {
  const match = /^(\d+)\/(\d+)\/(\d+)\/([^/]+)$/.exec(anchor);
  if (!match) return null;
  const [, id, circle, position, member] = match;
  const story = cases[Number(id)];
  const group = story?.circles[Number(circle)];
  const event = Number(position);
  if (!group || !Number.isInteger(event) || event < 1 || event > group.end
    || !group.people.some(p => p.token === member)) return null;
  return { ...startAt(story, group), position: event, member };
}
