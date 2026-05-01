/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_API_BASE_URL: string;
  readonly VITE_USER_API_URL?: string;
  readonly VITE_PROJECT_API_URL: string;
  readonly VITE_APP_NAME: string;
  readonly VITE_GOOGLE_LOGIN_URL: string;
  readonly VITE_FRONTEND_SUCCESS_REDIRECT_PATH: string;
  readonly VITE_FRONTEND_ERROR_REDIRECT_PATH: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}

/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_API_BASE_URL: string;
  readonly VITE_PROJECT_API_BASE_URL: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
