# Genesys Cloud Wrapup Code Automation

Automated bulk creation tool for Genesys Cloud Wrap-up Codes using the REST API (`POST /api/v2/routing/wrapupcodes`).

---

## 🚀 Quick Setup Guide

### Step 1: Create OAuth Credentials in Genesys Cloud
1. Log in to **Genesys Cloud CX** as an Administrator.
2. Go to **Admin** > **Integrations** > **OAuth**.
3. Click **Add Client**.
4. Set **Grant Type** to **Client Credentials**.
5. Assign Roles/Permissions with access to `routing:wrapupCode:add` and `routing:wrapupCode:view` (e.g., Routing Admin role).
6. Save the Client and copy the **Client ID** and **Client Secret**.

---

### Step 2: Configure Credentials
Open `config.json` and replace the placeholder values with your actual credentials:

```json
{
  "GENESYS_CLIENT_ID": "your-client-id-here",
  "GENESYS_CLIENT_SECRET": "your-client-secret-here",
  "GENESYS_REGION": "mypurecloud.com"
}
```

*Note: If your Genesys Cloud organization is hosted in a different region (e.g. Ireland, Frankfurt, US West), update `"GENESYS_REGION"` accordingly (e.g., `mypurecloud.ie`, `mypurecloud.de`, `usw2.pure.cloud`, `apne2.pure.cloud`).*

---

### Step 3: Populate `wrapup_codes.csv`
Add all the wrap-up code names you need to create into `wrapup_codes.csv`:

```csv
Lease,
TruStage Products,
Business Lending,
Student Loans,
```

*If specific Division IDs are required, add the Division ID string in the `division_id` column. Otherwise, leave it empty for default Home division.*

---

### Step 4: Run the Script

Run the command in your terminal / command prompt:

```bash
python create_wrapup_codes.py
```

Or pass parameters directly on the command line:

```bash
python create_wrapup_codes.py --client-id YOUR_CLIENT_ID --client-secret YOUR_CLIENT_SECRET --region mypurecloud.com --csv wrapup_codes.csv
```

---

## ✨ Key Features
- **Zero External Dependencies**: Runs using standard Python 3 (no `pip install` required).
- **Duplicate Prevention**: Fetches existing wrap-up codes before sending create requests to avoid duplicate errors.
- **Rate Limit Handling**: Automatically retries with exponential backoff on HTTP 429 rate limit responses.
- **Detailed Execution Log**: Generates `creation_results.csv` logging the exact status (`SUCCESS`, `SKIPPED_DUPLICATE`, `FAILED`) and assigned API IDs.
