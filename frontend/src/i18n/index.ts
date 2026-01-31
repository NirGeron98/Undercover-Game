import en from './en.json';
import he from './he.json';
import type { Language } from '../types';

// Translation dictionaries
const translations: Record<Language, typeof en> = {
    en,
    he,
};

// Type-safe translation keys
type TranslationKeys = typeof en;
type NestedKeys<T> = T extends object
    ? { [K in keyof T]: K extends string ? (T[K] extends object ? `${K}.${NestedKeys<T[K]>}` : K) : never }[keyof T]
    : never;

export type TranslationKey = NestedKeys<TranslationKeys>;

/**
 * Get a translation value by dot-notation key
 * @param language - The language to use
 * @param key - Dot-notation key (e.g., 'login.title')
 * @returns The translated string
 */
export function t(language: Language, key: string): string {
    const dict = translations[language] || translations.he;
    const keys = key.split('.');

    let value: unknown = dict;
    for (const k of keys) {
        if (typeof value === 'object' && value !== null && k in value) {
            value = (value as Record<string, unknown>)[k];
        } else {
            console.warn(`Translation key not found: ${key}`);
            return key;
        }
    }

    return typeof value === 'string' ? value : key;
}

/**
 * Get the direction for a language
 */
export function getDirection(language: Language): 'rtl' | 'ltr' {
    return language === 'he' ? 'rtl' : 'ltr';
}

export { translations };
