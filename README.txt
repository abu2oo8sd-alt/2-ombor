AUTOCAD PROJECTS — updated Mini App package

Changes:
- Telegram bot start screen reduced to a single Mini App launch action (channel membership gate remains).
- Mini App supports Uzbek, Russian and English interface selection.
- Full-width desktop layout, responsive mobile layout and user-triggered fullscreen.
- Frontend wired to the existing Telegram initData authenticated order/admin APIs.
- Public project catalog and file download endpoints added to main.py.
- Admin navigation is hidden unless Telegram initData validates and backend confirms admin rights.

Render:
- Bot Web Service root directory: repository root
- Static Site, if still used: Root Directory mini_app; Publish Directory .
  Note: this Mini App is served by the bot service at /app and its APIs are same-origin.
- Keep existing environment variables: BOT_TOKEN, RENDER_EXTERNAL_URL, WEBHOOK_SECRET,
  SUPABASE_URL, SUPABASE_SECRET_KEY.
- Do not put secrets in GitHub.

Database note:
- Existing project_requests and projects tables are expected by main.py.
- Existing bot_admins and bot_users tables remain in use.
- Admin list now attempts to retrieve each Telegram profile through the Bot API and displays
  the username/name when Telegram makes it available, together with the Telegram ID.

Security note:
- Admin API requests are authenticated using Telegram Web App initData validated server-side.
- Do not open admin APIs from a normal browser without Telegram initData.
