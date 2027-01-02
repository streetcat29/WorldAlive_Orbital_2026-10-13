# AdSense / CMP / privacy review — 2027-01-02

**Do not merge or deploy before the owner's explicit approval.** The rejected application gave a generic policy-violation notice; the exact Google finding is unknown. This is a conservative preparation, not a certification of compliance or a promise of approval.

## Audit findings
- Identical unconditional AdSense bootstrap on sampled homepage, reference, editorial, personal and embedded pages, contradicting the privacy disclosure. Remove this loader site-wide; no advertising execution during review preparation.
- Google AdSense account: European CMP message published, no recorded displays observed; the site-specific consent UI is for optional analytics only, not a certified ad CMP. Do not equate account-side publishing with working browser consent.
- Keep existing ads.txt publisher entry and use non-executing homepage verification meta instead of loading ad JavaScript. Live ads.txt was available, despite an older dashboard not-found status.
- About route advertised in sitemap and navigation but absent from repository root tree; restore an ad-free About page. Restrict optional analytics to the existing attested methodology route; personal and embedded pages remain ineligible.
- Align privacy disclosure and review log with changes; retain existing local privacy controls.
- No new dependencies, paid plugins, tracking, live account changes, or account review requests.

## Offline application and audit
From a checkout of the development branch only:
```sh
python3 .github/adsense-compliance/migrate.py --apply --report .github/adsense-compliance/audit-report.json
python3 .github/adsense-compliance/migrate.py --check
node --check privacy-consent.js
git diff --check
```
The migration modifies checked-in HTML and privacy-consent.js, creates the About page, and records static counts. An unexpected advertising/analytics marker fails the check; inspect rather than blindly deleting it. The script does not check all possible tracking mechanisms, content quality, data licensing, or actual browser behavior. Run the check after any generator or updates that might recreate pages. The one-time migration workflow was restricted to this exact development branch and has been removed. The read-only PR regression workflow checks advertising markers and the mock-DOM analytics consent cases. No push to main.

## Verified migration results
The branch-only workflow completed successfully: 17,232 text files scanned, 17,183 HTML pages, 17,182 executable advertising loaders removed, 17,184 working files changed; no unexpected advertising or analytics-loader markers. See audit-report.json for the route counts. Node syntax check and local mock-DOM tests passed (default, opt-in, reject, withdrawal, personal paths, query/hash, GPC, missing attestation and unavailable storage). This was not a real-browser or CMP runtime check.

## Before requesting review or enabling ads
1. Inspect branch changes and check static report. Confirm navigation/contact, About, policy disclosure, mobile pages, sitemap and crawlability on a preview. Audit originality, value, data attribution, duplicated/thin pages, and policy-sensitive content separately.
2. After owner approves deployment, independently verify live ads.txt, meta, page status and browser network requests on representative public and personal pages; verify analytics defaults off, explicit allow, reject, and withdrawal, plus account settings (retention, Google Signals, sharing). Confirm actual behavior of personal data and sharing/embeds. Confirm operator/controller identity and applicable rights, processing purposes, retention and hosting/GA details for the privacy notice; do not invent missing legal or account information.
3. In AdSense verify site using ads.txt or meta and request review only when site is ready and owner agrees. No guaranteed approval.
4. Advertising remains disabled in this version. In a separate future change, use Google-certified CMP for applicable regions and verify actual regional consent flows (accept/reject/withdraw, mobile, no ad requests before appropriate consent). Exclude personal/interactive and embedded experiences from ad integration; no personal values/URLs passed to ad or analytics providers. Reconcile disclosures before enabling ads.

Official guidance:
- https://support.google.com/adsense/answer/12131223
- https://support.google.com/adsense/answer/14660912
- https://support.google.com/adsense/answer/13554116
