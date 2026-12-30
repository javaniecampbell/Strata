# 02 · Review documents from intake to handoff

**Owner** — document reviewer. **Inputs** — two or more authorized revisions of the same document. **Output** — findings with version names, exact source lines and decisions.

## SOP 02.1 · Create and populate a project

1. On [Projects](http://127.0.0.1:8731/), search for the intended project. Choose **Add files** when it already exists. Otherwise choose **New project**.
2. Enter a unique name such as `Operations`. Use letters, numbers, spaces, dots, hyphens, underscores or parentheses. Avoid leading dots and trailing spaces or dots.
3. Choose files or drop them into the file picker. Supported inputs are selectable-text PDFs, Markdown and UTF-8 text. The server accepts up to 25,000,000 bytes per file.
4. Check the file list before saving. Name revisions consistently, for example `Operations v1.0.md` and `Operations v2.0.md`. An explicit “Version 2.0” near the beginning of the content takes precedence over the filename.
5. Choose **Create project** or **Add files**. Wait for the list to refresh. Uploads are processed sequentially. If the third file fails, check whether the first two are already present before retrying.

![Creating Operations from three Markdown revisions](../assets/public/create.png)

6. Confirm the version labels and filenames. Byte-identical files share one revision. You can save a single document, but comparison requires at least two distinct revisions. Scans need OCR in an authorized environment before import.
7. Check the revisions you intend to compare. **Select all versions** includes all editions. **Compare versions** opens the workbench. The Strata logo returns to Projects.

## Adjust the reading space

1. Drag the grip at the edge of the outline or assistant in either view. Use the toolbar to hide a panel when you need all the space.
2. In **Side by side**, drag between two document titles. Only the adjacent columns exchange space. Scroll the document horizontally to reach later versions.
3. With a keyboard, tab to a divider and use **Left** or **Right** for 10 pixels. Add **Shift** for 40 pixels. **Home** and **End** select minimum and maximum width.
4. Double-click a grip or press **Enter** to reset that panel or equalize the document columns. The browser remembers panel sizes and separate column layouts for each version count. These settings contain no document text.

![Resized outline, two document columns and assistant](../assets/public/panels.png)

## SOP 02.2 · Verify a pair

1. For practice, open Release handbook v3.0 and v4.0. Read the column labels to verify direction. The original is on the left. Use the swap arrows to reverse it.
2. Select **Monitoring** in the outline. Red marks the earlier wording and green marks the revision. Verify that 30 minutes became 60.
3. Click a line number to open its source. A PDF link includes the extracted page number. Markdown and text open as source text. Check the entire paragraph before interpreting the change.
4. Toggle **Changes only** to remove unchanged rows. Restore context before making a decision. Press **J** or **K** to move forward or backward.

![Word changes and original source links](../assets/public/review.png)

## SOP 02.3 · Follow changes through three or more revisions

1. Click the **versions** button. Select any two or more editions and click **Compare**. When choosing from this dialog, the earliest selected version becomes the baseline.
2. Verify the version count. In **Side by side**, scroll horizontally to see all columns. Each later column compares against the baseline. A blank striped cell indicates no aligned line at that position.
3. Switch to **Converged**. Hover over a changed row for the participating versions, pages and source line numbers. Strikethrough means the wording is absent in the newest selection. A label can list multiple editions.
4. Check **Review and approval** in the example. Editions 1 and 2 require one reviewer. Editions 3 and 4 require two independent reviewers. Return to the source if the wording appears to move rather than change.

![Revision selection](../assets/public/versions.png)

![Multiple aligned columns](../assets/public/columns.png)

![Converged history across four revisions](../assets/public/converged.png)

## SOP 02.4 · Walk through and explain

1. Open **Assistant** if collapsed. **Change overview** counts changed rows and affected sections locally. Select a section to jump there.
2. Choose **Start walkthrough**. Each step groups adjacent changes within a section. Use **Next change**, **Previous** and **Finish**. These controls work without Azure.
3. If approved for cloud processing, select a changed line and choose **Explain selected line**. Choose **Summarize changes** for an overview or type a specific question. Each question starts a separate request.
4. Click a bracketed citation and compare the highlighted row with the original sources. Expand tool calls to inspect arguments and retrieved evidence. A row ID belongs to this aligned comparison. A source line number belongs to one revision.
5. Check the surrounding section for omitted exceptions or conditions. The model can answer from a sample of changes. Treat unsupported claims as unresolved.

![Local walkthrough with grouped changes](../assets/public/walkthrough.png)

![Illustrative citation navigation in the assistant](../assets/public/evidence.png)

## SOP 02.5 · Hand off the review

Use your approved tracking system to record each finding. Strata does not store review sign-off. A complete entry includes the project, original and revised filenames, section, original and revised page or line, verified wording change, impact, reviewer, owner and decision. For example, record that the monitoring window doubled and assign the release owner to adjust staffing. Avoid copying restricted excerpts to public tickets.

**Exit check** — every material decision has a source reference. Any OCR, formatting or alignment uncertainty is recorded separately.

[Handbook](README.md) · [Next — case authoring](03-cases.md)
