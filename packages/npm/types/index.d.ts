export type Row = Record<string, string>;
export declare const VERSION: string;
export declare const DOI: string;
export declare const CONCEPT_DOI: string;
export declare const HOMEPAGE: string;
export declare const TABLES: string[];
export declare function rawCsv(name: string): string;
export declare function table(name: string): Row[];
export declare function questions(opts?: string | { bundesland?: string }): Row[];
export declare function question(id: string): Row | null;
export declare function bundeslaender(): string[];
declare const api: {
  VERSION: string; DOI: string; CONCEPT_DOI: string; HOMEPAGE: string; TABLES: string[];
  rawCsv: typeof rawCsv; table: typeof table; questions: typeof questions; question: typeof question; bundeslaender: typeof bundeslaender;
};
export default api;
