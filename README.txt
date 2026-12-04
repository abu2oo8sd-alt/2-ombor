AUTOCAD PROJECTS — FIXED MINI APP PACKAGE

Included fixes:
1. /start clears old persistent Telegram reply keyboards before showing the Mini App launch button.
2. Legacy Telegram text-menu navigation is disabled; users use the Mini App for navigation.
3. CSS and JavaScript URLs use cache-busting versions so Telegram WebView requests the updated design.
4. Asset routes send no-cache headers.
5. The six main category cards are clickable and open the project catalog filtered to that group.
6. Category filters match the existing canonical Uzbek category values in the database.
7. Admin project upload dropdown displays all 17 existing subcategories in the chosen language, while saving the canonical Uzbek category values.
8. Existing Uzbek, Russian and English UI translations remain.

DEPLOY:
- Replace the files in the GitHub repository with this archive's contents.
- Do not replace or delete the .git folder in your local working copy.
- Push to branch main.
- Render Web Service `2-ombor` must use the repository root as Root Directory and run main.py.
- Mini App is served by the bot Web Service at /app. The separate Static Site is not required for this setup.
- Keep secrets only in Render Environment Variables; never add them to GitHub.

Telegram:
- Telegram does not allow a bot to force-open a Web App on /start without a user tap.
- /start clears the old reply keyboard and displays one Mini App launch button.


YANGI FUNKSIYALAR — 2026-12-04
1. Admin loyiha yuklashda preview_image (JPG/PNG/WEBP, 8 MB gacha) qo‘shishi mumkin.
2. “Yakunlangan loyihalar albomiga qo‘shish” belgisi tanlansa, rasm bosh sahifa galereyasida ko‘rinadi.
3. Galereya raqami loyiha ID raqamidan olinadi (#001, #002...). Mijoz buyurtmada shu raqamni ko‘rsatadi.
4. Supabase SQL Editor’da SUPABASE_MIGRATION_PORTFOLIO.sql faylini bir marta ishga tushiring. Storage bucket ham shu SQL orqali yaratiladi.
