# Setup: Athlete Meal Portal

Do the steps in order. Sections 1 to 3 take about 15 minutes, section 4 to 6 about 20 minutes. Nothing here uses Canvas.

## 1. Create the Google Sheet

1. Open https://sheets.google.com in the browser where you are signed in with your own Google account.
2. Click **Blank spreadsheet**. Click the title "Untitled spreadsheet" at the top left and rename it `Team Nutrition Log`.
3. Rename the first tab: right-click the tab "Sheet1" at the bottom, click **Rename**, type `meals`, press Enter.
4. Click the **+** at the bottom left to add a tab, then rename it `review_queue`. Add a third tab and rename it `runs`. The names must be lowercase and exact.
5. On each tab, click cell A1 and paste the matching header row below. Pasting a tab-separated row fills one column per word.

Header row for `meals`:

```
meal_id	timestamp	athlete_id	meal_type	foods	items_json	gemini_kcal	usda_kcal	protein_g	carbs_g	fat_g	min_confidence	status	source	parent_meal_id	label_kcal
```

Header row for `review_queue`:

```
meal_id	timestamp	athlete_id	meal_type	foods	items_json	reason	usda_kcal	min_confidence	label_kcal	status	staff_note
```

Header row for `runs`:

```
timestamp	execution_id	athlete_id	meal_id	source	outcome	error
```

6. Copy the sheet ID. Look at the browser address bar: `https://docs.google.com/spreadsheets/d/` then a long string, then `/edit`. The long string between `/d/` and `/edit` is the sheet ID. Select it and copy it. Paste it into a note for the next section.

## 2. Get a USDA FoodData Central key

1. Open https://fdc.nal.usda.gov/api-key.html and click **Sign up** (it goes to api.data.gov).
2. Enter your name and your Penn State email, accept the terms, and click **Sign up**.
3. The key arrives by email within a minute. Copy it. Do not paste it into any file in this folder.

## 3. Make an editable copy of the workflow file

The file in `out/` has three placeholders so that no personal value is stored in it. You fill them in on a copy.

1. In Finder, open `1 - FINAL PROJECTS/A - n8n Athlete Meal Portal (300)/out`. Click `Modi_AthleteMealPortal.json` once, press Command+C, then go to your Downloads folder and press Command+V.
2. Rename the copy in Downloads to `AthleteMealPortal_local.json`.
3. Right-click it, choose **Open With**, then **TextEdit**.
4. Press Option+Command+F to open Find and Replace. Replace each of these three, clicking **Replace All** each time:
   - `PASTE_SHEET_ID` with the sheet ID from section 1.
   - `STAFF_EMAIL` with the address that should receive review emails (your own address is fine for the demo).
   - `N8N_BASE_URL` with the address of your n8n with no slash at the end, for example `https://yourname.app.n8n.cloud` for n8n Cloud, or `http://localhost:5678` for a local install.
5. Press Command+S and close TextEdit. If TextEdit asks about the file format, keep plain text and keep the `.json` ending.

## 4. Import the workflow into n8n

1. Open n8n (the same one you used in Week 6) and sign in.
2. Click **Create Workflow** (top right of the Workflows list). Click the **...** menu at the top right of the canvas, choose **Import from file...**, and pick `AthleteMealPortal_local.json` from Downloads.
3. The canvas shows two rows of nodes: the athlete flow on top and the staff review flow below. Several nodes show a red warning because no credential is connected yet. That is expected.
4. Click the workflow name at the top and rename it `Athlete Meal Portal` if it does not already say that.

## 5. Connect credentials

Open each node by double-clicking it, find the **Credential to connect with** dropdown, and pick or create the credential as described. After you create a credential once, the other nodes of the same kind only need you to pick it from the dropdown.

1. **Gemini** (two nodes: `Gemini Vision` and `Gemini Agent Model`). Pick **Google Gemini(PaLM) Api account**, the credential from the Week 6 course agent. Confirm the model in each node reads `models/gemini-3.5-flash-lite`. If a node says the model is not available or keeps returning 503 errors, pick another Gemini flash model that accepts images and note which one you used.
2. **USDA** (nodes `usda_search` and `usda_nutrients`, two small nodes under `USDA Match Agent`). Create the credential in the first one and pick it in the second. In the Credential dropdown click **Create new credential**, choose **Query Auth**, set Name to `api_key` and Value to the USDA key from section 2, then name the credential `USDA API Key` at the top and click **Save**.
3. **Google Sheets** (nodes `Log Meal`, `Log Review Queue`, `Log Run`, `Log Error`, `Get Flagged Entry`, `Mark Review Approved`, `Mark Meal Approved`, `Log Staff Run`, `Close Old Review`). In the first one, click **Create new credential**. On n8n Cloud, click **Sign in with Google** and approve with your own account. On a self-hosted n8n, n8n shows a Redirect URL that you paste into a Google Cloud OAuth client (Google Cloud Console, APIs & Services, Credentials, Create credentials, OAuth client ID, Web application), then you paste the client ID and secret back. Save it, then pick the same credential in the other eight nodes.
4. **Gmail** (node `Email Staff`). Create a **Gmail OAuth2** credential the same way and save it.
5. In `Log Meal`, click the **Document** field. It should already show your sheet ID in By ID mode. Click the **Sheet** dropdown and confirm `meals` is found. If a Sheets node shows an error about columns, click **Refresh** next to the column list once.

## 6. Check the form response setting

1. Double-click `Meal Form` and leave **Respond When** on its default. The workflow ends in a Form page node (`Result Page` or `Error Page`), and n8n waits for that page on its own when one is connected, so nothing has to be changed here.
2. Do the same check in `Staff Form`.
3. Click **Save** (top right).

## 7. Run one test

1. Click **Execute workflow** at the bottom of the canvas. A form tab opens. Enter Athlete ID `A00`, choose Lunch, upload one clear photo of a simple meal, and click **Submit**.
2. Wait for the result page. It should show a status, calories and macros, and a Meal ID.
3. Back in n8n, check that the nodes show green check marks. Open the Google Sheet and confirm one new row on `meals` and one on `runs`.
4. If it fails, read the table below.

| Symptom | What to do |
|---|---|
| Form says "submitted" right away and no result page | Check that `Result Page` and `Error Page` are still connected at the end of the flow, save, run again |
| Gemini 429 or "quota" | Wait 60 seconds and run again. Retry (3 tries, 5 seconds apart) is already on |
| Gemini 404 or "model not found" | Change the model in `Gemini Vision` and `Gemini Agent Model` to the one that works in your Week 6 agent |
| `Parse foods` error "did not return JSON" | Open the `Gemini Vision` output, run again. Persistent failures go to the `runs` tab with the message |
| USDA 403 or 429 | Check the `USDA API Key` credential. A new key can take a few minutes to start working |
| Agent finishes but all calories are 0 | Open the `USDA Match Agent` run, look at what `usda_search` returned. If it is empty, the food name was too specific, so rerun |
| Sheets error "column not found" | Header names on the tab must match section 1 exactly, with no spaces |

## 7b. Turn it on for the real runs and the video

1. Click the **Active** toggle at the top right of the workflow (called **Publish** in newer n8n versions) and confirm. Forms only keep working outside test mode when the workflow is active.
2. Double-click `Meal Form`, copy the **Production URL**, and open it in a new tab. That is the athlete page. The staff page is the same address with `staff-review` at the end instead of `athlete-meal`. Bookmark both.
3. Run one more test through the production URL to confirm it works while active. Production runs appear under **Executions** in the left menu, which is what you screenshot later.
