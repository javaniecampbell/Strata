# 01 · Install and commission Strata

**Owner** — workstation operator. **Completion check** — the sample opens with four revisions, a comparison works, and the optional cloud test runs only if authorized.

## SOP 01.1 · Prepare a clean workstation

1. Obtain the repository URL and reviewed revision from the project owner. Install Git, Python 3.11–3.13 and Node.js 22 or 24. Enable a `python` command on PATH. PDF imports also need Poppler with `pdftotext`. The sample runs without Poppler.
2. Open a new terminal and verify the tools. On Windows, use `Get-Command pdftotext -All` to detect multiple installations. Select the Poppler executable for PDF work.
3. Clone into an empty directory in your own workspace. Replace the placeholder URL below. Use the approved branch or tag. The original v1.0.0 tag predates the case library.
4. Install exactly the locked packages and start the Python server. No database or cloud account is required for local review.

```sh
git --version
python --version
node --version
npm --version
pdftotext -v
git clone REPOSITORY_URL strata
cd strata
git status -sb
npm ci --ignore-scripts
npm start
```

5. Leave this terminal running. Open [Projects](http://127.0.0.1:8731/). If the port is occupied, stop this instance with Ctrl+C, set a different port in the same terminal and restart. PowerShell example follows.

```powershell
$env:PORT = '8732'
npm start
```

6. Use the matching port in the browser. Do not bind the app to a LAN interface or forward it through a public tunnel. Anyone with local access to the service can read project data.
7. Select **Try a sample project**. The first startup copies the four tracked [Markdown revisions](../examples/release-handbook/) to the ignored project directory. A pre-existing Release handbook folder is preserved.

![First launch with the Release handbook editions](../assets/public/projects.png)

8. Select v3.0 and v4.0, then **Compare versions**. Confirm that the monitoring period changed from 30 to 60 minutes. If you cannot open two versions, see [startup and upload troubleshooting](06-operations.md).

## SOP 01.2 · Connect an existing Azure Foundry resource

Skip this section for local-only use. You need an approved resource, a deployment that supports tools, authorized data and a spending allowance. No model is provisioned by this procedure.

1. Obtain the **resource hostname**, deployment names and a key from the resource owner through an approved channel. The hostname must end with `.services.ai.azure.com` or `.openai.azure.com`. Exclude the scheme, trailing slash and project path.
2. Stop the server. In PowerShell 7, set the host and comma-separated deployment names. Enter the key at the masked prompt. Use a session-scoped secret manager if available. Never place the actual key in source, a screenshot or a command argument.

```powershell
$env:AZURE_FOUNDRY_HOST = Read-Host 'Resource hostname'
$env:AZURE_FOUNDRY_DEPLOYMENTS = Read-Host 'Deployment names separated by commas'
$env:AZURE_FOUNDRY_KEY = Read-Host 'Foundry key' -MaskInput
npm start
```

3. In a review, open the settings icon. Confirm the deployment and choose a strategy. **Apply** saves the selection in this browser. A visible deployment name only confirms local configuration.
4. With authorization, choose **Explain selected line** on a fictional sample line. Confirm that the answer contains a clickable citation and a tool trace. This step incurs Azure usage.
5. If discovery is preferable, stop the server, unset the deployment override and run the following commands from the root. Check that the active subscription belongs to the expected resource. The refresh reads metadata. The probe sends a synthetic prompt to each candidate and incurs usage.

```powershell
Remove-Item Env:AZURE_FOUNDRY_DEPLOYMENTS -ErrorAction SilentlyContinue
az account show --query name -o tsv
pwsh -NoProfile -File evals/refresh.ps1 -ResourceGroup YOUR_GROUP -Account YOUR_ACCOUNT
python evals/probe.py
npm start
```

6. Inspect the ignored `evals/private/support.json`. Only `verified` entries are included by the CLI's verified selector. The dashboard still lets you explicitly choose a candidate. Deployment aliases may require custom compatibility settings.

![Deployment and strategy settings](../assets/public/settings.png)

## SOP 01.3 · Accept and shut down

Record the Git revision, runtime versions, successful sample comparison and whether the cloud step was performed. Exclude secrets and private source text. Stop the app with Ctrl+C. Close the terminal containing temporary credentials. Files persist locally. Use [guide 06](06-operations.md) before moving or upgrading the installation.

[Handbook](README.md) · [Next — document review](02-review.md)
