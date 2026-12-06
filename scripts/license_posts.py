#!/usr/bin/env python3
"""Set each post's `license:` key from its tags.

The rule, in order (first match wins):

  personal                          -> no licence (left for a decision)
  story-prompt, or anything tagged
  `sketch`                          -> CC0-1.0       random ideas, free to take
  fiction, lyrics, game             -> CC-BY-NC-4.0  creative work
  research, tutorial, proposal,
  notes, essay                      -> CC-BY-4.0     free reuse with citation

OVERRIDES pins a post by slug, and wins over the rule. The keys are defined in
_data/licenses.yml; _includes/cite.html renders the line under the post.

    python3 scripts/license_posts.py            # dry run: what would change
    python3 scripts/license_posts.py --write    # apply

It only ever touches the `license:` line of a post's frontmatter, so it is
idempotent. A licence, once published, cannot be withdrawn from copies people
already have: check the dry run before pushing.
"""
import glob
import os
import re
import sys
from collections import Counter

OVERRIDES = {
    # slug: "KEY", or None for no licence
    "no-fault": "CC-BY-NC-4.0",      # fiction; has no form tag yet
}
CREATIVE = {"fiction", "lyrics", "game"}
OPEN = {"research", "tutorial", "proposal", "notes", "essay"}


def tags_of(front):
    m = re.search(r"^tags:\n((?:[ \t]+-.*\n?)+)", front, re.M)
    return {t.strip(' -"\'\t') for t in m.group(1).splitlines()} if m else set()


def licence_for(slug, tags):
    if slug in OVERRIDES:
        return OVERRIDES[slug]
    if "personal" in tags:
        return None
    if "story-prompt" in tags or "sketch" in tags:
        return "CC0-1.0"
    if tags & CREATIVE:
        return "CC-BY-NC-4.0"
    if tags & OPEN:
        return "CC-BY-4.0"
    return None


def main(write):
    counts, changed, undecided = Counter(), [], []
    for path in sorted(glob.glob("_posts/**/*.md", recursive=True)):
        text = open(path).read()
        if not text.startswith("---\n"):
            continue
        _, front, body = text.split("---", 2)
        slug = re.sub(r"^\d{4}-\d{1,2}-\d{1,2}-", "", os.path.basename(path))[:-3]
        want = licence_for(slug, tags_of(front))
        counts[want] += 1
        if want is None:
            undecided.append(path)
        have = re.search(r"^license:\s*(.*)$", front, re.M)
        have = have.group(1).strip() if have else None
        if have == want:
            continue
        changed.append((path, have, want))
        if write:
            front = re.sub(r"^license:.*\n", "", front, flags=re.M)
            if want:
                front = front.rstrip("\n") + f"\nlicense: {want}\n"
            open(path, "w").write("---" + front + "---" + body)
    for path, have, want in changed:
        print(f"{'set ' if write else 'would set'} {want or 'no licence':14s} (was {have or 'none'})  {path}")
    print("\ntotals:", ", ".join(f"{k or 'no licence'}: {v}" for k, v in counts.most_common()))
    if undecided:
        print(f"\n{len(undecided)} posts left without a licence:")
        for path in undecided:
            print("  ", path)
    if changed and not write:
        print("\ndry run; pass --write to apply")


if __name__ == "__main__":
    main("--write" in sys.argv)
