# Windows signing with Microsoft Artifact Signing (formerly Trusted Signing) — setup (R-2701-UX E)

Status: **preparation only**. CI (`.github/workflows/web-desktop.yml`, job *Desktop Windows*) signs the Windows build
as soon as all six GitHub secrets below exist; until then the build stays unsigned exactly as before (warning in the
run summary, no failure). Checked against the Microsoft docs on 2026-12-07 (pages updated 2026-08 … 2026-11).

What gets signed (electron-builder 26.17 `win.azureSignOptions`, set in `apps/desktop/electron-builder.ts` of
psst-web): `psst.exe`, every `.dll` and `.node` in the app (`signExts`), the NSIS uninstaller and the installer
`psst-windows-<date>-b<N>-setup.exe`. Timestamp: `http://timestamp.acs.microsoft.com` (Artifact Signing
certificates are valid only 3 days, the timestamp keeps the signature valid). The job then checks every file with
`Get-AuthenticodeSignature` and fails if one is not `Valid`.

Who does what: steps 1–8 are done once by a person with **Owner** on the Azure subscription (an agent with a browser
can click through them; step 4 needs the MACET representative in person, with an ID document and a phone).

## 0. Prerequisites

- A **paid** Azure subscription (pay-as-you-go is enough). Free, trial and sponsored subscriptions are **not**
  supported (FAQ).
- The organisation **MACET, s.r.o.** (Slovakia, EU — Public Trust is available to organisations in the EU, quickstart
  „Prerequisites“) with:
  - a website on its own domain and two mailboxes on that domain (primary = a named person, not a shared box or list;
    secondary may be a list) that accept external mail with links;
  - its business identifier (**IČO**) and the registered address exactly as in the Slovak business register
    (Obchodný register SR, orsr.sk) — public records must be current, it speeds validation up;
  - the representative (konateľ) who will pass the individual check: government ID (passport or ID card) and a phone
    with Microsoft Authenticator.

## 1. Subscription

1. https://portal.azure.com → sign in with the MACET tenant account.
2. Search box → **Subscriptions** → use the existing paid subscription, or **+ Add** → *Pay-As-You-Go* and finish the
   billing form for MACET, s.r.o.
3. Note the **Subscription ID** (needed for the role scope only, never a secret).

## 2. Resource provider

1. **Subscriptions** → the subscription → left menu **Settings → Resource providers**.
2. Filter `Microsoft.CodeSigning` → select it → **⋯ / Register**. Wait until the status is **Registered**.

## 3. Artifact Signing account (region / endpoint)

1. Search box → **Artifact Signing Accounts** → **+ Create**.
2. **Subscription**: the one above. **Resource group**: **Create new** → `psst-signing`.
3. **Account name**: e.g. `psstmacet` (3–24 alphanumerics, globally unique, starts with a letter, must not start with
   "one").
4. **Region**: **West Europe** (endpoint `https://weu.codesigning.azure.net`) — or North Europe
   (`https://neu.codesigning.azure.net`) / Poland Central (`https://plc.codesigning.azure.net`). The endpoint must
   match the account's region, otherwise signing fails with 403.
5. **Pricing**: **Basic** (enough for psst: a few hundred signatures per build; see the pricing page for the current
   price and monthly quota; billed in full per month, not pro rata).
6. **Review + create** → **Create** → **Go to resource**. The account **Overview** shows the **Account URI** = the
   endpoint.

## 4. Roles for the people doing the setup

On the account: **Access control (IAM)** → **+ Add → Add role assignment** →
- role **Artifact Signing Identity Verifier** → member = the person who submits step 5 (that person also needs at
  least **Reader** on the subscription). Without it the **New identity** button is greyed out.

## 5. Identity validation of the organisation (Public)

1. Account → **Objects → Identity validations** → tab **Organization** → **+ New identity** → **Public**.
2. Fill in **New organization validation**:
   - **Organization Name**: `MACET, s.r.o.` exactly as in the business register (this becomes CN and O of the
     certificate, Windows shows it as the publisher; it cannot be customised);
   - **Website url**: the MACET website; **Primary Email**: named person on the MACET domain; **Secondary Email**:
     another address on the same domain;
   - **Business Identifier**: IČO; **Seller ID**: leave empty (Microsoft Store only);
   - **Street, City, Country/Region** = Slovakia, **State/Province**, **Postal code**: the registered seat;
   - **First Name / Last Name**: the representative, exactly as on their ID.
3. **Certificate subject preview** → check → **Create**. Status **In Progress**.
4. Answer the e-mail verification link within **7 days** (it cannot be resent; a missed link = new request).
5. When the status is **Action Required** (link also by e-mail): the representative opens the link, signs in with the
   primary e-mail, **Get verified here through our trusted ID-verifiers** → AU10TIX: e-mail PIN, phone number, scan
   the QR code with the phone, photograph the ID (no flash, whole document, ≥ 600×370 px), face check, then add the
   **Verified ID** to Microsoft Authenticator and **Share** it. Browser shows **Verification Successful**.
