# Fasal Dost AI 🌾

AI crop-disease helper for Pakistani farmers (Wheat and Tomato). Upload a leaf photo, get a diagnosis,
tomorrow's rain check for spray timing, and simple advice in **English or Roman Urdu**.

Built as a cloud-only hackathon MVP: no local setup, deployed straight from GitHub to Streamlit Community Cloud.

## 3-Agent Flow

1. **Vision Agent**: identifies the disease (Roboflow models first, open-weight OpenRouter vision models as backup).
2. **Weather Agent**: checks tomorrow's rain (Open-Meteo) and tells the farmer when to spray or wait.
3. **Treatment Agent**: loads grounded advice from `data/treatment_cards.json`, optionally polished by a text LLM.

### Demo script (about 2 minutes)
1. Open the app and choose the demo case **wheat_yellow_rust**, then click **Analyze**. It loads instantly with 0 API calls.
2. Open the **Agent Panel** to show the three agents and their providers.
3. Toggle **English <-> Roman Urdu**. The result switches with no new Vision call.
4. Choose **tomato_early_blight**. It shows rain tomorrow, so spraying is delayed.
5. Choose **healthy_leaf**. It shows "No spray recommended" and skips weather and text LLMs.
6. (Live) Upload a real leaf photo, pick a crop and city, and click Analyze. Check the failover log in the Agent Panel.

## Folder Structure

```
main.py
config.py
requirements.txt
.gitignore
README.md
utils/   image_utils.py, json_utils.py
agents/  vision_agent.py, weather_agent.py, treatment_agent.py
ui/      styles.py, layout.py, agent_panel.py, result_card.py
data/    cities.json, treatment_cards.json, demo_cases.json
```

`requirements.txt` is intentionally tiny: `streamlit`, `requests`, `Pillow`. All APIs are called with plain `requests`.

## Deploy: GitHub + Streamlit Community Cloud

1. Create a new GitHub repository and push every file above (keep the folder structure exactly).
2. Go to <https://share.streamlit.io> and sign in with GitHub.
3. Click **Create app** -> **Deploy a public app from GitHub**.
4. Choose your repository and branch, and set **Main file path** to `main.py`.
5. Open **Advanced settings** -> **Secrets** and paste the template below with your real keys.
6. Click **Deploy**. Later changes pushed to GitHub redeploy automatically.

### Secrets template (Streamlit Cloud -> App settings -> Secrets)

```toml
ROBOFLOW_API_KEY = "your-roboflow-key"
OPENROUTER_API_KEY = "your-openrouter-key"
GROQ_API_KEY = "your-groq-key"
```

- Keys are read only through `config.get_secret()` (wrapping `st.secrets`). There is no `.env`, no `python-dotenv`, and no `os.getenv`.
- A blank or missing key is simply skipped by the failover chain. The app still works in Demo Mode with no keys at all.
- Never commit real keys. `.streamlit/secrets.toml` is in `.gitignore`.

## Sequential Failover (one model at a time, 7s timeout)

| Agent | Order |
|---|---|
| Vision (Wheat) | Roboflow `wheat-leaf-disease-detection/3` -> Roboflow `wheat-plant-diseases-tymqc/6` -> OpenRouter `nvidia/nemotron-3.5-super-vl:free` -> OpenRouter `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` |
| Vision (Tomato) | Roboflow `plant-diseases-detection-weh7m/4` -> OpenRouter `nvidia/nemotron-3.5-super-vl:free` -> OpenRouter `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` |
| Weather | Open-Meteo (5s timeout, cached 30 min) -> offline generic advice |
| Treatment | Groq `openai/gpt-oss-20b` -> Groq `openai/gpt-oss-120b` -> Groq `qwen/qwen3.8-27b` -> OpenRouter `nvidia/nemotron-3-ultra-550b-a55b:free` -> OpenRouter `nvidia/nemotron-3.5-lightning:free` -> local `treatment_cards.json` |

Every skip or failure is recorded in the failover log shown in the Agent Panel.

## Safety and Quota Gates

- **Demo Mode**: loads from `data/demo_cases.json` with 0 API calls.
- **Confidence below 60%**: asks for a clearer photo and skips treatment and weather spray advice.
- **Healthy leaf**: skips all text LLMs and shows "No spray recommended".
- **No re-calls**: the diagnosis is stored in `st.session_state["last_result"]`, so switching language never calls Vision again.
- **LLM cache and cooldown**: polished text is cached per `(disease, rain, weather status, language)`. An HTTP 429 puts that model on cooldown (using `Retry-After`).
- **No invented products or doses**: advice never names pesticide brands or gives dosages. LLM output containing numeric doses is rejected.
- Every advice block says: *Follow the product label and confirm with a local agriculture officer.*
- Costs are labeled as **estimated PKR per acre** ranges.

## Credits

- Weather data by [Open-Meteo.com](https://open-meteo.com/), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Disease detection models hosted on Roboflow Universe; open-weight fallbacks served through OpenRouter; text models served through Groq and OpenRouter.

## Disclaimer

Fasal Dost AI gives AI-assisted guidance only. It is not a lab diagnosis. Follow the product label and confirm with a local agriculture officer.
