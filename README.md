
# Updating Google Scholar metrics

The **Refresh Google Scholar metrics** workflow runs daily at 09:23 Shanghai time.
To refresh on demand, open it in GitHub Actions and select **Run workflow** on
`main`. A successful run saves the profile totals and matched publication counts
in `google-scholar-stats:scholar_snapshot.json` and deploys the site. A failed
fetch leaves the previous figures and their date in place.

The default source is the public Google Scholar author profile. If Scholar
regularly limits the runner, you can add your own `SERPAPI_KEY` under **Settings →
Secrets and variables → Actions**. It is used only after the direct request
fails and uses your SerpApi account quota. Visitors read the counts from the
site itself.
