# Athlete Meal Portal

An n8n workflow for a college team's nutrition staff. Athletes upload a photo of a meal on a web form. Gemini reads the photo, an n8n AI Agent looks each food up in USDA FoodData Central, and the workflow either logs the meal or sends it to a staff review queue. Course: DS 402 Section 003, W10 project. Author: Neel Modi (sole member).

## Who benefits

Athletes get a one-step way to log a meal and see the result immediately. A small nutrition staff gets a team log and only has to look at entries the system is unsure about.

## How it works

![Architecture](architecture_diagram.png)

1. `Meal Form` collects athlete ID, meal type and a photo.
2. `Gemini Vision` returns JSON with each food, an estimated portion in grams, an estimated calorie value and a confidence from 0 to 1.
3. `Parse foods` and `Prepare Agent Input` turn that JSON into one item with a meal ID.
4. `USDA Match Agent` (an AI Agent node with Gemini as its model and two HTTP tools) picks the best USDA match for each food and returns the per 100 g values as JSON. `usda_search` returns three candidates by name, and `usda_nutrients` returns calories, protein, carbs and fat for the one the agent picked.
5. `Totals and Flag` scales the values by grams in code, adds up the meal, and flags it when any item has confidence below 0.6, a weak or missing match, an unrealistic portion, or USDA values that do not add up.
6. `Log Meal` writes every meal to the `meals` tab. Flagged meals also go to `review_queue`, and `Email Staff` sends a Gmail message. `Log Run` writes one row to `runs` for every execution.
7. `Result Page` shows the athlete the status and totals. Failures in the main steps go to `Log Error` and `Error Page`.

Staff flow: `Staff Form` takes a Meal ID and an action. Approve as is updates the sheet. Override changes one food or portion, and Replay reruns the lookup on the stored foods. Both re-enter at `Prepare Agent Input` and write a new `meals` row that points to the original through `parent_meal_id`.

## Technical choices

- Orchestration is plain n8n nodes. The agent has one narrow job (choose the USDA match and copy its values). Arithmetic, thresholds and logging are deterministic code, so the parts that decide "Logged" or "Needs review" can be tested without a model.
- Gemini `gemini-3.5-flash-lite` is used for both the photo and the agent because it accepts images and has a free tier. The Week 6 agents used `gemini-3.8-flash`, which kept returning 503 high demand errors during testing on December 7. `gemini-3.5-flash` worked but ran out of free quota after a few meals, so the workflow was moved to `gemini-3.5-flash-lite`. No other model was compared.
- The agent runs at temperature 0 and is told to copy numbers exactly, never to estimate them.
- Retry On Fail is set to 3 tries with 5 seconds between them on `Gemini Vision` and `USDA Match Agent`.
- The photo is never written to the sheet. Only the food list, portions and totals are stored there. n8n keeps uploads in its own execution history, which should be turned off or pruned for real use.
- Keys are stored in n8n credentials (Gemini, USDA Query Auth, Google Sheets, Gmail). None is in the workflow file.

## Files

- `Modi_AthleteMealPortal.json`: the importable workflow. It has three placeholders (`PASTE_SHEET_ID`, `STAFF_EMAIL`, `N8N_BASE_URL`).
- `SETUP.md`: sheet layout, credentials, import and test steps.
- `evaluate_meals.py`: computes calorie error and decision accuracy from an exported `meals.csv`.
- `data/`: the `meals`, `review_queue` and `runs` tabs exported on December 8, and `photo_log.txt`, which lists the test photos and what happened on each run.

## Limits

Portion size estimated from one photo is the main source of error. The Gemini free tier has rate limits, so photos are submitted one at a time. The system gives estimates only and does not give diet or medical advice.
