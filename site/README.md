# Documentation publishing

[Live handbook](https://javaniecampbell.github.io/Strata/) · [Publishing workflow](../.github/workflows/pages.yml)

## Preview locally

From the repository root, install the renderer into a virtual environment and build the site.

```sh
python -m pip install -r site/requirements.txt
python scripts/check_guides.py
python scripts/build_site.py
python -m http.server 8765 --bind 127.0.0.1 --directory _site
```

Visit [the preview](http://127.0.0.1:8765/). Check the search box, the mobile contents menu, the sample CSV download and the newest session links on Current status. The site works without the Strata server. Links to the running application require a local workbench.

## Publication boundaries

1. Edit the handbook, contribution guide, release notes or ledgers in place. Add new public sources to the explicit list in [the builder](../scripts/build_site.py). New images must also be approved in the image list.
2. Never point Pages at the repository root or the private document intake folder. Only the generated `_site` artifact is published. The search index contains the text of every included page. Review it alongside all screenshots.
3. The builder rejects unrelated output files and checks the generated navigation, page links and fragment targets. If it reports stale files, inspect the output and move it aside before rebuilding.
4. Both CI configurations build the documentation. GitHub Pages deploys only from main. After merging, check the Publish handbook workflow and open the deployed URL in a clean browser session.
5. If a deployment fails, review the failed step, fix the source in a PR and rerun. Preserve the last successful deployment. For a privacy incident, follow [RB-06](../handbook/06-operations.md) immediately.

## Record maintenance

The request index is a projection of the append-only records. Update the underlying request, session and version entries. Never edit generated HTML or copy private transcripts into the records. Use the [record protocol](../records/README.md) for corrections.
