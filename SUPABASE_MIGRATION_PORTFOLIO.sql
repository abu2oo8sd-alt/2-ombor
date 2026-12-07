-- AUTOCAD PROJECTS: portfolio preview images and stable sequential sample numbers
-- Run this entire script once in Supabase SQL Editor.

ALTER TABLE public.projects
  ADD COLUMN IF NOT EXISTS preview_image_url text,
  ADD COLUMN IF NOT EXISTS is_completed boolean NOT NULL DEFAULT false,
  ADD COLUMN IF NOT EXISTS portfolio_number integer;

ALTER TABLE public.project_requests
  ADD COLUMN IF NOT EXISTS reference_number text;

WITH numbered AS (
  SELECT id, ROW_NUMBER() OVER (ORDER BY id) AS rn
  FROM public.projects
  WHERE is_completed = true AND preview_image_url IS NOT NULL
)
UPDATE public.projects AS p
SET portfolio_number = numbered.rn
FROM numbered
WHERE p.id = numbered.id AND p.portfolio_number IS NULL;

CREATE SEQUENCE IF NOT EXISTS public.projects_portfolio_number_seq;
SELECT setval(
  'public.projects_portfolio_number_seq',
  GREATEST(COALESCE((SELECT MAX(portfolio_number) FROM public.projects), 0), 1),
  COALESCE((SELECT MAX(portfolio_number) FROM public.projects), 0) > 0
);

CREATE OR REPLACE FUNCTION public.assign_project_portfolio_number()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF NEW.is_completed = true AND NEW.preview_image_url IS NOT NULL
     AND NEW.portfolio_number IS NULL THEN
    NEW.portfolio_number := nextval('public.projects_portfolio_number_seq');
  END IF;
  RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_assign_project_portfolio_number ON public.projects;
CREATE TRIGGER trg_assign_project_portfolio_number
BEFORE INSERT OR UPDATE OF is_completed, preview_image_url
ON public.projects FOR EACH ROW
EXECUTE FUNCTION public.assign_project_portfolio_number();

CREATE UNIQUE INDEX IF NOT EXISTS projects_portfolio_number_unique
  ON public.projects (portfolio_number) WHERE portfolio_number IS NOT NULL;

INSERT INTO storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
VALUES ('project-previews', 'project-previews', true, 8388608,
        ARRAY['image/jpeg','image/png','image/webp'])
ON CONFLICT (id) DO UPDATE SET public = true, file_size_limit = 8388608,
  allowed_mime_types = ARRAY['image/jpeg','image/png','image/webp'];
