-- AUTOCAD PROJECTS: project preview images, completed portfolio and order sample references
ALTER TABLE public.projects
  ADD COLUMN IF NOT EXISTS preview_image_url text,
  ADD COLUMN IF NOT EXISTS is_completed boolean NOT NULL DEFAULT false;

ALTER TABLE public.project_requests
  ADD COLUMN IF NOT EXISTS reference_number text;

-- Public bucket for project preview photos. The project files themselves remain in Telegram.
INSERT INTO storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
VALUES ('project-previews', 'project-previews', true, 8388608,
        ARRAY['image/jpeg','image/png','image/webp'])
ON CONFLICT (id) DO UPDATE SET public = true, file_size_limit = 8388608,
  allowed_mime_types = ARRAY['image/jpeg','image/png','image/webp'];
