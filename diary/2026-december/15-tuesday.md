# Tuesday, December 15th 2026

## The wishlist moves to the workstation

The project now has a place to be planned outside the repository: the workstation, a shared board of ideas, tasks and comments that Lucas uses through its website and Claude through an MCP server. An `.mcp.json` sends the project's key from the environment, `CLAUDE.md` says to look at the board first in every session, and `STANDARDS.md` gained a section 6 on what moves there and what stays. What is still open goes to the workstation. What was decided and built stays here: the code, `docs/`, this diary.

The old `WISHLIST.md` became seventeen ideas, I1 to I17, one per item, so each can be discussed on its own. Before writing them, the code was checked for each item, and that turned out to matter. The deck creation page was built long ago and was left out. Dark mode already has a setting that nothing reads yet. Chronological sorting and alt text may already cover two of the small items. The two items on public accounts and browsing friends depend on each other and became one idea. Each idea ends with open questions, so the next step is an answer rather than a guess. The `ideas/` folder followed the same day: its one file, what is still missing from the standards, became I18, and the folder is gone.

One thing went worse than expected. The first connection reached the workstation's own project instead of this one. The export in `.envrc` had the wrong name, so a `WORKSTATION_KEY` left in the shell was used. That was noticed before anything was written to the wrong board, because the overview listed ideas that clearly belonged to another project. It is worth remembering that the board always shows a project's name, and to read it.

### Decision: one idea per item, or one per size

- **One idea per size group** (Big, Medium, Small): fewer ideas, closest to the file as it was.
- **One idea per item** (chosen): every item gets its own comments, versions and tasks, and can be completed or rejected on its own. The size is mentioned in the text.

### Decision: what to do with the `ideas/` folder

- **Keep it beside the workstation:** no change, but two places to look for plans.
- **Move it to the workstation** (chosen): as the updated standards say, so there is one board and one list of ideas. The diary keeps its old mentions of the folder, because that is how it was then.

The wishlist waited a long time in a file nobody opened. Now it can ask its own questions.

---

Author: Lucas Moeskops <lucasmoeskops@gmail.com>
Co-author: Claude Opus 5.5 <noreply@anthropic.com>
