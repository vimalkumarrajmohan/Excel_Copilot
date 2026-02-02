# Excel Analyst Copilot

A small Streamlit-based assistant that uses a Crew/Agent pattern (via `crewai`) to generate Python code that modifies Excel files according to user natural-language queries. The app uploads an Excel file, asks the agent crew to produce custom logic (replacing a placeholder in a code template), executes that code, and saves an updated Excel file.

This README gives a concise summary, setup steps, how to run, and important safety notes for publishing to GitHub.

## Quick summary

- Purpose: let users describe transformations in plain English and have an LLM-driven crew produce and run code that edits specified Excel columns or formula cells.
- Interface: Streamlit app (`main_app.py`).
- Core pieces: agent definitions (`agents.py`), crew orchestration (`crew.py`), tasks (`tasks.py`), and a default Python code template stored in Streamlit session state.

## What this project does (high level)

1. User uploads an Excel file via the Streamlit UI.
2. User types a natural-language query describing the desired transformation.
3. A crew of agents (Code Analyst, Code Modifier, Final Code agent) use LLMs to analyze the template and generate the custom logic for the placeholder `***CUSTOM LOGIC***` in the template.
4. The Streamlit app extracts generated Python code from the agent output, exec()s it, and expects the code to create a file named `updated_<original>.xlsx`.
5. The updated Excel file is loaded and displayed in the UI.

## Files in this repo

- `main_app.py` — Streamlit UI: file upload, query form, runs the crew, extracts/execs generated code, and displays results.
- `agents.py` — Creates LLM instances (via `crewai.LLM`) and Agent factory functions (Code Analyst, Code Modifier, Final Code). Also contains `StreamToExpander`, a helper that forwards agent stdout to Streamlit UI with light formatting.
- `crew.py` — Builds the `Crew` (list of agents and tasks) and runs the process sequentially.
- `tasks.py` — Defines `Task` objects used by the crew to guide each agent (expected outputs and descriptions).
- `Excel_Analyst.ipynb` — Notebook (analysis / experimentation). Useful to inspect experiments but not needed to run the web app.
- `Expenses_in_Millions.xlsx`, `updated_Expenses_in_Millions.xlsx` — example input / output sample data.
- `requirements.txt` — minimal line currently: `streamlit-aggrid` (see note below about missing dependencies).

## Prerequisites / assumptions

- Python 3.10+ (recommended). Adjust as necessary for your environment.
- You have or will install the Python packages used by the app. The repo currently lists only `streamlit-aggrid`. The code uses additional libraries that must be installed (see Install section).
- A Groq API key is expected by the code via the environment variable `GROQ_API_KEY`. The agents set LLM(..., api_key = os.environ['GROQ_API_KEY']).
- The code executes Python produced by an LLM with exec(). Only run this in trusted environments and avoid exposing this to untrusted users or public servers.

## Recommended install (create a clean virtualenv)

1. Create and activate a virtual environment (example on Linux/macOS):

```bash
python -m venv .venv
source .venv/bin/activate
```

2. Install packages. The repository's `requirements.txt` only contains `streamlit-aggrid`. Install the full set required by the code (pin versions as you like):

```bash
pip install streamlit streamlit-aggrid pandas openpyxl python-dotenv crewai
```

Notes:
- `crewai` is referenced in the code (Agent, Crew, Task, LLM classes). If that package isn't available on PyPI under that name in your environment, install the SDK provided by your organization or update the code to the LLM SDK you use.
- If your LLM provider has a dedicated package (e.g., a `groq` package or specialized client), follow its install instructions and set the API key accordingly.


## Environment variables

Create a `.env` file (or export variables in your shell). Example `.env`:

```
GROQ_API_KEY=sk-...your-key-here...
```

`main_app.py` uses `load_dotenv()` to load `.env` during development.

## How to run the app locally

1. From the project root, activate your venv (if used).
2. Run Streamlit:

```bash
streamlit run main_app.py
```

3. Use the sidebar to upload an `.xlsx` file, select it, and then enter a query describing the transformation you want (for example: "If column 'Sales' is blank set it to 0; for 'Margin' compute Sales - Cost").
4. The app will display agent progress and (if the generated code creates `updated_<original>.xlsx`) will display the updated dataframe.

## Example usage flow

- Upload `Expenses_in_Millions.xlsx` in the sidebar.
- Select the file and click "Select File".
- In the main area, enter a transformation request and click Send.
- Wait while the crew runs. The UI displays logs and toasts.
- If successful, the file `updated_<name>.xlsx` will be produced and displayed.

## Developer notes (how it works internally)

- `main_app.py` stores a default `code_template` in the session state. That template contains a `columns_to_edit` list and a `***CUSTOM LOGIC***` placeholder.
- The crew is assembled with three agents. The tasks guide each agent to (1) understand template, (2) generate logic to replace the placeholder, and (3) ensure the modified code fits the template.
- Agents use `crewai.LLM` objects configured with models such as `groq/llama3-8b-8192` in `agents.py`. Those models and the LLM API key must be available to `crewai`.

## Troubleshooting

- If `ModuleNotFoundError: No module named 'crewai'`: confirm and install the proper SDK. If no pip package exists, check your internal packages or adapt the code to your LLM provider (OpenAI, Hugging Face, etc.).
- If uploads don’t show: In Streamlit, make sure `uploaded_files` is set and you clicked "Select File" to load into session state.
- If the app runs but no `updated_*.xlsx` appears: inspect agent output in the UI; the code extracted by regex may not match (the app expects a ```python``` fenced code block in the agent output). Inspect `result.raw` (agent response) for debugging.
