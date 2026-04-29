import "axios";

declare module "axios" {
  export interface AxiosRequestConfig {
    /** When true, 401 responses will not trigger refresh + retry. */
    skipAuthRefresh?: boolean;
    /** Set after one automatic retry following a successful refresh. */
    __retry?: boolean;
  }
}
