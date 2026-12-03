# MiroFish Render trial

Prepared against upstream commit 7657031ac01184afe2cb220f5ee3545573b5e843.

## Status
Frontend production build passed. Password middleware tests passed for missing,
malformed, incorrect and correct credentials, protected API/static paths, health
checks and missing password startup rejection. No Docker engine is available in
the preparation environment: the full image, backend dependencies, Zep connection,
OpenAI connection and simulation have NOT been tested. No deployment or purchase
was made. These changes require a user-owned repository before Render can use them.

## Deployment settings
Copy Dockerfile.render, backend/render_server.py and backend/test_render_gate.py
into your own copy of the repository. Use Dockerfile.render as Dockerfile Path.
Leave Docker Command blank. Health Check Path: /health. Auto-deploy: Off.
Disk: 1 GB at /app/backend/uploads. This does not persist other arbitrary paths.
The proposed 2 GB server still needs a real small-trial memory check.

Keep the existing four variables:
- LLM_API_KEY: your OpenAI key
- LLM_BASE_URL: https://api.openai.com/v1
- LLM_MODEL_NAME: gpt-4.1-mini
- ZEP_API_KEY: your Zep Cloud key

Add MIROFISH_USERNAME and MIROFISH_PASSWORD. Choose a password of at least 20
characters in a password manager; paste it only into Render. Do not put secrets in
GitHub. The application refuses startup without these login settings. The browser
will show a standard username/password prompt over Render HTTPS. Only /health is
public. Use one Gunicorn worker because the original app tracks jobs in memory.
Keep FLASK_DEBUG unset or False.

## Verification after deployment
Check /health, confirm API and frontend request authentication, sign in and load
the app, then run a small simulation using synthetic customer information. Check
Render logs for dependency errors and memory usage. Confirm both paid API accounts
have working billing/credits and that the chosen model is available to the key.
The API-key cap does not cover hosting or Zep charges.

Do not treat this package as a completed deployment or a validated simulation.
