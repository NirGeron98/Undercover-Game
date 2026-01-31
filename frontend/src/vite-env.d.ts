/// <reference types="vite/client" />

interface ImportMetaEnv {
    readonly VITE_API_URL: string;
    readonly VITE_GOOGLE_CLIENT_ID: string;
}

interface ImportMeta {
    readonly env: ImportMetaEnv;
}

// Google Identity Services types
interface GoogleCredentialResponse {
    credential: string;
    select_by: string;
    clientId?: string;
}

interface GoogleButtonConfiguration {
    type?: 'standard' | 'icon';
    theme?: 'outline' | 'filled_blue' | 'filled_black';
    size?: 'large' | 'medium' | 'small';
    text?: 'signin_with' | 'signup_with' | 'continue_with' | 'signin';
    shape?: 'rectangular' | 'pill' | 'circle' | 'square';
    logo_alignment?: 'left' | 'center';
    width?: number;
    locale?: string;
}

interface GoogleIdConfiguration {
    client_id: string;
    callback: (response: GoogleCredentialResponse) => void;
    auto_select?: boolean;
    login_uri?: string;
    native_callback?: (response: GoogleCredentialResponse) => void;
    cancel_on_tap_outside?: boolean;
    prompt_parent_id?: string;
    nonce?: string;
    context?: 'signin' | 'signup' | 'use';
    state_cookie_domain?: string;
    ux_mode?: 'popup' | 'redirect';
    allowed_parent_origin?: string | string[];
    intermediate_iframe_close_callback?: () => void;
    itp_support?: boolean;
    login_hint?: string;
    hd?: string;
    use_fedcm_for_prompt?: boolean;
}

interface GoogleAccountsId {
    initialize: (config: GoogleIdConfiguration) => void;
    prompt: (momentListener?: (notification: unknown) => void) => void;
    renderButton: (parent: HTMLElement, options: GoogleButtonConfiguration) => void;
    disableAutoSelect: () => void;
    storeCredential: (credential: { id: string; password: string }, callback?: () => void) => void;
    cancel: () => void;
    revoke: (hint: string, callback?: (response: { successful: boolean; error?: string }) => void) => void;
}

interface GoogleAccounts {
    id: GoogleAccountsId;
}

interface Google {
    accounts: GoogleAccounts;
}

declare global {
    interface Window {
        google?: Google;
    }
}
