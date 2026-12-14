interface ImportMetaEnv {
  /** "production" only on the real fse-la.com launch build. Anything else = draft (noindex). */
  readonly SITE_ENV?: string;
}
interface ImportMeta {
  readonly env: ImportMetaEnv;
}
