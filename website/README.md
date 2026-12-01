# website

Static site built with Vite and TypeScript. `npm ci && npm run build` projects public/data.json from the validated results (build/project_data.py) and writes dist/. `npm run check` compares every projected field back to the results. tools/check_export.py checks an exported book card against data.json and claims.json. SITE_BASE sets the base path (default "./"). Design notes are in UI-SPEC.md.