6. If Microsoft asks for documents (e-mail, upload in the portal, **3 attempts**): documents must be issued within the
   last 12 months and valid for at least 2 more months, with name and address exactly as in the request — e.g. a
   current extract from the business register (výpis z obchodného registra), and the domain registration or renewal
   invoice listing MACET and the domains used.
7. **Duration: 1 to 30 business days** (longer if documents are requested). Status **Completed** = done; **Failed** =
   start a new request. The validation expires later; reminders start 60 days before — renew it, otherwise signing
   stops.

## 6. Certificate profile (Public Trust)

1. Account → **Objects → Certificate profiles** → **+ Create** → **Public Trust**.
2. **Certificate Profile Name**: e.g. `psstwindows` (5–100 alphanumerics). **Program Type**: keep **None**.
3. **Verified CN and O**: the completed MACET validation. Leave **Include street address / postal code** unchecked.
4. **Create**. (The dropdown is empty until step 5 is *Completed*.)

## 7. App registration + client secret (for GitHub Actions)

1. Search → **Microsoft Entra ID** → **App registrations** → **+ New registration** → Name `psst-github-signing`,
   *Accounts in this organizational directory only*, no redirect URI → **Register**.
2. On its **Overview** copy **Application (client) ID** and **Directory (tenant) ID**.
3. **Certificates & secrets** → **Client secrets** → **+ New client secret** → description `github-actions`, expiry
   e.g. 12 months → **Add** → copy the **Value** immediately (shown once; not the *Secret ID*). Put a calendar
   reminder to rotate it before it expires.

## 8. Signer role for the app

Artifact Signing account → **Access control (IAM)** → **+ Add → Add role assignment** → tab **Role** → search
`Artifact Signing` → **Artifact Signing Certificate Profile Signer** → **Next** → *Assign access to*: **User, group,
or service principal** → **+ Select members** → `psst-github-signing` → **Review + assign**.
(Narrower alternative: the same role on the certificate profile scope, only with the Azure CLI — tutorial below.)

## 9. GitHub secrets (georgonr/psst → Settings → Secrets and variables → Actions → New repository secret)

| Secret | Value from |
|---|---|
| `AZURE_TENANT_ID` | step 7.2, Directory (tenant) ID |
| `AZURE_CLIENT_ID` | step 7.2, Application (client) ID |
| `AZURE_CLIENT_SECRET` | step 7.3, client secret **Value** |
| `ARTIFACT_SIGNING_ENDPOINT` | step 3, Account URI, e.g. `https://weu.codesigning.azure.net` |
| `ARTIFACT_SIGNING_ACCOUNT` | step 3, account name |
| `ARTIFACT_SIGNING_PROFILE` | step 6, certificate profile name |

Never commit any of these values. The next *Web + Desktop* run then reports "Windows: signed with Microsoft Artifact
Signing" and verifies the signatures; the download page needs no change. SmartScreen may still warn for the first
downloads of a new signed file until it has reputation (FAQ, "SmartScreen prompts for signed files").

Notes for whoever maintains CI: electron-builder 26.17 signs through the PowerShell module **TrustedSigning**
(`Invoke-TrustedSigning`, installed by electron-builder from PSGallery); Microsoft now publishes the renamed module
**ArtifactSigning** and the GitHub action `azure/artifact-signing-action`. If the old module stops working, switch to
a newer electron-builder or to that action (the action signs files after the build, so the app binaries inside the
installer would then need a separate `--dir` build + sign + `--prepackaged` installer step).

## Sources (Microsoft Learn, checked 2026-12-07)

- Quickstart: Set up Artifact Signing (resource provider, account, regions/endpoints, identity validation, certificate
  profile) — https://learn.microsoft.com/en-us/azure/artifact-signing/quickstart
- Tutorial: Assign roles in Artifact Signing (role names) —
  https://learn.microsoft.com/en-us/azure/artifact-signing/tutorial-assign-roles
- Set up signing integrations (endpoints, timestamp, EnvironmentCredential, GitHub action, PowerShell module) —
  https://learn.microsoft.com/en-us/azure/artifact-signing/how-to-signing-integrations
- Artifact Signing FAQ (paid subscription, AZURE_TENANT_ID / AZURE_CLIENT_ID / AZURE_CLIENT_SECRET, validation failures,
  SmartScreen) — https://learn.microsoft.com/en-us/azure/artifact-signing/faq
- Pricing — https://azure.microsoft.com/pricing/details/artifact-signing/
- Create a service principal (app registration + client secret) —
  https://learn.microsoft.com/en-us/entra/identity-platform/howto-create-service-principal-portal
- electron-builder Windows `azureSignOptions` — https://www.electron.build/code-signing-win
