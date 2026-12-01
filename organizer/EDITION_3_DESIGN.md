# Edition 3 — two games and broad, moderate scoring

Organizer decisions, 1 December 2026:

- Keep the established page structure, colours, illustrations, full-width map and two-column case workspace.
- Rename the competition CSC101:Investigation.
- Provide an always-open easy tryout with leaderboard, personal clock starting on Start, free explanations, and no admin token.
- Provide a 90-minute admin-started competition mixing basic SQL, Linux commands and basic shell scripting.
- Retire the overly hard final tasks from version 2. Increase the number of approachable opportunities instead of requiring recursion/window functions.
- Highest score wins, including partial finishers. Let students earn points in the subjects they know best.

Implementation choices: 12 practice tasks (4 per subject, 675 points) and 36 competition tasks (12 per subject, 3,900 points). All competition tasks are independent; map connections communicate story leads only. SQL contributes 1,350 points, Linux 1,200 and Shell 1,350; simpler command tasks are worth slightly less. Hints still cost 25 in competition. Tie policy uses elapsed time at the current score, without any full-completion preference.

The story has five parts. Malli misses the stage appearance, follows fish buns, leaves an empty blue bench as rain arrives, receives a sensible rescue, and reaches the library welfare desk. SQL records identify people and supplies; text logs establish sightings/weather; small scripts preserve and check dispatch notes. All players share evidence. Finding the ending is not a scoring prerequisite.

The terminal is a deliberately bounded teaching language over virtual files. It is not arbitrary Bash on the host. Its exact semantics are documented and tested; this avoids giving a 100-person event a general-purpose server command endpoint. Submission checking replays complete scripts from clean evidence, checks specified output/files/techniques, and uses alternate inputs for read tasks. It cannot prove independent authorship and should not pretend to.

Next pilot should measure time/attempts/hints by subject and identify syntax surprises in the classroom shell. Aim for useful scores across all experience levels; the optional pool may exceed what one person can solve in 90 minutes. Do not claim the new duration is established without measurements.
