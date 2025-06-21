import { FlatCompat } from "@eslint/eslintrc";

const compat = new FlatCompat({ recommendedConfig: "eslint:recommended" }); 

export default [
    ...compat.extends("eslint:recommended"),
    {
        languageOptions: {
            env: {
                browser: true,
                es2021: true,
            },
            parserOptions: {
                ecmaVersion: "latest",
                sourceType: "module",
            },
        },
        rules: {
            indent: ["error", 4],
            quotes: ["error", "double"],
            semi: ["error", "always"],
        },
    },
];
