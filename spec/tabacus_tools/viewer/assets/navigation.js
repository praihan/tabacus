// Every selection is complete. Case and Circle indexes belong to this document,
// positions to a Circle, and member tokens to that Circle's controls.
function startAt(story, group = story.circles[story.initial], section = group.section) {
  return {
    index: story.index, circle: group.circle, position: group.position,
    member: group.member, section,
  };
}

// A null member explicitly selects Group. Missing or mismatched identities
// never inherit another person's perspective just because a local ID matches.
function perspective(group, member) {
  if (member === null) return "group";
  return group.people.find(p => p.id === member?.id && p.name === member.name)?.token;
}

function destination(story, at) {
  const group = story.circles[at.circle];
  const person = group.people.find(p => p.token === at.member);
  return {
    story: story.key, group: group.group, circle: group.name, position: at.position,
    member: person ? { id: person.id, name: person.name } : null,
  };
}

function restoreSelection(story, saved) {
  const group = story.circles.find(g => g.group === saved.group && g.name === saved.circle);
  if (!group) return null;
  const { position, section } = saved;
  const member = perspective(group, saved.member);
  if (member === undefined || !Number.isInteger(position) || position < 0 || position > group.end
    || !group.sections.includes(section)) return null;
  return { index: story.index, circle: group.circle, position, member, section };
}

// The menu keeps a compatible cursor. Compare deliberately uses startAt instead.
function switchCase(cases, current, index) {
  const old = cases[current.index].circles[current.circle];
  const target = cases[index];
  const initial = target.circles[target.initial];
  const follow = old.focus === current.position && initial.focus !== null;
  const group = target.circles.find(g => g.group === old.group && g.name === old.name);
  if (target.failed || !group || (follow && group !== initial)) {
    return startAt(target, initial, current.section);
  }

  const next = startAt(target, group, current.section);
  const { member } = destination(cases[current.index], current);
  next.member = perspective(group, member) ?? group.member;
  if (follow) return next;
  if (current.position === 0) next.position = 0;
  else if (current.position === old.end) next.position = group.end;
  else next.position = Math.min(current.position, group.end);
  return next;
}

// An authored link has no nearest match. Check it against its own tab and
// the recorded destination before showing the chapter or entering Inspect.
function chapterSelection(cases, page, anchor) {
  if (!page) return null;
  const { case: id, circle, position, member } = page;
  if ([id, circle, position, member].join("/") !== anchor) return null;
  const story = cases[Number(id)];
  const group = story?.circles[Number(circle)];
  const event = Number(position);
  if (!group || !Number.isInteger(event) || event < 1 || event > group.end
    || !group.people.some(p => p.token === member)) return null;
  return { ...startAt(story, group), position: event, member };
}
