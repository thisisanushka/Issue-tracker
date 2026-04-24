# Frontend Setup (Devlopment)

## Quick Start

If you only have npm installed:

```bash
npm i -g pnpm
cd frontend


pnpm install
pnpm dev
```

## Scripts

- `pnpm dev`: Start the Vite development server.
- `pnpm build`: Type-check and build for production.
- `pnpm preview`: Preview the production build locally.
- `pnpm lint`: Run Biome checks.
- `pnpm format`: Format files with Biome.
- `pnpm fix`: Apply safe Biome fixes.

## Simple Directory Structure (One-Line Each)

- `src/app`: App-level wiring and initialization.
- `src/pages`: Route-level page components.
- `src/components`: Reusable UI components.
- `src/hooks`: Shared custom React hooks.
- `src/store`: Global state management (Zustand).
- `src/lib`: Core library wrappers and integrations.
- `src/utils`: Stateless helper utilities.
- `src/assets`: Static local assets used by the app.

#### Folder structure -> MUST FOLLOW
```
root/src
├───app
├───assets
├───components
├───hooks
├───lib
├───pages
├───store
└───utils
```